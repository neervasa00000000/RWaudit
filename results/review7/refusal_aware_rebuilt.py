"""Regenerate canonical G1 D4 from the verified Review 8 rebuild.

Default: public numeric replay, no PDFs, names, Census indexes or salt needed.
Optional --rescore: execute the byte-identical archived Review 8 scorer first;
its original private inputs are required. No scoring rule is rewritten here.
Always specify --out. Historical correction scripts are not canonical writers.
"""
import argparse
import csv
import hashlib
import io
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
R8 = ROOT / 'results/review8_fixes'
GROUPS = ('track','mode','cohort','variant','attacker','group','channel','window','metric')
VARIANTS = ('class_0.5em','class_1em','class_2em')


def read(path):
    with Path(path).open(newline='') as handle:
        return list(csv.DictReader(handle))


def write(path, rows):
    fields = list(dict.fromkeys(key for row in rows for key in row))
    with Path(path).open('w',newline='') as handle:
        writer = csv.DictWriter(handle, fields, lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def boolean(text):
    if text not in ('True','False'):
        raise ValueError('Missing or invalid outcome-feasibility evidence')
    return text == 'True'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def rebuild(output, source):
    paths = [source/'d4_per_slot.csv', source/'d4_acceptance_per_slot.csv']
    for path in paths:
        if not path.is_file():
            raise SystemExit('Missing existing rebuilt evidence: '+str(path))
    spec = importlib.util.spec_from_file_location('d4_release_stats',ROOT/'tests/statistics.py')
    stats = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(stats)
    rows = read(paths[0])
    evidence = {(r['slot_hash'],r['variant']):r for r in read(paths[1])}
    assert len(rows)==1266 and all(r['channel']=='g1' and r['cohort']=='primary' and float(r['window'])==.25 for r in rows)
    canonical=[]
    for row in rows:
        row=dict(row)
        assert row['attacker']=='refusal_aware_rebuilt'
        row['attacker']='refusal_aware'
        row['implementation']='review8_tool_outcome_rebuild'
        entry=evidence.get((row['slot_hash'],row['variant']))
        if row['group']=='fixed' and entry is None:
            raise AssertionError('Fixed-slot outcome evidence missing')
        if entry is not None:
            assert entry['outcome']==row['group']
            row.update(truth_tool_feasible=boolean(entry['truth_tool_feasible']),
                       truth_in_initial_prior=boolean(entry['truth_in_initial_prior']),
                       truth_in_outcome_prior=boolean(entry['truth_in_outcome_prior']),
                       outcome_excludes_true=not boolean(entry['truth_in_outcome_prior']),
                       outcome_conditioned=boolean(entry['outcome_conditioned']),
                       detected_slot_type=entry['detected_type'],outcome_reason=entry['reason'])
        else:
            assert row['group']=='unmatched'
            row.update(truth_tool_feasible='',truth_in_initial_prior='',truth_in_outcome_prior='',
                       outcome_excludes_true='',outcome_conditioned=False,detected_slot_type='',
                       outcome_reason='unmatched; exact observation retained without outcome conditioning')
        canonical.append(row)
    for variant,n in zip(VARIANTS,[362,349,323]):
        fixed=[r for r in canonical if r['variant']==variant and r['group']=='fixed']
        assert len(fixed)==n
        assert all(r['truth_tool_feasible'] and not r['outcome_excludes_true'] for r in fixed)
        allrows=[r for r in canonical if r['variant']==variant]
        assert len(allrows)==422 and len({r['slot_hash'] for r in allrows})==422
    plain={(r['slot_hash'],r['variant'],r['channel']):r
           for r in read(ROOT/'results/review7/main_scores.csv')
           if r['mode']=='fixed' and r['cohort']=='primary' and r['attacker']=='bin_aware' and float(r['window'])==.25}
    numeric=stats.converted([dict(r) for r in canonical])
    def aggregate(values):
        result=stats.aggregate(values,groups=GROUPS)
        for row in result:
            row['weighting']='natural_type_weighted' if row['slot_type']=='weighted' else 'unweighted'
            row['legacy_room_origin']=False
        return result
    outcomes=aggregate(numeric)
    end=aggregate([dict(r,group='all_retained_outputs') for r in numeric])
    gain=[]
    for row in numeric:
        original=plain[(row['slot_hash'],row['variant'],row['channel'])]
        delta=dict(row,group='paired_gain',bits=None)
        for metric in ['top1','top10','in_window','base_top1','base_top10','lift_top1','lift_top10']:
            delta[metric]=float(row[metric])-float(original[metric])
        gain.append(delta)
    output.mkdir(parents=True,exist_ok=True)
    products={'refusal_aware_per_slot.csv':canonical,
              'refusal_aware_by_outcome.csv':outcomes,
              'refusal_aware_end_to_end.csv':end,
              'refusal_aware_gain.csv':aggregate(gain)}
    for name,values in products.items():write(output/name,values)
    provenance=dict(scope='G1 only; primary cohort; window +/-0.25 pt',
                    source_rebuild='results/review8_fixes/rebuild_d4.py',
                    source_scorer_sha256=sha(R8/'rebuild_d4.py'),
                    archived_scorer_sha256=sha(Path(__file__).with_name('refusal_aware_rebuilt_source.py')),
                    inputs=[dict(file=p.name,sha256=sha(p)) for p in paths],
                    publication_changes='Original scoring fields preserved; attacker tag normalized to canonical refusal_aware; outcome evidence joined by slot hash and policy',
                    statistics='Unchanged tests/statistics.py; document bootstrap seed 20261213, 2000 draws; weights 59/512, 58/512, 395/512',
                    superseded='git:97cbcff:results/review7/ (no duplicate archive in the current tree)',
                    unrebuilt_G2='Not supplied as canonical; superseded G2 records are in Git commit 97cbcff',
                    window_misses='Not forced into the window; in_window retained byte-for-value from rebuilt per-slot evidence',
                    generated=[dict(file=name,sha256=sha(output/name)) for name in products])
    (output/'refusal_aware_rebuilt_provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
    print('Canonical D4 regenerated from existing rebuilt evidence; no new scoring unless --rescore was explicitly given')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,required=True)
    parser.add_argument('--source',type=Path,default=R8)
    parser.add_argument('--rescore',action='store_true',help='Run the archived original rebuild with private inputs into a fresh subdirectory first')
    args=parser.parse_args()
    source=args.source.resolve()
    if args.rescore:
        source=args.out.resolve()/'rescored_numeric'
        if source.exists():raise SystemExit('Use a fresh --out for a private rescore')
        sys.path.insert(0,str(R8))
        archived=Path(__file__).with_name('refusal_aware_rebuilt_source.py')
        assert sha(archived)==sha(R8/'rebuild_d4.py'),'Archived scorer differs from the verified rebuild'
        spec=importlib.util.spec_from_file_location('archived_review8_d4',archived)
        scorer=importlib.util.module_from_spec(spec);spec.loader.exec_module(scorer)
        original_load=scorer.load
        def historical_reference(path):
            if Path(path).resolve()==(ROOT/'results/review7/refusal_aware_end_to_end.csv').resolve():
                try:
                    data=subprocess.check_output(['git','show','97cbcff:results/review7/refusal_aware_end_to_end.csv'],cwd=ROOT)
                except subprocess.CalledProcessError as error:
                    raise SystemExit('Missing Git baseline 97cbcff; cannot construct the historical comparison') from error
                return list(csv.DictReader(io.StringIO(data.decode('utf-8'))))
            return original_load(path)
        scorer.load=historical_reference
        scorer.HERE=source
        scorer.main()
    rebuild(args.out.resolve(),source)


if __name__=='__main__':main()
