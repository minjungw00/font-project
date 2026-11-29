"""Regression checks for glyphs, OpenType layout, and representative shaping."""
from functools import lru_cache
import hashlib
import json
import subprocess

if __package__:
    from .optimize import unicode_tables, variation_tables
else:
    from optimize import unicode_tables, variation_tables


LAYOUT_TABLES = ("GDEF", "GSUB", "GPOS")
LINE_METRICS = {
    "hhea": ("ascent", "descent", "lineGap", "caretSlopeRise", "caretSlopeRun", "caretOffset"),
    "vhea": ("ascent", "descent", "lineGap", "caretSlopeRise", "caretSlopeRun", "caretOffset"),
    "OS/2": ("sTypoAscender", "sTypoDescender", "sTypoLineGap", "usWinAscent", "usWinDescent"),
}
TEXT_SAMPLES = (
    "한글과 日本語 English",
    "ᄒᆞᆫ글",
    "日本語のひらがなとカタカナ。",
    "骨 直 道 食 海 羽 曜",
    "（縦書き）「括弧」",
    "Á Ā̋ Né ἄ ὕ",
    "0 Ⅳ 𝟢 x⁴ 1/2",
)


def format_codepoints(codepoints):
    return " ".join(f"U+{cp:04X}" for cp in sorted(codepoints)[:12])


def variation_mappings(font):
    return {
        (cp, selector): name
        for table in variation_tables(font)
        for selector, entries in table.uvsDict.items()
        for cp, name in entries
    }


def outline_data(glyph):
    program = getattr(glyph, "program", None)
    instructions = program.getBytecode() if program is not None else b""
    if not glyph.numberOfContours:
        return ()
    bounds = (glyph.xMin, glyph.yMin, glyph.xMax, glyph.yMax)
    if glyph.isComposite():
        return bounds, instructions
    return bounds, instructions, tuple(glyph.coordinates), tuple(glyph.endPtsOfContours), bytes(glyph.flags)


def glyph_signatures(font):
    glyf = font["glyf"]
    horizontal = font["hmtx"].metrics
    vertical = font["vmtx"].metrics if "vmtx" in font else {}

    @lru_cache(maxsize=None)
    def outline(name):
        glyph = glyf[name]
        parts = outline_data(glyph)
        if glyph.isComposite():
            components = tuple(
                (outline(item.glyphName), sorted((key, value) for key, value in vars(item).items()
                                                 if key != "glyphName"))
                for item in glyph.components
            )
            parts += (components,)
        return hashlib.sha256(repr(parts).encode("ascii")).digest()

    def signature(name):
        return outline(name), horizontal[name], vertical.get(name)

    return signature


def layout_data(font):
    return {tag: font.getTableData(tag) for tag in LAYOUT_TABLES if tag in font}


def audit_source(base, result, expected_layout, *, replaced_icons=()):
    errors = []
    base_signature, result_signature = glyph_signatures(base), glyph_signatures(result)
    result_tables = {
        (table.platformID, table.platEncID, table.format, table.language): table.cmap
        for table in unicode_tables(result)
    }
    missing, changed = set(), set()
    for table in unicode_tables(base):
        mapping = result_tables.get((table.platformID, table.platEncID, table.format, table.language), {})
        for cp, name in table.cmap.items():
            target = mapping.get(cp)
            if target is None:
                missing.add(cp)
            elif cp not in replaced_icons and base_signature(name) != result_signature(target):
                changed.add(cp)
    if missing:
        errors.append(f"Original codepoints lost ({len(missing)}): {format_codepoints(missing)}")
    if changed:
        errors.append(f"Original glyph or metrics changed ({len(changed)}): {format_codepoints(changed)}")

    original, actual = variation_mappings(base), variation_mappings(result)
    changed_ivs = actual.keys() ^ original.keys()
    for key in original.keys() & actual.keys():
        first, second = original[key], actual[key]
        if first is None:
            if second is not None or key[0] in replaced_icons:
                changed_ivs.add(key)
        elif second is None or base_signature(first) != result_signature(second):
            changed_ivs.add(key)
    if changed_ivs:
        cp, selector = min(changed_ivs)
        errors.append(f"Variation mappings changed ({len(changed_ivs)}), including U+{cp:04X} U+{selector:04X}")

    for tag, fields in LINE_METRICS.items():
        if tag not in result or any(getattr(base[tag], field) != getattr(result[tag], field) for field in fields):
            errors.append(f"Line metrics changed in {tag}")
    for tag in ("fpgm", "prep", "cvt ", "gasp"):
        if tag in base and (tag not in result or base.getTableData(tag) != result.getTableData(tag)):
            errors.append(f"Original hinting table changed: {tag}")
    actual_layout = layout_data(result)
    for tag in expected_layout.keys() | actual_layout.keys():
        if expected_layout.get(tag) != actual_layout.get(tag):
            errors.append(f"Layout table differs from compacted source: {tag}")
    return errors


def _shaped_samples(path, font, samples, direction, language):
    command = ["hb-shape", "--output-format=json", "--no-glyph-names", "--text-file=-",
               f"--direction={direction}", f"--language={language}", str(path)]
    result = subprocess.run(command, input="\n".join(samples) + "\n", text=True, check=True, capture_output=True)
    glyph_order = font.getGlyphOrder()
    signature = glyph_signatures(font)
    return [
        [(signature(glyph_order[entry.pop("g")]), entry) for entry in json.loads(line)]
        for line in result.stdout.splitlines()
    ]


def compare_shaping(base_path, candidate_path, base, candidate, operators):
    variants = sorted(key for key, glyph in variation_mappings(base).items()
                      if glyph is not None and key[1] >= 0xE0100)
    samples = [*operators, *TEXT_SAMPLES, *("".join(map(chr, key)) for key in variants[:40])]
    errors = []
    for direction, language in (("ltr", "ja"), ("ltr", "ko"), ("ttb", "ja")):
        first = _shaped_samples(base_path, base, samples, direction, language)
        second = _shaped_samples(candidate_path, candidate, samples, direction, language)
        if len(first) != len(samples) or len(second) != len(samples):
            errors.append(f"HarfBuzz did not return every sample in {direction}/{language}")
            continue
        differing = [sample for sample, a, b in zip(samples, first, second, strict=True) if a != b]
        if differing:
            errors.append(f"Source shaping changed in {direction}/{language} ({len(differing)}): {differing[:5]!r}")
    return errors
