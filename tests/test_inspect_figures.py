"""Run with python -B -m unittest discover -s tests -p test_inspect_figures.py."""

import contextlib
import io
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import inspect_figures as check


class TestInspectFigures(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_office_inventory(self):
        for ext, part, xml in (
            ("docx", "word/document.xml", '<w:document xmlns:w="word"><w:tbl/></w:document>'),
            ("pptx", "ppt/slides/slide1.xml", '<sld xmlns:a="drawing"><a:tbl/></sld>'),
            ("xlsx", "xl/tables/table1.xml", '<table xmlns="spreadsheet"/>'),
        ):
            with self.subTest(ext=ext):
                path = self.root / ("sample." + ext)
                prefix = part.split("/")[0]
                with zipfile.ZipFile(path, "w") as z:
                    z.writestr(part, xml)
                    z.writestr(prefix + "/charts/chart1.xml", "<chartSpace/>")
                    z.writestr(prefix + "/charts/style1.xml", "<chartStyle/>")
                    z.writestr(prefix + "/media/item1.png", b"image placeholder")
                    z.writestr(prefix + "/media/movie.mp4", b"media placeholder")
                    z.writestr("_rels/.rels", '<Relationships><Relationship Target="local"/>'
                               '<Relationship Target="https://example.invalid" TargetMode="External"/>'
                               '</Relationships>')
                    if ext == "xlsx":
                        z.writestr("xl/worksheets/sheet1.xml", "<worksheet><sheetData/></worksheet>")
                original = path.read_bytes()
                self.assertEqual(check.inspect(path, 85), dict(native_tables=1, chart_parts=1,
                                                              media_images=1, external_relationships=1))
                self.assertEqual(original, path.read_bytes())

    def test_svg(self):
        path = self.root / "example.svg"
        path.write_text('<svg xmlns:xlink="http://www.w3.org/1999/xlink">'
                        '<text><tspan>x</tspan></text><image href="data:image/png;base64,AA=="/>'
                        '<image xlink:href="images/plot.png"/><use href="#label"/>'
                        '<image href="data:image/svg+xml;base64,AA=="/></svg>', encoding="utf8")
        self.assertEqual(check.inspect(path), dict(text_elements=1, image_elements=3,
                                                   embedded_rasters=1, external_hrefs=1))
        path.write_text('<!DOCTYPE svg [<!ENTITY a "b">]><svg/>', encoding="utf8")
        with self.assertRaises(ValueError):
            check.inspect(path)

    def test_headers_and_cli(self):
        png = self.root / "plot.png"
        jpg = self.root / "photo.JPEG"
        # Minimal headers suffice. The inspector deliberately does not decode pixels.
        png.write_bytes(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + struct.pack(">II", 1000, 400))
        jpg.write_bytes(b"\xff\xd8\xff\xe0\x00\x04AB\xff\xc2\x00\x0b\x08" +
                        struct.pack(">HH", 240, 500) + b"\x01\x01\x11\x00")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check.main([str(png), str(jpg), "--width-mm", "85", "--json"])
        self.assertEqual(code, 0)
        a, b = json.loads(out.getvalue())
        self.assertEqual((a["effective_dpi"], b["effective_dpi"]), (298.82, 149.41))
        self.assertEqual((a["height_px"], b["height_px"]), (400, 240))
        self.assertNotIn("effective_dpi", check.inspect(png))
        jpg.write_bytes(b"invalid")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(check.main([str(jpg), str(png), "--json"]), 1)
        first, second = json.loads(out.getvalue())
        self.assertIn("error", first)
        self.assertEqual(second["width_px"], 1000)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            check.main([str(png), "--width-mm", "0"])


if __name__ == "__main__":
    unittest.main()
