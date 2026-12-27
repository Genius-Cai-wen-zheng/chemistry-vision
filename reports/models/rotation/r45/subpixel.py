"""Supplementary 32×32 subpixel integration of ambiguous binary silhouettes."""
from replay import *
from probe import *
def candidates(root):
    selected=[]
    for row in rows(root,'gpu'):
        for step,fr in enumerate(row['frames']):
            for edge in fr['edge']:
                i,x,y,expect,alpha,lo,hi,severe=edge
                if (hi<128 if expect else lo>=128):selected.append((row,step,edge))
    return selected

def integrate(row,step,edge):
    path=row['id'];fr=row['frames'][step]
    i,x,y,expect,alpha,lo,hi,severe=edge
    spec=dict(base=geometry(path),cfg=config(path))
    W,H=fr['css'];w,h=fr['size']
    a,b,R,nr,eye,s=angles(spec,W,H,step)
    scale=s*w/W
    b[nr:,6]=.5/scale
    precision=32
    offsets=(np.arange(precision)+.5)/precision
    u,v=np.meshgrid(offsets,offsets)
    offsets=np.c_[u.ravel(),v.ravel()]
    cover=[];center_hits={}
    for dy in (-1,0,1):
        line=[]
        for dx in (-1,0,1):
            uv=(np.array([x+dx,y+dy])+offsets-[w/2,h/2])/[scale,-scale]
            hit=intersection(uv,eye,a,b)
            visible=np.isfinite(hit[:,:2].min(1))
            line.append(float(visible.mean()))
            if dx==dy==0:
                balls=hit[:,0]<hit[:,1]
                handles=np.where(balls,hit[:,2]+1,-hit[:,3]-1)
                for j in sorted(set(handles[visible])):
                    label='atom'+str(int(j)) if j>0 else ('rod'+str(int(-j)) if -j<=nr else 'guide'+str(int(-j-nr)))
                    center_hits[label]=int((visible&(handles==j)).sum())
        cover.append(line)
    ratio=cover[1][1]
    # A fully covered guide has nominal alpha 0.7. Only apply this estimate when
    # the sampled pixel contains no solid sphere or rod samples.
    guide_only=bool(center_hits) and all(k.startswith('guide')for k in center_hits)
    estimated_alpha=ratio*(.7 if guide_only else 1.)
    return dict(id=path,step=step,pixel=[x,y],projection=fr['projection'],sample=i,
        centerPrediction=expect,alpha=alpha,range3x3=[lo,hi],predictedArea=ratio,
        guideOnly=guide_only,estimatedOpacity=estimated_alpha,opacityMatchesBinary=bool((estimated_alpha>=.5)==(alpha>=128)),
        sampled3x3=cover,areaMatchesBinary=bool((ratio>=.5)==(alpha>=128)),nearest=center_hits)
def recapture(page,folder):
    from audit import case
    found=candidates(OUT/'full')
    done={}
    for row,step,edge in found:
        if (OUT/'PAUSE').exists():break
        path=row['id'];name=path.split('/')[-1]
        if path in done or len(done)>=16:continue
        result,pngs=case(page,'gpu',path,'diagnostic')
        same=[a['pixel_sha256']==b['pixel_sha256'] for a,b in zip(row['frames'],result['frames'])]
        files=[]
        for stage,png in enumerate(pngs):
            file=f'edge-{name}-{stage}.png'
            (folder/file).write_bytes(png);files.append(file)
        done[path]=dict(files=files,sameAlpha=same,issues=result['issues'],pngs=[rhash(p) for p in pngs])
        print('revisited',path,same,result['issues'],flush=True)
    return done

def run():
    cases=candidates(OUT/'full')
    details=[integrate(*item) for item in cases]
    out=dict(subsamples=32*32,cases=len(details),objects=len(set(r['id']for r in details)),
             guides=sum(r['guideOnly']for r in details),opacityAgrees=sum(r['opacityMatchesBinary']for r in details),
             areaAgrees=sum(r['areaMatchesBinary']for r in details),details=details)
    log=OUT/'axis/gpu.json'
    if log.exists():
        repeat=read(log).get('recaptured',{})
        out['revisited']=len(repeat)
        out['sameAlpha']=sum(all(r['sameAlpha'])for r in repeat.values())
        for path,r in repeat.items():
            assert not r['issues'] and path in {k['id']for k in details}
            for fn,digest in zip(r['files'],r['pngs']):assert rhash((log.parent/fn).read_bytes())==digest
            if not all(r['sameAlpha']):print('check repeated image',path,r['sameAlpha'])
    write(OUT/'subpixel.json',out)
    print({k:v for k,v in out.items()if k!='details'})
if __name__=='__main__':
    if os.getpriority(os.PRIO_PROCESS,0)<7:os.nice(7-os.getpriority(os.PRIO_PROCESS,0))
    run()
