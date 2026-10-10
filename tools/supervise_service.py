"""Small Windows child supervisor. Secrets stay in the private env file."""
import argparse
import json
import logging
from logging.handlers import RotatingFileHandler
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--env',required=True,type=Path);parser.add_argument('--profile',required=True,choices=['lan','https-staging']);args=parser.parse_args()
    os.environ['HAO_ENV_FILE']=str(args.env.resolve())
    import server
    run=Path(os.environ['HAO_RUN_DIR'])
    if not run.is_absolute():raise ValueError('Absolute run directory required')
    run.mkdir(parents=True,exist_ok=True)
    lease=(run/'supervisor.lock').open('a+b');lease.seek(0)
    if not lease.read(1):lease.write(b'0');lease.flush()
    lease.seek(0);msvcrt.locking(lease.fileno(),msvcrt.LK_NBLCK,1)
    stop=run/'supervisor.stop';stop.unlink(missing_ok=True)
    logger=logging.getLogger('hao-supervisor');logger.setLevel(logging.INFO)
    logger.addHandler(RotatingFileHandler(run/'supervisor.log',maxBytes=256*1024,backupCount=3,encoding='utf-8'))
    def log(event,**data):logger.info(json.dumps(dict(time=int(time.time()),event=event,**data)))
    command=[sys.executable,'-B',str(ROOT/'tools/run_service.py'),'--env',str(args.env.resolve()),'--profile',args.profile]
    failures=0;child=None
    try:
        while not stop.exists():
            started=time.monotonic()
            child=subprocess.Popen(command,cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
            log('child_started',pid=child.pid)
            while child.poll() is None:
                if stop.exists():(run/'stop.request').touch()
                time.sleep(.25)
            code=child.returncode;log('child_exited',exit_code=code)
            if stop.exists() or code==0:return 0
            failures=1 if time.monotonic()-started>300 else failures+1
            if failures>=5:log('restart_exhausted');return 1
            delay=min(60,2**failures);log('restart_pending',seconds=delay)
            until=time.monotonic()+delay
            while time.monotonic()<until and not stop.exists():time.sleep(.25)
        return 0
    finally:
        if child and child.poll() is None:
            (run/'stop.request').touch();child.wait(timeout=90)
        log('supervisor_stopped');lease.close()

if __name__=='__main__':
    try:raise SystemExit(main())
    except (ValueError,OSError,KeyError):raise SystemExit(1)
