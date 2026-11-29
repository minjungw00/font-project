import unittest
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from fontTools.ttLib import TTFont, newTable

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import package_preview, project


class ProjectTests(unittest.TestCase):
    def test_private_use_ranges(self):
        for cp in (0xE000, 0xF8FF, 0xF0000, 0xFFFFD, 0x100000, 0x10FFFD):
            self.assertTrue(project.is_pua(cp))
        for cp in (0x41, 0xAC00, 0x4E00, 0xFFFFE, 0x10FFFF):
            self.assertFalse(project.is_pua(cp))

    def test_material_range_and_required_icons(self):
        for cp in (0xF0001, 0xF0372, 0xF111B, 0xF1AF0):
            self.assertTrue(project.is_mdi(cp))
        for cp in (0xE000, 0xF0000, 0xF1AF1):
            self.assertFalse(project.is_mdi(cp))
        expected = {ord(c) for c in "󰈙󰍲󰕈󰐿󰣭󰀵󰌽󰣨󰣛󰣇󰣚󱄛"}
        self.assertEqual(expected, {int(x, 16) for x in project.CONFIG["required_icons"]})

    def test_source_lock(self):
        self.assertEqual(set(project.LOCK), {"sarasa", "symbols"})
        for spec in project.LOCK.values():
            self.assertRegex(spec["sha256"], r"^[0-9a-f]{64}$")
            self.assertIn(spec["archive"], spec["url"])

    def test_name_normalization(self):
        self.assertEqual(project.normalized("Sarasa Fixed J Bold Italic"),
                         project.normalized("SarasaFixedJ-BoldItalic"))

    def test_font_metadata_adds_reserved_name_and_preserves_copyright(self):
        font = TTFont()
        font["name"] = newTable("name")
        font["head"] = newTable("head")
        names = font["name"]
        names.setName("Original copyright", 0, 3, 1, 0x409)
        names.setName("原著作者の著作権表示", 0, 3, 1, 0x411)

        project.set_font_metadata(font, "Regular")

        self.assertEqual(names.getBestFamilyName(), "Munsa Mono")
        self.assertEqual(names.getDebugName(0), "Original copyright\n" + project.FONT_NOTICE)
        self.assertEqual(names.getName(0, 3, 1, 0x411).toUnicode(),
                         "原著作者の著作権表示\n" + project.FONT_NOTICE)
        notice, upstream_text = names.getDebugName(13).split("\n", 1)
        self.assertEqual(notice, 'Copyright (c) 2026 minjungw00, with Reserved Font Name "Munsa".')
        self.assertEqual(upstream_text, project.SARASA_LICENSE.read_text(encoding="utf-8"))
        self.assertIn("Reserved Font Name 'Source'", upstream_text)

    def test_font_version_metadata_distinguishes_the_previous_release(self):
        font = TTFont()
        font["name"] = newTable("name")
        font["head"] = newTable("head")
        project.set_font_metadata(font, "Regular")

        self.assertRegex(font["name"].getDebugName(5), r"^Version [0-9]+\.[0-9]+$")
        self.assertGreater(font["head"].fontRevision, 34.090087890625)
        self.assertEqual(project.current_metadata_errors(font), [])

        font["name"].setName("Version 0.0.1", 5, 3, 1, 0x409)
        font["head"].fontRevision = 34.090087890625
        self.assertEqual(project.current_metadata_errors(font), [
            "Unexpected OpenType version string",
            "Unexpected TrueType font revision",
        ])

    def test_opentype_limit(self):
        self.assertEqual(project.MAX_GLYPHS, 65535)

    def test_preview_archive_has_stable_order_and_timestamps(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "a").write_bytes(b"first")
            (root / "b").write_bytes(b"second")
            files = {"z.txt": root / "b", "a.txt": root / "a"}
            package_preview.write_archive(root / "first.zip", files)
            package_preview.write_archive(root / "second.zip", dict(reversed(files.items())))
            self.assertEqual((root / "first.zip").read_bytes(), (root / "second.zip").read_bytes())
            with ZipFile(root / "first.zip") as archive:
                self.assertEqual(archive.namelist(), ["a.txt", "z.txt"])
                self.assertEqual(archive.getinfo("a.txt").date_time, (1980, 1, 1, 0, 0, 0))
                self.assertEqual(archive.read("z.txt"), b"second")


if __name__ == "__main__":
    unittest.main()
