# LaTeX Formatting and Build Pipeline

## Purpose

Use the v2.6 LaTeX pipeline to create an editable `.tex` manuscript, compile PDF when a TeX engine is available, and preserve a machine-readable build report. Generated output is a draft until visually inspected against the target venue instructions.

## Profiles

Profiles are defined in `shared/templates/latex/profiles.json`:

| Profile | Document class | Default bibliography |
|---|---|---|
| `article` | `article` | biblatex/biber numeric |
| `apa7` | `apa7` | biblatex/biber APA |
| `ieee` | `IEEEtran` | BibTeX/IEEEtran |
| `elsevier` | `elsarticle` | BibTeX/elsarticle-num |
| `acm` | `acmart` | BibTeX/ACM-Reference-Format |
| `achemso` | `achemso` | BibTeX/achemso |

The class/package must be installed in the selected TeX distribution. A profile is a starting configuration, not proof of venue compliance. Copy an official venue template into `12_Templates/latex/` when the venue requires one and record its source/license.

## Native Conversion

```powershell
python "<skill>\scripts\format_manuscript.py" `
  --input "<project>\04_Draft\draft_v0.md" `
  --out "<project>\07_Final\latex_build\manuscript.tex" `
  --format latex `
  --latex-backend native `
  --latex-profile achemso `
  --title "Manuscript title" `
  --author "First Author" `
  --author "Second Author" `
  --bibliography "<project>\13_Project_References\bibliography\references.bib"
```

The native backend supports frontmatter metadata, headings, paragraphs, emphasis, inline code, hyperlinks, citekeys in `[@key]` form, lists, block quotes, fenced code, display mathematics, and pipe tables. Complex Markdown, custom environments, advanced equations, multi-panel figures and venue-specific author affiliations require manual LaTeX editing or Pandoc/custom templates.

## Compile and Validate

Compile during conversion with `--compile --latex-engine auto`, or separately:

```powershell
python "<skill>\scripts\compile_latex.py" `
  --tex "<project>\07_Final\latex_build\manuscript.tex" `
  --engine auto `
  --bibliography-engine auto `
  --out-dir "<project>\07_Final\latex_build" `
  --report "<project>\05_Integrity\reports\latex_build.json"
```

Engine priority for `auto`: Tectonic, XeLaTeX, LuaLaTeX, pdfLaTeX. The compiler runs the TeX engine, the detected bibliography engine when required, and additional TeX passes. It reports undefined citations/references, errors, package warnings, and overfull/underfull boxes.

## Final Gate

Before submission:

- inspect every rendered page;
- verify title, author order, affiliations and corresponding author;
- verify equations, tables, figures, captions, units and symbols;
- resolve undefined references and citations;
- inspect overfull boxes and page breaks;
- verify bibliography style and DOI formatting;
- compare against the current official venue template;
- retain `.tex`, bibliography, figures, command log, build report and PDF.
