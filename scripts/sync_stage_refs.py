#!/usr/bin/env python3
"""Normalize 'Stage' references across repository files.
This script makes a conservative, reversible pass:
- Normalizes spacing: 'Stage   2.5' -> 'Stage 2.5'
- Ensures prime marks stay attached: "Stage 3'" preserved
- Runs on .md, .MD, .txt, .yml, .yaml files
It creates a .bak copy before modifying each file.
"""
import re
from pathlib import Path

ROOT = Path('/workspaces/SART-Research-Skills')
EXTS = {'.md', '.MD', '.txt', '.yml', '.yaml'}

# Pattern: match 'Stage' followed by arbitrary whitespace then a number with optional decimal and optional prime
p = re.compile(r"\bStage\s*([0-9]+(?:\.[0-9]+)?(?:')?)")

changed_files = []

for path in ROOT.rglob('*'):
    if path.suffix in EXTS and path.is_file():
        text = path.read_text(encoding='utf-8')
        new_text = p.sub(r'Stage \1', text)
        if new_text != text:
            bak = path.with_suffix(path.suffix + '.bak')
            bak.write_text(text, encoding='utf-8')
            path.write_text(new_text, encoding='utf-8')
            changed_files.append(str(path.relative_to(ROOT)))

print('Normalized files:', len(changed_files))
for f in changed_files:
    print(f)
