"""Fit terminal icons into a static TrueType font."""
from fontTools.misc.roundTools import otRound
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

if __package__:
    from .optimize import unicode_tables
    from .outline_weight import embolden_outline
else:
    from optimize import unicode_tables
    from outline_weight import embolden_outline

BLANK_CODEPOINT = 0xEC03
CLOCK_CODEPOINT = 0xF43A
SIDE_MARGIN_FRACTIONS = {
    0xF252: 0.05,  # Hourglass
    CLOCK_CODEPOINT: 0.07,
    0xF0219: 0.05,  # File document
}
POWERLINE_STATUS = frozenset({0xE0A0, 0xE0A2})
POWERLINE_DIAGONALS = frozenset({0xE0B9, 0xE0BB, 0xE0BD, 0xE0BF})
REPLACED_ICONS = POWERLINE_STATUS | POWERLINE_DIAGONALS

# Per-icon stroke growth and minimum artwork height in thousandths of an em.
# Zero leaves that dimension alone. Wordmarks can gain height within one cell.
SMALL_SIZE_FITS = {
    0xE229: (8, 330),   # MySQL
    0xE626: (10, 0),    # Go gopher
    0xE71F: (6, 260),   # Ghost
    0xE724: (10, 0),    # Devicons Go gopher
    0xE7A6: (4, 200),   # Meteor
    0xE7C3: (6, 340),   # Django REST
    0xE7F5: (4, 230),   # gRPC
    0xE7F6: (8, 400),   # Hadoop
    0xE81F: (8, 230),   # LaTeX
    0xE859: (0, 210),   # Oracle
    0xE861: (0, 210),   # Photon Engine
    0xE879: (4, 270),   # PyScript
    0xE88D: (6, 0),     # Ren'Py
    0xE8AB: (6, 190),   # Splunk
    0xE905: (12, 0),    # Deta Space
    0xE90E: (0, 155),   # Filament
    0xE91E: (12, 0),    # Kali Linux
    0xED4C: (4, 260),   # Aviato
    0xEF40: (0, 175),   # DHL
    0xF1CC: (10, 360),  # JSFiddle
}


def is_blank(donor, codepoint):
    name = donor.getBestCmap().get(codepoint)
    return (codepoint == BLANK_CODEPOINT and name == "cod-blank"
            and donor["glyf"][name].numberOfContours == 0)


def connector(codepoint):
    # Powerline separators and progress-bar segments join adjacent cells.
    return 0xE0B0 <= codepoint <= 0xE0D7 or 0xEE00 <= codepoint <= 0xEE05


def overhang_limit(codepoint, cell, base=None):
    if codepoint in POWERLINE_DIAGONALS and base is not None:
        name = base.getBestCmap()[codepoint]
        glyph = base["glyf"][name]
        _, left = base["hmtx"].metrics[name]
        return max(0, -left, left + glyph.xMax - glyph.xMin - cell)
    return cell // 16 if connector(codepoint) else 0


def row_bounds(font):
    os2 = font["OS/2"]
    return os2.sTypoDescender, os2.sTypoAscender


def vertical_cell(font):
    reference = font.getBestCmap()[ord("한")]
    height, top_bearing = font["vmtx"].metrics[reference]
    return height, font["glyf"][reference].yMax + top_bearing


def adjust_clock_details(coordinates, endpoints):
    if len(endpoints) != 3:
        raise RuntimeError("Unexpected contour layout for the Octicons clock")
    rim_end, hole_end, hands_end = (end + 1 for end in endpoints)
    adjusted = GlyphCoordinates(coordinates[:rim_end])
    # Shrink the hole to thicken the rim, and enlarge the hands within it.
    for points, scale in ((coordinates[rim_end:hole_end], 0.86),
                          (coordinates[hole_end:hands_end], 1.26)):
        left, bottom, right, top = GlyphCoordinates(points).calcIntBounds()
        cx, cy = (left + right) / 2, (bottom + top) / 2
        adjusted.extend((otRound(cx + (x - cx) * scale), otRound(cy + (y - cy) * scale))
                        for x, y in points)
    return adjusted


def small_size_fit(coordinates, endpoints, flags, cell, upm, codepoint):
    stroke, minimum_height = SMALL_SIZE_FITS[codepoint]
    left, bottom, right, top = coordinates.calcBounds()
    cx, cy = (left + right) / 2, (bottom + top) / 2
    sy = max(1, minimum_height * upm / 1000 / (top - bottom))
    points = [(x - cx, (y - cy) * sy) for x, y in coordinates]
    if stroke:
        points = embolden_outline(points, endpoints, flags, stroke * upm / 1000)
    xs, ys = zip(*points)
    # Reserve 2% of the cell on both sides of the densified artwork.
    sx = min(1, 0.96 * cell / (max(xs) - min(xs)))
    dx = (cell - (min(xs) + max(xs)) * sx) / 2
    dy = cy - (min(ys) + max(ys)) / 2
    return [(x * sx + dx, y + dy) for x, y in points]


def inherited_powerline_outline(base, codepoint, cell):
    name = base.getBestCmap()[codepoint]
    glyf = base["glyf"]
    coordinates, endpoints, flags = glyf[name].getCoordinates(glyf)
    left, bottom, right, top = coordinates.calcIntBounds()
    if codepoint in POWERLINE_DIAGONALS:
        row_bottom, row_top = row_bounds(base)
        inset = otRound(base["head"].unitsPerEm / 128)
        # Preserve the three in-row corners and the two horizontal extremities.
        # The corners at the cell edges must still meet the row boundaries.
        _, bearing = base["hmtx"].metrics[name]
        points = [(x - left + bearing,
                   row_bottom + inset if y < row_bottom else row_top - inset if y > row_top else y)
                  for x, y in coordinates]
    else:
        # Keep the source's stroke and slant while clearing the adjacent cells.
        scale = min(1, 0.9 * cell / (right - left))
        dx = (cell - (left + right) * scale) / 2
        dy = (bottom + top) * (1 - scale) / 2
        points = [(x * scale + dx, y * scale + dy) for x, y in coordinates]
    return make_outline(points, endpoints, flags)


def make_outline(coordinates, endpoints, flags):
    glyph = Glyph()
    glyph.numberOfContours = len(endpoints)
    glyph.coordinates = GlyphCoordinates((otRound(x), otRound(y)) for x, y in coordinates)
    glyph.endPtsOfContours = list(endpoints)
    glyph.flags = flags[:]
    glyph.program = Program()
    glyph.program.fromBytecode(b"")
    glyph.recalcBounds(None)
    return glyph


def icon_outline(base, donor, codepoint, cell):
    if codepoint in REPLACED_ICONS:
        return inherited_powerline_outline(base, codepoint, cell)
    name = donor.getBestCmap()[codepoint]
    source = donor["glyf"]
    coordinates, endpoints, flags = source[name].getCoordinates(source)
    if not coordinates:
        if is_blank(donor, codepoint):
            return Glyph()
        raise RuntimeError(f"Unexpected blank donor icon U+{codepoint:04X}")
    x_min, y_min, x_max, y_max = coordinates.calcIntBounds()
    if x_min == x_max or y_min == y_max:
        raise RuntimeError(f"Degenerate donor icon U+{codepoint:04X}")
    if codepoint == CLOCK_CODEPOINT:
        coordinates = adjust_clock_details(coordinates, endpoints)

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

    fitted = GlyphCoordinates((x * sx + dx, y * sy + dy) for x, y in coordinates)
    if codepoint in SMALL_SIZE_FITS:
        fitted = small_size_fit(fitted, endpoints, flags, cell, base["head"].unitsPerEm, codepoint)
    return make_outline(fitted, endpoints, flags)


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
