"""Verify current canonical D4 against the rebuild and its Git baseline."""
import argparse
import csv
import hashlib
import io
import json
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
CANON=ROOT/'results/review7'
BASE='97cbcff'


def read(path):
    with Path(path).open(newline='') as handle:return list(csv.DictReader(handle))


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_bytes(name):
    return subprocess.check_output(['git','show',BASE+':results/review7/'+name],cwd=ROOT)


def git_rows(name):
    return list(csv.DictReader(io.StringIO(git_bytes(name).decode('utf-8'))))


def main(record=False):
    allowed={'README.md','SHA256SUMS','results/review7/README.md','results/review7/SHA256SUMS',
             'results/review7/report.md','results/review7/refusal_correction.py',
             'rwaudit/fix.py','rwaudit/__main__.py'}
    allowed.update('results/review7/refusal_aware_'+n+'.csv' for n in ['per_slot','end_to_end','gain','by_outcome'])
    protected={}
    tree=subprocess.check_output(['git','ls-tree','-r','-z',BASE],cwd=ROOT).split(b'\0')
    for entry in tree:
        if not entry:continue
        info,name=entry.split(b'\t',1);name=name.decode()
        if name in allowed:continue
        data=(ROOT/name).read_bytes()
        actual=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        assert actual==info.split()[2].decode(),name
        protected[name]=sha(ROOT/name)
    oldmeta={'files':json.loads((HERE/'preflight.json').read_text())['git_baseline_files']}
    for row in oldmeta['files']:
        data=git_bytes(row['file'])
        assert hashlib.sha256(data).hexdigest()==row['sha256']
    assert sha(CANON/'refusal_aware_rebuilt_source.py')==sha(ROOT/'results/review8_fixes/rebuild_d4.py')
    rows=read(CANON/'refusal_aware_per_slot.csv')
    source={(r['slot_hash'],r['variant'],r['channel']):r for r in read(ROOT/'results/review8_fixes/d4_per_slot.csv')}
    assert len(rows)==len(source)==1266
    for row in rows:
        original=source[(row['slot_hash'],row['variant'],row['channel'])]
        for k,v in original.items():
            if k!='attacker':assert row[k]==v,(k,row['slot_hash'])
    plain={(r['slot_hash'],r['variant']):r for r in read(CANON/'main_scores.csv') if r['mode']=='fixed' and r['cohort']=='primary' and r['channel']=='g1' and r['attacker']=='bin_aware' and float(r['window'])==.25}
    old=git_rows('refusal_aware_per_slot.csv')
    oldend=git_rows('refusal_aware_end_to_end.csv')
    end=read(CANON/'refusal_aware_end_to_end.csv')
    results=[]
    for variant,n,target,lo,hi,old_target,extra in [
            ('class_0.5em',362,21.71,17.77,25.89,16.22,80),
            ('class_1em',349,18.85,14.99,22.90,13.61,77),
            ('class_2em',323,19.59,15.81,23.76,14.35,69)]:
        fixed=[r for r in rows if r['variant']==variant and r['group']=='fixed']
        assert len(fixed)==n
        excluded=sum(r['outcome_excludes_true']=='True' for r in fixed)
        infeasible=sum(r['truth_tool_feasible']!='True' for r in fixed)
        assert excluded==infeasible==0
        current=next(r for r in end if r['variant']==variant and r['slot_type']=='weighted' and r['channel']=='g1')
        historical=next(r for r in oldend if r['variant']==variant and r['slot_type']=='weighted' and r['channel']=='g1')
        assert [round(float(current[k])*100,2) for k in ['top10','top10_lo','top10_hi']]==[target,lo,hi]
        assert round(float(historical['top10'])*100,2)==old_target
        oldextra=sum(r['variant']==variant and r['channel']=='g1' and r['group']=='fixed' and r['slot_type']=='T3' and float(r['in_window'])==0 and float(plain[(r['slot_hash'],variant)]['in_window'])==1 for r in old)
        newextra=sum(r['slot_type']=='T3' and float(r['in_window'])==0 and float(plain[(r['slot_hash'],variant)]['in_window'])==1 for r in fixed)
        assert oldextra==extra and newextra==0
        results.append(dict(variant=variant,fixed_slots=n,outcome_excludes_true=excluded,tool_infeasible=infeasible,
                            end_to_end_n=current['n'],top10=float(current['top10']),lo=float(current['top10_lo']),hi=float(current['top10_hi']),
                            preserved_width_window_misses=sum(float(r['in_window'])==0 for r in fixed),
                            historical_top10=float(historical['top10']),historical_extra_T3_exclusions=oldextra,
                            rebuilt_extra_T3_exclusions=newextra))
    if record:
        with (HERE/'canonical_verification.csv').open('w',newline='') as handle:
            writer=csv.DictWriter(handle,fieldnames=list(results[0]),lineterminator='\n');writer.writeheader();writer.writerows(results)
    replay=json.loads((HERE/'public_replay/replay.json').read_text())
    assert replay['passed']
    # Tables 2--4 and all other non-authorized pre-existing files are protected
    # byte-for-byte, even when the public replay does not regenerate Table 2.
    tables={name:digest for name,digest in protected.items() if '/table' in name or name.endswith('a6_per_type_all_policies.csv')}
    root_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    subprocess.run(['git','cat-file','-e','97cbcff^{commit}'],cwd=ROOT,check=True)
    subprocess.run(['git','merge-base','--is-ancestor',BASE,'HEAD'],cwd=ROOT,check=True)
    result=dict(passed=True,branch=subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip(),
                source_rebuild_verified=True,scorer_byte_identical=True,per_slot_scoring_fields_unchanged=True,
                git_baseline_files_verified=oldmeta['files'],protected_files_unchanged=len(protected),table_hashes_unchanged=tables,
                canonical_scope='G1 only, 422 primary slots per policy, +/-0.25 pt',rates=results,
                replay_tables=len(replay['tables']),replay_passed=True,base_commit_still_reachable=True,
                validated_head=root_head,publication_authorized=True,validation_scope='pre-publication evidence; publication commit is recorded in Git',
                scope_note='Existing Review 8 fail-closed source changes are retained; no paper, protocol, repair-output or plain-score change by this promotion')
    if not record:
        print('PASS: canonical rates/exclusions, original scoring fields, Git baseline, protected tables and replay')
        return
    (HERE/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
    gitlog=subprocess.check_output(['git','log','--oneline'],cwd=ROOT,text=True)
    status=subprocess.check_output(['git','status','--short'],cwd=ROOT,text=True)
    diff=subprocess.check_output(['git','diff','--stat'],cwd=ROOT,text=True)
    (HERE/'git_log.txt').write_text(gitlog)
    (HERE/'git_status.txt').write_text(status)
    (HERE/'git_diff_summary.txt').write_text(diff)
    lines=['# Corrected canonical D4 publication\n',
           'Publication is authorized as a normal fast-forward commit/push; Git history is not rewritten. This report records validation before publication, on branch `'+result['branch']+'` at `'+root_head+'`. The publication commit is recorded in Git. Earlier Review 8 fail-closed tool edits are retained. Sources: git_log.txt; git_status.txt; git_diff_summary.txt.\n',
           '## Superseded versions\n',
           'The redundant on-disk archive was removed at the user’s request. Superseded versions are available in Git commit 97cbcff without duplicate result files in the current checkout. The eight baseline file hashes were verified directly against Git objects. The former correction command now forwards to the current generator; its original implementation is in Git. Sources: preflight.json; verification.json.\n',
           '## Canonical files\n',
           'The four refusal_aware CSVs under results/review7/ now use the verified existing Review 8 per-slot scores. The scoring fields, including in_window, are unchanged from that rebuild; metadata joins add explicit outcome-feasibility flags. Canonical attacker tags use refusal_aware. The wrapper refusal_aware_rebuilt.py regenerates canonical outputs without private inputs; refusal_aware_rebuilt_source.py is a byte-identical copy of the original Review 8 scorer. Optional --rescore requires the original private inputs and was not run in this promotion. Sources: refusal_aware_rebuilt_provenance.json under results/review7/; verification.json.\n',
           'The D4 report and README pointers describe the current generator. Old correction JSON/audit metadata and raw frozen scores remain research audit records, not obsolete canonical result copies. Scope is G1 only; superseded canonical G2 rows are in Git, not silently relabelled as rebuilt results. Source: git_diff_summary.txt.\n',
           '## Verified canonical numbers\n',
           'Zero outcome-feasibility exclusions are distinct from the retained original width-window misses. Neither the true name nor any other candidate was forced into a width window.\n',
           '| Class | Fixed slots | Outcome exclusions | Window misses retained | Weighted end-to-end top-10 % [95% CI] | Historical top-10 % |\n|---|---:|---:|---:|---|---:|']
    for row in results:
        lines.append(f"| {row['variant']} | {row['fixed_slots']} | {row['outcome_excludes_true']} | {row['preserved_width_window_misses']} | {row['top10']*100:.2f} [{row['lo']*100:.2f}, {row['hi']*100:.2f}] | {row['historical_top10']*100:.2f} |")
    lines+=['\nSources: canonical results/review7/refusal_aware_per_slot.csv and refusal_aware_end_to_end.csv; Git commit 97cbcff for the historical comparison; canonical_verification.csv. All rates cover 422 primary slots, natural-mix weighted G1, window ±0.25 pt. The superseded extra T3 exclusions on slots retained by the plain attacker were 80, 77 and 69; the rebuilt extra counts are zero. Source: canonical_verification.csv.\n',
            '## Preservation and replay\n',
            f"The public replay passed all {result['replay_tables']} tables. Protected Table 1–4 data, plain scores, raw refusal_aware rows, sealed protocols and unrelated baseline files match Git commit 97cbcff byte-for-byte. Prior Review 8 research evidence is retained. Sources: verification.json; public_replay/replay.json. Table 2 preservation is a hash check; the public script does not independently rebuild it.\n",
            '## Checksums and privacy\n',
            'Root and nested indexes cover the current public files, without redundant archive copies. Run the root check from the repository root, and the nested check from results/review7. Checksum results are recorded in checksum_results.json. Protocol hashes are unchanged. Privacy results are in privacy.json. Private PDFs, name strings, Census index mapping and salt are excluded.\n',
            '## Limitations\n',
            'No requested step was blocked. This promotes the existing verified rebuild rather than fitting or rescoring a new attacker. Historical logs/metadata in Review 7 and Review 8 describe their original snapshots; the current canonical D4 mapping is the new provenance JSON and report section.\n',
            '## Git diff summary\n\n```text\n'+diff.strip()+'\n```\n']
    (HERE/'report.md').write_text('\n'.join(lines)+'\n')
    print('Publication verification PASS; canonical rates, flags, Git baseline and protected tables verified')


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--record',action='store_true')
    main(parser.parse_args().record)
