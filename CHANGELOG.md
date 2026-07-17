# Changelog

All notable changes to SART Research Skills are documented here.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).
Versions follow [Semantic Versioning](https://semver.org/).

---

## [v1.0.0] — 2026-06-10

### Added — SART Research Graph (new skill)

- `sart-research-graph/SKILL.md` — full 12-step evidence workflow
- `references/domain-profile.md` — analytical chemistry, heavy metal PT, ISO 17025/17043/17034, ACS domain profile
- `references/claim-taxonomy.md` — 8 claim types, evidence status levels, confidence labels, study-result vs literature claim separation
- `references/graph-schema.md` — sart-research-graph-v1 JSON schema, node types, edge types, provenance validation rules
- `references/citation-provenance-rules.md` — source tier hierarchy, location specification requirements, DOI policy
- `references/citation-graph-visual.md` — inline Mermaid/Obsidian Canvas generation (no scripts required), SART-extended relationship types
- `references/claim-source-linking.md` — per-claim citation audit, VERIFIED/PARTIAL/MISMATCH/MISSING/INFERRED verdicts, analytical chemistry domain checks
- `references/scientific-anti-slop-writing.md` — scientific prose cleanup pass, anti-patterns, mandatory separate-draft workflow, crosswalk safety check

### Added — Extensions to ARS skills

- `deep-research/references/citation_graph_module.md` — citation graph after Phase 3 synthesis (Mermaid/Canvas/Table formats, auto-suggest)
- `academic-paper/references/human_rewrite_module.md` — de-AI writing module with AI-slop trigger word list (EN+VI), structural anti-patterns, before/after output format
- `academic-pipeline/references/claim_source_linking_module.md` — Phase F claim-source audit integrated into integrity verification agent

### Preserved — Academic Research Skills (ARS) verbatim

- `deep-research` v2.9.4 — 13-agent research pipeline, 7 modes (Cheng-I Wu, CC BY-NC 4.0)
- `academic-paper` v3.2.0 — 12-agent writing pipeline, 10 modes
- `academic-paper-reviewer` v1.10.0 — 7-agent peer review, 6 modes
- `academic-pipeline` v3.12.0 — 10-stage primary orchestrator with evidence-layer touchpoints

### Repository

- `README.md` — full documentation with routing guide, attribution, performance notes
- `QUICKSTART.md` — 5-minute setup for claude.ai, Claude Code, and Cowork
- `CHANGELOG.md` — this file
- `LICENSE` — CC BY-NC 4.0
- `NOTICE.md` — attribution, provenance, and license compliance notes
- `requirements-optional.txt` — optional Python dependencies (docling, pyyaml)
- `.gitignore` — standard Python + research project ignores

---

## [v1.2.0] — 2026-06-19

### Updated — documentation and skill suite descriptions

- Expanded `README.md` with the full SART research suite feature tree and detailed component capabilities
- Upgraded the public repository version badge to `v1.2.0`
- Aligned `README.md`, `academic-pipeline/SKILL.md`, and `academic-pipeline/references/pipeline_state_machine.md` for the 10-stage primary orchestrator plus `sart-research-graph` evidence-layer touchpoints

---

## Roadmap

Planned for future versions beyond v1.2.0:

- `v1.3` — Graph diffing across manuscript revisions
- `v1.3` — Duplicate source detection
- `v1.4` — Interactive React/Cytoscape UI (standalone HTML)
- `v2.0` — Deeper DOI/citekey normalization and cross-database deduplication
