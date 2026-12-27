"""Count reactions printed in the actual exported textbook exploration graphics.
Non-equations are classified visibly. Correcting a student's proposed equation
is independently checked against the five prompts on B3-P138.
"""
from collections import Counter,defaultdict
from fractions import Fraction
from math import lcm
import re, xml.etree.ElementTree as ET
from evidence import DIST,read,sha,Evidence,cmdline
from checks import equation,require,Rejected,formula

MEDIA=DIST/'data/media'
QUESTION='explore/x3-eqfix'
QUIZ=[
    ('NaOH 溶液和盐酸','OH⁻+H⁺→H₂O','正确','OH⁻+H⁺→H₂O',{},0),
    ('硫酸铜溶液和过量氢氧化钡','Ba²⁺+SO₄²⁻→BaSO₄↓','漏写反应','Cu²⁺+2OH⁻+Ba²⁺+SO₄²⁻→Cu(OH)₂↓+BaSO₄↓',{},0),
    ('铜和硝酸银溶液','Cu+Ag⁺→Cu²⁺+Ag','电荷不守恒','Cu+2Ag⁺→Cu²⁺+2Ag',{},1),
    ('氯化铝溶液和过量氢氧化钠','Al³⁺+3OH⁻→Al(OH)₃↓','忽略过量','Al³⁺+4OH⁻→[Al(OH)₄]⁻',{},0),
    ('碳酸钙和过量盐酸','CO₃²⁻+H⁺→H₂O+CO₂↑','拆写与配平','CaCO₃+2H⁺→Ca²⁺+H₂O+CO₂↑',{'H':1},1)
]

def compact(s):return ''.join(s.split()).replace('＋','+')
def statements(row):
    # Explicit equivalences for hydrate dots, radical dots, state words, graphite
    # and fractional equation scaling. No product is inferred or coefficient solved.
    k,s=row;s=s.replace('＋','+')
    if k=='x1-furnaceevidence' and compact(s) in ('Fe₂O₃→Fe₃O₄','Fe₃O₄→FeO','FeO→Fe'):
        return '高炉流程中的含铁物质，完整 CO 还原总式另验',[]
    if k=='x2-periodforms'and compact(s)=='FeCoNi→CuZn跨行继续读':return '第四周期元素顺序',[]
    if k=='x3-walk312'and compact(s)in('Zn0→+2负极给出2e⁻','Ag+1→0正极得到2e⁻'):return '纽扣电池化合价变化',[]
    if k=='x3-walk313'and compact(s)in('Fe+2→+3失1e⁻','2个S−1→+6失14e⁻'):return '黄铁矿中两种元素合计失 15e⁻',[]
    if k=='x4-ordered'and compact(s)in('A→ABB→A','用替换规则A→AB、B→A生成一维序列片段，类比有规则却无平移周期的有序。它不是教材的电子衍射图。'):
        return '准晶体类比中的字母替换规则',[]
    if k=='x5-walk524'and compact(s)=='五个残基之间有四处连接→消耗4个H₂O':
        return '开链五肽四个肽键水解用水量',[]
    if k=='x5-walk531':s=s.removesuffix('（催化剂）')
    if k=='x5-gluepath'and compact(s)=='CH₃COOH→ClCH₂COOH':
        return '图注明确为连接次序。只比较两个含碳结构，验证一个 H 被 Cl 取代。',[]
    if k=='x5-greenbrief':
        # A and B are route labels. Keep the original text in the record and
        # verify the complete equation printed after each label.
        s=re.sub(r'^(?:路线\s*)?[AB](?:[\s：:·]+)(?=(?:C₃H₆|2C₂H₄))','',s)
        require(compact(s)in ('C₃H₆+CO+2H₂→C₄H₁₀O','2C₂H₄+O₂+2H₂→C₄H₁₀O+H₂O'),'路线总式不符 '+s)

    if k in ('x1-carbon','x1-sulfur','x1-iron','x1-scrubber','x1-nitrogen') and '+' not in s:
        for item in s.split('→'): formula(compact(item))
        return '物质转化路径，无完整计量',[]
    if k in ('x3-femto','x3-collision') and compact(s) in ('A—B+C→A+B—C','AB+C→A+BC'):
        return '抽象粒子模型，A B C 是代号',[]
    if k=='x3-binding' and compact(s) in ('Hb+O₂⇌Hb(O₂)','Hb+CO⇌Hb(CO)','Hb+O₂⇌Hb(O₂)Hb+CO⇌Hb(CO)'):
        return '血红蛋白以 Hb 简写，非元素符号',[]
    if k=='x4-walk423' and compact(s) in ('N→B','O→B','H₃N→BF₃'):return '配位键供受方向',[]
    if k=='x4-walk424' and compact(s)=='HCl→HBr→HI键能降低，沸点升高':return '呈现性质趋势',[]
    if k=='x2-exhaust' and '化合价' in s or k=='x5-aldehyde' and compact(s) in ('Ag+1→0','Cu+2→+1'):return '化合价变化',[]
    if k=='x5-protect' and compact(s)=='—CHO→—COOH':return '官能团简写',[]
    if k=='x3-eqfix':return '辨错练习，题干与订正另行检查',[]
    s=s.replace('（液态）','(l)').replace('（气态）','(g)').replace('(s，石墨)','(s)').replace('½','1/2')
    # Two equations in one line of the conductance diagram.
    parts=re.split(r'(?<=Cl⁻) (?=NH₃·H₂O|CH₃COOH)',s) if k=='x3-conduct' else [s]
    equations=[]
    for part in parts:
        part=part.split(' ΔH')[0]
        chunks=[x for x in re.split(r'[\u3400-\u9fff，。]',part)if re.search('[⇌→⟶⇄]',x)]
        require(len(chunks)==1,'无可辨认的完整式子 '+s)
        z=compact(chunks[0]).strip('·').replace('·','')
        require(len(re.findall('[⇌→⟶⇄]',z))==1,'一行含多个箭头 '+s)
        # Convert all coefficients together so n/2 ratios can be compared exactly.
        pieces=re.split('([⇌→+])',z)
        scales={}
        for i in range(0,len(pieces),2):
            m=re.match(r'^(\d+(?:[./]\d+)?)?(.+)$',pieces[i]);require(m,'空物种 '+s)
            scales[i]=Fraction(m[1] or 1);pieces[i]=m[2]
        multiplier=lcm(*(v.denominator for v in scales.values()))
        for i,v in scales.items():
            coeff=str(v*multiplier)
            pieces[i]=('' if coeff=='1' else coeff)+pieces[i]
        equations.append((''.join(pieces),multiplier))
    return '按原系数核算',equations

def check_quiz(e,a,allrows):
    for i,(title,bad,issue,correct,delta,dq)in enumerate(QUIZ):
        d={'source':a['source'],'key':a['key'],'question':i+1,'prompt':{},'answer':{}}
        try:
            for j in (2*i,2*i+1):
                f,rows,t=allrows[j];d[f.name]=rows
                require(t['title']==title and '待判断' in rows and '待判断' in t['sub'],'未明确提示待判断或题意错误')
                require(compact(rows[rows.index('待判断')+1])==bad,'题干变更')
                if j%2:
                    require('核对' in rows and issue in rows and compact(rows[rows.index('核对')+1])==correct,'订正、定性或计量错误')
                    require(t['stats'][1][1]==issue and t['stats'][2][1]=='正确','作答反馈错')
                    require(t['parameters'][1]['value']==('正确' if not i else '有误'),'判断选项错')
            try:equation(bad,output=d['prompt'])
            except Rejected:require(delta or dq,'不应发生守恒错误')
            require((d['prompt']['atomDelta'],d['prompt']['chargeDelta'])==(delta,dq),'题干守恒性质错误')
            equation(correct,output=d['answer'])
            ok=True
        except Exception as exc:ok=False;d['error']=str(exc)
        e.record(QUESTION+f'/Q{i+1}',f'{title}。上式标为待判断，核对结果为「{issue}」。订正应为 {correct}',d,ok,
                 steps=f'打开 #{QUESTION}，选择第 {i+1} 小题，查看作答前及核对后两个状态。')

def extract(f,step):
    # Individual SVG text nodes as seen on the rendered graphic.
    rows=[''.join(t.itertext())for t in ET.parse(f).findall('.//{*}text')]
    fields={'text'+str(i+1):v for i,v in enumerate(rows)}
    fields.update({k:step[k] for k in ('title','sub','explanation','caption')})
    fields.update({'stat'+str(i+1):v for i,(_,v)in enumerate(step['stats'])})
    return rows,fields

def run(o):
    path=DIST/'data/library.json';lib=read(path)
    e=Evidence('explore',o.out,[path])
    e.data['scope']='提取探究动画的每步 SVG 文字及 JSON 标题、副标题、讲解、图题、读数。需同时有大写拉丁字母和反应或方向箭头。分类范围和排除原因按原文列出，不能由守恒推出所有课文判断和反应可行。'
    counts=Counter();stats=Counter();unsupported=[]
    for a in lib['assets']:
        if a['kind']!='extra':continue
        k=a['id'];key=a['key']
        if not a.get('stepCount'):
            unsupported.append(dict(id=k,key=key,source=a['source'],reason='静态或未提供分步 SVG，由网页遍历另行检查'))
            continue
        p=MEDIA/(key+'.steps.json')
        info=dict(key=key,name=a['name'],source=a['source'],steps=a.get('stepCount',0),inputs={},statements=[])
        ok=True
        try:
            records=read(p);info['inputs'][p.name]=sha(p)
            require(len(records)==a.get('stepCount',0)>0,'步骤缺失')
            text=defaultdict(list);allrows=[]
            for j,t in enumerate(records,1):
                f=MEDIA/(key+f'.s{j:02}.svg');info['inputs'][f.name]=sha(f)
                rows,fields=extract(f,t);allrows.append((f,rows,t));stats['SVG']+=1
                require(rows,'图中无说明文字')
                if k=='explore/x1-furnaceevidence' and 2<=j<=4:
                    target=['3Fe₂O₃+CO→2Fe₃O₄+CO₂','Fe₃O₄+CO→3FeO+CO₂','FeO+CO→Fe+CO₂'][j-2]
                    require(target in [compact(v)for v in rows],'高炉还原物质路径缺少相邻的完整总式')
                if k=='explore/x5-gluepath' and j==2:
                    line='CH₃COOH→ClCH₂COOH'
                    require(any(compact(v)==line for v in rows),'未找到指定氯代的碳骨架')
                    require('连接次序'in t['caption']and 'H 被 Cl 取代'in t['caption']and '酰氯'in t['explanation'],'路线图未注明只追踪连接或取代位置')
                    delta={}
                    for sign,part in zip((-1,1),line.split('→')):
                        atoms,_=formula(part)
                        for symbol,count in atoms.items():delta[symbol]=delta.get(symbol,0)+count*sign
                    require(delta=={'C':0,'O':0,'H':-1,'Cl':1},'反应中心的 H 和 Cl 数量不符')
                    info['structuralChange']=dict(path=line,difference=delta,caption=t['caption'],explanation=t['explanation'])
                if k=='explore/x3-walk313'and j==2:
                    # Printed over two lines. Join the adjacent SVG labels literally.
                    idx=next(i for i,v in enumerate(rows)if v.strip().startswith('→'))
                    require(idx>0 and compact(rows[idx-1])=='FeS₂+15Mn³⁺+8H₂O','缺少黄铁矿氧化的反应物')
                    fields['text'+str(idx+1)]=rows[idx-1]+rows[idx]
                    info['joinedLabels']=rows[idx-1:idx+1]
                if k=='explore/x5-ester' and j<=3:
                    expected=['水','酸性','碱性'][j-1]
                    require(rows[rows.index('所选环境')+1]==expected and '70 ℃' in rows[1],'所选水解条件异常')
                    full=fields.pop('text3')+' '+fields.pop('text4')
                    wanted='CH₃COOCH₂CH₃+'+('NaOH→CH₃COONa' if j==3 else 'H₂O⇌CH₃COOH')+'+CH₃CH₂OH'
                    require(compact(full)==wanted,'水解条件、反应方向或盐错误 '+full)
                    fields['text3-4']=full
                if k=='explore/x3-sabatier':
                    factor=[1,2,4][(j-1)//2];rev=1 if j%2 else -1
                    target=-241.8*factor-802.3*rev;oxygen=-.5*factor-2*rev
                    statsrow=dict(t['stats']);d={'step':j,'kJPerMol':round(target,1),'deltaO2Mol':oxygen,'actual':statsrow}
                    info.setdefault('hess',[]).append(d)
                    num=lambda x:float(x.replace('−','-').replace(' mol',''))
                    require(abs(num(t['stats'][0][1])-target)<.001 and abs(num(t['stats'][1][1])-oxygen)<.001,'盖斯定律加和或氧气净变化错误')
                    require(('完全一致' in rows)==(j==6) and '均为气态' in rows[1],'相态、目标或练习判定错误')
                for label,v in fields.items():
                    v=' '.join(str(v).split())
                    if re.search('[A-Z]',v) and re.search('[→⇄⇌⟶]',v):text[v].append(str(j)+'/'+label)
            if k==QUESTION:check_quiz(e,a,allrows)
            for phrase,where in text.items():
                record=dict(original=phrase,stepsAndFields=where);info['statements'].append(record)
                try:
                    why,eqs=statements((k.split('/')[-1],phrase));record['type']=why;counts[why]+=1
                    record['tests']=[]
                    for z,m in eqs:
                        d={'wholeReactionMultiplier':m};record['tests'].append(d);stats['equations']+=1
                        equation(z,output=d)
                except Exception as exc:
                    record['error']=str(exc);ok=False;print(k,phrase,str(exc))
            stats['assets']+=1
            if text:stats['assetsWithArrow']+=1
            if any(row.get('tests') for row in info['statements']):stats['assetsWithEquation']+=1
        except Exception as ex:
            info['error']=str(ex);ok=False
        e.record(k,'每步有 SVG 文字。筛出的完整式按印刷系数满足元素和电荷守恒，简图和辨错题独立分类。',info,ok,
                 steps='检查 data/media/'+key+'.steps.json 及 .sNN.svg。按步骤号和文本位置核对原文。')
    e.data.update(types=dict(counts),inventory=dict(stats),outsideSvgScope=unsupported);e.save()
if __name__=='__main__':run(cmdline().parse_args())
