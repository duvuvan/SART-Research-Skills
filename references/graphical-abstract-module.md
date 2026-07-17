# Graphical Abstract Module

Use this module when the user wants a journal-style graphical abstract, visual summary, or browser-viewable visual communication artifact.

## Purpose

Convert the verified SART research graph into a concise visual story:

```text
Problem / context -> method or evidence base -> key finding / argument -> implication
```

The graphical abstract must be evidence-safe. It cannot introduce claims that are absent from the crosswalk or graph.

## Required Inputs

Preferred:

- `05_Integrity/graph/research_graph.json`
- `graph/cytoscape.json`
- `citation_crosswalk_*.md`
- target journal or format requirement if available

Optional:

- manuscript abstract;
- figure/table captions;
- color/brand constraints;
- preferred visual language.

## Output Options

- `exports/graphical_abstract.html`
- `exports/graphical_abstract.svg`
- `exports/graphical_abstract_notes.md`

## Design Rules

- Use four to six visual blocks at most.
- Do not crowd the canvas with graph details.
- Use claim labels shortened for visual communication.
- Preserve caveats in notes, not necessarily in large headline text.
- Avoid unsupported visual metaphors.
- Include a provenance notes panel or companion Markdown file.
- Keep the abstract readable on a 16:9 slide and in a manuscript submission preview.

## Suggested Story Shapes

### Evidence Pipeline

```text
Research question -> source library -> claim audit -> graph validation -> manuscript argument
```

### Scientific Finding

```text
Problem -> analytical method/data -> evidence pattern -> interpretation -> implication
```

### Review Paper

```text
Field gap -> screened literature -> evidence clusters -> consensus/contradiction -> research agenda
```

### Proficiency Testing / Laboratory Quality

```text
PT challenge -> participant data -> robust statistics / uncertainty -> performance interpretation -> quality action
```

## Script

Use:

```powershell
python "<skill>\scripts\export_graphical_abstract.py" `
  --graph "<project>\05_Integrity\graph\research_graph.json" `
  --out-html "<project>\11_Abstract_GraphicalAbstract\graphical_abstract\graphical_abstract.html" `
  --out-svg "<project>\11_Abstract_GraphicalAbstract\graphical_abstract\graphical_abstract.svg" `
  --title "Graphical Abstract"
```

The generated visual is a starting point. The user or Codex should inspect it for wording, claim strength, and fit to the target venue.
