# Workflow Terminology

Use one identifier family for each purpose. Do not call every numbered item a stage.

| Family | Range | Meaning | Example |
|---|---:|---|---|
| Pipeline stage | S0-S10 | Machine state in pipeline_state.json | S2 claim_audit |
| Quality gate | G0-G7 | Human/accountability checkpoint | G4 graph readiness |
| Workflow step | W0-W10 | Instruction sequence in SKILL.md | W6 visualization export |
| Directory index | D00-D13 | Stable folder display order | D13 13_Project_References |

13_Project_References is not Stage 13. It is directory index D13.

03_Stage1_Research is a legacy folder name retained for compatibility. Treat it as directory D03; the canonical pipeline states using it are S0 intake and S1 research.

The machine-readable authority is shared/stage_registry.json. Documentation may use friendly names, but code, logs, handoffs, and status reports should include the stable S or G identifier.

`S2 claim_audit` is the claim-inventory and atomicity-readiness state. Locator-bound semantic adjudication occurs at `S3 crosswalk`, after claims are connected to sources. This ordering avoids requiring semantic evidence before a crosswalk exists.

Canonical project graph paths are:

- 05_Integrity/graph/research_graph.json
- 05_Integrity/graph/cytoscape.json
- 05_Integrity/graph/research_graph.html
- 05_Integrity/reports/graph_provenance_report.json

Paths under examples/*/graph are synthetic-example paths, not the project-package contract.
