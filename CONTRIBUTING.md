# Contributing

Contributions are welcome when they improve evidence traceability, scientific restraint, reproducibility, accessibility, or cross-platform operation.

## Before Opening A Change

1. Check the current `VERSION`, `CHANGELOG.md`, open issues, and capability boundaries.
2. Do not include manuscripts, PDFs, unpublished results, credentials, personal data, laboratory records, or restricted standards.
3. For scientific calculations, state the supported design, estimand, assumptions, failure behavior, and unsupported cases.
4. For model-assisted features, preserve explicit consent, provider boundaries, failure states, and advisory status.
5. Keep proposed manuscript revisions separate from source text until user approval.

## Required Validation

Run from the repository root:

```powershell
python scripts/validate_public_package.py --root .
python -m compileall -q scripts tests
python -m unittest discover -s tests -v
```

Changes to a script, schema, gate, or calculation require focused regression tests. Documentation-only claims must remain consistent with executable behavior and `references/capability-claims-audit.md`.

## Pull Request Content

Describe:

- the problem and affected workflow stage;
- files and contracts changed;
- scientific or privacy risks;
- tests run and their results;
- backward-compatibility impact;
- any claim that still depends on expert judgment or an external provider.

By contributing, you agree that your contribution is provided under the repository's MIT license.
