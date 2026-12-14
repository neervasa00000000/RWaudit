"""Read existing private study inputs; write new evidence only under Review 8."""
import collections
import csv
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
STUDY = Path(os.environ.get('RWAUDIT_STUDY_ROOT', str(
    REPO.parent / 'Guard/guard_tech/Guard_V1_build/experiments/v3/realworld')))
PRIVATE = Path(os.environ.get('RWAUDIT_PRIVATE_DATA', str(STUDY / 'data_raw')))
os.environ['RWAUDIT_PRIVATE_DATA'] = str(PRIVATE)
os.environ.setdefault('RWAUDIT_CENSUS', str(STUDY.parents[2] / 'data/census/Names_2010Census.csv'))
sys.path[:0] = [str(REPO), str(REPO / 'scripts')]
import rwaudit.fix as tool
import rwlib


def require_private():
    required = [PRIVATE / 'thread1_work/primary/groundtruth.csv',
                PRIVATE / 'review5/private_salt.bin', rwlib.CENSUS]
    missing = [str(path) for path in required if not path.is_file()]
    if missing:
        raise SystemExit('Missing private inputs: ' + '; '.join(missing))
    if PRIVATE != STUDY / 'data_raw':
        raise SystemExit('Historical helper requires RWAUDIT_STUDY_ROOT with its original data_raw mapping; no substitutions made')
    sys.path[:0] = [str(STUDY / 'results/review7'), str(STUDY / 'scripts')]
    import r7_common
    return r7_common


def load(path):
    with Path(path).open(newline='') as handle:
        return list(csv.DictReader(handle))


def write(path, rows, fields=None):
    rows = list(rows)
    fields = fields or list(dict.fromkeys(key for row in rows for key in row))
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def save(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(obj, indent=2, allow_nan=False) + '\n')
    tmp.replace(path)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def frozen_inputs_unchanged():
    expected = json.loads((HERE / 'released_manifest.json').read_text())
    failures = [name for name, sha in expected.items() if digest(REPO / name) != sha]
    if failures:
        raise AssertionError('Released inputs changed: ' + ', '.join(failures))
    return len(expected)
