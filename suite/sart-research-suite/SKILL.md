---
name: sart-research-suite
description: Route and orchestrate SART research projects across deep research, graph, writing, review, and integrity modules with explicit handoffs and mandatory gates.
---

# SART Research Suite Router

Read the top-level `SKILL.md`, `shared/stage_registry.json`, `shared/router_registry.json`, and current `08_ProcessRecord/pipeline_state.json`. Route with `scripts/suite_router.py`; do not skip the current state simply because a later deliverable was requested.

Report pipeline stages as `S0-S10`, quality gates as `G0-G7`, and project directory indexes as `D00-D13`. Never call `13_Project_References` Stage 13.

Every handoff records project, source module, target module, mode, required inputs, expected outputs, blocking gates, decision style, timestamp, and skill version. Mandatory graph and final-integrity gates require approval.

When a populated claim inventory and manuscript draft exist, route final integrity through Claim Integrity v2 and Claim Provenance v3 before review completion. Do not accept a crosswalk-only graph as the final statement-to-source audit surface.

Mid-entry is allowed: inventory existing artifacts, reconstruct missing provenance, write a handoff manifest, and enter the earliest stage whose prerequisites are actually satisfied.
