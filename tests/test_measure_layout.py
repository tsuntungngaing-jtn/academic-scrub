"""Use only in-memory PDF fixtures. Run via unittest discovery."""

import contextlib
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import measure_layout as layout


def run_cli(*args):
    stdout, stderr = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
        result = layout.main([str(arg) for arg in args])
    return result, stdout.getvalue(), stderr.getvalue()


class TestOptions(unittest.TestCase):
    def test_page_ranges(self):
        self.assertEqual(list(layout.page_numbers(None, 2)), [1, 2])
        self.assertEqual(layout.page_numbers("3, 1-2,2", 3), [1, 2, 3])
        for spec in ("", "0", "1-0", "-1", "3-2", "4", "1,", "1-999999999", "2.0"):
            with self.subTest(spec=spec), self.assertRaises(ValueError):
                layout.page_numbers(spec, 3)

    def test_subset_prefix(self):
        self.assertEqual(layout.font_name("ABCDEF+MathFont-Bold"), "MathFont-Bold")
        self.assertEqual(layout.font_name("LongName+Regular"), "LongName+Regular")

    def test_missing_optional_dependency(self):
        with patch.object(layout, "pymupdf", None):
            code, out, err = run_cli("private.pdf")
        self.assertNotEqual(code, 0)
        self.assertEqual(out, "")
        self.assertIn("PyMuPDF", err)
        self.assertNotIn("private", err)


@unittest.skipIf(layout.pymupdf is None, "optional PyMuPDF unavailable")
class TestMeasurePDF(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "PrivateFilename.pdf"
        pdf = layout.pymupdf
        with pdf.open() as doc:
            page = doc.new_page(width=300, height=400)
            for y in (35, 65):
                page.insert_text((20, y), "PrivateText", fontsize=10, color=(0, 0, 1))
            page.insert_text((20, 90), "Caption", fontsize=8)
            page.draw_line((20, 120), (180, 120), color=(1, 0, 0), width=0.75)
            doc.new_page(width=100, height=100)
            scan = doc.new_page(width=300, height=400)
            pix = pdf.Pixmap(pdf.csRGB, pdf.IRect(0, 0, 20, 10), False)
            pix.clear_with(150)
            scan.insert_image((20, 30, 220, 130), pixmap=pix)
            scan.set_rotation(90)
            doc.new_page(width=90, height=120)
            doc.save(str(self.source))

    def test_styles_images_and_no_source_text(self):
        before = self.source.read_bytes()
        code, out, err = run_cli(self.source, "--pages", "1,3-4")
        self.assertEqual((code, err), (0, ""))
        for private in ("PrivateFilename", "PrivateText", "Caption", self.source.parent.name):
            self.assertNotIn(private, out)
        stats = json.loads(out)
        self.assertEqual(stats["sha256"], hashlib.sha256(before).hexdigest())
        self.assertEqual(stats["page_count"], 4)
        self.assertEqual([p["page"] for p in stats["pages"]], [1, 3, 4])
        page, scan, blank = stats["pages"]
        body, caption = page["text_styles"]
        self.assertEqual(body["font"], "Helvetica")
        self.assertEqual((body["size_pt"], body["color"]), (10, "#0000FF"))
        self.assertEqual((body["characters"], body["spans"]), (22, 2))
        self.assertLess(body["first_bbox_pt"][1], body["last_bbox_pt"][1])
        self.assertEqual(caption["size_pt"], 8)
        self.assertEqual(page["vector_styles"], [
            dict(width_pt=0.75, stroke="#FF0000", fill=None, paths=1)])
        self.assertEqual((scan["rotation_deg"], scan["width_pt"], scan["height_pt"]),
                         (90, 400, 300))
        self.assertEqual(scan["images"], [
            dict(width_px=20, height_px=10, bbox_pt=[270, 20, 370, 220],
                 intersects_page=True)])
        self.assertEqual(scan["text_styles"], [])
        self.assertEqual(blank["text_styles"], [])
        self.assertEqual(blank["images"], [])
        self.assertEqual(before, self.source.read_bytes())

    def test_off_page_and_partial_images(self):
        pdf = layout.pymupdf
        with pdf.open() as doc:
            page = doc.new_page(width=200, height=200)
            pix = pdf.Pixmap(pdf.csRGB, pdf.IRect(0, 0, 10, 10), False)
            pix.clear_with(140)
            page.insert_image((20, 20, 40, 40), pixmap=pix)
            page.insert_image((80, 80, 120, 120), pixmap=pix)
            page.set_cropbox(pdf.Rect(100, 100, 200, 200))
            images = layout.measure_page(page)["images"]
            self.assertEqual([i["intersects_page"] for i in images], [False, True])

    def test_output_is_exclusive(self):
        before = self.source.read_bytes()
        target = self.source.with_suffix(".json")
        self.assertEqual(run_cli(self.source, "--output", target), (0, "", ""))
        self.assertEqual(len(json.loads(target.read_text(encoding="utf-8"))["pages"]), 4)
        for name in (target, self.source):
            code, out, err = run_cli(self.source, "--output", name)
            self.assertNotEqual(code, 0)
            self.assertEqual(out, "")
            self.assertNotIn("PrivateFilename", err)
        self.assertEqual(before, self.source.read_bytes())

    def test_bad_input_does_not_write_measurements(self):
        target = self.source.with_suffix(".json")
        invalid = self.source.with_name("PrivateInvalid.pdf")
        invalid.write_bytes(b"This is not a PDF")
        for args in ((self.source, "--pages", "1,5"), (invalid,), ("PrivateMissingFile.pdf",)):
            code, out, err = run_cli(*args, "--output", target)
            self.assertNotEqual(code, 0)
            self.assertEqual(out, "")
            self.assertNotIn("Private", err)
            self.assertFalse(target.exists())
