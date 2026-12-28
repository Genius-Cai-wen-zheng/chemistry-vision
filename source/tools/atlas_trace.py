"""Check captured classroom gestures, GLB depth, ring normals and recorded pixels.
Uses the same test stack as native_pixels.py. No live browser or 3D renderer is
needed for a replay. Trimesh, SciPy and Embree read each object independently.

    python tools/atlas_trace.py --folder work/atlas-tour-quick
    python tools/atlas_trace.py --folder work/atlas-tour --movie output/GLB-Live.mp4
"""
from pathlib import Path
import argparse,json,hashlib,math,subprocess
import numpy as np
from PIL import Image
from scipy.spatial.transform import Rotation as Rotation3
from tools.native_pixels import Imported
from importlib.metadata import version

def sha(data):return hashlib.sha256(data).hexdigest()

def picture(frame):
    key=frame['key'].split('|')
    raw=np.asarray(list(map(float,key[2].split())))
    assert len(raw)==4 and abs(np.linalg.norm(raw)-1)<1.2e-6
    return key[0],key[1],Rotation3.from_quat(raw),float(key[3])

def follow(trace,action):
    """Recover rotations from trusted deltas, with both touch IDs for pinch."""
    lo,li=action['start'];hi,ei=action['end']
    records=trace['framesObserved']
    events=trace['touchEvents'][li:ei]
    key,kind,q,mag=picture(records[lo-1])
    spans=[];touch={};candidates=[(q,mag)]
    for e in events:
        assert e['trusted'] and e['target']=='CANVAS',e
        k=e['id'];pt=np.asarray((e['x'],e['y']))
        if e['kind']=='pointerdown':
            assert k not in touch and len(touch)<2
            touch[k]=pt
        elif e['kind']=='pointermove':
            assert k in touch
            old=touch[k]
            if len(touch)==1:
                dx,dy=(pt-old)*3.75/max(120,action['cssSize'])
                q=Rotation3.from_rotvec([dy,0,0])*Rotation3.from_rotvec([0,dx,0])*q
            else:
                v=next(p for j,p in touch.items() if j!=k)
                a,b=np.linalg.norm(old-v),np.linalg.norm(pt-v)
                assert min(a,b)>10
                mag=float(np.clip(mag*b/a,.55,3.8))
                spans.append([float(a),float(b)])
            touch[k]=pt
            candidates.append((q,mag))
        elif e['kind']=='pointerup':
            assert k in touch
            del touch[k]
        else:assert e['kind']=='click'
    assert not touch and len(candidates)>=action['steps'] and bool(spans)==action['pinch']
    assert hi-lo>=3
    observations=[];index=0
    for i,frame in enumerate(records[lo:hi]):
        name,mode,r,scale=picture(frame)
        assert (name,mode)==(key,kind)
        def error(id):
            angle=float((candidates[id][0].inv()*r).magnitude())
            zoom=abs(candidates[id][1]-scale)
            return angle,zoom
        if i==hi-lo-1:index=len(candidates)-1
        else:index=min(range(index,len(candidates)),key=lambda j:sum(error(j)))
        angle,zoom=error(index)
        observations.append([index,math.degrees(angle),zoom,frame['t']])
        assert angle<4.1e-6 and zoom<.00016,(action,key,observations[-1])
    return dict(id=key,mode=kind,inputs=len(events),updates=hi-lo,kind='pinch' if spans else 'rotate',
                maxDifferenceDeg=max(z[1]for z in observations),maxScaleDifference=max(z[2]for z in observations),
                byUpdate=observations)

def inspect(folder,target,movie):
    trace=json.loads((folder/'trace.json').read_bytes())
    assert trace['topic']=='atlas' and not trace['errors']
    table=json.loads(Path('work/measure-atlas/measurements.json').read_bytes())
    assert trace['csvSHA']==table['meta']['table']
    assert trace['input']==sha(Path('output/Measure-Review.html').read_bytes())
    obj={m['id']:m for m in table['rows']}
    archive={}
    data={'input':trace['input'],'script':sha(Path(__file__).read_bytes()),
          'foreignReader':{k:version(k) for k in ('trimesh','embreex','scipy','numpy','Pillow')},
          'checks':[],'gestures':[],'failures':[]}
    keys=['samples','hits','visible','rawOff','interiorOff','surfaceColors','offColor']
    counts=data['totals']={k:0 for k in keys}
    def save():target.write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n')
    for act in trace['gestures']:
        data['gestures'].append(follow(trace,act))
    print('gestures',len(data['gestures']),sum(g['updates']for g in data['gestures']))
    for snap in trace['checks']:
        asset=snap['id'];key=snap['label']
        png=folder/snap['canvas']
        assert sha(png.read_bytes())==snap['canvasSHA'] and sha((folder/snap['png']).read_bytes())==snap['pngSHA']
        pixels=np.asarray(Image.open(png).convert('RGBA'))
        assert sha(pixels.tobytes())==snap['digest']
        if asset not in archive:
            raw=(Path('dist/data/media')/obj[asset]['file']).read_bytes()
            assert sha(raw)==snap['glb']
            archive[asset]=Imported(raw)
        mesh=archive[asset]
        w,h=snap['size']
        q=list(map(float,snap['orientation'].split()))
        ref=dict(pose=q,scale=snap['zoom'],mode=snap['mode'],w=w,h=h,triangles=snap['triangles'])
        result=mesh.test(ref,pixels,step=4)
        assert result['hits']>40
        if result['interiorOff']or result['offColor']:data['failures'].append([key,result])
        for field in keys:counts[field]+=result[field]
        row=dict(id=asset,label=key,canvas=png.name,glb=snap['glb'],**result)
        data['checks'].append(row)
        if asset=='lab/mol/C6H6':
            # Fit the plane of all twelve actual sphere centers in the GLB.
            raw=(Path('dist/data/media')/obj[asset]['file']).read_bytes()
            gl=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')])
            points=np.asarray([e['translation'] for e in gl['nodes'][1:]if gl['meshes'][e['mesh']]['name'].startswith('sphere#')])
            assert points.shape==(12,3)
            v=Rotation3.from_quat(q).apply(Rotation3.from_quat(gl['nodes'][0]['rotation']).apply(points))
            _,_,basis=np.linalg.svd(v-v.mean(axis=0),full_matrices=False)
            normal=basis[-1,:]
            residual=float(np.abs((v-v.mean(axis=0))@normal).max())
            row.update(ringPlaneResidual=residual,sightAxisNormalDot=abs(float(normal[2])))
            assert residual<2e-8
            if key=='edge':assert abs(normal[2])<.006
            if key=='face':assert abs(normal[2])>.9999
        if key=='water':
            # Negative controls use a shifted alpha mask and the wrong colors.
            fault=mesh.test(ref,np.roll(pixels,21,axis=1),step=4)
            wrong=mesh.test(ref,pixels[:,:,[2,1,0,3]],step=4)
            assert fault['interiorOff']>30 and wrong['offColor']>30
            data['synthetic']={'shift21':fault['interiorOff'],'swapRedBlue':wrong['offColor']}
        save()
    assert len(data['checks'])==12 and len(data['gestures'])==8 and len(archive)==4
    print(counts)
    if movie:check_video(folder,movie,trace,data)
    save()
    assert not data['failures'],data['failures'][:1]
def check_video(folder,movie,trace,data):
    """Find an actual decoded recording frame close to each held checkpoint.

    Frames use the unmodified application region. Match only over the object
    and a four-pixel margin after reduction to 480x270. Do not average over
    the empty canvas, header, controls or caption strip.
    """
    enc=json.loads((folder/'checks.json').read_bytes())
    assert not trace['quick'] and enc['annotatedSHA']==sha(movie.read_bytes())
    assert enc['videoSHA']==trace['videoSHA']==sha((folder/trace['raw']).read_bytes())
    assert enc['checks']==trace['checks'] and enc['events']==trace['events']
    output=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','2','-i',str(movie),
            '-an','-fps_mode','passthrough','-vf','crop=1440:810:0:0,scale=480:270:flags=area,format=gray',
            '-f','rawvideo','pipe:1'])
    video=np.frombuffer(output,dtype=np.uint8).reshape(-1,270,480)
    assert len(video)==enc['frames']
    t=np.arange(len(video))/25+enc['omittedStartupSeconds']
    rows=data['recording']=[]
    data['movieSHA']=enc['annotatedSHA']
    lower=-1
    for item in trace['checks']:
        ref=Image.open(folder/item['png']).convert('L')
        assert ref.size==(1440,810)
        doc=np.asarray(ref.resize((480,270),Image.Resampling.BOX),dtype=float)
        geom=item['geometry']
        left,top,w,h=[round(geom[k]/3)for k in ['x','y','width','height']]
        xform=np.asarray(Image.open(folder/item['canvas']).convert('RGBA').getchannel('A').resize((w,h),Image.Resampling.BILINEAR))
        sel=(xform>100)
        include=np.zeros_like(sel)
        for dx in range(-4,5):
            for dy in range(-4,5):include|=np.roll(sel,(dx,dy),axis=(0,1))
        assert include.sum()>500
        # Browser events and the FFmpeg recorder have separate time origins.
        # Bound the search by the captured checkpoint, not the full movie.
        candidate=np.flatnonzero((t>=item['at']-1.15)&(t<=item['fixed']+1.15)&(np.arange(len(t))>lower))
        assert len(candidate)
        roi=video[candidate,top:top+h,left:left+w]
        p=doc[top:top+h,left:left+w]
        error=np.abs(roi[:,include]-p[include]).mean(axis=1)
        best=int(error.argmin())
        lower=int(candidate[best])
        bad=float(np.abs(roi[best,include]-np.roll(p,9,axis=1)[include]).mean())
        row=dict(index=lower,seconds=lower/25,rawAt=float(t[lower]),start=item['at'],end=item['fixed'],
                 label=item['label'],pixels=int(include.sum()),meanLumaDelta=float(error[best]),
                 worseShiftedBy27CSSpx=bad,bounds=[int(candidate[0]),int(candidate[-1])])
        rows.append(row)
        if row['meanLumaDelta']>=5 or bad<row['meanLumaDelta']+3:data['failures'].append(['motion',row])
    print('Recorded checkpoints',len(rows),'max pixel difference in object region',round(max(z['meanLumaDelta']for z in rows),3))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--folder',type=Path,default=Path('work/atlas-tour'))
    parser.add_argument('--out',type=Path)
    parser.add_argument('--movie',type=Path)
    opt=parser.parse_args()
    inspect(opt.folder,opt.out or opt.folder/'geometry.json',opt.movie)
