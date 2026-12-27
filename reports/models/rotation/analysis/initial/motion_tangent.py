"""Test the signed index of the 36 originally ambiguous presentation frames.

Measure sphere limbs in the encoded 960px frame without a renderer, shaders,
a silhouette threshold or fitting an orientation. For each of the five discrete
candidate poses, integrate local outward luminance rise over the predicted
perspective conics. A hidden or white-on-white edge contributes little. This
test relies on these assets' light backgrounds, not on a specific atom color.
"""
from pathlib import Path
import sys,json,hashlib,argparse
from importlib.metadata import version
import numpy as np
from scipy.ndimage import map_coordinates
from scipy.spatial.transform import Rotation
from tools.motion_refine import read,sha,N,SIDE,steps

def spheres(file):
    data=file.read_bytes()
    scene=json.loads(data[20:20+int.from_bytes(data[12:16],'little')])
    ref=scene['nodes'][0]
    assert 'translation' not in ref and 'scale' not in ref
    atoms=[scene['nodes'][idx] for idx in ref['children']
           if scene['meshes'][scene['nodes'][idx]['mesh']]['name'].startswith('sphere#')]
    assert all(a['scale'][0]==a['scale'][1]==a['scale'][2] for a in atoms)
    center=Rotation.from_quat(ref['rotation']).apply([a['translation']for a in atoms])
    radii=np.array([a['scale'][0]for a in atoms])
    return center,radii

def conics(center,radii,frame,radius):
    D=radius*3.65
    focal=(SIDE/2)*np.sqrt(D**2-radius**2)/(1.078*radius)
    xyz=Rotation.from_rotvec([0,frame*2*np.pi/N,0]).apply(center)
    t=np.arange(720)*2*np.pi/720
    unit=np.array([np.cos(t),np.sin(t)])
    for (x,y,z),r in zip(xyz,radii,strict=True):
        # Tangent rays satisfy (a.d)^2 - (a.a - r^2)(d.d) = 0.
        # Completing the square gives an ellipse with center e and shape S.
        c=np.array([x,-y]);h=D-z;k=h*h-r*r
        e=focal*c*h/k
        S=(focal*r)**2/k*(np.eye(2)+np.outer(c,c)/k)
        axes=np.linalg.cholesky(S)
        vec=axes@unit
        point=e[:,None]+vec
        normal=np.linalg.inv(S)@vec
        normal/=np.linalg.norm(normal,axis=0)
        # Check the algebra on every sampled limb, independently of pixels.
        ray=np.vstack((point/focal,np.ones_like(t)))
        a=np.r_[c,h]
        miss=(a@ray)**2-(a@a-r*r)*np.sum(ray**2,axis=0)
        assert np.abs(miss).max()<D**2*1e-11
        yield point+SIDE/2-.5,normal

def edge(y,center,radii,i,radius):
    # Sample a symmetric pair 0.8px on each side along the outward normal.
    # Integrate with equal weight per sphere; no optimization over offsets.
    values=[]
    for xy,n in conics(center,radii,i,radius):
        coords=xy[:,None,:]+n[:,None,:]*np.array([-.8,.8])[None,:,None]
        assert coords.min()>=0 and coords.max()<=SIDE-1
        inside,outside=map_coordinates(y,coords[::-1],order=1,prefilter=False,output=np.float64)
        values.append(np.mean(outside-inside))
    return float(np.mean(values))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('trace',type=Path)
    p.add_argument('--out',type=Path,default=Path('work/native-motion/tangent.json'))
    o=p.parse_args()
    raw=json.loads(o.trace.read_bytes())
    cat=Path('dist/data/library.json')
    assert raw['complete'] and raw['environment']['catalog']==sha(cat)
    keys={q['id']:q['key']for q in json.loads(cat.read_bytes())['assets']}
    report=dict(source=sha(o.trace),code=sha(Path(__file__)),decoder=sha(Path('tools/motion_refine.py')),
                numpy=version('numpy'),scipy=version('scipy'),offsets=steps,frameBase=0,side=SIDE,assets=[])
    wins=[];margins=[]
    for a in raw['assets']:
        if a['bestSelf']==N:continue
        ids=[i for i,best in enumerate(a['bestFrames'])if i!=best]
        assert N-a['bestSelf']==len(ids)
        base=Path('dist/data/media')/keys[a['id']]
        movie=base.with_suffix('.mp4');glb=base.with_suffix('.glb')
        assert sha(movie)==a['mp4'] and sha(glb)==a['glb']
        y=read(movie,ids)
        centers,radii=spheres(glb)
        samples=[]
        for i in ids:
            scores=[edge(y[i],centers,radii,(i+q)%N,a['radius'])for q in steps]
            margin=scores[2]-max(scores[:2]+scores[3:])
            margins.append(margin)
            wins.append(margin>0)
            samples.append(dict(frame=i,signedContrast=[round(v,6) for v in scores],
                                margin=round(margin,6),winner=steps[int(np.argmax(scores))]))
        report['assets'].append(dict(id=a['id'],glb=a['glb'],mp4=a['mp4'],samples=samples))
        print(a['id'],sum(v['margin']>0 for v in samples),'of',len(ids),'minimum difference',min(v['margin']for v in samples),flush=True)
    assert len(wins)==raw['totals']['frames']-raw['totals']['bestSelf']
    report['summary']=dict(frames=len(wins),strictlyBest=sum(wins),minLead=round(min(margins),6))
    o.out.parent.mkdir(parents=True,exist_ok=True)
    o.out.write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
    print(report['summary'])
    return int(not all(wins))
if __name__=='__main__':
    sys.exit(main())
