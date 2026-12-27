"""Check rigid-body and contact invariants in the calibrated GLB ball-and-stick scene.
These are geometric checks, separate from the observed browser frames.
"""
from replay import rows,write,read
from geom import *
from scipy.spatial.distance import pdist,cdist

def contact(path):
    a,b,Q,nr=geometry(path)
    m=MODELS[path];pts=a[:,:3]
    supplied=np.array([line[1:]for line in m['positions']],float)
    pos_error=float(abs(pdist(pts)-pdist(supplied)).max(initial=0.))
    spacing=cdist(pts,pts)-a[:,3,None]-a[None,:,3];np.fill_diagonal(spacing,np.inf)
    min_spacing=float(spacing.min())
    step=0;nearest=None;largest=0.
    kinds=[0,0,0]
    for link in m.get('bonds',m.get('links',[])):
        i,j=link[0]-1,link[1]-1;n=link[2] if link[2] in (2,3) else 1
        kinds[n-1]+=1
        g=b[step:step+n];step+=n
        assert len(g)==n
        shift=g[:,:3]-pts[i]
        axis=pts[j]-pts[i]
        parallel_error=abs((g[:,3:6]-g[:,:3])-axis).max()
        centering_error=abs(shift.mean(0)).max()
        perpendicular_error=abs(shift@axis).max()
        largest=max(largest,float(parallel_error),float(centering_error),float(perpendicular_error))
        assert np.all(np.linalg.norm(shift,axis=1)+g[:,6] < min(a[i,3],a[j,3]))
        if n>1:assert np.all(pdist(g[:,:3])>2*g[0,6])
        others=np.delete(a,[i,j],axis=0)
        if len(others):
            delta=others[:,None,:3]-g[:,:3]
            parameter=np.clip((delta@axis)/(axis@axis),0,1)
            distance=np.linalg.norm(delta-parameter[:,:,None]*axis,axis=2)
            clear=float((distance-others[:,3,None]-g[None,:,6]).min())
            nearest=clear if nearest is None else min(nearest,clear)
    assert pos_error<1e-8 and min_spacing>=-1e-8 and (nearest is None or nearest>=-1e-8) and largest<1e-8
    assert step<=nr
    return dict(id=path,atoms=len(a),ordinaryGroups=kinds,ordinaryRods=step,otherRods=nr-step,cellLines=len(b)-nr,
                maxCentreDistanceError=pos_error,maxBondResidual=largest,atomGap=min_spacing,thirdAtomClearance=nearest)

def run():
    source=read(OUT/'inputs.json')
    records=[]
    for path,digest in source['geometry'].items():
        assert hashlib.sha256(glb_path(path).read_bytes()).hexdigest()==digest
        records.append(contact(path))
    report=dict(checked=len(records),atoms=sum(r['atoms']for r in records),ordinaryRods=sum(r['ordinaryRods']for r in records),
            otherRods=sum(r['otherRods']for r in records),cellLines=sum(r['cellLines']for r in records),
            ordinaryGroups=np.sum([r['ordinaryGroups']for r in records],axis=0).tolist(),
            maxBondResidual=max(r['maxBondResidual']for r in records),
            maxCentreDistanceError=max(r['maxCentreDistanceError']for r in records),models=records)
    write(OUT/'shape-results.json',report)
    print({k:v for k,v in report.items()if k!='models'})
if __name__=='__main__':
    if os.getpriority(os.PRIO_PROCESS,0)<7:os.nice(7-os.getpriority(os.PRIO_PROCESS,0))
    run()
