from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import claim_integrity_v2
import claim_provenance_v3
import pipeline_gate
import verify_citations


def complete_audit(statement_id: str, citation_key: str = "Smith2024", relation: str = "supports", verdict: str = "supported") -> dict:
    return {
        "schema": "sart-claim-integrity-audit-v2",
        "records": [
            {
                "claim_id": "C-001",
                "subclaim_id": "C-001.1",
                "evidence_link_id": "EL-001",
                "claim_text": "Method A improved recovery in matrix X.",
                "importance": "major",
                "claim_type": "result",
                "manuscript_statement_id": statement_id,
                "source_id": "P-Smith2024",
                "source_title": "Recovery study",
                "source_type": "primary article",
                "source_file": "smith.md",
                "source_sha256": "a" * 64,
                "source_identity_review": "manually_verified",
                "source_identity_reviewer": "test-reviewer",
                "source_identity_rationale": "Synthetic source identity checked against the fixture.",
                "locator": "page 4",
                "locator_status": "located",
                "locator_excerpt_sha256": "b" * 64,
                "citation_keys": [citation_key],
                "citation_role": "supports_result",
                "intended_relation": relation,
                "semantic": {"valid": True, "verdict": verdict, "evidence_spans": ["Method A improved recovery in matrix X"], "confidence": 0.95, "dimension_checks": {key: "not_applicable" for key in claim_provenance_v3.REQUIRED_DIMENSIONS}},
                "negative_constraints": [],
                "terminal_findings": [],
            }
        ],
        "uncited_assertions": [],
    }


class ManuscriptMappingTests(unittest.TestCase):
    def test_scan_preserves_section_statement_and_citation(self):
        payload = claim_provenance_v3.scan_manuscript("# Results\n\nMethod A improved recovery in matrix X [@Smith2024].", "draft.md")
        self.assertEqual(payload["summary"]["statements"], 1)
        statement = payload["statements"][0]
        self.assertEqual(statement["section_path"], ["Results"])
        self.assertEqual(statement["citation_markers"][0]["keys"], ["smith2024"])

    def test_complete_chain_is_gate_ready(self):
        manuscript = claim_provenance_v3.scan_manuscript("# Results\n\nMethod A improved recovery in matrix X [@Smith2024].", "draft.md")
        audit = complete_audit(manuscript["statements"][0]["statement_id"])
        result = claim_provenance_v3.build_bundle(manuscript, audit)
        self.assertTrue(result["gate_ready"], result["findings"])
        self.assertEqual(result["metrics"]["end_to_end_traceability"], 1.0)
        node_types = {node["type"] for node in result["graph"]["nodes"]}
        self.assertTrue({"ManuscriptStatement", "Claim", "EvidenceSpan", "CitationAct", "Paper"} <= node_types)

    def test_wrong_or_missing_statement_citation_blocks(self):
        manuscript = claim_provenance_v3.scan_manuscript("# Results\n\nMethod A improved recovery in matrix X [@Other2024].", "draft.md")
        audit = complete_audit(manuscript["statements"][0]["statement_id"])
        result = claim_provenance_v3.build_bundle(manuscript, audit)
        codes = {row["code"] for row in result["findings"]}
        self.assertFalse(result["passed"])
        self.assertIn("citation_marker_not_found_at_statement", codes)
        self.assertIn("citation_without_claim_evidence_mapping", codes)

    def test_declared_counter_evidence_accepts_contradicted_verdict(self):
        manuscript = claim_provenance_v3.scan_manuscript("# Discussion\n\nMethod A improved recovery in matrix X [@Smith2024].", "draft.md")
        audit = complete_audit(manuscript["statements"][0]["statement_id"], relation="contradicts", verdict="contradicted")
        result = claim_provenance_v3.build_bundle(manuscript, audit)
        self.assertTrue(result["ledger"][0]["relation_passes"])
        self.assertIn("claim_without_passing_support", {row["code"] for row in result["findings"]})

    def test_major_claim_requires_dimension_checks(self):
        manuscript = claim_provenance_v3.scan_manuscript("# Results\n\nMethod A improved recovery in matrix X [@Smith2024].", "draft.md")
        audit = complete_audit(manuscript["statements"][0]["statement_id"])
        audit["records"][0]["semantic"].pop("dimension_checks")
        result = claim_provenance_v3.build_bundle(manuscript, audit)
        self.assertIn("semantic_dimension_checks_incomplete", {row["code"] for row in result["findings"]})
        self.assertFalse(result["gate_ready"])

    def test_external_source_requires_identity_disposition(self):
        manuscript = claim_provenance_v3.scan_manuscript("# Results\n\nMethod A improved recovery in matrix X [@Smith2024].", "draft.md")
        audit = complete_audit(manuscript["statements"][0]["statement_id"])
        for key in ("source_identity_review", "source_identity_reviewer", "source_identity_rationale"):
            audit["records"][0].pop(key)
        result = claim_provenance_v3.build_bundle(manuscript, audit)
        self.assertIn("source_identity_not_verified", {row["code"] for row in result["findings"]})

    def test_partial_support_must_be_applied_to_manuscript(self):
        manuscript = claim_provenance_v3.scan_manuscript("# Results\n\nMethod A improved recovery in matrix X [@Smith2024].", "draft.md")
        audit = complete_audit(manuscript["statements"][0]["statement_id"], verdict="partially_supported")
        audit["records"][0]["semantic"]["qualified_claim"] = "Method A may improve recovery in one tested matrix."
        result = claim_provenance_v3.build_bundle(manuscript, audit)
        self.assertIn("partial_support_not_applied_to_manuscript", {row["code"] for row in result["findings"]})


class MultiEvidenceTests(unittest.TestCase):
    def test_claim_integrity_audits_multiple_evidence_links(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "a.md").write_text("Method A improved recovery.", encoding="utf-8")
            (root / "b.md").write_text("Method A did not improve recovery.", encoding="utf-8")
            claims = {
                "claims": [
                    {
                        "claim_id": "C-1",
                        "text": "Method A improved recovery.",
                        "evidence_links": [
                            {"evidence_link_id": "EL-1", "source_file": "a.md", "locator": "line 1", "intended_relation": "supports"},
                            {"evidence_link_id": "EL-2", "source_file": "b.md", "locator": "line 1", "intended_relation": "contradicts"},
                        ],
                    }
                ]
            }
            judgments = {
                "EL-1": {"verdict": "supported", "rationale": "Direct support.", "evidence_spans": ["Method A improved recovery"], "violated_constraints": [], "judge": "reviewer", "confidence": 1, "locator_excerpt_sha256": claim_integrity_v2.sha256_text("Method A improved recovery.")},
                "EL-2": {"verdict": "contradicted", "rationale": "Direct counter-evidence.", "evidence_spans": ["did not improve recovery"], "violated_constraints": [], "judge": "reviewer", "confidence": 1, "locator_excerpt_sha256": claim_integrity_v2.sha256_text("Method A did not improve recovery.")},
            }
            result = claim_integrity_v2.audit_claims(claims, root, judgments, None, True, "", "", "", False, 10)
            self.assertTrue(result["gate_ready"], result["terminal_findings"])
            self.assertEqual(result["summary"]["atomic_units"], 1)
            self.assertEqual(result["summary"]["evidence_links"], 2)


class CitationIdentityTests(unittest.TestCase):
    def test_title_similarity_detects_wrong_real_record(self):
        self.assertGreater(verify_citations.title_similarity("Heavy metal proficiency testing", "Heavy-metal proficiency testing study"), 0.75)
        self.assertLess(verify_citations.title_similarity("Heavy metal proficiency testing", "Neural language model compression"), 0.2)

    def test_crossref_retraction_metadata_is_preserved(self):
        payload = {"message": {"title": ["Study"], "DOI": "10.1/test", "published": {"date-parts": [[2024]]}, "update-to": [{"type": "retraction", "label": "Retraction"}]}}
        result = verify_citations.provider_metadata("crossref", payload)
        self.assertTrue(result["is_retracted"])
        self.assertEqual(result["resolved_year"], 2024)

    def test_provider_metadata_tolerates_null_identifiers_and_empty_dates(self):
        crossref = verify_citations.provider_metadata(
            "crossref", {"message": {"title": ["Study"], "DOI": None, "published": {"date-parts": [[]]}}}
        )
        openalex = verify_citations.provider_metadata("openalex", {"title": "Study", "doi": None})
        self.assertEqual(crossref["resolved_doi"], "")
        self.assertIsNone(crossref["resolved_year"])
        self.assertEqual(openalex["resolved_doi"], "")


class PipelineGateTests(unittest.TestCase):
    def test_claim_provenance_gate_requires_complete_traceability(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "bundle.json"
            payload = {"schema": "sart-claim-provenance-bundle-v3", "ledger": [{"evidence_link_id": "EL-1"}], "metrics": {"end_to_end_traceability": 1.0, "unresolved_findings": 0}, "passed": True, "gate_ready": True}
            path.write_text(json.dumps(payload), encoding="utf-8")
            self.assertTrue(pipeline_gate.claim_provenance_gate_ready(path))
            payload["metrics"]["end_to_end_traceability"] = 0.5
            path.write_text(json.dumps(payload), encoding="utf-8")
            self.assertFalse(pipeline_gate.claim_provenance_gate_ready(path))


if __name__ == "__main__":
    unittest.main()
