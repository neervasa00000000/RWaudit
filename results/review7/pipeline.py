"""Dependency-aware table pipeline. Waits for ongoing workers, never reruns them."""
import os,time,subprocess,sys,json,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
def waitfor(name):
    print('Waiting for',name,flush=True)
    while not (HERE/name).exists():time.sleep(10)
def run(*args):
    print('Running',*args,flush=True);env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1');subprocess.run([sys.executable,*args],check=True,env=env)
if __name__=='__main__':
    prefix='results/review7/'
    waitfor('main_execution.json');run(prefix+'analyze.py','main');run(prefix+'refusal_correction.py');waitfor('embedded_execution.json');run(prefix+'analyze.py','embedded')
    with (HERE/'replay_log.txt').open('w') as f:
        subprocess.run([sys.executable,prefix+'replay.py','--out','/tmp/review7-public-replay'],check=True,env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1'),stdout=f,stderr=subprocess.STDOUT)
    shutil.copyfile('/tmp/review7-public-replay/replay.json',HERE/'replay.json');print('All numerical tables and replay complete',flush=True)
