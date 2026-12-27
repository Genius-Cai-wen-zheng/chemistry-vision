"""Independent, offline analysis of actual marked atoms, graph and stereochemistry."""
from pathlib import Path
from collections import defaultdict
from rdkit import Chem
from rdkit.Geometry import Point3D
import json,itertools
D=Path('work/organic-routes')
M={m['id']:m for m in json.load(open('src/models.json'))}
R=json.load(open('src/organic-data.json'))
used={s['id'] for r in R for s in r[6]['species'] if 'id' in s}
def rebuild(m):
 rw=Chem.RWMol()
 xyz=Chem.Conformer(len(m['atoms']))
 xyz.Set3D(True)
 for i,(el,x,y,z) in enumerate(m['atoms']):
  atom=Chem.Atom(el);atom.SetNoImplicit(True)
  rw.AddAtom(atom);xyz.SetAtomPosition(i,Point3D(x,y,z))
 bt={1:Chem.BondType.SINGLE,1.5:Chem.BondType.AROMATIC,2:Chem.BondType.DOUBLE,3:Chem.BondType.TRIPLE}
 for i,j,n in m['bonds']:rw.AddBond(i,j,bt[n])
 # The renderer encodes a nitro group as N(=O)–O. Supply the implied formal charges before valence checks.
 for a in rw.GetAtoms():
  if a.GetSymbol()=='N' and sum(b.GetBondTypeAsDouble() for b in a.GetBonds())==4:
   oxy=[o for o in a.GetNeighbors() if o.GetSymbol()=='O' and o.GetDegree()==1 and rw.GetBondBetweenAtoms(a.GetIdx(),o.GetIdx()).GetBondTypeAsDouble()==1]
   assert len(oxy)==1
   oxy[0].SetFormalCharge(-1);a.SetFormalCharge(1)
 if m['id']=='CO':
  for a in rw.GetAtoms():a.SetFormalCharge(-1 if a.GetSymbol()=='C' else 1)
 rw.AddConformer(xyz)
 mol=rw.GetMol()
 Chem.SanitizeMol(mol)
 Chem.AssignStereochemistryFrom3D(mol,0,True)
 Chem.AssignStereochemistry(mol,cleanIt=True,force=True)
 return mol
graphs={k:rebuild(M[k]) for k in sorted(used)}
errors=[];stereo=[]
for k,mol in graphs.items():
 s=M[k]['smiles']
 ref=Chem.MolFromSmiles(s)
 mine=Chem.RemoveHs(mol)
 ref_iso=Chem.MolToSmiles(ref,True);mine_iso=Chem.MolToSmiles(mine,True)
 if mine_iso!=ref_iso: errors.append((k,'3D vs SMILES',mine_iso,ref_iso))
 if any(c in ref_iso for c in ('@','/','\\')):
  atoms=Chem.FindMolChiralCenters(mol,includeUnassigned=True,useLegacyImplementation=False)
  bonds=[(b.GetBeginAtomIdx(),b.GetEndAtomIdx(),str(b.GetStereo()))for b in mol.GetBonds()if b.GetStereo()!=Chem.BondStereo.STEREONONE]
  stereo.append((k,M[k]['name'],mine_iso,ref_iso,atoms,bonds))
(D/'stereo.json').write_text(json.dumps(stereo,ensure_ascii=False,indent=2))
print(len(used),'coordinate graphs rebuilt,',len(stereo),'stereospecific compounds, mismatches',errors)
# Independent substructure queries, including the explicit hydrogen atoms.
# SMARTS positions identify which atoms are expected to be lit, e.g.
# C(=O)OH matches C, O, O, H while the alcohol highlights just O and H.
rules={
 '碳碳双键':'[#6]=[#6]', '碳碳三键':'[#6]#[#6]', '碳碳单键':'[#6]-[#6]',
 '碳卤键':'[#6]-[F,Cl,Br,I]', '氯原子':'Cl', '碳原子':'[#6]', '碳骨架':'[#6]',
 '酚羟基':('c-O-[#1]',[1,2]), '醇羟基':('[CX4]-O-[#1]',[1,2]),
 '醛基':'C(=O)-[#1]', '羰基':'C=O', '酮羰基':('[#6]-C(=O)-[#6]',[1,2]),
 '羧基':'C(=O)-O-[#1]', '酯基':('C(=O)-O-[#6]',[0,1,2]), '内酯基':'[#6;R](=O)~[#8;R]',
 '甲基':'C(-[#1])(-[#1])-[#1]', '碳氮三键':'C#N', '氰基':'C#N',
 '环氧基':'C1-C-O-1', '苯环':'c1ccccc1', '硝基':'[N+](=O)-[O-]', '磺酸基':'S(=O)(=O)-O-[#1]',
 '六元碳环':'C1CCCCC1', '乙基':'C(-[#1])(-[#1])-C(-[#1])(-[#1])-[#1]',
 '氨基':'N(-[#1])-[#1]', '醚键':'[CX4]-O-[CX4]',
 '手性碳':None, '半缩醛羟基':('[O;R]-[C;R]-[O;!R]-[#1]',[2,3]),
 '糖苷桥氧':('[C;R]-[O;!R]-[C;R]',[1]),
 'α-碳与α-氢':('[#1]-[C;X4]-C(=O)-O-[#1]',[0,1]),
 '酸酐基':'O=C-O-C=O', '酰胺基':'O=C-N(-[#1])-[#1]', '肽键':'O=C-N-[#1]',
 '活泼亚甲基':('N#C-C(-[#1])(-[#1])-C(=O)-O',[2,3,4]),
 '邻位碳氢键':('O-c:c-[#1]',[2,3]),
 '邻、对位碳氢键':('O-c:c(-[#1]):c:c-[#1]',[2,3,5,6]),
}
def query(mol,key):
 spec=rules[key]
 if spec is None:
  return {n for n,v in Chem.FindMolChiralCenters(mol,includeUnassigned=False,useLegacyImplementation=False)}
 if isinstance(spec,str):spec=(spec,None)
 q,sel=spec
 pattern=Chem.MolFromSmarts(q)
 assert pattern is not None,q
 return {a for hit in mol.GetSubstructMatches(pattern,uniquify=False) for n,a in enumerate(hit) if not sel or n in sel}
seen=set(); bad=[]; count=0; arom=0
for i,row in enumerate(R):
 d=row[6]
 if any((s.get('id') and graphs[s['id']].HasSubstructMatch(Chem.MolFromSmarts('c1ccccc1'))) or s['key'] in ('PSS','PS','ABS','SAN','PPTA','PET','PETbisOH','PPhLA','PF') for s in d['species']):
  arom+=1
  assert '凯库勒' in d['scope'],(i,row[0])
 for s in d['species']:
  if not s.get('mark'):continue
  count+=1
  key=s['id'],s['mark']
  seen.add(key)
  got=query(graphs[key[0]],key[1])
  if got!=set(s['focus']):bad.append((key,got,s['focus']))
print(len(seen),'distinct model-marker pairs,',count,'marked terms,',arom,'routes containing a benzene ring, invalid atom sets',bad)
assert not bad and not errors
