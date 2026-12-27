"""Post-hoc test of depth writes for transparent cell guides, separate from acceptance.
Project segment endpoints from the exported GLB and retain the geometry order.
"""
from replay import *
from edge_aa import narrow_segments,segment_composite
SAMPLES=np.array([[3,7],[7,5],[1,3],[5,1]],float)/8

def render(lines,opaque):
    zmax=np.full(4,-np.inf);layers=np.zeros(4,int);skipped=[]
    for number,mask,depth in lines:
        lit=np.logical_and(mask,depth>=zmax-1e-10)
        for k in np.flatnonzero(np.logical_and(mask,~lit)):
            skipped.append(dict(line=number,sample=int(k),stored=float(zmax[k]),rejected=float(depth[k])))
        zmax[lit]=depth[lit]
        layers+=lit
    opacity=np.where(opaque,1.,1.-.3**layers)
    return float(255*opacity.mean()),layers.tolist(),skipped

def examine(row,turn,events):
    path=row['id'];fr=row['frames'][turn]
    W,H=fr['css'];w,h=fr['size'];assert (W,H)==(w,h)
    spec=dict(base=geometry(path),cfg=config(path))
    a,b,R,nr,eye,s=angles(spec,W,H,turn)
    b=b[nr:]
    start=project(b[:,:3],eye)*[s,-s]+[w/2,h/2]
    end=project(b[:,3:6],eye)*[s,-s]+[w/2,h/2]
    rectangles=narrow_segments(start,end)
    rgba=np.frombuffer(zlib.decompress(base64.b64decode(fr['rgba'])),np.uint8).reshape((-1,4))
    out=[]
    for ev in events:
        obj=ev['screenLines'];indices=[j for j,_ in obj['lines']]
        xy=SAMPLES+ev['xy'];layers=[];zvalues={}
        assert indices==sorted(indices)
        opaque=np.asarray(obj['opaque'],bool)
        assert obj==segment_composite(xy,rectangles,opaque)
        for number,mask in obj['lines']:
            # Along the screen-space line, reciprocal camera distance varies linearly.
            i=number-1;axis=end[i]-start[i]
            t=np.clip((xy-start[i])@axis/(axis@axis),0.,1.)
            first=b[i,2];last=b[i,5]
            if np.isinf(eye):depth=(1-t)*first+t*last
            else:depth=eye-1/((1-t)/(eye-first)+t/(eye-last))
            layers.append((number,np.asarray(mask,bool),depth))
            zvalues[str(number)]=[float(z) if ok else None for z,ok in zip(depth,mask)]
        actual=int(rgba[ev['index'],3]);assert actual==ev['actualAlpha']
        value,levels,dropped=render(layers,opaque)
        control=render(layers[::-1],opaque)[0]
        out.append(dict(id=path,turn=turn,sample=ev['index'],pixel=ev['xy'],observed=actual,
            opaque=obj['opaque'],z=zvalues,overlap=max(obj['depth'])>1,layers=levels,skipped=dropped,
            simpleAlpha=obj['alpha'],orderedAlpha=round(value,6),reversedAlpha=round(control,6)))
    return out

def run():
    raw=read(OUT/'raster.json')
    captures={row['id']:row for row in rows(OUT/'full','gpu')}
    checks=[]
    for example in raw['details']:
        group=[e for e in example['events']if e['touchesGuide']]
        if group:checks.extend(examine(captures[example['id']],example['frame'],group))
    summary=dict(probes=len(checks),overlaps=sum(r['overlap']for r in checks),rejectedSubsamples=sum(len(r['skipped']) for r in checks))
    summary['maxAbsoluteError']=max(abs(r['orderedAlpha']-r['observed'])for r in checks)
    for key in ('simpleAlpha','orderedAlpha','reversedAlpha'):
        summary[key+'WithinOne']=sum(abs(r[key]-r['observed'])<=1 for r in checks)
    assert summary['probes']==raw['stats']['guides']
    assert summary['simpleAlphaWithinOne']==raw['stats']['screenLinesWithinOne']
    print('transparent line diagnostic',summary)
    for r in checks:
        if r['overlap'] or abs(r['observed']-r['orderedAlpha'])>1:
            print(r['id'],r['turn'],r['pixel'],'alpha',r['observed'],r['simpleAlpha'],r['orderedAlpha'],r['reversedAlpha'])
    write(OUT/'line-depth.json',dict(summary=summary,details=checks))
if __name__=='__main__':run()
