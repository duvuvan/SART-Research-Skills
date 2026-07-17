# Capability Mapping and Boundaries

Use this reference when comparing SART Research Graph Workflow with `duvuvan/SART-Research-Skills` or `Imbad0202/academic-research-skills`.

## Position

SART Research Graph Workflow v2.9.0 is a clean-room Codex implementation. It does not vendor upstream agents, prompts, templates, or code and does not claim file-level, behavioral, model-output, or assurance parity. Similar mode names establish functional intent only.

Coverage labels:

- `executable`: a local deterministic script and test exercise the stated contract;
- `instructional`: the behavior is specified in a `SKILL.md` or reference but is not fully machine-enforced;
- `external-model`: execution depends on a consented compatible endpoint and remains advisory;
- `partial`: only named designs, inputs, or workflows are supported.

## Capability Matrix

| Capability group | SART implementation | Evidence level | Boundary |
|---|---|---|---|
| Research question and protocol | `sart-deep-research`, `deep_research_engine.py` | executable + instructional | Search quality and database coverage still require a researcher and source access |
| PRISMA/search/screening lineage | protocol/search/screening audits and reconciliation | executable | Produces audit artifacts; it does not confer PRISMA compliance or register a protocol |
| Effect-size/meta-analysis | `deep_research_v2.py` | executable + partial | Parallel-group continuous/binary designs only; model choice and interpretation require a statistician |
| RoB 2/ROBINS-I | long-form domain completeness and mechanical overall judgment | executable + partial | Not an official Cochrane automation and not a substitute for two trained assessors |
| GRADE | declared downgrade/upgrade ledger and mechanical certainty | executable + partial | Does not make a clinical or policy recommendation |
| Claim/source graph | crosswalk graph plus Claim Provenance v3 statement/citation/evidence/source graph and Cytoscape/Obsidian/HTML exporters | executable | Graph completeness depends on statement mapping, source selection, locator quality, and accountable adjudication |
| Claim integrity | multi-source evidence links, locator resolution, reviewed subclaims, semantic judgment validation, citation placement, source identity/status, negative constraints, uncited-assertion inventory, calibration | executable + partial | Semantic verdict requires a human or consented model judgment; synthetic gold data are not operational calibration |
| Academic writing | eleven writing modes, graph-gated drafting, anti-slop comparison, LaTeX profiles | instructional + executable formatting | Scientific content quality is not guaranteed; original drafts are preserved until approval |
| Peer review | dynamic panel, sprint contract, re-review, concession, synthesis, trajectory, calibration | executable + external-model | Reviewer opinions remain advisory; panel selection is heuristic and must be confirmed |
| Reviewer write isolation | `review_scope_guard.py` and strict-scope entrypoint | executable + partial | Applies only to participating scripts; it is not a global Codex or OS sandbox |
| Cross-model challenge | blind canonical handoff, hashes, divergence routing | executable + external-model | Agreement is not truth; disagreement is escalated rather than averaged |
| Pipeline | stage registry, state machine, conditional artifacts, approval history | executable | Gates validate declared artifacts and status fields, not every scientific judgment |
| Citation existence/identity/status | Crossref/OpenAlex/Semantic Scholar/arXiv checks, cache, title reconciliation, and update/retraction signal preservation | executable + network-dependent | Provider metadata can be incomplete or delayed and does not establish claim support |
| Experiment/data/figure integrity | manifests, SHA-256 locks, structural data checks, figure/table lineage | executable + partial | Cannot detect fabrication, selective reporting, or semantic visual error by itself |
| Graphical abstract | graph-grounded HTML/SVG draft | executable | Requires human visual and claim review before publication |
| Material Passport/process record | project scaffold, state, memos, handoffs | executable + instructional | Completeness depends on agents and researchers recording their actions |

## Upstream Group Mapping

| Upstream group | Closest SART component | Comparative statement allowed |
|---|---|---|
| `deep-research` | `sart-deep-research` plus Deep Research v2 scripts | SART covers the principal planning, review, screening, RoB/GRADE, and supported synthesis groups with explicit local boundaries |
| `academic-paper` | `sart-paper-writing` | SART exposes eleven writing modes and evidence-gated formatting/revision contracts; output behavior is not claimed identical |
| `academic-paper-reviewer` | `sart-paper-reviewer` plus Reviewer v2 scripts | SART provides dynamic panel, blind review handoff, re-review, concession, synthesis, and calibration artifacts; reviewer quality remains model-dependent |
| `academic-pipeline` | `sart-research-suite`, `pipeline_gate.py`, Material Passport | SART provides a local state/gate implementation; it does not reproduce every upstream agent or command |
| SART graph layer | `sart-research-graph` and `sart-integrity` | SART adds deterministic claim/evidence graph, browser exports, locator validation, and project-local integrity records |

## Required Public Wording

Recommended:

```text
SART Research Graph Workflow is a Codex-native research workflow with executable coverage across major deep-research, evidence-graph, writing, review, and integrity groups. Coverage is design- and input-bounded; the project does not claim behavioral or assurance parity with another repository.
```

Do not say:

- SART is a port of Academic Research Skills.
- SART includes all upstream agents or future upstream features.
- SART is fully equivalent to or better than another research suite.
- A passing automated audit proves scientific truth, reporting compliance, or absence of bias.

## Remaining Engineering Gaps

- validated adapters for clustered, crossover, paired, survival, diagnostic-accuracy, multilevel, and dependent-effect synthesis;
- graph diffing across manuscript versions;
- Docling page/bounding-box provenance binding for exact PDF visual locators;
- deterministic numeric-reference-to-bibliography reconciliation for all supported manuscript formats;
- representative domain gold sets maintained by independent annotators;
- global sandbox enforcement beyond participating SART commands;
- offline model and offline Cytoscape asset options;
- live validation against multiple real submission workflows and reviewer teams.
