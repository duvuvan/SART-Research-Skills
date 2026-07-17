#!/usr/bin/env python3
"""Extract top duplicated paragraphs into shared boilerplate files and replace occurrences with include markers.
Also runs Stage spacing normalization by invoking existing sync_stage_refs.py.
Creates .bak backups for modified files.
"""
import re
from pathlib import Path
from collections import defaultdict, Counter

ROOT = Path('/workspaces/SART-Research-Skills')
EXTS = {'.md', '.MD', '.txt', '.yml', '.yaml'}
OUT_DIR = ROOT / 'shared' / 'references'
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Collect paragraphs
para_map = defaultdict(lambda: {'text': None, 'files': set()})
for path in ROOT.rglob('*'):
    if path.suffix in EXTS and path.is_file():
        text = path.read_text(encoding='utf-8')
        paras = [p for p in re.split(r'\n\s*\n', text) if p.strip()]
        for p in paras:
            norm = re.sub(r"\s+", ' ', p).strip()
            if len(norm) > 60:
                para_map[norm]['text'] = p
                para_map[norm]['files'].add(path)

# Select top duplicates (>=3 files) sorted by file count desc
dup_items = sorted([(k, v) for k, v in para_map.items() if len(v['files']) >= 3], key=lambda x: -len(x[1]['files']))
selected = dup_items[:10]
print('Selected', len(selected), 'boilerplates')

# Write boilerplate files and perform replacements
replacements = []
for idx, (norm, info) in enumerate(selected, start=1):
    filename = f'boilerplate_blocks_{idx}.md'
    out_path = OUT_DIR / filename
    out_path.write_text(info['text'], encoding='utf-8')
    print('Wrote', out_path)
    # Replace in each file
    for path in sorted(info['files']):
        text = path.read_text(encoding='utf-8')
        paras = re.split(r'(\n\s*\n)', text)  # keep delimiters
        changed = False
        new_parts = []
        i = 0
        while i < len(paras):
            part = paras[i]
            if i % 2 == 0:  # actual paragraph
                normp = re.sub(r"\s+", ' ', part).strip()
                if normp == norm:
                    # replace with include marker
                    marker = f"{{{{include: shared/references/{filename}}}}}"
                    new_parts.append(marker)
                    changed = True
                else:
                    new_parts.append(part)
            else:
                # delimiter
                new_parts.append(part)
            i += 1
        if changed:
            bak = path.with_suffix(path.suffix + '.bak')
            bak.write_text(text, encoding='utf-8')
            path.write_text(''.join(new_parts), encoding='utf-8')
            replacements.append(str(path.relative_to(ROOT)))
            print('Replaced in', path.relative_to(ROOT))

# Run Stage normalization script
import subprocess
print('Running Stage normalization...')
res = subprocess.run(['python3', 'scripts/sync_stage_refs.py'], cwd=str(ROOT))
print('Stage normalization exit code', res.returncode)

print('\nSummary:')
print('  Boilerplates written:', len(selected))
print('  Files modified:', len(replacements))
for f in replacements[:30]:
    print('   -', f)

# End
