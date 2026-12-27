"""Exploratory 4x coverage check. Retain the four boundary choices for shared edges.
Coordinates are clipped to the whole object's projected footprint (no scene clipping).
A 1/16 pixel fixed-point grid is a diagnostic assumption, not an acceptance rule.
"""
from functools import lru_cache
import numpy as np

@lru_cache(None)
def triangles(n,is_ball):
    x=np.arange(n)
    nx=(x+1)%n
    if is_ball:
        h=int(np.ceil(.625*n/2))*2
        rows=np.arange(h)[:,None]*n
        a,b,c,d=rows+nx,rows+x,rows+x+n,rows+nx+n
        first=np.stack([a,b,d],axis=-1)[1:]
        second=np.stack([b,c,d],axis=-1)[:-1]
        return np.concatenate([first,second]).reshape((-1,3))
    # Cylinder vertices are the lower ring followed by the upper ring.
    a,b,c,d=x+n,x,nx,nx+n
    cb=np.full(n,2*n)
    ct=cb+1
    return np.vstack([np.stack(v,axis=1) for v in ((a,b,d),(b,c,d),(c,b,cb),(a,d,ct))])

def prepare(positions,segments,is_ball):
    t=triangles(segments,is_ball)
    xy=np.rint(positions*[16,-16]).astype(np.int64)
    v=xy[t]
    # Front faces in the bottom-left-origin raster coordinate system.
    u=v[:,1]-v[:,0];w=v[:,2]-v[:,0]
    v=v[u[:,0]*w[:,1]>u[:,1]*w[:,0]]
    return v,v.min(axis=1),v.max(axis=1)

def coverage(points,mesh):
    """Resolve by the four possible tie rules at exact shared edges."""
    v,lo,hi=mesh
    p=np.rint(points*[16,-16]).astype(np.int64)
    mask=(lo<=p.max(axis=0)).all(axis=1)&(hi>=p.min(axis=0)).all(axis=1)
    v=v[mask]
    d=v[:,[1,2,0]]-v
    e=p[:,None,None,:]-v
    edges=e[:,:,:,1]*d[None,:,:,0]-e[:,:,:,0]*d[None,:,:,1]
    take=(d[:,:,1]<0)|((d[:,:,1]==0)&(d[:,:,0]<0))
    result=[]
    bottom_left=(d[:,:,1]<0)|((d[:,:,1]==0)&(d[:,:,0]>0))
    for include in (take,~take,bottom_left,~bottom_left):
        result.append(((edges>0)|((edges==0)&include[None,:,:])).all(axis=2).any(axis=1))
    return np.stack(result)

def narrow_segments(start,end):
    """Additional diagnostic for one-pixel transparent cell lines in screen space.
    Preserve projected endpoints and construct a unit-width strip per line.
    """
    strips=[]
    for k,(a,b) in enumerate(zip(start,end)):
        vector=b-a
        if np.linalg.norm(vector)<1e-9:continue
        excess=(vector[::-1]*[-.5,.5])/np.linalg.norm(vector)
        rect=np.stack([a+excess,b+excess,b-excess,a-excess])
        vertices=np.rint(rect*[16,-16]).astype(np.int64)
        faces=vertices[[[0,1,2],[0,2,3]]]
        strips.append((k+1,(faces,faces.min(1),faces.max(1))))
    return strips

def segment_composite(points,strips,opaque):
    layers=np.zeros(4,dtype=int)
    hits=[]
    for k,faces in strips:
        mask=coverage(points,faces)[2]
        if mask.any():
            hits.append([k,mask.astype(int).tolist()])
            layers+=mask
    resolved=np.where(opaque,1.,1.-.3**layers)
    return dict(lines=hits,opaque=opaque.astype(int).tolist(),depth=layers.tolist(),
                alpha=round(float(resolved.mean()*255),4))
