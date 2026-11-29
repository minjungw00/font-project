import unittest
from io import BytesIO
from pathlib import Path
import sys

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable
from fontTools.ttLib.tables._g_l_y_f import flagOverlapSimple

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import font_audit, icons, optimize, truetype


def rectangle(left, bottom, right, top):
    pen = TTGlyphPen(None)
    pen.moveTo((left, bottom))
    pen.lineTo((right, bottom))
    pen.lineTo((right, top))
    pen.lineTo((left, top))
    pen.closePath()
    return pen.glyph()


def fixture_font(mapping, shapes, *, upm=1000, advance=500):
    special = [".notdef", "null", "return", "space"]
    glyphs = {name: TTGlyphPen(None).glyph() for name in special}
    glyphs.update(shapes)
    builder = FontBuilder(upm, isTTF=True)
    builder.setupGlyphOrder(list(glyphs))
    builder.setupCharacterMap(mapping)
    builder.setupGlyf(glyphs)
    builder.setupHorizontalMetrics({name: (advance, getattr(g, "xMin", 0)) for name, g in glyphs.items()})
    builder.setupHorizontalHeader(ascent=upm * 4 // 5, descent=-upm // 5)
    builder.setupVerticalMetrics({name: (upm, 0) for name in glyphs})
    builder.setupVerticalHeader(ascent=upm // 2, descent=-upm // 2)
    builder.setupNameTable({"familyName": "Fixture", "styleName": "Regular"})
    builder.setupOS2(sTypoAscender=upm * 4 // 5, sTypoDescender=-upm // 5)
    builder.setupPost()
    return builder.font


def variation_table(font):
    table = CmapSubtable.newSubtable(14)
    table.platformID, table.platEncID, table.language = 0, 5, 0
    table.uvsDict = {0xE0100: [(0x41, "vertA"), (0x42, "vertB"), (0x43, None)]}
    table.cmap = {}
    font["cmap"].tables.append(table)


def source_fixture(features="feature vert { sub srcA by vertA; sub srcB by vertB; } vert;"):
    marks = {
        "srcA": rectangle(0, 0, 200, 200),
        "srcB": rectangle(0, 0, 200, 200),
        "vertA": rectangle(50, 50, 250, 250),
        "vertB": rectangle(50, 50, 250, 250),
        "unreferenced": rectangle(10, 20, 35, 40),
    }
    pen = TTGlyphPen(marks)
    pen.addComponent("srcB", (1, 0, 0, 1, 80, 0))
    marks["composite"] = pen.glyph()
    font = fixture_font({0x41: "srcA", 0x42: "srcB", 0x43: "composite"}, marks)
    variation_table(font)
    addOpenTypeFeaturesFromString(font, features)
    stream = BytesIO()
    font.save(stream)
    stream.seek(0)
    return TTFont(stream, recalcBBoxes=False)


class CompactionTests(unittest.TestCase):
    def test_remaps_layout_outputs_variants_and_components(self):
        with source_fixture() as base, source_fixture() as result:
            optimize.compact(result)
            cmap = result.getBestCmap()
            self.assertEqual(cmap[0x41], cmap[0x42])
            self.assertNotIn("srcB", result.getGlyphOrder())
            self.assertNotIn("vertB", result.getGlyphOrder())
            self.assertNotIn("unreferenced", result.getGlyphOrder())
            self.assertEqual(result["glyf"]["composite"].components[0].glyphName, cmap[0x41])
            self.assertEqual(font_audit.variation_mappings(result),
                             {(0x41, 0xE0100): "vertA", (0x42, 0xE0100): "vertA", (0x43, 0xE0100): None})
            self.assertEqual(result["GSUB"].table.LookupList.Lookup[0].SubTable[0].mapping, {"srcA": "vertA"})
            self.assertEqual(font_audit.audit_source(base, result, font_audit.layout_data(result)), [])

    def test_distinct_positioning_prevents_merging_equal_outlines(self):
        features = "feature kern { pos srcA -20; pos srcB -40; } kern;"
        with source_fixture(features) as font:
            optimize.compact(font)
            self.assertNotEqual(font.getBestCmap()[0x41], font.getBestCmap()[0x42])

    def test_distinct_gdef_roles_prevent_merging_equal_outlines(self):
        features = "table GDEF { GlyphClassDef [srcA], , [srcB], ; } GDEF;"
        with source_fixture(features) as font:
            optimize.compact(font)
            self.assertNotEqual(font.getBestCmap()[0x41], font.getBestCmap()[0x42])

    def test_source_audit_detects_vertical_metric_and_default_ivs_changes(self):
        with source_fixture() as base, source_fixture() as result:
            optimize.compact(result)
            name = result.getBestCmap()[0x41]
            result["vmtx"].metrics[name] = (1000, 2)
            optimize.variation_tables(result)[0].uvsDict[0xE0100][2] = (0x43, "vertA")
            errors = font_audit.audit_source(base, result, font_audit.layout_data(result))
            self.assertTrue(any("Original glyph or metrics changed" in error for error in errors))
            self.assertTrue(any("Variation mappings changed" in error for error in errors))


class TrueTypeTests(unittest.TestCase):
    def test_overlap_marker_moves_to_first_point_and_survives_serialization(self):
        with source_fixture() as font:
            glyph = font["glyf"]["srcA"]
            original_flags = bytes(glyph.flags)
            glyph.flags[1] |= flagOverlapSimple
            glyph.flags[2] |= flagOverlapSimple
            geometry = font_audit.outline_data(glyph)[:-1]
            self.assertEqual([name for name, _, _ in truetype.overlap_corrections(font)], ["srcA"])
            self.assertEqual(truetype.normalize_overlaps(font), 1)
            self.assertEqual(truetype.normalize_overlaps(font), 0)

            stream = BytesIO()
            font.save(stream)
            stream.seek(0)
            with TTFont(stream) as result:
                bounds, instructions, coordinates, endpoints, flags = font_audit.outline_data(result["glyf"]["srcA"])
                self.assertEqual((bounds, instructions, coordinates, endpoints), geometry)
                self.assertEqual(flags, bytes((original_flags[0] | flagOverlapSimple,)) + original_flags[1:])
                self.assertEqual(list(truetype.overlap_corrections(result)), [])

    def test_source_audit_still_requires_overlap_marker_after_normalization(self):
        with source_fixture() as base, source_fixture() as result:
            base["glyf"]["vertA"].flags[2] |= flagOverlapSimple
            truetype.normalize_overlaps(base)
            expected_layout = font_audit.layout_data(result)
            errors = font_audit.audit_source(base, result, expected_layout)
            self.assertTrue(any("Variation mappings changed" in error for error in errors))

            result["glyf"]["vertA"].flags[0] |= flagOverlapSimple
            self.assertEqual(font_audit.audit_source(base, result, expected_layout), [])


class IconTests(unittest.TestCase):
    def test_regular_icon_is_fitted_and_centered(self):
        base = fixture_font({}, {})
        donor = fixture_font({0xE001: "wide"},
                             {"wide": rectangle(-80, 100, 1200, 740)}, upm=2048, advance=2048)
        glyph = icons.icon_outline(base, donor, 0xE001, 500)
        self.assertEqual((glyph.xMin, glyph.xMax), (0, 500))
        self.assertEqual(glyph.yMax - glyph.yMin, 250)
        self.assertEqual((glyph.yMax + glyph.yMin) / 2, 300)

    def test_connector_keeps_donor_placement_and_joins_cell_edge(self):
        base = fixture_font({}, {})
        donor = fixture_font({0xE0C0: "separator"},
                             {"separator": rectangle(-100, -400, 2048, 1600)}, upm=2048, advance=2048)
        glyph = icons.icon_outline(base, donor, 0xE0C0, 500)
        self.assertEqual((glyph.xMin, glyph.xMax), (-24, 500))
        self.assertEqual((glyph.yMin, glyph.yMax), (-195, 781))
        self.assertLessEqual(-glyph.xMin, icons.overhang_limit(0xE0C0, 500))
        self.assertEqual(icons.overhang_limit(0xE001, 500), 0)

    def test_connector_fits_vertical_overshoot_and_keeps_its_horizontal_join(self):
        base = fixture_font({}, {})
        donor = fixture_font({0xE0C0: "separator"},
                             {"separator": rectangle(-103, -421, 2047, 1687)}, upm=2048, advance=2048)
        glyph = icons.icon_outline(base, donor, 0xE0C0, 500)
        self.assertEqual((glyph.xMin, glyph.xMax), (-25, 500))
        self.assertEqual((glyph.yMin, glyph.yMax), (-192, 792))

    def test_hourglass_leaves_clearance_on_both_sides(self):
        base = fixture_font({}, {})
        donor = fixture_font({0xF252: "hourglass"},
                             {"hourglass": rectangle(0, 0, 2048, 2048)}, upm=2048, advance=2048)
        glyph = icons.icon_outline(base, donor, 0xF252, 500)
        self.assertEqual((glyph.xMin, glyph.xMax), (25, 475))
        self.assertEqual((glyph.yMin, glyph.yMax), (75, 525))

    def test_document_icon_keeps_its_proportions_with_clearance(self):
        base = fixture_font({}, {})
        donor = fixture_font({0xF0219: "document"},
                             {"document": rectangle(-80, 100, 1200, 740)}, upm=2048, advance=2048)
        glyph = icons.icon_outline(base, donor, 0xF0219, 500)
        self.assertEqual((glyph.xMin, glyph.xMax), (25, 475))
        self.assertEqual(glyph.yMax - glyph.yMin, 225)

    def test_clock_widens_the_rim_and_hands_within_the_cell(self):
        pen = TTGlyphPen(None)
        for points in (
            ((0, 0), (500, 0), (500, 500), (0, 500)),
            ((50, 50), (50, 450), (450, 450), (450, 50)),
            ((200, 160), (300, 160), (300, 340), (200, 340)),
        ):
            pen.moveTo(points[0])
            for point in points[1:]:
                pen.lineTo(point)
            pen.closePath()
        base = fixture_font({}, {})
        donor = fixture_font({0xF43A: "oct-clock"}, {"oct-clock": pen.glyph()})
        source = donor["glyf"]["oct-clock"]
        coordinates = list(source.coordinates)

        glyph = icons.icon_outline(base, donor, 0xF43A, 500)

        self.assertEqual((glyph.xMin, glyph.xMax), (35, 465))
        self.assertEqual(glyph.endPtsOfContours, [3, 7, 11])
        self.assertEqual(list(glyph.coordinates[4:8]), [(102, 152), (102, 448), (398, 448), (398, 152)])
        self.assertEqual(list(glyph.coordinates[8:12]), [(196, 203), (304, 203), (304, 397), (196, 397)])
        self.assertEqual(list(source.coordinates), coordinates)

    def test_small_wordmarks_gain_height_and_keep_cell_clearance(self):
        base = fixture_font({}, {})
        donor = fixture_font({0xE859: "oracle", 0xEF40: "dhl"},
                             {"oracle": rectangle(0, 0, 500, 70), "dhl": rectangle(0, 0, 500, 75)})
        for codepoint, height in ((0xE859, 210), (0xEF40, 175)):
            with self.subTest(codepoint=codepoint):
                glyph = icons.icon_outline(base, donor, codepoint, 500)
                self.assertEqual((glyph.xMin, glyph.xMax), (10, 490))
                self.assertEqual(glyph.yMax - glyph.yMin, height)
                self.assertAlmostEqual((glyph.yMax + glyph.yMin) / 2, 300, delta=0.5)

    def test_small_icon_thickens_strokes_and_keeps_the_counter(self):
        pen = TTGlyphPen(None)
        for points in (
            ((0, 0), (0, 400), (500, 400), (500, 0)),
            ((50, 50), (450, 50), (450, 350), (50, 350)),
        ):
            pen.moveTo(points[0])
            for point in points[1:]:
                pen.lineTo(point)
            pen.closePath()
        base = fixture_font({}, {})
        donor = fixture_font({0xE905: "detaspace"}, {"detaspace": pen.glyph()})
        glyph = icons.icon_outline(base, donor, 0xE905, 500)
        hole = glyph.coordinates[4:]
        self.assertEqual((glyph.xMin, glyph.xMax), (10, 490))
        self.assertEqual((glyph.yMin, glyph.yMax), (94, 506))
        self.assertGreater(min(y for _, y in hole), 150)
        self.assertLess(max(y for _, y in hole), 450)

    def test_replacing_powerline_status_leaves_shared_glyph_untouched(self):
        cp = 0xE0A0
        base = fixture_font({cp: "branch", 0x41: "branch", ord("한"): "reference",
                             0x10000: "reference"},
                            {"branch": rectangle(-40, 0, 520, 400),
                             "reference": rectangle(0, 0, 500, 400)})
        icons.append_icons(base, None, {cp}, 500, 65535)
        for table in optimize.unicode_tables(base):
            self.assertEqual(table.cmap[0x41], "branch")
            self.assertNotEqual(table.cmap[cp], "branch")
            name = table.cmap[cp]
            self.assertEqual(base["hmtx"].metrics[name], (500, 25))
            self.assertEqual(base["glyf"][name].xMax, 475)
        self.assertEqual(base["glyf"]["branch"].xMin, -40)

    def test_powerline_diagonal_only_moves_the_outside_corner(self):
        cp = 0xE0B9
        pen = TTGlyphPen(None)
        pen.moveTo((0, 800))
        pen.lineTo((500, -200))
        pen.lineTo((423, -226))
        pen.lineTo((-77, 774))
        pen.closePath()
        base = fixture_font({cp: "separator"}, {"separator": pen.glyph()})
        glyph = icons.icon_outline(base, None, cp, 500)
        self.assertEqual(list(glyph.coordinates), [(0, 800), (500, -200), (423, -192), (-77, 774)])

    def test_only_confirmed_codicon_can_be_blank(self):
        base = fixture_font({}, {})
        donor = fixture_font({0xEC03: "cod-blank", 0xE000: "empty"},
                             {name: TTGlyphPen(None).glyph() for name in ("cod-blank", "empty")})
        self.assertEqual(icons.icon_outline(base, donor, 0xEC03, 500).numberOfContours, 0)
        with self.assertRaisesRegex(RuntimeError, "Unexpected blank donor icon U\\+E000"):
            icons.icon_outline(base, donor, 0xE000, 500)


if __name__ == "__main__":
    unittest.main()
