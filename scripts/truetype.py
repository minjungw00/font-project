"""Normalize the contour overlap marker in static TrueType glyphs."""
from array import array

from fontTools.ttLib.tables._g_l_y_f import flagOverlapSimple

_CLEAR_OVERLAP = bytes(value & ~flagOverlapSimple for value in range(256))


def corrected_overlap_flags(glyph):
    if glyph.numberOfContours <= 0:
        return None
    later_flags = bytes(glyph.flags[1:])
    cleared = later_flags.translate(_CLEAR_OVERLAP)
    if later_flags == cleared:
        return None
    # OVERLAP_SIMPLE applies to the glyph and belongs on its first flag.
    return array("B", bytes((glyph.flags[0] | flagOverlapSimple,)) + cleared)


def overlap_corrections(font):
    glyf = font["glyf"]
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        flags = corrected_overlap_flags(glyph)
        if flags is not None:
            yield name, glyph, flags


def normalize_overlaps(font):
    count = 0
    for _, glyph, flags in overlap_corrections(font):
        glyph.flags = flags
        count += 1
    return count
