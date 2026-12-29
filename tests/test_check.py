"""Regression coverage for the offline editorial cue scanner."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import check


class ReviewCues(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)

    def test_bilingual_and_context(self):
        path = self.root / "paper.txt"
        path.write_text("按要求完成作业。可能在一定程度上改善。\n"
                        "As requested this homework may possibly help.\n"
                        "作业调度。Random assignment. 无显著差异。\n"
                        "We do not claim causation.", encoding="utf8")
        original = path.read_bytes()
        hits = list(check.scan(path))
        self.assertTrue(all(len(hit) == 4 for hit in hits))
        terms = {hit[2] for hit in hits}
        self.assertTrue({"按要求", "可能在一定程度上", "As requested", "homework",
                         "may possibly", "We do not claim"} <= terms)
        # Cues can be legitimate. The scanner never applies changes.
        self.assertIn("无显著差异", path.read_text(encoding="utf8"))
        self.assertEqual(original, path.read_bytes())

    def test_native_charts_and_docx(self):
        chart = ('<c:chartSpace xmlns:c="chart" xmlns:a="drawing">'
                 '<c:title><a:p><a:r><a:t>最终</a:t></a:r><a:r><a:t>版</a:t></a:r></a:p></c:title>'
                 '<c:ser><c:tx><c:strRef><c:f>TODO!$A$1</c:f>'
                 '<c:strCache><c:pt><c:v>grading criteria</c:v></c:pt></c:strCache>'
                 '</c:strRef></c:tx></c:ser></c:chartSpace>')
        for prefix, ext in (("word", ".docx"), ("ppt", ".pptx"), ("xl", ".xlsx")):
            with self.subTest(ext=ext):
                path = self.root / ("paper" + ext)
                with zipfile.ZipFile(path, "w") as package:
                    package.writestr(prefix + "/charts/chart1.xml", chart)
                    if ext == ".docx":
                        package.writestr("word/document.xml",
                                         '<doc><p><r><t>作</t></r><r><t>业</t></r>'
                                         '<instrText>TODO</instrText><oMath><t>TODO</t></oMath>'
                                         '</p><shape descr="rubric"/></doc>')
                        package.writestr("word/header1.xml", "<hdr><p>as requested</p></hdr>")
                hits = list(check.scan(path))
                labels = [hit[2] for hit in hits if "/charts/" in hit[0]]
                self.assertEqual(labels, ["最终版", "grading criteria"])
                self.assertNotIn("TODO", [hit[2] for hit in hits])
                if ext == ".docx":
                    self.assertTrue({"作业", "rubric", "as requested"} <= {hit[2] for hit in hits})

    def test_xlsx_shared_inline_and_formulas(self):
        path = self.root / "tables.xlsx"
        with zipfile.ZipFile(path, "w") as package:
            package.writestr("xl/sharedStrings.xml", '<sst><si><r><t>上一</t></r>'
                             '<r><t>轮</t></r></si><si><t>待补</t></si></sst>')
            package.writestr("xl/worksheets/sheet1.xml",
                             '<worksheet><sheetData><row><c r="A1" t="s"><v>0</v></c>'
                             '<c r="D2" t="inlineStr"><is><t>老师</t></is></c>'
                             '<c r="A3"><f>TODO</f><v>1</v></c></row></sheetData></worksheet>')
        self.assertEqual({(hit[0].split("@")[-1], hit[2]) for hit in check.scan(path)},
                         {("A1", "上一轮"), ("D2", "老师"), ("unreferenced[1]", "待补")})

    def test_code_and_formula_boundaries(self):
        data = {
            ".md": "```python\nTODO\n```\n`TODO` as requested",
            ".tex": "\\begin{equation}\nTODO\n\\end{equation}\n$TODO$ as requested",
            ".csv": "=TODO,as requested",
        }
        for ext, content in data.items():
            path = self.root / ("draft" + ext)
            path.write_text(content, encoding="utf8")
            self.assertEqual([hit[2] for hit in check.scan(path)], ["as requested"])

    def test_cli_and_errors(self):
        path = self.root / "figure.svg"
        path.write_text('<svg><title>previous draft</title><text>作<tspan>业</tspan></text></svg>',
                        encoding="utf8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(check.main([str(path)]), 0)
        self.assertIn("2 candidates, manual review required", out.getvalue())
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(check.main(["--json", str(path), str(self.root / "missing.txt")]), 1)
        first, last = json.loads(out.getvalue())
        self.assertEqual(first["hits"][0]["term"], "previous draft")
        self.assertIn("error", last)


if __name__ == "__main__":
    unittest.main()
