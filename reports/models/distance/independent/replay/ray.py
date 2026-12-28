"""Replay GLB surfaces against unmodified browser canvas readback. No application code imported."""
from geometry import *
from PIL import Image
def unit(x):return x/np.linalg.norm(x)
def rotations(m,ids,d):
 X=m['X'];p,q,r=X[np.array(ids)-1]
 if d=='initial':return [np.eye(3)]
 a,b=unit(p-q),unit(r-q)
 if min(np.linalg.norm(a+b),np.linalg.norm(a-b))<1e-7:
  x=a
  w=unit(np.cross(x,np.array([0.,1.,0.]) if abs(x[1])<.8 else np.array([1.,0.,0.])))
  v=unit(np.cross(w,x))
  # Roll of a collinear molecule is arbitrary, apart from double-bond rod presentation.
  return [np.array([i*x,j*v,i*j*w]) if d=='front' else np.array([i*w,j*v,-i*j*x]) for i in [1,-1] for j in [1,-1]]
 x=unit(p-r);z=unit(np.cross(x,a+b));y=unit(np.cross(z,x))
 if d=='front':return [np.array([i*x,j*y,i*j*z]) for i in [1,-1] for j in [1,-1]]
 return [np.array([i*z,j*y,-i*j*x]) for i in [1,-1] for j in [1,-1]]
def projection(m,R):
 X=m['X']@R.T;X[:,1]*=-1
 r=m['r'][:,None];extent=np.r_[(X[:,:2]-r).min(0),(X[:,:2]+r).max(0)]
 return X,extent
def direct_scale(m,R,o):
 X,e=projection(m,R);w,h=o['w'],o['h'];target=np.array(o['bounds'])-[w/2,h/2]*2
 return (e@target)/(e@e)
def compose(m,R,scale,shape,paint_rods=True):
 h,w=shape;z=np.full((h,w),-1e8);who=np.full((h,w),-1,dtype=np.int32)
 X,_=projection(m,R);r=m['r'];origin=np.array([w/2,h/2,0])
 def pixel(minxy,maxxy):
  left,top=np.maximum(0,np.floor(minxy)).astype(int)
  right,bottom=np.minimum([w,h],np.ceil(maxxy)).astype(int)
  if right<=left or bottom<=top:return None
  sl=np.s_[top:bottom,left:right]
  p,q=np.ogrid[top:bottom,left:right]
  return sl,q+.5,p+.5
 for i,((cx,cy,cz),rr) in enumerate(zip(X*scale+origin,r*scale)):
  cell=pixel([cx-rr,cy-rr],[cx+rr,cy+rr])
  if cell is None:continue
  sl,x,y=cell
  k=rr**2-(x-cx)**2-(y-cy)**2
  front=cz+np.sqrt(np.maximum(k,0))
  good=(k>=0)&(front>z[sl]);z[sl][good]=front[good];who[sl][good]=i
 if paint_rods:
  for j,(a,b,r,c) in enumerate(m['rods']):
   a,b=(np.array([a,b])@R.T)*np.array([1,-1,1])*scale+origin;r*=scale
   cell=pixel(np.minimum(a,b)[:2]-r,np.maximum(a,b)[:2]+r)
   if cell is None:continue
   sl,x,y=cell
   u=unit(b-a);L=np.linalg.norm(b-a);x=x-a[0];y=y-a[1]
   # Infinite cylinder and finite slab, with a camera at +z.
   g=x*u[0]+y*u[1];k=x*x+y*y-r*r-g*g;c=1-u[2]**2
   if c<1e-11:
    good=k<=0;front=a[2]+max(0,b[2]-a[2])+np.zeros_like(g)
   else:
    f=g*u[2];disc=f*f-c*k;rt=np.sqrt(np.maximum(0,disc))
    front=(f+rt)/c;back=(f-rt)/c;good=disc>=0
    if abs(u[2])<1e-9:good&=(g>=0)&(g<=L)
    else:
     h0=-g/u[2];h1=(L-g)/u[2];front=np.minimum(front,np.maximum(h0,h1));back=np.maximum(back,np.minimum(h0,h1));good&=(front>=back)
    front+=a[2]
   good&=front>z[sl];z[sl][good]=front[good];who[sl][good]=len(X)+j
 return who,z
def scores(m,R,scale,arr):
 who,z=compose(m,R,scale,arr.shape[:2]);actual=arr[:,:,3]>127;expected=who>=0
 hit=int((actual&expected).sum());union=int((actual|expected).sum());n=len(m['X'])
 rgb=np.array([[int(c[i:i+2],16) for i in [1,3,5]] for c in m['color']])
 # Compare full predicted visible cores using diffuse base-color direction.
 pix=(who>=0)&(who<n)&actual
 colors=arr[pix,:3].astype(float);ids=who[pix];ref=rgb[ids].astype(float)
 sim=np.sum(colors*ref,axis=1)/np.maximum(1,np.linalg.norm(colors,axis=1)*np.linalg.norm(ref,axis=1))
 if not len(sim):sim=np.zeros(1)
 visible=[(i+1,int((ids==i).sum()),np.median(colors[ids==i],axis=0).astype(int).tolist()) for i in np.unique(ids) if (ids==i).sum()>30]
 return dict(iou=hit/max(1,union),missing=int((expected&~actual).sum()),unexpected=int((actual&~expected).sum()),cos_mean=float(sim.mean()),cos_low=float(np.quantile(sim,.02)),visible=visible)
def bestfit(m,ids,d,o,scale):
 arr=np.asarray(Image.open(RUN/o['image']).convert('RGBA'))
 found=[]
 for i,R in enumerate(rotations(m,ids,d)):
  met=scores(m,R,scale,arr)
  xy,_=projection(m,R);v=xy[np.array(ids)-1,:2];dd=theta(*np.c_[v,np.zeros(3)]) if np.linalg.norm(v[0]-v[1])>1e-7 and np.linalg.norm(v[1]-v[2])>1e-7 else None
  found.append(dict(orientation=i,R=R.tolist(),det=float(np.linalg.det(R)),screenAngle=dd,estimatedScale=direct_scale(m,R,o),**met))
 return max(found,key=lambda r:r['iou']+r['cos_mean'])
def process(path):
 rows=[json.loads(v) for v in path.read_text().splitlines()];result=[]
 for row in rows[1:]:
  if 'side' not in row:continue
  m=instance(row['key']);ids=[int(v) for v in re.findall(r'#(\d+)',row['initial']['txt'])[:3]]
  scale=direct_scale(m,np.eye(3),row['initial']['models'][0]);truth=angle(m['X'],ids);out={'key':row['key'],'ids':ids,'scale':scale,'theta':truth}
  print(row['key'],ids,'scale',round(scale,2),'back',row['back_equals_initial'],flush=True)
  for d in ['initial','front','side']:
   o=row[d]['models'][0];scale_d=scale*o['h']/row['initial']['models'][0]['h']
   v=bestfit(m,ids,d,o,scale_d);out[d]=v
   print(d,v['orientation'],'iou %.4f cos %.4f actualScale %.3f'%(v['iou'],v['cos_mean'],v['estimatedScale']),'projected',v['screenAngle'],flush=True)
  result.append(out)
 (path.parent/(path.stem+'-fit.json')).write_text(json.dumps(result,ensure_ascii=False,indent=1,default=float))
if __name__=='__main__':process(RUN/((sys.argv[1] if len(sys.argv)>1 else 'trusted')+'.jsonl'))
