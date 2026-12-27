"""Verify printed equations, not unbalanced search terms. Structure and condition checks are separate."""
from collections import Counter
from pathlib import Path
from math import gcd
import re
from checks import equation, algebra, formula, require, Rejected
from evidence import SRC,DIST,Evidence,cmdline,read

# Predeclared review criteria keyed to the published order, independent of the compiler's logic.
# A future change needs review if it changes any of these teaching cues.
CONSTRAINTS = [
('0 198','酸催化 温度 压强'),('1','浓硫酸 迅速 170'),('2','铜 银 加热'),('3 4 8 32','催化'),
('5 105 106 140 168','浓硫酸 加热'),('6 108 109','稀酸 加热'),('7 24 34 47 158','镍'),
('9 12 13 14 15 133 135','光照'),('10 11 17 18 19 20','氧气充足 点燃'),('16','催化 加热'),
('21 25 29 30','四氯化碳 常温|第一步'),('22','避|暗'),('23','催化'),('26','常温 避光'),
('27','500 取代'),('28','离子型'),('31 35','溴'),('33 60 79 80 130 163','剧毒|危险 仅|只用'),
('36 37','共轭二烯 溴'),('38 39 50 51 197','酸性高锰酸钾'),('40','银 加热'),
('41','催化'),('42','液溴 铁 FeBr₃'),('43','浓硝酸 浓硫酸 50 60'),('44','浓硫酸 加热'),
('45 46','催化 加热 压强'),('48 49','浓硝酸 浓硫酸 30'),
('52 55 57 58 134 136 146 161','氢氧化钠 水溶液 加热'),('53','氢氧化钠 乙醇溶液 加热'),('56','氢氧化钾 乙醇溶液 加热'),
('54','氢氧化钾 乙醇溶液 加热'),('59','氨过量'),('61','乙醇钠'),('62 64','氢溴酸 加热'),
('63','浓盐酸 氯化锌 加热'),('65','浓硫酸 140'),('66 67 164 167','浓硫酸 加热'),
('68','酸催化 加热'),('69','无水乙醇 钠'),('70 71','铜 加热'),('72','酸性 乙醛'),
('73 87 88 98','水溶液 平衡'),('74','氢氧化钠 水溶液'),('75','二氧化碳 水溶液'),
('76','浓溴水 足量'),('77 89','银氨 温水浴'),('78 90','新制 碱性 加热'),
('81 82 83','催化剂 镍'),('84 147','稀碱'),('85','碱催化 加热'),('86','催化 加热'),
('91 92 93','稀酸 加热'),('94','酸催化 加热'),('95','酶 缺氧'),('96','有氧 酶'),
('97','供氧 醋酸菌'),('99 101 103','水溶液'),('100 102','足量 水溶液'),('104 128','催化 加热'),
('107 119','氢氧化钠 加热'),('110','水解 酸催化'),('111','乙酸酐 酰化'),('112','催化 温度'),
('113','氢氧化钠 加热'),('114 115','催化 加热'),('116 117','铵盐 加热 脱水'),
('118 126','盐酸 加热'),('120','盐酸'),('121','酸 阳离子'),('122','强碱 阴离子'),
('123 124 125','成肽 总式'),('127','无水 碱石灰 共热'),('129 159 165','酸催化 加热'),
('131','羟基'),('132','脱水'),('137','选择性 醛基'),('138 139','氧气 催化'),('141','碳酸氢钠 水溶液'),
('142','催化'),('143','氯气 水'),('144','氢氧化钙'),('145','四氯化碳 加成'),
('148','脱水 加热'),('149','双键 氧气'),('150','顺式 内酯化'),('151','水 开环'),('152 153','环氧乙烷'),
('154','钼 铋 催化'),('155','选择性 双键'),('156 157','钴 铑 催化'),('160','酸催化 酯化'),
('162','乙二醇 催化 加热'),('166','选择性 羰基'),('169 170 171 172 173 174 175 176 177 178','引发|催化'),
('179','甲醇 氢氧化钠'),('180','浓硫酸'),('181 182','顺式 1,4'),('183','1,4'),
('184','交替'),('185','三单体'),('186 187','水分 引发'),('188 189 190 191 195 196','缩聚|脱水'),
('192','移出乙二醇'),('193','理想 缩聚'),('194','酸催化 线型'),('199','氢氧化钠 水溶液 双键')]
GUARD={int(k):c for ids,c in CONSTRAINTS for k in ids.split()}
REVERSIBLE={5,6,44,73,87,88,98,105,106,108,109,110,112,121,129,140,159,160,162,165,168}
GAS={1:'CH₂=CH₂',38:'CO₂',42:'HBr',51:'CO₂',53:'CH₃CH=CH₂',54:'CH₃CH=CH₂',56:'CH₂=CH₂',66:'CH₃CH=CH₂',67:'CH₃CH=CH₂',68:'CH₂=C(CH₃)₂',
     69:'H₂',95:'CO₂',100:'CO₂',101:'CO₂',102:'CO₂',103:'H₂',119:'NH₃',127:'CH₄',141:'CO₂'}
PRECIP={76:'C₆H₂Br₃OH',77:'Ag',78:'Cu₂O',89:'Ag',90:'Cu₂O'}
CUES=['点燃 氯气充足','Cu²⁺ 锌','水溶液','潮湿 有氧','高温 高压 催化','氧气充足 点燃','离子积 溶度积','强酸 强碱',
      '硫酸铜 氢氧化钠','强酸 足量','铜 银 加热','浓硫酸 加热','浓硫酸 加热 ¹⁸O','负极','正极','稀盐酸 氯化钡','稀硫酸 反应']
SIGNATURES=[
'2Fe + 3Cl₂ → 2FeCl₃','Zn + Cu²⁺ → Zn²⁺ + Cu','Fe + 2Fe³⁺ → 3Fe²⁺',
'4Fe(OH)₂ + O₂ + 2H₂O → 4Fe(OH)₃','N₂ + 3H₂ ⇌ 2NH₃','CH₄ + 2O₂ → CO₂ + 2H₂O',
'Ag⁺ + Cl⁻ → AgCl↓','H⁺ + OH⁻ → H₂O','Cu²⁺ + 2OH⁻ → Cu(OH)₂↓','CO₃²⁻ + 2H⁺ → CO₂↑ + H₂O',
'2CH₃CH₂OH + O₂ → 2CH₃CHO + 2H₂O','CH₃COOH + CH₃CH₂OH ⇌ CH₃COOCH₂CH₃ + H₂O',
'CH₃COOH + CH₃CH₂¹⁸OH ⇌ CH₃CO¹⁸OCH₂CH₃ + H₂O','Zn → Zn²⁺ + 2e⁻','Cu²⁺ + 2e⁻ → Cu',
'Ba²⁺ + SO₄²⁻ → BaSO₄↓','H₂SO₄ + Ba(OH)₂ → BaSO₄↓ + 2H₂O']

def clues(text,rule):
    for word in rule.split():
        require(re.search(word,text),'缺少条件或教学边界 '+word)

# See CONDITIONS.md for the independent review of the three textbook pages.
HALIDES={
 52:(55,'CH₃CH₂CH₂Br + NaOH → CH₃CH₂CH₂OH + NaBr'),
 53:(56,'CH₃CH₂CH₂Br + NaOH → CH₃CH=CH₂↑ + NaBr + H₂O'),
 55:(117,'CH₃CH₂Br + NaOH → CH₃CH₂OH + NaBr'),
 56:(117,'CH₃CH₂Br + KOH → CH₂=CH₂↑ + KBr + H₂O')
}
def halide(i,eq,condition,source,note):
    page,ref=HALIDES[i]
    clues(condition,GUARD[i])
    require(source==[4,page] and eq==ref,'卤代烃的指定用途、盐或主引页错误')
    if i in (55,56):require('X' in note and 'Br' in note,'需说明将图中 X 取为 Br')
    if i==56:require('3-1-4' in note,'需说明所依图号')

def route_focus(mark,F,elements,bonds):
    adj={i:{}for i in range(len(elements))}
    for a,b,k in bonds:adj[a][b]=adj[b][a]=k
    C={v for v in F if elements[v]=='C'};H={v for v in F if elements[v]=='H'}
    neighbors=lambda a,s,k=None:{b for b,o in adj[a].items()if elements[b]==s and (k is None or o==k)}
    hydrogens=lambda C:set().union(*(neighbors(v,'H',1)for v in C))
    require(F==C|H and (not H if mark=='六元碳环' else hydrogens(C)==H),'所选碳连带的氢不匹配')
    if mark in ('甲基','乙基'):
        n=1 if mark=='甲基'else 2
        require(len(C)==n and len(H)==2*n+1 and all(len(neighbors(v,'C',1)&C)==n-1 for v in C),'烷基高亮不符')
    elif mark=='六元碳环':
        require(len(C)==6 and all(len(neighbors(v,'C',1)&C)==2 for v in C),'六元碳环键型不符')
        seen={next(iter(C))}
        for _ in range(5):seen|=set().union(*(neighbors(v,'C',1)&C for v in seen))
        require(seen==C,'碳环不连通')
    elif mark in ('邻、对位碳氢键','邻位碳氢键'):
        roots={i for i,s in enumerate(elements)if s=='C' and neighbors(i,'O',1) and neighbors(i,'C',1.5)}
        require(len(roots)==1,'酚羟基位置错误')
        dist={next(iter(roots)):0}
        for n in (1,2,3):
            dist.update({j:n for i in dist for j in neighbors(i,'C',1.5) if j not in dist})
        require(len(dist)==6 and C=={i for i,m in dist.items()if m==1 or m==3 and '对位'in mark},'邻位或对位碳不符')
    elif mark in ('α-碳与α-氢','活泼亚甲基'):
        require(len(C)==1 and H,'缺少所选碳或氢')
        linked=neighbors(next(iter(C)),'C',1)
        require(any(neighbors(v,'O',2) and neighbors(v,'O',1)for v in linked),'未与羧基或酯基相邻')
        if mark=='活泼亚甲基':require(len(H)==2 and any(neighbors(v,'N',3)for v in linked),'活泼亚甲基与氰基关系不符')
    else:raise Rejected('未知的路线专用高亮 '+mark)

def check_mark(model,x):
    mark=x.get('mark');focus=x.get('focus',[])
    if not mark:return
    elements=[a[0] for a in model['atoms']]
    require(focus and len(focus)==len(set(focus)) and all(0<=v<len(elements) for v in focus),'高亮原子范围错误')
    if mark in ('碳原子','碳骨架','氯原子'):
        require(set(focus)=={i for i,s in enumerate(elements) if s==('Cl' if mark=='氯原子' else 'C')},'骨架或元素标记错误')
    elif mark in ('碳碳单键','碳碳双键','碳碳三键','碳卤键','碳氮三键'):
        pairs=set()
        for a,b,k in model['bonds']:
            e={elements[a],elements[b]}
            test=(mark=='碳卤键' and 'C' in e and e&{'Cl','Br','F','I'} and k==1 or
                  mark=='碳氮三键' and e=={'C','N'} and k==3 or
                  mark[:2]=='碳碳' and e=={'C'} and k==' 单双三'.index(mark[2]))
            if test:pairs.update([a,b])
        require(set(focus)<=pairs and len(focus)>=2,'键高亮不符')
    elif mark in ('甲基','乙基','邻、对位碳氢键','邻位碳氢键','活泼亚甲基','α-碳与α-氢','六元碳环'):
        route_focus(mark,set(focus),elements,model['bonds'])
    else:
        require(any(a['name']==mark and a['atoms']==focus for a in model['marks']),'高亮与模型定义不符')

def check_route(i,r,a,models,result):
    name,search,kind,condition,note,cite,d=r
    eq=d['equation']
    result.update(name=name,formula=eq,condition=condition,limit=d['limit'],refs=['B%d-P%d'%(b+1,p)for b,p in d['refs']],
                  teachingCues=GUARD.get(i),schoolModel=d['scope'])
    require(a['name']==name and a['source']==result['refs'][0] and cite==d['refs'][0],'课题或出处不一致')
    require(a['tip']==eq+'　'+condition+'。'+note and a['guide']==d['limit'] and '微观示意' in a['origin'],'目录与演示不符或缺示意标注')
    require(i in GUARD,'缺独立条件核对项')
    if i in HALIDES:halide(i,eq,condition,cite,note)
    # Keep medium and catalyst checks on the actual condition line, avoiding
    # false passes from comparison text that describes an opposite reaction.
    clues(condition+(' '+d['limit'] if i in (33,60,72,79,80,130,163,199) else ''),GUARD[i])
    require(d['arrow']==('⇌' if i in REVERSIBLE else '→'),'可逆符号错误')
    parts=d['species']; cut=d['cut'];require(0<cut<len(parts),'反应两侧为空')
    def render(x):return (x['coeff'] if x['coeff']!='1' else '')+x['label']+x.get('phase','')
    require(' + '.join(map(render,parts[:cut]))+' '+d['arrow']+' '+' + '.join(map(render,parts[cut:]))==eq,'显示文本与反应物种矛盾')
    require(not any(x.get('phase')for x in parts[:cut]),'反应物误加气体或沉淀箭头')
    phase=[(x['label'],x['phase'])for x in parts[cut:] if x.get('phase')]
    expect=[(GAS[i],'↑')] if i in GAS else [(PRECIP[i],'↓')] if i in PRECIP else []
    require(phase==expect,'物态标记不符 '+str(phase))
    dbparts=a['reaction']['reactants']+a['reaction']['products']
    require(len(parts)==len(dbparts) and all(x.get('phase')==y.get('symbol') for x,y in zip(parts,dbparts)),'反应式与物种索引的气体/沉淀符号不一致')
    result['models']=[]
    for x in parts:
        if x.get('id'):
            m=models[x['id']]
            require((m['formula'],m['name'])==(x['formula'],x['name']) and x['kind']=='三维分子','分子模型与物种不符')
            check_mark(m,x)
            result['models'].append(m['id'])
        else:require(x['kind']!='三维分子','缺模型')
    poly=any('n' in x['coeff'] or ')n' in x['formula'] for x in parts)
    if not poly:require(gcd(*(int(x['coeff'])for x in parts))==1,'非最简系数')
    result['counts']=[]
    # Printed polymer terms are linear in n here. Distinct n values also check the constant end terms.
    for n in ((2,3,17) if poly else (3,)):
        for x in parts:
            c,q=formula(x['label'],n);declared=Counter()
            for frag in x['formula'].split('+'):declared.update(formula(frag,n)[0])
            require(c==declared and ((q!=0)==(x['kind']=='离子式')),'显示式与组成或电荷不符 '+x['label'])
        found=equation(eq,n)
        expected={k:algebra(z,n)for k,z in d['rows']}
        atoms=expected.copy();q=atoms.pop('电荷',0)
        require(found['left']['atoms']==atoms and found['left']['q']==q,'原子或电荷统计表不符')
        result['counts'].append({'n':n if poly else None,**found['left']})

def run(out):
    origin=DIST/'data/library.json'
    report=Evidence('reactions',out,[origin,SRC/'organic-data.json',SRC/'models.json'])
    lib=read(origin)
    assets={a['id']:a for a in lib['assets']}
    routes=read(SRC/'organic-data.json')
    ms={m['id']:m for m in read(SRC/'models.json')}
    report.record('reactions/index','所有有机反应和黑板示例均已纳入',{'organic':len(routes),'board':len(SIGNATURES)},
                  set(GUARD)==set(range(len(routes))) and len(routes)==sum(k.startswith('demos/organic/')for k in assets)
                  and len(SIGNATURES)==sum(k.startswith('board/')for k in assets))
    for i,r in enumerate(routes):
        k=f'demos/organic/{i}';v={}
        try:check_route(i,r,assets[k],ms,v);ok=True
        except (Rejected,KeyError,ValueError,IndexError) as e:v['error']=str(e);ok=False
        report.record(k,'显示化学式、系数与每一端的模型相符。按原式复算原子数、净电荷和链端。独立核对条件提示、可逆符号与物态标记',v,ok)
    for i,eq in enumerate(SIGNATURES):
        k=f'board/{i}';v={}
        try:
            a=assets[k];line,description=a['tip'].split('　',1);v.update(page=a['source'],description=description,teachingCues=CUES[i])
            equation(line,output=v);require(line==eq,'显示反应式与独立预期不符')
            clues(description,CUES[i]);ok=True
        except (Rejected,ValueError,KeyError) as e:v['error']=str(e);ok=False
        report.record(k,eq+'。条件提示包含 '+CUES[i],v,ok)
    report.save()
if __name__=='__main__':run(cmdline().parse_args().out)
