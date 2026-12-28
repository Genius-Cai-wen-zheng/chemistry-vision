"""Construct selectable points from GLB world coordinates, without querying the internal scene."""
from geometry import *
import itertools
def extents(m,R):
 x=m['X']@R.T;r=m['r'][:,None];xy=x[:,:2]*[1,-1]
 lo=(xy-r).min(0);hi=(xy+r).max(0)
 if m['rods']:
  aa,bb,rr,_=zip(*m['rods']);a=np.array(aa)@R.T;b=np.array(bb)@R.T
  u=(a-b)/np.maximum(1e-14,np.linalg.norm(a-b,axis=1)[:,None])
  cap=np.sqrt(np.maximum(0,1-u[:,:2]**2))*np.array(rr)[:,None];a=a[:,:2]*[1,-1];b=b[:,:2]*[1,-1]
  lo=np.minimum(lo,(np.minimum(a,b)-cap).min(0));hi=np.maximum(hi,(np.maximum(a,b)+cap).max(0))
 return np.r_[lo,hi]
def estimate(m,o,R=np.eye(3)):
 expected=extents(m,R);observed=np.array(o['bounds'])-[o['w']/2,o['h']/2]*2
 return float(expected@observed/(expected@expected))
def possible(m):
 X=m['X'];n=len(X);r=m['r'];xy=X[:,:2]
 pd=np.linalg.norm(xy[:,None]-xy[None,:],axis=-1);surface=np.where(pd<=r[None,:],np.sqrt(np.maximum(0,r[None,:]**2-pd**2))+X[None,:,2],-np.inf)
 v=np.arange(n)[surface.argmax(1)==np.arange(n)]
 adj=[set() for i in range(n)]
 for a,b,rad,col in m['rods']:
  dd=np.linalg.norm(X[None,:,:]-np.array([a,b])[:,None,:],axis=2);i,j=np.argmin(dd,axis=1)
  if i!=j and dd[0,i]<r[i]*.78 and dd[1,j]<r[j]*.78:adj[i].add(j);adj[j].add(i)
 if n==2:return [([1,2],'diatomic')]
 def quality(t):
  i,j,k=t;q=min(pd[i,j],pd[k,j],pd[i,k])
  u=(xy[i]-xy[j]);w=xy[k]-xy[j];s=abs(u[0]*w[1]-u[1]*w[0])/(np.linalg.norm(u)*np.linalg.norm(w)+1e-20)
  return q*(.7+.3*s)*(r[i]*r[j]*r[k])**.12
 def rank(ts,kind):
  return [([int(v)+1 for v in t],kind) for t in sorted(ts,key=quality,reverse=True)[:9]]
 connections=[(i,j,k) for j in v for i,k in itertools.combinations(sorted(adj[j].intersection(v)),2)]
 result=rank(connections,'connected')
 if len(v)>=3:
  vv=v if len(v)<=12 else sorted(v,key=lambda i:r[i],reverse=True)[:12]
  triples=[]
  for t in itertools.combinations(vv,3):
   span=max(itertools.combinations(t,2),key=lambda ij:pd[ij])
   a,b=span;center=next(s for s in t if s not in span);triples.append((a,center,b))
  result.extend(rank(triples,'spatial'))
 return result
def points(m,o):
 sc=estimate(m,o);x,y,w,h=o['box'];return ((m['X'][:,:2]*[1,-1])*sc+[o['w']/2,o['h']/2])*[w/o['w'],h/o['h']]+[x,y]
if __name__=='__main__':
 B=[(k,possible(instance(k))) for k,a in A.items() if a['kind']!='compare']
 print('missing',[(k,p) for k,p in B if not p])
 print(collections.Counter(p[0][1] for k,p in B if p))
 print([(k,v[0]) for k,v in B[:14] if v]);print([(k,v[0]) for k,v in B if k.startswith('solid/') and v])
