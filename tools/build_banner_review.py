"""Static review-only hero samples, with unchanged production banner renderer/CSS."""
from contextlib import closing
from pathlib import Path
import hashlib,json,re,sqlite3,sys,urllib.request
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
import commerce,home_products
out=ROOT/'.audit/banner-decision';out.mkdir(exist_ok=True)
request=urllib.request.Request('https://haomarket.uz/',headers={'User-Agent':'Mozilla/5.0'})
with urllib.request.urlopen(request,timeout=25) as response:
    assert response.status==200;source=response.read().decode('utf-8')
(out/'https-home-original.html').write_text(source,encoding='utf-8')
source=re.sub(r'<script\b[^>]*>.*?</script>','',source,flags=re.S|re.I)
source=source.replace('<head>','<head><base href="https://haomarket.uz/">',1)
products=[]
with closing(sqlite3.connect((ROOT/'.audit/https-review/haomarket.db').as_uri()+'?mode=ro',uri=True)) as db:
    db.row_factory=sqlite3.Row
    for pid in [17,18,19]:
        product=commerce.public_product(db,db.execute('SELECT * FROM catalog_products WHERE id=?',(pid,)).fetchone())
        assert product['presentation_image'] and product['image'].startswith('/assets/products/demo/')
        markup=home_products.banner([product]);html,count=re.subn(r'<section class="product-hero hero-background".*?</section>',lambda _:markup,source,count=1,flags=re.S)
        assert count==1
        html=re.sub(r'<title>.*?</title>',f'<title>KO‘RIB CHIQISH NAMUNASI — #{pid} — {product["name"]}</title>',html,count=1,flags=re.S)
        html=html.replace('<html ',f'<html data-review-sample="{pid}" ',1)
        file=out/f'preview-{pid}.html';file.write_text(html,encoding='utf-8')
        products.append({'id':pid,'name':product['name'],'image':product['image'],'route':home_products.url(product),'html':str(file),'sha256':hashlib.sha256((ROOT/product['image'].lstrip('/')).read_bytes()).hexdigest()})
(out/'preview-input.json').write_text(json.dumps({'review_only':True,'production_hero_passed':False,'products':products},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'review_only':True,'products':[p['id'] for p in products]}))
