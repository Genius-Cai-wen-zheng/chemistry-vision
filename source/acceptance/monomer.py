"""Four different repeat units, with 12 independent diagram, caption and screen checks."""
import json,sqlite3,re
from collections import Counter
from xml.etree import ElementTree as ET
from PIL import Image
from evidence import cmdline,read,sha,DIST,Evidence
from screen import Screen
from checks import require
from panels import SET,compare

TARGET='explore/x5-monomer'
CASES=[
 ('氯丁橡胶','氯丁二烯',('Cl',),('卤代烃','共轭','中间双键')),
 ('聚异戊二烯','异戊二烯',('CH₃',),('异戊二烯','甲基','中间双键')),
 ('聚丙烯腈','丙烯腈',('C≡N',),('保留','C≡N','丙烯腈')),
 ('聚甲基丙烯酸甲酯','甲基丙烯酸甲酯',('COOCH₃','CH₃'),('保留','酯基','C=O','两个主链碳'))]
def graph(svg,m,t):
    root=ET.parse(svg)
    words=[(''.join(n.itertext()),float(n.attrib['x']),float(n.attrib['y']))for n in root.findall('.//{*}text')]
    lines=[([float(n.attrib[a])for a in ('x1','x2','y1','y2')],n.get('stroke-dasharray')) for n in root.findall('.//{*}line')]
    ylevels=sorted({y for w,x,y in words if w=='CH₂'})
    require(len(ylevels)==(2 if t==2 else 1),'提前揭示或遗漏单体')
    expected=['CH₂','C','CH','CH₂']if m<2 else (['CH₂','CH']if m==2 else ['CH₂','C'])
    side=CASES[m][2];result=[]
    for n,y in enumerate(ylevels):
        main=sorted((x,w)for w,x,k in words if k==y and w in ('CH','CH₂','C'))
        require([w for x,w in main]==expected,'主链中氢原子数或碳数错误')
        xs=[x for x,_ in main];left=xs[0];right=xs[-1]
        bonds=[(min(a,b),max(a,b),bool(dash)) for (a,b,c,d),dash in lines if c==d and abs(c-y)<8]
        orders=[sum(x<a<b<z for a,b,_ in bonds) for x,z in zip(xs,xs[1:])]
        theory=([2,1,2] if n else [1,2,1]) if m<2 else ([2]if n else[1])
        require(orders==theory,'相邻主链碳之间的键级有误')
        ends=[dash for a,b,dash in bonds if b<left or a>right]
        require(ends==([] if n else [bool(t)]*2),'链边界或虚线标示错误')
        tips=[1 if c>y else -1 for (a,b,c,d),dash in lines if a==b==xs[1] and abs(c-y)<32]
        require(sorted(tips)==([-1,1] if m==3 else [1]),'侧基位置或个数错误')
        for pendant,sign in zip(side,(1,-1)):
            require(any(w==pendant and abs(x-xs[1])<10 and 40<(k-y)*sign<75 for w,x,k in words),'未正确保留 '+pendant)
        result.append(dict(chain=main,bondOrders=orders,boundaryDashed=ends,side=side))
    return result

def run(o):
    base=DIST/'data';lib=read(base/'library.json')
    index={a['id']:a for a in lib['assets']}
    entry=index[TARGET];key=entry['key'];steps=base/'media'/(key+'.steps.json')
    e=Evidence('monomer',o.out,[base/'library.json',base/'chemistry.sqlite',steps,DIST/'app.js'])
    e.data['scope']='不把含氯单体归入烃。独立从每幅 SVG 的文字位置、平行线数以及边界连线重建键级。对照四个不同选项的屏幕问题与说明，核对 JSON、步骤图及只读 SQLite。'
    series=read(steps)
    with sqlite3.connect((base/'chemistry.sqlite').as_uri()+'?mode=ro',uri=True)as db:
        sql=db.execute('select * from states where visual=? order by seq',(TARGET,)).fetchall()
    with Screen(e)as s:
        pair='lab/mol/butadiene/chloroDiene';s.route(pair);s.settle()
        details=s.p.locator('.detail').all_inner_texts()
        actual=dict(detail=details,tip=index[pair]['tip'],origin=index[pair]['source'])
        e.record(pair,'左侧丁二烯归为烃，右侧氯丁二烯归为卤代烃，导出比较说明也应区分。',actual,
            len(details)==2 and '共轭二烯烃'in details[0]and '氯丁二烯'in details[1]and '卤代烃'in details[1]and '卤代烃'in index[pair]['tip'],
            'P0','进入组合页面，分别查看两分子的类别，与教材纸书第 6 页对照。',s.snapshot('pair'))
        s.route(TARGET)
        replay=s.p.evaluate(SET,[{k:t[k]for k in ('input','parameters')}for t in series])
        e.record(TARGET+'/coverage','四种聚合物各三步，索引、SQL、文件和实播齐全，复位还原。',
              dict(counts=[entry['stepCount'],len(series),len(sql),len(replay['states'])],restored=replay['restored']),
              entry['stepCount']==len(series)==len(sql)==len(replay['states'])==12 and replay['restored'])
        for i,(st,r,record)in enumerate(zip(series,replay['states'],sql)):
            m,t=divmod(i,3);poly,mono,side,keywords=CASES[m]
            stem=base/'media'/(key+f'.s{i+1:02}')
            svg=stem.parent/(stem.name+'.svg');image=stem.parent/(stem.name+'.webp')
            actual=dict(key=key,source=entry['source'],polymer=poly,monomer=mono,trace=r.get('trace'),display=r.get('explanation'),
                        caption=r.get('caption'),stats=r.get('stats'),required=keywords)
            try:
                require('fault' not in r and not compare(r,st,svg),'SVG 与浏览器状态不一致')
                actual.update(svg=sha(svg),webp=sha(image))
                with Image.open(image)as im:im.load();actual['pixelSize']=list(im.size)
                require(record[2]==st['name'] and record[5:7]==(st['explanation'],st['caption']),'数据库文案不同')
                require(poly in st['title'] and all(v in st['explanation']for v in keywords),'解释引用了另一单体，或缺少必要条件')
                if m>0:require('氯丁二烯'not in st['explanation'],'沿用氯丁二烯答案')
                if m>=2:require('中间双键'not in st['explanation'] and '共轭双键'not in st['caption'],'单烯错误沿用共轭二烯反推方法')
                expected=('4 个','2 个')if m<2 else ('2 个','1 个')
                require([x[1]for x in st['stats']]==[expected[0],mono if t==2 else '待核对',expected[1] if t==2 else '待判断'],'主链碳或双键计数有误')
                actual['geometry']=graph(svg,m,t)
                ok=True
            except Exception as ex:ok=False;actual['error']=str(ex)
            e.record(TARGET+'/step-'+str(i+1),'主链碳数、双键位置、侧基和讲解对应'+poly+'。',actual,ok,'P0',
                '打开 #'+TARGET+'，选择「'+st['parameters'][0]['value']+'」和「'+st['parameters'][1]['value']+'」，对照 '+svg.name+'。')
        e.record('monomer/network','全程离线，无脚本错误和本地资源加载失败。',dict(errors=s.errors,failed=s.failed,external=s.external),
            not(s.errors or s.failed or s.external))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
