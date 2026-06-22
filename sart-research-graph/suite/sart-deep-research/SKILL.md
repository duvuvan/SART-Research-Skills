---
name: sart-deep-research
description: Run evidence-grounded research, literature review, PRISMA screening, risk-of-bias assessment, fact checking, and meta-analysis preparation.
---

# SART Deep Research

Modes: `full`, `quick`, `review`, `lit-review`, `three-way-scan`, `fact-check`, `socratic`, `systematic-review`.

Preserve raw searches, exact queries, dates, result counts, deduplication, row-level screening decisions, exclusion reasons, extraction fields, locators, contradictions, risk-of-bias judgments, and synthesis assumptions. Use `scripts/deep_research_engine.py` for protocol/search/screening validation, deduplication audit, contradiction inventory, and literature monitoring. Use `scripts/systematic_review.py` for accounting and declared-effect synthesis. Do not describe a review as exhaustive or PRISMA-compliant unless the required records reconcile.

Handoff only sources and candidate claims that have stable IDs and provenance.
