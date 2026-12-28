"""Independent GLB scene reconstruction, with glTF column-vector transforms and SI-normalized angles."""
from base import *
import numpy as np
from math import sqrt
def rot(q):
 x,y,z,w=q
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def mat(n):
 if 'matrix' in n:return np.array(n['matrix']).reshape(4,4).T
 m=np.eye(4);m[:3,:3]=rot(n.get('rotation',[0,0,0,1]))@np.diag(n.get('scale',[1,1,1]));m[:3,3]=n.get('translation',[0]*3)
 return m
def instance(k):
 d=glb(k);nodes=d['nodes'];atoms=[];rods=[]
 def rec(i,t):
  n=nodes[i];u=t@mat(n)
  if 'mesh' in n:
   mesh=d['meshes'][n['mesh']];spec=mesh['name'];m=mesh['primitives'][0]['attributes']['POSITION'];a=d['accessors'][m]
   if spec.startswith("sphere"):
    assert np.allclose(a['min'],[-1]*3) and np.allclose(a['max'],[1]*3)
    atoms.append((n['name'],u[:3,3],np.linalg.norm(u[:3,0]),spec[6:]))
   else:
    assert spec.startswith("rod") and a['min'][1]==-.5 and a['max'][1]==.5
    rods.append((u[:3,3]-u[:3,1]/2,u[:3,3]+u[:3,1]/2,np.linalg.norm(u[:3,0]),spec[3:]))
  for j in n.get('children',[]):rec(j,u)
 for i in d['scenes'][d['scene']]['nodes']:rec(i,np.eye(4))
 assert [int(t[0].split()[-1]) for t in atoms]==list(range(1,len(atoms)+1))
 return dict(N=[t[0] for t in atoms],X=np.array([t[1] for t in atoms]),r=np.array([t[2] for t in atoms]),color=[t[3] for t in atoms],rods=rods,extra=d['asset']['extras'])
def theta(p,q,r):
 a=p-q;b=r-q
 return math.degrees(math.atan2(np.linalg.norm(np.cross(a,b)),a@b))
def angle(x,ids):
 return theta(*x[np.array(ids)-1])
def figures(k):
 m=instance(k);X=m['X'];n=len(X)
 d=np.linalg.norm(X[:,None]-X[None,:],axis=-1);np.fill_diagonal(d,math.inf)
 t={'id':k,'n':n,'rod':len(m['rods']),'min_separation':round(float(d.min()),7) if n>1 else None,'rank':int(np.linalg.matrix_rank(X-X.mean(0),tol=1e-6)),'unit':m['extra']['unit']}
 if k in ['mol/H2O','mol/NH3','mol/CH4','mol/CO2','mol/C6H6']:
  if k=='mol/C6H6':
   t['edges']=[d[i,(i+1)%6] for i in range(6)]
   t['C-H']=[d[i,i+6] for i in range(6)]
   t['angles']=[theta(X[(i+1)%6],X[i],X[i-1 if i else 5]) for i in range(6)]
   t['outward']=[theta(X.mean(0),X[i],X[i+6]) for i in range(6)]
   t['offplane']=np.linalg.svd(X-X.mean(0),compute_uv=False)[-1]
   t['rod_lengths']=collections.Counter(round(float(np.linalg.norm(b-a)),4) for a,b,*_ in m['rods'])
  else:
   c=1 if k=='mol/CO2' else 0
   t['edges']=[d[i,c] for i in range(n) if i!=c]
   t['angles']=[theta(X[i],X[c],X[j]) for i in range(n) for j in range(i) if c not in (i,j)]
 return t
if __name__=='__main__':
 rows=[]
 for k,a in A.items():
  if a['kind']=='compare':continue
  try:rows.append(figures(k))
  except Exception as e: print('EXC',k,repr(e));raise
 print(len(rows),sum(t['n'] for t in rows),sum(t['rod'] for t in rows),collections.Counter(t['rank'] for t in rows))
 print([t['id'] for t in rows if t['n']<3])
 print(json.dumps([t for t in rows if 'angles' in t],ensure_ascii=False))
 (RUN/'source-geometry.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1))
