# NOTICE — Attribution & Provenance

## SART Research Skills

Copyright (c) 2026 SART Project Contributors
Licensed under Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)
https://creativecommons.org/licenses/by-nc/4.0/

---

## Integrated Components

### Academic Research Skills (ARS)

The following skills are preserved verbatim from the Academic Research Skills project by Cheng-I Wu, licensed under CC BY-NC 4.0:

- `deep-research/` — v2.9.4
- `academic-paper/` — v3.2.0
- `academic-paper-reviewer/` — v1.10.0
- `academic-pipeline/` — v3.12.0
- `shared/` — shared resources

Source: https://github.com/Imbad0202/academic-research-skills
Author: Cheng-I Wu (吳政宜)
License: CC BY-NC 4.0 — https://creativecommons.org/licenses/by-nc/4.0/

Attribution as required by CC BY-NC 4.0:
> Based on Academic Research Skills by Cheng-I Wu
> https://github.com/Imbad0202/academic-research-skills

---

## SART Extensions (original additions in this repo)

The following files are original additions not present in the upstream ARS project:

- `sart-research-graph/` — all files (original SART workflow, rebuilt as Claude skill)
- `deep-research/references/citation_graph_module.md` — original
- `academic-paper/references/human_rewrite_module.md` — original
- `academic-pipeline/references/claim_source_linking_module.md` — original
- `README.md`, `QUICKSTART.md`, `CHANGELOG.md`, `NOTICE.md` — original

---

## External Inspirations (not vendored, not redistributed)

| Source | Role | License | Compliance |
|--------|------|---------|-----------|
| [Imbad0202/academic-research-skills-codex](https://github.com/Imbad0202/academic-research-skills-codex) | Codex-native workflow packaging concepts | CC BY-NC 4.0 | Inspiration only; no content copied |
| [hardikpandya/stop-slop](https://github.com/hardikpandya/stop-slop) | Anti-AI-slop writing principles | MIT | Adapted for scientific writing; code not copied |
| [Cytoscape.js](https://cytoscape.org/) | Graph visualization element model | MIT | Export target only; not bundled |
| [anoopkcn/obsidian-reference-map](https://github.com/anoopkcn/obsidian-reference-map) | Citation map visualization concept | GPL-3.0 | Inspiration only; implementation not copied |
| [noduslabs/infranodus-obsidian-plugin](https://github.com/noduslabs/infranodus-obsidian-plugin) | Text-network analysis concept | AGPL-3.0 | Inspiration only; implementation not copied |
| [nexu-io/html-anything](https://github.com/nexu-io/html-anything) | HTML export principles | — | Pattern inspiration only |
| OpenAlex API | Scholarly metadata enrichment | CC0 data; API ToS | Optional enrichment; not bundled |
| Semantic Scholar API | Paper metadata enrichment | ToS | Optional enrichment; not bundled |
| [docling-project/docling](https://github.com/docling-project/docling) | Document normalization | MIT | Optional runtime dependency; not bundled |

---

## Optional Dependencies

`requirements-optional.txt` lists optional Python packages. These are not bundled in this repository and must be installed separately by the user. See individual package licenses:

- `docling` — MIT license
- `pyyaml` — MIT license
