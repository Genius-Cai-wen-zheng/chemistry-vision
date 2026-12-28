"""Independent extra file checks beyond media.py. Decode images, nested Office media and delivery-side streams."""
from pathlib import Path
import json,gzip,os,sys,zipfile,struct,hashlib,io,argparse,collections,base64,re,tempfile,xml.etree.ElementTree as ET
import PIL
from PIL import Image,features
from fixture import read,save,sha,digest,utc,STAMP
sys.path.insert(0,str(Path.cwd()/'acceptance'))
from movie_stream import moviecheck
def bitmap(b,fmt):
    with Image.open(io.BytesIO(b))as im:
        im.load();assert im.format==fmt and min(im.size)>0
        q=dict(size=im.size,mode=im.mode)
        if 'A'in im.mode:
            a=im.getchannel('A').getextrema();q['alpha']=a
        extremes=im.convert('RGB').getextrema()
        q['maxRange']=max(t-s for s,t in extremes)
        return q
def glb(data):
    magic,ver,n=struct.unpack_from('<4sII',data)
    assert magic==b'glTF' and ver==2 and n==len(data)
    length,key=struct.unpack_from('<I4s',data,12)
    assert key==b'JSON' and length%4==0 and length+28<=n
    doc=json.loads(data[20:20+length])
    nbin,bkey=struct.unpack_from('<I4s',data,20+length)
    assert bkey==b'BIN\0' and nbin+length+28==n and nbin%4==0
    assert doc['asset']['version']=='2.0'and doc['meshes']
    assert doc['scenes'][doc.get('scene',0)]['nodes']
    for view in doc['bufferViews']:
        assert view['buffer']==0 and 0<=view.get('byteOffset',0) and 0<view['byteLength']<=nbin-view.get('byteOffset',0)
    return dict(nodes=len(doc['nodes']),meshes=len(doc['meshes']),binBytes=nbin)
def run(d):
    assert d.is_relative_to(Path('work/seewo-audit').resolve())
    control=d/'control';target=control/'media-extra.json'
    assert not target.exists()
    run=d/'runtime';dist=run/'dist';app=run/'output'
    fixture=read(control/'fixture.json')
    src=gzip.open(control/'distribution.json.gz').read();assert digest(src)==fixture['distribution']
    manifest=json.loads(src)['files'];extras=[];errors=[];packages={};notable=[]
    q=dict(started=utc(),version=STAMP,manifest=digest(src),pillow=PIL.__version__,webp=features.version('webp'),
           probe=sha(Path(__file__)),movie_stream=sha(Path('acceptance/movie_stream.py')),files=extras,errors=errors,packages=packages,flat=notable)
    glbs=collections.defaultdict(list)
    for k,h in sorted(manifest.items()):
        if k.endswith('.glb'):glbs[h].append(k)
    def add(k,role,b,check,ref=None,**kw):
        r=dict(id=k,role=role,sha256=digest(b),bytes=len(b),**kw)
        try:
            if ref is not None:assert r['sha256']==ref,'与清单不符'
            r.update(check(b))
            if 'maxRange'in r and r['maxRange']<16:notable.append(k)
            if 'alpha'in r and r['alpha'][-1]==0:notable.append(k)
            r['ok']=True
        except Exception as ex:
            r.update(ok=False,error=str(ex).replace(str(Path.cwd()),'.')[:280],kind=type(ex).__name__);errors.append(k)
        extras.append(r)
        if len(extras)%400==0:print(utc(),len(extras),len(errors),'flat',len(notable),flush=True)
        return r
    for k,h in sorted(manifest.items()):
        if k.startswith('data/media/'):continue
        f=dist/k
        if k.endswith('.webp'):
            add(k,'preview' if k.startswith('previews/') else 'cover',f.read_bytes(),lambda b:bitmap(b,'WEBP'),h)
        if m:=re.fullmatch(r'pages/(\d+)/(\d+)\.js',k):
            text=f.read_text();assert sha(f)==h
            key,url=json.loads('['+text.removeprefix('window.chemPage(').removesuffix(');')+']')
            assert key=='/'.join(m.groups())and url.startswith('data:image/webp;base64,')
            body=base64.b64decode(url.split(',',1)[1],validate=True)
            add(k,'page-payload',body,lambda b:bitmap(b,'WEBP'),sha(f.with_suffix('.webp')),wrapper=h)
    def check_glb(b):
        match=glbs.get(digest(b));assert match,'非发行 GLB'
        return dict(references=match,**glb(b))
    def svg(b):
        elem=ET.fromstring(b);assert elem.tag.endswith('svg')
        return {'viewBox':elem.get('viewBox'),'children':len(elem)}
    def deck(title,b):
        with zipfile.ZipFile(io.BytesIO(b))as p:
            assert p.testzip()is None
            history=[]
            for n in sorted(p.namelist()):
                if not n.startswith('ppt/media/'):continue
                data=p.read(n);proof=title+'!'+n;history.append(n)
                if n.endswith('.png'):add(proof,'ppt-png',data,lambda v:bitmap(v,'PNG'))
                elif n.endswith('.svg'):add(proof,'ppt-svg',data,svg)
                elif n.endswith('.glb'):add(proof,'ppt-glb',data,check_glb)
                else:errors.append(proof+' 未知格式')
            return history
    power=app/'Polarity-3D.pptx'
    assert fixture['standalone'][power.name]==sha(power)
    packages[power.name]=dict(sha256=sha(power),parts=deck(power.name,power.read_bytes()))
    movies=read(d/'raw/lesson-files.json');movie=next(c['actual'] for c in movies['cases'] if c['id']=='examples/甲烷旋转.mp4')
    with tempfile.TemporaryDirectory(dir=d,prefix='sidecar-')as tmp:
        def movie_analyze(b):
            p=Path(tmp)/'lesson.mp4';p.write_bytes(b)
            meta=moviecheck(p,True);assert meta['sha256']==movie['reference']
            return meta
        for root,key in [(dist,'examples/powerpoint.zip'),(app,'Polarity-PowerPoint.zip'),(app,'ChemistryVision-Classroom.zip'),(app,'ChemistryVision-3D.zip')]:
            p=root/key;h=sha(p)
            assert h==(manifest[key]if root==dist else fixture['standalone'][key])
            r=packages[key]=dict(sha256=h,embedded={})
            with zipfile.ZipFile(p)as z:
                assert z.testzip() is None
                r['entries']=len(z.namelist())
                r['glbSHA']=digests=[]
                for n in sorted(z.namelist()):
                    sub=key+'!'+n
                    if n.endswith('.glb'):digests.append(add(sub,'bundle-glb',z.read(n),check_glb)['sha256'])
                    elif n.endswith('.pptx'):
                        b=z.read(n);a=r['embedded'][n]=dict(sha256=digest(b),parts=deck(sub,b))
                        assert a['sha256']==sha(power)
                    elif n.endswith('.mp4'):add(sub,'bundle-mp4',z.read(n),movie_analyze,movie['reference'])
                    elif n.endswith(('.html','.docx','.pdf')):r['embedded'][n]={'sha256':digest(z.read(n))}
                if digests:assert collections.Counter(digests)==collections.Counter(h for h,items in glbs.items() for _ in items)
    counter=collections.Counter(r['role']for r in extras);q.update(finished=utc(),counts=counter)
    save(target,q)
    print('extra files',counter,'errors',errors[:8],'flat',notable[:10])
    assert not errors and counter['cover']==5 and counter['preview']==4874 and counter['page-payload']==778
    assert all(counter[k]==n for k,n in {'ppt-png':48,'ppt-svg':12,'ppt-glb':28,'bundle-glb':876,'bundle-mp4':3}.items())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);run(p.parse_args().root.resolve())
