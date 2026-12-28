"""Independent rotation-trajectory fit. Use drawn markers to estimate phase and hold out the entire pixel silhouette."""
from bulk_fit import *
from pending import decoded
def path(A,B,count=2401):
 R=B@A.T;phi=np.arccos(np.clip((np.trace(R)-1)/2,-1,1))
 assert abs(np.sin(phi))>1e-6,phi
 K=(R-R.T)/(2*np.sin(phi))
 a=np.linspace(0,phi,count)[:,None,None]
 return (np.eye(3)+np.sin(a)*K+(1-np.cos(a))*(K@K))@A,float(np.degrees(phi))
def project(m,ids,R,scale,hw):
 xyz=m['X'][np.array(ids)-1];h,w=hw
 return (xyz@R.transpose(0,2,1))[:,:,:2]*[scale,-scale]+[w/2,h/2]
def phase(centers,f):
 xy=np.array([a[1:3] for a in f['ink'] if a[0]=='arc'])
 if not len(xy):return None,None
 xy=xy[:3]
 dist=np.stack([np.linalg.norm(centers[:,perm,:]-xy,axis=2).max(axis=1) for perm in itertools.permutations(range(3),len(xy))])
 idx=np.unravel_index(np.argmin(dist),dist.shape)
 return int(idx[1]),float(dist[idx])
def from_hull(m,R,f,scale):
 # When all selection markers are hidden, infer phase from 16 angular extrema.
 # Hold out silhouette interiors, nonconvex boundaries and disconnected components.
 a=np.linspace(0,2*np.pi,16,endpoint=False);dirs=np.stack([np.cos(a),np.sin(a)],axis=0)
 xyz=m["X"]@R.transpose(0,2,1)
 estimate=np.max(((xyz[:,:,:2]*[1,-1])@dirs+m["r"][None,:,None])*scale,axis=1)
 yy,xx=np.nonzero(mask(f))
 observed=np.max(np.stack([xx+.5-f['w']/2,yy+.5-f['h']/2],axis=1)@dirs,axis=0)
 delta=estimate-observed
 idx=int(np.argmin(np.sum(delta**2,axis=1)))
 return idx,float(np.max(np.abs(delta[idx])))
def fit(row):
 m=instance(row['key']);ids=row['ids'];first=row['states'][0]['frames'][0];sc=estimate(m,first)
 R0=np.eye(3);answer={'key':row['key'],'ids':ids,'scale':sc,'states':[]}
 for segment in row['states']:
  d=segment['d'];frames=segment['frames'];end=frames[-1]
  # Fit endpoint using only discrete front/side camera choices permitted by the selected plane.
  if d=='back':R1=np.eye(3)
  else:R1=np.array(compute(m,ids,d,end,sc*end['h']/first['h'])['R'])
  pathR,rotation=path(R0,R1)
  C=project(m,ids,pathR,sc*first['oh']/first['h'],(first['oh'],first['ow']))
  checks=[]
  for n,f in enumerate(frames):
   idx,err=phase(C,f)
   scale=sc*f['h']/first['h']
   if idx is None:
    idx,hull=from_hull(m,pathR,f,scale)
   else:hull=None
   R=pathR[idx]
   A=mask(f);B=compose(m,R,scale,A.shape)[0]>=0
   iou=float((A&B).sum()/(A|B).sum())
   checks.append(dict(n=n,phase=idx/(len(pathR)-1),marker_max_px=err,hull_max_px=hull,iou=iou,det=float(np.linalg.det(R)),orth_error=float(abs(R.T@R-np.eye(3)).max())))
  answer['states'].append(dict(direction=d,rotation=rotation,checks=checks))
  pos=[x for x in checks if 'phase' in x]
  print(row['key'],d,'degrees',round(rotation,1),'frames',len(checks),'usable',len(pos),'min IoU',round(min(x['iou'] for x in pos),4),'marker px',round(max(x['marker_max_px'] or 0 for x in pos),4),'step min',round(float(np.min(np.diff([x['phase'] for x in pos]))),4) if len(pos)>1 else None,flush=True)
  R0=R1
 return answer
if __name__=='__main__':
 out=[fit(v) for v in decoded(RUN/'motion.jsonl.gz')]
 (RUN/'motion-fit.json').write_text(json.dumps(out,ensure_ascii=False,default=float,indent=1))
