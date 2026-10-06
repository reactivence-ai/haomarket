"""Download reviewed source photographs and retain exact attribution metadata."""
import json,re,urllib.request,urllib.parse,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1];directory=root/'.audit/photo-research'
c=json.loads((directory/'candidates.json').read_text(encoding='utf-8'));pairs=json.loads((directory/'pairs.json').read_text(encoding='utf-8'))
pot=next(p for p in json.loads((directory/'pots.json').read_text()) if '0264' in p['title']);i=pot['imageinfo'][0];m=i['extmetadata']
clean=lambda k:re.sub('<[^>]+>','',m.get(k,{}).get('value',''))
p=dict(title=pot['title'],url=i['url'],page=i['descriptionurl'],author=clean('Artist'),license=clean('LicenseShortName'),license_url=clean('LicenseUrl'),width=i['width'],height=i['height'])
selection=[{'pid':236,'photos':[c[0],c[1]]},{'pid':237,'photos':[c[2],c[3]]},{'pid':239,'photos':[p]},{'pid':241,'photos':[c[8],c[9]]},{'pid':242,'photos':[pairs[2],pairs[3]]}]
# Explicitly reviewed additional series; titles prevent accidental index substitution.
for pid,file,titles in [(238,'followup-candidates.json',['File:Logitech Z130-8049.jpg','File:Logitech Z130-8051.jpg']),(240,'block-candidates.json',['File:Toy blocks - Snap 2532.JPG','File:Toy blocks - Snap 2534.JPG'])]:
    if not (directory/file).exists():continue
    source={row['title']:row for row in json.loads((directory/file).read_text(encoding='utf-8'))}
    photos=[]
    for title in titles:
        info=source[title]['imageinfo'][0];meta=info['extmetadata']
        value=lambda key:re.sub('<[^>]+>','',meta.get(key,{}).get('value',''))
        photos.append(dict(title=title,url=info['url'],page=info['descriptionurl'],author=value('Artist'),license=value('LicenseShortName'),license_url=value('LicenseUrl'),width=info['width'],height=info['height']))
    selection.append(dict(pid=pid,photos=photos))
headers={'User-Agent':'HAO-Market-local-photo-audit/1.0'}
for item in selection:
    for index,photo in enumerate(item['photos']):
        print(photo['title'],flush=True)
        assert photo['license'] in ('CC BY-SA 3.0','CC BY-SA 4.0') and photo['license_url'].startswith('https://creativecommons.org/')
        # Official large rendition when original exceeds the upload's safety limit.
        url=photo['url']
        if item['pid']==242:
            # Use the already inspected official preview; respect source rate limits.
            data=Path(photo['local']).read_bytes()
            dest=directory/f"reference-{item['pid']}-{index}.jpg";dest.write_bytes(data)
            photo.update(local=str(dest.resolve()),download_url='',rendition_note='Previously downloaded official reference preview; original retry rate limited',sha256=hashlib.sha256(data).hexdigest())
            continue
        if photo['width']*photo['height']>20_000_000:
            query=dict(action='query',format='json',titles=photo['title'],prop='imageinfo',iiprop='url|size',iiurlwidth=1920)
            endpoint='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(query)
            d=json.load(urllib.request.urlopen(urllib.request.Request(endpoint,headers=headers),timeout=30))
            url=next(iter(d['query']['pages'].values()))['imageinfo'][0]['thumburl']
        url=url.split('?')[0]
        cached=directory/f"reference-{item['pid']}-{index}.jpg"
        if cached.exists():
            data=cached.read_bytes()
            url=''
            photo['rendition_note']='Cached inspected reference rendition; canonical source retained'
        else:
            data=urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=30).read()
        if len(data)>=8*1024*1024:
            query=dict(action='query',format='json',titles=photo['title'],prop='imageinfo',iiprop='url|size',iiurlwidth=1920)
            endpoint='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(query)
            d=json.load(urllib.request.urlopen(urllib.request.Request(endpoint,headers=headers),timeout=30))
            url=next(iter(d['query']['pages'].values()))['imageinfo'][0]['thumburl']
            data=urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=30).read()
        assert len(data)<8*1024*1024,photo['title']
        dest=directory/f"reference-{item['pid']}-{index}.jpg";dest.write_bytes(data)
        photo.update(local=str(dest.resolve()),download_url=url,sha256=hashlib.sha256(data).hexdigest())
(directory/'selection.json').write_text(json.dumps(selection,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({'products':len(selection),'photographs':sum(len(i['photos']) for i in selection),'missing_pair_ids':[pid for pid in range(236,243) if len(next((p['photos'] for p in selection if p['pid']==pid),[]))<2]}))


