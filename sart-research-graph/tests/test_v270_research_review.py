from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import deep_research_engine as deep
import reviewer_engine as reviewer
import run_reviewer_team


PROTOCOL = """# Protocol
## Research Question
## Registration
## Deviations
## Eligibility
## Information Sources
## Search
## Selection Process
## Data Collection
## Data Items
## Risk of Bias
## Effect Measure
## Synthesis
## Reporting Bias
## Certainty
"""


class DeepResearchTests(unittest.TestCase):
    def test_valid_protocol_and_reconciled_search(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            protocol = root / "protocol.md"; searches = root / "search.csv"; screening = root / "screening.csv"
            protocol.write_text(PROTOCOL, encoding="utf-8")
            searches.write_text("database,query,date,results\nScopus,test,2026-01-01,2\n", encoding="utf-8")
            screening.write_text("record_id,title,screening_stage,exclusion_reason\nR1,A,identified,\nR2,B,identified,\n", encoding="utf-8")
            result = deep.validate_protocol(protocol, searches, screening)
            self.assertTrue(result["passed"])

    def test_excluded_record_requires_reason(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            protocol = root / "protocol.md"; searches = root / "search.csv"; screening = root / "screening.csv"
            protocol.write_text(PROTOCOL, encoding="utf-8")
            searches.write_text("database,query,date,results\nScopus,test,2026-01-01,0\n", encoding="utf-8")
            screening.write_text("record_id,title,screening_stage,exclusion_reason\nR1,A,excluded,\n", encoding="utf-8")
            result = deep.validate_protocol(protocol, searches, screening)
            self.assertFalse(result["passed"])
            self.assertIn("MISSING_EXCLUSION_REASON", {item["code"] for item in result["findings"]})

    def test_deduplicate_by_doi_and_title(self):
        rows = [
            {"record_id": "R1", "title": "A Study of Evidence", "doi": "10.1/ABC"},
            {"record_id": "R2", "title": "Different title", "doi": "https://doi.org/10.1/abc"},
            {"record_id": "R3", "title": "A study of evidnce", "doi": ""},
        ]
        kept, audit = deep.deduplicate(rows, 0.90)
        self.assertEqual(len(kept), 1)
        self.assertEqual({item["reason"] for item in audit}, {"exact_doi", "fuzzy_title"})

    def test_contradiction_inventory(self):
        graph = {"nodes": [{"id": "C1", "type": "Claim", "label": "Claim"}, {"id": "E1", "type": "Evidence", "label": "Support"}, {"id": "E2", "type": "Evidence", "label": "Counter"}], "edges": [{"id": "A", "source": "E1", "target": "C1", "type": "supports", "data": {}}, {"id": "B", "source": "E2", "target": "C1", "type": "contradicts", "data": {}}]}
        result = deep.contradiction_inventory(graph)
        self.assertEqual(result["records"][0]["status"], "contested")

    def test_literature_monitor(self):
        baseline = {"nodes": [{"id": "P1", "type": "Paper", "label": "Old", "data": {"doi": "10.1/a"}}]}
        current = {"nodes": [baseline["nodes"][0], {"id": "P2", "type": "Paper", "label": "New", "data": {"doi": "10.1/b"}}]}
        self.assertEqual(deep.monitor(baseline, current)["summary"]["added"], 1)


class ReviewerV270Tests(unittest.TestCase):
    def test_sprint_contract(self):
        conditions = [{"id": "FC", "severity": "P1", "minimum_count": 1, "reviewer_count": 1}]
        result = reviewer.sprint_contract(2, ["evidence_integrity"], conditions, "full")
        self.assertTrue(result["valid"])
        self.assertTrue(result["blind_precommitment_required"])

    def test_synthesis_preserves_dissent_and_major_decision(self):
        contract = reviewer.sprint_contract(2, ["evidence_integrity"], [{"id": "FC", "severity": "P1", "minimum_count": 1, "reviewer_count": 1}], "full")
        reports = [
            {"reviewer": "evidence", "scores": {"evidence_integrity": 90}, "issues": []},
            {"reviewer": "method", "scores": {"evidence_integrity": 40}, "issues": [{"issue_id": "I1", "severity": "P1", "finding": "Major issue"}]},
        ]
        result = reviewer.synthesize(reports, contract)
        self.assertEqual(result["decision"], "Major Revision")
        self.assertTrue(result["panel_complete"])
        self.assertTrue(result["dissent"])

    def test_resolved_requires_location_and_evidence(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); old = root / "old.json"; new = root / "new.json"
            old.write_text(json.dumps({"issues": [{"issue_id": "R1", "severity": "P1"}]}), encoding="utf-8")
            new.write_text(json.dumps({"issues": [{"issue_id": "R1", "status": "resolved"}]}), encoding="utf-8")
            result = reviewer.rereview(old, new)
            self.assertEqual(result["records"][0]["status"], "partially_resolved")
            self.assertFalse(result["passed"])

    def test_score_trajectory_detects_regression(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "scores.csv"
            path.write_text("round,dimension,score\n1,methodological_rigor,80\n2,methodological_rigor,70\n", encoding="utf-8")
            result = reviewer.score_trajectory(path)
            self.assertFalse(result["passed"])
            self.assertEqual(result["regressions"][0]["delta"], -10)

    def test_calibration_reports_auc_and_balanced_accuracy(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "gold.csv"
            path.write_text("case_id,gold,predicted,score\n1,1,1,0.9\n2,1,1,0.8\n3,0,0,0.2\n4,0,0,0.1\n", encoding="utf-8")
            result = reviewer.calibrate(path)
            self.assertEqual(result["auc"], 1.0)
            self.assertEqual(result["balanced_accuracy"], 1.0)
            self.assertFalse(result["accepted"])

    def test_precommitment_is_explicitly_paper_blind(self):
        prompt = run_reviewer_team.precommitment_system("method", "Methods")
        self.assertIn("paper-blind", prompt)
        self.assertIn("not seen the manuscript", prompt)


if __name__ == "__main__":
    unittest.main()
