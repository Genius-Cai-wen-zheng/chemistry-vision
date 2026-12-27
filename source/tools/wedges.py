"""Independent signed volumes. Atom indices are in PubChem 68911 order.
The 2D points are approximate coordinates on the enlarged p114 Fig 3-1-1,
positive screen y means *down*. The arrow depths encode stereochemical
direction only. No physical angle or distance is inferred from the page.
"""
from rdkit import Chem
import numpy as np
pc=Chem.SDMolSupplier('work/research/artemether.sdf',removeHs=False)[0]
Chem.RemoveStereochemistry(pc)
Chem.AssignStereochemistryFrom3D(pc)
print(Chem.MolToInchiKey(pc))
print(Chem.FindMolChiralCenters(pc))
points=np.array([[174,113],[142,123],[175,165],[162,88],[203,220],[203,117],[203,84],[231,133],[231,66],[174,134],[260,116],[231,166],[185,59],[260,83],[132,90],[151,62],[203,184],[230,43],[253,181],[110,84],[169,233]])
H=lambda n:next(x.GetIdx()for x in pc.GetAtomWithIdx(n).GetNeighbors()if x.GetSymbol()=='H')
wedges={5:{0:-1},6:{H(6):-1},7:{H(7):-1},8:{17:-1},9:{2:-1},11:{18:1},14:{19:1,3:-1},16:{4:1}}
def sense(x):
 a,b,c,d=np.asarray(x)
 return int(np.sign(np.linalg.det([a-d,b-d,c-d])))
conf=pc.GetConformer()
for i,edges in wedges.items():
 ids=[x.GetIdx()for x in pc.GetAtomWithIdx(i).GetNeighbors()]
 def from_drawing(k):
  if k<len(points):x,y=points[k]
  elif i in (6,7):x,y={6:[202,63],7:[250,144]}[i]
  else:x,y=points[i]
  return [x,-y,edges.get(k,0)]
 book=sense([from_drawing(k)for k in ids])
 file=sense([list(conf.GetAtomPosition(k))for k in ids])
 print(i,ids,edges,book,file,'OK'if book==file else 'WRONG')
 assert book!=0 and book==file,(i,book,file)
