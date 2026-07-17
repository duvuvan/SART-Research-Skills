from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import audit_claim_faithfulness as faith
import experiment_reproducibility as repro
import pipeline_gate
import reviewer_engine
import systematic_review
import verify_citations
import verify_figure_table_fidelity as fidelity
import audit_data_integrity
import format_manuscript
import generate_disclosure
import suite_router


class SystematicReviewTests(unittest.TestCase):
    def test_prisma_counts(self):
        rows = [
            {"screening_stage": "included", "included": "yes", "duplicate": "no", "database": "A"},
            {"screening_stage": "excluded", "included": "no", "duplicate": "yes", "database": "B", "exclusion_reason": "wrong population"},
        ]
        result = systematic_review.prisma_summary(rows)
        self.assertEqual(result["records"], 2)
        self.assertEqual(result["included"], 1)
        self.assertEqual(result["duplicates_removed"], 1)

    def test_random_effects(self):
        result = systematic_review.meta_analysis([
            {"study_id": "A", "effect": "0.2", "se": "0.1"},
            {"study_id": "B", "effect": "0.4", "se": "0.2"},
        ])
        self.assertEqual(result["k"], 2)
        self.assertEqual(result["status"], "computed")
        self.assertGreater(result["random_effect"]["estimate"], 0.2)
        self.assertLess(result["random_effect"]["estimate"], 0.4)

    def test_risk_of_bias_domains(self):
        result = systematic_review.risk_of_bias_summary([{"study_id": "A", "selection": "low", "reporting": "high"}])
        self.assertEqual(result["domains"]["selection"]["low"], 1)


class CitationTests(unittest.TestCase):
    def test_normalize_doi(self):
        self.assertEqual(verify_citations.normalize_doi("https://doi.org/10.1000/ABC"), "10.1000/abc")


class FaithfulnessTests(unittest.TestCase):
    def test_local_locator_support(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "paper.md").write_text("# Results\nMethod A significantly reduced measurement uncertainty in the validation study.", encoding="utf-8")
            graph = {
                "nodes": [
                    {"id": "E1", "type": "Evidence", "label": "Method A reduced measurement uncertainty", "data": {"source_file": "paper.md"}},
                    {"id": "C1", "type": "Claim", "label": "Method A reduced measurement uncertainty", "data": {}},
                ],
                "edges": [{"id": "R1", "source": "E1", "target": "C1", "type": "supports", "data": {"location": "Results", "evidence": "Method A reduced measurement uncertainty"}}],
            }
            result = faith.audit(graph, root, 0.3)
            self.assertEqual(result["records"][0]["status"], "locator_supported")

    def test_anchorless_is_terminal(self):
        graph = {"nodes": [{"id": "E", "type": "Evidence", "label": "x", "data": {}}, {"id": "C", "type": "Claim", "label": "x", "data": {}}], "edges": [{"id": "R", "source": "E", "target": "C", "type": "supports", "data": {}}]}
        result = faith.audit(graph, Path("."), 0.3)
        self.assertEqual(result["summary"]["terminal_findings"], 1)

    def test_unlinked_source_is_terminal(self):
        graph = {"nodes": [{"id": "E", "type": "Evidence", "label": "evidence", "data": {}}, {"id": "C", "type": "Claim", "label": "claim", "data": {}}], "edges": [{"id": "R", "source": "E", "target": "C", "type": "supports", "data": {"location": "p. 1"}}]}
        result = faith.audit(graph, Path("."), 0.3)
        self.assertEqual(result["summary"]["terminal_findings"], 1)


class ReproducibilityTests(unittest.TestCase):
    def test_lock_and_drift(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "data.csv").write_text("x\n1\n", encoding="utf-8")
            manifest = {"declaration": "experiments_declared", "experiments": [{"experiment_id": "EX1", "data_files": ["data.csv"], "code_files": [], "output_files": [], "command": "python run.py", "planned_vs_executed": [], "known_limitations": []}]}
            lock = repro.build_lock(root, manifest)
            self.assertEqual(lock["status"], "locked")
            self.assertTrue(repro.verify_lock(root, lock)["passed"])
            (root / "data.csv").write_text("x\n2\n", encoding="utf-8")
            self.assertFalse(repro.verify_lock(root, lock)["passed"])


class PipelineTests(unittest.TestCase):
    def test_intake_gate(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for relative in pipeline_gate.REQUIREMENTS["intake"]:
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("Defined content", encoding="utf-8")
            self.assertTrue(pipeline_gate.evaluate(root, "intake")["passed"])

    def test_empty_required_file_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertFalse(pipeline_gate.evaluate(Path(temp), "intake")["passed"])

    def test_pending_approval_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "approval.md"
            path.write_text("# Approval\n\nStatus: pending\n", encoding="utf-8")
            self.assertFalse(pipeline_gate.meaningful(path))

    def test_final_gate_requires_data_audit_when_data_exists(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            data = root / "01_Data" / "raw" / "data.csv"
            data.parent.mkdir(parents=True)
            data.write_text("id,value\nA,1\n", encoding="utf-8")
            result = pipeline_gate.evaluate(root, "final_integrity")
            conditional = [item for item in result["checks"] if item.get("conditional") == "project data files exist"]
            self.assertEqual(len(conditional), 1)
            self.assertFalse(conditional[0]["passed"])


class FidelityTests(unittest.TestCase):
    def test_artifact_lineage(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for name in ("figure.png", "data.csv", "plot.py"):
                (root / name).write_bytes(b"content")
            manifest = {"artifacts": [{"artifact_id": "F1", "type": "figure", "path": "figure.png", "source_data": ["data.csv"], "source_code": ["plot.py"], "claim_ids": ["C1"], "caption": "A caption", "interpretation": "An interpretation"}]}
            graph = {"nodes": [{"id": "C1", "type": "Claim"}]}
            self.assertTrue(fidelity.audit(root, manifest, graph)["passed"])


class ReviewerTests(unittest.TestCase):
    def test_prepare_has_seven_personas(self):
        self.assertEqual(len(reviewer_engine.prepare(Path("paper.md"), None)["personas"]), 7)

    def test_rereview_detects_new_risk(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            old = root / "old.json"; new = root / "new.json"
            old.write_text(json.dumps({"issues": [{"issue_id": "R1", "severity": "P1"}]}), encoding="utf-8")
            new.write_text(json.dumps({"issues": [{"issue_id": "R1", "status": "resolved"}, {"issue_id": "R2", "status": "open"}]}), encoding="utf-8")
            self.assertFalse(reviewer_engine.rereview(old, new)["passed"])


class SuiteV251Tests(unittest.TestCase):
    def test_router_selects_systematic_review(self):
        registry = json.loads((ROOT / "shared" / "router_registry.json").read_text(encoding="utf-8"))
        component, mode, _ = suite_router.route("Run a PRISMA systematic review and meta-analysis", registry)
        self.assertEqual(component, "sart-deep-research")
        self.assertEqual(mode, "systematic-review")

    def test_basic_latex(self):
        result = format_manuscript.basic_latex("# Results\nA & B")
        self.assertIn(r"\section{Results}", result)
        self.assertIn(r"A \& B", result)

    def test_disclosure_render(self):
        result = generate_disclosure.render({"venue": "Journal", "policy_url": "https://example.test", "ai_tools": ["Tool A"], "uses": ["language editing"], "human_verification": ["authors checked all claims"]})
        self.assertIn("Tool A", result)
        self.assertIn("authors checked all claims", result)

    def test_data_integrity_detects_duplicate_key(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "data.csv"
            path.write_text("id,value\nA,1\nA,2\n", encoding="utf-8")
            result = audit_data_integrity.audit_csv(path, ["id"], ["value"])
            self.assertFalse(result["passed"])
            self.assertEqual(result["duplicate_keys"], 1)

    def test_shared_json_is_valid(self):
        for path in (ROOT / "shared").rglob("*.json"):
            self.assertIsInstance(json.loads(path.read_text(encoding="utf-8")), (dict, list))


if __name__ == "__main__":
    unittest.main()
