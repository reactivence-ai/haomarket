"""Build review-only evidence sidecar; no SQLite writes and no name-only deletion."""
import contextlib,hashlib,html,json,re,sqlite3
import argparse
from pathlib import Path
from urllib.parse import urlsplit

root=Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser();parser.add_argument('--fixture',default=str(root/'.audit/action-browser-20261006-012021'));parser.add_argument('--inherit')
args=parser.parse_args();fixture=Path(args.fixture).resolve()
assert fixture.is_relative_to(root/'.audit')
database=(fixture/'haomarket.db').resolve()
data={'database':str(database),'media':{},'test_products':{},'test_categories':{}}
with contextlib.closing(sqlite3.connect(database.as_uri()+'?mode=ro',uri=True)) as db:
    db.row_factory=sqlite3.Row
    products=[dict(p) for p in db.execute('SELECT * FROM catalog_products')]
    if args.inherit:
        source=Path(args.inherit).resolve();assert source.is_relative_to(root/'.audit')
        previous=json.loads((source/'presentation.json').read_text(encoding='utf-8'))
        assert previous['database']==str(source/'haomarket.db')
        with contextlib.closing(sqlite3.connect((source/'haomarket.db').as_uri()+'?mode=ro',uri=True)) as original:
            for cid,proof in previous.get('test_categories',{}).items():
                before=original.execute('SELECT * FROM categories WHERE id=?',(cid,)).fetchone()
                after=db.execute('SELECT * FROM categories WHERE id=?',(cid,)).fetchone()
                if before and after and before==tuple(after):data['test_categories'][cid]=proof
    for p in products:
        audit=[tuple(a) for a in db.execute('SELECT action,reason FROM admin_audit WHERE entity=? AND entity_id=?',('product',str(p['id'])))]
        evidence=[r[0] for r in db.execute('SELECT evidence FROM product_images WHERE product_id=?',(p['id'],))]
        if p['source']=='Synthetic supplier' and any('Browser' in a[1] for a in audit):
            data['test_products'][str(p['id'])]='Synthetic supplier + browser creation audit'
        elif any('synthetic' in e.lower() for e in evidence) and any(a[0]=='product.autosave' for a in audit):
            data['test_products'][str(p['id'])]='Synthetic image evidence + autosave audit; tools/browser_final.mjs'
        elif p['id'] in (217,218) and re.fullmatch(r'uitest-(basic|plus)-[0-9a-f]{6}',p['slug']):
            data['test_products'][str(p['id'])]='Exact fixture slug/ID from tools/start_manual_review.py; not a name match'
    for c in db.execute('SELECT id,name FROM categories'):
        evidence=[tuple(a) for a in db.execute('SELECT action,reason,after_json FROM admin_audit WHERE entity=? AND entity_id=?',('category',str(c['id'])))]
        linked=[p for p in products if p['category_id']==c['id']]
        if linked and all(str(p['id']) in data['test_products'] for p in linked):
            data['test_categories'][str(c['id'])]='Only evidence-backed test products attached'
        elif any('acceptance' in a[1].lower() for a in evidence):
            data['test_categories'][str(c['id'])]='Explicit acceptance reason in creation audit'
        elif not linked and any('FINAL synthetic' in a[2] for a in evidence):
            # Cross-check the precise name against saved browser fixture source/output.
            match=re.search(r'\b(\d{13})\b',c['name'])
            if not match:continue
            stamp=int(match[1])
            if any(c['name'] in p.read_text(encoding='utf-8',errors='replace') or (0<=stamp-int(p.parent.name.split('-')[-1])<30000 and re.search(r'categor(y|ies)',p.read_text(encoding='utf-8',errors='replace').lower())) for p in fixture.glob('browser-*/result.json')):
                data['test_categories'][str(c['id'])]='Creation audit + exact browser fixture evidence'
    sources=[root/'index.html',*sorted((root/'restored').glob('*.html'))]
    for source in sources:
        text=source.read_text(encoding='utf-8')
        for pid,body in re.findall(r'<a\b[^>]*href="[^"\s]*/mahsulot/[^"\s]*-(\d+)"[^>]*>(.*?)</a>',text,re.S):
            p=next((p for p in products if p['id']==int(pid)),None)
            image=re.search(r'<img\b[^>]*src="([^"]+)"',body)
            if not p or not image:continue
            plain=html.unescape(re.sub('<[^>]+>',' ',body))
            if p['name'] not in plain:continue
            def local(value):return urlsplit(value).path.replace('/storage/','/assets/').lstrip('/')
            path=local(image[1]);expected=local(p['image'])
            if path!=expected or not path.startswith('assets/products/demo/'):continue
            if sum(local(other['image'])==path for other in products)!=1:continue
            file=root/path
            if not file.is_file():continue
            data['media'][pid]={'original_path':p['image'],'path':'/'+path,'source':str(source.relative_to(root)),'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'evidence':'Same product ID + exact name + same unique stored path in archived HTML; demo provenance, rights not approved'}
(fixture/'presentation.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'media_ids':list(data['media']),'test_product_ids':list(data['test_products']),'test_category_ids':list(data['test_categories'])}))
