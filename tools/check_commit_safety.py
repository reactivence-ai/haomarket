"""Audit staged paths/content; never print detected secret values."""
import pathlib
import re
import subprocess
import sys

paths=subprocess.check_output(['git','ls-files','--cached','-z']).decode().split('\0')
issues=[]
for name in filter(None,paths):
    p=pathlib.PurePosixPath(name)
    lower=name.lower()
    if any(part in ('backups','.audit','__pycache__','.venv','venv') for part in p.parts) or (p.name.startswith('.env') and p.name!='.env.example') or re.search(r'\.(?:db|sqlite3?)(?:-|$)|\.(?:log|pem|key|pyc)$',lower):
        issues.append((name,'runtime/secret path'))
        continue
    if p.suffix in ('.html','.py','.js','.mjs','.md','.css') or p.name=='.env.example':
        content=subprocess.check_output(['git','show',':'+name]).decode('utf-8',errors='replace')
        if ('-----BEGIN ' + 'PRIVATE KEY-----') in content or ('-----BEGIN RSA ' + 'PRIVATE KEY-----') in content:
            issues.append((name,'private key'))
        if p.suffix=='.html':
            patterns={
                'stored CSRF':r'(?:name="_token" value="|name="csrf-token" content=")(?!__CSRF_TOKEN__)[^"]+',
                'tracking token':r'data-cf-beacon',
                'stored contact':r'\+998\d{9}',
                'stored address selection':r'value="saved:\d+"',
            }
            for label,pattern in patterns.items():
                if re.search(pattern,content):issues.append((name,label))
for name,reason in issues:print('FAIL',name,reason)
print(f'Checked {sum(bool(p) for p in paths)} staged/tracked paths; findings: {len(issues)}')
sys.exit(bool(issues))
