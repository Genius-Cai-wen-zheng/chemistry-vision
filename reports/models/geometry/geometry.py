"""Independent geometry, GLB-decoding and ray tests. No app renderer code."""
import json,hashlib,struct,os
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
DATA=ROOT/'dist'/'data'
MODELS=json.loads((DATA/'models.json').read_text())
LIB={a['id']: a['key'] for a in json.loads((DATA/'library.json').read_text())['assets']}
def modelpath(name):
    return name if name.startswith('lab/') else ('lab/mol/' if 'lab/mol/'+name in LIB else 'lab/solid/')+name
def glb_path(name):
    return DATA/'media'/(LIB[modelpath(name)]+'.glb')
def parse(name):
    buf=glb_path(name).read_bytes()
    magic,ver,total,n,tag=struct.unpack_from('<5I',buf)
    assert magic==0x46546C67 and ver==2 and total==len(buf) and tag==0x4E4F534A and n%4==0
    gltf=json.loads(buf[20:20+n])
    size,tag=struct.unpack_from('<2I',buf,n+20)
    assert size+n+28==len(buf) and tag==0x004e4942 and gltf['buffers'][0]['byteLength']==size
    return gltf,buf[n+28:]
def accessor(g,buf,k):
    a=g['accessors'][k]; v=g['bufferViews'][a['bufferView']]
    assert v['buffer']==0 and 'byteStride' not in v
    dt={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
    shape={'SCALAR':1,'VEC3':3}[a['type']]
    n=shape*a['count']
    off=v.get('byteOffset',0)+a.get('byteOffset',0)
    assert a.get('byteOffset',0)+n*np.dtype(dt).itemsize<=v['byteLength']
    return np.frombuffer(buf,dt,n,off).reshape((-1,shape))
def geometry(name):
    g,_=parse(name); nodes=g['nodes']; root=nodes[g['scenes'][g['scene']]['nodes'][0]]
    R=Rotation.from_quat(root['rotation']).as_matrix()
    atoms=[]; rods=[]
    for i in root['children']:
        n=nodes[i]
        pt=np.array(n['translation'])
        rx,ry,rz=n['scale']
        if n['name'].startswith('segment '):
            axis=Rotation.from_quat(n['rotation']).as_matrix()[:,1]
            rods.append([*(pt-axis*ry*.5),*(pt+axis*ry*.5),rx])
        else:
            atoms.append([*pt,rx])
    return np.array(atoms),np.array(rods).reshape((-1,7)),R
def transform(a,b,R):
    step=lambda x:(x @ R.T)
    return np.c_[step(a[:,:3]),a[:,3]],np.c_[step(b[:,:3]),step(b[:,3:6]),b[:,6]]
def view(a,perspective=True):
    rad=max(np.linalg.norm(a[:,:3],axis=1)+a[:,3])
    eye=3.65*rad if perspective else np.inf
    extent=rad/np.sqrt(1-(rad/eye)**2)
    return eye,extent
def project(p,eye):
    return p[:,:2]/(1-p[:,2:3]/eye)
def rays(uv,eye,a,b):
    """Intersect rays launched from the camera, in ordering of distance along ray.
    For orthographic we start exactly 120 model units in front of the image plane.
    Finite cylinder hits obey both the infinite round shell and the cap slab.
    """
    p=np.c_[uv,np.zeros(len(uv))]
    if np.isinf(eye): origin=p+[0,0,120]
    else: origin=np.tile([0,0,eye],(len(p),1))
    direction=p-origin
    direction/=np.linalg.norm(direction,axis=1)[:,None]
    origin=origin[:,None,:]; direction=direction[:,None,:]
    dot=lambda x,y:np.sum(x*y,axis=-1)
    w=origin-a[:,:3]
    perp=w-dot(w,direction)[:,:,None]*direction
    delta=a[:,3]**2-dot(perp,perp)
    with np.errstate(invalid='ignore',divide='ignore'):
        spheres=np.where(delta>=0,-dot(w,direction)-np.sqrt(delta),np.inf)
        if not len(b): return spheres,np.empty((len(p),0))
        axis=b[:,3:6]-b[:,:3]
        length=np.linalg.norm(axis,axis=1)
        axis/=length[:,None]
        w=origin-b[:,:3]
        t=dot(direction,axis)
        q=dot(w,axis)
        d=direction-t[:,:,None]*axis
        h=w-q[:,:,None]*axis
        A=dot(d,d)
        B=dot(h,d)
        C=dot(h,h)-b[:,6]**2
        disc=B**2-A*C
        enter=(-B-np.sqrt(disc))/A
        leave=(-B+np.sqrt(disc))/A
        parallel=(A<1e-24)&(C<=0)
        enter=np.where(parallel,-np.inf,enter)
        leave=np.where(parallel,np.inf,leave)
        near_cap=-q/t
        far_cap=(length-q)/t
        parallel=(abs(t)<1e-14)&(q>=0)&(q<=length)
        near_cap=np.where(parallel,-np.inf,near_cap)
        far_cap=np.where(parallel,np.inf,far_cap)
        lo=np.maximum(enter,np.minimum(near_cap,far_cap))
        hi=np.minimum(leave,np.maximum(near_cap,far_cap))
        cylinders=np.where(lo<=hi,lo,np.inf)
    return spheres,cylinders
def dragmat(dx,dy,W,H):
    return Rotation.from_rotvec(np.array([dy,dx,0])*4/max(300,min(W,H))).as_matrix()
def search():
    results=[]
    names=['C60','C6H6','C2H4','C2H2','halogenS','dichloroetheneE','dichloroetheneZ','CH3CH2OH','C6H12','CH3COOH','styrene','acrylonitrile','CH4','sucrose','alanineS','C2H6','graphite','NaCl','ice-Ih']
    for name in names:
        atoms,rods,R=geometry(name)
        for dx,dy in [(0,0),(85,31),(46,-90),(-39,-92),(106,102),(140,-41),(65,120)]:
            W,H=847,470
            a,b=transform(atoms,rods,dragmat(dx,dy,W,H)@R)
            eye,extent=view(a)
            uv=project(a,eye)
            step=extent/(min(W,H)*.447)
            s,c=rays(uv,eye,a,b)
            i=np.arange(len(a))
            for k in np.flatnonzero((np.argmin(s,axis=1)==i)&(np.min(c,axis=1)<np.min(s,axis=1))):
                v=uv[k]
                disk=v+step*np.array([[x,y]for x in range(-5,6) for y in range(-5,6) if x*x+y*y<=25])
                p,q=rays(disk,eye,a,b)
                occ=(np.min(q,axis=1)<np.min(p,axis=1))&(np.argmin(p,axis=1)==k)
                results.append([int(occ.sum()),name,dx,dy,k+1,np.argmin(c[k])+1,(v/step).round(2).tolist()])
    for row in sorted(results,reverse=True)[:30]:print(*row)
if __name__=='__main__': search()
