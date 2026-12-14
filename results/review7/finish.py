"""Finalize checks and per-file flag metadata; never runs an experiment."""
from r7_common import *
import subprocess,stat,re

def prepare():
    initial=json.loads((HERE/'initial.json').read_text());seal=assert_sealed();refs=subprocess.check_output(['git','for-each-ref','--format=%(refname),%(objectname)','refs/heads/main','refs/tags'],text=True).splitlines();assert refs==initial['refs'];assert subprocess.check_output(['git','branch','--show-current'],text=True).strip()=='v2-experiments';paper=ROOT.parents[4]/'Guard_ieee/ieee_access/paper/main.tex';assert sha(paper)==initial['paper_sha256'];assert json.loads((HERE/'new_tests.json').read_text())['passed'];assert json.loads((HERE/'old_tests.json').read_text())['executed']==11;assert json.loads((HERE/'old_tests.json').read_text())['passed']
    main=json.loads((HERE/'main_execution.json').read_text());embedded=json.loads((HERE/'embedded_execution.json').read_text());assert main['document_cohort_groups']==215 and embedded['document_cohort_groups']==165
    checks=load(HERE/'main_checks.csv');assert len(checks)==480*10
    for r in checks:
        if r['group']=='fixed' and not r['variant'].endswith('norel'):assert r['one_bar']=='1' and r['width_matches']=='1'
    for p in [HERE/'main_scores.csv',HERE/'embedded_scores.csv',HERE/'main_checks.csv',HERE/'embedded_statuses.csv']:
        for r in load(p):
            for k in ['slot_hash','context_hash','doc_hash','name_hash']:
                if r.get(k):assert re.fullmatch('[0-9a-f]{64}',r[k])
            assert not {'name','surname','text','name_index','doc_index','member'}&set(r)
    assert stat.S_IMODE((ROOT/'data_raw/review5/private_salt.bin').stat().st_mode)==0o600
    for p in HERE.rglob('*'):
        if p.is_file():assert prev.old.SALT not in p.read_bytes() and prev.old.SALT.hex().encode() not in p.read_bytes()
    for p in HERE.rglob('*.txt'):
        s=p.read_text();p.write_text(s.replace(str(ROOT),'experiments/v3/realworld').replace(str(ROOT.parents[2]),'[repo]').replace(str(Path.home())+'/','[user-home]/'))
    save(HERE/'integrity.json',dict(passed=True,frozen_hashes_verified=True,prereg_after_hash=seal['after_sha256'],branch='v2-experiments',main_and_all_tags_unchanged=True,paper_unchanged=True,no_commit_push_stash_repo_creation=True,salted_identifiers_verified=True,salt_exported=False,main_checks=len(checks),one_bar_postconditions_passed=True,no_relayout_control_onebar_failures=sum(r['group']=='fixed' and r['variant'].endswith('norel') and r['one_bar']!='1' for r in checks),orchestration_task_exceptions='at least one: production-only postcondition was incorrectly imposed on the known multi-box observational control; corrected and original failure retained',legacy_room_origin='both modes',osf_registration_created=False))
    acceleration=json.loads((HERE/'runtime_acceleration.json').read_text());start=datetime.datetime.fromisoformat(initial['started_utc']);end=datetime.datetime.now(datetime.timezone.utc);save(HERE/'execution.json',dict(started_utc=start.isoformat(),recorded_utc=end.isoformat(),elapsed_wall_minutes=(end-start).total_seconds()/60,time_scope='elapsed includes overnight gap, user approvals and possible Mac sleep; CPU time not instrumented',spend_aud=0,local_cpu_only=True,gpu=False,external_network=False,local_stirling_only_for_synthetic_tests=True,preseal_import_failures=2,preseal_sandbox_localhost_failure=True,original_sandbox_failed_suite_log='overwritten during the approved rerun; failure disclosed from tool result, not fabricated as a retained log',spontaneous_worker_crashes=0,postprocessing_validation_race_failures=1,postprocessing_export_path_failures=1,intentional_supervisor_interruptions=2*acceleration['resume_rounds'],checkpoint_resume_rounds=acceleration['resume_rounds'],inflight_partial_policy_retry_counts='not logged; at most four worker document tasks in flight at each stop; completed checkpoint tasks never repeated',completed_main_document_cohort_groups=main['document_cohort_groups'],completed_embedded_document_groups=embedded['document_cohort_groups'],diagnostic_unscored_repair_probe='one completed legacy 0.5 em clone, no attacker evaluation; timing in repair_probe.json',native_profile_warnings='preserved in logs; not treated as measured outcome failures unless verification failed',legacy_room_origin='both modes'))
    # Expected file names are materialized before the final privacy inventory.
    for name in ['report.md','SHA256SUMS','file_metadata.json','privacy_scan.txt']:(HERE/name).touch(exist_ok=True)
    metadata=[]
    for p in sorted(HERE.rglob('*')):
        if not p.is_file():continue
        name=p.relative_to(HERE).as_posix();flag='both modes or explicitly annotated per row'
        if name in ['old_source.json','old_tests.json','old_tests_log.txt','rw_partA_tests.csv']:flag=True
        elif name.startswith('embedded_') or name.startswith('field_independence') or name.startswith('refusal_aware') or name.startswith('refusal_correction'):flag=False
        elif name.startswith('cache/'):
            d=json.loads(p.read_text());flag=False if 'statuses' in d else 'both modes'
        metadata.append(dict(file=name,legacy_room_origin=flag,scope='flag OFF fixed default; ON historical comparison; mixed files identify mode per row; source code metadata covers both configurations'))
    save(HERE/'file_metadata.json',metadata);print('Repository, seal, identifiers and saved-file postconditions PASS',flush=True)

def sums():
    lines=[]
    for p in sorted(HERE.rglob('*')):
        if p.is_file() and p.name!='SHA256SUMS':lines.append(sha(p)+'  '+p.relative_to(HERE).as_posix())
    (HERE/'SHA256SUMS').write_text('\n'.join(lines)+'\n');print('Final checksums written',len(lines),flush=True)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--sums',action='store_true');a=p.parse_args();sums() if a.sums else prepare()
