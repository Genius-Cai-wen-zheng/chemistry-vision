"""Verify the post-run release bytes and assembled fixture, with a digest binding each exported artifact."""
from pathlib import Path
import argparse,base64,csv,gzip,json,io,hashlib,zipfile,collections
from pack_capture import read,dumps,sha,sha_bytes,checked,utc,NEW
GROUPS=['presentation','portable','inline-export','inline-gestures-auto','app-pen','app-fast','browser-modes','board','field-export']
SAMPLES=['独立演示测试.pptx','集成验证.pptx','V01.html','V02.html','V03.html','V05.html','iframe-test.html']
def inspect(root,sc,project):
    ref=root/'assembly/after.json.gz';b=gzip.decompress(ref.read_bytes())
    assert sha_bytes(b)==NEW
    m=json.loads(b);r=root/'runtime';d=r/'dist'
    result=dict(start=utc(),manifest=NEW,probe=sha(Path(__file__)))
    fixture=read(root/'replica.json')
    assert fixture['stamp']==read(r/'work/build/scene-version.json')
    result['stamp']=fixture['stamp'];result['application']={}
    stampfile=r/'work/build/scene-version.json'
    for k,a in [('dist/chemview.exe','windows-amd64'),('work/chemview','linux-amd64')]:
        n=sha(r/k);assert n==m['binaries'][a];result['application'][k]=n
    result['application']['work/build/scene-version.json']=sha(stampfile)
    for key,h in fixture['routeSha256'].items():
        assert h==sha(d/checked(key));result['application']['dist/'+key]=h
    files={};size=0
    for i,(key,h) in enumerate(m['files'].items(),1):
        path=d/checked(key)
        digest=sha(path);size+=path.stat().st_size
        assert digest==h,key
        files[key]=digest
        if i%4000==0:print('rehash',i,flush=True)
    result.update(entries=len(files),totalBytes=size,
        pairs=sha_bytes(''.join(v+'  '+k+'\n'for k,v in sorted(files.items())).encode()))
    pages=read(sc/'page-bytes.json')['pages'];result['sourcePages']=sha(sc/'page-bytes.json')
    for k,info in pages.items():
        assert info['matches']and files['pages/'+k+'.js']==info['js']
        assert info['decoded']==sha(d/'pages'/(k+'.webp'))
    result['localImages']=len(pages)
    expected=set(files)|{'pages/'+k+'.webp'for k in pages}|set(fixture['routeSha256'])|{'chemview.exe'}
    actual={p.relative_to(d).as_posix()for p in d.rglob('*')if p.is_file()}
    assert expected==actual,sorted(expected^actual)[:8]
    result['distFiles']=len(actual)
    src=set();probes={}
    for name in GROUPS+['step-references','printed-pages','launchers','scope-boundary','review-sources','step-pages']:
        doc=read(root/'raw'/(name+'.json'))
        src|={k for k in doc['input']if k.startswith('src/')}
        for f,g in doc['probeSha256'].items():
            assert f not in probes or probes[f]==g
            probes[f]=g
    result['inputs']={k:sha(project/k)for k in sorted(src)}
    result['probeSha256']=probes
    items={}
    for k in ['inline-export','presentation']:
        loc=root/'raw'/k
        for path in sorted(loc.iterdir()):
            if path.is_file():
                items[k+'/'+path.name]=dict(sha256=sha(path),bytes=path.stat().st_size)
    result['exports']=items
    with zipfile.ZipFile(root/'fixture.zip','x',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as z:
        for filename in SAMPLES:
            path=root/'raw/presentation'/filename
            z.write(path,filename)
    result['selection']={k:items['presentation/'+k]['sha256']for k in SAMPLES}
    result['end']=utc();result['zipSha256']=sha(root/'fixture.zip')
    dumps(root/'inputs.json',result)
    print('release',len(files),'local images',len(pages),'exports',len(items),'sample',len(SAMPLES))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['root','science','project']:p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    assert a.root.resolve().is_relative_to(Path('work/seewo-audit').resolve())
    inspect(a.root,a.science,a.project)
