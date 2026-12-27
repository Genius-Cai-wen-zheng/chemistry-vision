"""Independent RK45 integration of the ChemPotPy Fortran G3 gradient.
No imports of the original integration script, simulator, or recorder."""
import ctypes as ct,math, json, os
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.constants import physical_constants, electron_volt, Avogadro
from decode import data,ref,folder
u=physical_constants['atomic mass constant'][0]
E=electron_volt*Avogadro/1e3
m=np.array([[34.968852682],[1.00782503223],[1.00782503223]]) * (u*1e10/electron_volt)
P=ct.CDLL(str(Path(os.environ.get('G3_REFERENCE','work/potential/clh2.so')).resolve())).pes_
P.restype=None
P.argtypes=[np.ctypeslib.ndpointer(np.float64,flags='F_CONTIGUOUS'),ct.POINTER(ct.c_int)]+[np.ctypeslib.ndpointer(np.float64)]*3
grad=ct.c_int(1)
e=np.zeros(1);g=np.zeros((3,3),order='F');d=np.zeros(9)
def pes(x):
 P(np.asfortranarray(x),ct.byref(grad),e,g,d)
 return e[0],g
def rhs(t,y):
 z=y[:9].reshape((3,3))
 _,grad=pes(z)
 return np.concatenate((y[9:],(-grad/m).ravel()))
def run(i,meta):
 mode=ref['modes'][i];f=np.array(mode['frames']);n=len(f)
 assert len(meta['frames'])==n and mode['step']==.2
 assert (mode['kinetic'],mode['tilt'],mode['impact'],mode['react'])==[(50,0,0,True),(50,55,0,True),(50,90,0,False),(20,0,0,False),(50,0,1.35,False)][i]
 # Set up initial COM positions and momenta in the lab frame with stationary hydrogen.
 a=math.radians(mode['tilt']);r=.74127*.529177211/.52917706
 z=np.array([[4.9,-mode['impact'],0],[.5*r*math.cos(a),.5*r*math.sin(a),0],[-.5*r*math.cos(a),-.5*r*math.sin(a),0]])
 z-=np.average(z,axis=0,weights=m[:,0])
 v=np.zeros((3,3));v[0,0]=-math.sqrt(2*mode['kinetic']/E*(1/m[0,0]+1/(2*m[1,0])))
 v-=np.average(v,axis=0,weights=m[:,0]);t=np.arange(n)*.2
 sol=solve_ivp(rhs,(0,t[-1]),np.concatenate((z.ravel(),v.ravel())),method='RK45',t_eval=t,rtol=2.e-12,atol=7e-15,max_step=.125)
 assert sol.success
 q=sol.y[:9].T.reshape((-1,3,3));v=sol.y[9:].T.reshape((-1,3,3))
 u=np.array([pes(y)[0]*E for y in q]);kin=.5*E*np.sum(m*v*v,axis=(1,2));total=kin+u
 drift=np.ptp(total);mom=(v*m).sum(axis=1);am=np.cross(q,m*v).sum(axis=1)
 qp=f[:,:6].reshape((-1,3,2));delta=abs(q[:,:,:2]-qp).max()
 errU=abs(f[:,6]-u).max();errK=abs(f[:,7]-kin).max()
 srcV=np.array([pes(np.pad(zz,((0,0),(0,1))))[0]*E for zz in qp])
 assert np.max(abs(srcV-f[:,6]))<.0005
 assert delta<.00001 and max(errU,errK)<.0005
 assert drift<.000005 and np.ptp(am,axis=0).max()<1.e-7 and abs(mom).max()<1.e-7
 d1=np.linalg.norm(qp[:,0]-qp[:,1],axis=1)*100
 d2=np.linalg.norm(qp[:,1]-qp[:,2],axis=1)*100
 d3=np.linalg.norm(qp[:,0]-qp[:,2],axis=1)*100
 if mode['react']:
  assert d1[-1]<145 and d2[-1]>300 and d3[-1]>300
 else:
  assert d1[-1]>350 and d3[-1]>300 and d2.max()<90
 # Recompute every formatted reading. JS and Python agree except rare binary midpoints.
 maxvalerr=[0.]*5
 for j,(clock,phase,r1,r2,U,K,T) in enumerate(meta['frames']):
  assert clock.removeprefix('模拟时间　')==f'{t[j]:.1f} / {t[-1]:.0f} fs'
  assert phase==('接近　H₂ + Cl·'if j<mode['pivot']-36 else '碰撞区' if j<=mode['pivot']+40 else '交换后　HCl + H·' if mode['react'] else '散射后　H₂ + Cl·')
  for ix,(s,y) in enumerate(zip([r1,r2,U,K,T],[d1[j],d2[j],f[j,6],f[j,7],f[j,6]+f[j,7]])):
   err=abs(float(s.split()[0])-y)
   assert err<(.0500001 if ix<2 else .0050001),(i,j,ix,s,y,err)
   maxvalerr[ix]=max(maxvalerr[ix],float(err))
 out=dict(n=n,maxPosErrA=float(delta),replayDriftKJmol=float(drift),maxPotErrKJmol=float(errU),maxKinErrKJmol=float(errK),maxStoredCoordPotErr=float(abs(srcV-f[:,6]).max()),maxLinearMomErr=float(abs(mom).max()),maxAngularMomErr=float(np.ptp(am,axis=0).max()),displayErrors=maxvalerr)
 print(i,out,flush=True)
 choose=sorted({0,n-1,mode['pivot'],int(u.argmax()),int(kin.argmin()),int(d1.argmin()),int(d2.argmax()),int(d3.argmin()),*range(mode['pivot']-40,mode['pivot']+55,10),*range(300,n,50)})
 for j in choose:
  print('  %3d %5.1f   CA %5.1f AB %5.1f CB %5.1f  U %5.2f  K %5.2f A-B %6.1f°  A (%5.2f,%5.2f) B (%5.2f,%5.2f)'%(j,t[j],d1[j],d2[j],d3[j],u[j],kin[j],np.rad2deg(np.arctan2(*(qp[j,1]-qp[j,2])[::-1])),*qp[j,1],*qp[j,2]),flush=True)
 return out
if __name__=='__main__':
 results={slug:run(int(slug[-1])if slug[-1].isdigit()else 0,meta)for slug,a,k,meta,f in data()if slug.startswith('motion')}
 (folder/'g3.json').write_text(json.dumps(results,indent=2))
