"""Record exact IDs created by one automatic browser run, even on failure."""
import json,sqlite3,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
fixture=Path(sys.argv[1]).resolve();snapshot=Path(sys.argv[2]).resolve()
assert fixture.is_relative_to(root/'.audit') and snapshot.is_relative_to(fixture)
with sqlite3.connect((fixture/'haomarket.db').as_uri()+'?mode=ro',uri=True) as db:
    now={key:[r[0] for r in db.execute('SELECT id FROM '+table)] for key,table in [('test_products','catalog_products'),('test_categories','categories')]}
if sys.argv[3]=='begin':snapshot.write_text(json.dumps(now));raise SystemExit
before=json.loads(snapshot.read_text());file=fixture/'presentation.json'
config=json.loads(file.read_text(encoding='utf-8')) if file.exists() else {'database':str(fixture/'haomarket.db')}
assert config['database']==str(fixture/'haomarket.db')
for key,ids in now.items():
    for pid in set(ids)-set(before[key]):config.setdefault(key,{})[str(pid)]='Automatic browser run: '+snapshot.parent.name+'; exact created ID'
file.write_text(json.dumps(config,ensure_ascii=False,indent=2),encoding='utf-8')
