from __future__ import annotations

import json
import math
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import claim_integrity_v2 as claim_v2
import cross_model_handoff as handoff
import deep_research_v2 as deep_v2
import pipeline_gate
import review_scope_guard
import reviewer_engine
import run_reviewer_team


class ClaimIntegrityV2Tests(unittest.TestCase):
    def test_candidate_subclaim_decomposition(self):
        result = claim_v2.decompose_payload({"claims": [{"claim_id": "C-1", "text": "Method A improves recovery, and Method B reduces uncertainty."}]})
        self.assertEqual(len(result["claims"][0]["subclaims"]), 2)
        self.assertTrue(all(row["requires_human_review"] for row in result["claims"][0]["subclaims"]))

    def test_valid_semantic_locator_audit_passes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "source.md").write_text("Heading\nThe treatment reduced concentration by 10 percent.\nEnd", encoding="utf-8")
            claims = {"claims": [{"claim_id": "C-1", "text": "The treatment reduced concentration by 10 percent.", "source_file": "source.md", "locator": "line 2"}]}
            judgments = {"C-1": {"verdict": "supported", "rationale": "Exact result is present.", "evidence_spans": ["reduced concentration by 10 percent"], "violated_constraints": [], "judge": "test-reviewer", "confidence": 0.99, "locator_excerpt_sha256": claim_v2.sha256_text("The treatment reduced concentration by 10 percent.")}}
            result = claim_v2.audit_claims(claims, root, judgments, None, True, "", "", "", False, 10)
            self.assertTrue(result["passed"])
            self.assertTrue(result["gate_ready"])
            self.assertEqual(result["summary"]["semantic_coverage"], 1.0)

    def test_require_semantic_blocks_missing_judgment(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "source.md").write_text("Evidence is present.", encoding="utf-8")
            claims = {"claims": [{"claim_id": "C-1", "text": "Evidence is present.", "source_file": "source.md", "locator": "line 1"}]}
            result = claim_v2.audit_claims(claims, root, {}, None, True, "", "", "", False, 10)
            self.assertFalse(result["passed"])
            self.assertIn("semantic_adjudication_missing_or_invalid", result["records"][0]["terminal_findings"])

    def test_negative_constraint_violation_blocks(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "source.md").write_text("The groups were associated.", encoding="utf-8")
            claims = {"claims": [{"claim_id": "C-1", "text": "The exposure causes the outcome.", "source_file": "source.md", "locator": "line 1", "negative_constraints": ["no_causality"]}]}
            judgments = {"C-1": {"verdict": "supported", "rationale": "Synthetic judgment.", "evidence_spans": ["groups were associated"], "violated_constraints": [], "judge": "test-reviewer", "confidence": 0.8, "locator_excerpt_sha256": claim_v2.sha256_text("The groups were associated.")}}
            result = claim_v2.audit_claims(claims, root, judgments, None, True, "", "", "", False, 10)
            self.assertFalse(result["passed"])
            self.assertIn("negative_constraint_violation", result["records"][0]["terminal_findings"])

    def test_pending_subclaim_cannot_pass(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            excerpt = "Method A improved recovery."
            (root / "source.md").write_text(excerpt, encoding="utf-8")
            claims = {"claims": [{"claim_id": "C-1", "source_file": "source.md", "locator": "line 1", "subclaims": [{"subclaim_id": "C-1.1", "text": excerpt, "review_status": "pending"}]}]}
            judgments = {"C-1.1": {"verdict": "supported", "rationale": "Exact sentence.", "evidence_spans": [excerpt], "violated_constraints": [], "judge": "test-reviewer", "confidence": 1, "locator_excerpt_sha256": claim_v2.sha256_text(excerpt)}}
            result = claim_v2.audit_claims(claims, root, judgments, None, True, "", "", "", False, 10)
            self.assertFalse(result["passed"])
            self.assertIn("subclaim_not_approved", result["records"][0]["terminal_findings"])

    def test_partial_support_requires_caveat(self):
        excerpt = "Method A improved recovery in one matrix."
        judgment = {"verdict": "partially_supported", "rationale": "Limited matrix.", "evidence_spans": ["one matrix"], "judge": "test-reviewer", "confidence": 0.8, "locator_excerpt_sha256": claim_v2.sha256_text(excerpt)}
        valid, findings = claim_v2.validate_judgment(judgment, excerpt, claim_v2.sha256_text(excerpt))
        self.assertFalse(valid)
        self.assertIn("partial_support_requires_caveat_or_qualified_claim", findings)

    def test_uncited_assertion_candidates(self):
        text = "The intervention significantly reduced the measured concentration across all participating laboratories.\nA supported statement exists (Smith et al., 2024)."
        records = claim_v2.uncited_assertions(text)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["line"], 1)

    def test_uncited_assertion_disposition_is_counted(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            excerpt = "Evidence supports the result."
            (root / "source.md").write_text(excerpt, encoding="utf-8")
            manuscript = root / "draft.md"
            manuscript.write_text("The intervention significantly reduced concentrations across all participating laboratories.", encoding="utf-8")
            claims = {"claims": [{"claim_id": "C-1", "text": excerpt, "source_file": "source.md", "locator": "line 1"}]}
            judgments = {"C-1": {"verdict": "supported", "rationale": "Exact evidence.", "evidence_spans": [excerpt], "judge": "test-reviewer", "confidence": 1, "locator_excerpt_sha256": claim_v2.sha256_text(excerpt)}}
            dispositions = {"UA-0001": {"disposition": "citation_added", "reviewer": "test-reviewer", "rationale": "Citation added in revised draft."}}
            result = claim_v2.audit_claims(claims, root, judgments, manuscript, True, "", "", "", False, 10, dispositions)
            self.assertEqual(result["summary"]["uncited_assertions_reviewed"], 1)
            self.assertEqual(result["summary"]["uncited_assertions_unresolved"], 0)

    def test_gold_set_perfect_predictions_accept(self):
        gold_path = ROOT / "shared" / "templates" / "claim_integrity_v2" / "gold_set.json"
        gold = json.loads(gold_path.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temp:
            predictions = Path(temp) / "predictions.json"
            predictions.write_text(json.dumps({"cases": [{"case_id": row["case_id"], "predicted_verdict": row["gold_verdict"]} for row in gold["cases"]]}), encoding="utf-8")
            result = claim_v2.calibrate(gold_path, predictions)
            self.assertTrue(result["accepted"])
            self.assertEqual(result["n"], 20)


class DeepResearchV2Tests(unittest.TestCase):
    def test_mean_difference(self):
        result = deep_v2.continuous_effect({"n_treat": "20", "mean_treat": "12", "sd_treat": "2", "n_control": "20", "mean_control": "10", "sd_control": "2"}, "md")
        self.assertAlmostEqual(result["effect"], 2.0)
        self.assertAlmostEqual(result["se"], math.sqrt(0.4))

    def test_hedges_g_is_corrected(self):
        result = deep_v2.continuous_effect({"n_treat": "10", "mean_treat": "12", "sd_treat": "2", "n_control": "10", "mean_control": "10", "sd_control": "2"}, "smd")
        self.assertLess(result["effect"], 1.0)
        self.assertGreater(result["effect"], 0.9)

    def test_zero_cell_binary_effect_uses_correction(self):
        result = deep_v2.binary_effect({"n_treat": "20", "events_treat": "0", "n_control": "20", "events_control": "4"}, "log_rr")
        self.assertEqual(result["continuity_correction"], 0.5)
        self.assertGreater(result["se"], 0)

    def test_risk_difference_does_not_report_unused_correction(self):
        result = deep_v2.binary_effect({"n_treat": "20", "events_treat": "0", "n_control": "20", "events_control": "4"}, "risk_difference")
        self.assertEqual(result["continuity_correction"], 0.0)

    def test_binary_event_counts_must_be_integers(self):
        with self.assertRaises(ValueError):
            deep_v2.binary_effect({"n_treat": "20", "events_treat": "0.5", "n_control": "20", "events_control": "4"}, "log_rr")

    def test_meta_analysis_has_sensitivity_and_egger(self):
        effects = [{"study_id": f"S{i}", "effect": 0.1 * i, "se": 0.1 + i * 0.01, "variance": (0.1 + i * 0.01) ** 2, "rob_overall": "low"} for i in range(1, 11)]
        result = deep_v2.meta_analysis(effects)
        self.assertTrue(result["valid"])
        self.assertEqual(len(result["sensitivity"]["leave_one_out"]), 10)
        self.assertEqual(result["publication_bias"]["egger"]["status"], "computed")

    def test_meta_analysis_does_not_pool_different_measures(self):
        effects = [
            {"study_id": "S1", "analysis_id": "A1", "outcome_id": "O1", "measure": "md", "effect": 1.0, "se": 0.2, "variance": 0.04},
            {"study_id": "S2", "analysis_id": "A1", "outcome_id": "O1", "measure": "log_rr", "effect": 0.1, "se": 0.1, "variance": 0.01},
        ]
        result = deep_v2.meta_analysis(effects)
        self.assertEqual(len(result["analyses"]), 2)
        self.assertNotIn("primary", result)

    def test_rob2_complete_domains(self):
        rows = [{"study_id": "S1", "tool": "RoB 2", "domain": domain, "judgment": "low", "rationale": "Reviewed", "locator": f"p. {i}", "source_id": "P1"} for i, domain in enumerate(deep_v2.ROB2_DOMAINS, 1)]
        result = deep_v2.assess_risk_of_bias(rows)
        self.assertTrue(result["valid"])
        self.assertEqual(result["studies"][0]["overall"], "low")

    def test_rob2_multiple_some_concerns_requires_assessor(self):
        rows = [{"study_id": "S1", "tool": "RoB 2", "domain": domain, "judgment": "some concerns" if i < 2 else "low", "rationale": "Reviewed", "locator": f"p. {i+1}", "source_id": "P1"} for i, domain in enumerate(deep_v2.ROB2_DOMAINS)]
        result = deep_v2.assess_risk_of_bias(rows)
        study = result["studies"][0]
        self.assertEqual(study["overall"], "some_concerns")
        self.assertIn("multiple_some_concerns_require_assessor_overall_judgment", study["assessor_flags"])

    def test_robins_i_uses_worst_domain(self):
        rows = [{"study_id": "S1", "tool": "ROBINS-I", "domain": domain, "judgment": "serious" if i == 0 else "low", "rationale": "Reviewed", "locator": f"p. {i+1}", "source_id": "P1"} for i, domain in enumerate(deep_v2.ROBINS_I_DOMAINS)]
        result = deep_v2.assess_risk_of_bias(rows)
        self.assertEqual(result["studies"][0]["overall"], "serious")

    def test_grade_mechanical_rating(self):
        rows = [{"outcome_id": "O1", "study_design": "RCT", "risk_of_bias": "1", "inconsistency": "0", "indirectness": "0", "imprecision": "0", "publication_bias": "0", "large_effect": "0", "dose_response": "0", "residual_confounding": "0", "rationale": "One-level downgrade", "source_ids": "S1;S2"}]
        result = deep_v2.grade_assessment(rows)
        self.assertTrue(result["valid"])
        self.assertEqual(result["outcomes"][0]["certainty"], "moderate")

    def test_deep_research_bundle_requires_all_valid_reports(self):
        reports = {key: {"valid": True} for key in ("effect_size", "meta_analysis", "risk_of_bias", "grade")}
        self.assertTrue(deep_v2.bundle_reports(reports)["passed"])
        reports["grade"]["valid"] = False
        self.assertFalse(deep_v2.bundle_reports(reports)["passed"])


class ReviewerV2Tests(unittest.TestCase):
    def test_dynamic_panel_adds_statistics_and_ethics(self):
        panel = reviewer_engine.select_panel("Participants provided informed consent. Regression and confidence intervals were reported.", "empirical", [], 8)
        roles = {row["id"] for row in panel["roles"]}
        self.assertIn("statistics", roles)
        self.assertIn("ethics", roles)
        self.assertTrue(panel["valid"])

    def test_dynamic_panel_does_not_silently_drop_requested_roles(self):
        panel = reviewer_engine.select_panel("", "empirical", ["statistics", "ethics", "qualitative"], 7)
        self.assertFalse(panel["valid"])
        self.assertEqual(panel["deferred_requested_roles"], ["qualitative"])

    def test_external_runtime_rejects_invalid_dynamic_panel(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "panel.json"
            path.write_text(json.dumps({"schema": "sart-dynamic-review-panel-v2", "valid": False, "roles": []}), encoding="utf-8")
            with self.assertRaises(ValueError):
                run_reviewer_team.panel_personas(path)

    def test_concession_does_not_reduce_without_evidence(self):
        original = {"issues": [{"issue_id": "R1", "severity": "P1"}]}
        response = {"responses": [{"issue_id": "R1", "requested_severity": "P3", "verification_status": "not_verified"}]}
        result = reviewer_engine.concession_protocol(original, response)
        self.assertEqual(result["records"][0]["severity_after"], "P1")
        self.assertTrue(result["records"][0]["intensity_preserved"])
        self.assertTrue(result["records"][0]["protocol_violation"])
        self.assertFalse(result["passed"])

    def test_concession_does_not_reduce_on_unverified_evidence(self):
        original = {"issues": [{"issue_id": "R1", "severity": "P1"}]}
        response = {"responses": [{"issue_id": "R1", "requested_severity": "P3", "verification_status": "not_verified", "change_location": "p. 4", "evidence": "Author statement", "severity_change_justification": "Claimed fix"}]}
        result = reviewer_engine.concession_protocol(original, response)
        self.assertEqual(result["records"][0]["severity_after"], "P1")

    def test_scope_guard_allows_review_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "06_Review" / "reports" / "review.json"
            self.assertTrue(review_scope_guard.evaluate(root, target, "write")["allowed"])

    def test_scope_guard_denies_draft_write(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "04_Draft" / "manuscript.md"
            self.assertFalse(review_scope_guard.evaluate(root, target, "write")["allowed"])

    def test_scope_guard_allows_project_read_but_denies_external_read(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "project"
            root.mkdir()
            self.assertTrue(review_scope_guard.evaluate(root, root / "04_Draft" / "draft.md", "read")["allowed"])
            self.assertFalse(review_scope_guard.evaluate(root, Path(temp) / "outside.md", "read")["allowed"])

    def test_blind_handoff_rejects_decision_leak(self):
        envelope = handoff.create_envelope("editorial_decision", "reviewer", {"owner_decision": "Accept"}, ["decision"])
        self.assertFalse(envelope["valid"])

    def test_blind_handoff_rejects_nested_decision_leak(self):
        envelope = handoff.create_envelope("editorial_decision", "reviewer", {"context": {"primary_decision": "Accept"}}, ["decision"])
        self.assertFalse(envelope["valid"])

    def test_cross_model_route_detects_divergence(self):
        envelope = handoff.create_envelope("editorial_decision", "reviewer", {"reports": []}, ["handoff_id", "decision"])
        independent = {"handoff_id": envelope["handoff_id"], "decision": "Reject"}
        result = handoff.route(envelope, {"decision": "Major Revision"}, independent)
        self.assertEqual(result["status"], "divergence")
        self.assertTrue(result["requires_user_escalation"])

    def test_cross_model_unavailable_is_not_malformed(self):
        envelope = handoff.create_envelope("editorial_decision", "reviewer", {"reports": []}, ["decision"])
        independent = {"handoff_id": envelope["handoff_id"], "status": "service_error"}
        result = handoff.route(envelope, {"decision": "Major Revision"}, independent)
        self.assertEqual(result["status"], "unavailable")


class WorkflowTerminologyTests(unittest.TestCase):
    def test_directory_13_is_not_pipeline_stage(self):
        registry = json.loads((ROOT / "shared" / "stage_registry.json").read_text(encoding="utf-8"))
        stage_names = {row["name"] for row in registry["pipeline_stages"]}
        self.assertNotIn("13_Project_References", stage_names)
        self.assertEqual(registry["directory_indexes"][-1]["id"], "D13")

    def test_pipeline_evaluation_emits_stage_id(self):
        with tempfile.TemporaryDirectory() as temp:
            result = pipeline_gate.evaluate(Path(temp), "intake")
            self.assertEqual(result["stage_id"], "S0")

    def test_locator_only_claim_audit_is_not_gate_ready(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "audit.json"
            path.write_text(json.dumps({"schema": "sart-claim-integrity-audit-v2", "require_semantic": False, "gate_ready": False, "passed": True, "summary": {"semantic_coverage": 0}, "terminal_findings": []}), encoding="utf-8")
            self.assertFalse(pipeline_gate.claim_integrity_gate_ready(path))

    def test_deep_research_gate_rejects_generic_valid_json(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "deep.json"
            path.write_text(json.dumps({"valid": True, "passed": True}), encoding="utf-8")
            self.assertFalse(pipeline_gate.deep_research_gate_ready(path))

    def test_blank_claim_inventory_is_not_ready(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "claims.json"
            path.write_text(json.dumps({"claims": [{"claim_id": "", "text": ""}]}), encoding="utf-8")
            self.assertFalse(pipeline_gate.claim_inventory_ready(path))


if __name__ == "__main__":
    unittest.main()
