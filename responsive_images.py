"""Content-addressed image derivatives; source files and DB approval stay intact."""
import hashlib
import html
import io
import json
import os
from pathlib import Path
import threading
import uuid
from urllib.parse import urlsplit
from PIL import Image, ImageOps

ROOT=Path(__file__).resolve().parent
WIDTHS=(320,640,960,1280,1600)
_cache={}
_lock=threading.RLock()

def oriented(image):
    image=ImageOps.exif_transpose(image)
    return image.convert('RGBA' if 'A' in image.getbands() or 'transparency' in image.info else 'RGB')

def _atomic(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_name(path.name+'.'+uuid.uuid4().hex+'.tmp')
    tmp.write_bytes(data);os.replace(tmp,path)

def prepare(url,root=ROOT):
    root=Path(root).resolve();parsed=urlsplit(url)
    if parsed.scheme or parsed.netloc or not parsed.path.startswith('/assets/products/'):return None
    source=(root/parsed.path.lstrip('/')).resolve()
    if not source.is_relative_to(root/'assets/products') or not source.is_file() or source.suffix.lower() not in ('.png','.jpg','.jpeg','.webp'):return None
    stat=source.stat();key=(str(source),stat.st_mtime_ns,stat.st_size)
    with _lock:
        if key in _cache:return _cache[key]
        data=source.read_bytes();source_hash=hashlib.sha256(data).hexdigest()
        reference=root/'.media-originals'/('ref-'+source.stem+'.json')
        if reference.exists():
            ref=json.loads(reference.read_text())
            original=root/'.media-originals'/ref['file']
            if ref['normalized_sha256']==source_hash and original.parent==root/'.media-originals' and original.is_file():data=original.read_bytes()
        digest=hashlib.sha256(b'hao-responsive-v1'+data).hexdigest()
        directory=root/'assets/products/responsive'/digest
        manifest=directory/'manifest.json'
        if manifest.exists():
            result=json.loads(manifest.read_text())
            if all((root/r['path'].lstrip('/')).is_file() for r in result['variants']):
                _cache[key]=result;return result
        with Image.open(io.BytesIO(data)) as raw:
            if raw.width*raw.height>20_000_000 or getattr(raw,'n_frames',1)!=1:return None
            image=oriented(raw)
        widths=sorted({min(w,image.width) for w in WIDTHS})
        result={'width':image.width,'height':image.height,'variants':[]}
        for width in widths:
            height=max(1,round(image.height*width/image.width))
            copy=image.resize((width,height),Image.Resampling.LANCZOS) if width!=image.width else image
            output=io.BytesIO();copy.save(output,'WEBP',quality=86,method=6)
            filename=directory/(str(width)+'.webp');_atomic(filename,output.getvalue())
            result['variants'].append({'width':width,'height':height,'path':'/'+filename.relative_to(root).as_posix()})
        _atomic(manifest,json.dumps(result).encode());_cache[key]=result;return result

def attributes(url,sizes,root=ROOT):
    try:data=prepare(url,root)
    except (OSError,ValueError):return ''  # A damaged legacy photo must not break the page.
    if not data:return ''
    srcset=', '.join(r['path']+' '+str(r['width'])+'w' for r in data['variants'])
    return f' width="{data["width"]}" height="{data["height"]}" srcset="{html.escape(srcset,quote=True)}" sizes="{html.escape(sizes,quote=True)}"'

def store_upload(root,target,raw,normalized):
    root=Path(root).resolve();target=Path(target).resolve()
    assert target.is_relative_to(root/'assets/products/uploads')
    with Image.open(io.BytesIO(raw)) as image:ext={'JPEG':'jpg','PNG':'png','WEBP':'webp'}[image.format]
    private=root/'.media-originals';filename=hashlib.sha256(raw).hexdigest()+'.'+ext
    if not (private/filename).exists():_atomic(private/filename,raw)
    _atomic(target,normalized)
    _atomic(private/('ref-'+target.stem+'.json'),json.dumps({'file':filename,'normalized_sha256':hashlib.sha256(normalized).hexdigest()}).encode())
    prepare('/'+target.relative_to(root).as_posix(),root)

CARD_SIZES='(max-width:640px) calc((100vw - 42px) / 2), (max-width:1000px) calc((100vw - 64px) / 3), (min-width:1480px) 335px, calc((100vw - 120px) / 4)'
HERO_SIZES='(max-width:700px) calc((100vw - 32px) * .48), (min-width:1480px) 756px, calc((100vw - 80px) * .54)'
GALLERY_SIZES='(max-width:768px) calc(100vw - 56px), 640px'
