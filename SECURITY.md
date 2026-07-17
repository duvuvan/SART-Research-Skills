# Security Policy

## Supported Version

Security and privacy fixes are applied to the latest release listed in `VERSION`. Older project packages should be migrated or evaluated case by case.

## Reporting

Use GitHub private vulnerability reporting when it is enabled for the repository. Do not place credentials, private manuscripts, participant data, laboratory records, or exploitable details in a public issue.

For ordinary defects that do not expose sensitive information, open a public issue with a minimal synthetic reproducer.

## Security Boundary

- External model adapters transmit selected artifact text only after explicit consent.
- API keys are read from environment variables and must never be committed.
- `review_scope_guard.py` constrains participating SART scripts; it is not an operating-system sandbox.
- HTML graph viewers load Cytoscape.js from a public CDN unless assets are bundled separately. Treat untrusted HTML and source text as data.
- Hash and provenance checks establish recorded file identity and lineage, not authenticity or scientific correctness.

See `references/cross-model-verification.md`, `references/reviewer-v2.md`, and `.gitignore` for additional controls.
