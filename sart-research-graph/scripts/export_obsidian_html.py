#!/usr/bin/env python3
"""Build a browser-viewable HTML index for Obsidian-style Markdown notes."""

from __future__ import annotations

import argparse
import html
import json
import re
from pathlib import Path


HTML_TEMPLATE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>__TITLE__</title>
  <style>
    :root {
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      --bg: #f6f7f9;
      --panel: #ffffff;
      --text: #1f2937;
      --muted: #667085;
      --border: #d8dee9;
      --accent: #2563eb;
    }
    * { box-sizing: border-box; }
    body { margin: 0; color: var(--text); background: var(--bg); }
    header {
      height: 56px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 0 18px;
      background: var(--panel);
      border-bottom: 1px solid var(--border);
    }
    h1 { font-size: 16px; margin: 0; }
    .meta { color: var(--muted); font-size: 13px; }
    main {
      display: grid;
      grid-template-columns: 340px minmax(0, 1fr);
      height: calc(100vh - 56px);
      min-height: 560px;
    }
    nav {
      border-right: 1px solid var(--border);
      background: var(--panel);
      overflow: auto;
      padding: 12px;
    }
    article {
      overflow: auto;
      padding: 28px;
      background: #fbfcff;
    }
    input {
      width: 100%;
      height: 34px;
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 0 10px;
      margin-bottom: 12px;
      font: inherit;
      font-size: 13px;
    }
    .note {
      display: block;
      width: 100%;
      text-align: left;
      border: 0;
      border-bottom: 1px solid #eef1f6;
      background: transparent;
      padding: 9px 6px;
      cursor: pointer;
      color: var(--text);
      font: inherit;
    }
    .note:hover, .note.active { background: #eef4ff; }
    .note strong { display: block; font-size: 13px; }
    .note span { display: block; color: var(--muted); font-size: 12px; margin-top: 2px; }
    article h2 { margin-top: 0; }
    article pre {
      white-space: pre-wrap;
      overflow-wrap: anywhere;
      background: #f1f5f9;
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 12px;
    }
    a.wikilink {
      color: var(--accent);
      text-decoration: none;
      border-bottom: 1px dotted var(--accent);
      cursor: pointer;
    }
    .empty { color: var(--muted); }
    @media (max-width: 860px) {
      main { grid-template-columns: 1fr; grid-template-rows: 42vh auto; }
      nav { border-right: 0; border-bottom: 1px solid var(--border); }
    }
  </style>
</head>
<body>
  <header>
    <h1>__TITLE__</h1>
    <span class="meta">__COUNT__ notes</span>
  </header>
  <main>
    <nav>
      <input id="search" type="search" placeholder="Search notes">
      <div id="list"></div>
    </nav>
    <article id="viewer">
      <h2>No note selected</h2>
      <p class="empty">Select a note from the left panel. Wikilinks are clickable when the target note exists in this export.</p>
    </article>
  </main>
  <script id="notes-data" type="application/json">__NOTES_JSON__</script>
  <script>
    let notes = [];
    try {
      notes = JSON.parse(document.getElementById('notes-data').textContent);
    } catch (err) {
      document.getElementById('viewer').innerHTML = `<h2>Could not parse embedded notes JSON</h2><p class="empty">${err.message}</p>`;
    }
    const byId = Object.fromEntries(notes.map(n => [n.id, n]));
    const list = document.getElementById('list');
    const viewer = document.getElementById('viewer');
    let activeId = null;

    function escapeHtml(text) {
      return String(text).replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
    }

    function renderMarkdown(text) {
      let body = escapeHtml(text);
      body = body.replace(/^---[\\s\\S]*?---\\n?/, '');
      body = body.replace(/\\[\\[([^\\]]+)\\]\\]/g, (_, id) => {
        const clean = id.trim();
        return byId[clean] ? `<a class="wikilink" data-id="${escapeHtml(clean)}">[[${escapeHtml(clean)}]]</a>` : `[[${escapeHtml(clean)}]]`;
      });
      body = body.replace(/^# (.+)$/gm, '<h2>$1</h2>');
      body = body.replace(/^## (.+)$/gm, '<h3>$1</h3>');
      body = body.replace(/^- (.+)$/gm, '<li>$1</li>');
      body = body.replace(/(<li>[\\s\\S]*?<\\/li>)/g, '<ul>$1</ul>');
      body = body.replace(/\\n{2,}/g, '</p><p>');
      return `<p>${body}</p>`;
    }

    function renderList(filter = '') {
      const q = filter.toLowerCase();
      const filtered = notes.filter(n => `${n.id} ${n.title} ${n.folder} ${n.text}`.toLowerCase().includes(q));
      list.innerHTML = filtered.map(n => `
        <button class="note ${n.id === activeId ? 'active' : ''}" data-id="${escapeHtml(n.id)}">
          <strong>${escapeHtml(n.title || n.id)}</strong>
          <span>${escapeHtml(n.folder)} Â· ${escapeHtml(n.id)}</span>
        </button>
      `).join('') || '<p class="empty">No matching notes.</p>';
    }

    function openNote(id) {
      const note = byId[id];
      if (!note) return;
      activeId = id;
      viewer.innerHTML = renderMarkdown(note.text);
      renderList(document.getElementById('search').value);
    }

    list.addEventListener('click', e => {
      const button = e.target.closest('[data-id]');
      if (button) openNote(button.dataset.id);
    });
    viewer.addEventListener('click', e => {
      const link = e.target.closest('.wikilink');
      if (link) openNote(link.dataset.id);
    });
    document.getElementById('search').addEventListener('input', e => renderList(e.target.value));
    renderList();
  </script>
</body>
</html>
"""


def json_for_script(value: object) -> str:
    """Serialize JSON safely for an application/json script tag."""
    return (
        json.dumps(value, ensure_ascii=False)
        .replace("</", "<\\/")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )


def note_id_from_path(path: Path) -> str:
    return path.stem


def title_from_text(path: Path, text: str) -> str:
    for line in text.splitlines():
        match = re.match(r"#\s+(.+)", line)
        if match:
            return match.group(1).strip()
    return path.stem


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--notes-dir", required=True, help="Directory produced by export_obsidian.py")
    parser.add_argument("--out", required=True, help="Output HTML file")
    parser.add_argument("--title", default="SART Research Notes", help="HTML page title")
    args = parser.parse_args()

    notes_dir = Path(args.notes_dir)
    notes = []
    for path in sorted(notes_dir.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        notes.append(
            {
                "id": note_id_from_path(path),
                "title": title_from_text(path, text),
                "folder": str(path.parent.relative_to(notes_dir)) if path.parent != notes_dir else ".",
                "text": text,
            }
        )

    rendered = (HTML_TEMPLATE
        .replace("__TITLE__", html.escape(args.title))
        .replace("__COUNT__", str(len(notes)))
        .replace("__NOTES_JSON__", json_for_script(notes))
    )
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(rendered, encoding="utf-8")
    print(f"Wrote {out} with {len(notes)} notes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


