"""Repeat all off-peak nominal rotations at native resolution, independent of the video renderer.

For each nominal frame whose score at a competing orientation was higher at
192px, test the native 960px video at that angle and offsets -2,-1,1,2.
Unlike native_motion, rotate the GLB vertices and hold the camera still.
Include the 25 possible 1-in-5 pixel sampling grids to show sensitivity.
The detailed results supplement, never replace, the original 192px records.
"""
import argparse,hashlib,io,json,platform,subprocess
from pathlib import Path
import numpy as np
import trimesh
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from importlib.metadata import version

N=192
SIDE=960
steps=(-2,-1,0,1,2)

def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()

def triangles(file, radius, indices):
    model=trimesh.load_scene(io.BytesIO(file.read_bytes()),file_type='glb',process=False).to_geometry()
    eye=radius*3.65
    aperture=radius*1.078/np.sqrt(1-1/3.65**2)
    p=(np.arange(SIDE,dtype=np.float64)+.5-SIDE/2)*2*aperture/SIDE
    x,y=np.meshgrid(p,-p)
    origins=np.zeros((SIDE*SIDE,3),np.float32)
    origins[:,2]=eye
    rays=np.column_stack((x.ravel(),y.ravel(),-origins[:,2])).astype(np.float32)
    def image(index):
        a=2*np.pi*index/N
        c,s=np.cos(a),np.sin(a)
        rotated=model.vertices@np.array([[c,0,-s],[0,1,0],[s,0,c]])
        geo=rtcore_scene.EmbreeScene()
        holder=TriangleMesh(geo,np.ascontiguousarray(rotated,dtype=np.float32),
                            np.ascontiguousarray(model.faces,dtype=np.int32))
        return (geo.run(origins,rays)>=0).reshape((SIDE,SIDE))
    return {i:image(i)for i in sorted(indices)}

def read(f,ids):
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-filter_threads','1','-threads','1','-i',f,'-vf',
         "select='"+'+'.join(f'eq(n,{i})' for i in ids)+"',extractplanes=y",'-pix_fmt','gray','-an',
         '-fps_mode','passthrough','-f','rawvideo','pipe:1']
    res=np.frombuffer(subprocess.check_output(cmd),np.uint8).reshape(len(ids),SIDE,SIDE)
    return dict(zip(ids,res,strict=True))

def compare(views,a,i,video):
    offsets=[(i+q)%N for q in steps]
    ref=a['bestFrames'][i]
    assert ref!=i and ref in offsets
    def hist(mat):
        return np.sum(mat.reshape(SIDE//5,5,SIDE//5,5),axis=(0,2),dtype=np.int32)
    expected=[views[f]for f in offsets]
    seen=video<228
    nums=np.stack([hist(m&seen)for m in expected])*2
    denom=np.stack([hist(m)+hist(seen)for m in expected])
    full=nums.sum((1,2))/denom.sum((1,2))
    grid=nums/denom
    center=grid[:,2,2]
    return dict(frame=i,angles=offsets,originalAlternative=ref,original=a['frameScores'][i],
        centered=round(float(center[2]),8),centerChange=round(float(center[2]-a['frameScores'][i]),8),
        full=[round(float(v),8)for v in full],nativeNominalMaximum=bool(full[2]>=full.max()),
        nativeGap=round(float(full.max()-full[2]),8),
        gridNominalMaxima=int(np.sum(grid[2]>=grid.max(0))),
        gridBeatsOriginalAlternative=int(np.sum(grid[2]>=grid[offsets.index(ref)])),
        centeredGap=round(float(center.max()-center[2]),8))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('trace',type=Path)
    p.add_argument('--out',type=Path,default=Path('work/native-motion/refined.json'))
    o=p.parse_args()
    log=json.loads(o.trace.read_bytes())
    cat=Path('dist/data/library.json')
    assert log['complete'] and log['environment']['catalog']==sha(cat)
    index={a['id']:a['key']for a in json.loads(cat.read_bytes())['assets']}
    out=dict(original=sha(o.trace),script=sha(Path(__file__)),python=platform.python_version(),
        versions={v:version(v)for v in ('trimesh','numpy','embreex')},ffmpeg=subprocess.check_output(
            ['ffmpeg','-version'],text=True).splitlines()[0],size=SIDE,offsets=steps,frameBase=0,assets=[])
    total=[]
    for a in log['assets']:
        if a['bestSelf']==N:continue
        k=a['id']
        f=Path('dist/data/media')/index[k]
        glb=f.with_suffix('.glb')
        mp4=f.with_suffix('.mp4')
        assert sha(mp4)==a['mp4'] and sha(glb)==a['glb']
        ids=[i for i,n in enumerate(a['bestFrames'])if n!=i]
        assert len(ids)==N-a['bestSelf']
        views=triangles(glb,a['radius'],{(i+t)%N for i in ids for t in steps})
        obs=read(mp4,ids)
        vals=[compare(views,a,i,obs[i])for i in ids]
        total+=vals
        report=dict(id=k,glb=a['glb'],mp4=a['mp4'],rays=len(views)*SIDE*SIDE,measurements=vals,
                    nominalAtNative=sum(q['nativeNominalMaximum']for q in vals))
        out['assets'].append(report)
        print(k,report['nominalAtNative'],'of',len(ids),'native nominal best or tied',flush=True)
    assert len(total)==log['totals']['frames']-log['totals']['bestSelf']
    out['summary']=dict(frames=len(total),nativeNominalMaxima=sum(q['nativeNominalMaximum']for q in total),
        rays=sum(a['rays']for a in out['assets']),largestNativeGap=max(q['nativeGap']for q in total),
        largestGridDeviation=max(abs(q['centerChange'])for q in total),
        gridDependent=sum(0<q['gridBeatsOriginalAlternative']<25 for q in total))
    o.out.parent.mkdir(exist_ok=True,parents=True)
    o.out.write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
    print(out['summary'])
if __name__=='__main__':
    main()
