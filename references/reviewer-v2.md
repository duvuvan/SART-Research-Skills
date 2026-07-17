# Reviewer v2

Reviewer v2 adds four controls.

## Dynamic Panel

reviewer_engine.py select-panel begins with editor, evidence, method, domain, and skeptical roles. It adds up to two statistics, systematic-review, ethics, qualitative, reproducibility, integrity, or reporting roles from declared study type and manuscript signals. A valid panel contains five to seven unique roles. Explicitly requested roles that do not fit are reported in `deferred_requested_roles` and make the panel invalid until the user resolves the scope; they are never silently dropped. Keyword routing chooses an audit lens; it does not certify reviewer expertise.

## Read-Only and Scoped Writes

Run run_reviewer_team.py with --strict-scope and --project-root. A Reviewer v2 dynamic panel is refused without these arguments. Reviewer script outputs are restricted to 06_Review. review_scope_guard.py also supports the broader policy roots 06_Review, 08_ProcessRecord/handoffs, and 09_Analysis_Memo.

This is script-level enforcement, not a global Codex filesystem hook. Manuscripts, source evidence, data, final files, and submission packages remain read-only during reviewer execution.

## Concession Protocol

Run reviewer_engine.py concession against original issues and structured author responses. A finding is conceded only after a verified change location and evidence. Requested severity reduction without evidence is rejected and the original intensity is preserved.

## Canonical Cross-Model Handoff

cross_model_handoff.py creates a hashed blind envelope for research-design, claim-integrity, editorial-decision, or final-integrity checkpoints. Primary decisions are prohibited from the blind payload. The route result is agreement, divergence, unavailable, malformed_envelope, or malformed_result.

Agreement is not averaging or proof. Divergence returns to the accountable owner and user; the dispatcher does not author the decision.
