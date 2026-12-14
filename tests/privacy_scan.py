"""Scan the complete package using the accepted inserted-name token semantics.

Requires the private assignment inventory and Census input; neither is exported.
The public table replay does not need this inventory. Only counts are printed.
"""
import argparse
import collections
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import rwlib

EMAIL = re.compile(r'[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}')
# The same place token as the accepted scanner, encoded to avoid self-matching.
PLACE = ''.join(map(chr, [84, 114, 117, 103, 97, 110, 105, 110, 97]))


def inserted_names():
    names = rwlib.census_names()
    indexes = set()
    for path in sorted(rwlib.DATA.rglob('inserted_index.json')):
        meta = json.loads(path.read_text())
        if isinstance(meta, dict):
            meta = meta.get('slots', [])
        for row in meta:
            if row.get('name_index') is not None:
                indexes.add(int(row['name_index']))
    for pattern, field in [('groundtruth.csv', 'name_index'),
                           ('insertion_status.csv', 'assignment_index')]:
        for path in sorted(rwlib.DATA.rglob(pattern)):
            with path.open(newline='') as handle:
                for row in csv.DictReader(handle):
                    if row.get(field) not in ('', None):
                        indexes.add(int(row[field]))
    if not indexes:
        raise SystemExit('Private assignment inventory missing; no empty-inventory PASS')
    return [names[index] for index in sorted(indexes)]


def scan_fast(text, names, allowlist=()):
    multiplicity = collections.Counter(names)
    allowed = set()
    for row in allowlist:
        for context in re.finditer(re.escape(row['context']), text):
            for match in re.finditer(r'\b' + re.escape(row['word']) + r'\b', row['context']):
                allowed.add((context.start() + match.start(), context.start() + match.end()))
    found = set()
    for match in re.finditer(r'\b\w+\b', text):
        if match.group() in multiplicity and match.span() not in allowed:
            found.add(match.group())
    return dict(name=sum(multiplicity[token] for token in found),
                email=len(EMAIL.findall(text)),
                place=len(re.findall(r'\b' + re.escape(PLACE) + r'\b', text)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    names = inserted_names()
    scopes = json.loads((ROOT / 'tests/privacy_scopes.json').read_text())
    total = collections.Counter()
    files = 0
    violations = []
    for path in sorted(ROOT.rglob('*')):
        relative = path.relative_to(ROOT)
        if not path.is_file() or any(part in {'.git', '.venv', '__pycache__', 'data_raw', 'local_results'} for part in relative.parts):
            continue
        if path.resolve() == args.out.resolve():
            continue
        text = path.read_text(errors='replace')
        hits = scan_fast(text, names, [row for row in scopes if row['file'] == relative.as_posix()])
        total.update(hits)
        if any(hits.values()):
            violations.append(dict(file=relative.as_posix(), **hits))
        if str(Path.home()) + '/' in text:
            violations.append(dict(file=relative.as_posix(), private_home_path=True))
        if path.suffix.lower() in {'.pdf', '.png', '.jpg', '.ttf', '.otf', '.npy', '.npz', '.bin'}:
            violations.append(dict(file=relative.as_posix(), excluded_binary=True))
        files += 1
    result = dict(passed=not violations, files=files, hits=dict(total),
                  scoped_reviewed_occurrences=len(scopes), violations=violations,
                  inventory='private inserted-name assignments, not exported',
                  scanner='accepted case-sensitive word-boundary semantics',
                  scope='all package files except private/working/Git directories and this output')
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2) + '\n')
    print('Privacy', 'PASS' if result['passed'] else 'FAIL', 'files', files, 'hits', dict(total))
    if violations:
        print(json.dumps(violations))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
