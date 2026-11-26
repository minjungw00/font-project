"""Add outlines from Symbols Nerd Font Mono to a static TrueType font."""
from fontTools.misc.roundTools import otRound
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

if __package__:
    from .optimize import unicode_tables
else:
    from optimize import unicode_tables

BLANK_CODEPOINT = 0xEC03
SIDE_MARGIN_FRACTIONS = {0xF252: 0.05}  # Hourglass beside italic letters.


def is_blank(donor, codepoint):
    name = donor.getBestCmap().get(codepoint)
    return (codepoint == BLANK_CODEPOINT and name == "cod-blank"
            and donor["glyf"][name].numberOfContours == 0)


def connector(codepoint):
    # Powerline separators and progress-bar segments join adjacent cells.
    return 0xE0B0 <= codepoint <= 0xE0D7 or 0xEE00 <= codepoint <= 0xEE05


def overhang_limit(codepoint, cell):
    return cell // 16 if connector(codepoint) else 0


def row_bounds(font):
    os2 = font["OS/2"]
    return os2.sTypoDescender, os2.sTypoAscender


def vertical_cell(font):
    reference = font.getBestCmap()[ord("한")]
    height, top_bearing = font["vmtx"].metrics[reference]
    return height, font["glyf"][reference].yMax + top_bearing


def icon_outline(base, donor, codepoint, cell):
    name = donor.getBestCmap()[codepoint]
    source = donor["glyf"]
    coordinates, endpoints, flags = source[name].getCoordinates(source)
    glyph = Glyph()
    if not coordinates:
        if is_blank(donor, codepoint):
            return glyph
        raise RuntimeError(f"Unexpected blank donor icon U+{codepoint:04X}")
    x_min, y_min, x_max, y_max = coordinates.calcIntBounds()
    if x_min == x_max or y_min == y_max:
        raise RuntimeError(f"Degenerate donor icon U+{codepoint:04X}")

    bottom, top = row_bounds(base)
    if connector(codepoint):
        advance, bearing = donor["hmtx"].metrics[name]
        donor_bottom, donor_top = row_bounds(donor)
        # Allow for pixel rounding at the edges where the donor overhangs.
        inset = otRound(base["head"].unitsPerEm / 128)
        if y_min < donor_bottom:
            donor_bottom = y_min
            bottom += inset
        if y_max > donor_top:
            donor_top = y_max
            top -= inset
        sx = cell / advance
        sy = (top - bottom) / (donor_top - donor_bottom)
        dx = (bearing - x_min) * sx
        dy = bottom - donor_bottom * sy
    else:
        inset = cell * SIDE_MARGIN_FRACTIONS.get(codepoint, 0)
        scale = min(base["head"].unitsPerEm / donor["head"].unitsPerEm,
                    (cell - 2 * inset) / (x_max - x_min), (top - bottom) / (y_max - y_min))
        sx = sy = scale
        dx = (cell - (x_min + x_max) * scale) / 2
        dy = (bottom + top - (y_min + y_max) * scale) / 2

    glyph.numberOfContours = len(endpoints)
    glyph.coordinates = GlyphCoordinates(
        (otRound(x * sx + dx), otRound(y * sy + dy)) for x, y in coordinates
    )
    glyph.endPtsOfContours = list(endpoints)
    glyph.flags = flags[:]
    glyph.program = Program()
    glyph.program.fromBytecode(b"")
    glyph.recalcBounds(None)
    return glyph


def append_icons(base, donor, codepoints, cell, max_glyphs):
    if not cell:
        raise RuntimeError("Base font does not define a positive halfwidth advance")
    count = len(base.getGlyphOrder()) + len(codepoints)
    if count > max_glyphs:
        raise RuntimeError(f"Complete font needs {count:,} glyphs, exceeding the {max_glyphs:,} limit")

    tables = unicode_tables(base)
    if not any(table.format == 12 for table in tables):
        raise RuntimeError("Base font needs a format 12 Unicode cmap for supplementary icons")
    horizontal = base["hmtx"].metrics
    vertical = base["vmtx"].metrics
    height, origin = vertical_cell(base)

    order = list(base.getGlyphOrder())
    glyf = base["glyf"]
    used_names = set(order)
    new_mappings = {}
    for codepoint in sorted(codepoints):
        name = f"nf{codepoint:06X}"
        while name in used_names:
            name += "_"
        glyph = icon_outline(base, donor, codepoint, cell)
        glyf[name] = glyph
        horizontal[name] = (cell, getattr(glyph, "xMin", 0))
        vertical[name] = (height, origin - getattr(glyph, "yMax", 0))
        order.append(name)
        used_names.add(name)
        new_mappings[codepoint] = name

    # With a format 3 post table the serialized glyph names are reconstructed
    # from cmap. Keep the order used by all glyph-indexed tables unchanged.
    base.setGlyphOrder(order)
    for table in tables:
        if table.format == 12:
            table.cmap.update(new_mappings)
        elif table.format == 4:
            table.cmap.update((cp, name) for cp, name in new_mappings.items() if cp < 0xFFFF)

    # Update aggregate fields for the appended glyphs without recalculating
    # the bounding boxes of existing outlines.
    base["maxp"].recalc(base)
    base["hhea"].recalc(base)
    base["vhea"].recalc(base)
