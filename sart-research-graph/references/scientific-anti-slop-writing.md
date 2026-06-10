# Scientific Anti-Slop Writing Pass

Apply after a draft has been produced from a verified argument graph. The goal is to remove AI-like prose patterns while **preserving** scientific precision, uncertainty language, and claim-evidence alignment.

> ⚠️ **Mandatory procedure:** Produce a SEPARATE revised draft. Do not overwrite the original. Wait for explicit user approval before applying changes.

---

## Patterns to Remove

### 1. AI filler phrases

| Remove | Replace with |
|--------|-------------|
| "It is worth noting that" | — (state directly) |
| "Importantly," | — (remove) |
| "Furthermore," / "Moreover," | — or restructure |
| "It is evident that" | state the evidence directly |
| "This highlights the importance of" | state the specific implication |
| "Shed light on" | clarify, show, reveal |
| "Robust" (used vaguely) | specify the actual quality metric |
| "State-of-the-art" | name the specific method or instrument |
| "Significantly" (without a value) | provide the actual value or statistic |
| "Groundbreaking" / "Transformative" | describe the specific impact |

### 2. Vague declaratives

❌ "X is important for Y."
✅ "X reduced measurement uncertainty by 15% in this context (Author 2023, p. 8)."

### 3. Formulaic contrasts (overused "While A, B" structure)

❌ Repeated use of "While Method A offers X, Method B provides Y."
✅ Report specific performance data for each, then state the contrast with a concrete metric.

### 4. Empty intensifiers

| Remove | Replace with |
|--------|-------------|
| "highly significant" | p < 0.001; or state the effect size |
| "very accurate" | bias < X% (per the accepted criterion) |
| "excellent agreement" | state the numerical agreement metric |
| "wide range" | specify the actual range |

### 5. Throat-clearing openers

❌ "In recent years, [topic] has attracted increasing attention..."
✅ "[Topic] affects [outcome] by [mechanism] (Author 2023)."

---

## What to Preserve

| Preserve | Reason |
|---------|--------|
| All citations and source locations | Provenance integrity |
| Caveats and uncertainty language | Scientific accuracy |
| Technical terminology | Domain precision |
| Uncertainty intervals (±, confidence levels) | Metrological correctness |
| Method limits (detection limits, applicable ranges) | Analytical specificity |
| Conditional language for mechanistic claims | Caveat compliance |
| Calibrated hedges ("may contribute", "suggests") | Epistemic honesty |

---

## Required Output Format

```markdown
## ANTI-SLOP AUDIT — [Section name]

### Issues identified:
| # | Location | Pattern | Severity |
|---|---------|---------|---------|
| 1 | Para 2, line 3 | Vague declarative: "X is important" | Medium |
| 2 | Para 4 | Filler: "It is worth noting" | Low |

### Proposed revised draft:
[Full revised section]

### Change log:
| # | Before | After | Reason |
|---|--------|-------|--------|
| 1 | "X is important for Y" | "X reduced bias by 12% (Author 2023, p. 5)" | Replaced vague with specific |

### Provenance check:
- [ ] All claims retain citations after revision
- [ ] No new claims introduced
- [ ] Caveats preserved
- [ ] Claim strength unchanged

---
⚠️ This is a SEPARATE draft. Do NOT apply to the source manuscript without explicit user approval.
```

---

## Crosswalk Safety Check After Revision

If prose revision changes claim strength (e.g., "may" → "does"), re-check the crosswalk:

1. Compare claim strength before and after
2. Verify the evidence status still matches
3. If strengthened: upgrade the evidence status or weaken the language
4. If weakened: check consistency across the rest of the manuscript
