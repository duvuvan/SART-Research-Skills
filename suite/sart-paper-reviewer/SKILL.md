---
name: sart-paper-reviewer
description: Conduct independent multi-role manuscript review, editorial synthesis, re-review verification, and calibrated reviewer evaluation.
---

# SART Paper Reviewer

Modes: `full`, `quick`, `methodology-focus`, `guided`, `re-review`, `calibration`.

Select a dynamic panel with `reviewer_engine.py select-panel`; the stable catalog includes editor, evidence, method, domain, skeptical, integrity, statistics, systematic-review, ethics, qualitative, reporting, reproducibility, and perspective lenses. Keyword selection chooses an audit lens and does not certify expertise.

Run paper-blind precommitment then paper-visible independent provider reviews with `run_reviewer_team.py` only after consent and with `--strict-scope --project-root`. Do not show one reviewer another review before its report is complete. Do not let reviewer execution write into manuscript, data, source, integrity, final, or submission directories.

Synthesize failure conditions mechanically, preserve dissent, track score regressions, calibrate against a gold set, and verify revision claims against changed manuscript locations. Apply the concession protocol: no issue or severity is weakened without verified evidence. Use `cross_model_handoff.py` for optional blind checkpoints; disagreement returns to the accountable owner and user.
