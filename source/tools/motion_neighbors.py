"""Hold-out check: cover the rest of each movie implicated by native_motion.

Fixed offsets and unsigned conic edge rule from motion_tangent, including
fully or partly occluded views. Report ties and failures even on hold-out data.
"""
from pathlib import Path
import argparse,sys,json,subprocess
import numpy as np
from tools.motion_tangent import edge,spheres,N,steps,sha
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('trace',type=Path)
    ap.add_argument('--out',type=Path,default=Path('work/native-motion/neighbors.json'))
    args=ap.parse_args()
    log=json.loads(args.trace.read_bytes())
    cat=Path('dist/data/library.json')
    assert log['complete'] and log['environment']['catalog']==sha(cat)
    index={a['id']:a['key']for a in json.loads(cat.read_bytes())['assets']}
    report=dict(source=sha(args.trace),scripts={name:sha(Path('tools')/name)for name in
        ['motion_refine.py','motion_tangent.py','motion_neighbors.py']},frameBase=0,offsets=steps,assets=[])
    misses=[]
    for a in log['assets']:
        if a['bestSelf']==N:continue
        k=a['id']
        f=Path('dist/data/media')/index[k]
        glb,mp4=f.with_suffix('.glb'),f.with_suffix('.mp4')
        assert sha(mp4)==a['mp4'] and sha(glb)==a['glb']
        # The complete stream needs no select expression.
        ybytes=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-filter_threads','1',
            '-threads','1','-i',mp4,'-vf','extractplanes=y','-pix_fmt','gray','-an',
            '-fps_mode','passthrough','-f','rawvideo','pipe:1'])
        frames=np.frombuffer(ybytes,np.uint8).reshape(N,960,960)
        coords,radii=spheres(glb)
        table=np.array([[edge(y,coords,radii,(i+d)%N,a['radius']) for d in steps] for i,y in enumerate(frames)])
        gap=table[:,2]-np.max(table[:,[0,1,3,4]],axis=1)
        tested=[i for i,n in enumerate(a['bestFrames'])if i!=n]
        failure=np.flatnonzero(gap<=0).tolist()
        misses.extend([dict(id=k,frame=i,original=i in tested,contrast=table[i].round(6).tolist())for i in failure])
        report['assets'].append(dict(id=k,original=tested,mp4=a['mp4'],glb=a['glb'],
            signedLead=gap.round(6).tolist(),failed=failure,minLead=round(float(gap.min()),6)))
        print(k,'non-unique or failed',len(failure),'of',N,'smallest lead',round(float(gap.min()),5),flush=True)
        del frames,ybytes
    total=N*len(report['assets'])
    holdOut=total-sum(len(a['original']) for a in report['assets'])
    report['summary']=dict(total=total,holdOut=holdOut,failures=misses)
    args.out.parent.mkdir(exist_ok=True,parents=True)
    args.out.write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')
    return int(len(misses)>0)
if __name__=='__main__':sys.exit(main())
