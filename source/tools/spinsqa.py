"""Decode all rigid movies and check every timeline, including pair alignment.
Use --singles for an early check; the release gate uses the unqualified run.
Optional --reuse is keyed by movie SHA-256 + width + QA source + decoder version.
Downscaled luma is for frame QA only, never a chemistry / geometry measurement.
"""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
import numpy as np

root = Path('dist/data/media')
out = Path('work/spins-qa')
out.mkdir(exist_ok=True, parents=True)
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--singles',action='store_true')
parser.add_argument('--reuse', action='store_true')
parser.add_argument('ids',nargs='*')
args=parser.parse_args()
records={r['id']:r for r in json.load(open('dist/data/library.json'))['assets'] if r['id'].startswith('lab/')}
W=64
N=192
def digest(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def run(cmd):
    return subprocess.check_output(cmd,stderr=subprocess.STDOUT)
version=run(['ffmpeg','-version']).splitlines()[0].decode()
stamp=hashlib.sha256((digest(Path(__file__))+version).encode()).hexdigest()[:12]
def read(r):
    key=r['key']
    w=2 if r.get('parts') else 1
    f=root/(key+'.mp4')
    sha=digest(f)
    cache=out/f'{key}-{sha}-{stamp}-{w}.npz'
    if args.reuse and cache.exists():
        with np.load(cache,allow_pickle=False) as z:
            return sha,z['luma']
    streams=json.loads(run(['ffprobe','-v','error','-of','json','-show_streams',str(f)]))['streams']
    assert len(streams)==1,'unexpected streams'
    s=streams[0]
    for k,v in dict(codec_name='h264',pix_fmt='yuv420p',width=w*960,height=960,
        r_frame_rate='24/1',avg_frame_rate='24/1',nb_frames=str(N),color_space='bt709').items():
        assert s.get(k)==v,(k,s.get(k),v)
    assert abs(float(s['duration'])-8)<1e-4,s['duration']
    raw=run(['ffmpeg','-nostdin','-xerror','-v','error','-threads','1','-i',str(f),
             '-filter_threads','1','-vf',f'scale={w*W}:{W}:flags=area,format=gray','-vsync','0','-f','rawvideo','-'])
    assert len(raw)==N*w*W*W,('decoded bytes',len(raw))
    a=np.frombuffer(raw,dtype=np.uint8).reshape(N,W,w*W)
    np.savez_compressed(cache,luma=a)
    return sha,a
def check(r):
    sha,a=read(r)
    row=dict(id=r['id'],file=r['key']+'.mp4',sha256=sha,frames=len(a),checks=[])
    for side,b in enumerate(np.split(a,a.shape[2]//W,axis=2)):
        z=b.astype(np.int16)
        q=dict(side=side)
        # Include the last/first transition to expose a repeated end frame.
        delta=np.abs(z-np.roll(z,1,axis=0)).mean((1,2))
        q.update(minStd=round(float(z.std((1,2)).min()),4),
            minDelta=round(float(delta.min()),5),avgDelta=round(float(delta.mean()),5),
            maxDelta=round(float(delta.max()),5),loopDelta=round(float(delta[0]),5),
            identical=int((delta==0).sum()))
        q['issues']=[]
        if q['minStd']<3: q['issues'].append('flat')
        if q['identical'] or q['avgDelta']<0.03:q['issues'].append('static')
        if q['loopDelta']>q['avgDelta']*3.5:q['issues'].append('loop discontinuity')
        if r.get('parts'):
            partner=r['parts'][side]
            h,ref=read(records[partner])
            x,y=[s.split('/')[-1] for s in r['parts']]
            reverse=side==1 and x[:-1]==y[:-1] and {x[-1],y[-1]}=={'S','R'}
            if reverse:ref=ref[(-np.arange(len(ref)))%len(ref)]
            # Compressing a second time permits small pixel differences.
            diff=np.abs(z-ref).mean((1,2))
            q.update(source=partner,sourceSHA=h,reverse=reverse,peakMAE=round(float(diff.max()),5),
                meanMAE=round(float(diff.mean()),5))
            if q['peakMAE']>2.0 or q['meanMAE']>max(.65,.45*q['avgDelta']): q['issues'].append('pair mismatch')
        row['checks'].append(q)
    row['ok']=not any(x['issues'] for x in row['checks'])
    return row
def main():
    jobs=[r for r in records.values() if (not args.singles or not r.get('parts'))
          and (not args.ids or r['id'] in args.ids)]
    jobs.sort(key=lambda r:bool(r.get('parts')))
    assert jobs and set(args.ids)<=set(records)
    rows=[]
    for i,r in enumerate(jobs,1):
        try:row=check(r)
        except Exception as e:row=dict(id=r['id'],file=r['key']+'.mp4',ok=False,error=str(e)[:320])
        rows.append(row)
        if not row['ok']:print(row,flush=True)
        if i%25==0:print(i,len(jobs),sum(1 for x in rows if not x['ok']),flush=True)
    checks=[c for r in rows for c in r.get('checks',[])]
    report=dict(ffmpeg=version,width=W,total=len(rows),failed=sum(not r['ok'] for r in rows),
      decodedFrames=sum(r.get('frames',0) for r in rows),sides=len(checks),
      mirrored=sum(q.get('reverse',False) for q in checks),sourceComparisons=N*sum('source'in q for q in checks),
      scene=json.loads(Path('work/build/scene-version.json').read_text()))
    print(report,flush=True)
    name='sample' if args.ids else 'singles' if args.singles else 'all'
    (out/(name+'.json')).write_text(json.dumps(dict(**report,rows=rows),ensure_ascii=False,indent=1)+'\n')
    sys.exit(int(report['failed']>0))
if __name__=='__main__':main()
