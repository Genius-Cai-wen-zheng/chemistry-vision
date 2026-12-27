"""Check structural claims against independently read Lu Ke diagrams and exercises.

The wedge signs are transcribed from Fig. 3-1-1 on printed page 114 of book 5.
The diagram is used only as a stereochemical symbol. No spatial angle or distance
is inferred from the page, the rendered model, or its perspective projection.
"""
from collections import Counter
from itertools import combinations
from pathlib import Path
import re
import numpy as np
import pymupdf
from rdkit import Chem
from checks import require,xyz
from evidence import SRC,DIST,BASE,THIS,Evidence,cmdline,sha,read

# Independent connectivity probes from the indicated page. Some compounds
# are exercise alternatives or homologues and are not printed examples.
CASES={
 'S8':(1,100,'S1SSSSSSS1','单斜硫','正交硫 单斜硫 冠状 计算构象'),
 'chloropropane1':(5,26,'ClCCC','1-氯丙烷','端碳 2-氯丙烷'),
 'ethoxypropane':(5,56,'CCOCCC','乙醇钠','乙氧基 1-溴丙烷'),
 'butanenitrile':(5,56,'N#CCCC','NaCN','氰基 主链'),
 'ethylpropionate':(5,90,'CCOC(=O)CC','浓硫酸','丙酸 乙醇'),
 'ethylbenzoate':(5,92,'O=C(OCC)c1ccccc1','苯甲酸甲酯','苯甲酸甲酯 乙基'),
 'aminobutyricS':(5,102,'CC[C@H](N)C(O)=O','五肽','未指定构型 (S) 中性式 pH'),
 'methoxyethylcyanoacrylate':(5,107,'C=C(C#N)C(=O)OCCOC','图2-5-3','2-5-3 醚键'),
 'methoxyethanol':(5,107,'OCCOC','图2-5-3','2-5-3 醇羟基 醚键'),
 'methoxyethane':(5,138,'COCC','红外','甲乙醚 羟基'),
 'hexene1':(5,138,'C=CCCCC','丙酸','没有顺反异构 丙酸'),
 'hexene3Z':(5,138,'CC/C=C\\CC','丙酸','同侧 丙酸 不能'),
 'hexene3E':(5,138,'CC/C=C/CC','丙酸','两侧 丙酸 双键位置'),
 'butyric':(5,138,'OC(=O)CCC','丙酸','2-己烯 正丁酸 乙酸'),
 'pentanoic':(5,138,'OC(=O)CCCC','丙酸','1-己烯 正戊酸 二氧化碳'),
 'dimethylethylheptaneRR':(5,10,'CC(C)C(CC)C(C)CCC','二甲基','(3R,4R) 未指定 7个碳'),
 'jasmineE':(5,86,'O=CC=C(c1ccccc1)CCCCC','茉莉醛','正戊基 苯基 同一个 未指定 两侧'),
 'jasmineZ':(5,86,'O=CC=C(c1ccccc1)CCCCC','茉莉醛','苯基 未指定 同侧 一个醛基'),
 'artemether':(5,114,None,'图3-1-1','过氧桥 甲氧基'),
 'hexane':(5,8,'CCCCCC','同系列','直链'),
 'heptene1':(5,8,'C=CCCCCC','同系列','链端'),
 'hexyne1':(5,8,'C#CCCCC','同系列','三键'),
 'heptyne1':(5,8,'C#CCCCCC','同系列','三键')}
# (central atom, wedged substituent, next two neighbours, wedge is toward
# the viewer, order of those two neighbours in the page's y-up plane).
# Numbering is the unmodified CID 68911 order with explicit hydrogen atoms.
WEDGES=[
 (5,0,6,7,False,-1),(6,21,5,8,False,1),(7,22,5,10,False,-1),
 (8,17,6,13,False,1),(9,2,1,5,False,-1),(11,18,7,16,True,1),
 (14,19,1,15,True,1),(14,3,1,15,False,1),(16,4,2,11,True,-1)]
def artemether(v,out):
    coordinates=xyz(v['atoms']);hits=[]
    links={tuple(sorted((i,j)))for i,j,t in v['bonds']}
    require(len(coordinates)==47 and '68911'in v['url'],'不是标明的蒿甲醚构象')
    require((0,3)in links and all(v['atoms'][i][0]=='O'for i in (0,3)),'过氧桥缺失')
    for c,w,a,b,front,order in WEDGES:
        require(all(tuple(sorted((c,i)))in links for i in [w,a,b]),'图中楔形键邻域不符')
        triple=float(np.linalg.det(coordinates[[w,a,b]]-coordinates[c]))
        target=order if front else -order
        hits.append(dict(center=c+1,wedgeTo=w+1,otherNeighbours=[a+1,b+1],front=front,expectedSign=target,det_A3=triple))
        require(triple*target>.2,'手性与图 3-1-1 相反，原子行号 '+str(c+1))
    marks={m['name']:m['atoms']for m in v['marks']}
    require(set(marks['手性碳'])=={t[0] for t in WEDGES}and set(marks['过氧键'])=={0,3},'过氧桥或手性碳高亮错误')
    out['wedges']=hits
def substituents(v,out):
    p=xyz(v['atoms']);tags=[row[0] for row in v['atoms']]
    rings={i for cycle in v['rings']for i in cycle}
    ends=[(i,j)for i,j,b in v['bonds']if b==2 and tags[i]==tags[j]=='C']
    (i,j),=ends
    cgroup=set()
    for a,b,t in v['bonds']:
        if t==2 and {tags[a],tags[b]}=={'C','O'}:cgroup.add(a if tags[a]=='C'else b)
    axis=p[j]-p[i];selected=[]
    for a in [i,j]:
        candidates={c for s,t,b in v['bonds']if a in (s,t)for c in (s,t)if c not in [i,j]and tags[c]=='C'}
        if rings:candidates&=(rings|cgroup)
        high,=candidates
        selected.append(high)
    vec=[p[k]-p[c]for c,k in zip((i,j),selected)]
    normals=np.cross(vec,axis)
    cos=float(np.dot(*normals)/np.prod(np.linalg.norm(normals,axis=1)))
    expected=v['id'][-1]
    out.update(priorityNeighbors=[q+1 for q in selected],dotNormalized=cos,expectedStereo=expected)
    require(abs(cos)>.90 and ('E'if cos<0 else'Z')==expected,'高优先序取代基所在侧错误')
def check(v,ref,out):
    key=v['id'];_,_,target,_,phrases=ref
    require(all(x in v['info']for x in phrases.split()),'未交代与教材对应的说明或条件')
    molecule=Chem.MolFromSmiles(v['smiles'])
    if target:
        parsed=Chem.MolFromSmiles(target);targetKey=Chem.MolToInchiKey(parsed)
        out['expectedConnectivity']=target;out['expectedKey']=targetKey
        if key.startswith('jasmine')or key=='dimethylethylheptaneRR':
            require(v['inchiKey'].split('-')[0]==targetKey.split('-')[0],'原书构造与模型不同')
        else:require(v['inchiKey']==targetKey,'结构与独立参照式不同')
    if key=='dimethylethylheptaneRR':
        out['CIP']=Chem.FindMolChiralCenters(molecule,useLegacyImplementation=False)
        out['longestChain']=1+int(np.max(Chem.GetDistanceMatrix(molecule)))
        require(out['longestChain']==7 and [s for i,s in out['CIP']]==['R','R'],'最长链或声明的构型错误')
    if key=='artemether':artemether(v,out)
    if key.startswith(('jasmine','hexene3')):substituents(v,out)
    if key in ('hexene1','hexene3Z','hexene3E','butyric','pentanoic'):
        position=2 if key=='butyric' else 1 if key in ('hexene1','pentanoic')else 3
        chain=sorted([position,6-position])
        acid={1:'二氧化碳',2:'乙酸',3:'丙酸',4:'正丁酸',5:'正戊酸'}
        out.update(doubleBondPosition=position,carbonsAfterCleavage=chain,expectedProducts=[acid[c]for c in chain],
                   applicable='第 7 题给定直链己烯、酸性高锰酸钾强氧化。末端碳按彻底氧化处理。')
        if key.startswith('hexene3'):require(out['expectedProducts']==['丙酸']*2,'断裂结果错误')
        if key in ('butyric','pentanoic'):require(all(q in v['info'] for q in out['expectedProducts']),'缺少对应氧化产物')
def run(o):
    data=DIST/'data';catalog=read(data/'library.json')
    docs={b:BASE/'books'/catalog['books'][b-1]['asset'] for b in (1,5)}
    e=Evidence('textbook-examples',o.out,[SRC/'models.json',data/'models.json',data/'library.json',*docs.values()])
    e.data['scope']='实际原书图式、题干和举例。只按原书实/虚楔读取立体符号。三维向量均来自交付世界坐标，单位 Å。其余来源、连线和 GLB 另见 models。'
    books={b:pymupdf.open(f) for b,f in docs.items()};records={v['id']:v for v in read(SRC/'models.json')}
    exported=read(data/'models.json');assets={a['id']:a for a in catalog['assets']}
    for key,spec in CASES.items():
        b,p,title,needle,notes=spec;k='lab/mol/'+key
        n=p+catalog['books'][b-1]['offset']
        page=books[b][n-1];text=''.join(page.get_text().split())
        d=dict(expectedSource='B%d-P%d'%(b,p),pdf=docs[b].name,pdfPage=n,anchor=needle)
        try:
            v=records[key];x=exported[k];d.update(name=v['name'],formula=v['formula'],actualNote=v['info'],origin=v['source'])
            require(assets[k]['source']==d['expectedSource']and needle in text,'教材来源或印刷页无法定位')
            require(x['positions']==v['atoms']and x['guide']==v['info'],'导出坐标或文字不符')
            check(v,spec,d)
            ok=True
        except Exception as exc:d['error']=str(exc);ok=False
        e.record(k,'核对原书题干或图式、连接关系、具体例子及推断边界。适用时另核双键构型、实虚楔方向和氧化断裂。',d,ok,
            steps='查看 '+d['pdf']+' PDF 第 '+str(n)+' 页，定位“'+needle+'”，对照 #'+k+' 及同 ID 的导出 JSON。')
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
