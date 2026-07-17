# Multi-Reviewer, Re-Review, and Calibration Module

## Seven Independent Roles

Use `scripts/reviewer_engine.py prepare` to create the review manifest. Run each role without exposing other role conclusions until its report is complete.

1. Editor: contribution, venue fit, completeness and decision synthesis.
2. Evidence reviewer: claim-source alignment, citation integrity and overstatement.
3. Method reviewer: design, validation, statistics, uncertainty and reproducibility.
4. Domain reviewer: field correctness, standards and applicability.
5. Perspective reviewer: alternative explanations and generalizability.
6. Skeptical reviewer: premise challenge, hidden assumptions and counterargument.
7. Integrity reviewer: data/code/figure provenance and disclosure.

Every substantive finding records issue ID, reviewer, severity, section, claim ID, evidence, recommendation and confidence. Editor synthesis cannot erase dissent; it records disposition.

## Blind Precommitment and Sprint Contract

For `full` and `methodology-focus`, each reviewer first receives only its mandate and high-level context. Before seeing the manuscript it commits acceptance dimensions, failure conditions, questions, evidence requirements, and scope limits. The paper-visible pass applies that commitment and reports every deviation.

```powershell
python "<skill>\scripts\reviewer_engine.py" sprint-contract `
  --panel-size 5 --mode full `
  --failure-conditions "<project>\06_Review\review_failure_conditions.json" `
  --out "<project>\06_Review\reports\review_sprint_contract.json"
```

The 100-point rubric weights contribution 15, evidence integrity 20, methodological rigor 20, analysis validity 15, interpretation 10, reproducibility 10, and clarity/reporting 10. Scores summarize dimensions; they never cancel a triggered blocking condition.

## Modes

- `full`: independent roles followed by editor synthesis;
- `quick`: editor, evidence and method triage;
- `methodology-focus`: method plus integrity roles;
- `guided`: issue-by-issue user dialogue;
- `re-review`: verify responses against actual changed locations;
- `calibration`: compare predictions with a user-provided gold set.

## Re-Review

Use `reviewer_engine.py rereview`. Status is `resolved`, `partially_resolved`, `not_resolved`, or `new_risk`. An author response without a verified manuscript location is not resolved.

A `resolved` issue without both `change_location` and verification evidence is downgraded to `partially_resolved`.

## Calibration

Use at least 20 labeled cases. The report includes recall, specificity, balanced accuracy, precision, F1, MCC, AUC, FNR and FPR. The default acceptance indicator requires FNR below 0.15 and FPR below 0.10, but the project may set stricter domain-specific thresholds. Report sample composition and do not generalize calibration beyond comparable material.

## Synthesis and Score Trajectory

Use `reviewer_engine.py synthesize` only after independent reports exist. It evaluates sprint failure conditions, preserves dissent when dimension scores differ by at least 25 points, and maps unresolved severity to an editorial decision.

Use `reviewer_engine.py trajectory` across revision rounds. A dimension decrease greater than three points is a regression requiring review; improvement elsewhere does not erase it.
