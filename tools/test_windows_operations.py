"""Temporary Task Scheduler task; existing accounts/data copied, never main LAN."""
import json
import os
from pathlib import Path
import socket
import sqlite3
import subprocess
import sys
import time
import urllib.request

ROOT=Path(__file__).resolve().parent.parent

def main():
    stamp=str(int(time.time()));target=ROOT/'.audit'/('windows-ops-'+stamp);target.mkdir()
    source=ROOT/'.audit/action-browser-20261010-090539/haomarket.db'
    dbpath=target/'haomarket.db';run=target/'run';state=target/'runtime.sqlite'
    with sqlite3.connect(source.as_uri()+'?mode=ro',uri=True) as a,sqlite3.connect(dbpath) as b:a.backup(b)
    with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    base=f'http://127.0.0.1:{port}';config=target/'test.env'
    config.write_text('\n'.join(k+'='+str(v) for k,v in dict(HAO_DB_PATH=dbpath,HAO_STATE_PATH=state,HAO_RUN_DIR=run,HAO_PORT=port,HAO_BASE_URL=base,HAO_COOKIE_SECURE=0,HAO_CLICK_ENABLED=0,HAO_CLICK_HOSTED_ENABLED=0,HAO_SEED_DEMO=0,HAO_MAIL_MODE='disabled').items()))
    name='HAO-Test-Operations-'+stamp;result={};registered=False
    def task(action):
        r=subprocess.run(['powershell.exe','-NoProfile','-ExecutionPolicy','Bypass','-File',str(ROOT/'tools/windows_task.ps1'),'-Action',action,'-TaskName',name,'-EnvFile',str(config)],capture_output=True,cwd=ROOT,creationflags=subprocess.CREATE_NO_WINDOW)
        if r.returncode:
            (target/(action+'-failure.txt')).write_bytes(r.stderr)
            raise AssertionError('Task '+action+' failed; private local evidence saved')
    def ready(old=None):
        deadline=time.monotonic()+85
        while time.monotonic()<deadline:
            try:
                data=json.loads((run/'run.json').read_text());pid=data['pid']
                if pid!=old:
                    with urllib.request.urlopen(base+'/healthz',timeout=2) as r:
                        body=r.read();assert body==b'{"status":"ok"}' and r.headers['Cache-Control']=='no-store'
                    return pid
            except (OSError,ValueError):pass
            time.sleep(.5)
        raise AssertionError('Readiness timeout')
    try:
        task('Register');registered=True;task('Start');pid=ready();result['scheduled_start']=True
        task('Start');time.sleep(1);assert ready()==pid;result['task_ignore_duplicate']=True
        env={k:v for k,v in os.environ.items() if not k.startswith('HAO_')}
        duplicate=subprocess.run([sys.executable,'-B','tools/run_service.py','--env',str(config),'--profile','lan'],env=env,cwd=ROOT,capture_output=True,timeout=15)
        assert duplicate.returncode!=0 and ready()==pid;result['direct_duplicate_rejected']=True
        print('Task start, health and duplicate guards: PASS',flush=True)
        # Kill only the PID obtained from this new private fixture, never by port/name.
        subprocess.run(['taskkill.exe','/PID',str(pid),'/F'],check=True,capture_output=True)
        t=time.monotonic();newpid=ready(pid);result['crash_restart_seconds']=round(time.monotonic()-t,2)
        result['crash_recovery']=newpid!=pid
        print('Supervised child crash recovery: PASS',flush=True)
        task('Stop');assert not (run/'run.json').exists();result['graceful_stop']=True
        time.sleep(3);assert not (run/'run.json').exists()
        task('Start');assert ready()!=newpid;result['manual_restart']=True
        task('Stop');task('Remove');registered=False
        result.update(public_health_redacted=True,windows_reboot_tested=False,logon_trigger_tested=False,task_removed=True,passed=True)
        (target/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result));print('Evidence: '+str(target.relative_to(ROOT)))
    finally:
        if registered:
            task('Stop');task('Remove')

if __name__=='__main__':main()
