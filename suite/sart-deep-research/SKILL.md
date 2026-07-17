---
name: sart-deep-research
description: Run evidence-grounded research, literature review, PRISMA screening, risk-of-bias assessment, fact checking, and meta-analysis preparation.
---

# SART Deep Research

Modes: `full`, `quick`, `review`, `lit-review`, `three-way-scan`, `fact-check`, `socratic`, `systematic-review`.

Preserve raw searches, exact queries, dates, result counts, deduplication, row-level screening decisions, exclusion reasons, extraction fields, locators, contradictions, risk-of-bias judgments, and synthesis assumptions. Use `scripts/deep_research_engine.py` for protocol/search/screening validation, deduplication audit, contradiction inventory, and literature monitoring. Keep `scripts/systematic_review.py` as the backward-compatible declared-effect summary. Use `scripts/deep_research_v2.py` for supported parallel-group effect-size derivation, RoB 2/ROBINS-I completeness, declared GRADE ratings, leave-one-out analysis, high-risk-study exclusion, funnel data, and Egger signals.

Do not describe a review as exhaustive or PRISMA-compliant unless the required records reconcile. Do not treat a mechanically valid RoB/GRADE report as proof that expert judgments are correct, and do not treat funnel asymmetry as proof of publication bias.

Handoff only sources and candidate claims that have stable IDs and provenance.
