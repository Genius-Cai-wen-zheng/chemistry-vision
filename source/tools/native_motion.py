"""Cross-check the encoded rotations against independent rays through actual GLB triangles.

Targets the 438 single GLB assets only. Frame rate and dual clip timing are
separate checks in spinsqa.py. No application renderer, scene JSON, or browser
perspective is used here. See the report for limitations of the silhouette test.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
from importlib.metadata import version
import subprocess
import sys
import time
import platform
import numpy as np
import trimesh
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh

N=192
SIZE=192
MEDIA=Path('dist/data/media')
TABLE=Path('dist/data/library.json')

def sha(b):
    return hashlib.sha256(b).hexdigest()

def file_sha(f):
    return sha(f.read_bytes())

def metadata(raw):
    root=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')])
    nodes=root['nodes']
    assert set(nodes[0]['children'])==set(range(1,len(nodes)))
    assert 'translation' not in nodes[0] and 'scale' not in nodes[0]
    spheres=[node for node in nodes[1:] if root['meshes'][node['mesh']]['name'].startswith('sphere#')]
    assert all(n['scale'][0]==n['scale'][1]==n['scale'][2]>0 for n in spheres)
    # The normalized root quaternion preserves the distance to the target.
    radius=max(float(np.linalg.norm(n['translation']))+n['scale'][0] for n in spheres)
    return len(spheres),radius

def trace(raw,radius):
    scene=trimesh.load_scene(io.BytesIO(raw),file_type='glb',process=False)
    geo=scene.to_geometry()
    tree=rtcore_scene.EmbreeScene()
    holder=TriangleMesh(tree,np.ascontiguousarray(geo.vertices,dtype=np.float32),
                        np.ascontiguousarray(geo.faces,dtype=np.int32))
    # The movie is a 360-degree rigid turn about world Y in N equal
    # increments. Instead of animating the object, place the observer on
    # a circle about the GLB's origin, looking at the original GLB triangles.
    D=3.65*radius
    aperture=1.078*radius/(1-(radius/D)**2)**.5
    centers=(np.arange(SIZE,dtype=np.float32)+.5-SIZE/2)*(2*aperture/SIZE)
    x,y=np.meshgrid(centers,-centers)
    seen=np.empty((N,SIZE,SIZE),bool)
    angles=np.arange(N,dtype=np.float64)*(2*np.pi/N)
    for start in range(0,N,4):
        a=angles[start:start+4,None,None]
        sine,cosine=np.sin(a),np.cos(a)
        pos=np.empty((len(a),SIZE,SIZE,3),np.float32)
        ray=np.empty_like(pos)
        pos[:,:,:,0]=-D*sine
        pos[:,:,:,1]=0
        pos[:,:,:,2]=D*cosine
        ray[:,:,:,0]=x*cosine+D*sine
        ray[:,:,:,1]=y
        ray[:,:,:,2]=x*sine-D*cosine
        hits=tree.run(pos.reshape(-1,3),ray.reshape(-1,3))
        seen[start:start+len(a)]=(hits>=0).reshape(-1,SIZE,SIZE)
    return seen,len(geo.faces)

def decode(path):
    desc=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_streams',path]))
    assert len(desc['streams'])==1
    v=desc['streams'][0]
    assert (v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'],v['pix_fmt'])==(960,960,'24/1',str(N),'yuv420p')
    assert v.get('color_range')=='tv' and 960//SIZE==5
    # Read source Y, bypass RGB conversion. At 5:1, nearest-neighbor
    # selects exactly the central native pixel of each group, x=2,7,...,957.
    cmd=['ffmpeg','-nostdin','-v','error','-filter_threads','1','-threads','1','-i',path,
         '-vf',f'extractplanes=y,scale={SIZE}:{SIZE}:flags=neighbor','-pix_fmt','gray',
         '-fps_mode','passthrough','-an','-f','rawvideo','pipe:1']
    y=np.frombuffer(subprocess.check_output(cmd),dtype=np.uint8).reshape((N,SIZE,SIZE))
    assert 231<=np.median(y[:,0,0])<=238
    return y

def scores(mask,measured):
    # Compare each actual frame to *every* possible sampled orientation.
    # The set overlap is Dice similarity. Also record the margin to the
    # best match to account for near-symmetry or minor codec variation.
    a=mask.reshape(N,-1).astype(np.float32)
    b=measured.reshape(N,-1).astype(np.float32)
    ha=a.sum(axis=1);hb=b.sum(axis=1)
    match=b@a.T
    return (match*2)/(hb[:,None]+ha[None,:]),ha,hb

def stats(pairwise):
    matched=np.diag(pairwise)
    best=pairwise.max(axis=1)
    return dict(worst=int(matched.argmin()),min=float(matched.min()),mean=float(matched.mean()),
        bestOtherMargin=float((best-matched).max()),bestSelf=int((matched==best).sum()),
        backwardsMean=float(pairwise[np.arange(N),(-np.arange(N))%N].mean()))

def inspect(rec,debug,inject=False):
    name=MEDIA/rec['key']
    c=name.with_suffix('.glb')
    p=name.with_suffix('.mp4')
    raw=c.read_bytes()
    count,r=metadata(raw)
    t=time.monotonic()
    y=decode(p)
    a=time.monotonic()
    truth,triangles=trace(raw,r)
    b=time.monotonic()
    measured=y<228
    pairwise,hits,observed=scores(truth,measured)
    res=dict(id=rec['id'],glb=sha(raw),mp4=file_sha(p),radius=r,spheres=count,triangles=triangles,
             rayHits=int(hits.sum()),observed=int(observed.sum()),rays=N*SIZE*SIZE,**stats(pairwise))
    res['frameScores']=np.diag(pairwise).round(6).astype(float).round(6).tolist()
    res['bestFrames']=pairwise.argmax(axis=1).tolist()
    if debug:
        print('cost',np.round([a-t,b-a,time.monotonic()-b],3).tolist(),
              rec['id'],{k:round(v,5)for k,v in stats(pairwise).items()},flush=True)
    if inject:
        # For five benchmark molecules, actually corrupt the order of
        # decoded frames in memory. Preserve the GLB and the original MP4.
        orders=dict(reverse=(-np.arange(N))%N,frozen=np.zeros(N,np.int32),
                    offset15deg=(np.arange(N)+8)%N,jump=np.arange(N))
        orders['jump'][37]=96
        tests={}
        for key,perm in orders.items():
            # Axis 0 is the sequence of measured video frames. Reordering
            # it gives exactly the matrix for that reordered observation.
            tests[key]=stats(pairwise[perm])
        tests['mirrored']=stats(scores(truth,measured[:,:,::-1])[0])
        res['controls']=tests
        cmd=['ffmpeg','-nostdin','-v','error','-filter_threads','1','-threads','1','-i',p,
             '-vf','extractplanes=y','-frames:v','1','-pix_fmt','gray','-f','rawvideo','pipe:1']
        full=np.frombuffer(subprocess.check_output(cmd),dtype=np.uint8).reshape(960,960)
        assert np.array_equal(y[0],full[2::5,2::5]),p
        res['samplePositionsConfirmed']=True
    return res,pairwise

# These are engineering thresholds for sampled, H.264-compressed silhouettes.
# A score at a different rotation is allowed to tie the nominal view because
# several models are symmetric. Do not substitute these for chemical checks.
THRESHOLDS=dict(min=.85,mean=.90,bestOtherMargin=.005)
CONTROL_IDS=['lab/mol/'+s for s in ['H2O','NH3','CH4','CO2','C6H6']]
def passed(row):
    return (row['min']>=THRESHOLDS['min'] and row['mean']>=THRESHOLDS['mean']
            and row['bestOtherMargin']<=THRESHOLDS['bestOtherMargin'])

def validate(row):
    assert row['rays']==SIZE*SIZE*N and row['rayHits'] and row['observed']
    assert len(row['frameScores'])==len(row['bestFrames'])==N
    if row['id'] in CONTROL_IDS:
        assert row['samplePositionsConfirmed']
        # Reflections about a symmetry plane can be physically identical.
        # Only the four temporal corruption types are mandatory negatives.
        assert set(row['controls'])=={'reverse','frozen','offset15deg','jump','mirrored'}
        for k,t in row['controls'].items():
            if k!='mirrored':assert not passed(t),(row['id'],k,t)
    return passed(row)

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('ids',nargs='*')
    cli.add_argument('--out',type=Path,default=Path('work/native-motion'))
    cli.add_argument('--release',type=Path,help='Also bind both source files per ID to a verified release.')
    cli.add_argument('--debug',action='store_true')
    cli.add_argument('--resume',action='store_true',help='Only use same-script same-assets checkpoints.')
    a=cli.parse_args()
    a.out.mkdir(exist_ok=True,parents=True)
    records=[rec for rec in json.loads(TABLE.read_bytes())['assets'] if rec['kind'] in ['mol','solid']]
    assert len(records)==len({r['id']for r in records})==438
    if a.ids:
        records=[next(r for r in records if r['id']==k or r['id'].split('/')[-1]==k) for k in a.ids]
        assert len(records)==len(set(r['id'] for r in records))
    records.sort(key=lambda r:CONTROL_IDS.index(r['id']) if r['id'] in CONTROL_IDS else len(CONTROL_IDS))
    env=dict(program=file_sha(Path(__file__)),catalog=file_sha(TABLE),python=platform.python_version(),
             system=platform.system(),platform=platform.machine(),dependencies={p:version(p) for p in
             ['trimesh','embreex','numpy','scipy']},
             ffmpeg=subprocess.check_output(['ffmpeg','-version'],text=True).splitlines()[0],
             ffprobe=subprocess.check_output(['ffprobe','-version'],text=True).splitlines()[0],
             requested=[r['id'] for r in records],thresholds=THRESHOLDS,frames=N,
             shape=[SIZE,SIZE],sample='Y<228, native positions 2+5k, k=0..191')
    if a.release:
        m=a.release/'distribution.json'
        checks={k:d for d,k in (s.split('  ',1)for s in (a.release/'SHA256SUMS').read_text().splitlines())}
        env['release']=file_sha(m)
        assert checks['distribution.json']==env['release']
        allowed=json.loads(m.read_bytes())['files']
        assert env['catalog']==allowed['data/library.json']
    path=a.out/'observations.json'
    db=dict(environment=env,assets=[],failed=[],complete=False)
    if path.exists():
        assert a.resume,'Keep the first evidence or specify --resume.'
        db=json.loads(path.read_bytes())
        assert db['environment']==env
    else:assert not a.resume,'No observations to resume'
    def save():
        tmp=path.with_suffix('.partial')
        tmp.write_text(json.dumps(db,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
        tmp.replace(path)
    rows=db['assets']
    for idx,rec in enumerate(records):
        cached=idx<len(rows)
        if cached:
            row=rows[idx]
        else:
            row,_=inspect(rec,a.debug,rec['id'] in CONTROL_IDS)
            rows.append(row)
        assert row['id']==rec['id']
        for k in ('mp4','glb'):
            f=(MEDIA/rec['key']).with_suffix('.'+k)
            assert row[k]==file_sha(f)
            if a.release:assert row[k]==allowed['data/media/'+f.name]
        if not validate(row) and row['id'] not in db['failed']:
            db['failed'].append(row['id'])
            print('UNEXPECTED',row['id'],row['min'],row['mean'],row['bestOtherMargin'],flush=True)
        if not cached and (len(rows)%6==0 or len(rows)<=5 or len(rows)==len(records)):
            save()
            print('objects',len(rows),'min',round(min(r['min'] for r in rows),6),'max margin',
                  round(max(r['bestOtherMargin']for r in rows),6),'flagged',len(db['failed']),flush=True)
    assert len(rows)==len(records)
    tally=dict(objects=len(rows),frames=len(rows)*N,rays=sum(r['rays']for r in rows),
               hits=sum(r['rayHits']for r in rows),bestSelf=sum(r['bestSelf']for r in rows),
               minDice=min(r['min']for r in rows),minMeanDice=min(r['mean']for r in rows),
               largestMargin=max(r['bestOtherMargin']for r in rows),flagged=db['failed'],
               negativeControls=4*sum('controls'in r for r in rows))
    db['totals']=tally
    db['complete']=True
    save()
    print(tally,flush=True)
    assert not db['failed'],db['failed'][:18]

if __name__=='__main__':main()
