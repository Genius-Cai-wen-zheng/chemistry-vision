"""Additional depth diagnostics on frames that retain their original colour samples.
Choose probes using only GLB geometry and material colour. Inspect image bytes afterwards.
"""
from probe import *
from functools import lru_cache
import json

@lru_cache(None)
def pigment(path):
    g,_=parse(path)
    root=g['nodes'][g['scenes'][g['scene']]['nodes'][0]]
    cols=[]
    for child in root['children']:
        node=g['nodes'][child]
        if node['name'].startswith('segment '):break
        prim=g['meshes'][node['mesh']]['primitives'][0]
        code=g['materials'][prim['material']]['name']
        assert code.startswith('#') and len(code)==7
        cols.append([int(code[i:i+2],16)for i in (1,3,5)])
    return np.array(cols,dtype=int)
def overlaps(path,a,b,eye,scale,w,h):
    cols=pigment(path)
    # A 3×3 set in the lower-right quadrant avoids the upper-left specular highlight.
    # Only strongly chromatic foregrounds with a different rear colour are diagnostic.
    positions=project(a,eye)*[scale,-scale]+[w*.5,h*.5]
    radii=a[:,3]*scale/(1-a[:,2]/eye)
    options=np.array([[u,v]for u in (0,.24,.48)for v in (0,.24,.48)])
    pixels=(positions[:,None,:]+radii[:,None,None]*options).astype(int)
    mask=np.ptp(cols,axis=1)>=100
    if not np.any(mask):return []
    pixels=pixels[mask].reshape((-1,2))
    intended=np.flatnonzero(mask).repeat(len(options))
    uv=(pixels+.5-[w/2,h/2])/[scale,-scale]
    p,q=rays(uv,eye,a,b)
    eligible=(p.argmin(1)==intended)&(np.isfinite(p).sum(1)>1)&(p.min(1)<q.min(1))
    chosen=[];used=set()
    for i in np.flatnonzero(eligible):
        near,far=p[i].argsort()[:2]
        if near in used:continue
        pairs=[(x,y)for x in range(3)for y in range(3) if cols[near,x]-cols[near,y]>=100 and cols[far,x]-cols[far,y]<=12]
        if not pairs:continue
        hi,lo=max(pairs,key=lambda ab:cols[near,ab[0]]-cols[near,ab[1]]+cols[far,ab[1]]-cols[far,ab[0]])
        # The two bodies must retain their depth order along eight neighbouring rays.
        t=np.arange(8)*np.pi/4
        area=uv[i]+np.stack((np.cos(t),np.sin(t)),axis=1)*(1.1/scale)
        pp,qq=rays(area,eye,a,b)
        if not np.all((pp.argmin(1)==near)&(pp.min(1)<qq.min(1))&np.isfinite(pp[:,far])):continue
        chosen.append(dict(xy=pixels[i].tolist(),front=int(near+1),rear=int(far+1),channels=[hi,lo],
                           materialFront=int(cols[near,hi]-cols[near,lo]),materialRear=int(cols[far,hi]-cols[far,lo])))
        used.add(near)
    return chosen

def observe(path,a,b,nr,eye,scale,w,h,png):
    c=overlaps(path,a,b,eye,scale,w,h)
    if c:
        pix=np.asarray(Image.open(BytesIO(png)).convert('RGBA'))
        for item in c:
            x,y=item['xy'];hi,lo=item['channels']
            rgba=item['rgba']=pix[y,x].tolist()
            gap=rgba[hi]-rgba[lo];item['contrast']=gap
            item['clear']=rgba[3]>=250 and gap>=20
    return c

def summarize(mode):
    data=[];tested=0;cases=0;confirmed=0;exceptions=[]
    folder=OUT/'full'
    for row in map(json.loads,(folder/f'{mode}.jsonl').read_text().splitlines()):
        path=row['id'];name=path.split('/')[-1]
        for t,fr in enumerate(row['frames']):
            file=folder/'selected'/f'{mode}-{name}-{t}.png'
            if 'colour'not in fr and not file.exists():continue
            tested+=1
            w,h=fr['size'];W,H=fr['css']
            spec=dict(base=geometry(path),cfg=config(path))
            a,b,R,nr,eye,s=angles(spec,W,H,t)
            s*=w/W
            b[nr:,6]=max(.0025,.56/s) if mode=='software' else .5/s
            if file.exists():
                buf=file.read_bytes()
                assert rhash(buf)==fr['png_sha256']
                probes=observe(path,a,b,nr,eye,s,w,h,buf)
                if 'colour'in fr:assert probes==fr['colour']
            else:
                planned=overlaps(path,a,b,eye,s,w,h)
                probes=fr['colour']
                assert len(planned)==len(probes)
                for p,v in zip(planned,probes):
                    assert all(v[k]==p[k] for k in p)
                    hi,lo=v['channels']
                    assert v['contrast']==v['rgba'][hi]-v['rgba'][lo]
                    assert v['clear']==(v['contrast']>=20 and v['rgba'][3]>=250)
            if probes:
                cases+=len(probes)
                confirmed+=sum(i['clear']for i in probes)
                for item in probes:
                    if not item['clear']:exceptions.append([path,t,item['xy'],item['contrast']])
                data.append(dict(id=path,step=t,probes=probes))
    return dict(testedFrames=tested,models=len(set(r['id'] for r in data)),probes=cases,clear=confirmed,
                exceptions=exceptions,evidence=data)

if __name__=='__main__':
    if os.getpriority(os.PRIO_PROCESS,0)<7:os.nice(7-os.getpriority(os.PRIO_PROCESS,0))
    result={mode:summarize(mode)for mode in ('software','gpu')}
    for mode in result:print(mode,{k:v for k,v in result[mode].items()if k!='evidence'})
    (OUT/'colour-depth.json').write_text(json.dumps(result,indent=1))
