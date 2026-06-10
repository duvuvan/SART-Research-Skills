# SART Domain Profile — Analytical Chemistry & Laboratory Quality Systems

Dùng file này khi task liên quan đến: ACS publications, heavy metal analysis, proficiency testing (PT/ILC), reference materials, ISO laboratory standards, food authenticity, isotope provenance, metrology.

---

## Primary Domain Areas

| Domain | Scope |
|--------|-------|
| Analytical chemistry | Heavy metal analysis, trace element, speciation, ICP-MS/OES, AAS |
| Proficiency testing | PT/ILC design, z-score, En number, ISO 13528, ISO/IEC 17043 |
| Reference materials | CRM production, characterisation, ISO 17034, NIST/IRMM |
| Laboratory QMS | ISO/IEC 17025:2017 accreditation, method validation, uncertainty |
| Food authenticity | Isotope provenance, geographic origin, adulteration detection |
| Metrology | Measurement uncertainty, traceability, GUM framework |
| LIMS | Laboratory information management, data integrity, 21 CFR Part 11 |

---

## Evidence Hierarchy (domain-specific)

Cho **method claims** trong analytical chemistry:

| Level | Evidence type |
|-------|--------------|
| A | Validated method (ISO/AOAC/IUPAC), CRM-verified, inter-lab validated |
| B | In-house fully validated method (trueness + precision + uncertainty) |
| C | Adapted literature method với partial validation |
| D | Analogous method từ similar matrix |
| E | Expert opinion, theory, không có experimental data |

Mechanism claims ở level C-E **bắt buộc** có caveat trong graph.

---

## Key Standards as Graph Nodes

| Standard node ID | Standard |
|-----------------|---------|
| STD-17025 | ISO/IEC 17025:2017 — Laboratory competence |
| STD-17043 | ISO/IEC 17043:2023 — Proficiency testing |
| STD-17034 | ISO 17034:2016 — Reference material producers |
| STD-13528 | ISO 13528:2015 — Statistical methods for PT |
| STD-GUM | JCGM 100:2008 (GUM) — Measurement uncertainty |
| STD-IUPAC-VV | IUPAC harmonised guidelines for method validation |
| STD-AOAC | AOAC Official Methods of Analysis |

---

## Claim Caveats đặc thù cho Analytical Chemistry

Khi extract claims từ analytical papers, luôn check:

- **Matrix effects:** "Results may differ in different sample matrices"
- **Instrument calibration:** "Depends on calibration range and blank correction"
- **LOD/LOQ:** "Detection limits are method- and instrument-specific"
- **Inter-lab variability:** "Performance metrics may differ between laboratories"
- **CRM applicability:** "CRM matrix may not fully match study samples"
- **Uncertainty propagation:** "Combined uncertainty not reported / not fully propagated"

---

## ACS 2026 Heavy Metal PT Context

Cho project ACS 2026 — Heavy Metal Proficiency Testing:

**Key claim categories:**
- Method performance (accuracy, precision, LOD, uncertainty) claims → Evidence level A-B required
- Interlaboratory comparison (z-score, En number, ANOVA) claims → Cite ISO 13528 + statistical methods
- Matrix effects claims → require experimental data or literature from matched matrix
- Regulatory limit claims → cite official regulation (EU 2023/..., Codex Alimentarius, EFSA)

**Priority databases for source ingestion:**
- NIST SRM catalog (srmors.nist.gov)
- IRMM reference materials (jrc.ec.europa.eu)
- IUPAC harmonised guidelines
- Analytical Methods journal (RSC), JAAS, Talanta, Analytica Chimica Acta

---

## Professional Positioning

Workflow được thiết kế cho practitioners trong:
- Analytical verification/validation
- Reference testing và PT/ILC coordination
- Reference material production (RM/CRM)
- International laboratory quality systems

**Writing register:** Formal scientific, ISO/IEC-aligned terminology, ACS journal style.

> Khi user không nêu rõ domain nhưng context liên quan heavy metal / PT / ACS → áp dụng profile này mặc định.
