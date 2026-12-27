"""Validate and attach public reference coordinates. Do not infer missing atoms."""
from pathlib import Path
import re, json, math, itertools
from collections import Counter
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors,AllChem
import numpy as np
from structure import get
def load(f):return json.loads(Path(f).read_text())
NIST={r['f']:r for r in load('work/more-geoms.json')}
pc=load('work/pubchem.json')|load('work/probe.json')|load('work/newcompounds.json')
# Additional CCCBDB geometries. Values in angstrom. Keep the public record's
# atom order until coordinates_nist has checked the entire molecular graph.
def nist_record(key,cas,atoms):
 NIST[key]=dict(f=key,atoms=atoms,url=f'https://cccbdb.nist.gov/exp2x.asp?casno={cas}&charge=0')
nist_record('PH3',7803512,[['P', 0.0, 0.0, 0.0], ['H', 0.0, -1.1932, -0.7717], ['H', 1.0333, 0.5966, -0.7717], ['H', -1.0333, 0.5966, -0.7717]])
nist_record('PCl3',7719122,[['P', 0.0, 0.0, 0.7343], ['Cl', 0.0, 1.8085, -0.216], ['Cl', 1.5662, -0.9043, -0.216], ['Cl', -1.5662, -0.9043, -0.216]])
nist_record('P4',12185103,[['P', 0.0, 0.0, 1.3533], ['P', 1.2759, 0.0, -0.4511], ['P', -0.638, -1.105, -0.4511], ['P', -0.638, 1.105, -0.4511]])
nist_record('HBr',10035106,[['H', 0.0, 0.0, 0.0], ['Br', 0.0, 0.0, 1.4144]])
nist_record('HI',10034852,[['I', 0.0, 0.0, 0.0], ['H', 0.0, 0.0, 1.6092]])
nist_record('ClO2',10049044,[['Cl', 0.0, 0.0, 0.37], ['O', 0.0, 1.26, -0.3931], ['O', 0.0, -1.26, -0.3931]])
nist_record('NOCl',2696926,[['Cl', -0.5312, -0.9298, 0.0], ['N', 0.0, 0.9724, 0.0], ['O', 1.1287, 1.125, 0.0]])
nist_record('HNO2',7782776,[['H', 1.7545, -0.1823, 0.0], ['O', 0.8942, -0.6061, 0.0], ['N', 0.0, 0.5252, 0.0], ['O', -1.1135, 0.1693, 0.0]])
nist_record('HCN',74908,[['C', 0.0, 0.0, 0.0], ['H', 0.0, 0.0, 1.064], ['N', 0.0, 0.0, -1.156]])
nist_record('CF4',75730,[['C', 0.0, 0.0, 0.0], ['F', 0.7593, 0.7593, 0.7593], ['F', -0.7593, -0.7593, 0.7593], ['F', -0.7593, 0.7593, -0.7593], ['F', 0.7593, -0.7593, -0.7593]])
nist_record('CBr4',558134,[['C', 0.0, 0.0, 0.0], ['Br', 1.1212, 1.1212, 1.1212], ['Br', -1.1212, -1.1212, 1.1212], ['Br', -1.1212, 1.1212, -1.1212], ['Br', 1.1212, -1.1212, -1.1212]])
nist_record('NF3',7783542,[['N', 0.0, 0.0, 0.4731], ['F', 0.0, 1.2279, -0.1226], ['F', 1.0634, -0.614, -0.1226], ['F', -1.0634, -0.614, -0.1226]])
nist_record('SiH4',7803625,[['Si', 0.0, 0.0, 0.0], ['H', 0.8544, 0.8544, 0.8544], ['H', -0.8544, -0.8544, 0.8544], ['H', -0.8544, 0.8544, -0.8544], ['H', 0.8544, -0.8544, -0.8544]])
nist_record('AsH3',7784421,[['As', 0.0, 0.0, 0.07], ['H', 0.0, 1.2558, -0.77], ['H', 1.0875, -0.6279, -0.77], ['H', -1.0875, -0.6279, -0.77]])
nist_record('SbH3',7803523,[['Sb', 0.0, 0.0, 0.053], ['H', 0.0, 1.4068, -0.9014], ['H', 1.2183, -0.7034, -0.9014], ['H', -1.2183, -0.7034, -0.9014]])
nist_record('H2Se',7783075,[['Se', 0.0, 0.0, 0.0569], ['H', 0.0, 1.0405, -0.9673], ['H', 0.0, -1.0405, -0.9673]])
nist_record('H2Te',7783097,[['Te', 0.0, 0.0, 0.0432], ['H', 0.0, 1.1704, -1.1219], ['H', 0.0, -1.1704, -1.1219]])
# COCl2: the Cartesian table on the same page incorrectly places all three
# ligands on the same side of C. Use the reported experimental *internal*
# coordinates (1998Kuc) r(C=O)=1.177 Å, r(C-Cl)=1.737 Å, Cl-C-Cl=111.91°.
half=math.radians(111.91/2)
nist_record('COCl2',75445,[['O',0.,0.,1.177],['C',0.,0.,0.],
 *[['Cl',0.,round(sign*1.737*math.sin(half),7),round(-1.737*math.cos(half),7)]for sign in (-1,1)]])
# PubChem identity records ONLY. An absent or stereochemically inconsistent
# conformer must never be substituted for the molecule named by its CID.
verified_ids={
 'fumaric':{'CID': 444972, 'MolecularFormula': 'C4H4O4', 'SMILES': 'C(=C/C(=O)O)\\C(=O)O', 'InChIKey': 'VZCYOOQTPOCHFL-OWOJBTEDSA-N', 'Title': 'Fumaric Acid'},
 'stearic':{'CID': 5281, 'MolecularFormula': 'C18H36O2', 'SMILES': 'CCCCCCCCCCCCCCCCCC(=O)O', 'InChIKey': 'QIQXTHQIDYTFRH-UHFFFAOYSA-N', 'Title': 'Stearic Acid'},
 'GeH4':{'CID': 23984, 'MolecularFormula': 'GeH4', 'SMILES': '[GeH4]', 'InChIKey': 'QUZPNFFHZPRKJD-UHFFFAOYSA-N', 'Title': 'Germanium tetrahydride'},
 'SnH4':{'CID': 123161, 'MolecularFormula': 'H4Sn', 'SMILES': '[SnH4]', 'InChIKey': 'KXCAEQNNTZANTK-UHFFFAOYSA-N', 'Title': 'Stannane'},
 'HgCl2':{'CID': 24085, 'MolecularFormula': 'Cl2Hg', 'SMILES': 'Cl[Hg]Cl', 'InChIKey': 'LWJROJCJINYWOX-UHFFFAOYSA-L', 'Title': 'Mercuric Chloride'},
}
for k,record in verified_ids.items():
 if k in pc:assert record['InChIKey']==pc[k]['InChIKey'],k
 assert Chem.MolToInchiKey(Chem.MolFromSmiles(record['SMILES']))==record['InChIKey'],k
pc.update(verified_ids)
# Closed-shell gas-phase RKS optimizations, PySCF 2.15.1. The *only* optimized
# variable was the common bond length, at fixed Td or D-infinity-h symmetry.
# PBE0/def2-TZVP, def2-universal-jkfit, grid level 3; def2-ECP for Sn and Hg.
# Reproduction and energy scans in work/modelqa/dft.py and *-dft.json.
gas_length={'GeH4':1.53443437,'SnH4':1.70390132,'HgCl2':2.25733946}
def gas_coordinates(k,mol):
 length=gas_length[k]
 if k=='HgCl2':
  points=[['Cl',-length,0.,0.],['Hg',0.,0.,0.],['Cl',length,0.,0.]]
 else:
  points=[[k[:2],0.,0.,0.]]+[['H',*(round(i*length/math.sqrt(3),7) for i in row)]for row in
    [(1,1,1),(-1,-1,1),(-1,1,-1),(1,-1,-1)]]
 assert [row[0]for row in points]==[a.GetSymbol()for a in mol.GetAtoms()]
 for bond in mol.GetBonds():
  i,j=bond.GetBeginAtomIdx(),bond.GetEndAtomIdx()
  assert abs(math.dist(points[i][1:],points[j][1:])-length)<1e-6
 return points
# Names on diagrams, individual stereoisomers and solved exercises often lack
# a literal name on the page. The anchors below were checked against the figures.
diagram_anchors={
 'hexane':'同系列',
 'heptene1':'同系列',
 'hexyne1':'同系列',
 'heptyne1':'同系列',
 'dimethylethylheptaneRR':'关于该烷烃的命名可图解为',
 'jasmineE':'茉莉醛',
 'jasmineZ':'茉莉醛',
 'artemether':'图3-1-1',
 'S8':'正交硫',
 'chloropropane1':'1-氯丙烷',
 'ethoxypropane':'乙醇钠',
 'butanenitrile':'NaCN',
 'ethylpropionate':'浓硫酸',
 'ethylbenzoate':'苯甲酸甲酯',
 'aminobutyricS':'五肽',
 'methoxyethylcyanoacrylate':'图2-5-3',
 'methoxyethanol':'图2-5-3',
 'methoxyethane':'第6题图',
 'hexene1':'只能得到丙酸',
 'hexene3Z':'只能得到丙酸',
 'hexene3E':'只能得到丙酸',
 'butyric':'只能得到丙酸',
 'pentanoic':'只能得到丙酸',
 'cyclopropane':'图3-1-7',
 'cyclopentadiene':'以下各烃中',
 'imethylpropene':'能发生消去反应生成',
 'methylbutene22':'反应物反应部位的成键特点',
 'hexene2Z':'以下各烃中',
 'hexene2E':'以下各烃中',
 'methylpentene42Z':'4-甲基-2-戊烯',
 'methylpentene42E':'4-甲基-2-戊烯',
 'ethylhexene32Z':'3-乙基-2-己烯',
 'ethylhexene32E':'3-乙基-2-己烯',
 'hexadieneEE':'2,4-己二烯',
 'hexadieneEZ':'2,4-己二烯',
 'hexadieneZZ':'2,4-己二烯',
 'methylpentane3':'请结合上例给以下烷烃命名',
 'dimethylbutane22':'3,3-二甲基丁烷',
 'trimethylpentane223S':'请结合上例给以下烷烃命名',
 'trimethylpentane223R':'请结合上例给以下烷烃命名',
 'tetramethylpentane2244':'以下各烃中',
 'octane':'C8H18',
 'octene1':'C8H16',
 'propylbenzene':'以下各烃中',
 'butylbenzene':'C10H14',
 'secButylbenzeneS':'C10H14',
 'secButylbenzeneR':'C10H14',
 'isoButylbenzene':'C10H14',
 'tertButylbenzene':'C10H14',
 'benzoapyrene':'苯并芘',
 'dimethylnaphthalene26':'分析下列有机化合物的结构简式',
 'diphenylbutadiene':'1,4-二苯基-1,3-丁二烯',
 'pentadieneZ':'⑧CH2CH—CHCH—CH3',
 'pentadieneE':'⑧CH2CH—CHCH—CH3',
 'pr2Br':'BrCH3CHCH3KOH',
 'dichloroetheneZ':'③HHClClCC',
 'dichloroetheneE':'⑦ClHHClCC',
 'dichloroethene11':'③HHClClCC',
 'dibromoetheneZ':'1,2-二溴乙烯',
 'dibromoetheneE':'1,2-二溴乙烯',
 'dibromopropaneS':'1,2-二溴丙烷',
 'dibromopropaneR':'1,2-二溴丙烷',
 'mesoDibromobutane':'有机化合物的序号示例',
 'dichloropropaneS':'ClCH2CHClCH3',
 'dichloropropaneR':'ClCH2CHClCH3',
 'butenediClZ':'ClCH2CH==CHCH2Cl',
 'butenediClE':'ClCH2CH==CHCH2Cl',
 'halothaneS':'三氟氯溴乙烷',
 'halothaneR':'三氟氯溴乙烷',
 'benzalchloride':'CHCl2CHOCOOH',
 'naphthol1':'萘酚',
 'mCresol':'甲苯酚',
 'pCresol':'C7H8O',
 'bisDemethoxycurcumin':'草药莪术根茎中有一种色素',
 'tertAmylAlcohol':'能发生消去反应生成',
 'vinylOH':'不稳定的乙烯醇单体',
 'ethylenechlorohydrin':'ClCH2CH2OH',
 'buteneDiolZ':'丁烯二酸',
 'buteneDiolE':'丁烯二酸',
 'diethyleneGlycol':'二缩三乙二醇',
 'pentadecylcatechol4':'某种漆酚的结构简式',
 'butanal':'钴或铑',
 'butanone':'丁酮',
 'pentanal':'C5H10O',
 'methylbutanal2S':'C5H10O',
 'methylbutanal2R':'C5H10O',
 'methylbutanal3':'C5H10O',
 'dimethylpropanal':'C5H10O',
 'pentanone2':'C5H10O',
 'pentanone3':'C5H10O',
 'methylbutanone3':'C5H10O',
 'glyoxal':'1,4-二苯基-1,3-丁二烯',
 'lactonitrileS':'醛或酮与氢氰酸加成',
 'lactonitrileR':'醛或酮与氢氰酸加成',
 'acetoneCyanohydrin':'醛或酮与氢氰酸加成',
 'aldolS':'羟醛缩合反应',
 'aldolR':'羟醛缩合反应',
 'crotonaldehydeZ':'羟醛缩合反应',
 'crotonaldehydeE':'羟醛缩合反应',
 'acrolein':'CH2==CH—CHO',
 'retinol':'维生素A',
 'retinal':'视黄醛',
 'alphaChloropropanoicS':'2-氯丙酸',
 'alphaChloropropanoicR':'2-氯丙酸',
 'isobutyric':'分析下列有机化合物的结构简式',
 'maleic':'丁烯二酸',
 'fumaric':'丁烯二酸',
 'tartaric':'酒石酸',
 'elaidic':'反式脂肪酸',
 'propylacetate':'乙酸丙酯',
 'phenylacetate':'(CH3CO)2O',
 'methylSalicylate':'请运用所学知识判断以下两种有机化合物',
 'mHydroxybenzoic':'有机化合物A可能是',
 'mHydroxybenzoate':'有机化合物A可能是',
 'mHydroxymethylbenzoate':'有机化合物A可能是',
 'mMethylphthalate':'有机化合物A可能是',
 'pBenzenediamine':'nHOOCCOOH+nH2NNH2',
 'crown12':'图3-3-9',
 'crown15':'图3-3-9',
 'crown18':'图3-3-9',
 'alanineDipep':'丙氨酸分子间可以发生如下反应',
 'glutathione':'谷胱甘三肽',
 'butylchloroacetate':'ClCH2COOCH2(CH2)2CH3',
 'butylcyanoacetate':'NC—CH2COOCH2(CH2)2CH3',
 'oCoumaraldehydeE':'香豆素',
 'oCoumaraldehydeZ':'香豆素',
 'oCoumaricE':'香豆素',
 'oCoumaricZ':'香豆素',
 'mesalazine':'某抗结肠炎药物有效成分',
 'aminocaproic':'聚酰胺-6',
 'chloroDiene':'氯丁橡胶',
 'divinylBenzeneM':'二乙烯基苯',
 'divinylBenzeneP':'二乙烯基苯',
 'divinylBenzeneO':'二乙烯基苯',
 'epichlorohydrinS':'环氧氯丙烷',
 'epichlorohydrinR':'环氧氯丙烷',
 'dimethylTerephthalate':'PET单体',
 'BHET':'PET单体',
 'alphaHydroxyIsobutyric':'PMMA单体',
 'methylmethacrylic':'PMMA单体',
 'butenoicZ':'且为顺式结构',
 'butenoicE':'且为顺式结构',
 'benzoylAcetaldehyde':'有机化合物A的结构简式为',
 'benzoylAcetic':'有机化合物A的结构简式为',
 'hydroxyphenylPropionicS':'有机化合物A的结构简式为',
 'hydroxyphenylPropionicR':'有机化合物A的结构简式为',
 'cinnamicE':'有机化合物A的结构简式为',
 'propyleneCarbonateS':'碳酸丙烯酯',
 'propyleneCarbonateR':'碳酸丙烯酯',
 'butyleneCarbonateS':'碳酸丁烯酯',
 'butyleneCarbonateR':'碳酸丁烯酯',
 'HgCl2':'二氯化汞',
}
search_aliases={
 'hexane':'同系物 直链烷烃 同系列',
 'heptene1':'烯烃 同系物 同系列',
 'hexyne1':'炔烃 同系物 同系列',
 'heptyne1':'炔烃 同系物 同系列',
 'dimethylethylheptaneRR':'支链烷烃 烷烃的命名 最长碳链 取代基 主链',
 'jasmineE':'茉莉醛 题图 3-苯基-2-辛烯醛 银镜反应 醛基',
 'jasmineZ':'茉莉醛 题图 3-苯基-2-辛烯醛 银镜反应 醛基',
 'artemether':'青蒿素 结构修饰 图3-1-1 醚键 过氧桥',
 'S8':'正交硫 单斜硫 硫黄 冠状 环状 同素异形体',
 'chloropropane1':'氯丙烷 位置异构 一氯代物',
 'ethoxypropane':'乙丙醚 乙氧基 取代反应',
 'butanenitrile':'氰基 取代反应 增碳',
 'ethylpropionate':'丙酸 乙醇 酯化反应',
 'ethylbenzoate':'酯的命名 酯的水解',
 'aminobutyricS':'氨基丁酸 肽键 水解',
 'methoxyethylcyanoacrylate':'图2-5-3 结构修饰 醚键 酯交换',
 'methoxyethanol':'图2-5-3 乙二醇单甲醚 醚键 酯交换',
 'methoxyethane':'甲乙醚 C3H8O 同分异构体 红外光谱',
 'hexene1':'烯烃 位置异构 氧化断裂',
 'hexene3Z':'顺反异构 位置异构 丙酸 氧化断裂',
 'hexene3E':'顺反异构 位置异构 丙酸 氧化断裂',
 'butyric':'丁酸 2-己烯 氧化断裂',
 'pentanoic':'戊酸 1-己烯 氧化断裂',
 'PH3':'膦 气态氢化物',
 'PCl3':'化学平衡',
 'P4':'白磷 磷单质 同素异形体',
 'HBr':'卤化氢 氢溴酸',
 'HI':'卤化氢 氢碘酸',
 'ClO2':'含氯消毒剂',
 'NOCl':'氯化亚硝酰 活化能',
 'HNO2':'弱电解质 电离度',
 'H2CO3':'碳酸氢根 分步电离',
 'H3PO4':'正磷酸 含氧酸',
 'HCN':'氢氰酸 羰基加成',
 'COCl2':'光气 羰基 价电子对互斥',
 'CF4':'四氟甲烷 分子晶体',
 'CBr4':'四溴甲烷 分子晶体',
 'cyclopropane':'脂环烃 C3H6 学生搭建',
 'cyclobutane':'脂环烃 C4H8',
 'cyclopentane':'脂环烃 键线式',
 'methylcyclohexane':'甲苯 加氢 脂环烃',
 'ethylcyclohexane':'乙苯 苯乙烯',
 'cyclopentadiene':'脂环烃 环戊二烯',
 'propyne':'甲基乙炔',
 'but1yne':'丁-1-炔 官能团类型异构 C4H6',
 'but2yne':'丁-2-炔 位置异构 C4H6',
 'methylbutyne31':'系统命名',
 'pent1ene':'戊-1-烯 图2-1-12 红外光谱',
 'pent1yne':'戊-1-炔 图2-1-12 红外光谱',
 'imethylpropene':'异丁烯 2-甲基-1-丙烯 消去反应',
 'methylbutene22':'异戊烯 2-甲基丁-2-烯',
 'hexene2Z':'顺反异构 位置异构',
 'hexene2E':'顺反异构 位置异构',
 'methylpentene42Z':'顺反异构',
 'methylpentene42E':'顺反异构',
 'ethylhexene32Z':'烯烃命名 立体异构',
 'ethylhexene32E':'烯烃命名 立体异构',
 'hexadieneEE':'顺反异构 共轭二烯',
 'hexadieneEZ':'顺反异构 共轭二烯',
 'hexadieneZZ':'顺反异构 共轭二烯',
 'methylpentane3':'烷烃命名 碳骨架异构',
 'dimethylbutane22':'系统命名 碳骨架异构',
 'dimethylbutane23':'系统命名 碳骨架异构',
 'trimethylbutane223':'系统命名',
 'trimethylpentane223S':'系统命名 2,2,3-三甲基戊烷',
 'trimethylpentane223R':'系统命名 2,2,3-三甲基戊烷',
 'tetramethylbutane2233':'一氯取代 高对称性',
 'tetramethylpentane2233':'系统命名',
 'tetramethylpentane2244':'系统命名 碳骨架异构',
 'heptane':'汽油 辛烷值',
 'octane':'汽油 碳骨架异构',
 'isooctane':'2,2,4-三甲基戊烷 辛烷值 汽油',
 'octene1':'辛烯 裂化',
 'hexadecane':'正十六烷 裂化',
 'propylbenzene':'丙基苯 苯的同系物',
 'butylbenzene':'正丁基苯 苯的同系物 同分异构体',
 'secButylbenzeneS':'仲丁基苯 2-苯基丁烷 苯的同系物',
 'secButylbenzeneR':'仲丁基苯 2-苯基丁烷 苯的同系物',
 'isoButylbenzene':'异丁基苯 苯的同系物 同分异构体',
 'tertButylbenzene':'叔丁基苯 苯的同系物 同分异构体',
 'biphenyl':'芳香烃 苯环',
 'diphenylmethane':'芳香烃 苯环',
 'anthracene':'多环芳烃 芳香烃 离域',
 'benzoapyrene':'苯并芘 多环芳烃 离域',
 'dimethylnaphthalene26':'萘的同系物 二甲基萘',
 'diphenylbutadiene':'共轭二烯 对称性',
 'pentadieneZ':'顺反异构 1-戊炔 官能团类型异构',
 'pentadieneE':'顺反异构 1-戊炔 官能团类型异构',
 'CH3I':'一碘甲烷 甲基碘',
 'pr2Br':'溴代异丙烷 异丙基溴 消去反应 位置异构',
 'dichloroetheneZ':'顺反异构 顺式 极性',
 'dichloroetheneE':'顺反异构 反式 非极性',
 'dichloroethene11':'偏二氯乙烯 位置异构 顺反异构',
 'dibromoetheneZ':'顺反异构 加成反应',
 'dibromoetheneE':'顺反异构 加成反应',
 'tetrabromoethane':'乙炔 加成反应',
 'dibromopropaneS':'丙烯 加成反应',
 'dibromopropaneR':'丙烯 加成反应',
 'mesoDibromobutane':'2,3-二溴丁烷 反-2-丁烯 手性碳',
 'allylChloride':'烯丙基氯 氯丙烯 α-H 取代反应',
 'dichloropropaneS':'加成反应 甘油',
 'dichloropropaneR':'加成反应 甘油',
 'trichloropropane':'甘油 丙三醇',
 'butenediClZ':'顺反异构 丁烯二酸',
 'butenediClE':'顺反异构 丁烯二酸',
 'halothaneS':'氟烷 三氟氯溴乙烷',
 'halothaneR':'氟烷 三氟氯溴乙烷',
 'chloroBenzene':'一氯苯',
 'bromoBenzene':'苯的取代反应',
 'benzylchloride':'苄基氯 氯化苄 苄氯 苯甲酸苄酯 逆合成',
 'benzalchloride':'二氯化苄 苄叉二氯 苯甲醛 逆合成',
 'benzenesulfonic':'苯的取代反应 磺化',
 'oNitrotoluene':'2-硝基甲苯 位置异构',
 'pNitrotoluene':'4-硝基甲苯 位置异构',
 'TNT':'TNT 三硝基甲苯',
 'oHydroxybenzaldehyde':'水杨醛 2-羟基苯甲醛 邻羟基苯甲醛 分子内氢键 图2-4-8 沸点 熔点 香豆素',
 'pHydroxybenzaldehyde':'4-羟基苯甲醛 分子间氢键 图2-4-8 沸点 熔点',
 'anisole':'甲氧基苯 官能团类型异构',
 'naphthol1':'α-萘酚 萘酚 芳香环',
 'oCresol':'邻甲酚 2-甲基苯酚 甲苯酚',
 'mCresol':'间甲酚 3-甲基苯酚 甲苯酚',
 'pCresol':'对甲酚 4-甲基苯酚 甲苯酚',
 'tribromoPhenol':'苯酚 溴水 白色沉淀 取代反应',
 'eugenol':'图2-2-7 甲氧基 烯丙基',
 'thymol':'百里香酚 图2-2-7',
 'sesamol':'图2-2-7 亚甲二氧基',
 'bisphenolA':'双酚A 环氧树脂 聚碳酸酯',
 'bisDemethoxycurcumin':'莪术 色素 酸碱指示剂 双脱甲氧基姜黄素',
 'tertAmylAlcohol':'叔戊醇 醇的消去',
 'vinylOH':'聚乙烯醇 互变异构',
 'ethyleneoxide':'氧化乙烯 乙二醇 绿色合成 开环反应',
 'ethylenechlorohydrin':'氯代乙醇 氯乙醇 环氧乙烷',
 'buteneDiolZ':'顺反异构 官能团保护',
 'buteneDiolE':'顺反异构 官能团保护',
 'diethyleneGlycol':'二甘醇 二乙二醇 环氧乙烷',
 'triethyleneglycol':'三乙二醇 三甘醇 手机电池 离子导体',
 'pentadecylcatechol4':'漆酚 生漆 酚羟基',
 'butanal':'正丁醛 羰基合成 碳骨架异构',
 'isobutyraldehyde':'异丁醛 醛的命名 羰基合成',
 'butanone':'丁酮 甲乙酮 甲基乙基酮',
 'cyclohexanone':'酮羰基',
 'heptanone2':'庚酮 蜜蜂 信息物质',
 'pentanal':'正戊醛',
 'methylbutanal2S':'2-甲基丁醛',
 'methylbutanal2R':'2-甲基丁醛',
 'methylbutanal3':'异戊醛',
 'dimethylpropanal':'新戊醛 叔丁基甲醛',
 'pentanone2':'甲基丙基酮',
 'pentanone3':'二乙酮 二乙基酮',
 'methylbutanone3':'甲基异丙基酮',
 'glyoxal':'乙二醛 二元醛',
 'lactonitrileS':'乳腈 乙醛氰醇 氰基 加成反应',
 'lactonitrileR':'乳腈 乙醛氰醇 氰基 加成反应',
 'acetoneCyanohydrin':'2-羟基-2-甲基丙腈 丙酮氰醇',
 'aldolS':'羟醛缩合 β-羟基丁醛',
 'aldolR':'羟醛缩合 β-羟基丁醛',
 'crotonaldehydeZ':'羟醛缩合 巴豆醛 顺反异构',
 'crotonaldehydeE':'羟醛缩合 巴豆醛 顺反异构',
 'acrolein':'丙烯酸 官能团保护 选择性氧化',
 'retinol':'视黄醇 维生素A1 共轭双键',
 'retinal':'维生素A 共轭双键',
 'alphaChloropropanoicS':'α-氯丙酸 2-氯丙酸 表2-4-1 α-H',
 'alphaChloropropanoicR':'α-氯丙酸 2-氯丙酸 表2-4-1 α-H',
 'methylpentanoic4':'羧酸命名',
 'isobutyric':'异丁酸',
 'succinic':'丁二酸',
 'maleic':'马来酸 顺反异构',
 'fumaric':'富马酸 延胡索酸 顺反异构',
 'malicS':'苹果酸 2-羟基丁二酸',
 'tartaric':'酒石酸 2,3-二羟基丁二酸',
 'citric':'枸橼酸 多元羧酸',
 'gallic':'五倍子酸 3,4,5-三羟基苯甲酸',
 'chlorogenic':'酯的水解 咖啡',
 'palmitic':'棕榈酸 十六烷酸 高级脂肪酸 油脂',
 'stearic':'十八烷酸 高级脂肪酸 油脂',
 'oleic':'顺式脂肪酸 顺-9-十八碳烯酸 高级脂肪酸 油脂 图1-2-11',
 'elaidic':'反式脂肪酸 反式油酸 反-9-十八碳烯酸 图1-2-11',
 'linoleic':'必需脂肪酸 高级脂肪酸',
 'ethylformate':'酯的命名 甲酸酯 同分异构体',
 'propylacetate':'乙酸丙酯 酯的水解',
 'methylbenzoate':'酯的命名 苯甲酸',
 'benzylbenzoate':'苯甲酸苯甲酯 水仙花 逆合成分析法',
 'benzylacetate':'乙酸苄酯 芳香气味',
 'phenylacetate':'醋酸苯酯 乙酸酐 酚羟基保护',
 'methylSalicylate':'邻羟基苯甲酸甲酯 2-羟基苯甲酸甲酯 冬青油',
 'mHydroxybenzoic':'3-羟基苯甲酸 酚羟基 羧基',
 'mHydroxybenzoate':'3-羟基苯甲酸甲酯',
 'mHydroxymethylbenzoate':'间羟甲基苯甲酸甲酯',
 'mMethylphthalate':'3-甲氧羰基苯甲酸',
 'CH3COCl':'酰氯 酰基 羧酸衍生物',
 'formamide':'羧酸衍生物',
 'propionamide':'丙酸 羧酸衍生物',
 'ethylamine':'胺类 离子液体',
 'ethylenediamine':'1,2-乙二胺 二元胺',
 'pBenzenediamine':'1,4-苯二胺 芳香族聚酰胺 缩聚反应',
 'phenanthroline':'1,10-菲咯啉 1,10-邻二氮菲 phen 亚铁离子 配位键',
 'crown12':'12-冠醚-4 12-crown-4 锂离子 分子识别 超分子',
 'crown15':'15-冠醚-5 15-crown-5 钠离子 分子识别 超分子',
 'crown18':'18-冠醚-6 18-crown-6 钾离子 分子识别 超分子',
 'valine':'缬氨酸',
 'leucine':'亮氨酸',
 'ile':'异亮氨酸',
 'thr':'苏氨酸',
 'trp':'色氨酸 吲哚',
 'alanineDipep':'丙丙二肽 肽键 脱水缩合',
 'glutathione':'谷胱甘三肽 谷氨酸 半胱氨酸 甘氨酸 GSH',
 'vitaminc':'抗坏血酸 维生素C 烯二醇',
 'butylchloroacetate':'医用胶 氯乙酸丁酯',
 'butylcyanoacetate':'医用胶 氰基乙酸正丁酯 氰乙酸丁酯',
 'oCoumaraldehydeE':'邻羟基肉桂醛 顺反异构',
 'oCoumaraldehydeZ':'邻羟基肉桂醛 顺反异构',
 'oCoumaricE':'邻羟基肉桂酸 顺反异构',
 'oCoumaricZ':'邻羟基肉桂酸 顺反异构 内酯',
 'coumarin':'内酯 分子内酯化',
 'mesalazine':'美沙拉嗪 5-氨基-2-羟基苯甲酸',
 'aminocaproic':'尼龙-6 ε-氨基己酸 缩聚',
 'chloroDiene':'2-氯-1,3-丁二烯 加聚反应',
 'divinylBenzeneM':'1,3-二乙烯基苯 离子交换树脂 加聚',
 'divinylBenzeneP':'1,4-二乙烯基苯 离子交换树脂 加聚',
 'divinylBenzeneO':'1,2-二乙烯基苯 位置异构',
 'dibutylphthalate':'DBP 邻苯二甲酸二正丁酯',
 'epichlorohydrinS':'环氧氯丙烷 环氧树脂 双酚A',
 'epichlorohydrinR':'环氧氯丙烷 环氧树脂 双酚A',
 'furandioic':'FDCA PEF 聚酯',
 'dimethylTerephthalate':'DMT PET 聚酯 酯交换',
 'BHET':'对苯二甲酸双(2-羟乙基)酯 BHET PET 涤纶 聚酯 酯交换',
 'alphaHydroxyIsobutyric':'α-羟基异丁酸 甲基丙烯酸 PMMA',
 'methylmethacrylic':'2-甲基丙烯酸 甲基丙烯酸甲酯 有机玻璃',
 'butenoicZ':'顺丁烯酸 甲基丙烯酸 顺反异构',
 'butenoicE':'巴豆酸 顺反异构',
 'benzoylAcetaldehyde':'苯甲酰乙醛',
 'benzoylAcetic':'苯甲酰乙酸',
 'hydroxyphenylPropionicS':'β-羟基-β-苯基丙酸',
 'hydroxyphenylPropionicR':'β-羟基-β-苯基丙酸',
 'cinnamicE':'苯丙烯酸 桂皮酸',
 'DMC':'DMC 手机电池 有机溶剂',
 'EMC':'EMC 手机电池 有机溶剂',
 'DEC':'DEC 手机电池 有机溶剂',
 'ethyleneCarbonate':'EC 手机电池 环状碳酸酯',
 'propyleneCarbonateS':'PC 手机电池 有机溶剂',
 'propyleneCarbonateR':'PC 手机电池 有机溶剂',
 'butyleneCarbonateS':'BC 手机电池 1,2-碳酸丁烯酯',
 'butyleneCarbonateR':'BC 手机电池 1,2-碳酸丁烯酯',
 'acrylatebutyl':'丙烯酸正丁酯 手机电池 离子导体 共聚',
 'tegdA':'三乙二醇二丙烯酸酯 TEGDA 手机电池 离子导体 共聚',
 'NF3':'杂化轨道 价电子对互斥',
 'SiH4':'甲硅烷 碳族氢化物 沸点',
 'GeH4':'甲锗烷 碳族氢化物 沸点',
 'SnH4':'甲锡烷 碳族氢化物 沸点',
 'AsH3':'砷烷 氮族氢化物 沸点',
 'SbH3':'锑烷 氮族氢化物 沸点',
 'H2Se':'氧族氢化物 沸点',
 'H2Te':'氧族氢化物 沸点',
 'HgCl2':'氯化汞 气相分子 图2-2-9 价电子对互斥',
}
mirror_series='halogen glyceraldehyde alanine lactic methylButanol 2butanol trimethylpentane223 secButylbenzene dibromopropane dichloropropane halothane methylbutanal2 lactonitrile aldol alphaChloropropanoic epichlorohydrin hydroxyphenylPropionic propyleneCarbonate butyleneCarbonate'.split()
mirror_keys={k+suffix for k in mirror_series for suffix in ('S','R')}
fatty_chains={'oleic','elaidic','linoleic','stearic'}

molecules=[m for m in load('src/models.json') if not m.get('extended')]
assert len(molecules)==34
for m in molecules:
 m['group']='无机' if m['id'] in 'H2O NH3 CO2 BF3 CCl4 PCl5 SF6 H2 N2 O2 Cl2 HCl HF H2S H2O2'.split() else ('烃' if all(a[0] in ('C','H') for a in m['atoms']) else '衍生物')
 if m['id']=='CCl4':m['group']='衍生物'
 m['condensed']=m['id'] if m['formula']!=m['id'] else ''
 m['keys']=[]
 if m['id']=='CH3CH2OH':m['keys']=['酒精','C2H5OH']
 if m['id']=='HCHO':m['keys']=['蚁醛']
 if m['id']=='C6H12':m['keys']=['椅式构象']
# Organic rings are shown either with an inner delocalization marker on a
# set of distinct benzene rings or a Kekulé convention for fused / heterocycles.
def molecular_atoms(sdf):
 return [[a.GetSymbol(),*[round(float(v),5) for v in sdf.GetConformer().GetAtomPosition(i)]] for i,a in enumerate(sdf.GetAtoms())]
def coordinates_nist(mol,data):
 # Check stoichiometry, then solve a connectivity-only isomorphism. These
 # records contain no chiral assignments. The reference defines bond orders.
 z=data['atoms']
 assert Counter(s[0]for s in z)==Counter(a.GetSymbol()for a in mol.GetAtoms()),data['f']
 xyz=np.array([s[1:] for s in z])
 actual=Chem.RWMol()
 for s in z:actual.AddAtom(Chem.Atom(s[0]))
 for i,j in itertools.combinations(range(len(z)),2):
  symbols={z[i][0],z[j][0]};d=np.linalg.norm(xyz[i]-xyz[j])
  maxr=1.31 if 'H' in symbols else 2.9 if 'I' in symbols else 2.45 if 'Br' in symbols else 1.9 if 'N' in symbols else 1.83
  if 'H' in symbols and symbols.intersection({'P','As','Sb','Si','Se','Te','Br','I'}):maxr=1.86
  if symbols=={'P'} or symbols=={'P','Cl'}:maxr=2.32
  if symbols=={'N','Cl'}:maxr=2.14
  if d<maxr:actual.AddBond(i,j,Chem.BondType.SINGLE)
 query=Chem.RWMol(mol)
 for atom in query.GetAtoms():atom.SetIsAromatic(False);atom.SetFormalCharge(0);atom.SetNumRadicalElectrons(0)
 for bond in query.GetBonds():bond.SetBondType(Chem.BondType.SINGLE);bond.SetIsAromatic(False)
 matched=actual.GetSubstructMatch(query)
 assert len(matched)==len(z) and actual.GetNumBonds()==mol.GetNumBonds(),(data['f'],z,matched,actual.GetNumBonds())
 return [z[i] for i in matched]
def safe_anchor(n,t,key):
 b,p=int(t[0])-1,int(t[1:])
 text=re.sub(r'\s','',get(b,p))
 name=n.replace('L-','').replace('D-','')
 special={'glyala':'甘氨酰丙氨酸','glucoseLin':'葡萄糖','glucoseA':'葡萄糖','glucoseB':'葡萄糖','fructoseLin':'果糖','fructoseB':'果糖','alphamaltose':'麦芽糖','ribose':'核糖','deoxyribose':'脱氧核糖','halogenR':'CHBrClF','halogenS':'CHBrClF','methylButanolS':'3-甲基-2-丁醇','methylButanolR':'3-甲基-2-丁醇','ethylcyanoacrylate':'氰基丙烯酸乙酯','methylcyanoacrylate':'氰基丙烯酸甲酯','butylcyanoacrylate':'氰基丙烯酸正丁酯','octylcyanoacrylate':'氰基丙烯酸正辛酯'}
 if key in 'but1anol 2butanolR 2butanolS isoButanol tertbutanol prMethoxy iprMethoxy'.split():special[key]='C4H10O'
 if key=='isobutylcyanoacrylate':special[key]='该样品分子的结构简式'
 if key in diagram_anchors:
  assert diagram_anchors[key] in text,(key,n,b+1,p,diagram_anchors[key])
  return [b,p]
 expect=special.get(key,name)
 assert expect in text or key in text, (key,n,b+1,p)
 return [b,p]
only_connection={'NO2','NO','SO2','SO3','N2O4','HNO3','H2SO4','O3','ClO','ClO2','benzenesulfonic','H3PO4'}
# One explicitly selected stereoisomer of the p10 constitution; no
# stereochemical information is implied by the printed line drawing.
pc['dimethylethylheptaneRR']={'InChIKey':'OBCGEYFMJYXFJV-GHMZBOCLSA-N'}
canonical={
 'dimethylethylheptaneRR':'CCC[C@@H](C)[C@H](CC)C(C)C',
 'adenine':'Nc1ncnc2[nH]cnc12',
 'guanine':'Nc1nc2[nH]cnc2c(=O)[nH]1',
 'cytosine':'Nc1nc(=O)[nH]cc1',
 'oNitroPhenol':'Oc1ccccc1[N+](=O)[O-]'
}
for k in ['biphenyl','oHydroxybenzaldehyde','methylSalicylate','fumaric',*sorted(fatty_chains)]:
 canonical[k]=pc[k]['SMILES']
def validate_geometry(mol,key):
 # Remove ALL input tags before interpreting R/S and E/Z from the coordinates.
 ref=Chem.Mol(mol)
 Chem.RemoveStereochemistry(ref)
 Chem.AssignStereochemistryFrom3D(ref,replaceExistingTags=True)
 Chem.AssignStereochemistry(ref,force=True,cleanIt=True)
 assert Chem.MolToInchiKey(ref)==pc[key]['InChIKey'],key
 assert all(n!='?'for _,n in Chem.FindMolChiralCenters(ref,includeUnassigned=True)),key
 if key=='dimethylethylheptaneRR':assert [n for i,n in Chem.FindMolChiralCenters(ref)]==['R','R']
 if key=='aminobutyricS':assert [n for i,n in Chem.FindMolChiralCenters(ref)]==['S']
 if key in mirror_keys:
  assert [n for i,n in Chem.FindMolChiralCenters(ref)]==[key[-1]],key
 double=[str(b.GetStereo())[-1]for b in ref.GetBonds()if b.GetStereo()]
 expected={'fumaric':'E','maleic':'Z','oleic':'Z','elaidic':'E','linoleic':'ZZ',
  'diphenylbutadiene':'EE','bisDemethoxycurcumin':'EE','cis2butene':'Z',
  'trans2butene':'E','retinal':'EEEE','retinol':'EEEE','cinnamicE':'E','chlorogenic':'E'}
 if key in expected:assert sorted(expected[key])==sorted(double),key
 elif key.endswith(('E','Z')):
  assert double and sorted(key[-len(double):])==sorted(double),(key,double)
 return ref
def canonical_molecule(key):
 m=Chem.AddHs(Chem.MolFromSmiles(canonical[key]))
 params=AllChem.ETKDGv3();params.randomSeed=4026;params.numThreads=1
 codes=AllChem.EmbedMultipleConfs(m,numConfs=36,params=params)
 if key in fatty_chains:
  # Start from extended carbon chains, retaining the prescribed C=C geometry.
  # The single bonds are free to relax during MMFF optimization.
  assert all(m.GetAtomWithIdx(i).GetSymbol()=='C'for i in range(18)),key
  for j in codes:
   c=m.GetConformer(j)
   for i in range(15):
    if m.GetBondBetweenAtoms(i+1,i+2).GetBondTypeAsDouble()==1:
     Chem.rdMolTransforms.SetDihedralDeg(c,i,i+1,i+2,i+3,180.)
 assert AllChem.MMFFHasAllMoleculeParams(m)
 results=AllChem.MMFFOptimizeMoleculeConfs(m,maxIters=1200)
 best=min([i for i in codes if results[i][0]==0],key=lambda i:results[i][1])
 chosen=Chem.Mol(m,confId=best)
 if key in fatty_chains:
  D=Chem.rdMolTransforms.GetBondLength(chosen.GetConformer(),0,17)
  assert (D>20 if key in ['stearic','elaidic']else 13<D<20), (key,D)
 if key in ['oNitroPhenol','oHydroxybenzaldehyde','methylSalicylate']:
  O,H=chosen.GetSubstructMatch(Chem.MolFromSmarts('[O;H1]-[#1]'))
  C=chosen.GetConformer()
  a=min([z.GetIdx()for z in chosen.GetAtoms()if z.GetSymbol()=='O'and z.GetIdx()!=O],key=lambda x:Chem.rdMolTransforms.GetBondLength(C,x,H))
  dist=Chem.rdMolTransforms.GetBondLength(C,a,H)
  angle=Chem.rdMolTransforms.GetAngleDeg(C,O,H,a)
  print(key,'contact',dist,angle)
  assert 1.45<dist<2.3 and angle>120
 print('MMFF preferred geometry',key,best,results[best][1])
 return chosen
def add(row):
 key,n,p,group,shape,tag,cond,info,*meta=row
 ref=safe_anchor(n,p,key)
 if key in gas_length:
  sm=pc[key]['SMILES'];mol=Chem.AddHs(Chem.MolFromSmiles(sm))
  z=gas_coordinates(key,mol)
  inchi=Chem.MolToInchiKey(mol)
  assert inchi==pc[key]['InChIKey'],key
  formula=key
  source='PySCF · 气相 PBE0/def2-TZVP'
  url='https://pyscf.org/user/dft.html'
 elif key in canonical:
  sm=canonical[key]
  mol=canonical_molecule(key)
  formula=rdMolDescriptors.CalcMolFormula(mol)
  z=molecular_atoms(mol)
  inchi=Chem.MolToInchiKey(mol)
  assert pc[key]['InChIKey']==inchi
  validate_geometry(mol,key)
  source='RDKit · MMFF94'
  url='https://www.rdkit.org/docs/GettingStartedInPython.html#working-with-3d-molecules'
 elif meta:
  sm=meta[0];mol=Chem.AddHs(Chem.MolFromSmiles(sm))
  record=NIST[key]
  source='NIST CCCBDB';url=record['url']
  if key=='COCl2':source='NIST CCCBDB · 实验内坐标重建'
  z=coordinates_nist(mol,record)
  formula=key if (key in search_aliases) or key in 'H2SO4 ClO HNO3 HClO SO2 SO3 NO NO2 CS2 CO O3 F2 Br2 I2 N2O4'.split() else rdMolDescriptors.CalcMolFormula(mol)
  inchi=Chem.MolToInchiKey(mol)
  if key in pc:assert inchi==pc[key]['InChIKey'],(key,inchi,pc[key])
  if key in ['NO','NO2','ClO','ClO2']:assert sum(a.GetNumRadicalElectrons() for a in mol.GetAtoms())==1
 else:
  rec=pc[key]
  sdf=Chem.SDMolSupplier('work/research/'+key+'.sdf',removeHs=False)[0]
  assert sdf.GetConformer().Is3D()
  assert str(sdf.GetProp('PUBCHEM_COMPOUND_CID'))==str(rec['CID'])
  assert Chem.MolToInchiKey(sdf)==rec['InChIKey'],key
  sdf=validate_geometry(sdf,key)
  inchi=Chem.MolToInchiKey(sdf);sm=rec['SMILES']
  assert inchi==rec['InChIKey']==Chem.MolToInchiKey(Chem.MolFromSmiles(sm)),key
  assert all(v!='?' for i,v in Chem.FindMolChiralCenters(sdf,includeUnassigned=True)),key
  assert all(a.GetTotalNumHs()==0 for a in sdf.GetAtoms()),key
  z=molecular_atoms(sdf);mol=sdf
  source='PubChem 3D · CID '+str(rec['CID'])
  url='https://pubchem.ncbi.nlm.nih.gov/compound/'+str(rec['CID'])+'#section=3D-Conformer'
  formula=rec['MolecularFormula']
  assert formula==rdMolDescriptors.CalcMolFormula(mol),key
  if key in ('H2CO3','H3PO4'):formula=key
  if key=='CCl3H':formula='CHCl3'
  if key in ('halogenS','halogenR'):formula='CHBrClF'
 assert re.fullmatch(r'[A-Za-z0-9]+',formula)
 if key in search_aliases:
  atom_counts=Counter()
  for elem,count in re.findall(r'([A-Z][a-z]?)([0-9]*)',formula):atom_counts[elem]+=int(count or '1')
  assert atom_counts==Counter(a[0]for a in z),(key,formula)
  assert sum(a.GetFormalCharge()for a in mol.GetAtoms())==0,key
 rings=[list(ring) for ring in mol.GetRingInfo().AtomRings() if all(mol.GetAtomWithIdx(i).GetIsAromatic()for i in ring)]
 # Never superimpose independent benzene circles on fused aromatic rings.
 if rings and (len(set(itertools.chain.from_iterable(rings)))!=sum(map(len,rings)) or
               any(len(r)!=6 or any(mol.GetAtomWithIdx(i).GetSymbol()!='C'for i in r)for r in rings)):
  mol=Chem.Mol(mol);Chem.Kekulize(mol,clearAromaticFlags=True)
  rings=[]
 bonds=[[e.GetBeginAtomIdx(),e.GetEndAtomIdx(),e.GetBondTypeAsDouble()]for e in mol.GetBonds()]
 style='links' if key in only_connection else 'nitro' if mol.HasSubstructMatch(Chem.MolFromSmarts('[N+](=[O])-[O-]')) else ''
 keys=[]
 if key in mirror_keys:keys+=['对映异构体','不对称碳','手性分子','手性碳','镜像']
 if formula=='C4H10O':keys+=['试剂X','构造异构','C4H10O','丁醇与醚','图1-4-3','核磁共振氢谱']
 if key.startswith('2butanol'):keys+=['2-丁醇','丁-2-醇','仲丁醇','羟基位置']
 if key=='isobutylcyanoacrylate':keys+=['图3-2-6','图3-2-7','质谱','红外光谱','核磁共振氢谱','异丁基']
 if '2butene' in key:keys+=['顺反异构','立体异构','2-丁烯']
 if 'Butane' in key or 'Pentane' in key:keys+=['构造异构','碳链异构','同分异构体']
 if key.endswith(('Xylene','NitroPhenol')):keys+=['位置异构','邻间对','同分异构体']
 if key=='aspirin':keys+=['乙酰水杨酸']
 if 'cyanoacrylate' in key:keys+=[{'methylcyanoacrylate':'501','ethylcyanoacrylate':'502','butylcyanoacrylate':'504','octylcyanoacrylate':'508','isobutylcyanoacrylate':'医用胶样品','methoxyethylcyanoacrylate':'改性结构A'}[key],'黏合剂','氰基丙烯酸酯','加聚反应']
 if key in ['glyala','alagly']:keys+=['肽键','脱水缩合','氨基酸','二肽','蛋白质']
 if key in ['glucoseA','glucoseB','fructoseB','glucoseLin','fructoseLin']:keys+=['单糖','糖类','链式结构','环式结构']
 if key in ['glycine','alanineS','alanineR','glutamic','lysine','cysteine','phenylalanine','methionine']:keys+=['α-氨基酸','氨基','羧基','蛋白质']
 if key in ['adenine','guanine','thymine','cytosine','uracil','ribose','deoxyribose']:keys+=['核酸','核苷酸','碱基配对']
 if key in search_aliases:
  keys+=search_aliases[key].split()
  if formula=='C5H10O' and shape in ['醛','酮']:keys+=['C5H10O','同分异构体','醛和酮','构造异构']
  if formula=='C10H14' and shape=='芳香烃':keys+=['单侧链','构造异构','同分异构体']
  if key in ['valine','leucine','ile','trp','thr']:keys+=['α-氨基酸','蛋白质','必需氨基酸','氨基','羧基']
  if tag.startswith(('E','Z')):keys+=['顺反异构','立体异构']
  keys=list(dict.fromkeys(keys))
 molecules.append(dict(id=key,name=n,formula=formula,group=group,shape=shape,tag=tag,condensed=cond if cond!='-' else '',info=info,ref=ref,source=source,url=url,smiles=sm,inchiKey=inchi,atoms=z,bonds=bonds,rings=rings,extended=True,keys=keys,bondStyle=style))
for line in Path('tools/model_guide.txt').read_text().splitlines():
 if line and not line.startswith('#'):add(line.split())
def fullerene():
 # Truncate all oriented edges of an icosahedron by the measured 5/6 shell
 # edge length. See Hedberg et al. Science 254 (1991), 410-412, DOI below.
 phi=(1+math.sqrt(5))/2
 h=np.array([np.roll(np.array([0,a,b*phi],float),i) for a in (1,-1) for b in (1,-1)for i in range(3)])
 r5,r6=1.458,1.401
 oriented=[(a,b)for a,b in itertools.permutations(range(12),2)if abs(np.linalg.norm(h[a]-h[b])-2)<1e-6]
 assert len(oriented)==60
 z=np.array([h[a]*(r5+r6)/2+h[b]*r5/2 for a,b in oriented])
 diam=2*np.linalg.norm(z[0])
 # The paper reports thermal averages. An ideal static structure based on
 # the central values for both bond lengths yields 7.12417 Å, slightly
 # larger than the independently reported 7.113(10) Å diameter.
 assert abs(diam-7.1241675046)<1e-8,diam
 bonds=[];adj=[set()for i in z];lengths=[]
 for i,j in itertools.combinations(range(60),2):
  d=np.linalg.norm(z[i]-z[j])
  if d>1.5:continue
  assert min(abs(d-r5),abs(d-r6))<1e-8
  bonds.append([i,j,1 if abs(d-r5)<1e-8 else 2])
  adj[i].add(j);adj[j].add(i)
  lengths.append(round(d,4))
 assert Counter(lengths)=={1.458:60,1.401:30}
 assert all(len(a)==3 for a in adj)
 cycles=set()
 def walk(p):
  if len(p)>6:return
  for j in adj[p[-1]]:
   if j==p[0] and len(p)>=3:cycles.add(tuple(sorted(p)))
   if j not in p and j>p[0]:walk(p+[j])
 for i in range(60):walk([i])
 assert Counter(map(len,cycles))=={5:12,6:20}
 faces=sorted(cycles,key=lambda p:(-np.mean(z[list(p),2]),p))
 marks=[dict(name=('五元环'if n==5 else'六元环'),atoms=next(p for p in faces if len(p)==n)) for n in (5,6)]
 d=dict(id='C60',formula='C60',name='足球烯',group='应用',shape='笼状分子',tag='碳的同素异形体',info='60个碳原子构成12个五元环和20个六元环。测量五、六元环共用的边与两个六元环共用的边，比较两类键长。',ref=[3,112],source='气相衍射拟合 · Hedberg 等',url='https://doi.org/10.1126/science.254.5030.410',atoms=[['C',*list(p.round(7))]for p in z],bonds=bonds,rings=[],keys=['富勒烯','足球烯','C60','同素异形体','五元环','六元环','碳单质'],bondStyle='links',pose=[0,0,0,1],condensed='',extended=True,marks=marks)
 print('C60',round(diam,6),'Å',Counter(lengths),Counter(map(len,cycles)))
 return d
molecules.append(fullerene())
def addmarks(m):
 if m['id']=='C60':return
 # For NIST and core data the SMILES atom order defines the mapping. For
 # PubChem, SDF atom order defines the mapping. Assert complete identity.
 if m['source'].startswith('PubChem'): mol=Chem.SDMolSupplier('work/research/'+m['id']+'.sdf',removeHs=False)[0]
 else: mol=Chem.AddHs(Chem.MolFromSmiles(m['smiles']))
 assert [a.GetSymbol()for a in mol.GetAtoms()]==[a[0]for a in m['atoms']],m['id']
 assert {tuple(sorted((b.GetBeginAtomIdx(),b.GetEndAtomIdx()))) for b in mol.GetBonds()}=={tuple(sorted(b[:2]))for b in m['bonds']},m['id']
 m['inchiKey']=Chem.MolToInchiKey(mol)
 marks=[]
 def mark(name,atoms):
  ids=sorted(set(atoms))
  if ids and len(ids)<len(m['atoms']) and not any(w['atoms']==ids for w in marks):marks.append(dict(name=name,atoms=ids))
 if m['id'] in search_aliases or m['id'] in ['alanineS','alanineR','lacticS','lacticR','halogenR','halogenS','glyala','alagly','glyceraldehydeS','glyceraldehydeR','methylButanolR','methylButanolS','2butanolS','2butanolR','artemisinin','lysine','glutamic','cysteine','methionine','phenylalanine']:
  mark('手性碳',[i for i,n in Chem.FindMolChiralCenters(mol) if mol.GetAtomWithIdx(i).GetSymbol()=='C'])
 hemi=set()
 if m['id'] in ['glucoseA','glucoseB','fructoseB','alphamaltose','sucrose','ribose','deoxyribose']:
  centers=[a.GetIdx() for a in mol.GetAtoms()if a.GetSymbol()=='C' and sum(b.GetSymbol()=='O' for b in a.GetNeighbors())==2]
  mark('异头碳',centers)
  bridge=set()
  for i in centers:
   for oxygen in mol.GetAtomWithIdx(i).GetNeighbors():
    if oxygen.GetSymbol()!='O' or oxygen.IsInRing():continue
    hs=[v.GetIdx() for v in oxygen.GetNeighbors() if v.GetSymbol()=='H']
    if hs:hemi|={oxygen.GetIdx(),*hs}
    else:bridge.add(oxygen.GetIdx())
  assert len(hemi)==(0 if m['id']=='sucrose'else 2)
  assert len(bridge)==int(m['id'] in ['alphamaltose','sucrose'])
  mark('半缩酮羟基'if m['id']=='fructoseB'else '半缩醛羟基',hemi)
  mark('糖苷桥氧',bridge)
 if m['id'] in ['cis2butene','trans2butene','oXylene','mXylene','pXylene','nButane','iButane','nPentane','neoPentane','iPentane']:
  mark('甲基', [i for g in mol.GetSubstructMatches(Chem.MolFromSmarts('[CH3]([#1])([#1])[#1]')) for i in g])
 if m['id']in search_aliases:
  k=m['id']
  if k in ('hexene3Z','hexene3E'):
   attached=mol.GetSubstructMatches(Chem.MolFromSmarts('[CH3][CH2][CH]=[CH]'))
   assert len(attached)==2
   mark('两个乙基的碳',[i for a in attached for i in a[:2]])
  if k=='P4':mark('一个三角形面',[0,1,2])
  if k=='COCl2':mark('羰基',mol.GetSubstructMatch(Chem.MolFromSmarts('C=O')))
  if k=='HCN':mark('碳氮三键',mol.GetSubstructMatch(Chem.MolFromSmarts('C#N')))
  if k in ['H2CO3','H3PO4','HNO2']:
   mark('O—H键',[i for g in mol.GetSubstructMatches(Chem.MolFromSmarts('[O]-[#1]'))for i in g])
  if k in ['CF4','CBr4']:mark('一条碳卤键',mol.GetSubstructMatch(Chem.MolFromSmarts('C-[F,Br]')))
  if k in ['GeH4','SiH4','SnH4','PH3','PCl3','AsH3','SbH3','NF3','H2Se','H2Te','HgCl2','ClO2','NOCl']:
   mark('中心原子',[a.GetIdx()for a in mol.GetAtoms()if a.GetDegree()>1])
 if m['group']!='无机':
  patterns=[
   ('碳碳双键','[C]=[C]'),('碳碳三键','[C]#[C]'),('过氧键','O-O'),('氰基','[C]#[N]'),('硝基','[N+](=[O])-[O-]'),
   ('羧基','[C](=[O])-[O]-[#1]'),('酯基','[C](=[O])-[O;X2]-[C,c;!$(C=O)]'),
   ('醛基','[C;H1,H2](=[O])-[#1]'),('酮羰基','[C;$(C([#6])([#6])=O)]=O'),
   ('胺基','[N;H2;!$(N-[C]=O)]([#1])[#1]'),
   ('酚羟基','[O;$([O]-[c])]-[#1]'),('醇羟基','[O;$([O]-[C;X4])]-[#1]'),
   ('醚键','[C;X4]-[O]-[C;X4]'),('碳卤键','[#6]-[F,Cl,Br,I]'),('苯环','c1ccccc1')]
  if m['id'] in ['glyala','alagly']:patterns.insert(0,('肽键','C(=O)-N-[#1]'))
  if m['id'] in ['urea','acetamide']:patterns.insert(0,('酰胺基','C(=O)-N([#1])[#1]'))
  if m['id']=='urea':patterns.insert(0,('羰基','C=O'))
  if m['id']=='cysteine': patterns.insert(0,('巯基','[S]-[#1]'))
  if m['id']=='aceticAnhydride':patterns.insert(0,('酸酐基','C(=O)-O-C(=O)'))
  key=m['id']
  if key in search_aliases:
   if key in ['oHydroxybenzaldehyde','methylSalicylate']:
    donor,h,_=mol.GetSubstructMatch(Chem.MolFromSmarts('[O](-[#1])-[c]'))
    _,acceptor=mol.GetSubstructMatch(Chem.MolFromSmarts('[C]=[O]'))
    mark('分子内氢键位置',[donor,h,acceptor])
   if key in ['pentanal','pentanone2','pentanone3','methylbutanal2R','methylbutanal2S',
              'methylbutanal3','dimethylpropanal','methylbutanone3']:
    patterns.append(('甲基','[CH3]([#1])([#1])[#1]'))
   if m['group']=='烃'and len(m['atoms'])>=13 and key not in ['hexadecane']:
    patterns.append(('甲基','[CH3]([#1])([#1])[#1]'))
   if key in ['formamide','propionamide']:patterns.insert(0,('酰胺基','C(=O)-N([#1])[#1]'))
   if key=='alanineDipep':patterns.insert(0,('肽键','C(=O)-N-[#1]'))
   if key=='glutathione':
    # Glutamate uses the gamma-carboxyl group. The other amide is the
    # conventional cysteinyl-glycine peptide bond.
    for a,o,n,h in mol.GetSubstructMatches(Chem.MolFromSmarts('C(=O)-N-[#1]')):
     side=any(x.GetAtomicNum()==6 and x.GetTotalNumHs(includeNeighbors=True)==2 for x in mol.GetAtomWithIdx(a).GetNeighbors())
     mark('γ-谷氨酰键'if side else '常规肽键',[a,o,n,h])
    assert sum('键' in w['name']for w in marks)==2
    patterns.insert(0,('巯基','[S]-[#1]'))
   if key in ['vitaminc','vinylOH']:patterns.insert(0,('烯醇羟基','[O;$([O]-[C]=[C])]-[#1]'))
   if key in ['ethyleneoxide','epichlorohydrinR','epichlorohydrinS']:
    patterns.insert(0,('环氧基','[O]1-[C]-[C]-1'))
   if key=='benzenesulfonic':patterns.insert(0,('磺酸基','S(=O)(=O)-O-[#1]'))
   if key=='CH3COCl':patterns.insert(0,('酰氯基','C(=O)-Cl'))
   if key in ['anisole','eugenol','sesamol']:patterns.insert(0,('醚键','[c]-[O]-[C;X4]'))
   if key=='coumarin':
    patterns.insert(0,('内酯基','[c](=[O]):[o]'))
    # The two CH carbons of the alpha-pyrone moiety, in its Kekulé drawing.
    u,v,*_=mol.GetSubstructMatch(Chem.MolFromSmarts('[cH]:[cH]:[c](=[O]):[o]'))
    mark('碳碳双键',[u,v])
   if key=='vitaminc':patterns.insert(0,('内酯基','[C](=[O])-[O;R]'))
   if key in ('DMC','EMC','DEC') or 'Carbonate' in key:
    patterns.insert(0,('碳酸酯基','[O]-[C](=[O])-[O]'))
   if key in ('oHydroxybenzaldehyde','pHydroxybenzaldehyde','oCresol','mCresol','pCresol','tribromoPhenol'):
    mark('取代位置',[a.GetIdx()for a in mol.GetAtoms()if a.GetIsAromatic()and any(not b.GetIsAromatic() and b.GetSymbol()!='H'for b in a.GetNeighbors())])
  for label,smarts in patterns:
   if label=='醚键'and m['group']=='生物':continue
   if label=='醛基' and m['id']in ['HCOOH','methylformate','ethylformate','formamide']:label='H—C=O 片段'
   if label=='醛基' and m['id']=='HCHO':mark('羰基',[i for i,a in enumerate(m['atoms'])if a[0]!='H']);continue
   ids=[]
   for g in mol.GetSubstructMatches(Chem.MolFromSmarts(smarts)):
    if label=='酯基':g=g[:-1]
    if label=='醇羟基'and hemi.intersection(g):continue
    if m['id']=='oxalic'and label=='羧基'and ids:continue
    if m['id']=='glyoxal'and label=='醛基'and ids:continue
    ids.extend(g)
   if m['id']=='oxalic'and label=='羧基':label='一个羧基'
   if m['id']=='glyoxal'and label=='醛基':label='一个醛基'
   mark('氨基' if label=='胺基'else label,ids)
  mark('碳原子',[a.GetIdx()for a in mol.GetAtoms()if a.GetSymbol()=='C'])
 for k in ('O','N','Br','S'):
  if len(m['atoms'])>=5:mark(dict(O='氧原子',N='氮原子',S='硫原子',Br='溴原子')[k],[a.GetIdx()for a in mol.GetAtoms() if a.GetSymbol()==k])
 if m['id']in search_aliases:
  for k,label in [('Cl','氯原子'),('F','氟原子'),('I','碘原子')]:
   mark(label,[a.GetIdx()for a in mol.GetAtoms() if a.GetSymbol()==k])
  assert len(marks)==len(set(z['name']for z in marks)),m['id']
 m['marks']=marks
for m in molecules:
 addmarks(m)
 print(m['id'],m['formula'],' '.join(x['name']for x in m['marks']))
assert len(molecules)==len(set(m['id'] for m in molecules))
print('TOTAL',len(molecules),Counter(m['source'].split(' · ')[0]for m in molecules))
Path('src/models.json').write_text(json.dumps(molecules,ensure_ascii=False,separators=(',',':')))
