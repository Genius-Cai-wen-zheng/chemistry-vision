"""Independent subpixel diagnostics for the GLB inspector's recorded silhouette exceptions.
Reproject all GLB triangles in double precision at exact and rounded poses.
Do not rewrite the raw intersections or change any earlier test criterion.
Requires the Python dependencies of native_pixels.py and a matching built dist.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation
import trimesh

def read(p):
    return json.loads(p.read_bytes())

def coverage(scene,frame,x,y,rounded):
    # The GLB's origin is independent of the 3D inspector's fit-to-bounds.
    geom=scene.to_geometry()
    v=np.array(geom.vertices,dtype=np.float64)
    bounds=np.column_stack([v.min(axis=0),v.max(axis=0)])
    v-=bounds.mean(axis=1)
    radius=np.linalg.norm(v,axis=1).max()
    exact=Rotation.from_euler('y',0 if frame['mode']=='grid' else np.pi/8)
    assert np.allclose(exact.as_quat(),frame['pose'],atol=5.1e-7,rtol=0)
    pose=Rotation.from_quat(frame['pose']) if rounded else exact
    u=pose.apply(v)
    w,h=frame['w'],frame['h']
    f=min(w,h)*.426*4.6*frame['scale']
    pts=u[:,:2]*np.array([f,-f])/(4.6*radius-u[:,2,None])+np.array([w/2,h/2])
    center=np.array([x+.5,y+.5])
    t=pts[geom.faces]
    # Only triangles intersecting a 1-pixel box around the sample can
    # explain a discrepancy. Back- and front-facing faces are both considered.
    mask=np.all((t.min(axis=1)<=center+1)&(t.max(axis=1)>=center-1),axis=1)
    t=t[mask]
    assert len(t)
    d=np.roll(t,-1,axis=1)-t
    ne=np.sum(d*d,axis=2)
    assert np.all(ne>0)
    e=center[None,None,:]-t
    signed=(d[:,:,0]*e[:,:,1]-d[:,:,1]*e[:,:,0])/np.sqrt(ne)
    hit=np.all(signed>=0,axis=1)|np.all(signed<=0,axis=1)
    f=np.clip(np.sum(d*e,axis=2)/ne,0,1)
    sep=np.linalg.norm(e-d*f[:,:,None],axis=2).min(axis=1)
    # When outside, distance to union is the closest surface. When inside,
    # record the deepest covering triangle's edge margin, not a whole-mesh SDF.
    margin=np.where(hit,sep,-sep)
    return dict(inside=bool(np.any(hit)),signedTriangleMarginPx=float(margin.max()),
                triangle=int(np.flatnonzero(mask)[margin.argmax()]),testedFaces=len(t),
                insideFaces=int(hit.sum()))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--in',dest='source',type=Path,default=Path('work/native-round/chromium'))
    p.add_argument('--out',type=Path,default=Path('work/native-edges.json'))
    p.add_argument('--partial',action='store_true')
    a=p.parse_args()
    d=read(a.source/'result.json')
    r=read(a.source/'rays.json')
    assert d['stamp']==r['stamp']
    lib=Path('dist/data/library.json')
    assert hashlib.sha256(lib.read_bytes()).hexdigest()==d['stamp']['library']
    stock={x['id']:lib.parent/'media'/(x['key']+'.glb') for x in read(lib)['assets']}
    notes=[]
    for i,row in enumerate(r['measurements']):
        for mode in ['grid','solid']:
            if not row[mode]['rawOff']:continue
            assert len(row[mode]['example'])==row[mode]['rawOff']
            t=d['entries'][i]
            assert t['sha256']==row['sha256'] and t['id']==row['id']
            b=stock[t['id']].read_bytes()
            assert hashlib.sha256(b).hexdigest()==t['sha256']
            glb=trimesh.load_scene(io.BytesIO(b),file_type='glb',process=False)
            frame=t[mode]
            pixels=(a.source/frame['file']).read_bytes()
            assert hashlib.sha256(pixels).hexdigest()==frame['sha256']
            alpha=np.array(Image.open(io.BytesIO(pixels)).convert('RGBA'))[:,:,3]
            for x,y,emp in row[mode]['example']:
                neighborhood=alpha[y-1:y+2,x-1:x+2]
                actual=bool(alpha[y,x])
                assert actual!=emp
                precise=coverage(glb,frame,x,y,False)
                rounded=coverage(glb,frame,x,y,True)
                notes.append(dict(id=t['id'],image=frame['file'],sha256=frame['sha256'],
                    sample=[x,y],embree=emp,canvas=actual,alpha3x3=neighborhood.tolist(),
                    precise=precise,rounded=rounded))
    data=dict(summary=r['totals'],partial=a.partial,stamp=r['stamp'],samples=notes)
    a.out.parent.mkdir(exist_ok=True,parents=True)
    a.out.write_text(json.dumps(data,indent=1)+'\n')
    print(len(notes),'raw exceptions',[(v['id'],v['precise']['signedTriangleMarginPx'],v['rounded']['signedTriangleMarginPx']) for v in notes][:10])
    assert len(notes)==r['totals']['rawOff']
    assert all(np.min(v['alpha3x3'])==0 and np.max(v['alpha3x3'])!=0 and
        abs(v['precise']['signedTriangleMarginPx'])<.01 for v in notes)
    if not a.partial:assert len(r['measurements'])==438

if __name__=='__main__':main()
