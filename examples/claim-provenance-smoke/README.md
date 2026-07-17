# Claim Provenance v3 Smoke Example

This synthetic example tests software plumbing only. It contains no real scientific finding.

Run from the repository root:

```powershell
$example = "examples\claim-provenance-smoke"
$out = Join-Path $env:TEMP "sart-claim-provenance-smoke"
New-Item -ItemType Directory -Force -Path $out | Out-Null

python scripts\claim_integrity_v2.py audit `
  --claims "$example\claims.json" `
  --source-root $example `
  --judgments "$example\semantic_judgments.json" `
  --manuscript "$example\manuscript.md" `
  --require-semantic `
  --out "$out\claim_integrity_audit.json"

python scripts\claim_provenance_v3.py scan-manuscript `
  --manuscript "$example\manuscript.md" `
  --out "$out\manuscript_map.json"

python scripts\claim_provenance_v3.py build `
  --manuscript-map "$out\manuscript_map.json" `
  --claim-audit "$out\claim_integrity_audit.json" `
  --out "$out\claim_provenance_bundle.json" `
  --graph-out "$out\claim_provenance_graph.json"

python scripts\export_cytoscape.py `
  --graph "$out\claim_provenance_graph.json" `
  --out "$out\claim_provenance_cytoscape.json"

python scripts\export_cytoscape_html.py `
  --cytoscape "$out\claim_provenance_cytoscape.json" `
  --out "$out\claim_provenance_viewer.html" `
  --title "SART Claim Provenance Smoke Test"
```

Expected result: the audit and bundle are gate-ready, end-to-end traceability is `1.0`, and the HTML graph contains ManuscriptStatement, CitationAct, Claim, EvidenceSpan, and Paper nodes.
