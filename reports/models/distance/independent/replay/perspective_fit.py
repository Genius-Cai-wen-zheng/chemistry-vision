"""Estimate a pinhole camera using visible measurement rings. Independently intersect GLB spheres and rods with rays through the observed pixel centers."""
from pending import *
from exceptions import output
from PIL import Image
def projected(m,ids,state):
 X=m['X'][np.array(ids)-1];w,h,ls=state['ink'][0]
 center=np.r_[w,h]/2
 A=(np.array([a[1:3] for a in ls if a[0]=='arc'])-center)*[1,-1]
 assert len(A)==3
 d=np.linalg.norm(X[:,:2],axis=1)
 ov=(X[:,:2]/np.maximum(1e-12,d[:,None]))@(A/np.maximum(1e-12,np.linalg.norm(A,axis=1))[:,None]).T
 ij=max(itertools.permutations(range(3)),key=lambda ij:sum(ov[i,j] for i,j in enumerate(ij)))
 B=A[list(ij)];mask=d>1e-4;fac=np.linalg.norm(B,axis=1)[mask]/d[mask]
 f=None
 if np.ptp(X[mask,2])>1e-6:
  slope,intercept=np.polyfit(X[mask,2],1/fac,1)
  f=-1/slope
 return dict(f=f,h=h,w=w,ring=B,world=X,inv_scale=float(np.mean(1/fac)),z=float(X[mask,2].mean()),angle=theta(*np.c_[B,np.zeros(3)]))
def pinhole(m,f,D,shape):
 h,w=shape;found=np.zeros((h,w),bool);O=np.array([0,0,D]);middle=np.array([w,h])/2
 def region(A,r):
  # Project the corners of a conservative 3D bounding box.
  delta=np.array(list(itertools.product([-r,r],repeat=3)))
  a=(A[:,None,:]+delta[None,:,:]).reshape(-1,3);points=a[:,:2]/(D-a[:,2:3])*[f,-f]+middle
  left,top=np.maximum(np.floor(points.min(0)),0).astype(int)
  right,bottom=np.minimum(np.ceil(points.max(0)),[w,h]).astype(int)
  y,x=np.ogrid[top:bottom,left:right]
  return np.s_[top:bottom,left:right],(x+.5-w/2)/f,(h/2-.5-y)/f
 for a,r in zip(m['X'],m['r']):
  sl,x,y=region(np.array([a]),r);u=O-a
  ax=x*x+y*y+1;b=x*u[0]+y*u[1]-u[2];c=u@u-r*r
  found[sl]|=(b*b>=ax*c)&(b<0)
 for a,b,r,_ in m['rods']:
  sl,x,y=region(np.array([a,b]),r);v=O-a;length=np.linalg.norm(b-a);u=(b-a)/length
  du=x*u[0]+y*u[1]-u[2];vu=v@u
  ax=np.maximum(1e-14,x*x+y*y+1-du*du);bx=x*v[0]+y*v[1]-v[2]-vu*du;cx=v@v-r*r-vu*vu
  discr=bx*bx-ax*cx;rt=np.sqrt(np.maximum(discr,0))
  rt0=(-bx-rt)/ax;rt1=(-bx+rt)/ax
  d=np.where(abs(du)<1e-14,1e-14,du)
  u0=-vu/d;u1=(length-vu)/d
  good=(discr>=0)&(np.maximum(np.maximum(rt0,0),np.minimum(u0,u1))<=np.minimum(rt1,np.maximum(u0,u1)))
  found[sl]|=good
 return found
def process():
 records=[];table=[]
 for browser in ['chromium','firefox']:
  raw=[json.loads(line) for line in (RUN/('perspective-'+browser+'.jsonl')).read_text().splitlines()]
  assert raw[0]['digest']==DIGEST and len(raw)==5
  rows=raw[1:];fits=[projected(instance(r['key']),r['ids'],r['initial']) for r in rows]
  f=np.median([v['f'] for v in fits if v['f'] is not None]);assert f>0
  for r,v in zip(rows,fits):
   m=instance(r['key']);st=r['initial'];D=f*v['inv_scale']+v['z'];X=v['world'];pred=f*X[:,:2]/(D-X[:,2:3])
   residual=np.linalg.norm(pred-v['ring'],axis=1).max()
   o=st['models'][0];file=RUN/o['image'];assert hashlib.sha256(file.read_bytes()).hexdigest()==o['sha256']
   fg=np.asarray(Image.open(file).convert('RGBA'))[:,:,3]>=128
   B=pinhole(m,f*o['h']/v['h'],D,fg.shape)
   iou=(fg&B).sum()/(fg|B).sum()
   org=theta(*X);pm=float(np.linalg.norm(X[0]-X[1])*100)
   two=float(re.search(r'([\d.]+) pm',st['two']['txt'])[1]);deg=[float(re.search(r'空间角\s*([\d.]+)°',r[d]['txt'])[1]) for d in ['initial','front','side','back']]
   assert np.ptp(deg)==0 and abs(deg[0]-org)<=.05001 and abs(two-pm)<=.05001
   assert r['same_png'] and not r['err']
   records.append(dict(engine=browser,key=r['key'],source_pm=pm,measured_pm=two,source_angle=org,measured_angles=deg,screen_angle=v['angle'],focal_css=float(f),depth=float(D),ring_max_px=float(residual),iou=float(iou)))
   table.append({'浏览器':browser,'ID':r['key'],'源间距 pm':round(pm,6),'透视实测 pm':two,'源空间角 °':round(org,6),'画面投影夹角 °':round(v['angle'],6),'透视读数 °':deg[0],'正视或横看 °':deg[1],'侧视或沿轴 °':deg[2],'转回 °':deg[3],'转回 PNG 相同':True,'标记位置拟合最大误差 px':residual,'透视轮廓 IoU':round(iou,7)})
   print(browser,r['key'],round(v['angle'],5),deg[0],round(iou,6),round(residual,9),flush=True)
 (RUN/'perspective-fit.json').write_text(json.dumps(records,ensure_ascii=False,default=float,indent=2))
 output('透视读数和投影对照.csv',table)
if __name__=='__main__':process()
