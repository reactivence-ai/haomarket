"""Backfill derived images without changing originals or any database records."""
import hashlib
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import responsive_images as ri

def main():
    files=[p for p in (ri.ROOT/'assets/products').rglob('*') if p.is_file() and p.suffix.lower() in ('.png','.jpg','.jpeg','.webp') and 'responsive' not in p.relative_to(ri.ROOT/'assets/products').parts]
    before={str(p.relative_to(ri.ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    ready=[];skipped=[]
    for p in files:
        try:
            result=ri.prepare('/'+p.relative_to(ri.ROOT).as_posix())
            (ready if result else skipped).append(p.relative_to(ri.ROOT).as_posix())
        except (OSError,ValueError):skipped.append(p.relative_to(ri.ROOT).as_posix())
    assert all(hashlib.sha256((ri.ROOT/p).read_bytes()).hexdigest()==digest for p,digest in before.items())
    result={'prepared':len(ready),'skipped':skipped,'original_hashes':before,'originals_unchanged':True,'database_written':False}
    target=ri.ROOT/'.audit/responsive-backfill.json';target.write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k!='original_hashes'}))

if __name__=='__main__':main()
