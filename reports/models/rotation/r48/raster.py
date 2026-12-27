"""Investigate every non-identical centre-sample mask bit.
Use exact primitive rays, dense area integration, and separately projected finite meshes.
None of these explanatory measurements changes the initial pass thresholds.
"""
from replay import *
from scipy.spatial import ConvexHull
from edge_aa import prepare,coverage,narrow_segments,segment_composite
from functools import lru_cache
import math

@lru_cache(None)
def sphere(n):
    lon=2*np.pi*np.arange(n)/n;lat=np.linspace(0,np.pi,2*math.ceil(.625*n/2)+1)
    u,v=np.meshgrid(lon,lat)
    xyz=np.stack((-np.cos(u)*np.sin(v),np.cos(v),np.sin(u)*np.sin(v)),axis=2)
    return xyz.reshape((-1,3)).astype('f4').astype('f8')
@lru_cache(None)
def cylinder(n):
    t=2*np.pi*np.arange(n)/n
    return np.vstack([np.c_[np.sin(t),np.full(n,z),np.cos(t)] for z in (-.5,.5)]).astype('f4').astype('f8')
def detail(value,lo,hi):return min(hi,max(lo,4*math.ceil(math.sqrt(20*value)/4)))
def budgets(a,b,nr,W,H):
    size=max(880,min(2160,min(W,H)))
    dist=np.linalg.norm(a[:,:3],axis=1)
    radius=(dist+a[:,3]).max()
    density=.46*size/radius
    n=detail((density*a[:,3]/(1-dist/(3.65*radius))).max(),20,96)
    m=detail(density*max(b[:nr,6],default=0)*1.35,12,48)
    return n,m

@lru_cache(None)
def rectangle(size):
    u=(np.arange(size)+.5)/size
    a,b=np.meshgrid(u,u)
    return np.stack((a.ravel(),b.ravel()),axis=1)

def explain(row,idx):
    key=row['id'];fr=row['frames'][idx]
    if not fr['edge']:return []
    W,H=fr['css'];w,h=fr['size'];assert [w,h]==[W,H]
    spec=dict(base=geometry(key),cfg=config(key))
    a,b,R,nr,eye,s=angles(spec,W,H,idx)
    n,m=budgets(a,b,nr,W,H)
    b[nr:,6]=.5/s
    doc,_=parse(key)
    nodes=doc['nodes']
    children=nodes[doc['scenes'][doc['scene']]['nodes'][0]]['children']
    centre=np.array([w/2,h/2]);scale=np.array([s,-s])
    polygons={};meshes={}
    strips=narrow_segments(project(b[nr:,:3],eye)*scale+centre,project(b[nr:,3:6],eye)*scale+centre)
    def hull(part):
        if part not in polygons:
            if part<len(a):
                points=sphere(n)*a[part,3]@R.T+a[part,:3]
            else:
                node=nodes[children[part]]
                points=(cylinder(m)*np.asarray(node['scale']))@Rotation.from_quat(node['rotation']).as_matrix().T@R.T
                points+=np.asarray(node['translation'])@R.T
            projected=project(points,eye)*scale+centre
            polygons[part]=ConvexHull(projected).equations
            is_ball=part<len(a)
            if not is_ball:
                projected=np.vstack((projected,project(b[part-len(a),:6].reshape((-1,3)),eye)*scale+centre))
            meshes[part]=prepare(projected,n if is_ball else m,is_ball)
        return polygons[part]
    diagnostics=[]
    pattern=np.array([[3,1],[7,3],[1,5],[5,7]],dtype=float)/8
    sample=np.vstack(([[.5,.5]],pattern,pattern*[1,-1]+[0,1],rectangle(16)))
    theta=np.arange(16)*np.pi/8
    offsets=np.stack((np.cos(theta),np.sin(theta)),axis=1)
    for j,x,y,foreground,alpha,a_min,a_max,severe in fr['edge']:
        coords=sample+[x,y]
        ss,cc=rays((coords-centre)/scale,eye,a,b)
        all_d=np.c_[ss,cc]
        ideal=np.isfinite(all_d.min(1))
        assert int(ideal[0])==foreground
        candidates=np.flatnonzero(np.isfinite(all_d).any(0))
        proxy=bool(np.any(candidates>=len(a)+nr))
        isolated=proxy and bool(np.all(candidates>=len(a)+nr))
        # Straight cell edges are an auxiliary, partially transparent line primitive.
        in_mesh=np.zeros(len(coords),bool)
        quantized=np.zeros((4,4),bool)
        for part in candidates:
            if part>=len(a)+nr:continue
            eq=hull(part)
            quantized|=coverage(coords[5:9],meshes[part])
            in_mesh|=((coords@eq[:,:2].T+eq[:,2])<=1e-8).all(axis=1)
        in_mesh|=np.isfinite(cc[:,nr:]).any(1)
        nearest=np.argmin(all_d,axis=1)
        kinds=collections.Counter('sphere' if k<len(a) else ('rod' if k<len(a)+nr else 'guide') for k in nearest[ideal])
        if foreground:part=int(nearest[0])
        elif len(candidates):part=int(candidates[0])
        else:part=-1
        component=max(kinds,key=kinds.get) if kinds else 'outside'
        area=float(ideal[9:].mean());mesh_area=float(in_mesh[9:].mean())
        actual=alpha>=128
        # A bound from independent model-space geometry: find the closest probe whose
        # analytic coverage changes. A 16×16 area sample is followed by radial probes.
        different=np.flatnonzero(ideal!=bool(foreground))
        distance=float(np.linalg.norm(sample[different]-.5,axis=1).min()) if len(different) else None
        if distance is None:
            for radius in (.62,.75,1.,1.25,1.5,2.,3.):
                st,ct=rays((coords[0]+offsets*radius-centre)/scale,eye,a,b)
                change=(np.isfinite(st.min(1))|np.isfinite(ct.min(1)))!=bool(foreground)
                if change.any():distance=radius;break
        d3=float(in_mesh[1:5].mean());flip=float(in_mesh[5:9].mean())
        guide_counts=np.isfinite(cc[5:9,nr:]).sum(1)
        guide_alpha=float((1-.3**guide_counts).mean()*255)
        diagnostics.append(dict(index=j,xy=[x,y],expect=foreground,actualAlpha=alpha,part=component,
          touchesGuide=proxy,guideOnly=isolated,guideCounts=guide_counts.tolist() if proxy else None,
          guideAlpha4x=round(guide_alpha,4) if proxy else None,
          screenLines=segment_composite(coords[5:9],strips,quantized[2]) if proxy else None,meshSegments=[n,m],idealArea=area,finiteMeshArea=mesh_area,meshCenter=int(in_mesh[0]),
          approx4x=[d3,flip],approxQuantized=quantized.mean(1).tolist(),nearestChange=None if distance is None else round(distance,5)))
    return diagnostics
def run(limit=0):
    items=[];stats=collections.Counter();kinds=collections.Counter();largest=0.;uncertain=[];exceptional=[]
    guide_hist=collections.Counter();remaining=[];unresolved_lines=[]
    group=rows(OUT/'full','gpu')
    if limit:group=group[:limit]
    for i,row in enumerate(group):
        for k,fr in enumerate(row['frames']):
            if not fr['raw']:continue
            details=explain(row,k)
            assert len(details)==fr['raw']
            items.append(dict(id=row['id'],frame=k,events=details))
            for d in details:
                stats['raw']+=1
                c=d['actualAlpha'];aa=d['approx4x'];match=c>=128
                kinds[d['part']]+=1
                stats['actualPartial']+=0<c<255
                stats['halfAlpha']+=c==128
                stats['guides']+=d['touchesGuide']
                stats['areaExplains']+=int((d['idealArea']>=.5)==match)
                stats['finiteAreaExplains']+=int((d['finiteMeshArea']>=.5)==match)
                stats['finiteCenterExplains']+=int(bool(d['meshCenter'])==match)
                stats['sample4xA']+=int((aa[0]>=.5)==match)
                stats['sample4xB']+=int((aa[1]>=.5)==match)
                stats['alpha4xA']+=int(abs(aa[0]*255-c)<=1)
                stats['alpha4xB']+=int(abs(aa[1]*255-c)<=1)
                if d['touchesGuide']:
                    delta=abs(d['screenLines']['alpha']-c)
                    stats['screenLinesWithinOne']+=int(delta<=1)
                    if delta>1:unresolved_lines.append([row['id'],k,d['index'],c,d['screenLines']['alpha']])
                if d['guideOnly']:
                    stats['isolatedGuide']+=1
                    guide_hist[str(c)]+=1
                    stats['isolatedGuide4x']+=int(abs(d['guideAlpha4x']-c)<=1)
                    stats['guideAlphaQuarters']+=int(min(abs(c-255*.7*q/4) for q in range(5))<=1)
                if not d['touchesGuide']:
                    stats['solid']+=1
                    stats['solidAlpha4xA']+=int(abs(aa[0]*255-c)<=1)
                    stats['solidAlpha4xB']+=int(abs(aa[1]*255-c)<=1)
                    quant=d['approxQuantized']
                    stats['solidQuantizedTopLeft']+=int(abs(quant[0]*255-c)<=1)
                    stats['solidQuantizedBottomRight']+=int(abs(quant[1]*255-c)<=1)
                    stats['solidQuantizedBottomLeft']+=int(abs(quant[2]*255-c)<=1)
                    stats['solidQuantizedTopRight']+=int(abs(quant[3]*255-c)<=1)
                    if abs(quant[2]*255-c)>1:remaining.append([row['id'],k,d['index']])
                    if abs(quant[0]*255-c)>1:
                        uncertain.append([row['id'],k,d['index']])
                distance=d['nearestChange']
                if distance is not None:largest=max(largest,distance)
                if distance is None or distance>1:exceptional.append([row['id'],k,d['index'],distance])
        if (i+1)%100==0:print('raster records',i+1,flush=True)
    log=dict(models=len(group),guideOnlyAlphaHistogram=dict(guide_hist),stats=dict(stats),dominantParts=dict(kinds),largestSampledDistance=largest,
             beyondOne=exceptional,remainingAlphaCases=uncertain,remainingBottomLeft=remaining,screenLineExceptions=unresolved_lines,details=items)
    print('raster',dict(stats),dict(kinds),'max probe',largest,'beyond',len(exceptional),'other alpha',len(uncertain),flush=True)
    if not limit:
        assert len(group)==438
        write(OUT/'raster.json',log)
    return log
if __name__=='__main__':
    if os.getpriority(os.PRIO_PROCESS,0)<7:os.nice(7-os.getpriority(os.PRIO_PROCESS,0))
    run(int(sys.argv[1]) if len(sys.argv)>1 else 0)
