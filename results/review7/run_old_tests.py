"""Run all eleven historical groups in explicit legacy compatibility mode."""
from r7_common import *
import importlib.util
spec=importlib.util.spec_from_file_location('historical_tests',ROOT/'tests/test_rwaudit.py');t=importlib.util.module_from_spec(spec);spec.loader.exec_module(t)
t.OUT=Path(tempfile.mkdtemp(prefix='review7-synthetic-tests-'));t.RESULTS=HERE
original=t.fix_pdf
def compatible(*a,**kw):return original(*a,**dict(kw,legacy_room_origin=True))
t.fix_pdf=compatible
if __name__=='__main__':
    code=t.main();path=HERE/'rw_partA_tests.csv';rs=load(path);write(path,[dict(r,legacy_room_origin=True) for r in rs]);save(HERE/'old_tests.json',dict(passed=code==0,executed=len(rs),legacy_room_origin=True,scope='unchanged historical assertions, including finite legacy field widths; new default covered separately',utc=utc()));raise SystemExit(code)
