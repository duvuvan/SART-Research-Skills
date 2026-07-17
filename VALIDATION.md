# Validation and Research Software Status

## Maturity

SART Research Graph Workflow is research workflow software under active independent development. Version `2.9.0` is suitable for structured research assistance and method evaluation, but it is not certified software, a validated medical device, an accredited laboratory information system, or an official implementation of PRISMA, Cochrane RoB 2, ROBINS-I, GRADE, W3C PROV-O, or CiTO.

## Verified In This Release

- Codex skill metadata validation.
- Python compilation on supported source files.
- Deterministic unit and integration tests for graph, pipeline, citation, locator, Claim Integrity v2, Deep Research v2, Reviewer v2, LaTeX rendering, data integrity, experiment locks, and figure/table lineage.
- Deterministic tests for Claim Provenance v3 manuscript mapping, multi-source evidence links, citation placement, source-title reconciliation, retraction metadata preservation, and end-to-end graph traceability.
- CI execution on Python 3.10, 3.11, and 3.12.
- Local Markdown-link and public-package metadata checks.
- Synthetic examples that contain no real scientific conclusions or copyrighted source documents.

## Not Established By The Test Suite

- scientific truth or completeness of a literature search;
- correctness of expert RoB 2, ROBINS-I, or GRADE judgments;
- appropriateness of a selected meta-analytic model or estimand;
- absence of publication bias, fabrication, selective reporting, or data leakage;
- reproducibility of external model outputs;
- journal, conference, regulatory, ISO, or accreditation conformity;
- correctness of difficult PDF, table, equation, or figure extraction;
- compatibility with every future release of optional dependencies such as Docling, Pandoc, TeX engines, or PyYAML;
- sensitivity, specificity, or comparative superiority of Claim Provenance v3 on independently labeled real manuscripts;
- “top-tier” comparative performance against commercial or open-source citation-audit systems;
- security of third-party APIs, CDNs, document converters, or model providers.

## Validation Evidence

The executable evidence is maintained in:

- `tests/` for deterministic regression tests;
- `.github/workflows/ci.yml` for the supported Python matrix;
- `examples/` for synthetic smoke inputs;
- `references/capability-claims-audit.md` for corrected and prohibited claims;
- `CHANGELOG.md` for release-level changes and boundaries.

Real-study validation should record the study domain, data-access boundary, independent assessors, expected outputs, observed failures, and deviations in the project package. Results from one domain must not be generalized to another without a new calibration or validation record.
