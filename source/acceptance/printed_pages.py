"""Independent printed-question anchors, including continuation pages.
Use short discriminating phrases from the supplied PDF, not the navigation index.
"""
from collections import Counter,defaultdict
import re,unicodedata,hashlib
import pymupdf as fitz
from checks import require
from evidence import DIST,Evidence,cmdline,read,sha
QUESTIONS="""112 21 4 蓝色沉淀 CuSO4
113 31 4 SO2和SO3 硫原子
113 32 4 解法3 SO2和SO3
121 51 1 所属类别 HClO
122 64 4 离子方程式 相遇
123 74 1 氧化还原反应
131 94 4 Fe3+表现出氧化性 铁粉
132 108 9 Na2SO3 部分被氧化
211 9 1 原子的表示 质子数中子数质量数
212 19 1 元素周期表的一部分 每个字母
213 31 1 ⅦA族 得电子
221 49 5 HClCO2H2OH2NaOH
222 59 8 右侧电极质量会增加
231 92 3 隐形飞机 吸收微波
232 106 8 对应的小分子
233 120 5 官能团转化
311 12 7 298K 100kPa 石墨
312 21 3 纽扣电池 氧化银
313 33 5 煤 电解法 脱硫
314 40 3 四块相同的锌片
321 57 4 过氧化氢 正向自发
322 69 2 CO(g)+3H2(g) 可逆反应
323 82 4 过氧化氢溶液 氢碘酸
324 89 3 硫酸工业制法 SO2
331 106 3 NaOH CH3COOH
332 118 4 五种溶液 pH由大到小
333 126 5 牙釉质 保护牙齿
334 139 4 0.86g 不纯的苛性钠
411 9 2 能级符号 2d
411 10 4 轨道数为5
411 10 5 原子轨道数
412 19 2 基态原子 2p 3d
421 46 1 σ键和π键
421 47 1 乙烯分子中含有5个σ键和1个π键
422 59 2 NH3是极性分子
423 70 4 Fe2+ Cu2+ Zn2+
423 71 7 配位键 NH3 BF3
424 77 1 分子间作用力 范德华力
424 78 7 气态氢化物 沸点变化
424 79 9 水分子之间存在氢键 冰
431 97 5 铜原子 晶胞
432 110 4 碱金属和卤素
432 71 6 金属导电 电解质溶液导电
433 120 3 液晶 纳米材料 超分子
511 12 5 阿司匹林 酒石酸 五倍子酸
512 23 3 同分异构体
513 38 8 C11H20 催化剂
521 57 2 乙烯 碳碳双键
522 71 6 双酚A 聚碳酸酯
523 86 7 茉莉醛
524 102 4 五肽 氨基酸
531 124 6 环氧乙烷 氯代乙醇法
532 137 2 核磁共振氢谱 三组信号峰
533 148 2 聚合反应 缩聚
533 149 2 （4） 氯丁橡胶"""
CONTINUES={'113':32,'421':47,'533':149}
CONTEXT="""4 4 quantumlabel 量子力学 钠原子
4 5 quantumlabel 原子轨道 4个原子轨道
4 44 polarity 水分子 104.5° 107.3°
4 49 polarity 甲烷 正四面体 109°28′
4 51 polarity 氨 三角锥 孤电子
4 52 polarity 甲烷 孤电子
4 53 polarity 四氯化碳 角形
4 54 polarity 氨 三角锥 104.5°
4 57 polarity 水分子 四氯化碳
4 58 polarity 重心 极性
5 28 numbering 烯烃 编号
5 53 makepropyl 预测反应类型 分析结构
5 54 makepropyl 1-溴丙烷 71℃
5 56 makepropyl 1-溴丙烷 卤代烃
5 57 makepropyl 1-溴丙烷 氢溴酸
5 60 numbering 编号 醇
5 134 mass 戊烷 质谱图
5 158 mass 丙烯酸酯 质谱图"""

def norm(s):return re.sub(r'\s+','',unicodedata.normalize('NFKC',s))
def run(o):
    library=DIST/'data/library.json';lib=read(library);prior=o.out/'review-sources.json';seen=read(prior)
    files=[DIST/'books'/b['asset']for b in lib['books']]
    e=Evidence('printed-pages',o.out,[library,prior,*files]);require(seen['versionAtFinish']==e.data['versionAtStart'],'不同课件版本')
    e.data['scope']='对照原题题号、纸书页与 PDF 正文字词，续题另核相邻前页。检查 46 组讲评和易混页。仅验证锚点、语境及实测页面引用，不据此推断整篇推演。'
    books={n:fitz.open(f)for n,f in enumerate(files,1)};pages={x['id']:x for x in lib['pages']}
    def get(n,paper):
        tag='B%d-P%d'%(n,paper);row=pages[tag];assert row['book']==n and row['paper']==paper
        b=lib['books'][n-1];idx=b['offset']+paper
        require(row['pdf']==idx,'冒用其他页或偏移错误')
        pdf=books[n][idx-1];words=norm(pdf.get_text())
        return words,dict(source=tag,file=b['asset'],pdf=idx,paper=paper,textSha256=hashlib.sha256(words.encode()).hexdigest(),
                          bookImageSha256=sha(DIST/'pages'/str(n)/(str(idx)+'.webp')))
    observed=defaultdict(list)
    for c in seen['cases']:
        if not c['id'].startswith('explore/'):continue
        walk=c['id'].split('-walk')[1]
        for state in c['actual']['states']:
            q=re.search(r'原题\s*(\d+)\s*页\s*·\s*第\s*(\d+)\s*题',state['exercise'])
            require(q,'无印刷题号')
            observed[walk,int(q[1]),int(q[2])].append(state)
    goal=set()
    for line in QUESTIONS.splitlines():
        walk,p,num,*keywords=line.split();paper=int(p);n=int(walk[0]);question=int(num);key=(walk,paper,question)
        goal.add(key);matches=observed[key];text,d=get(n,paper)
        d.update(problem=question,terms=keywords,shown=[x['exercise']for x in matches],stepNumbers=[x['no']for x in matches])
        trace='explore/x%d-walk%s'%(n,walk)
        continuation=CONTINUES.get(walk)==paper
        if continuation:
            prev=(walk,paper-1,question);require(prev in goal,'上页题号未核')
            d['continuedFrom']=paper-1
            end=text.find(str(question+1)+'.')
            body=text[:end]if end>0 else text
            if walk=='533':keywords=keywords[:1]
            sites=[body]
        else:
            # Repeated question numbers may label two different sections
            # on one page. Do not count the list comma following X₂ or Cl₂.
            marks=[m.start()for m in re.finditer(num+r'[.](?!\d)',text)]
            sites=[text[start:min(start+520,end)]for start,end in zip(marks,marks[1:]+[len(text)])]
        d['candidateCount']=len(sites)
        d['anchors']=[i for i,s in enumerate(sites,1)if all(norm(term)in s for term in keywords)]
        d['missingTerms']=[k for k in d['terms']if norm(k)not in text]
        ok=bool(matches)and len(d['anchors'])==1 and not d['missingTerms']and all(x['original']==d['source']and x['imageSha256']==d['bookImageSha256']and x['pdf']==d['pdf']for x in matches)
        e.record(trace+'/p'+p+'/q'+num,'题号或续题和课程所示原页一致。页图、PDF 页及独立题干关键词均吻合。',d,ok,'P0',
                 '打开 '+trace+' 的指定步骤，比对纸书 '+p+' 页第 '+num+' 题。续题从上一页同题号起核。')
    e.record('printed/exercises','实测讲评步骤与独立题册逐题相合。',dict(groups=len({k[0]for k in goal}),references=len(goal),states=sum(map(len,observed.values())),missing=sorted(goal-set(observed)),extra=sorted(set(observed)-goal)),
             set(observed)==goal and sum(map(len,observed.values()))==seen['inventory']['steps'])
    for line in CONTEXT.splitlines():
        b,p,subject,*terms=line.split();text,d=get(int(b),int(p))
        k='examples/polarity.html'if subject=='polarity'else'explore/x'+b+'-'+subject
        d.update(terms=terms,unmatched=[x for x in terms if norm(x)not in text])
        e.record(k+'/source/'+d['source'],'易混页及专题背景的教材内容和实际页码吻合。',d,not d['unmatched'],'P0',
                 '打开 '+d['file']+' 第 '+str(d['pdf'])+' 页，查阅表列要点与关键词。')
    for b in books.values():b.close()
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
