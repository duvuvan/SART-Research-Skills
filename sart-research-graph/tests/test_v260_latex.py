from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import compile_latex
import latex_render


class LatexRenderTests(unittest.TestCase):
    def test_frontmatter_metadata(self):
        metadata, body = latex_render.parse_frontmatter("---\ntitle: Test Paper\nauthors: [A. One, B. Two]\nkeywords: [alpha, beta]\n---\n# Introduction")
        self.assertEqual(metadata["title"], "Test Paper")
        self.assertEqual(metadata["authors"], ["A. One", "B. Two"])
        self.assertIn("Introduction", body)

    def test_inline_citation_link_and_emphasis(self):
        rendered = latex_render.inline_latex("See [@Smith2025; @Jones2026], **important**, and [source](https://example.test/a_b).")
        self.assertIn(r"\cite{Smith2025,Jones2026}", rendered)
        self.assertIn(r"\textbf{important}", rendered)
        self.assertIn(r"\href{https://example.test/a\_b}{source}", rendered)

    def test_markdown_table(self):
        rendered = latex_render.markdown_body("| Item | Value |\n|---|---|\n| A | 1 |")
        self.assertIn(r"\begin{tabularx}", rendered)
        self.assertIn(r"\toprule", rendered)
        self.assertNotIn("---", rendered)

    def test_achemso_profile(self):
        tex, settings = latex_render.render("# Results\nText.", profile_name="achemso", title="Chemical Study", authors=["A. Author"])
        self.assertIn(r"\documentclass[journal=ancac3,manuscript=article]{achemso}", tex)
        self.assertEqual(settings["citation_style"], "achemso")

    def test_biber_bibliography(self):
        tex, settings = latex_render.render("Claim [@Ref1].", bibliography="references.bib")
        self.assertIn(r"\addbibresource{references.bib}", tex)
        self.assertIn(r"\printbibliography", tex)
        self.assertEqual(settings["bibliography_engine"], "biber")

    def test_profiles_json(self):
        profiles = latex_render.load_profiles()
        self.assertEqual(set(profiles), {"article", "apa7", "ieee", "elsevier", "acm", "achemso"})


class LatexBuildTests(unittest.TestCase):
    def test_log_findings(self):
        findings = compile_latex.parse_log("LaTeX Warning: Citation `X' undefined.\nOverfull \\hbox (2.0pt too wide)\n! Undefined control sequence.")
        self.assertGreaterEqual(findings["undefined_citations"], 1)
        self.assertEqual(findings["overfull_boxes"], 1)
        self.assertEqual(findings["errors"], 1)

    def test_bibliography_detection(self):
        self.assertEqual(compile_latex.detect_bibliography_engine(r"\addbibresource{x.bib}", "auto"), "biber")
        self.assertEqual(compile_latex.detect_bibliography_engine(r"\bibliography{x}", "auto"), "bibtex")
        self.assertEqual(compile_latex.detect_bibliography_engine("text", "auto"), "none")

    def test_schema_asset_is_valid_json(self):
        payload = json.loads((ROOT / "shared" / "schemas" / "latex-build.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(payload["properties"]["schema"]["const"], "sart-latex-build-v1")

    def test_completed_build_report_is_meaningful_for_gate(self):
        import pipeline_gate
        import tempfile
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "build.json"
            path.write_text(json.dumps({"schema": "sart-latex-build-v1", "status": "completed", "passed": True}), encoding="utf-8")
            self.assertTrue(pipeline_gate.meaningful(path))


if __name__ == "__main__":
    unittest.main()
