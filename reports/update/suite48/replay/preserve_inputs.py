"""Retain the R48 bytes when the project switches to the next version."""
from pathlib import Path
import datetime,sys,shutil,hashlib,json,os
def digest(f):
    with f.open('rb')as r:return hashlib.file_digest(r,'sha256').hexdigest()
if __name__=='__main__':
    root=Path(sys.argv[1]);store=root/'runtime'
    assert root.resolve().is_relative_to(Path('work/seewo-audit').resolve())
    check=json.loads((root/'control/release-after.json').read_text());results={}
    for item in ('work/build/scene-version.json','dist/app.js','dist/app.css','dist/data/scope.json'):
        p=store/item
        assert not p.is_symlink()and p.stat().st_nlink>1 and os.path.samefile(p,item)
        h=digest(p)
        b=p.with_name(p.name+'.saved');assert not b.exists()
        shutil.copy2(p,b);assert digest(b)==h
        b.replace(p);assert digest(p)==digest(Path(item))==h
        assert p.stat().st_nlink==1 and not os.path.samefile(p,item)
        results[item]=h
    assert results['work/build/scene-version.json']==check['stampSHA']
    with (root/'control/preserved-files.json').open('x')as f:
        json.dump(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(),inputs=results,script=digest(Path(__file__)),note='R48 运行结束且全量复核发布摘要后，隔离工作副本中这四个硬链接已替换为同摘要的独立副本，防止源目录更新影响归档。'),f,ensure_ascii=False,indent=1)
