"""Replay geometric predictions from GLB bytes. Uses no browser and no product JS."""
from probe import *
import argparse,collections,sys,time
from pathlib import Path
CX=37*33
D={'gpu':'webgl-mesh','software':'raycast-zbuffer'}

def read(path): return json.loads(path.read_text())
def write(path,val):
    tmp=path.with_suffix(path.suffix+'.part')
    tmp.write_text(json.dumps(val,ensure_ascii=False,indent=1))
    tmp.replace(path)
def rows(folder,mode):
    p=folder/f'{mode}.jsonl'
    if not p.exists(): return []
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]

def billboard(path,a,b):
    # Negative control: keep every bond axis but force each group of parallel rods to
    # stay separated in screen space. No screenshots or app code are used to build it.
    alt=b.copy();cursor=0;sets=collections.Counter()
    for bond in MODELS[path].get('bonds',MODELS[path].get('links',[])):
        i,j=bond[0]-1,bond[1]-1
        n=bond[2] if bond[2] in (2,3) else 1
        assert np.max(np.abs((b[cursor,:3]-b[cursor,3:6])-(a[i,:3]-a[j,:3])))<1e-7
        if n>1:
            axis=a[j,:3]-a[i,:3]
            cross=np.cross(axis,[0.,0.,1.])
            if np.linalg.norm(cross)>1e-9:
                sets[n]+=1
                width=np.linalg.norm(b[cursor,:3]-a[i,:3])
                offsets=(cross/np.linalg.norm(cross))*np.linspace(-width,width,n)[:,None]
                alt[cursor:cursor+n,:3]=a[i,:3]+offsets
                alt[cursor:cursor+n,3:6]=a[j,:3]+offsets
        cursor+=n
    return alt,sets

def compare_billboard(path,xy,mask,pred,a,b,eye,scale,w,h):
    alt,sets=billboard(path,a,b)
    if not sets:return {}
    uv=(xy+.5-np.array([w*.5,h*.5]))/[scale,-scale]
    other=intersection(uv,eye,a,alt)
    hit=np.isfinite(other[:,:2].min(1))
    ix=np.flatnonzero(hit!=pred)
    data=dict(double=sets[2],triple=sets[3],divergent=len(ix),strict=0,rigidMatches=0)
    if not len(ix):return data
    # Accept a control sample only if both geometric predictions stay unchanged
    # at eight probes forming a circle of radius 1.25 source pixels.
    t=np.arange(8)*np.pi/4.
    around=uv[ix,None,:]+np.stack([np.cos(t),np.sin(t)],axis=1)*(1.25/scale)
    robust=np.ones(len(ix),bool)
    for rods,original in ((b,pred),(alt,hit)):
        distances=intersection(around.reshape((-1,2)),eye,a,rods)
        covered=np.isfinite(distances[:,:2].min(1)).reshape((-1,8))
        robust&=(covered==original[ix,None]).all(1)
    candidates=ix[robust]
    data.update(strict=len(candidates),rigidMatches=int((mask[candidates]==pred[candidates]).sum()),
                examples=[[int(xy[n,0]),int(xy[n,1]),int(pred[n]),int(hit[n]),int(mask[n])] for n in candidates[:2]])
    return data

def check_row(root,row,mode,source,extra=True):
    path=row['id']
    assert row['mode']==mode and source['geometry'][path]==rhash(glb_path(path).read_bytes())
    spec=dict(base=geometry(path),cfg=config(path))
    dx,dy,perspective=spec['cfg']
    assert row['drag']==[dx,dy] and dx*dy!=0
    assert len(row['frames'])==2 and len(spec['base'][0])==row['atoms'] and spec['base'][3]==row['rods']
    reports=[];masks=[];alpha_occupancy=[]
    for step,fr in enumerate(row['frames']):
        assert fr['pipeline']==D[mode] and fr['projection']==('perspective' if perspective else 'orthographic')
        W,H=fr['css'];w,h=fr['size']
        assert abs(row['degrees']-math.degrees(4*np.hypot(dx,dy)/max(min(W,H),300)))<.000001
        xy,samples,a,b,R,count,eye,s=predict(spec,mode,W,H,w,h,step)
        assert np.max(abs(R-np.asarray(fr['R'])))<1e-10 and abs(np.linalg.det(R)-1)<1e-10
        assert abs(fr['scale']-s)<1e-8
        assert ((fr['eye'] is None and np.isinf(eye)) or (fr['eye'] is not None and abs(fr['eye']-eye)<1e-8))
        n=len(xy)
        assert n==fr['n'] and n>=CX
        actual=uncompact(fr['actual'],n)
        rgba=np.frombuffer(zlib.decompress(base64.b64decode(fr['rgba'])),np.uint8).reshape((n,4))
        assert np.all((rgba[:,3]>=128)==actual)
        predicted=np.isfinite(samples[:,:2].min(1))
        assert np.all(predicted==uncompact(fr['expected'],n))
        ball=samples[:,0]<samples[:,1]
        rod=(samples[:,1]<samples[:,0])&(samples[:,3]<count)
        assert (int(predicted.sum()),int(ball.sum()),int(rod.sum()))==(fr['fg'],fr['sphere'],fr['rod'])
        assert fr['fg']==fr['sphere']+fr['rod']+fr['guides']
        mismatches=np.flatnonzero(actual!=predicted).tolist()
        assert mismatches==fr['edge_idx'] and len(mismatches)==fr['raw']
        if root.name!='pilot':assert [k[0] for k in fr['edge']]==mismatches
        far=0;hard128=0
        for i,x,y,expect,alpha,lo,hi,severe in fr['edge']:
            assert [x,y]==xy[i].tolist() and (alpha>=128)==actual[i] and bool(expect)==predicted[i]
            assert 0<=lo<=alpha<=hi<=255 and rgba[i,3]==alpha
            assert severe==int(hi==0 if expect else lo==255)
            far+=severe;hard128+=int(hi<128 if expect else lo>=128)
        assert far==fr['far']
        pick=fr['pick']
        point=(np.array(pick['point'])-fr['screen']-[W/2,H/2])/[s,-s]
        assert abs(point-np.asarray(pick['uv'])).max()<1e-5
        ps,qs=rays(point[None,:],eye,a,b[:count])
        assert ps.min()<qs.min() and int(ps.argmin())+1==pick['expected']
        assert int(np.isfinite(ps).sum())==pick['spheres'] and abs(pick['depth']-ps.min())<1e-5
        assert abs(project(a,eye)[pick['centre']-1]-point).max()<1e-5
        theta=np.arange(8)*np.pi/4.
        ring=point+(np.stack([np.cos(theta),np.sin(theta)],axis=1)*pick['margin']/s)
        p2,q2=rays(ring,eye,a,b[:count])
        assert ((p2.argmin(1)+1==pick['expected'])&(p2.min(1)<q2.min(1))).all()
        item=dict(farStrict128=hard128,rawPPM=round(fr['raw']*1e6/n,2),hasPng=False)
        if extra and step:
            item['control']=compare_billboard(path,xy,actual,predicted,a,b,eye,s*w/W,w,h)
        img=root/'selected'/f"{mode}-{path.rsplit('/',1)[1]}-{step}.png"
        if img.exists():
            assert rhash(img.read_bytes())==fr['png_sha256']
            original=np.asarray(Image.open(img).convert('RGBA'))
            aa=original[:,:,3]
            assert np.all(original[xy[:,1],xy[:,0]]==rgba)
            assert rhash(aa.tobytes())==fr['pixel_sha256']
            assert np.all((aa[xy[:,1],xy[:,0]]>=128)==actual)
            assert int((aa>=128).sum())==fr['occupied']
            alpha_occupancy.append(aa>=128);item['hasPng']=True
        reports.append(item);masks.append((predicted[:CX],actual[:CX]))
    x,y=masks
    delta=row['delta']
    assert int((x[0]!=y[0]).sum())==delta['gridMovedExpected']
    assert int((x[1]!=y[1]).sum())==delta['gridMovedActual']
    assert int(((x[0]!=y[0])&(x[0]==x[1])&(y[0]==y[1])).sum())==delta['gridMovedVerified']
    if len(alpha_occupancy)==2:assert int((alpha_occupancy[0]!=alpha_occupancy[1]).sum())==delta['changed']
    assert verdict(mode,row['frames'],delta)==row['issues']
    return dict(id=path,frames=reports)

def replay(folder,mode,partial=False,extra=True):
    source=read(OUT/'inputs.json')
    assert source['files']['app.js']==rhash((ROOT/'dist/app.js').read_bytes())
    assert source['scene']['build']=='228b2e9e54286732'
    source_ids=set(source['geometry'])
    observed=rows(folder,mode)
    assert len(observed)==len(set(r['id'] for r in observed))
    if not partial:assert source_ids==set(r['id'] for r in observed)
    results=[]
    for i,row in enumerate(observed):
        try:results.append(check_row(folder,row,mode,source,extra=extra))
        except Exception:print('replay error',mode,row['id'],flush=True);raise
        if (i+1)%64==0:print('verified',mode,i+1,flush=True)
    if not partial:
        write(folder/f'replayed-{mode}.json',dict(mode=mode,frames=2*len(results),checks=results))
    ctrl=[r['frames'][1].get('control',{}) for r in results]
    print(mode,len(results),'records','controls',sum(bool(c) for c in ctrl),
          'strict',sum(c.get('strict',0) for c in ctrl),'matched',sum(c.get('rigidMatches',0) for c in ctrl),flush=True)
    return results
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--mode',choices=list(D));p.add_argument('--partial',action='store_true');p.add_argument('--series',default='full')
    args=p.parse_args()
    assert args.series.isalnum()
    if os.getpriority(os.PRIO_PROCESS,0)<7:os.nice(7-os.getpriority(os.PRIO_PROCESS,0))
    for m in ([args.mode] if args.mode else ['software','gpu']):replay(OUT/args.series,m,args.partial)
