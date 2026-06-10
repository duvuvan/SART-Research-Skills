# Citation Provenance Rules

## Source Tier Hierarchy

| Tier | Source type | Examples |
|------|------------|---------|
| 1 | Peer-reviewed journals (SCOPUS/WoS indexed) | Field-leading journals, flagship society publications |
| 1 | International standards (ISO, IEC, NIST, BIPM, IUPAC) | Normative technical documents |
| 1 | National metrology institute publications | Calibration certificates, reference material certificates |
| 2 | Peer-reviewed conference proceedings | Established field conferences |
| 2 | Validated datasets with documentation | Institutional repositories, curated open data |
| 2 | Technical reports from regulatory bodies | Agency guidance documents, official white papers |
| 3 | Preprints with verifiable authorship | arXiv, field-specific servers |
| 3 | Theses/dissertations | From accredited institutions |
| X | Websites, blogs, Wikipedia | **Not acceptable** for scientific claims |
| X | Predatory journals | Check exclusion lists |

---

## Writing Guardrails

1. **Tier 1 required** for: quantitative performance claims, regulatory thresholds, normative statements
2. **Tier 1–2 required** for: method validation claims, uncertainty statements, standards compliance
3. **Never cite Tier X** in a scientific manuscript — trace back to the primary source
4. **Currency rule:** Flag sources older than 10 years for method claims (fields evolve); seminal papers exempt
5. **Self-citation limit:** Flag if more than 15% of citations are self-citations

---

## Location Specification Requirements

Every citation in a crosswalk **must** include a location field:

| Source type | Acceptable format |
|------------|-----------------|
| Journal article | `p. 4` / `p. 4, Table 2` / `p. 6, Fig. 3` / `pp. 8–9` |
| Book or standard | `Section 4.3` / `Annex B, Table B.1` / `p. 45` |
| Dataset | `Table S3, Supplementary` / `Dataset DOI, column name` |
| Certificate | `Certificate p. 2, Table 1` |

**Not acceptable:** `p. 4–12` (too broad), `see methods section` (insufficiently specific)

---

## DOI Policy

- Every journal article must include a DOI where available (generally post-2000)
- Verify DOIs resolve at doi.org before submission
- Standards: cite fully by number, year, and title; public DOIs are not always available
- Datasets: include persistent identifier (DOI, accession number, or repository URL)
