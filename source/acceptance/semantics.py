"""Independent structural checks for molecular classifications and explicit 3-D shape labels.
The coordinate and structural identities are checked separately by models.py. This probe
compares the text actually rendered by the browser in the same build with structure,
functional groups, named polarities and selected stereocentre and family predicates.
"""
from collections import Counter
from itertools import combinations
from math import dist
import os, re
import numpy as np
from rdkit import Chem, RDLogger
from checks import xyz,angle,require
from evidence import SRC,DIST,Evidence,cmdline,read,sha

RDLogger.DisableLog('rdApp.warning')
# Each ID in the first list has a published shape claim that can be tested from xyz.
GEOMETRY={k:label for label,ids in [
 ('正四面体形','CH4 CCl4 P4 CF4 CBr4 SiH4 GeH4 SnH4'),('V形','H2O H2S'),
 ('三角锥形','NH3 PH3 PCl3 NF3 AsH3 SbH3'),('直线形','CO2 C2H2 CS2 HCN HgCl2'),
 ('平面六元环','C6H6'),('平面形','C2H4 HCHO'),('平面三角形','BF3 SO3 COCl2'),
 ('三角双锥形','PCl5'),('正八面体形','SF6'),('双原子分子','H2 N2 O2 Cl2 HCl HF CO NO F2 Br2 I2 HBr HI'),
 ('非平面形','H2O2'),('角形','SO2 O3 NO2 HClO ClO2 NOCl H2Se H2Te'),
 ('双原子微粒','ClO'),('平面结构','N2O4 HNO3 HNO2'),('近似四面体形','CH2Cl2 CCl3H'),
 ('笼状分子','C60'),('冠状八元环','S8')] for k in ids.split()}
POLARITY={k:v for v,ids in [
 ('极性','H2O NH3 HCl HF H2S CO SO2 O3 HClO CH2Cl2 CCl3H PH3 PCl3 HBr HI NOCl COCl2 NF3 AsH3 SbH3 H2Se H2Te'),
 ('非极性','CH4 CO2 C6H6 BF3 CCl4 PCl5 SF6 H2 N2 O2 Cl2 CS2 SO3 F2 Br2 I2 P4 CF4 CBr4 SiH4 GeH4 SnH4 HgCl2')
] for k in ids.split()}
def shape(data,out):
    p=xyz(data['atoms']);key=data['id'];label=data['shape'];n=len(p)
    adj=[set()for i in p]
    for i,j,b in data['bonds']:adj[i].add(j);adj[j].add(i)
    deg=list(map(len,adj));c=deg.index(max(deg));ends=sorted(adj[c])
    out.update(degrees=deg)
    if label.startswith('双原子'):
        require(n==2 and deg==[1,1],'双原子标签错误');return
    lengths=[dist(p[c],p[i]) for i in ends]
    angles=sorted(angle(p[i],p[c],p[j])for i,j in combinations(ends,2))
    origin=p-p.mean(axis=0)
    _,z,vt=np.linalg.svd(origin,full_matrices=False)
    out.update(center=c,bondLengths_A=lengths,angles_deg=angles,maxPlaneResidual_A=max(abs(origin@vt[-1])))
    if label=='直线形':
        require(z[1]<.01*z[0] and max(deg)==2,'原子中心不共线')
    elif label in ('V形','角形'):
        require(n==3 and len(angles)==1 and 70<angles[0]<165,'三原子角形不成立')
    elif label=='三角锥形':
        t=p[ends]
        h=np.cross(t[1]-t[0],t[2]-t[0])
        out['apexHeight_A']=abs(float((p[c]-t[0])@h))/np.linalg.norm(h)
        require(n==4 and max(deg)==3 and out['apexHeight_A']>.15 and max(angles)<119,'中心未离开三个配位原子的平面')
    elif label.startswith('平面'):
        require(out['maxPlaneResidual_A']<.03,'平面构型不符')
        if label=='平面三角形':
            require(n==4 and max(deg)==3 and abs(sum(angles)-360)<2 and min(angles)>90,'平面三角构型不符')
    elif label=='非平面形':require(out['maxPlaneResidual_A']>.05,'非平面构型不符')
    elif key=='P4':
        edges=[dist(u,v)for u,v in combinations(p,2)]
        out['tetrahedronEdges_A']=edges
        require(n==4 and deg==[3]*4 and max(edges)/min(edges)<1.02 and min(angles)>58,'白磷四面体顶点或边不符')
    elif label in ('正四面体形','近似四面体形'):
        limit=2 if label.startswith('正')else 8
        require(n==5 and max(deg)==4 and all(abs(a-109.471)<limit for a in angles),'四面体配位不符')
        if limit==2:require(max(lengths)/min(lengths)<1.02,'规则四面体键长不等')
    elif label=='三角双锥形':
        expected=[90]*6+[120]*3+[180]
        require(n==6 and max(deg)==5 and np.allclose(expected,angles,atol=2),'三角双锥构型不符')
        axis=[i for i in ends if any(angle(p[i],p[c],p[j])>178 for j in ends if j!=i)]
        require(len(axis)==2 and min(dist(p[i],p[c]) for i in axis)>max(dist(p[i],p[c]) for i in ends if i not in axis),'轴向长度关系不符')
    elif label=='正八面体形':
        require(n==7 and max(deg)==6 and np.allclose([90]*12+[180]*3,angles,atol=2) and max(lengths)/min(lengths)<1.02,'正八面体构型不符')
    elif key=='S8':
        require(n==8 and deg==[2]*8 and all(row[0]=='S'for row in data['atoms']),'环八硫原子组成或配位')
        require(all(v==1 for i,j,v in data['bonds']),'环八硫键级应为单键')
        ring=[0,min(adj[0])]
        for j in range(6):
            nxt,=adj[ring[-1]]-{ring[-2]}
            require(nxt not in ring,'提前闭环')
            ring.append(nxt)
        require(0 in adj[ring[-1]],'八元环未闭合')
        offsets=(origin@vt[-1])[ring]
        out.update(ring=ring,signedOffsets_A=offsets.tolist())
        require(np.all(offsets*np.roll(offsets,1)<0) and min(abs(offsets))>.2,'上下交错的冠状构型缺失')
    elif key=='C60':
        require(n==60 and set(deg)=={3} and len(data['bonds'])==90,'C60 顶点或边数不符')
        cycles=set()
        def walk(seq):
            for v in adj[seq[-1]]:
                if v==seq[0] and len(seq)>=3:cycles.add(frozenset(seq))
                elif v not in seq and v>seq[0]and len(seq)<6:walk(seq+[v])
        for i in range(n):walk([i])
        out['ringSizes']=dict(Counter(map(len,cycles)))
        require(out['ringSizes']=={5:12,6:20},'C60 五、六元环数量有误')
    else:raise ValueError('缺构型判据 '+key)

# SMARTS are tests for the necessary groups of the stated class. They do not
# attempt to predict all properties or assign a preferred IUPAC name.
PATTERNS={
 '醇羟基':'[C;X4]-[O;H1]','酚羟基':'c-[O;H1]','羟基':'[O;H1]','醛':'[C;H1,H2]=O',
 '酮':'[#6]-[C](=O)-[#6]','羧酸':'C(=O)[OH1]','醚':'[#6]-[O;X2]-[#6]',
 '酯':'[#6X3](=[O])-[O]-[#6]','酰胺':'[C](=O)-N','氨基':'[N;H2]','酸酐':'C(=O)-O-C(=O)',
 '卤代':'[#6]-[F,Cl,Br,I]','氰基':'C#N','双键':'C=C','三键':'C#C','共轭二烯':'C=C-C=C','芳环':'c1ccccc1',
 '硝基':'[N+](=O)[O-]','含氧酸':'[#6,#7,#15,#16]-[OH1]','磺酸':'S(=O)(=O)[OH1]','酰卤':'C(=O)-[F,Cl,Br,I]',
 'α氨基酸':'[NH2]-[C;X4]-C(=O)[OH1]','氰基丙烯酸酯':'C=C(-C#N)C(=O)O[#6]',
 '肽键':'[#6]-C(=O)-N-[C;X4]-C(=O)','环醚':'[#8;R]','内酯':'[#6;R](=O)@[#8;R]',
 '碳酸酯':'[#6]-O-C(=O)-O-[#6]','环状碳酸酯':'[O;R]@[C;R](=O)@[#8;R]',
 '烯醇':'C=C-[OH1]','烯二醇':'[OH1]-C=C-[OH1]','含氮芳环':'[n;R]',
 '单键':'C-C','甲基':'[CH3]','过氧键':'O-O','巯基':'[SH1]','羰基':'[#6]=O',
 '三元环':'[r3]','四元环':'[r4]','五元环':'[r5]','六元环':'[r6]','苄基':'c-[CH2]',
 '碳氯键':'[#6]-Cl','碳溴键':'[#6]-Br','碳碘键':'[#6]-I','同碳二氯':'Cl-[#6]-Cl',
 '烯丙基':'C=C-[CH2]','甲酯':'C(=O)-O-[CH3]','甲酸酯':'[CH1](=O)O[#6]',
 '伯醇':'[CH2]-[OH1]','仲醇':'[CH]-[OH1]','叔醇':'[C;H0;X4]-[OH1]','环氧基':'[O;r3]',
 '端位双键':'[CH2]=C','内部双键':'[#6]-C=C-[#6]','端位三键':'[CH1]#C','内部三键':'[#6]-C#C-[#6]',
 '乙烯基':'[CH2]=[CH1]','醇醚':'[C;X4]-O-[C;X4]','硫醚':'C-S-C','季碳':'C-[C;X4;H0](-C)(-C)-C'}
PATTERNS={k:Chem.MolFromSmarts(v)for k,v in PATTERNS.items()}
assert all(PATTERNS.values())
# Numeric suffix requires at least that many independent matches.
GROUPS={
 '腈':'氰基','有机过氧化物':'过氧键',
 '醇':'醇羟基','二元醇':'醇羟基2','三元醇':'醇羟基3','酚':'酚羟基','二元酚':'酚羟基2','醚':'醚',
 '醛':'醛','二元醛':'醛2','酮':'酮','羧酸':'羧酸','酯':'酯','卤代烃':'卤代',
 '含氧酸':'含氧酸','二元羧酸':'羧酸2','芳香酸':'芳环 羧酸','取代羧酸':'羧酸 卤代','酸酐':'酸酐',
 '酰胺':'酰胺','胺':'氨基','芳香胺':'氨基 芳环','羟基醛':'醛 醇羟基','羟基酸':'羧酸 羟基2',
 'α-氨基酸':'α氨基酸','二肽':'肽键','三肽':'肽键2','单糖':'醇羟基4','双糖':'醇羟基7','戊糖':'醇羟基3',
 '嘌呤碱基':'含氮芳环4','嘧啶碱基':'含氮芳环2','倍半萜内酯':'内酯 过氧键','芳香族化合物':'芳环',
 '杂环化合物':'含氮芳环','硝基化合物':'硝基','不饱和酸':'羧酸 双键','二元胺':'氨基2',
 '瞬干胶单体':'氰基丙烯酸酯','医用胶单体':'氰基丙烯酸酯','芳香二元酸':'芳环 羧酸2','加聚单体':'双键',
 '芳香卤代烃':'芳环 卤代','芳香磺酸':'芳环 磺酸','芳香醛':'芳环 醛','芳香醚':'芳环 醚',
 '多官能团化合物':'酚羟基 羰基','烯醇':'烯醇','环醚':'环醚','卤代醇':'卤代 醇羟基',
 '不饱和二元醇':'醇羟基2 双键','醚醇':'醇羟基 醚','环酮':'酮','羟基腈':'醇羟基 氰基','不饱和醛':'醛 双键',
 '不饱和醇':'醇羟基 双键','不饱和二元酸':'双键 羧酸2','芳香羟基酸':'芳环 酚羟基 羧酸',
 '饱和脂肪酸':'羧酸','不饱和脂肪酸':'双键 羧酸','芳香酯':'芳环 酯','酰卤':'酰卤','芳香二胺':'芳环 氨基2',
 '双齿配体':'含氮芳环2','大环聚醚':'环醚4','内酯':'内酯','卤代酯':'卤代 酯','含氰基的酯':'氰基 酯',
 '氨基酸':'氨基 羧酸','芳香二酯':'芳环 酯2','杂环二元酸':'环醚 羧酸2','酮醛':'酮 醛','酮酸':'酮 羧酸',
 '碳酸酯':'碳酸酯','环状碳酸酯':'环状碳酸酯','交联单体':'酯2 双键2','手性分子':'卤代',
 '烷烃':'单键','烯烃':'双键','炔烃':'三键','共轭二烯烃':'共轭二烯','芳香烃':'芳环',
 '环烷烃':'单键','环烯烃':'双键','环二烯烃':'双键2','多环芳烃':'芳环2','稠环芳烃':'芳环2'}
TAGS={
 '羟基':'羟基','碳碳双键':'双键','碳碳三键':'三键','碳碳单键':'单键','甲基':'甲基',
 '六元环':'六元环','酚羟基':'酚羟基','醚键':'醚','醛基':'醛','羰基':'羰基','羧基':'羧酸','酯基':'酯',
 '过氧键':'过氧键','两个羟基':'羟基2','端位双键':'端位双键','末端双键':'端位双键','内部双键':'内部双键',
 '共轭体系':'共轭二烯','共轭双键':'共轭二烯','共轭二烯':'共轭二烯','乙烯基':'乙烯基','氨基':'氨基',
 '伯醇':'伯醇','仲醇':'仲醇','叔醇':'叔醇','三个羟基':'羟基3','两个羧基':'羧酸2','三个羧基':'羧酸3',
 '酸酐基':'酸酐','酰胺基':'酰胺','醛糖':'醛','酮糖':'酮','三元环':'三元环','四元环':'四元环','五元环':'五元环',
 '羧基和酯基':'羧酸 酯','硝基':'硝基','双键与羧基':'羧酸 双键','双键与酯基':'酯 双键','巯基':'巯基',
 '碳氮三键':'氰基','氰基':'氰基','甲酯':'甲酯','苄基':'苄基','两个氨基':'氨基2','两个甲基':'甲基2',
 '端位三键':'端位三键','内部三键':'内部三键','季碳':'季碳','六个甲基':'甲基6','醇羟基':'醇羟基',
 '同碳二氯':'同碳二氯','三个硝基':'硝基3','两个酚羟基':'酚羟基2','三个酚羟基':'酚羟基3',
 '二酮式':'酮2','两个醛基':'醛2','酮羰基':'酮','烯键与醛基':'醛 双键','硫醚':'硫醚',
 '酚羟基和酯基':'酚羟基 酯','甲酸酯':'甲酸酯','两个苯环':'芳环2','磺酸基':'磺酸','游离羧基':'羧酸',
 '酰氯基':'酰卤','两个甲酯基':'甲酯2','烯二醇':'烯二醇','两个双键':'双键2','交联单体':'双键2',
 '两个端羟基':'醇羟基2','环氧基':'环氧基','一个醚氧':'醇醚','两个醚氧':'醇醚2',
 '四个醚氧':'醇醚4','五个醚氧':'醇醚5','六个醚氧':'醇醚6','三个甲基':'甲基3',
 **{k:k for k in ['碳氯键','碳溴键','碳碘键','烯丙基','两个羰基']}}
TAGS['两个羰基']='羰基2'
COUNTS={'两个氯':('Cl',2),'三个氯':('Cl',3),'两个溴':('Br',2),'三个溴':('Br',3),'四个溴':('Br',4),
        '两个氮':('N',2),'十六碳':('C',16),'十八碳':('C',18)}
HYDRO=set('烷烃 烯烃 炔烃 共轭二烯烃 芳香烃 环烷烃 环烯烃 环二烯烃 多环芳烃 稠环芳烃'.split())
def groups(data,out):
    label=data['shape'];tag=data['tag'];key=data['id']
    if key=='C60':return
    molecule=Chem.MolFromSmiles(data['smiles'])
    require(molecule is not None,'SMILES 无法识别')
    counts=Counter(row[0]for row in data['atoms'])
    checks={}
    def test(desc):
        for token in desc.split():
            what,n=re.fullmatch(r'([^\d]+)(\d*)',token).groups()
            hits=len(molecule.GetSubstructMatches(PATTERNS[what]))
            checks[what]=hits
            require(hits>=int(n or 1),what+' 在图中不足 '+str(n or 1))
    out['groupMatches']=checks
    if key not in GEOMETRY:
        if label in HYDRO:
            require(set(counts)=={'H','C'},'烃只含 C、H，另有 '+str(set(counts)-{'H','C'}))
            rings=molecule.GetRingInfo().NumRings()
            if label in ('烷烃','烯烃','炔烃','共轭二烯烃'):require(not rings,'开链烃成环')
            if label.startswith('环'):require(rings>=1,'环烃无环')
            if label in ('烷烃','环烷烃','烯烃','炔烃','共轭二烯烃','环烯烃','环二烯烃'):
                unsat=counts['C']+1-counts['H']/2
                out['unsaturation']=unsat
                require(unsat=={'烷烃':0,'环烷烃':1,'烯烃':1,'炔烃':2,'共轭二烯烃':2,'环烯烃':2,'环二烯烃':3}[label],'氢缺指数和构型不符')
        require(label in GROUPS,'新分类缺判据 '+label)
        test(GROUPS[label])
        if label=='戊糖':require(counts['C']==5,'戊糖碳数')
        if label in ('单糖','双糖'):
            require(counts==({'C':6,'O':6,'H':12} if label=='单糖' else {'C':12,'O':11,'H':22}),'本课例糖分子式有误')
        if label=='饱和脂肪酸':require(not molecule.HasSubstructMatch(PATTERNS['双键']),'饱和脂肪酸含烯键')
    if tag in TAGS:test(TAGS[tag])
    if tag in COUNTS:
        sym,n=COUNTS[tag]
        require(counts[sym]==n,'元素计数和标签不同 '+tag)
    if tag in ('直链','支链','甲基支链'):
        branch=max(sum(t.GetSymbol()=='C'for t in a.GetNeighbors())for a in molecule.GetAtoms()if a.GetSymbol()=='C')
        require((branch<=2)==(tag=='直链'),'碳链支化标签不同')
    if tag in ('E构型','Z构型'):
        stereo=[str(b.GetStereo()) for b in molecule.GetBonds() if b.GetBondType()==Chem.BondType.DOUBLE and
                b.GetStereo() not in (Chem.BondStereo.STEREONONE,Chem.BondStereo.STEREOANY)]
        out['alkeneStereo']=stereo
        require(stereo==['STEREO'+tag[0]],'双键构型标签与结构不符')
    if tag=='自由基':require(sum(a.GetNumRadicalElectrons()for a in molecule.GetAtoms())%2==1,'自由基未见未成对电子')
    if tag in ('S构型','R构型','无手性碳','两个手性碳'):
        stereo=Chem.FindMolChiralCenters(molecule,includeUnassigned=True,useLegacyImplementation=False)
        out['stereocenters']=stereo
        if tag in ('S构型','R构型'):require([v for _,v in stereo]==[tag[0]],'手性标签与结构不符')
        else:require(len(stereo)==(2 if tag=='两个手性碳'else 0),'手性碳计数')
    if tag in ('E构型','Z构型','反反式','反顺式','顺顺式','两个顺式双键','顺式','反式'):
        bonds=[str(b.GetStereo()).replace('STEREO','') for b in molecule.GetBonds() if b.GetBondTypeAsDouble()==2]
        out['doubleBondStereo']=bonds
        goal={'E构型':'E','Z构型':'Z','反反式':'EE','反顺式':'EZ','顺顺式':'ZZ','两个顺式双键':'ZZ','顺式':'Z','反式':'E'}[tag]
        require(sorted(b for b in bonds if b in ('E','Z'))==sorted(goal),'双键立体标签与结构不符')
    if tag in ('邻位','间位','对位','1,2-位','1,3-位','1,4-位'):
        targets={'邻位':1,'间位':2,'对位':3,'1,2-位':1,'1,3-位':2,'1,4-位':3}
        ring=molecule.GetSubstructMatch(PATTERNS['芳环'])
        hits=[i for i,k in enumerate(ring) if molecule.GetAtomWithIdx(k).GetDegree()==3]
        if len(hits)==2:
            separation=abs(hits[0]-hits[1]);out['ringSeparation']=min(6-separation,separation)
            require(out['ringSeparation']==targets[tag],'取代位置错误')
def run(o):
    pagefile=o.out/'sweep.json'
    files=[SRC/'models.json',DIST/'app.js',DIST/'data/models.json',pagefile]
    e=Evidence('semantics',o.out,files)
    sweep=read(pagefile)
    require(sweep['versionAtStart']==sweep['versionAtFinish']==e.data['versionAtStart'],'浏览器实测与模型构建号不同')
    require(sweep['input']['dist/app.js']==sha(DIST/'app.js'),'实测程序改变')
    pages={z['id']:z['actual']for z in sweep['cases']}
    exported=read(DIST/'data/models.json')
    e.data['scope']='逐一核模型类别对应的必要结构、明确几何构型、极性和已定义的结构标签。官能团数量为 SMARTS 独立匹配数，用于判断必要条件，不能据此推断全部性质。显示文字取同构建 sweep.json。'
    labels=set()
    for d in read(SRC/'models.json'):
        key=d['id'];route='lab/mol/'+key;tag=d['tag'];label=d['shape'];labels.add(label)
        out=dict(name=d['name'],shape=label,tag=tag,formula=d['formula'],book='B%d-P%d'%(1+d['ref'][0],d['ref'][1]),origin=d['source'])
        try:
            text=pages[route]['detail'][0]
            out['display']=text
            require(label==exported[route]['shape'] and label in text,'类别或构型与导出、屏幕有差异')
            require(tag in text,'档案特征标签与源数据有差异')
            if key in GEOMETRY:
                require(label==GEOMETRY[key],'指定构型标签错误')
                shape(d,out)
            if key in POLARITY or tag in ('极性','非极性'):
                require(tag==POLARITY[key] and '分子极性 '+tag in text,'极性标注或显示不符')
            if key=='C6H6':
                require(all(x in text for x in ('离域','六个氢共面','两种凯库勒式','表示','不会实际轮番切换')),'苯环共面或共振说明缺失')
            if key=='NH3':
                require('107.3°'in text and '106.7°'in text and '教材'in text and '模型'in text,'教材角度与模型值未区分')
            groups(d,out)
            ok=True
        except Exception as err:ok=False;out['error']=str(err)
        e.record(route,'显示类别、构型和关键结构特征符合元素组成及原子连接，极性声明与物质相符。',out,ok,'P0',
             '先运行 sweep.py 留下同构建页面记录，再核 '+route+' 的分类、坐标、配位方向和官能团。')
    e.data['coverage']=dict(classifications=len(labels),explicitGeometry=len(GEOMETRY),polarityChecks=len(POLARITY))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
