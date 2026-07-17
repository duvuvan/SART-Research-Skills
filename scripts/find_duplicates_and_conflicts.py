#!/usr/bin/env python3
"""Find duplicate paragraphs and conflicting Stage mappings across repository files.
Writes a short report to scripts/analysis_report.txt and prints summary.
"""
import re
from pathlib import Path
from collections import defaultdict

ROOT = Path('/workspaces/SART-Research-Skills')
EXTS = {'.md', '.MD', '.txt', '.yml', '.yaml'}

para_map = defaultdict(set)  # paragraph -> set(files)
stage_map = defaultdict(lambda: defaultdict(set))  # stage -> description -> set(files)
stage_line_map = defaultdict(lambda: defaultdict(set))

stage_bracket_re = re.compile(r"\[Stage\s*([0-9]+(?:\.[0-9]+)?(?:')?)\]\s*(.+)")
stage_inline_re = re.compile(r"\bStage\s*([0-9]+(?:\.[0-9]+)?(?:')?)\b\s*[:-–—]?\s*(.*)")

files_scanned = 0
for path in ROOT.rglob('*'):
    if path.suffix in EXTS and path.is_file():
        files_scanned += 1
        text = path.read_text(encoding='utf-8')
        # paragraphs: split by 2+ newlines
        paras = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
        for p in paras:
            norm = re.sub(r"\s+", ' ', p)
            if len(norm) > 40:  # consider paragraphs longer than 40 chars
                para_map[norm].add(str(path.relative_to(ROOT)))
        # stage bracket lines
        for i, line in enumerate(text.splitlines(), start=1):
            m = stage_bracket_re.search(line)
            if m:
                stage = m.group(1)
                desc = m.group(2).strip()
                stage_map[stage][desc].add(f"{path.relative_to(ROOT)}:{i}")
                stage_line_map[stage][desc].add((str(path.relative_to(ROOT)), i))
                continue
            m2 = stage_inline_re.search(line)
            if m2:
                stage = m2.group(1)
                desc = m2.group(2).strip()
                if desc:
                    stage_map[stage][desc].add(f"{path.relative_to(ROOT)}:{i}")
                    stage_line_map[stage][desc].add((str(path.relative_to(ROOT)), i))

# find duplicate paragraphs
duplicates = {p:files for p, files in para_map.items() if len(files) > 1}
# find conflicting stage mappings
conflicts = {s:desc_map for s, desc_map in stage_map.items() if len(desc_map) > 1}

report = []
report.append(f'Files scanned: {files_scanned}\n')
report.append(f'Duplicate paragraph blocks (>40 chars) found: {len(duplicates)}\n')
for i, (p, files) in enumerate(sorted(duplicates.items(), key=lambda x: -len(x[1]))[:50], start=1):
    report.append(f'--- DUP #{i} (appears in {len(files)} files)')
    report.append('\n'.join(sorted(files)))
    report.append('"""')
    report.append(p[:500])
    report.append('"""\n')

report.append(f'Conflicting Stage mappings found: {len(conflicts)}\n')
for stage, desc_map in conflicts.items():
    report.append(f'--- Stage {stage} has {len(desc_map)} distinct descriptions:')
    for desc, locs in desc_map.items():
        report.append(f'  - "{desc}" in:')
        for loc in sorted(locs):
            report.append(f'    - {loc}')
    report.append('')

# write report
out = Path('scripts/analysis_report.txt')
out.write_text('\n'.join(report), encoding='utf-8')
print('Scanned', files_scanned)
print('Duplicate paragraphs:', len(duplicates))
print('Stage conflicts:', len(conflicts))
print('Report written to', out)
