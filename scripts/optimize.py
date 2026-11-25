"""Share identical TrueType glyphs without changing their shaping behavior."""
from collections import defaultdict

from fontTools import subset

# These are the tables of the pinned static Sarasa fonts. A new glyph-indexed
# table needs review before glyph IDs can be reassigned safely.
SUPPORTED_TABLES = {
    "GlyphOrder", "head", "hhea", "maxp", "OS/2", "hmtx", "cmap", "fpgm",
    "prep", "cvt ", "loca", "glyf", "name", "post", "gasp", "GDEF",
    "GPOS", "GSUB", "VORG", "vhea", "vmtx", "DSIG",
}


def unicode_tables(font):
    return [table for table in font["cmap"].tables if table.isUnicode() and table.format != 14]


def variation_tables(font):
    return [table for table in font["cmap"].tables if table.format == 14]


def _freeze_references(value, all_names, fixed):
    """Exclude glyphs used by layout records that we cannot compare."""
    if isinstance(value, str):
        if value in all_names:
            fixed.add(value)
    elif isinstance(value, dict):
        for key, item in value.items():
            _freeze_references(key, all_names, fixed)
            _freeze_references(item, all_names, fixed)
    elif isinstance(value, (tuple, list)):
        for item in value:
            _freeze_references(item, all_names, fixed)
    elif hasattr(value, "__dict__"):
        _freeze_references(vars(value), all_names, fixed)


def _identical_glyphs(font):
    groups = defaultdict(list)
    glyf = font["glyf"]
    vertical = font["vmtx"].metrics if "vmtx" in font else {}
    vorg = font["VORG"] if "VORG" in font else None
    for name in font.getGlyphOrder():
        key = (
            glyf.glyphs[name].compile(glyf, recalcBBoxes=False),
            font["hmtx"].metrics[name], vertical.get(name),
            vorg[name] if vorg is not None else None,
        )
        groups[key].append(name)
    return [group for group in groups.values() if len(group) > 1]


def _partition(groups, signatures, fixed):
    refined = []
    for group in groups:
        classes = defaultdict(list)
        for name in group:
            if name not in fixed:
                classes[tuple(signatures[name])].append(name)
        refined.extend(members for members in classes.values() if len(members) > 1)
    return refined


def _value_signature(value):
    if value is None or isinstance(value, (int, str)):
        return value
    if isinstance(value, (tuple, list)):
        return tuple(_value_signature(item) for item in value)
    return tuple(sorted((key, _value_signature(item)) for key, item in vars(value).items()))


def _layout_subtables(font, tag):
    if tag in font and font[tag].table.LookupList:
        for lookup_index, lookup in enumerate(font[tag].table.LookupList.Lookup):
            for subtable_index, subtable in enumerate(lookup.SubTable):
                yield (lookup_index, subtable_index), getattr(subtable, "ExtSubTable", subtable)


def _positioning(font, candidates, fixed):
    signatures = defaultdict(list)
    if "GDEF" in font:
        gdef = font["GDEF"].table
        _freeze_references(gdef.AttachList, candidates, fixed)
        _freeze_references(gdef.LigCaretList, candidates, fixed)
        for field in ("GlyphClassDef", "MarkAttachClassDef"):
            classes = getattr(gdef, field)
            if classes:
                for name, value in classes.classDefs.items():
                    if name in candidates and value:
                        signatures[name].append((field, value))
        mark_sets = getattr(gdef, "MarkGlyphSetsDef", None)
        if mark_sets:
            for index, coverage in enumerate(mark_sets.Coverage):
                for name in candidates.intersection(coverage.glyphs):
                    signatures[name].append(("mark set", index))

    for location, subtable in _layout_subtables(font, "GPOS"):
        kind = type(subtable).__name__
        if kind == "MarkBasePos":
            records = (
                (subtable.MarkCoverage, subtable.MarkArray.MarkRecord),
                (subtable.BaseCoverage, subtable.BaseArray.BaseRecord),
            )
        elif kind == "MarkMarkPos":
            records = (
                (subtable.Mark1Coverage, subtable.Mark1Array.MarkRecord),
                (subtable.Mark2Coverage, subtable.Mark2Array.Mark2Record),
            )
        elif kind == "SinglePos":
            values = subtable.Value
            if subtable.Format == 1:
                values = [values] * len(subtable.Coverage.glyphs)
            records = ((subtable.Coverage, values),)
        else:
            _freeze_references(subtable, candidates, fixed)
            continue
        for role, (coverage, values) in enumerate(records):
            for name, value in zip(coverage.glyphs, values, strict=True):
                if name in candidates:
                    signatures[name].append((location, role, _value_signature(value)))
    return signatures


def _substitution_inputs(font, candidates, fixed):
    contexts, outputs = defaultdict(list), defaultdict(list)
    for location, subtable in _layout_subtables(font, "GSUB"):
        kind = type(subtable).__name__
        coverage_lists = ()
        mapping = {}
        if kind == "SingleSubst":
            mapping = {name: (target,) for name, target in subtable.mapping.items()}
        elif kind == "MultipleSubst":
            mapping = subtable.mapping
        elif kind == "LigatureSubst":
            for name, ligatures in subtable.ligatures.items():
                fixed.add(name)
                for ligature in ligatures:
                    fixed.update(ligature.Component)
        elif kind == "ContextSubst" and subtable.Format == 3:
            coverage_lists = (subtable.Coverage,)
        elif kind == "ChainContextSubst" and subtable.Format == 3:
            coverage_lists = (subtable.BacktrackCoverage, subtable.InputCoverage, subtable.LookAheadCoverage)
        elif kind == "ReverseChainSingleSubst" and subtable.Format == 1:
            mapping = {name: (target,) for name, target in
                       zip(subtable.Coverage.glyphs, subtable.Substitute, strict=True)}
            coverage_lists = (subtable.BacktrackCoverage, subtable.LookAheadCoverage)
        else:
            _freeze_references(subtable, candidates, fixed)
        for name, targets in mapping.items():
            if name in candidates:
                outputs[name].append((location, targets))
        for role, coverages in enumerate(coverage_lists):
            for index, coverage in enumerate(coverages):
                for name in candidates.intersection(coverage.glyphs):
                    contexts[name].append((location, role, index))
    return contexts, outputs


def _aliases(font):
    for tag in ("GSUB", "GPOS", "GDEF"):
        if tag in font:
            font[tag].ensureDecompiled(recurse=True)
    groups = _identical_glyphs(font)
    candidates = {name for group in groups for name in group}
    fixed = set(font.getGlyphOrder()[:4])
    groups = _partition(groups, _positioning(font, candidates, fixed), fixed)
    contexts, outputs = _substitution_inputs(font, candidates, fixed)
    groups = _partition(groups, contexts, fixed)
    # Repeat until substitution targets are equivalent under the final aliases.
    while groups:
        representatives = {name: group[0] for group in groups for name in group}
        signatures = {
            name: [(location, tuple(representatives.get(target, target) for target in targets))
                   for location, targets in outputs[name]]
            for name in representatives
        }
        refined = _partition(groups, signatures, fixed)
        if refined == groups:
            return {name: group[0] for group in groups for name in group[1:]}
        groups = refined
    return {}


def _redirect_references(font, aliases):
    for table in unicode_tables(font):
        for codepoint, name in table.cmap.items():
            table.cmap[codepoint] = aliases.get(name, name)
    for table in variation_tables(font):
        for selector, entries in table.uvsDict.items():
            table.uvsDict[selector] = [(cp, aliases.get(name, name)) for cp, name in entries]

    # Subsetting removes old inputs. Identical representatives already occur
    # in the same input coverages; outputs have to be redirected explicitly.
    for _, subtable in _layout_subtables(font, "GSUB"):
        kind = type(subtable).__name__
        if kind == "SingleSubst":
            subtable.mapping = {name: aliases.get(target, target) for name, target in subtable.mapping.items()}
        elif kind == "MultipleSubst":
            subtable.mapping = {
                name: [aliases.get(target, target) for target in targets]
                for name, targets in subtable.mapping.items()
            }
        elif kind == "LigatureSubst":
            for ligatures in subtable.ligatures.values():
                for ligature in ligatures:
                    ligature.LigGlyph = aliases.get(ligature.LigGlyph, ligature.LigGlyph)
        elif kind == "ReverseChainSingleSubst":
            subtable.Substitute = [aliases.get(target, target) for target in subtable.Substitute]

    glyf = font["glyf"]
    for name, glyph in glyf.glyphs.items():
        if glyph.isComposite() and any(target in aliases for target in glyph.getComponentNames(glyf)):
            for component in glyf[name].components:
                component.glyphName = aliases.get(component.glyphName, component.glyphName)


def compact(font):
    unsupported = set(font.keys()) - SUPPORTED_TABLES
    if unsupported:
        raise RuntimeError(f"Cannot remap glyphs with these tables: {', '.join(sorted(unsupported))}")
    _redirect_references(font, _aliases(font))

    # Keep all scripts and features and retain the glyphs they reach from cmap,
    # including variation sequence targets and composite components.
    codepoints = {cp for table in unicode_tables(font) for cp in table.cmap}
    selectors = {selector for table in variation_tables(font) for selector in table.uvsDict}
    options = subset.Options(
        layout_features=["*"], layout_scripts=["*"], notdef_outline=True, recommended_glyphs=True,
        glyph_names=True, hinting=True, name_IDs=["*"], name_languages=["*"],
        name_legacy=True, bidi_closure=False,
    )
    cutter = subset.Subsetter(options=options)
    cutter.populate(unicodes=codepoints | selectors)
    cutter.subset(font)
