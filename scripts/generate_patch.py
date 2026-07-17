#!/usr/bin/env python3
"""Generate a comprehensive patch showing all proposed Stage normalization + deduplication changes.
Output: scripts/proposed_changes.patch (human-readable diff format)
"""
import re
from pathlib import Path
from collections import defaultdict

ROOT = Path('/workspaces/SART-Research-Skills')
EXTS = {'.md', '.MD', '.txt', '.yml', '.yaml'}

# Canonical Stage → Description mapping (source of truth)
STAGE_CANONICAL = {
    '0': 'sart-research-graph — Intake, evidence framing, scope definition',
    '1': 'deep-research — Literature search, Socratic guidance, synthesis',
    '1.5': 'sart-research-graph — Claim extraction, crosswalk verification, graph build',
    '2': 'academic-paper — Draft manuscript from verified argument graph',
    '2.5': 'academic-pipeline — Integrity verification (claim-source audit)',
    '3': 'academic-paper-reviewer — 5-panel peer review',
    '4': 'academic-paper — Revision',
    "3'": 'academic-paper-reviewer — Re-review (after revision)',
    "4'": 'academic-paper — Re-revision',
    '4.5': 'academic-pipeline — Final integrity check',
    '5': 'academic-paper — Format + finalize (MD → DOCX → LaTeX → PDF)',
    '6': 'academic-pipeline — Process summary (Paper creation record)',
    '13': 'sart-research-graph — Scientific anti-slop pass',
}

patch_lines = []
patch_lines.append('=' * 80)
patch_lines.append('PROPOSED PATCH: Stage Reference Normalization + Boilerplate Deduplication')
patch_lines.append('=' * 80)
patch_lines.append('')
patch_lines.append('PART 1: Stage Reference Normalization')
patch_lines.append('-' * 80)
patch_lines.append('')

# Collect all stage refs and their current context
stage_refs = defaultdict(lambda: defaultdict(list))
for path in ROOT.rglob('*'):
    if path.suffix in EXTS and path.is_file():
        text = path.read_text(encoding='utf-8')
        for i, line in enumerate(text.splitlines(), start=1):
            # Find all Stage references
            for match in re.finditer(r'\bStage\s+([0-9]+(?:\.[0-9]+)?(?:\')?)\b', line):
                stage = match.group(1)
                stage_refs[stage][str(path.relative_to(ROOT))].append((i, line.strip()))

# Generate normalization suggestions
def stage_sort_key(s):
    # Handle primes: "3'" -> (3, 1), "3" -> (3, 0)
    is_prime = s.endswith("'")
    base = s.rstrip("'")
    try:
        major = int(base.split('.')[0])
        minor = float(base) if '.' in base else major
        return (major, minor, is_prime)
    except:
        return (999, 0, False)

for stage in sorted(stage_refs.keys(), key=stage_sort_key):
    files = stage_refs[stage]
    canonical = STAGE_CANONICAL.get(stage, '[UNKNOWN — please define]')
    patch_lines.append(f'Stage {stage} — appears in {len(files)} file(s)')
    patch_lines.append(f'  Canonical: {canonical}')
    patch_lines.append(f'  Files:')
    for fpath, occurrences in sorted(files.items())[:3]:  # Show first 3 files
        for line_no, line_text in occurrences[:2]:  # Show first 2 occurrences
            patch_lines.append(f'    - {fpath}:{line_no}')
            patch_lines.append(f'      {line_text[:100]}...' if len(line_text) > 100 else f'      {line_text}')
    if len(files) > 3 or sum(len(occ) for occ in files.values()) > 6:
        patch_lines.append(f'    ... and {len(files) - 3} more file(s)')
    patch_lines.append('')

patch_lines.append('')
patch_lines.append('PART 2: Top Duplicated Paragraphs (Candidates for Deduplication)')
patch_lines.append('-' * 80)
patch_lines.append('')

# Collect duplicate paragraphs
para_map = defaultdict(set)
for path in ROOT.rglob('*'):
    if path.suffix in EXTS and path.is_file():
        text = path.read_text(encoding='utf-8')
        paras = [p.strip() for p in re.split(r'\n\s*\n', text) if p.strip()]
        for p in paras:
            norm = re.sub(r"\s+", ' ', p)
            if len(norm) > 60:
                para_map[norm].add(str(path.relative_to(ROOT)))

duplicates = sorted(
    [(p, files) for p, files in para_map.items() if len(files) > 2],
    key=lambda x: -len(x[1])
)

for i, (para, files) in enumerate(duplicates[:15], start=1):
    patch_lines.append(f'DUP #{i}: appears in {len(files)} files')
    patch_lines.append(f'  Files: {", ".join(sorted(files)[:3])}' + 
                       (f' + {len(files)-3} more' if len(files) > 3 else ''))
    patch_lines.append(f'  Text ({len(para)} chars):')
    snippet = para[:150] + '...' if len(para) > 150 else para
    patch_lines.append(f'    "{snippet}"')
    patch_lines.append('')

patch_lines.append('')
patch_lines.append('PART 3: Recommended Actions')
patch_lines.append('-' * 80)
patch_lines.append('')
patch_lines.append('1. CREATE: shared/references/stage_mapping_canonical.md')
patch_lines.append('   Purpose: Single source of truth for all Stage → Description mappings')
patch_lines.append('   Content: Canonical stage definitions from STAGE_CANONICAL above')
patch_lines.append('')
patch_lines.append('2. NORMALIZE: All .md files')
patch_lines.append('   Action: Replace all "Stage   N" (multi-space) with "Stage N" (single space)')
patch_lines.append('   Impact: ~200 instances across codebase')
patch_lines.append('')
patch_lines.append('3. EXTRACT: Shared boilerplate blocks')
patch_lines.append('   Candidates:')
for i, (para, files) in enumerate(duplicates[:10], start=1):
    patch_lines.append(f'   - DUP #{i}: {len(files)} files')
    patch_lines.append(f'     → Create shared/references/boilerplate_blocks_{i}.md')
    patch_lines.append(f'     → Replace all instances with: {{{{include: boilerplate_blocks_{i}.md}}}}')
patch_lines.append('')
patch_lines.append('4. VERIFY: Run post-patch validation')
patch_lines.append('   Command: python3 scripts/find_duplicates_and_conflicts.py')
patch_lines.append('   Expected: Duplicate count drops significantly; Stage conflicts remain (OK)')
patch_lines.append('')

# Write patch
out = Path('scripts/proposed_changes.patch')
out.write_text('\n'.join(patch_lines), encoding='utf-8')
print('Patch written:', out)
print('Lines:', len(patch_lines))
print('\nSummary:')
print(f'  - Stage references: {sum(len(f) for f in stage_refs.values())} total')
print(f'  - Unique stages: {len(stage_refs)}')
print(f'  - Duplicate paragraphs (>2 occurrences): {len(duplicates)}')
print(f'  - Top dedup candidates: {len(duplicates[:10])}')
