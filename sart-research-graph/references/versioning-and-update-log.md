# Versioning and Update Log

Use this reference when changing, releasing, or syncing SART Research Graph Workflow.

## Files

| File | Purpose |
|---|---|
| `VERSION` | Canonical current package version. |
| `CHANGELOG.md` | Human-readable update history. |
| `GITHUB_READINESS.md` | Release checklist for public upload. |
| `references/upstream-repo-synthesis.md` | Design rationale and upstream comparison. |

## Version Rules

- Patch version: bug fix, typo, small documentation clarification, script compatibility fix.
- Minor version: new script, new reference module, new export mode, new gate, new workflow mode.
- Major version: graph schema break, output contract break, changed provenance rule, or license/redistribution model change.

## Update Procedure

1. Change the relevant skill files.
2. Update `VERSION`.
3. Add a top entry to `CHANGELOG.md`.
4. If public behavior changed, update `README.md` and `GITHUB_READINESS.md`.
5. Run skill validation.
6. Compile Python scripts.
7. Run a synthetic smoke test when graph/export scripts changed.
8. Scan for private paths, secrets, and generated outputs.

## Required Validation Commands

```powershell
$env:PYTHONUTF8="1"
python "$env:USERPROFILE\.codex\skills\.system\skill-creator\scripts\quick_validate.py" "<skill-or-repo-path>"
```

```powershell
$files = Get-ChildItem -Recurse -Filter *.py "<skill-or-repo-path>\scripts" | ForEach-Object { $_.FullName }
python -m py_compile @files
```

## Public Release Scan

```powershell
rg -n "C:\\|I:\\|Users|password|secret|token|api_key|\.env|confidential|internal only" "<repo-path>"
```

Hits in documentation that merely tell users not to commit secrets are acceptable. Real values are not.
