# Synthetic Study Example

This example contains a minimal synthetic citation crosswalk for testing graph generation without private manuscripts or copyrighted papers.

Run from the repository root:

```powershell
python ".\scripts\build_research_graph.py" `
  --crosswalk-dir ".\examples\synthetic-study\crosswalks" `
  --out ".\examples\synthetic-study\graph\research_graph.json"

python ".\scripts\export_cytoscape.py" `
  --graph ".\examples\synthetic-study\graph\research_graph.json" `
  --out ".\examples\synthetic-study\graph\cytoscape.json"

python ".\scripts\export_cytoscape_html.py" `
  --cytoscape ".\examples\synthetic-study\graph\cytoscape.json" `
  --out ".\examples\synthetic-study\graph\research_graph.html" `
  --title "SART Synthetic Research Graph"
```

Open `examples/synthetic-study/graph/research_graph.html` in a browser.

Delete generated `graph/` outputs before publishing a clean release unless you intentionally want to include sample outputs.
