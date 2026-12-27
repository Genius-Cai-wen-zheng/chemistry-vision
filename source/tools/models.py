from structure import *
from rdkit import Chem
from rdkit.Chem import AllChem,rdMolDescriptors
import math, itertools,csv
from pathlib import Path
from collections import Counter
from lxml import html
allx={x['f']:x for x in json.load(open('work/geoms.json')) if x}
meta="""CH3CH2OH CCO 453 醇 先找到羟基。绕碳碳单键旋转可改变构象，两个碳原子周围都近似四面体。 羟基
CH4 C 449 正四面体形 四个氢位于正四面体的顶点，碳位于中心。比较任意两个碳氢键之间的夹角。 非极性
H2O O 457 V形 氧有两对孤电子对。两条 O—H 键的极性作用不能相互抵消。键角约 104.5°，见教材第 44 页图 2-1-10。 极性
NH3 N 451 三角锥形 氮周围有三对成键电子和一对孤电子。三个氢组成三角形，氮在平面外。教材给出107.3°，本模型按NIST所列坐标计算约106.7°。 极性
CO2 O=C=O 458 直线形 两个双键各占一个空间取向。两条碳氧键的偶极矩大小相等、方向相反。 非极性
C6H6 c1ccccc1 451 平面六元环 六个碳和六个氢共面。环内圆表示离域π体系，六条碳碳键等长。两种凯库勒式只是表示方法，单双键不会实际轮番切换。 非极性
C2H4 C=C 450 平面形 双键包含一个σ键和一个π键。六个原子在同一平面内，双键不能自由旋转。 碳碳双键
C2H2 C#C 450 直线形 碳碳三键有一个σ键和两个π键，四个原子共线。 碳碳三键
BF3 B(F)(F)F 453 平面三角形 三条硼氟键对称分布。硼的价层只有六个成键电子。 非极性
CCl4 ClC(Cl)(Cl)Cl 457 正四面体形 四个氯等价，碳氯键有极性，四个键的偶极矩矢量和为零。 非极性
PCl5 P(Cl)(Cl)(Cl)(Cl)Cl 453 三角双锥形 气态分子中，三个赤道位在同一平面，两个轴向键较长。固态结构不同。 非极性
SF6 S(F)(F)(F)(F)(F)F 453 正八面体形 六个氟分布在正八面体顶点。相邻方向夹角为90°，相对方向为180°。 非极性
C2H6 CC 284 烷烃 每个碳通过四个单键与其他原子连接。沿碳碳键方向观察氢的交错排列。 碳碳单键
C3H8 CCC 284 烷烃 三个碳原子形成折线。两端的甲基彼此等价，中间的碳是亚甲基碳。 碳链
C6H12 C1CCCCC1 506 环烷烃 椅式构象中的碳环并不平坦。观察轴向键与赤道键的不同取向。 六元环
C6H5OH Oc1ccccc1 566 酚 羟基直接连接苯环。比较乙醇与苯酚，观察羟基所连碳的不同。 酚羟基
CH3OH CO 560 醇 最简单的饱和一元醇。比较甲醇和乙醇的碳骨架与羟基位置。 羟基
CH3OCH3 COC 394 醚 两个甲基通过氧相连。与乙醇的分子式相同，但没有氧氢键。 醚键
HCHO C=O 431 平面形 分子中羰基碳连接两个氢，碳氧双键附近呈平面三角形。 醛基
CH3CHO CC=O 2110 醛 羰基碳连一个氢和一个甲基。与丙酮对比，注意羰基两端连接的基团。 醛基
CH3COCH3 CC(=O)C 572 酮 羰基位于两个甲基之间，羰基碳上没有直接连接的氢。 羰基
HCOOH OC=O 589 羧酸 羧基碳连着一个氢。羧基中的两个碳氧键键长不同。 羧基
CH3COOH CC(=O)O 453 羧酸 羧基中的碳周围有三个成键方向，局部近似平面三角形。 羧基
CH3COOCH2CH3 CC(=O)OCC 2113 酯 从羰基碳出发，沿与它单键相连的氧找出乙基。与乙酸比较氧氢键的变化。此模型的部分二面角采用假定值。 酯基
CH3Cl CCl 287 卤代烃 一个氯取代甲烷中的一个氢，中心碳周围仍近似四面体，分子具有极性。 碳氯键
C2H5Cl CCCl 554 卤代烃 观察连接氯的碳以及相邻碳上的氢，判断可能发生消去反应的位置。 碳氯键
H2 [H][H] 439 双原子分子 两个氢原子共用一对电子，形成一个σ键。 非极性
N2 N#N 441 双原子分子 氮氮三键由一个σ键和两个π键组成，断裂需要较高能量。 非极性
O2 O=O 439 双原子分子 双杆表示常用的键级简图。解释氧气的顺磁性需要分子轨道理论。 非极性
Cl2 ClCl 457 双原子分子 相同原子之间形成非极性共价键。与氯化氢对比观察。 非极性
HCl Cl 457 双原子分子 氯的电负性较大，共用电子对偏向氯。这里显示的是气态分子。 极性
HF F 478 双原子分子 氢氟键为极性共价键。分子间还可形成氢键，单分子图中没有画出。 极性
H2S S 474 V形 两个氢硫键形成夹角。与水分子比较键角及分子间作用。 极性
H2O2 OO 261 非平面形 两个氧以单键相连。转动模型观察，两个氢和两个氧不在同一平面。 过氧键"""
out=[]
for line in meta.splitlines():
 key,sm,p,shape,rest=line.split(maxsplit=4)
 info,tag=rest.rsplit(maxsplit=1)
 b=int(p[0])-1; page=int(p[1:]);d=allx[key]; name=d['n']
 if name not in get(b,page) and key!="Cl2":print('check anchor',name,p)
 mol=Chem.AddHs(Chem.MolFromSmiles(sm)); n=mol.GetNumAtoms()
 z=d['atoms']; origin='NIST CCCBDB'
 if z:
  h=html.parse('work/research/'+key+'.html')
  label=h.xpath('string(//h1)').strip()
  assert Counter(a[0] for a in z)==Counter(a.GetSymbol() for a in mol.GetAtoms()),(key,z)
  # Map only by matching whole molecular graph, with an explicit distance envelope.
  ed=Chem.RWMol()
  for a,*_ in z:ed.AddAtom(Chem.Atom(a))
  for i,j in itertools.combinations(range(n),2):
   dist=math.dist(z[i][1:],z[j][1:])
   a,c=z[i][0],z[j][0]
   th=1.42 if 'H' in [a,c] else 2.2 if 'Cl' in [a,c] else 1.82
   if dist<th:ed.AddBond(i,j,Chem.BondType.SINGLE)
  query=Chem.RWMol(mol)
  for a in query.GetAtoms():a.SetIsAromatic(False)
  for e in query.GetBonds():e.SetBondType(Chem.BondType.SINGLE);e.SetIsAromatic(False)
  m=ed.GetSubstructMatch(query)
  assert len(m)==n and mol.GetNumBonds()==ed.GetNumBonds(),(key,len(m),n,ed.GetNumBonds(),mol.GetNumBonds())
  z=[z[i] for i in m]
 else:
  if key not in ['C6H12','C6H5OH','CH3CHO','CH3COCH3','CH3COOH','C2H5Cl','CH3Cl']: print('missing',key);continue
  origin='RDKit · MMFF94'; d['url']='https://www.rdkit.org/docs/GettingStartedInPython.html#working-with-3d-molecules'
  params=AllChem.ETKDGv3();params.randomSeed=189
  ids=AllChem.EmbedMultipleConfs(mol,numConfs=20,params=params)
  results=AllChem.MMFFOptimizeMoleculeConfs(mol,maxIters=500)
  chosen=min([i for i in ids if results[i][0]==0],key=lambda i:results[i][1])
  z=[[a.GetSymbol(),*list(map(lambda x:round(x,5),mol.GetConformer(chosen).GetAtomPosition(i)))] for i,a in enumerate(mol.GetAtoms())]
  label='ETKDGv3 + MMFF94'
 bonds=[[e.GetBeginAtomIdx(),e.GetEndAtomIdx(),e.GetBondTypeAsDouble()] for e in mol.GetBonds()]
 rings=[list(ring) for ring in mol.GetRingInfo().AtomRings() if all(mol.GetAtomWithIdx(i).GetIsAromatic() for i in ring)]
 print(name,key,label)
 out.append(dict(id=key,smiles=sm,formula=key if key in ['NH3','PCl5','SF6'] else rdMolDescriptors.CalcMolFormula(mol),name=name,shape=shape,info=info,tag=tag,ref=[b,page],source=origin,url=d['url'],atoms=z,bonds=bonds,rings=rings))
json.dump(out,open('src/models.json','w'),ensure_ascii=False)
