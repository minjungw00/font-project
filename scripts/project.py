#!/usr/bin/env python3
"""Build and audit a Sarasa-based TrueType font with Nerd Fonts icons."""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
import urllib.request
import zipfile
from pathlib import Path

from fontTools.misc.fixedTools import floatToFixedToFloat
from fontTools.ttLib import TTFont

if __package__:
    from . import font_audit, icons, optimize, truetype
else:
    import font_audit
    import icons
    import optimize
    import truetype

ROOT = Path(__file__).resolve().parents[1]
LOCK = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))
CONFIG = json.loads((ROOT / "config/project.json").read_text(encoding="utf-8"))
VENDOR = ROOT / "vendor"
CACHE = ROOT / ".cache"
BUILD = ROOT / "build"
DIST = ROOT / "dist"
SARASA_LICENSE = ROOT / "LICENSES/Sarasa-OFL.txt"
FONT_NOTICE = f'{CONFIG["font_copyright"]}, with Reserved Font Name "{CONFIG["reserved_font_name"]}".'
FONT_REVISION = floatToFixedToFloat(float(CONFIG["font_revision"]), 16)
FONT_VERSION_STRING = f"Version {CONFIG['font_revision']}"
MAX_GLYPHS = CONFIG["max_glyphs"]
IEC = {0x23FB, 0x23FC, 0x23FD, 0x23FE, 0x2B58}


def font_license():
    return FONT_NOTICE + "\n" + SARASA_LICENSE.read_text(encoding="utf-8")


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fetch():
    CACHE.mkdir(exist_ok=True)
    VENDOR.mkdir(exist_ok=True)
    for key, spec in LOCK.items():
        archive = CACHE / spec["archive"]
        if not archive.exists() or digest(archive) != spec["sha256"]:
            tmp = archive.with_suffix(archive.suffix + ".part")
            request = urllib.request.Request(spec["url"], headers={"User-Agent": "font-project"})
            try:
                with urllib.request.urlopen(request, timeout=120) as response, tmp.open("wb") as out:
                    shutil.copyfileobj(response, out)
                if digest(tmp) != spec["sha256"]:
                    raise RuntimeError(f"SHA-256 mismatch: {archive.name}")
                tmp.replace(archive)
            finally:
                tmp.unlink(missing_ok=True)
        dest = VENDOR / key
        stamp = dest / ".source-sha256"
        if stamp.exists() and stamp.read_text().strip() == spec["sha256"]:
            print(f"{key}: already extracted")
            continue
        if dest.exists():
            raise RuntimeError(f"Remove or move stale extracted directory first: {dest}")
        with tempfile.TemporaryDirectory(dir=VENDOR) as temp:
            extracted = Path(temp) / "files"
            extracted.mkdir()
            if archive.suffix == ".zip":
                with zipfile.ZipFile(archive) as z:
                    for member in z.infolist():
                        target = (extracted / member.filename).resolve()
                        if not target.is_relative_to(extracted.resolve()):
                            raise RuntimeError("Unsafe archive member")
                    z.extractall(extracted)
            elif archive.suffix == ".7z":
                subprocess.run(["7z", "x", "-y", f"-o{extracted}", str(archive)], check=True)
            else:
                raise RuntimeError(f"Unsupported archive: {archive}")
            (extracted / ".source-sha256").write_text(spec["sha256"] + "\n")
            extracted.rename(dest)
        print(f"{key}: verified and extracted")


def one(paths, label):
    paths = list(paths)
    if len(paths) != 1:
        raise RuntimeError(f"Expected exactly one {label}, got {len(paths)}. Run fetch and inspect inputs.")
    return paths[0]


def normalized(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def font_filename(style):
    return f"{normalized(CONFIG['family'])}-{style.replace(' ', '')}.ttf"


def source_font(style):
    wanted = normalized("Sarasa Fixed J " + style)
    candidates = []
    for p in (VENDOR / "sarasa").rglob("*.ttf"):
        if normalized(p.stem) == wanted:
            candidates.append(p)
    if not candidates:
        for p in (VENDOR / "sarasa").rglob("*.ttf"):
            with TTFont(p, lazy=True) as f:
                n = f["name"]
                full = n.getDebugName(4) or ""
                family = n.getBestFamilyName() or ""
                sub = n.getBestSubFamilyName() or ""
                if normalized(full) == wanted or normalized(family + " " + sub) == wanted:
                    candidates.append(p)
    return one(candidates, "Sarasa Fixed J " + style)


def symbols_font():
    return one((VENDOR / "symbols").rglob("SymbolsNerdFontMono-Regular.ttf"), "Symbols Nerd Font Mono")


def is_pua(cp):
    return 0xE000 <= cp <= 0xF8FF or 0xF0000 <= cp <= 0xFFFFD or 0x100000 <= cp <= 0x10FFFD


def is_mdi(cp):
    return 0xF0001 <= cp <= 0xF1AF0


def cmap(font):
    return font.getBestCmap() or {}


def icon_set(font):
    return {cp for cp in cmap(font) if is_pua(cp) or cp in IEC}


def uv_keys(font):
    return set(font_audit.variation_mappings(font))


def width(font, cp):
    name = cmap(font).get(cp)
    return None if name is None else font["hmtx"].metrics[name][0]


def inspect(style):
    with TTFont(source_font(style), recalcBBoxes=False) as base, TTFont(symbols_font()) as donor:
        existing = set(cmap(base))
        expected = icon_set(donor)
        count = base["maxp"].numGlyphs
        missing = expected - existing
        optimize.compact(base)
        compacted = len(base.getGlyphOrder())
        combined = compacted + len(missing) + len(icons.REPLACED_ICONS)
        print(json.dumps({
            "style": style,
            "source_glyphs": count,
            "source_codepoints": len(existing),
            "source_ivs": len(uv_keys(base)),
            "compacted_source_glyphs": compacted,
            "glyph_slots_reclaimed": count - compacted,
            "source_halfwidth_units": width(base, ord("A")),
            "source_fullwidth_units": width(base, ord("한")),
            "source_hangul_syllables": sum(cp in existing for cp in range(0xAC00, 0xD7A4)),
            "donor_icon_codepoints": len(expected),
            "donor_material_design_codepoints": sum(is_mdi(cp) for cp in expected),
            "new_icon_codepoints": len(missing),
            "adjusted_source_icon_codepoints": len(icons.REPLACED_ICONS),
            "distinct_donor_glyphs_for_new_icons": len({cmap(donor)[cp] for cp in missing}),
            "combined_glyphs": combined,
            "glyph_slots_remaining_after_merge": MAX_GLYPHS - combined,
        }, ensure_ascii=False, indent=2))


def audit(base, result, donor, expected_layout):
    errors = []
    original, actual = cmap(base), cmap(result)
    expected = icon_set(donor)
    configured = {int(s, 16) for s in CONFIG["required_icons"]}
    required = expected | configured | icons.REPLACED_ICONS
    cell = width(base, ord("A"))
    if not cell or base["head"].unitsPerEm != result["head"].unitsPerEm:
        errors.append("Invalid cell or changed unitsPerEm")
        return errors
    if "glyf" not in result:
        errors.append("Expected static TrueType glyf outlines")
        return errors
    if result["maxp"].numGlyphs > MAX_GLYPHS:
        errors.append("OpenType glyph limit exceeded")
    bad_flags = [name for name, _, _ in truetype.overlap_corrections(result)]
    if bad_flags:
        errors.append(f"Misplaced OVERLAP_SIMPLE flags ({len(bad_flags)}): {', '.join(bad_flags[:5])}")
    errors.extend(font_audit.audit_source(base, result, expected_layout, replaced_icons=icons.REPLACED_ICONS))
    missing_hangul = set(range(0xAC00, 0xD7A4)) - set(actual)
    if missing_hangul:
        errors.append(f"Hangul syllables missing: {len(missing_hangul)}")
    for chars, units in [('Ai w0123"—', 1), ("한글日本語あいうアイウ", 2)]:
        for ch in chars:
            if width(result, ord(ch)) != units * cell:
                errors.append(f"Unexpected advance for U+{ord(ch):04X}: expected {units * cell}")
    absent = required - set(actual)
    if absent:
        errors.append(f"Expected icon codepoints missing ({len(absent)}): {font_audit.format_codepoints(absent)}")
    glyf = result["glyf"]
    fitted_icons = (expected - original.keys()) | icons.REPLACED_ICONS
    height, origin = icons.vertical_cell(base)
    row_bottom, row_top = icons.row_bounds(base)
    vertical = result["vmtx"].metrics if "vmtx" in result else {}
    bad_width, bad_height, overhang = set(), set(), set()
    vertical_overhang, incorrect, cmap_mismatch = set(), set(), set()
    for table in optimize.unicode_tables(result):
        if table.format in (4, 12):
            cmap_mismatch.update(cp for cp in fitted_icons if (cp < 0xFFFF or table.format == 12)
                                 and table.cmap.get(cp) != actual.get(cp))
    for cp in fitted_icons & actual.keys():
        glyph = glyf[actual[cp]]
        advance, left = result["hmtx"].metrics[actual[cp]]
        if advance != cell:
            bad_width.add(cp)
        if vertical.get(actual[cp]) != (height, origin - getattr(glyph, "yMax", 0)):
            bad_height.add(cp)
        if glyph.numberOfContours:
            limit = icons.overhang_limit(cp, cell, base)
            right = left + glyph.xMax - glyph.xMin
            if left < -limit or right > cell + limit:
                overhang.add(cp)
            if glyph.yMin < row_bottom or glyph.yMax > row_top:
                vertical_overhang.add(cp)
        fitted = icons.icon_outline(base, donor, cp, cell)
        flags = truetype.corrected_overlap_flags(fitted)
        if flags is not None:
            fitted.flags = flags
        if (font_audit.outline_data(glyph) != font_audit.outline_data(fitted)
                or left != getattr(fitted, "xMin", 0)):
            incorrect.add(cp)
    for label, cps in [
        ("Icon advance mismatch", bad_width), ("Icon vertical metrics mismatch", bad_height),
        ("Icon overhang", overhang), ("Icon outside typographic row", vertical_overhang),
        ("Icon differs from intended fit", incorrect),
        ("Icon mappings disagree across Unicode cmaps", cmap_mismatch),
    ]:
        if cps:
            errors.append(f"{label} ({len(cps)}): {font_audit.format_codepoints(cps)}")
    return errors


def shape_check(path):
    errors = []
    if not shutil.which("hb-shape"):
        return ["hb-shape missing; install libharfbuzz-bin"]
    features = "-liga,-clig,-dlig,-hlig,-calt,-rclt,-rlig"
    for sample in CONFIG["shape_samples"]:
        def shape(extra):
            cmd = ["hb-shape", "--output-format=json", "--no-glyph-names", *extra, "--", str(path), sample]
            return json.loads(subprocess.check_output(cmd, text=True))
        normal = shape([])
        disabled = shape(["--features=" + features])
        if len(normal) != len(sample) or normal != disabled:
            errors.append(f"Unexpected coding substitution: {sample}")
    return errors


def current_metadata_errors(font):
    names = font["name"]
    errors = []
    if names.getDebugName(5) != FONT_VERSION_STRING:
        errors.append("Unexpected OpenType version string")
    if font["head"].fontRevision != FONT_REVISION:
        errors.append("Unexpected TrueType font revision")
    if FONT_NOTICE not in (names.getDebugName(0) or ""):
        errors.append("Missing Munsa copyright and reserved font name notice")
    if names.getDebugName(13) != font_license():
        errors.append("Embedded font license differs from the package license")
    return errors


def verify(style, output, expected_layout=None, *, require_current=False):
    base_path = source_font(style)
    if expected_layout is None:
        with TTFont(base_path, recalcBBoxes=False) as compacted:
            optimize.compact(compacted)
            expected_layout = font_audit.layout_data(compacted)
    with TTFont(base_path) as base, TTFont(output) as result, TTFont(symbols_font()) as donor:
        count = result["maxp"].numGlyphs
        print(f"Result: {count} glyphs, {MAX_GLYPHS - count} slots remaining")
        print(f"Family: {result['name'].getBestFamilyName()}")
        # Apply the same normalization to the in-memory source used for exact comparisons.
        truetype.normalize_overlaps(base)
        errors = audit(base, result, donor, expected_layout)
        names = result["name"]
        if names.getBestFamilyName() != CONFIG["family"]:
            errors.append("Unexpected font family name")
        if names.getBestSubFamilyName() != style:
            errors.append("Unexpected font style name")
        identifier = names.getDebugName(3) or ""
        if require_current or identifier.endswith(f"-{CONFIG['version']}"):
            errors.extend(current_metadata_errors(result))
        errors.extend(shape_check(output))
        if shutil.which("hb-shape") and "glyf" in result:
            errors.extend(font_audit.compare_shaping(base_path, output, base, result, CONFIG["shape_samples"]))
    if errors:
        raise RuntimeError("Font audit failed:\n- " + "\n- ".join(errors))
    print("PASS: source text outlines and metrics, IVS, layout, icon coverage, overlap flags and representative shaping")


def set_font_metadata(font, style):
    family = CONFIG["family"]
    version = CONFIG["version"]
    full = f"{family} {style}"
    ps = re.sub(r"[^A-Za-z0-9-]", "", family) + "-" + style.replace(" ", "")
    replacements = {1: family, 2: style, 3: f"{ps}-{version}", 4: full,
                    5: FONT_VERSION_STRING, 6: ps, 13: font_license(),
                    14: "https://openfontlicense.org/open-font-license-official-text/",
                    16: family, 17: style, 18: full, 21: family, 22: style}
    name = font["name"]
    for record in list(name.names):
        if record.nameID == 0:
            name.setName(record.toUnicode() + "\n" + FONT_NOTICE, 0,
                         record.platformID, record.platEncID, record.langID)
        elif record.nameID in replacements:
            name.setName(replacements[record.nameID], record.nameID,
                         record.platformID, record.platEncID, record.langID)
    if name.getName(0, 3, 1, 0x409) is None:
        name.setName(FONT_NOTICE, 0, 3, 1, 0x409)
    for name_id, value in replacements.items():
        name.setName(value, name_id, 3, 1, 0x409)
    font["head"].fontRevision = FONT_REVISION
    if "DSIG" in font:
        del font["DSIG"]


def build(style):
    base_path = source_font(style)
    BUILD.mkdir(exist_ok=True)
    DIST.mkdir(exist_ok=True)
    final = DIST / font_filename(style)
    if final.exists():
        raise RuntimeError(f"Move existing result before rebuilding: {final}")
    with tempfile.TemporaryDirectory(dir=BUILD) as tmp:
        candidate = Path(tmp) / "candidate.ttf"
        with TTFont(base_path, recalcBBoxes=False, recalcTimestamp=False) as font, TTFont(symbols_font()) as donor:
            original_count = len(font.getGlyphOrder())
            optimize.compact(font)
            print(f"{style}: reclaimed {original_count - len(font.getGlyphOrder())} glyph slots")
            layout = font_audit.layout_data(font)
            fitted_icons = (icon_set(donor) - cmap(font).keys()) | icons.REPLACED_ICONS
            icons.append_icons(font, donor, fitted_icons, width(font, ord("A")), MAX_GLYPHS)
            corrected = truetype.normalize_overlaps(font)
            print(f"{style}: normalized OVERLAP_SIMPLE in {corrected} glyphs")
            set_font_metadata(font, style)
            font.save(candidate)
        verify(style, candidate, layout, require_current=True)
        try:
            final.hardlink_to(candidate)
        except FileExistsError as error:
            raise RuntimeError(f"Move existing result before rebuilding: {final}") from error
        print(f"Verified development font: {final}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("fetch")
    for cmd in ("inspect", "build", "verify"):
        p = sub.add_parser(cmd)
        p.add_argument("--style", choices=CONFIG["styles"], default="Regular")
        if cmd == "verify":
            p.add_argument("font", type=Path)
    args = parser.parse_args()
    if args.command == "fetch":
        fetch()
    elif args.command == "inspect":
        inspect(args.style)
    elif args.command == "build":
        build(args.style)
    else:
        verify(args.style, args.font.resolve())


if __name__ == "__main__":
    main()
