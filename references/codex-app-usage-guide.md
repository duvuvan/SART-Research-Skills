# Huong Dan Su Dung SART Research Graph Workflow Trong Codex App

Tai lieu nay huong dan cach cai dat, kich hoat va chay toan bo workflow trong Codex app cho mot nghien cuu cu the.

## 1. Muc Tieu

SART Research Graph Workflow giup bien mot thu vien tai lieu va ban thao thanh mot he thong co the kiem chung:

```text
research question
  -> source ingestion
  -> bibliography graph
  -> claim extraction
  -> citation crosswalk
  -> research graph
  -> metadata enrichment
  -> Mermaid / Cytoscape / Obsidian export
  -> manuscript writing
  -> scientific anti-slop polish
```

Nguyen tac quan trong:

```text
Khong dua claim vao manuscript neu chua co evidence location trong crosswalk.
```

## 2. Cai Dat Skill

Skill duoc cai tai:

```text
$env:USERPROFILE\.codex\skills\sart-research-graph-workflow
```

Trong PowerShell, nen dat bien dung chung:

```powershell
$skill="$env:USERPROFILE\.codex\skills\sart-research-graph-workflow"
```

Neu can cai lai tu thu muc skill hien co, dat ca folder `sart-research-graph-workflow` vao:

```text
%USERPROFILE%\.codex\skills\
```

Sau do mo lai Codex app neu skill chua xuat hien trong phien hien tai.

Kiem tra skill:

```powershell
python "$env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py" `
  "$skill"
```

Ket qua mong doi:

```text
Skill is valid!
```

## 3. Cai Dat Python Dependencies

Dependency bat buoc da dung cho validation:

```powershell
python -m pip install PyYAML
```

Dependency tuy chon:

```powershell
python -m pip install docling
```

Chi cai `docling` khi can chuyen PDF/DOCX/XLSX/PPTX/HTML/LaTeX/image sang Markdown va Docling JSON.

Semantic Scholar API key la tuy chon. Neu co:

```powershell
$env:SEMANTIC_SCHOLAR_API_KEY="your_api_key"
```

OpenAlex co the dung `--openalex-mailto you@example.com` de vao polite pool.

## 4. Tao Cau Truc Project Nghien Cuu

Moi nghien cuu phai co project rieng theo package `D00-D13`. Cac so nay la directory index, khong phai stage; pipeline dung `S0-S10` va quality gate dung `G0-G7`.

Khoi tao bang script chinh thuc:

```powershell
$project="<workspace>\my_new_study"
python "$skill\scripts\init_sart_project.py" `
  --project-root "$project" `
  --title "Study title" `
  --skill-version 2.9.0
```

## 5. Buoc 1 - Intake Trong Codex App

Trong Codex app, bat dau bang prompt:

```text
Use $sart-research-graph-workflow to set up the research intake for this project. Define the research question, scope, inclusion/exclusion criteria, expected argument, evidence types, and initial folder structure.
```

Neu can literature review rong hon, goi component SART native:

```text
Use $sart-deep-research with $sart-research-graph-workflow to define a literature review protocol for this study, then create the intake, protocol, search-log, and screening artifacts without advancing the gate until they are reviewed.
```

Output nen co:

```text
intake/research_question.md
intake/scope.md
intake/inclusion_exclusion_criteria.md
intake/search_strategy.md
```

## 6. Buoc 2 - Dua Nguon Vao Project

Dat file vao dung thu muc:

```text
sources/papers/        PDF, DOCX, HTML, downloaded papers
sources/bib/           Better BibTeX .bib
sources/zotero/        Zotero CSL JSON export
sources/notes/         reading notes, PDF notes, manual notes
manuscript/            draft manuscript, .tex, .docx, .md
crosswalks/            citation_crosswalk_*.md
```

## 7. Buoc 3 - Ingest BibTeX Hoac CSL JSON

Neu co BibTeX:

```powershell
python "$skill\scripts\ingest_bibtex.py" `
  --bib "$project\13_Project_References\bibliography\references.bib" `
  --out "$project\05_Integrity\graph\bibliography_graph.json" `
  --manifest "$project\05_Integrity\graph\bibliography_manifest.json"
```

Neu co CSL JSON:

```powershell
python "$skill\scripts\ingest_csl_json.py" `
  --csl "$project\13_Project_References\zotero\references.json" `
  --out "$project\05_Integrity\graph\bibliography_graph.json" `
  --manifest "$project\05_Integrity\graph\bibliography_manifest.json"
```

Prompt trong Codex app:

```text
Use $sart-research-graph-workflow to ingest the BibTeX/CSL JSON files in this project and summarize the bibliography graph: number of Paper nodes, missing DOI, missing year, duplicate-looking titles, and high-priority sources for review.
```

## 8. Buoc 4 - Optional Docling Ingestion

Neu can chuan hoa PDF/DOCX/HTML:

```powershell
python "$skill\scripts\docling_ingest.py" `
  --input "$project\sources" `
  --out-dir "$project\normalized"
```

Output:

```text
normalized/markdown/
normalized/docling_json/
normalized/manifest.json
```

Prompt trong Codex app:

```text
Use $sart-research-graph-workflow to inspect the normalized Markdown files and identify candidate claims for the Introduction and Discussion. Do not treat candidates as verified claims yet.
```

## 9. Buoc 5 - Claim Extraction

Dung Codex app de trich claim candidate:

```text
Use $sart-research-graph-workflow to extract candidate claims from the normalized Markdown, reading notes, and manuscript draft. Classify each claim as background, method, result, mechanism, limitation, recommendation, counterclaim, or definition. Assign IDs C-001, C-002, etc. Mark unverified claims as needs_evidence.
```

Output nen co:

```text
claims_extracted.md
claims.json
```

Luu y: claim extraction chi la de xuat. Claim chua duoc phep dua vao manuscript neu chua qua crosswalk.

## 10. Buoc 6 - Citation Crosswalk Verification

Dung skill `research-claim-crosswalk`:

```text
Use $research-claim-crosswalk with $sart-research-graph-workflow to create citation_crosswalk_discussion.md for the candidate claims. For each claim, include source type, citation/key, source title or local file, location, evidence used, and caveat. Do not invent missing source locations.
```

Dat file tai:

```text
crosswalks/citation_crosswalk_discussion.md
```

Crosswalk phai co cac cot toi thieu:

```markdown
| Manuscript claim / section role | Source type | Citation / key | Source title or local file | Location | Evidence used | Use and caveat |
|---|---|---|---|---|---|---|
```

## 11. Buoc 7 - Build Research Graph

Chay:

```powershell
python "$skill\scripts\build_research_graph.py" `
  --crosswalk-dir "$project\05_Integrity\crosswalks" `
  --out "$project\05_Integrity\graph\research_graph.json"
```

Sau do merge bibliography metadata vao graph:

```powershell
python "$skill\scripts\ingest_bibtex.py" `
  --bib "$project\13_Project_References\bibliography\references.bib" `
  --merge-graph "$project\05_Integrity\graph\research_graph.json" `
  --out "$project\05_Integrity\graph\research_graph.json"
```

Neu dung CSL JSON:

```powershell
python "$skill\scripts\ingest_csl_json.py" `
  --csl "$project\13_Project_References\zotero\references.json" `
  --merge-graph "$project\05_Integrity\graph\research_graph.json" `
  --out "$project\05_Integrity\graph\research_graph.json"
```

## 12. Buoc 8 - Scholarly Metadata Enrichment

Enrich qua OpenAlex va Semantic Scholar:

```powershell
python "$skill\scripts\enrich_scholarly_metadata.py" `
  --graph "$project\05_Integrity\graph\research_graph.json" `
  --out "$project\05_Integrity\graph\research_graph.json" `
  --provider both `
  --report "$project\05_Integrity\graph\enrichment_report.json"
```

Neu muon them citation/reference stubs:

```powershell
python "$skill\scripts\enrich_scholarly_metadata.py" `
  --graph "$project\05_Integrity\graph\research_graph.json" `
  --out "$project\05_Integrity\graph\research_graph.json" `
  --provider openalex `
  --include-references `
  --max-related 20 `
  --report "$project\05_Integrity\graph\enrichment_report.json"
```

Can nho:

```text
Citation count, abstract, concepts, and API metadata are discovery aids. They are not evidence for manuscript claims.
```

## 13. Buoc 9 - Validate Provenance

Chay:

```powershell
python "$skill\scripts\validate_graph_provenance.py" `
  --graph "$project\05_Integrity\graph\research_graph.json"
```

Ket qua mong doi:

```text
Graph provenance validation passed
```

Neu co loi missing location, quay lai crosswalk va bo sung page/table/figure/sheet/line/code path.

## 14. Buoc 10 - Export Visualization

Mermaid:

```powershell
python "$skill\scripts\export_mermaid.py" `
  --graph "$project\05_Integrity\graph\research_graph.json" `
  --out "$project\05_Integrity\graph\argument_graph.mmd"
```

Cytoscape:

```powershell
python "$skill\scripts\export_cytoscape.py" `
  --graph "$project\05_Integrity\graph\research_graph.json" `
  --out "$project\05_Integrity\graph\cytoscape.json"
```

Cytoscape HTML viewer:

```powershell
python "$skill\scripts\export_cytoscape_html.py" `
  --cytoscape "$project\05_Integrity\graph\cytoscape.json" `
  --out "$project\05_Integrity\graph\research_graph.html"
```

Obsidian:

```powershell
python "$skill\scripts\export_obsidian.py" `
  --graph "$project\05_Integrity\graph\research_graph.json" `
  --out-dir "$project\05_Integrity\graph\obsidian"
```

Obsidian-style notes HTML viewer:

```powershell
python "$skill\scripts\export_obsidian_html.py" `
  --notes-dir "$project\05_Integrity\graph\obsidian" `
  --out "$project\05_Integrity\graph\obsidian_notes.html"
```

Mo cac file sau bang trinh duyet:

```text
05_Integrity/graph/research_graph.html
05_Integrity/graph/obsidian_notes.html
```

Project-level HTML bundle:

```powershell
python "$skill\scripts\export_research_html_bundle.py" `
  --project "$project" `
  --out "$project\05_Integrity\graph\research_html\index.html" `
  --title "SART Research HTML Bundle"
```

Mo file sau bang trinh duyet de xem dashboard gom graph, notes, crosswalks va cac artifact lien quan:

```text
05_Integrity/graph/research_html/index.html
```

Trong `research_graph.html`, dung:

- `Node type filter` de an/hien Claim, Evidence, Paper, ManuscriptSection, Method, Dataset...
- `Hide labels` / `Show labels` de giam chu de len nhau khi graph day.
- Click vao node de focus neighborhood va inspect provenance.
- `Clear highlight` de quay lai graph day du.

Prompt trong Codex app:

```text
Use $sart-research-graph-workflow to inspect the generated research_graph.json, argument_graph.mmd, cytoscape.json, and Obsidian notes. Summarize unsupported claims, heavily caveated claims, contradictory evidence, and strongest supported argument paths.
```

## 15. Buoc 11 - Writing Integration

Chi viet manuscript sau khi graph va crosswalk da on.

Prompt:

```text
Use $sart-research-graph-workflow with $research-paper-writing to draft the Discussion section from the verified research graph and citation crosswalk. Only use supported or cautiously supported claims. Preserve caveats. Do not introduce claims outside the graph.
```

Output mong doi:

```text
section outline
paragraph roles
revised paragraphs
claim-evidence map
reviewer-risk notes
```

Neu can kiem tra nguoc:

```text
Use $research-claim-crosswalk to audit the drafted Discussion against the crosswalk and research graph. Flag any sentence that introduces a new claim, overstates causality, or lacks source location.
```

## 16. Buoc 12 - Scientific Anti-Slop Polish

Chi chay buoc nay sau khi claim da duoc verify.

Prompt:

```text
Use $sart-research-graph-workflow to run the SART Scientific Anti-Slop Writing Pass on this drafted section. Remove AI-like filler, formulaic contrasts, vague declaratives, empty intensifiers, and unnecessary meta-commentary. Preserve citations, technical terms, cautious language, standards references, and claim-evidence alignment. Do not introduce new claims. Produce a separate revised draft and a Markdown comparison table. Do not replace the original unless I explicitly approve.
```

Output nen co:

```text
<section_slug>_anti_slop_draft.md
<section_slug>_anti_slop_comparison.md
```

File comparison phai neu ro:

- cau/tu/cum tu goc.
- cau/tu/cum tu de xuat thay the.
- loai thay doi.
- ly do nen thay.
- citation/caveat/uncertainty nao duoc giu lai.
- trang thai: pending user review.

Sau khi polish, chay audit lai neu cau van thay doi claim strength:

```text
Use $research-claim-crosswalk to check whether the polished section preserved all evidence caveats, citation locations, and uncertainty language.
```

## 17. Runbook Rut Gon Cho Moi Nghien Cuu

1. Tao project folders.
2. Dat `.bib` / CSL JSON / PDFs / notes / manuscript vao `sources/`.
3. Ingest BibTeX hoac CSL JSON.
4. Optional: chay Docling cho PDFs/DOCX/HTML.
5. Extract candidate claims trong Codex app.
6. Tao `citation_crosswalk_*.md` bang `research-claim-crosswalk`.
7. Build `research_graph.json`.
8. Merge bibliography metadata.
9. Optional: enrich OpenAlex/Semantic Scholar.
10. Validate provenance.
11. Export Mermaid/Cytoscape/Obsidian and browser-viewable HTML viewers.
12. Export project-level HTML bundle.
13. Draft manuscript voi `research-paper-writing`.
14. Run scientific anti-slop polish as separate draft + comparison.
15. User review/approval before applying changes.
16. Audit lai claim-evidence truoc khi final.

## 18. Checklist Truoc Khi Viet

- [ ] Research question ro rang.
- [ ] Scope va exclusion criteria da co.
- [ ] Thu vien references da ingest.
- [ ] PDFs/DOCX quan trong da doc hoac normalize.
- [ ] Candidate claims da gan ID.
- [ ] Crosswalk co source location.
- [ ] Mechanistic claims co caveat.
- [ ] Research graph da build.
- [ ] Provenance validation pass.
- [ ] Visualization da duoc kiem tra.
- [ ] HTML graph viewer da duoc mo tren trinh duyet neu can xem do thi mang luoi.

## 19. Checklist Truoc Khi Gui Manuscript

- [ ] Khong con unsupported claim.
- [ ] Study-result claims dua tren internal data/code.
- [ ] Literature claims co source location.
- [ ] Contradictory evidence duoc xu ly.
- [ ] Causal/mechanistic wording da cautious.
- [ ] Moi paragraph co argument role.
- [ ] AI-like filler va formulaic prose da duoc cat bo.
- [ ] Caveat, uncertainty language va technical qualifiers van duoc giu.
- [ ] Ban anti-slop draft va comparison da duoc review truoc khi thay the ban goc.
- [ ] Citation style phu hop journal.
- [ ] Crosswalk va graph duoc luu cung project.

## 20. Mau Prompt Day Du Cho Codex App

```text
Use $sart-research-graph-workflow with $research-claim-crosswalk and $research-paper-writing for this project.

Project path: <project>
Goal: build an evidence-grounded argument graph and draft the Discussion section.

Workflow:
1. Inspect intake, sources, bibliography files, manuscript draft, and existing crosswalks.
2. Ingest BibTeX/CSL JSON if present.
3. Use Docling only if source PDFs/DOCX need normalization.
4. Extract candidate claims and classify them.
5. Create or update citation_crosswalk_discussion.md with exact source locations.
6. Build research_graph.json and merge bibliography metadata.
7. Enrich Paper nodes with OpenAlex/Semantic Scholar if DOI or citekeys are available.
8. Validate provenance.
9. Export Mermaid, Cytoscape JSON, Obsidian notes, browser HTML viewers, and the project-level HTML bundle.
10. Draft the Discussion only from supported or cautiously supported claims.
11. Run a scientific anti-slop pass as a separate draft and Markdown comparison while preserving citations, caveats, uncertainty language, and claim-evidence alignment.
12. Do not apply anti-slop changes to the original manuscript until user approval.

Rules:
- Do not invent missing source locations.
- Do not use citation counts as evidence.
- Do not overstate mechanisms.
- Keep unsupported claims as TODO or remove them from prose.
```

## 21. Troubleshooting

### Skill khong kich hoat

Kiem tra skill nam dung folder:

```text
$skill\SKILL.md
```

Mo lai Codex app neu can.

### `quick_validate.py` loi thieu yaml

Chay:

```powershell
python -m pip install PyYAML
```

### Docling chua cai

Neu script bao:

```text
Docling is not installed. Install with: python -m pip install docling
```

Chay:

```powershell
python -m pip install docling
```

### OpenAlex/Semantic Scholar khong enrich duoc

Kiem tra:

- DOI co dung khong.
- Internet co ket noi khong.
- Semantic Scholar co bi rate limit khong.
- Thu `--provider openalex` neu `--provider both` gap loi API.

### Graph validation bao missing location

Sua crosswalk. Khong sua graph JSON bang tay tru khi can debug. Evidence edge phai co location.

## 22. Maintenance

Sau khi sua skill:

```powershell
python "$env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py" `
  "$skill"
```

Kiem tra script:

```powershell
python -m py_compile `
  "$skill\scripts\build_research_graph.py" `
  "$skill\scripts\docling_ingest.py" `
  "$skill\scripts\enrich_scholarly_metadata.py" `
  "$skill\scripts\export_cytoscape.py" `
  "$skill\scripts\export_cytoscape_html.py" `
  "$skill\scripts\export_mermaid.py" `
  "$skill\scripts\export_obsidian.py" `
  "$skill\scripts\export_obsidian_html.py" `
  "$skill\scripts\export_research_html_bundle.py" `
  "$skill\scripts\graph_utils.py" `
  "$skill\scripts\ingest_bibtex.py" `
  "$skill\scripts\ingest_csl_json.py" `
  "$skill\scripts\validate_graph_provenance.py"
```


