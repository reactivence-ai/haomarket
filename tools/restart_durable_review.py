"""Restart only a managed durable acceptance fixture, using its stop request."""
from pathlib import Path
import json
import os
import subprocess
import sys
import time
ROOT=Path(__file__).resolve().parent.parent
fixture=Path(sys.argv[1]).resolve()
assert fixture.parent==ROOT/'.audit' and fixture.name.startswith('durable-')
assert (fixture/'test.env').is_file() and (fixture/'haomarket.db').is_file()
run=fixture/'run'
if (run/'run.json').exists():
    (run/'stop.request').touch()
    for _ in range(150):
        if not (run/'run.json').exists():break
        time.sleep(.2)
    else:raise RuntimeError('Managed stop did not finish; no forced kill attempted')
env={k:v for k,v in os.environ.items() if not k.startswith('HAO_')}
python=ROOT/'.venv/Scripts/python.exe'
if not python.is_file():python=Path(sys.executable)
with (fixture/'process.log').open('ab') as log:
    process=subprocess.Popen([str(python),'-B','tools/run_service.py','--env',str(fixture/'test.env'),'--profile','lan'],cwd=ROOT,env=env,stdout=log,stderr=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
for _ in range(100):
    if (run/'run.json').exists():
        data=json.loads((run/'run.json').read_text());data['base']='http://127.0.0.1:'+str(data['port'])
        (fixture/'run.json').write_text(json.dumps(data),encoding='utf-8')
        print(json.dumps({'base':data['base'],'pid':data['pid']}));break
    if process.poll() is not None:raise RuntimeError('Review failed to start')
    time.sleep(.1)
else:raise RuntimeError('Review startup timeout')
