# SART Research Suite

This directory exposes the consolidated skill as six explicit capability contracts while preserving the top-level `$sart-research-graph-workflow` entrypoint.

| Component | Contract |
|---|---|
| `sart-research-suite` | Routing, orchestration, state, and handoff |
| `sart-deep-research` | Search, screening, PRISMA, risk of bias, and synthesis |
| `sart-research-graph` | Claim, evidence, source, argument, and visualization graph |
| `sart-paper-writing` | Planning, drafting, revision, formatting, and disclosure |
| `sart-paper-reviewer` | Independent reviewer roles, synthesis, re-review, and calibration |
| `sart-integrity` | Citation, claim, data, experiment, figure, and release verification |

Shared schemas, gates, and templates are under `shared/`. These contracts are loadable references inside the installed skill; the top-level router remains the Codex invocation surface.
