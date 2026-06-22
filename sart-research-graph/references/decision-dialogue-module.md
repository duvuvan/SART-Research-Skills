# Decision Dialogue Module

Use this module when a SART workflow needs user steering, staged approval, or a clear delegation contract before moving across gates.

## Purpose

SART should not behave like a silent pipeline when project scope, source depth, sample design, commodity choice, evidence thresholds, or writing risk are still undecided. At each stage, the agent must either:

1. ask concise decision questions;
2. recommend a default option with rationale;
3. proceed under explicit delegated authority and record the assumptions.

## Operating Styles

| Style | When to use | Agent behavior |
| --- | --- | --- |
| guided | User wants to decide key choices | Ask 3-5 high-impact questions before each gate |
| delegated | User authorizes full pipeline | Choose conservative defaults, record assumptions, continue |
| hybrid | User decides only strategic choices | Ask at Gate 0/1/5/7, self-select operational details |
| audit-only | User only wants critique | Do not proceed; produce risks, missing decisions, and recommended next action |

If the user does not specify a style, default to `hybrid`.

## Gate-Level Decision Prompts

### Gate 0 - Intake Readiness

Ask or resolve:

- project output type: proposal, literature review, manuscript, conference abstract, graphical abstract, grant dossier, technical report;
- source depth target: `<30`, `<50`, `<80`, `<100`, or `>100` candidate sources;
- number of target commodities/products: `1-2`, `3-5`, `6-10`, or `>10`;
- research maturity: basic scoping, applied pilot, validation study, database build, or policy/implementation package;
- autonomy level: ask before every gate, ask only for strategic decisions, or run full pipeline and report assumptions.

### Gate 1 - Source Readiness

Ask or resolve:

- databases to search: Web of Science, Scopus, Google Scholar, OpenAlex, Semantic Scholar, standards/regulatory databases, local PDF library;
- source mix: primary articles, reviews, standards, regulations, method papers, case studies, datasets;
- language scope: English only, Vietnamese + English, multilingual;
- date range and exclusion rules;
- whether to enrich metadata automatically.

Recommended defaults:

- `<50` sources for a proposal/concept note;
- `<80` sources for a serious review or manuscript background;
- `>100` only for systematic review, mapping review, or large evidence-map work.

### Gate 2 - Claim Readiness

Ask or resolve:

- claim granularity: high-level proposal claims, manuscript paragraph claims, or sentence-level audit;
- claim categories to prioritize: background, method, result, mechanism, limitation, recommendation;
- whether unsupported claims should be removed, downgraded to hypotheses, or parked in the evidence gap log.

### Gate 3 - Crosswalk Readiness

Ask or resolve:

- minimum evidence per major claim: one direct source, multiple sources, standard + source, or internal data;
- accepted evidence status for writing: `supported` only, or `supported + cautiously_supported`;
- whether caveats should be conservative, balanced, or proposal-forward.

### Gate 4 - Graph Readiness

Ask or resolve:

- graph size preference: compact executive graph, full evidence graph, or both;
- visual export priority: Mermaid, Cytoscape HTML, Obsidian notes, project dashboard, graphical abstract;
- whether to include weak/unsupported claims visibly as risks.

### Gate 5 - Writing Handoff

Ask or resolve:

- target section: abstract, introduction, related work, methods, discussion, proposal rationale, reviewer response;
- writing posture: cautious scientific, proposal-persuasive, reviewer-facing, policy/implementation;
- whether to run the anti-slop comparison pass before user review.

### Gate 6 - Review and Revision

Ask or resolve:

- review mode: friendly internal review, skeptical reviewer, editor, standards/audit lens;
- whether to rewrite directly or draft a comparison file only;
- whether user approval is required before applying any meaning-changing revision.

### Gate 7 - Final Integrity

Ask or resolve:

- required final package: submission, internal archive, GitHub/share package, supplementary package, reviewer response package;
- whether to include raw data, anonymized data, code, or only provenance manifests;
- disclosure requirements for AI assistance, data availability, conflict of interest and funding.

## Delegated Pipeline Presets

Use one of these if the user says “run everything”, “ủy quyền toàn bộ”, or similar.

| Preset | Defaults |
| --- | --- |
| proposal-fast | `<30` sources, `1-2` commodities, high-level claims, compact graph, proposal concept note |
| proposal-standard | `<50` sources, `3-5` commodities, high-level + method claims, compact + full graph, added product plan |
| manuscript-standard | `<80` sources, selected commodity scope, paragraph-level claims, full graph, writing handoff |
| systematic-map | `>100` sources, explicit screening log, evidence map, no strong writing claims until screening complete |
| validation-study | source review + internal data/code package, validation criteria, uncertainty and QA/QC emphasis |

If no preset is specified for a research-program topic, default to `proposal-standard`.

## Decision Record Requirements

Every decision dialogue should update one or more of:

- `08_ProcessRecord/decision_profile.md`
- `08_ProcessRecord/decision_log.md`
- `09_Analysis_Memo/ai_recommendation_log.md`
- `03_Stage1_Research/evidence_gap_log.md`

Record:

- question asked;
- option chosen;
- default used if delegated;
- rationale;
- risks or uncertainty;
- whether the decision is user-approved or agent-assumed.

## Response Pattern

When a decision is needed, use this shape:

```markdown
Current gate: Gate X - name

I recommend: <option>
Why: <short rationale>
Decision needed:
1. <question with 3-5 options>
2. <question with 3-5 options>
3. <question with 3-5 options>

If you want to delegate: I will use <preset> and record assumptions in the decision profile.
```

When delegated, use this shape:

```markdown
Delegated mode accepted.
Preset: proposal-standard
Defaults used: <source depth>, <commodity count>, <source mix>, <outputs>
Recorded in: 08_ProcessRecord/decision_profile.md
Next action: <specific workflow step>
```
