# SART Scientific Anti-Slop Writing Pass

## Purpose

Use this pass after evidence verification and drafting. It removes AI-like prose patterns while preserving scientific precision, source caveats, citations, and claim-evidence alignment.

This pass is adapted for academic and applied scientific writing. It learns from the public `hardikpandya/stop-slop` skill concept, but it is not a copy of that skill. The SART version is more conservative because manuscript prose must preserve technical nuance.

## When To Use

Use after:

1. Claims are mapped in `citation_crosswalk_*.md`.
2. The research graph has been built or reviewed.
3. A manuscript section draft exists.

Do not use before evidence verification. Style cleanup must not hide unsupported claims.

## Core Rule

Improve directness without weakening scientific auditability.

Never overwrite the original manuscript section during this pass. Produce a revised draft as a separate file or separate response block, plus a Markdown comparison file that explains exactly what changed and why. The user decides whether to approve, reject, or partially apply the revision.

Never remove:

- citations.
- required caveats.
- uncertainty language supported by evidence limitations.
- technical terms.
- method details.
- standards references.
- statistical qualifiers that change meaning.

## Remove Or Rewrite

### Throat-Clearing

Remove openings that announce rather than state:

- "It is worth noting that..."
- "It should be noted that..."
- "This section discusses..."
- "In this section, we..."
- "The important point is..."
- "This is important because..."

Better:

```text
The observed dispersion was higher for Pb than for Cd.
```

### Meta-Commentary

Avoid explaining the manuscript's movement unless the journal style requires signposting:

- "The following section will..."
- "As discussed above..."
- "As we will see..."
- "This paper aims to explore..." when the aim is already stated.

Use precise transitions:

```text
These results motivate a closer examination of method-specific metadata.
```

### Vague Declaratives

Replace broad claims with specific implications:

Avoid:

```text
The implications are significant.
```

Better:

```text
The result indicates that assigned-value uncertainty should be reported alongside z-scores when participant dispersion is high.
```

### Formulaic Contrasts

Avoid repeated "not X but Y" structures when a direct statement works.

Avoid:

```text
The issue is not the z-score itself, but the interpretation of z-score distributions without metadata.
```

Better:

```text
Interpreting z-score distributions requires method and metadata context.
```

### False Agency

Do not let inanimate objects perform human actions when the actor matters.

Use carefully:

- "The data suggest..." is acceptable when it means "the observed pattern supports..."
- "The data prove..." is not acceptable unless the study design supports proof-level language.

Prefer:

```text
The observed pattern is consistent with matrix-related variability.
```

### Empty Intensifiers

Remove words that add emphasis without information:

- very
- really
- clearly when not demonstrated
- simply
- obviously
- importantly when the importance is not specified
- significantly when not statistical

Keep modifiers that carry technical meaning:

- statistically significant.
- analytically relevant.
- operationally defined.
- substantially higher when backed by quantified results.

### Over-Polished AI Rhythm

Watch for:

- every paragraph ending with a punchline.
- repeated three-part lists.
- repeated sentence lengths.
- dramatic fragments.
- generic high-level closing sentences.

Fix by adding evidence, narrowing the claim, or ending with a concrete implication.

## Academic Exceptions

Do not apply general prose rules mechanically.

### Passive Voice

Passive voice is acceptable when:

- the actor is irrelevant or unknown.
- methods convention favors the procedure over the operator.
- the sentence reports a standardized procedure.

Acceptable:

```text
Samples were digested using nitric acid before ICP-MS analysis.
```

Prefer active voice when the actor matters:

```text
The coordinating laboratory assigned target values using robust consensus statistics.
```

### Hedges And Caveats

Keep cautious language when evidence is indirect:

- may reflect
- could arise from
- is consistent with
- is compatible with
- suggests
- supports follow-up investigation

Do not rewrite cautious claims into certainty.

### Technical Lists

Three-item lists are acceptable when they are technical categories, standards, analytes, or workflow steps.

Do not shorten lists if doing so removes required scope.

## SART Anti-Slop Checklist

Before finalizing a section, check:

1. Are any sentences announcing importance instead of naming the specific implication?
2. Are any paragraphs performing a generic AI-style setup before making the point?
3. Are any causal claims stronger than the crosswalk allows?
4. Did style editing remove uncertainty, caveats, or source limits?
5. Are technical modifiers retained only when they carry meaning?
6. Are method descriptions conventional and clear?
7. Does each paragraph still map to the research graph or crosswalk?
8. Does the section sound like scientific prose rather than promotional commentary?

## Output Contract

When running this pass, return:

1. Original source path or section name.
2. Revised draft path or clearly separated revised draft block.
3. Comparison/audit Markdown path or clearly separated comparison table.
4. A short list of removed AI-like patterns.
5. A list of caveats, citations, uncertainty language, and technical qualifiers deliberately preserved.
6. Any claims that still sound unsupported or overconfident.
7. A clear note that the original was not replaced and user approval is required before applying changes.

## File Outputs

When working with local files, write outputs next to the source or in a `drafts/` or `revision_notes/` folder.

Recommended naming:

```text
<section_slug>_anti_slop_draft.md
<section_slug>_anti_slop_comparison.md
```

For example:

```text
discussion_anti_slop_draft.md
discussion_anti_slop_comparison.md
```

Do not replace:

```text
discussion.md
main.tex
manuscript.docx
```

unless the user explicitly approves applying the revision.

## Comparison Markdown Format

Use this structure:

```markdown
# Scientific Anti-Slop Comparison - <Section>

Purpose: compare the original section against the anti-slop draft. The original file was not modified.

## Summary

- Original source: `<path or section>`
- Draft output: `<path>`
- Approval status: pending user review

## Sentence-Level Changes

| ID | Original text | Revised text | Change type | Rationale | Evidence/caveat safety |
|---|---|---|---|---|---|
| S1 | ... | ... | remove filler / clarify implication / preserve caveat | ... | Citation retained; caveat retained |

## Word/Phrase-Level Changes

| Original phrase | Replacement | Reason |
|---|---|---|
| It is worth noting that | Removed | Throat-clearing; sentence can state the finding directly |

## Preserved Scientific Constraints

- Citations preserved:
- Caveats preserved:
- Uncertainty language preserved:
- Technical terms preserved:

## Items Requiring User Approval

- ...

## Do Not Apply Automatically

The revised draft is a proposal. Apply only after user review and approval.
```

## Change Types

Use consistent labels:

- remove filler.
- remove meta-commentary.
- clarify implication.
- reduce overstatement.
- preserve caveat.
- preserve technical term.
- improve flow.
- split sentence.
- merge sentence.
- no change.

## Approval Rule

End every local-file anti-slop pass with:

```text
Original file unchanged. Draft and comparison are ready for user review. Apply changes only after explicit approval.
```

## Prompt Template

```text
Use the SART Scientific Anti-Slop Writing Pass on this section. Remove AI-like filler, formulaic contrasts, vague declaratives, empty intensifiers, and unnecessary meta-commentary. Preserve citations, technical terms, cautious language, standards references, and claim-evidence alignment. Do not introduce new claims.
Produce a separate revised draft and a Markdown comparison table. Do not replace the original text unless I explicitly approve.
```
