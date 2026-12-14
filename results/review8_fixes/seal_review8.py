"""Final public-only validation and checksum index for the local working tree."""
import ast
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from r8_common import HERE, REPO, STUDY, digest, frozen_inputs_unchanged, save


def public_files():
    return sorted(p for p in HERE.rglob('*') if p.is_file() and 'data_raw' not in p.relative_to(HERE).parts)


def main():
    # Logs may contain interpreter-generated absolute paths. Preserve the log
    # content while replacing only local path prefixes before public scanning.
    for p in HERE.glob('*.log'):
        text=p.read_text()
        p.write_text(text.replace(str(STUDY),'[private-study]').replace(str(REPO),'[RWaudit]'))
    assert frozen_inputs_unchanged()==534
    for p in public_files():
        if p.suffix=='.py':ast.parse(p.read_text())
        if p.suffix.lower() in ['.pdf','.png','.jpg','.ttf','.otf','.npy','.npz','.bin']:
            raise AssertionError('Private/binary public artifact: '+p.name)
    statuses=['verification.json','fail_closed_tests.json','d4_planner_tests.json','table1_status.json',
                'd4_status.json','drawing_status.json','removed_drawing_status.json','existing_regressions/regressions.json','public_replay/replay.json']
    assert all(json.loads((HERE/n).read_text())['passed'] for n in statuses)
    pdfs=list((HERE/'data_raw/repaired').rglob('*.pdf'))
    assert len(pdfs)==660
    relative=[p.relative_to(REPO).as_posix() for p in pdfs]
    ignored=subprocess.check_output(['git','check-ignore','--stdin'],cwd=REPO,input='\n'.join(relative)+'\n',text=True).splitlines()
    assert set(relative)==set(ignored)
    expected=['rwaudit/fix.py','rwaudit/__main__.py']
    changed=subprocess.check_output(['git','diff','--name-only'],cwd=REPO,text=True).splitlines()
    assert set(changed)==set(expected),changed
    assert not subprocess.check_output(['git','diff','--cached','--name-only'],cwd=REPO)
    privacy=json.loads((HERE/'privacy.json').read_text())
    assert privacy['passed'] and not sum(privacy['hits'].values())
    result=dict(passed=True,recorded_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                branch='review8-fail-closed-d4',base_commit='97cbcff0f9bd1d96acd2245c841534d5a4bc890a',
                protected_released_files_verified=534,modified_tracked_files=expected,
                private_repaired_pdfs=660,all_private_pdfs_git_ignored=True,
                publication_tests_passed=12,planner_test_groups_passed=4,existing_regression_groups_passed=15,
                statistical_replay_tables=11,primary_count_identities=24,
                no_commit_push_or_pr=True,outside_drawing_gate_enabled=False,
                privacy_passed=True,root_release_index_not_rewritten=True,
                checksum_scope='all new public Review 8 files except this self-index; plus both edited source files')
    save(HERE/'final_validation.json',result)
    files=[p for p in public_files() if p!=HERE/'SHA256SUMS']+[REPO/n for n in expected]
    def name(p):
        return p.relative_to(HERE).as_posix() if HERE in p.parents else '../../'+p.relative_to(REPO).as_posix()
    (HERE/'SHA256SUMS').write_text(''.join(digest(p)+'  '+name(p)+'\n' for p in sorted(files)))
    print('Review 8 public checksum entries',len(files),'private PDFs ignored',len(pdfs),'protected files unchanged',534)


if __name__=='__main__':main()
