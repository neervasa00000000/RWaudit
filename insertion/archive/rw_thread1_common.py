"""Locked held-out paths and pure helpers. Never trains on thread 1."""
import csv
import datetime
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts')]
import rwlib
from rwaudit.fonts import AdvanceModel
from rwaudit.leak import prior_table

WORK=ROOT/'data_raw/thread1_work'
OUT=ROOT/'results/thread1'
ARCHIVE=ROOT/'data_raw/thread1.zip'
COHORTS=('primary','unfit_t1')
POLICIES=(('class_0.5em','class',.5,None),('class_1em','class',1.,None),
          ('class_2em','class',2.,None),('field','field',None,10000.))
TOOLS=('pymupdf','stirling_pad0','stirling_pad3','pdfredactor')
ATTACKERS=('tightest_exact','bin_aware','tool_aware_offset')
SEED=20261212
_UNITS={}


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def guard():
    lock=json.loads((ROOT/'results/rw_thread1_protocol_lock.json').read_text())
    assert digest(ROOT/'PREREG.md')==lock['prereg_sha256'],'sealed PREREG changed'
    assert digest(ROOT/'results/rw_thread1_offsets_frozen.json')==lock['offsets_sha256'],'frozen offsets changed'
    assert lock['budget_aud']==0 and lock['execution']=='local_mac'
    manifest=WORK/'source_manifest_before_zip_open.json'
    if manifest.is_file():assert source_manifest()==json.loads(manifest.read_text()),'source changed after first archive open'
    return lock


def load(path):
    with Path(path).open(newline='') as f:return list(csv.DictReader(f))


def write(path,rows,fields=None):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if fields is None:fields=list(dict.fromkeys(k for r in rows for k in r))
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)


def jsave(path,obj):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(path.suffix+'.tmp');temp.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n');temp.replace(path)


def event(name,**kw):
    WORK.mkdir(exist_ok=True)
    row=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),event=name,**kw)
    with (WORK/'access_log.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')


def widths(font,size):
    """Exact same integer-advance model; sum per name once per font, then scale.

    Vector multiplication/division matches total * float(size) / upem. This
    caches no names on disk and avoids repeating 50,000 character sums per size.
    """
    key=str(font)
    if key not in _UNITS:
        names,_=prior_table();model=AdvanceModel(font)
        units=[]
        for name in names:
            steps=[model.adv.get(ord(c)) for c in name]
            units.append(np.nan if any(x is None for x in steps) else sum(steps))
        _UNITS[key]=(np.asarray(units,dtype=float),model.upem,model.adv.get(32))
    units,upem,space=_UNITS[key]
    return units*float(size)/upem,None if space is None else space*float(size)/upem


def numbered(rows):
    for i,row in enumerate(rows):row['_i']=i
    return rows


def groundtruth(cohort):return numbered(load(WORK/cohort/'groundtruth.csv'))


def source_manifest():
    paths=list((ROOT/'rwaudit').glob('*.py'))+list((ROOT/'scripts').glob('*.py'))+list((ROOT/'tests').glob('*.py'))
    return {str(p.relative_to(ROOT)):digest(p) for p in paths}
