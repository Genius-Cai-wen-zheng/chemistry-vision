"""Portable, one-row-per-asset index keyed to actual page, model and reaction records."""
from pathlib import Path
from collections import Counter
import csv
from evidence import DIST,read,sha
from checks import require

RULES={
 'demos/balance':'气相理想混合物的平衡示意。改变催化剂影响达到平衡的快慢，动画时长为相对时间。',
 'demos/motion':'给定初态的经典力学计算。时间、速度和轨迹均为微观示意，不能据此确证实际反应机理。',
 'demos/ions':'可溶银盐和氯化物水溶液的沉淀示意。按离子配比判断过量，图中粒子大小与时间均为示意。',
 'demos/cell':'铜锌原电池。闭合外电路并保持盐桥离子通路，迁移和速度为示意。',
 'demos/cell/electrolysis':'熔融氯化钠，隔离电极产物。此处无水参与，迁移和速度为示意。',
 'demos/ph':'25 ℃ 强酸强碱滴定，按当前初始浓度和体积求过量，采用教材近似。'}
def model_scope(name,m):
    origin=m.get('source','')
    if name.startswith('lab/solid/'):
        if m.get('model')in ('晶体局部','晶体内多原子离子'):note=m['note']
        elif name.endswith('/ice-Ih'):note='100 K 平均结构。氧氢位置取自 COD 9015208，氢按冰规则选一种示意配置。只显示六元环或首壳局部结构。'
        elif name.endswith('/CO2-dry'):note='低压相干冰。按完整 CO₂ 分子中心均摊，分子内 C=O 另计。'
        elif name.endswith('/BaTiO3'):note='高温立方相的理想位置，电荷为形式氧化态。'
        elif name.endswith(('/NaCl','/CsCl','/CaF2')):note='周期性离子晶体，按晶胞均摊，不作为独立分子。'
        elif name.endswith('/MgO'):note='离子晶体，连线表示近邻。'+m['note']
        elif name.endswith(('/SiC','/blackP','/I2-crystal')):note=m['note']
        elif name.endswith('/graphite'):note=m.get('note')or'AB 堆叠的局部层状片段。层内 C—C 约 1.42 Å，层间距约 3.35 Å。边缘连接未画全。'
        else:note='周期结构示意，结合晶胞和边界共享规则解读。'
        cell=m.get('cell') or {}
        return m.get('unit','')+'。'+(cell['condition']+'。' if cell else '')+note
    if 'PubChem'in origin:return 'Å，PubChem 3D 计算构象'+('的镜像。' if '镜像'in origin else '。')+'仅表示选定构象。'
    if origin.startswith('NIST'):return 'Å，气相参考几何。个别坐标来自拟合或重建，课堂数值按相应教材取舍。'
    if '气相衍射' in origin:return 'Å，气相衍射数据拟合的结构。'
    return 'Å，计算模型。方法和条件见计算来源，坐标仅表示所选构象。'

def applicability(a,m):
    tag=a['kind'];key=a['id']
    if key in RULES:return RULES[key]
    if tag=='compare':return '两种分子分别说明。'+' / '.join(dict.fromkeys(model_scope(x,m[x])for x in a['parts']))
    if tag in ('mol','solid'):return model_scope(key,m[key])
    if tag=='cloud':return '氢原子轨道概率采样。点云只描述概率分布，不表示电子轨迹。'
    if tag=='board':return '依所示体系和反应条件核对原式，守恒本身不能证明反应可行。'
    if tag=='table':return '高中教材采用的周期表分类和电子排布，超重元素相关性质须核对数据来源。'
    if tag=='demo'and 'reaction'in a:
        return a['reaction']['conditions']+'。'+a.get('guide','')+' 分步图为微观示意。'
    if tag=='extra':return '以所列教材语境及当前步骤的参数为准。具体分步范围见 '+a['key']+'.steps.json。'
    return '按所引教材页的明确条件讲解。'

def cell(x):
    x=str(x).strip().replace('\n',' ').replace('\r',' ')
    return "'"+x if x.startswith(('=','+','-','@'))else x

def ledger(target,data):
    file=DIST/'data/library.json'
    if not {'sweep','models','books'}<=set(data):return None
    results=data['sweep']
    require(results['input'].get('dist/data/library.json')==sha(file),'汇总的课程清单与实测不同')
    lib=read(file);models=read(DIST/'data/models.json')
    pages={v['id']:v for v in lib['pages']};lessons={v['id']:v for v in lib['lessons']}
    visits={r['id']:r['conclusion']for r in results['cases']}
    fields=['课件或素材 ID','课堂名称','类别','主引页 ID','教材','章节或专题','纸书页','PDF 页','相关页 ID','原件','来源或模型方法',
       '参考链接','适用范围与条件','课程提示','步骤数','资源文件键','页面回放','构建','场景']
    out='assets.csv';counts=Counter()
    with (target/out).open('w',encoding='utf-8-sig',newline='')as stream:
        w=csv.writer(stream);w.writerow(fields)
        for a in lib['assets']:
            k=a['id'];source=a['source'];p=pages[source];book=lib['books'][p['book']-1]
            lesson=lessons.get(p.get('lesson'))
            chapter=('第'+str(lesson['ch'])+'章 '+lesson['sec']+' '+lesson['title'])if lesson else p['title']
            urls=' | '.join(models[x]['url']for x in a.get('parts',[k]) if models.get(x,{}).get('url'))
            counts[a['kind']]+=1
            verdict=visits.get(k,'未取得页面记录')
            text=applicability(a,models)
            require(text.strip()and source and book['asset']and chapter,'无来源或条件 '+k)
            values=[k,a['name'],a['category'],source,book['title'],chapter,p['paper']or '无印刷页码',p['pdf'],' '.join(a['additional']),book['asset'],
                  a['origin']or '教材与课堂教学示意',urls,text,a['tip'],a.get('stepCount',''),a['key'],verdict,results['versionAtStart']['build'],results['versionAtStart']['sceneVersion']]
            w.writerow(map(cell,values))
    with (target/out).open('r',encoding='utf-8-sig',newline='')as stream:
        seen=list(csv.reader(stream))
        require(len(seen)==len(lib['assets'])+1 and all(len(x)==len(fields)for x in seen),'清单列数或行数不符')
        require(len({x[0]for x in seen})==len(seen),'素材 ID 重复')
    return dict(file=out,label='逐项来源表',sha256=sha(target/out),kinds=dict(counts),count=len(seen)-1)
