import unittest
from io import BytesIO
from pathlib import Path
import sys

from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import font_audit, icons, optimize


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

    def test_only_confirmed_codicon_can_be_blank(self):
        base = fixture_font({}, {})
        donor = fixture_font({0xEC03: "cod-blank", 0xE000: "empty"},
                             {name: TTGlyphPen(None).glyph() for name in ("cod-blank", "empty")})
        self.assertEqual(icons.icon_outline(base, donor, 0xEC03, 500).numberOfContours, 0)
        with self.assertRaisesRegex(RuntimeError, "Unexpected blank donor icon U\\+E000"):
            icons.icon_outline(base, donor, 0xE000, 500)


if __name__ == "__main__":
    unittest.main()
