"""Failure-loop budget and intentional stop during backoff; no real DB opened."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parent.parent

def main():
    target=ROOT/'.audit'/('supervisor-budget-'+str(int(time.time())));target.mkdir()
    env={k:v for k,v in os.environ.items() if not k.startswith('HAO_')};result={}
    for case in ('budget','stop_backoff'):
        folder=target/case;folder.mkdir();run=folder/'run';cfg=folder/'test.env'
        cfg.write_text('\n'.join(k+'='+str(v) for k,v in dict(HAO_DB_PATH=folder/'deliberately-absent.db',HAO_STATE_PATH=folder/'state.db',HAO_RUN_DIR=run,HAO_BASE_URL='http://127.0.0.1:8081',HAO_CLICK_ENABLED=0,HAO_CLICK_HOSTED_ENABLED=0).items()))
        p=subprocess.Popen([sys.executable,'-B','tools/supervise_service.py','--env',str(cfg),'--profile','lan'],cwd=ROOT,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
        if case=='stop_backoff':
            deadline=time.monotonic()+10
            while time.monotonic()<deadline:
                if (run/'supervisor.log').exists() and 'restart_pending' in (run/'supervisor.log').read_text():break
                time.sleep(.1)
            else:raise AssertionError('No restart event')
            (run/'supervisor.stop').touch()
        out,err=p.communicate(timeout=50)
        assert not out and not err,'Unexpected supervisor output'
        events=[json.loads(s)['event'] for s in (run/'supervisor.log').read_text().splitlines()]
        if case=='budget':assert p.returncode==1 and events.count('child_started')==5 and 'restart_exhausted' in events
        else:assert p.returncode==0 and events.count('child_started')==1
        assert not (folder/'deliberately-absent.db').exists()
        result[case]=True
    result['passed']=True;(target/'result.json').write_text(json.dumps(result,indent=2));print(json.dumps(result));print('Evidence: '+str(target.relative_to(ROOT)))

if __name__=='__main__':main()
