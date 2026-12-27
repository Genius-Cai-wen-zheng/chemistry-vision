import numpy as np,json
from scipy.spatial.transform import Rotation
sphere_radii=dict(H=.294,C=.467,O=.426,N=.446,B=.443,F=.393,Cl=.52,P=.54,S=.54,Br=.572,I=.645,Si=0.554,Ge=0.575,Sn=0.63,Se=0.568,Te=0.613,As=0.575,Sb=0.618,Hg=0.638)
models=json.load(open('src/models.json'))
for m in models:
 p=np.array([a[1:] for a in m['atoms']]);p-=.5*(p.max(axis=0)+p.min(axis=0))
 r=np.array([sphere_radii[a[0]] for a in m['atoms']])
 if m['id'] in ['C60','H2O','H2S','CO2','C2H2','BF3','SF6','C2H4','C6H6','HCHO','NH3'] or len(p)==2:continue
 angles=Rotation.random(4400,random_state=2);q=p@np.transpose(angles.as_matrix(),[0,2,1]);v=q[:,:,:2]
 i,j=np.triu_indices(len(p),1)
 d=np.linalg.norm(v[:,i]-v[:,j],axis=2)/(r[i]+r[j])
 importance=np.where((r[i]>.3)&(r[j]>.3),1.55,1)
 s=-np.sum(np.maximum(1.23-d,0)**2*importance,axis=1)*5
 w,h=(np.max(np.abs(v)+r[None,:,None],axis=1).T)
 s-=np.abs(w/h-1.55)*.38
 for i,j,b in m['bonds']:
  if b==2:
   s-=1.6*(q[:,i,2]-q[:,j,2])**2
  if i==0 and j==1 and m['id']=='CH3CH2OH':
   s+=.15*(v[:,1,0]-v[:,0,0])+0.32*v[:,1,1]+.26*v[:,2,0]
 k=s.argmax();m['pose']=angles[k].as_quat().round(7).tolist()
def xyz(m):return np.array([a[1:]for a in m['atoms']])
def matrix(m):return Rotation.from_quat(m['pose']).as_matrix()
def put(m,A):
 assert np.linalg.det(A)>.99999
 m['pose']=Rotation.from_matrix(A).as_quat().round(7).tolist()
def coord(x,y):
 x=x/np.linalg.norm(x);y=y-x*np.dot(x,y);y=y/np.linalg.norm(y)
 return np.array([x,y,np.cross(x,y)])
def az(x,y=0,z=0):return Rotation.from_euler('xyz',[x,y,z]).as_matrix()
codes={m['id']:m for m in models}
for key in ['cis2butene','trans2butene']:
 m=codes[key]; Z=xyz(m)
 i,j,_=next(b for b in m['bonds']if b[2]==2)
 k=next(a+b-i for a,b,t in m['bonds'] if i in [a,b] and j not in [a,b] and m['atoms'][a+b-i][0]=='C')
 A=coord(Z[j]-Z[i],Z[k]-Z[i])
 put(m,az(-.31,.12,-.06)@A)
for key in ['O3','SO2','SO3','NO2','N2O4','HClO','CS2','HNO3','C60']:
 m=codes[key];z=xyz(m);z-=z.mean(axis=0)
 if key=='C60':
  center=z[m['marks'][0]['atoms']].mean(axis=0)
  u=coord(center,np.array([1,0,0])); A=np.array([u[1],u[2],u[0]])
  put(m,az(.16,.28,.08)@A);continue
 _,s,u=np.linalg.svd(z)
 if np.linalg.det(u)<0:u[2]*=-1
 if s[1]>.05:
  ix={'HClO':0,'NO2':1,'O3':1,'SO2':1,'SO3':1}.get(key,0)
  if (u@z[ix])[1]>0:u[1:3]*=-1
 put(m,az(.22,-.18,.075)@u)
from rdkit import Chem
for key in 'halogen glyceraldehyde alanine lactic methylButanol 2butanol trimethylpentane223 secButylbenzene dibromopropane dichloropropane halothane methylbutanal2 lactonitrile aldol alphaChloropropanoic epichlorohydrin hydroxyphenylPropionic propyleneCarbonate butyleneCarbonate'.split():
 a=codes[key+'S'];b=codes[key+'R']
 def read(k):return Chem.SDMolSupplier('work/research/'+k['id']+'.sdf',removeHs=False)[0]
 A=read(a);B=read(b)
 pairs=B.GetSubstructMatch(A,useChirality=False)
 assert len(pairs)==len(a['atoms'])
 # Two PubChem optimized conformers may have different torsions. In a
 # demonstration comparing enantiomers, use the same conformation reflected.
 mirror=np.diag([-1.,1.,1.])
 reflected=xyz(a)@mirror
 assert len(set(pairs))==len(pairs)
 assert all(a['atoms'][i][0]==b['atoms'][j][0] for i,j in enumerate(pairs))
 ref=Chem.Mol(B)
 Chem.RemoveStereochemistry(ref)
 for i,j in enumerate(pairs):
  b['atoms'][j][1:]=reflected[i].tolist()
  ref.GetConformer().SetAtomPosition(j,reflected[i])
 Chem.AssignStereochemistryFrom3D(ref,replaceExistingTags=True)
 Chem.AssignStereochemistry(ref,force=True,cleanIt=True)
 assert [c for i,c in Chem.FindMolChiralCenters(ref)]==['R']
 assert Chem.MolToInchiKey(ref)==Chem.MolToInchiKey(B)==b['inchiKey']
 put(b,mirror@matrix(a)@mirror)
 b['reflection']={'model':a['id'],'url':a['url'],'from':a['source'],'identity':b.get('reflection',{}).get('identity',b['source'])}
 b['source']='镜像构象 · 基于 '+a['source']
 delta=xyz(a)@matrix(a).T@mirror-xyz(b)[list(pairs)]@matrix(b).T
 assert np.max(np.abs(delta))<1e-6
 print('mirror',key,Chem.FindMolChiralCenters(ref),np.max(np.abs(delta)))
for group in [['glucoseA','glucoseB'],['oXylene','mXylene','pXylene']]:
 if group[0]=='glucoseA':
  for name in group:
   m=codes[name];mol=Chem.SDMolSupplier('work/research/'+name+'.sdf',removeHs=False)[0]
   ring=mol.GetRingInfo().AtomRings()[0]
   Z=xyz(m);center=Z[list(ring)].mean(axis=0)
   a=next(a['atoms'][0] for a in m['marks'] if a['name']=='异头碳')
   b=next(i for i in ring if m['atoms'][i][0]=='O')
   normal=coord(Z[a]-center,Z[b]-center)
   put(m,az(1.,-.05,.04)@normal)
 else:
  for name in group:
   m=codes[name];ring=m['rings'][0];Z=xyz(m);center=Z[ring].mean(axis=0)
   out=next(i for i,k in enumerate(m['atoms'])if k[0]=='C'and i not in ring)
   normal=coord(Z[out]-center,Z[ring[1]]-center if abs(np.dot((Z[out]-center)/np.linalg.norm(Z[out]-center),Z[ring[1]]-center))<1.2 else Z[ring[2]]-center)
   put(m,az(.3,-.12,.95)@normal)
# Rotate around a chosen horizontal teaching axis to keep side groups
# legible in a static image. Only the camera moves, never the coordinates.
def clear_view(m,A,roll=1.,yaw=.34):
 Z=xyz(m)
 r=np.array([sphere_radii[a[0]] for a in m['atoms']])
 a=np.linspace(-roll,roll,39)
 b=np.linspace(-yaw,yaw,11)
 tilts=np.array([[i,j,0.]for i in a for j in b])
 q=Rotation.from_euler('xyz',tilts).as_matrix()@A
 v=(Z@np.transpose(q,[0,2,1]))[:,:,:2]
 i,j=np.triu_indices(len(r),1)
 d=np.linalg.norm(v[:,i]-v[:,j],axis=2)/(r[i]+r[j])
 heavy=(r[i]>.3)&(r[j]>.3)
 w,h=(np.max(v+r[None,:,None],axis=1)-np.min(v-r[None,:,None],axis=1)).T
 loss=np.sum(np.maximum(1.1-d,0)**2*np.where(heavy,6.,1.),axis=1)
 loss+=10*np.maximum(1.05-d[:,heavy].min(axis=1),0)**2
 loss+=.08*tilts[:,0]**2+.28*tilts[:,1]**2+.10*np.maximum(1.35-w/h,0)**2
 return q[loss.argmin()]
# Double-bond pairs are easier to compare with both C=C axes near the
# horizontal. Pick the substituent on the less substituted end first.
for name in ['dichloroethene','dibromoethene','hexene2','hexene3','methylpentene42','ethylhexene32',
             'butenediCl','buteneDiol','pentadiene','butenoic','crotonaldehyde',
             'oCoumaric','oCoumaraldehyde','butenedioic']:
 for suffix in ('Z','E'):
  key=name+suffix if name!='butenedioic' else ('maleic' if suffix=='Z' else 'fumaric')
  m=codes[key];Z=xyz(m)
  def around(i,j):return [p+q-i for p,q,n in m['bonds'] if i in [p,q] and j not in [p,q] and m['atoms'][p+q-i][0]!='H']
  i,j=next((i,j) for i,j,b in m['bonds'] if b==2 and m['atoms'][i][0]==m['atoms'][j][0]=='C' and around(i,j) and around(j,i))
  if len(around(i,j))>len(around(j,i)):i,j=j,i
  k=around(i,j)[0]
  # For inequivalent groups, consistently put methyl or aldehyde/acid at left.
  if name in ('methylpentene42','hexene2','pentadiene','butenoic','crotonaldehyde'):
   if len(around(k,i)):i,j=j,i;k=around(i,j)[0]
  elif name in ('oCoumaric','oCoumaraldehyde') and k in m['rings'][0]:i,j=j,i;k=around(i,j)[0]
  A=coord(Z[j]-Z[i],Z[k]-Z[i])
  put(m,az(0.,0.,-.03)@clear_view(m,A,1.2,.50))
for key in ['oHydroxybenzaldehyde','pHydroxybenzaldehyde','oCresol','mCresol','pCresol',
            'tribromoPhenol','oNitrotoluene','pNitrotoluene','methylSalicylate','mHydroxybenzoate','mHydroxybenzoic']:
 m=codes[key];Z=xyz(m)
 ring=m['rings'][0];center=Z[ring].mean(axis=0)
 if key.endswith('Nitrotoluene'):out=next(i for i,a in enumerate(m['atoms']) if a[0]=='C' and i not in ring)
 else:out=next(i for a in m['marks'] if a['name']=='酚羟基'for i in a['atoms'] if m['atoms'][i][0]=='O')
 y=Z[out]-center
 side=next(i for i,a in enumerate(m['atoms'])if i not in ring and i!=out and a[0]in ['C','Br','N'])
 x=Z[side]-center
 if np.linalg.norm(np.cross(x,y))<1.:x=max((Z[j]-center for j in ring),key=lambda x:np.linalg.norm(np.cross(x,y)))
 A=coord(y,x)
 put(m,az(.15,-.12,.015)@np.array([A[1],A[0],-A[2]]))
# Keep the shape of small pyramidal and angular hydrides clear.
for key in ['H2Se','H2Te','PH3','PCl3','AsH3','SbH3','NF3','ClO2','NOCl','COCl2','HCN','HNO2','P4','HgCl2']:
 m=codes[key];Z=xyz(m)
 if key in ['H2Se','H2Te','NOCl','ClO2']:
  j=1 if key in ['NOCl','ClO2']else 0;i=1-j;k=2
  A=coord(Z[i]-Z[k],Z[j]-(Z[i]+Z[k])*.5)
  put(m,az(.13,-.12,.0)@A)
 elif key in ['HCN','HgCl2']:
  i,j=[0,2]if key=='HgCl2'else [2,1]
  A=coord(Z[j]-Z[i],np.array([0.,1.,0.]))
  put(m,az(.09,-.12,.0)@A)
 elif key=='COCl2':
  put(m,az(.16,.04,.0)@coord(Z[3]-Z[2],Z[0]-Z[1]))
 elif key=='HNO2':
  put(m,az(.18,-.13,.06)@coord(Z[2]-Z[3],Z[1]-Z[0]))
 elif key=='P4':put(m,az(.51,.13,.09)@coord(Z[3]-Z[2],Z[0]-Z[1:].mean(axis=0)))
 else:
  y=Z[0]-Z[1:].mean(axis=0)
  A=coord(Z[2]-Z[3],y)
  if (A@(Z[1]-Z[0]))[2]>0:A[::2]*=-1
  put(m,az(-.45,.08,.02)@A)
for key in ['oleic','elaidic','linoleic','palmitic','stearic','hexadecane']:
 m=codes[key];Z=xyz(m)
 c=[i for i,a in enumerate(m['atoms']) if a[0]=='C']
 _,i,j=max((np.linalg.norm(Z[i]-Z[j]),i,j)for i in c for j in c if i<j)
 if key!='hexadecane':
  head=next(i for a in m['marks']if a['name']=='羧基'for i in a['atoms'] if i in c)
  if np.linalg.norm(Z[j]-Z[head])<np.linalg.norm(Z[i]-Z[head]):i,j=j,i
 x=Z[j]-Z[i]
 y=max((Z[i]-Z[k]for k in c),key=lambda a:np.linalg.norm(np.cross(a,x)))
 if key in ['hexadecane','palmitic']:put(m,az(.25,-.05,.02)@coord(x,y))
 else:put(m,az(0.,0.,.02)@clear_view(m,coord(x,y),1.5,.20))
for key in ['HBr','HI']:
 m=codes[key];Z=xyz(m)
 put(m,az(.06,.08,-.04)@coord(Z[0]-Z[1],np.array([0.,1.,0.])))
for key in ['GeH4','SnH4']:
 put(codes[key],matrix(codes['SiH4']))
# Orient long molecules along the screen and leave their terminal groups visible.
for key in ['retinol','retinal','bisDemethoxycurcumin',
            'pentadecylcatechol4','diphenylbutadiene','BHET','benzylbenzoate','alanineDipep',
            'diethyleneGlycol','triethyleneglycol']:
 m=codes[key];Z=xyz(m)
 heavy=[i for i,a in enumerate(m['atoms']) if a[0]!='H']
 if key in ('retinol','retinal'):
  head=next(i for i in heavy if m['atoms'][i][0]=='O')
  x=Z[heavy].mean(axis=0)-Z[head]
 else:
  _,i,j=max((np.linalg.norm(Z[i]-Z[j]),i,j)for i in heavy for j in heavy if i<j)
  x=Z[j]-Z[i]
 center=Z[heavy].mean(axis=0)
 y=max((Z[k]-center for k in heavy),key=lambda a:np.linalg.norm(np.cross(a,x)))
 put(m,clear_view(m,coord(x,y),1.55,.64))
# Compact flexible molecules can hide the sulfur or ester oxygens.
# Weight separation of non-H atoms first, then rotate within the image plane.
for key in ['glutathione','dibutylphthalate','cyclopropane','cyclobutane']:
 m=codes[key];Z=xyz(m)
 r=np.array([sphere_radii[a[0]]for a in m['atoms']])
 ii,jj=np.triu_indices(len(r),1)
 important=(r[ii]>.3)&(r[jj]>.3)
 best=float('inf')
 for t in range(12 if key in ['glutathione','dibutylphthalate']else 3):
  angles=Rotation.random(900,random_state=t+1).as_matrix()
  v=(Z@np.transpose(angles,[0,2,1]))[:,:,:2]
  d=np.linalg.norm(v[:,ii]-v[:,jj],axis=2)/(r[ii]+r[jj])
  weight=np.where(important,16.,1.)
  loss=np.sum(np.maximum(1.12-d,0)**2*weight,axis=1)
  loss+=22*np.maximum(1.1-d[:,important].min(axis=1),0)**2
  if key in ['cyclopropane','cyclobutane']:loss+=30*np.maximum(1.24-d[:,important].min(axis=1),0)**2
  u=loss.argmin()
  if loss[u]<best:best=loss[u];B=angles[u]
 heavy=Z[r>.3]@B.T
 # Long axis horizontal.
 _,_,v=np.linalg.svd(heavy[:,:2]-heavy[:,:2].mean(axis=0))
 put(m,az(0.,0.,-np.arctan2(v[0,1],v[0,0]))@B)
# Classroom views tested at the interactive size. Keep carbon outlines and all hydrogen centres visible.
for m in models:
 if m['id']=='S8':m['pose']=[0.80873976, -0.0211776, 0.01538642, 0.58758383]
 if m['id']=='hexene3Z':m['pose']=[.07926638,-.30067371,.94320407,-.11695403]
 if m['id']=='hexene3E':m['pose']=[.24132401,.88057196,-.3858978,-.13205541]
 if m['id']=='hexadecane':m['pose']=[-0.3418162,-0.0232149,0.9393317,-0.0166945]
 if m['id']=='cyclobutane':m['pose']=[0.3321242,-0.2112606,0.4933835,0.7756514]
 if m['id']=='sucrose':m['pose']=[-0.0242231,0.0066663,0.8228937,-0.5676396]
json.dump(models,open('src/models.json','w'),ensure_ascii=False,separators=(',',':'))
