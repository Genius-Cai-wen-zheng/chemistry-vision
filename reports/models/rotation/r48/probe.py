"""Compare presented canvas pixels to independent rays through GLB atoms and finite rods."""
from geom import *
from PIL import Image
from io import BytesIO
import base64,zlib,math
from dataclasses import dataclass

rhash=lambda b:hashlib.sha256(b).hexdigest()
def config(path):
    d=bytes.fromhex(rhash(('r45-v1:'+path).encode()))
    dx=(43+d[0]%34)*(-1 if d[1]&1 else 1)
    dy=(21+d[2]%38)*(-1 if d[3]&1 else 1)
    perspective=bool(d[4]&1)
    if path in ('lab/mol/C60','lab/mol/C2H2','lab/mol/C6H6','lab/solid/NaCl'): perspective=True
    return dx,dy,perspective

def decode(raw,full=False):
    png=base64.b64decode(raw)
    img=np.asarray(Image.open(BytesIO(png)).convert('RGBA'))
    alpha=img[:,:,3]
    return png,(img if full else alpha)

def compact(bits):
    return base64.b64encode(zlib.compress(np.packbits(bits,bitorder='little').tobytes(),9)).decode()

def uncompact(data,n):
    b=zlib.decompress(base64.b64decode(data))
    return np.unpackbits(np.frombuffer(b,np.uint8),bitorder='little')[:n].astype(bool)

def intersection(uv,eye,a,b):
    arr=[]
    for i in range(0,len(uv),300):
        x,y=rays(uv[i:i+300],eye,a,b)
        arr.append(np.stack((x.min(1),y.min(1),x.argmin(1),y.argmin(1)),axis=1))
    return np.concatenate(arr)

def interaction_target(a,b,eye,s):
    # Favour a ray through a rear centre that also intersects a visibly closer sphere.
    centres=project(a,eye)
    p,q=rays(centres,eye,a,b)
    ranked=[]
    for k,(atoms,rods) in enumerate(zip(p,q)):
        who=int(atoms.argmin())
        if atoms[who]>=rods.min():continue
        n=int(np.isfinite(atoms).sum())
        ranked.append(((who!=k,n>1,n,a[who,3],-k),k,who))
    ring=np.array([[0,0],*[ [np.cos(t),np.sin(t)] for t in np.arange(8)*np.pi/4]])
    for margin in (2.6,1.3,.7):
        for _,k,who in sorted(ranked,reverse=True):
            xy=centres[k]
            u,v=rays(xy+ring*(margin/s),eye,a,b)
            if not np.all((u.argmin(1)==who)&(u[:,who]<v.min(1))):continue
            n=int(np.isfinite(u[0]).sum())
            depth=np.sort(u[0][np.isfinite(u[0])])
            return dict(centre=k+1,expected=who+1,spheres=n,margin=margin,depth=round(float(depth[0]),9),
                        next=round(float(depth[1]),9) if n>1 else None,uv=xy.tolist())
    raise ValueError('no stable target')

def angles(spec,W,H,turn):
    a,b,R,nr=spec['base']
    dx,dy,perspective=spec['cfg']
    mat=(dragmat(dx,dy,W,H)@R if turn else R)
    a,b=transform(a,b,mat)
    eye,extent=view(a,perspective)
    s=.447*min(W,H)/extent
    return a,b,mat,nr,eye,s

def sample_points(a,b,eye,scale,w,h,nr):
    origin=np.array([[w/2,h/2]])
    size=min(w,h)
    # A shared 37×33 grid supports before/after comparisons; additional atom centres
    # and rod interiors are de-duplicated by nearest pixel centre.
    xx,yy=np.meshgrid(np.linspace(-.47,.47,37)*size,np.linspace(-.47,.47,33)*size)
    screen=np.c_[xx.ravel(),yy.ravel()]+origin
    pts=np.vstack((a[:,:3],*((1-t)*b[:nr,:3]+t*b[:nr,3:6] for t in (.25,.5,.75))))
    object_pixels=project(pts,eye)*[scale,-scale]+origin
    xy=np.vstack((screen,object_pixels)).astype(int)
    _,indices=np.unique(xy,axis=0,return_index=True)
    xy=xy[np.sort(indices)]
    assert np.all(xy>=1) and np.all(xy<[w-1,h-1])
    return xy,(xy+.5-origin)/[scale,-scale]

def predict(spec,mode,W,H,w,h,turn):
    a,b,mat,nr,eye,s=angles(spec,W,H,turn)
    # Runtime cell outlines have constant pixel width; exported GLB outlines use a thin rod.
    scale=s*w/W
    b[nr:,6]=max(.0025,.56/scale) if mode=='software' else .5/scale
    xy,uv=sample_points(a,b,eye,scale,w,h,nr)
    result=intersection(uv,eye,a,b)
    return xy,result,a,b,mat,nr,eye,s

def score(spec,mode,turn,frame):
    W,H=frame['css']; png,img=decode(frame['png'],True);alpha=img[:,:,3]
    h,w=alpha.shape
    xy,result,a,b,mat,nr,eye,s=predict(spec,mode,W,H,w,h,turn)
    hit=np.isfinite(result[:,:2].min(1))
    ball=result[:,0]<result[:,1]
    rod=(result[:,1]<result[:,0])&(result[:,3]<nr)
    actual=alpha[xy[:,1],xy[:,0]]
    mask=(actual>=128)
    disagree=mask!=hit
    errs=np.flatnonzero(disagree)
    near=[]
    hard=0
    for i in errs:
        x,y=map(int,xy[i])
        neigh=alpha[y-1:y+2,x-1:x+2]
        severe=bool(neigh.max()==0 if hit[i] else neigh.min()==255)
        hard+=int(severe)
        near.append([int(i),x,y,int(hit[i]),int(actual[i]),int(neigh.min()),int(neigh.max()),int(severe)])
    m=interaction_target(a,b[:nr],eye,s)
    px,py=np.array(m['uv'])*[s,-s]+[W/2,H/2]
    x0,y0=frame['pos']
    m['point']=[round(x0+px,6),round(y0+py,6)]
    i=int(np.clip(np.floor(py*h/H),0,h-1));j=int(np.clip(np.floor(px*w/W),0,w-1))
    m['alpha']=int(alpha[i,j])
    info=dict(css=[W,H],screen=frame['pos'],size=[w,h],pipeline=frame['pipeline'],projection=frame['proj'],
              png_sha256=rhash(png),pixel_sha256=rhash(alpha.tobytes()),occupied=int((alpha>=128).sum()),
              eye=None if math.isinf(eye) else round(float(eye),10),scale=round(float(s),10),
              R=mat.round(12).tolist(),n=len(xy),sphere=int(ball.sum()),rod=int(rod.sum()),guides=int((hit&~ball&~rod).sum()),
              fg=int(hit.sum()),expected=compact(hit),actual=compact(mask),raw=len(errs),far=hard,edge=near,
              edge_idx=[int(i) for i in errs],pick=m)
    if 'path' in spec:
        from overlap import observe
        info['colour']=observe(spec['path'],a,b,nr,eye,s*w/W,w,h,png)
        info['rgba']=base64.b64encode(zlib.compress(img[xy[:,1],xy[:,0]].tobytes(),6)).decode()
    return info,png,alpha>=128,hit[:37*33],mask[:37*33]

def compare(frames):
    x,y=frames
    changed=int((x[2]!=y[2]).sum())
    exp=int((x[3]!=y[3]).sum());obs=int((x[4]!=y[4]).sum())
    verified=int(((x[3]!=y[3])&(x[4]!=y[4])&(x[4]==x[3])&(y[4]==y[3])).sum())
    return dict(changed=changed,gridMovedExpected=exp,gridMovedActual=obs,gridMovedVerified=verified)

def verdict(mode,frames,delta):
    problems=[]
    for k,f in enumerate(frames):
        if f['pipeline']!=('raycast-zbuffer' if mode=='software' else 'webgl-mesh'):problems.append(f'backend_{k}')
        if any(not r['pass'] for r in f.get('rodTap',{}).get('pairs',[])):problems.append(f'blocked_{k}')
        if f['occupied']<100 or f['fg']<10:problems.append(f'empty_{k}')
        if f['far'] or (mode=='software' and f['raw']):problems.append(f'silhouette_{k}')
        if f['raw']/f['n']>.035:problems.append(f'edge_fraction_{k}')
        if f['pick']['actual']!=f['pick']['expected'] or f['pick']['alpha']<128:problems.append(f'pick_{k}')
    if delta['changed']<20 or delta['gridMovedVerified']<3:problems.append('movement')
    return problems
