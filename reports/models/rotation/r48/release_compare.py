"""Optional comparison of two local release trees and independent captured frames.
Run without arguments before the new sweep, then use --live after capture.
"""
from pathlib import Path
import hashlib,json,sys
import os
from collections import Counter

HERE=Path(__file__).resolve().parent
WORK=HERE.parents[1]
SOURCE={'previous':WORK/'clean-source','current':WORK/'screen-source'}
RUN={'previous':HERE.parent/'r45','current':HERE}
def read(p):return json.loads(p.read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def write(p,v):
    temp=p.with_suffix('.json.new')
    temp.write_text(json.dumps(v,ensure_ascii=False,indent=1))
    temp.replace(p)

def load(base):
    data=base/'dist/data'
    logs={k:sha(p.read_bytes())for k,p in {'app.js':base/'dist/app.js','models.json':data/'models.json','library.json':data/'library.json'}.items()}
    scene=read(base/'work/build/scene-version.json')
    index={obj['id']:obj for obj in read(data/'library.json')['assets']}
    ids=sorted(k for k in read(data/'models.json') if k.startswith(('lab/solid/','lab/mol/')))
    assert len(ids)==438
    assets={k:data/'media'/(index[k]['key']+'.glb') for k in ids}
    assert set(assets.values())==set((data/'media').glob('*.glb'))
    return dict(files=logs,scene=scene),index,assets,data/'models.json'
def compare():
    prev,a,old,model1=load(SOURCE['previous'])
    new,b,cur,model2=load(SOURCE['current'])
    assert prev['scene']['build']=='d628440b6f6aef3d' and new['scene']['build']=='228b2e9e54286732'
    assert new['files']['app.js']=='f7d64d12756145ea4543f1f52b63a47034bda0f8b70b24596cc37440979ae123'
    assert old.keys()==cur.keys()
    out=[]
    for key in old:
        x=old[key].read_bytes();y=cur[key].read_bytes()
        out.append(dict(id=key,entrySame=a[key]==b[key],sameBytes=x==y,previous=sha(x),current=sha(y)))
    rec=dict(previous=prev,current=new,modelsSameBytes=model1.read_bytes()==model2.read_bytes(),
             assets=len(out),sameCatalogEntries=sum(v['entrySame']for v in out),
             identicalGlb=sum(v['sameBytes']for v in out),results=out)
    write(HERE/'release-compare.json',rec)
    print('models identical',rec['modelsSameBytes'],'assets identical',rec['identicalGlb'],'catalog entries',rec['sameCatalogEntries'])
    assert rec['modelsSameBytes'] and rec['identicalGlb']==rec['sameCatalogEntries']==438
    return rec

def compare_live(c):
    logs={}
    for what,d in RUN.items():
        inp=read(d/'inputs.json')
        assert inp['scene']==c[what]['scene'] and inp['files']['app.js']==c[what]['files']['app.js']
        assert inp['geometry']=={v['id']:v[what] for v in c['results']}
    for mode in ('software','gpu'):
        sets={};digests={}
        for what,d in RUN.items():
            file=d/'full'/(mode+'.jsonl')
            batches=[json.loads(l) for l in file.read_text().splitlines()]
            digests[what]=sha(file.read_bytes());sets[what]={r['id']:r for r in batches}
            assert len(sets[what])==len(batches)==438
            for name in set(r['batch']for r in batches):
                b=read(d/'full'/(name+'.json'))
                assert b['app_sha256']==c[what]['files']['app.js'] and b['mode']==mode
        assert digests['previous']!=digests['current']
        prev,cur=sets['previous'],sets['current']
        assert prev.keys()==cur.keys()
        stats=Counter();exceptions=[]
        for name in prev:
            x,y=prev[name],cur[name]
            assert x['batch']!=y['batch'] and x['drag']==y['drag']
            for t,(a,b) in enumerate(zip(x['frames'],y['frames'])):
                stats['frames']+=1
                checks=dict(sameView=all(a[k]==b[k]for k in ('size','css','eye','R','scale','projection')),
                            sameCanvas=a['png_sha256']==b['png_sha256'],sameAlpha=a['pixel_sha256']==b['pixel_sha256'],
                            sameMask=a['actual']==b['actual'],sameRaw=a['edge']==b['edge'],
                            sameTarget=a['pick']['expected']==b['pick']['expected'],sameObserved=a['pick']['actual']==b['pick']['actual'])
                for k,w in checks.items():stats[k]+=int(w)
                if not all(checks.values()):exceptions.append(dict(id=name,turn=t,different=[k for k in checks if not checks[k]]))
        assert stats['frames']==876
        logs[mode]=dict(jsonlSha256=digests,counts=dict(stats),differences=exceptions)
        print(mode,dict(stats),'differences',len(exceptions))
    write(HERE/'capture-compare.json',logs)
if __name__=='__main__':
    if os.getpriority(os.PRIO_PROCESS,0)<7:os.nice(7-os.getpriority(os.PRIO_PROCESS,0))
    rec=compare()
    if '--live' in sys.argv:compare_live(rec)

