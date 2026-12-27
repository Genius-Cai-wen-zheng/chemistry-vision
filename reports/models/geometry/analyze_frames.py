"""Independently compare sampled actual framebuffer alpha against rays through transformed GLB geometry."""
from geometry import *
from PIL import Image
from scipy.ndimage import maximum_filter,minimum_filter
import collections,sys
snapshot=json.loads((OUT/'runtime-snapshot.json').read_text())
def distances(uv,eye,a,b):
    pieces=[]
    for start in range(0,len(uv),512):
        p,q=rays(uv[start:start+512],eye,a,b)
        pieces.append(np.c_[p.min(1),q.min(1),p.argmin(1),q.argmin(1)])
    return np.vstack(pieces)
def check(obs,folder,mode):
    name=obs['name'];stage=obs['stage'];frame=obs['frame']
    alpha=np.asarray(Image.open(folder/(frame+'.png')))
    W,H=obs['canvas'];h,w=alpha.shape
    eye=obs['eye'] or np.inf
    scale=obs['scale']*w/W
    a,b,_=geometry(name);a,b=transform(a,b,np.array(obs['mat']))
    nRods=len(snapshot[modelpath(name)]['B'])
    # Cell guides are lines in WebGL, constant-width strokes in the CPU engine, and narrow cylinders in GLB.
    if nRods<len(b):b[nRods:,6]=max(.0025,.56/scale) if mode=='software' else .5/scale
    corners=np.array([[w/2,h/2]])
    # Sample uniform grid near the object plus projected atom centres and rod interiors.
    side=min(w,h)
    xx,yy=np.meshgrid(np.linspace(-.47,.47,56)*side,np.linspace(-.47,.47,53)*side)
    xy=np.c_[xx.ravel(),yy.ravel()]+corners
    points=np.vstack([a[:,:3],*(b[:nRods,:3]*(1-k)+b[:nRods,3:6]*k for k in (.23,.37,.5,.67,.78))])
    xy=np.vstack([xy,project(points,eye)*[scale,-scale]+corners])
    uvPix=np.unique(xy.astype(int),axis=0)
    uv=(uvPix+.5-corners)/[scale,-scale]
    samples=distances(uv,eye,a,b)
    on=np.isfinite(samples[:,:2].min(1))
    ball=samples[:,0]<samples[:,1]
    rod=(samples[:,1]<samples[:,0])&(samples[:,3]<nRods)
    ij=uvPix[:,1],uvPix[:,0]
    actual=alpha[ij]>=128
    disagree=actual!=on
    # A one-pixel contour tolerance for WebGL's MSAA and tessellation. Keep raw counts also.
    agree_inside=maximum_filter(alpha,3)[ij]>0
    agree_outside=minimum_filter(alpha,3)[ij]<255
    beyond=(on&~agree_inside)|(~on&~agree_outside)
    return dict(frame=frame,n=len(on),filled=int(on.sum()),sphere=int(ball.sum()),rod=int(rod.sum()),guides=int((on&~rod&~ball).sum()),raw=int(disagree.sum()),far=int(beyond.sum()),first_bad_pixels=uvPix[beyond][:3].tolist())
def analyze(mode,additional=False):
    folder=OUT/(('added-' if additional else 'capture-')+mode)
    logs=json.loads((folder/'log.json').read_text())
    summary=collections.Counter();rows=[]
    for obs in logs['observations']:
        row=check(obs,folder,mode)
        rows.append(row)
        if 'pick' in obs:
            pick=obs['pick']
            summary['picks']+=1
            summary['overlapping_sphere_picks']+=pick['spheres']>1
            summary['foremost_diff_from_centred']+=pick['center']!=pick['expect']
            if pick['expect']!=pick['actual']:print('wrong click',obs['frame'],pick);summary['wrong_clicks']+=1
        summary.update({k:v for k,v in row.items() if isinstance(v,int)})
        if row['far'] or (mode=='software' and row['raw']):print('mismatched frame',row,flush=True)
    mirror=[]
    for base in ['halogen','lactic']:
        for phase in range(4):
            if not (folder/(base+'R_'+str(phase)+'.png')).exists():continue
            a,b=[np.asarray(Image.open(folder/(base+suffix+'_'+str(phase)+'.png')))>=128 for suffix in 'SR']
            if a.shape!=b.shape:print('mirror shape mismatch',base,phase,a.shape,b.shape);continue
            c=b[:,::-1];iou=(c&a).sum()/(c|a).sum()
            mirror.append(dict(pair=base,stage=phase,iou=float(iou)))
    result=dict(mode=mode,start=logs['start'],end=logs['end'],frames=len(rows),summary=dict(summary),mirror=mirror,frames_detail=rows)
    print(mode,len(rows),summary,mirror,logs['assets'],logs['errors'],logs['blocked'],flush=True)
    (folder/'scores.json').write_text(json.dumps(result,ensure_ascii=False,indent=1))
    assert not summary['wrong_clicks'] and not summary['far']
    if mode=='software':assert summary['raw']==0
    if additional:assert len(rows)==16
    else:assert len(rows)==72 and len(mirror)==8 and min(item['iou'] for item in mirror)>.98
    assert not logs['errors'] and not logs['blocked']
if __name__=='__main__':
    for mode in sys.argv[1:] or ['software','gpu','added-software','added-gpu']:analyze(mode.split('-')[-1],mode.startswith('added-'))
