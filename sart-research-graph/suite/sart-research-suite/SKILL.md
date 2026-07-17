---
name: sart-research-suite
description: Route and orchestrate SART research projects across deep research, graph, writing, review, and integrity modules with explicit handoffs and mandatory gates.
---

# SART Research Suite Router

Read the top-level `SKILL.md`, `shared/router_registry.json`, and current `08_ProcessRecord/pipeline_state.json`. Route with `scripts/suite_router.py`; do not skip the current state simply because a later deliverable was requested.

Every handoff records project, source module, target module, mode, required inputs, expected outputs, blocking gates, decision style, timestamp, and skill version. Mandatory graph and final-integrity gates require approval.

Mid-entry is allowed: inventory existing artifacts, reconstruct missing provenance, write a handoff manifest, and enter the earliest stage whose prerequisites are actually satisfied.
