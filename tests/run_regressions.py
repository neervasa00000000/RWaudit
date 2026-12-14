"""Run the original 11 legacy + 4 corrected/default regression groups. No skips."""
import argparse,importlib.util,json,os,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'scripts'),str(ROOT/'tests'),str(ROOT/'insertion')]
import rwlib
def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True);os.environ['RWAUDIT_RESULTS']=str(a.out.resolve());rwlib.RESULTS=a.out.resolve()
    required=[rwlib.CENSUS,rwlib.DATA/'tools/pdf-redactor/pdf_redactor.py',rwlib.DATA/'thread0_work/groundtruth.csv']
    required += [rwlib.FONTS/f'Liberation{family}-{style}.ttf' for family in ['Sans','Serif','Mono'] for style in ['Regular','Bold','Italic','BoldItalic']]
    if any(not f.is_file() for f in required):raise SystemExit('Missing Census/fonts/pdf-redactor or saved development fixtures; see tests/README.md. No tests skipped.')
    spec=importlib.util.spec_from_file_location('historical_tests',ROOT/'tests/test_rwaudit.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
    if not old.stirling_up():raise SystemExit('Start the pinned local Stirling server on port 8088; no fixture groups skipped.')
    original=old.fix_pdf
    def compatible(*args,**kwargs):return original(*args,**dict(kwargs,legacy_room_origin=True))
    old.fix_pdf=compatible
    code=old.main()
    if code:raise SystemExit(code)
    import unittest,test_room
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(test_room.Tests))
    (a.out/'regressions.json').write_text(json.dumps(dict(passed=result.wasSuccessful(),historical_groups=11,new_groups=result.testsRun,historical_legacy_room_origin=True),indent=2)+'\n')
    raise SystemExit(not result.wasSuccessful())
if __name__=='__main__':main()
