# Claim-Source Linking — Per-Claim Citation Audit

Audit each assertion in a manuscript passage to ensure every claim is linked to a specific, verifiable source. Can be run standalone or as Phase F within the `academic-pipeline` integrity check.

See also: `academic-pipeline/references/claim_source_linking_module.md`

---

## Claim Verdicts

| Verdict | Meaning | Action |
|---------|---------|--------|
| ✅ `VERIFIED` | Source confirms claim; location confirmed | OK to use |
| ⚠️ `PARTIAL` | Source confirms partially | Add caveat in prose |
| ❌ `MISMATCH` | Source contradicts the claim | Correct figure or find the right source |
| 🔍 `MISSING` | No source found | Find a source or mark `[NEEDS SOURCE]` |
| 📌 `INFERRED` | Deducible from source but not explicit | Consider adding a caveat |

---

## Output Format (Standalone Mode)

Paste a passage and a reference list → Claude audits:

```
📄 ORIGINAL PASSAGE:
"[original text]"

🔍 CLAIM ANALYSIS:
───────────────────────────────────────
CLAIM 1: "[specific assertion]"
  SOURCE:  Author et al. (2023, p. 4, Table 2)
  VERDICT: ✅ VERIFIED
  MATCH:   Direct — source reports X; manuscript states X
───────────────────────────────────────
CLAIM 2: "[specific assertion]"
  SOURCE:  [MISSING] ⚠️
  VERDICT: 🔍 MISSING
  ACTION:  Search the primary literature or mark [NEEDS SOURCE]
───────────────────────────────────────
CLAIM 3: "[specific assertion]"
  SOURCE:  Jones (2019)
  VERDICT: ❌ MISMATCH
  ISSUE:   Jones (2019) reports 15%; manuscript states 25%. Wrong source or transcription error.
  ACTION:  Correct the figure or find a source supporting 25%.
───────────────────────────────────────

📊 SUMMARY:
  Total: [N] | ✅ [N] | ⚠️ [N] | ❌ [N] | 🔍 [N] | 📌 [N]

  BLOCKING (must resolve):
  - [list MISMATCH and critical MISSING items]

  NON-BLOCKING (recommended):
  - [list PARTIAL and INFERRED items]
```

---

## Integration with `integrity_verification_agent`

Claim-Source Linking is **Phase F**, an optional extension to the `integrity_verification_agent` in `academic-pipeline`. It runs after the five standard phases (references → citation context → statistical data → originality → claims).

**Activate Phase F when:**
- `ARS_CLAIM_AUDIT=1` is set
- The user requests `claim-link` or `audit citations`
- Phase E finds two or more issues (auto-suggest)
