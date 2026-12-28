"""Compare the set and placement of measurement rings with ray visibility of selected GLB particle centres."""
from pending import *
from exceptions import output
def analytic(m,R,ids):
 X=m['X']@R.T;r=m['r']
 xy=X[ids,:2]
 D=xy[:,None,:]-X[None,:,:2]
 d=r[None,:]**2-np.sum(D*D,axis=2)
 tops=np.where(d>=0,np.sqrt(np.maximum(d,0))+X[None,:,2],-np.inf)
 if m['rods']:
  a,b,rad,_=zip(*m['rods']);a=np.asarray(a)@R.T;b=np.asarray(b)@R.T;rad=np.array(rad)
  L=np.linalg.norm(b-a,axis=1);u=(b-a)/np.maximum(1e-15,L[:,None])
  delta=xy[:,None,:]-a[None,:,:2];g=(delta*u[None,:,:2]).sum(2);uz=u[None,:,2]
  c=1-uz**2;k=np.sum(delta*delta,axis=2)-rad[None,:]**2-g**2
  f=g*uz;disc=f*f-c*k;rt=np.sqrt(np.maximum(disc,0))
  z0=(f-rt)/np.maximum(c,1e-14);z1=(f+rt)/np.maximum(c,1e-14)
  du=np.where(abs(uz)>1e-14,uz,1e-14);p=-g/du;q=(L-g)/du
  lo=np.where(c>1e-12,np.maximum(z0,np.minimum(p,q)),np.minimum(p,q))
  hi=np.where(c>1e-12,np.minimum(z1,np.maximum(p,q)),np.maximum(p,q))
  ok=np.where(c>1e-12,(disc>=0)&(hi>=lo),k<=0)
  rods=np.where(ok,hi+a[None,:,2],-np.inf);tops=np.concatenate([tops,rods],axis=1)
 idx=tops.argmax(1);z=tops.max(1)
 return xy,idx,z-X[ids,2]-r[ids]
def run():
 fit={r['key']:r for r in map(json.loads,(RUN/'all-fit.jsonl').read_text().splitlines())}
 st=collections.defaultdict(collections.Counter);rows=[];unmatched=[];off=[]
 for row in decoded(RUN/'all.jsonl.gz'):
  k=row['key'];m=instance(k);ids=np.array(row['asked'])-1;f=fit[k]
  for state in ['initial','front','side']:
   if state not in row:continue
   v=row[state];R=np.array(f[state]['R']);xy,idx,dz=analytic(m,R,ids);vis=idx==ids
   scale=f['scale']*round(v['box'][3])/row['initial']['h'];origin=np.array([round(v['box'][2]),round(v['box'][3])])*.5
   pos=xy*[scale,-scale]+origin
   arc=np.array([a[1:3] for a in v['ink'] if a[0]=='arc'])
   spread=None
   if len(arc):
    ds=np.linalg.norm(arc[:,None,:]-pos[None,:,:],axis=-1)
    spread=min(max(ds[i,j] for i,j in enumerate(indices)) for indices in itertools.permutations(range(len(ids)),len(arc)))
   labels=[m['N'][i] if i<len(m['X']) else ('rod '+str(int(i)-len(m['X'])+1)) for i in idx]
   record={'ID':k,'状态':state,'选择的 GLB 编号':'-'.join(str(i+1) for i in ids),'各中心射线遇到的首个表面':' / '.join(labels),'被遮数量':int((~vis).sum()),'预期标记数':int(vis.sum()),'实际标记数':len(arc),'标记与原粒子投影最大偏差 px':None if spread is None else round(float(spread),6),'最近表面超出该球的深度（GLB 单位）':' / '.join(str(round(float(d),8)) for d in dz)}
   if len(arc)!=vis.sum():unmatched.append(record)
   if spread is not None and spread>1:off.append(record)
   st[state].update(dict(states=1,centres=len(ids),visible=int(vis.sum()),rings=len(arc),exact_count=int(len(arc)==vis.sum())))
   rows.append(record)
 print('counts',dict(st),'mismatch',len(unmatched),'spread>1',len(off))
 print([(u['ID'],u['状态'],u['预期标记数'],u['实际标记数']) for u in unmatched][:20])
 print([(u['ID'],u['状态'],u['标记与原粒子投影最大偏差 px']) for u in off][:20])
 output('标记投影与逐态深度.csv',rows)
 obj=dict(summary=st,unmatched=unmatched,displaced=off)
 (RUN/'depth-check.json').write_text(json.dumps(obj,ensure_ascii=False,indent=1))
if __name__=='__main__':run()
