"""Read official Commons metadata; never assume a license from a search thumbnail."""
import concurrent.futures,json,urllib.parse,urllib.request,re
from pathlib import Path
root=Path(__file__).resolve().parents[1];out=root/'.audit/photo-research';out.mkdir(exist_ok=True)
queries=['blue t shirt','sneakers shoe','JBL GO2','cooking pot','lego bricks','perfume bottle','spray bottle']
def fetch(q):
    url='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=35,prop='imageinfo',iiprop='url|extmetadata|size',iiurlwidth=900))
    req=urllib.request.Request(url,headers={'User-Agent':'HAO-Market-local-photo-audit/1.0'})
    data=json.load(urllib.request.urlopen(req,timeout=25))
    rows=[]
    for p in data.get('query',{}).get('pages',{}).values():
        if 'imageinfo' not in p:continue
        i=p['imageinfo'][0];m=i.get('extmetadata',{})
        clean=lambda key:re.sub('<[^>]+>','',m.get(key,{}).get('value',''))
        rows.append(dict(title=p['title'],url=i['url'],thumb=i.get('thumburl'),page=i['descriptionurl'],width=i['width'],height=i['height'],license=clean('LicenseShortName'),license_url=clean('LicenseUrl'),author=clean('Artist'),description=clean('ImageDescription')))
    (out/(queries.index(q).__str__()+'.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    return q,[(r['title'],r['license']) for r in rows]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    for q,rows in pool.map(fetch,queries):print(json.dumps({'query':q,'files':rows},ensure_ascii=True))
