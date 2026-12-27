"""Classical Cl + H2 demonstration. All code-specific validation runs before any JSON export.
Call from project root with PYTHONPATH set by env.sh. Compiled reference optional.
"""
import json,math,ctypes,hashlib,os
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root
from scipy.constants import physical_constants,elementary_charge,Avogadro
from math import exp,sqrt
# Allison, Lynch, Truhlar & Gordon. JP Chem 100, 13575–13587 (1996). G3 PES.
# Length parameters in angstroms. Energy here in eV. Inputs in exactly the order Cl, H(A), H(B).
def surface(r):
 r1,r2,r3=r
 de1,de2=106.447/627.5095,109.458/627.5095
 p1=.5*de1*(1-.1835)/(1+.1835);p2=.5*de2*(1-.167)/(1+.167)
 # The 1996 parameter fit and POTLIB implementation use a slightly older conversion constant.
 scale=.52917706/.529177211
 b1,b2,b3=r1/.529177211,r2/.529177211,r3/.529177211
 c=max(-1,min(1,(r1**2+r3**2-r2**2)/(2*r1*r3)))
 alpha=1-c*c
 term=.0758016022*exp(-.0008627355*(b1+b3)**4-.298196986*(b1-b3)**2-.1439106543*(b1+b3-b2)**2)*(1+.6940323070*alpha+1.6963092005*alpha*alpha)
 f=((r1-r3)/r2)**2
 g=1+((1+c)/2)**6*(3.105387761839707*(1-f)-1.894260849115535*(1-f*f))
 def parts(d,p,s,y):
  return .5*(d+p*s)*y*y-(d-p)*y,.5*(d-p*s)*y*y-(d+p)*y
 q1,j1=parts(de1,p1,g,exp(1.8674*(1.2732-r1*scale)))
 q2,j2=parts(de2,p2,1,exp(1.9413*(.74127-r2*scale)))
 q3,j3=parts(de1,p1,g,exp(1.8674*(1.2732-r3*scale)))
 return (term+de2+q1+q2+q3-sqrt(.5*((j1-j2)**2+(j2-j3)**2+(j3-j1)**2)))*27.211386

ref=Path('work/potential/clh2.so')
native=None
if ref.exists() and not os.getenv("NOREF"):
 native=ctypes.CDLL(str(ref.absolute())).pes_
 native.restype=None
 native.argtypes=[np.ctypeslib.ndpointer(np.float64,flags='F_CONTIGUOUS'),ctypes.POINTER(ctypes.c_int),np.ctypeslib.ndpointer(np.float64),np.ctypeslib.ndpointer(np.float64),np.ctypeslib.ndpointer(np.float64)]
 one=ctypes.c_int(1)
def check_native(x):
 a=np.asfortranarray(x);e=np.zeros(1);g=np.zeros(9);d=np.zeros(9)
 native(a,ctypes.byref(one),e,g,d)
 return e[0],g.reshape(3,3).T
def distances(x):return np.array([np.linalg.norm(x[i]-x[j]) for i,j in [(0,1),(1,2),(0,2)]])
def pes(x):
 vec=np.array([x[0]-x[1],x[1]-x[2],x[0]-x[2]])
 r=np.sqrt((vec*vec).sum(axis=1))
 dr=np.empty(3);st=.000004
 for i in range(3):
  a=r[i];r[i]=a+st;high=surface(r);r[i]=a-st;low=surface(r);r[i]=a;dr[i]=(high-low)/(2*st)
 ca,ab,cb=vec*(dr/r)[:,None]
 return surface(r),np.array([ca+cb,ab-ca,-cb-ab])
# u Angstrom²/fs² → eV, and eV/particle → kJ/mol.
u=physical_constants['atomic mass constant'][0]
mass=np.array([34.968852682,1.00782503223,1.00782503223])[:,None]*u*1e10/elementary_charge
factor=elementary_charge*Avogadro/1000
mH2=mass[1:].sum(); mCl=mass[0,0]; mu=mH2*mCl/mass.sum()

def coord(a,b):
 return np.array([[0.,0.,0.],[-a,0.,0.],[-a-b,0.,0.]])
def grad_ab(ab):
 _,g=pes(coord(*ab))
 return [-g[1,0]-g[2,0],-g[2,0]]
ts=root(grad_ab,[1.43,.95])
assert ts.success
if __name__=='__main__':
 print('transition state',ts.x,'E kJ/mol',surface(distances(coord(*ts.x)))*factor)
 for y in [coord(5.,.74127),coord(1.45,.94),coord(1.2732,8.),np.array([[0.,0,0],[-1.3,.32,.2],[-1.9,-.3,0.]])]:
  e,g=pes(y)
  if native:
   z,d=check_native(y)
   print(round(e*factor,5),'abs Δ',abs(e-z),np.max(abs(g-d)))
   assert abs(e-z)<1e-8 and np.max(abs(g-d))<2e-5,(g,d)
def simulate(kinetic=50.,tilt=0.,impact=0.,R=4.9,end=89.,export=False):
 h=.5*.74127/.52917706*.529177211
 q=math.radians(tilt);ds=np.array([h*math.cos(q),h*math.sin(q),0])
 m=np.array([-R,impact,0])
 x=np.array([np.zeros(3),m+ds,m-ds])
 x-=(x*mass).sum(axis=0)/mass.sum()
 vrel=math.sqrt(2*kinetic/(factor*mu))
 v=np.array([[0.,0.,0.],[vrel,0,0],[vrel,0,0]])
 v-=(v*mass).sum(axis=0)/mass.sum()
 def rhs(t,y):
  e,g=pes(y[:9].reshape(3,3))
  return np.r_[y[9:],(-g/mass).ravel()]
 t=np.arange(0,end+.000001,.2)
 sol=solve_ivp(rhs,(0,end),np.r_[x.ravel(),v.ravel()],method='DOP853',rtol=2e-11,atol=2e-13,max_step=.6,t_eval=t)
 assert sol.success
 points=sol.y[:9].T.reshape(-1,3,3);vel=sol.y[9:].T.reshape(-1,3,3)
 energy=factor*np.array([surface(distances(z)) for z in points])
 K=factor*.5*(mass*vel**2).sum(axis=(1,2))
 delta=np.max(np.abs(energy+K-(energy[0]+K[0])))
 cm=np.max(abs((points*mass).sum(axis=1)/mass.sum()))
 ang=np.cross(points,vel*mass).sum(axis=1)
 mom=(vel*mass).sum(axis=1)
 dr=np.array([distances(z) for z in points])
 print('E',kinetic,'angle',tilt,'b',impact,'ΔE','%.3g'%delta,'peak V',round(energy.max(),2),'end r',dr[-1].round(2),'max displacement',np.abs(points).max().round(2))
 if not export:return
 check=dict(totalEnergyError=float(delta),momentumError=float(np.max(np.abs(mom-mom[0]))),centerOfMassError=float(cm),angularMomentumError=float(np.max(abs(ang-ang[0]))))
 assert delta<.00001 and max(check.values())<.00001
 if native:
  refE=[];refG=[]
  for z in points:
   e0,g0=check_native(z);refE.append(e0);refG.append(np.max(np.abs(g0-pes(z)[1])))
  assert np.max(abs(energy-np.array(refE)*factor))<.00001 and max(refG)<1e-5
  check.update(refEnergyError=float(np.max(abs(energy-np.array(refE)*factor))),refGradientError=float(max(refG)))
 record=[]
 for i,z in enumerate(points):
  record.append([*[round(float(r),6) for r in z[:,:2].ravel()],round(float(energy[i]),6),round(float(K[i]),6)])
 return dict(kinetic=kinetic,tilt=tilt,impact=impact,frames=record,checks=check,step=.2,pivot=int(np.argmin(np.linalg.norm(dr[:,:2]-ts.x,axis=1))))
if __name__=='__main__' and not os.getenv('FINAL'):
 for k in [15,30,40,50,60,75,100]:
  simulate(k)
 for q in [12,27,48,65,90]:
  simulate(65,q)
 for b in [.25,.5,.75,1.25]:
  simulate(65,0,b)

if __name__=='__main__' and os.getenv('FINAL'):
 if not native:print("Reference Fortran surface not loaded. Run tools/setup_reference.py before final verification.")
 eps=1e-5
 H=np.array([(np.array(grad_ab(ts.x+e))-np.array(grad_ab(ts.x-e)))/(2*eps) for e in np.eye(2)*eps])
 eigen=np.linalg.eigvalsh(H)
 assert eigen[0]<0<eigen[1]
 results=[]
 for k,q,b,end,react in [(50,0,0,90,True),(50,55,0,90,True),(50,90,0,90,False),(20,0,0,140,False),(50,0,1.35,93,False)]:
  r=simulate(k,q,b,end=end,export=True)
  d=distances(np.array(r['frames'][-1][:6]).reshape(3,2))
  if react:assert d[0]<1.5 and d[1]>3
  else:assert d[0]>2.7 and d[1]<.92
  r['react']=react;results.append(r)
 report={k:v for k,v in results[0]['checks'].items()}
 out=dict(ts=ts.x.tolist(),pes=surface(distances(coord(*ts.x)))*factor,masses=(mass.flatten()*elementary_charge/(u*1e10)).tolist(),modes=results,model='ClH2_LEPS_ALTG1_1996')
 Path('src/paths.json').write_text(json.dumps(out,separators=(',',':')))
 Path('work/motion-audit.json').write_text(json.dumps(dict(ts=out['ts'],energy=out['pes'],hessian=eigen.tolist(),checks=[{k:v for k,v in q.items() if k!='frames'} for q in results]),indent=2))
 print('frames',sum(len(q['frames']) for q in results))
