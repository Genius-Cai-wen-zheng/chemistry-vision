"""Check the public tour against the untouched recording. Uses NumPy and FFmpeg."""
import argparse,hashlib,json,subprocess
from pathlib import Path
import numpy as np

def sha(f):
    with f.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()

def pts(f):
    raw=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','packet=pts_time','-of','csv=p=0',str(f)])
    data=np.sort(np.array([float(v) for v in raw.split()]))
    assert len(data)>1 and np.max(np.abs(np.diff(data)-.04))<1e-4
    return data

def frames(f,first=0):
    # The top 810 rows are the application. Compare every corresponding frame,
    # excluding only the appended caption band. The first 800 rows are
    # subsampled for a compact luma check and skip the compression boundary.
    filters='crop=1440:800:0:0,scale=288:160:flags=area,format=gray'
    if first:filters='trim=start_frame=%d,'%first+filters
    data=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-threads','2',
          '-i',str(f),'-an','-fps_mode','passthrough','-vf',filters,
          '-f','rawvideo','pipe:1'])
    return np.frombuffer(data,dtype=np.uint8).reshape(-1,160,288)

if __name__=='__main__':
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--raw-dir',type=Path,default=Path('work/classroom-tour'))
    arg.add_argument('--movie',type=Path,default=Path('output/Classroom-tour.mp4'))
    arg.add_argument('--out',type=Path,default=Path('work/classroom-tour/replay.json'))
    args=arg.parse_args()
    trace=json.loads((args.raw_dir/'checks.json').read_bytes())
    original=args.raw_dir/trace['raw']
    assert sha(original)==trace['videoSHA'] and sha(args.movie)==trace['annotatedSHA']
    skip=round(trace['omittedStartupSeconds']*25)
    a,b=pts(original),pts(args.movie)
    assert len(b)==trace['frames']==len(a)-skip
    assert np.allclose(a[skip:]-trace['omittedStartupSeconds'],b,atol=1e-6)
    ref=frames(original,skip)
    final=frames(args.movie)
    assert ref.shape==final.shape and len(final)==len(b)
    diffs=[];spread=[];motion=[]
    for i,fr in enumerate(final):
        v=fr.astype(np.int16)
        diffs.append(float(np.abs(v-ref[i]).mean()))
        spread.append(float(v.std()))
        motion.append(0 if i==0 else int(np.count_nonzero(np.abs(v-final[i-1])>=12)))
    data=dict(source=sha(original),mp4=sha(args.movie),rawFrames=len(a),omitted=skip,frames=len(b),
              firstPTS=float(b[0]),lastPTS=float(b[-1]),stepSeconds=.04,comparison='Upper 1440x800, 288x160 luma, area resampling',
              meanAbs=float(np.mean(diffs)),maxMeanAbs=max(diffs),minFrameStd=min(spread),
              segments=[])
    cue=trace['playbackChapters']
    mesh=trace.get('topic')=='native'
    angles=trace.get('topic')=='angles'
    atlas=trace.get('topic')=='atlas'
    assert len(cue)==(7 if mesh or angles or atlas else 15)
    if atlas:
        assert len(trace['gestures'])==8
        assert all(g['end'][0]-g['start'][0]>=9 for g in trace['gestures'])
        assert all(t['trusted'] for t in trace['touchEvents'])
        assert not trace['errors'] and trace['requests']==['https://mesh-audit.invalid/']
        checks={c['label']:c for c in trace['checks']}
        assert abs(checks['edge']['normal'][2])<.006 and checks['face']['normal'][2]>.9999
        assert checks['methane']['digest']==checks['home']['digest']
        assert checks['mesh']['orientation']==checks['turned']['orientation']
        assert checks['mesh']['digest']!=checks['turned']['digest']
    if angles:
        assert [s['id']for s in trace['selections']]==['H2O','CH4','CO2']
        assert [v['view']for v in trace['measurements']]==['front','side','back']*3
    for i,(t,name,description) in enumerate(cue):
        end=cue[i+1][0] if i+1<len(cue) else b[-1]+.04
        sl=np.flatnonzero((b>=t)&(b<end))
        assert len(sl)>10
        data['segments'].append(dict(chapter=i+1,title=name,start=t,end=round(float(end),3),
            frames=len(sl),changes=sum(motion[j]>=35 for j in sl),
            changesInside=sum(motion[j]>=35 for j in sl if t+.45<b[j]<end-.45)))
    args.out.parent.mkdir(exist_ok=True,parents=True)
    args.out.write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n')
    assert data['minFrameStd']>10 and data['maxMeanAbs']<1.5
    moving=(1,2,4,5,6,7) if mesh else (1,2,3,4,5,7,8,9,10)
    if angles or atlas:moving=tuple(range(1,8))
    assert all(data['segments'][i-1]['changesInside']>=5 for i in moving)
    print('All',len(b),'timestamps matched, video content checked, no blank application frames')
