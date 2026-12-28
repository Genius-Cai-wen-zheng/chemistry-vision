"""Derive only simulation counters from current measurements using the original threshold logic."""
from pathlib import Path
from collections import Counter
import sys,os,tempfile,datetime
from relay import expected
from publish import collect
from evidence import sha,read,dump,AUDIT,BASE
def make(root):
    assert root.is_relative_to(AUDIT)
    target=root/'raw/simulation.json'
    assert not target.exists()
    refs=['touch-auto','touch-canvas','touch-webgl','browser-modes','portable']
    sources={}
    for k in refs:
        f=root/('raw'if k.startswith('touch-')else'low/raw')/(k+'.json');doc=read(f)
        assert doc['versionAtStart']==doc['versionAtFinish']==expected
        assert doc['input'].get('dist/app.js')==sha(root/'runtime/dist/app.js')
        sources[k]=f
    with tempfile.TemporaryDirectory(dir=root)as d:
        tmp=Path(d)
        for k,f in sources.items():os.link(f,tmp/f.name)
        cases,_,v=collect(tmp,True)
        assert v==expected
        metrics=cases['simulation'];rows=metrics['cases']
    for r in rows:
        r['evidence']=sources[Path(r['evidence']).stem].relative_to(root).as_posix()
    metrics.update(versionAtStart=v,versionAtFinish=v,command='python -B replay/metrics.py work/seewo-audit/suite50',
            input={str(f.relative_to(BASE)):sha(f)for f in sources.values()},
            probeSha256={'publish.py':sha(BASE/'acceptance/publish.py')},
            counts=dict(Counter(v['conclusion']for v in rows)),calculated=datetime.datetime.now(datetime.timezone.utc).isoformat())
    dump(target,metrics)
    print('单列模拟项目',len(rows),metrics['counts'])
    assert len(rows)==12
if __name__=='__main__':make(Path(sys.argv[1]).resolve())
