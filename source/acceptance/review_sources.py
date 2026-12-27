"""Compare every teacher-review step with the printed problem, visible title bar, stored step and SQLite.
An optional 参看 (supporting reference) is kept distinct from the original exercise.
"""
from collections import Counter
from base64 import b64decode
import sqlite3,re,hashlib
from checks import require
from evidence import DIST,cmdline,read,sha,Evidence
from screen import Screen
from panels import SET

OBSERVE=r"""const extract=el=>el?{label:el.innerText,action:el.dataset.act}:null
   const top=[...document.querySelectorAll('main button[data-act^="page:"]')].find(el=>!el.closest('.exBody')&&el.getClientRects().length)
   return {top:extract(top),printed:extract(q('.xr-source')),heading:txt('.x45-heading h2'),title,sub,"""
SELECT=SET.replace('return {title,sub,',OBSERVE)
KEEP=SELECT.replace('states=series.map(execute)\n reset()','states=series.map(execute)')
TAKE={'explore/x1-walk132','explore/x2-walk222','explore/x3-walk313'}
TOP='main button[data-act^="page:"]:not(.exBody *)'

def open_page(s,selector,stamp):
    t=s.p.locator(selector).first
    want=t.inner_text();t.tap(timeout=8500)
    try:
        s.p.wait_for_function("()=>document.querySelector('#modal[open] .readerMedia img')?.naturalWidth>0",timeout=12000)
        src=s.p.locator('.readerMedia img').get_attribute('src')
        link=s.p.locator('.reader .origLink').get_attribute('href')
        return dict(label=want,href=link,pixelHash=hashlib.sha256(b64decode(src.split(',',1)[1],validate=True)).hexdigest(),
                    shot=s.snapshot(stamp)if stamp else None)
    finally:
        if s.p.locator('#modal[open]').count():s.tap('close')
def run(o):
    base=DIST/'data';lib=read(base/'library.json');db=base/'chemistry.sqlite'
    files=[base/'library.json',db,DIST/'app.js',DIST/'app.css']
    e=Evidence('review-sources',o.out,files)
    e.data['scope']='讲评全量逐步选择，核对原题页、标题栏、步骤清单、SQL、问题与可选参看页。每项另测复位。开页专项另行计。'
    reviews=[a for a in lib['assets']if a['id'].startswith('explore/')and '讲评'in a['name']]
    pages={p['id']:p for p in lib['pages']}
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True)as con:
        rows={(k,j):(src,q)for k,j,src,q in con.execute('select visual,seq,source,question from states')}
    stat=Counter()
    with Screen(e)as s:
        for a in reviews:
            k=a['id'];code=k.split('/')[-1];book=int(a['source'][1]);path=base/'media'/(a['key']+'.steps.json')
            steps=read(path);s.route(k);s.settle(3)
            trace=s.p.evaluate(SELECT,steps)
            d=dict(primary=a['source'],stepFile=path.name,fileSha256=sha(path),states=[],restore=trace['restored'])
            problem=[];shot=None;first=None
            for j,(row,u)in enumerate(zip(steps,trace['states']),1):
                question=u.get('printed')or{};header=u.get('top')or{}
                actual=question.get('label','');top=header.get('label','')
                hit=re.search(r'原题\s*(\d+)\s*页',actual)
                expect=f'B{book}-P'+hit[1]if hit else ''
                ctl='page:'+str(book-1)+':'+hit[1]if hit else ''
                dbsrc,dbq=rows[k,j]
                record=dict(no=j,parameters=u.get('trace'),title=u.get('heading'),exercise=actual,sourceButton=question.get('action'),bar=top,barButton=header.get('action'),
                            stepSource=row['source'],sqlSource=dbsrc,original=expect,basis=u.get('reference'),basisButton=u.get('pageAction'))
                d['states'].append(record);stat['steps']+=1
                issues=[]
                if not expect or expect not in pages or question.get('action')!=ctl:issues.append('原题入口')
                else:
                    record['pdf']=pages[expect]['pdf'];record['imageSha256']=sha(DIST/'pages'/str(book)/(str(pages[expect]['pdf'])+'.webp'))
                    if expect!=a['source']:stat['other']+=1
                if header.get('action')!=ctl or not hit or not re.search(r'第?\s*'+hit[1]+r'\s*页',top):issues.append('标题栏')
                if row['source']!=expect:issues.append('步骤来源')
                if dbsrc!=expect:issues.append('SQL 来源')
                if (dbq or '')!=(row.get('question')or a.get('question')or ''):issues.append('SQL 问题')
                if 'fault'in u or not u.get('trace'):issues.append('步骤控制')
                if issues:
                    record['misaligned']=issues;problem.append(j);stat['mismatches']+=1
                    if first is None:first=j
            if problem or k in TAKE:
                pos=(first or 1)-1
                s.p.evaluate(KEEP,[steps[pos]]);s.settle(2);shot=s.snapshot(code+'-'+str(pos+1))
                if k in TAKE:
                    d['clickBeforeReset']=dict(sequence=pos+1,exercise=open_page(s,'.xr-source',code+'-problem'),bar=open_page(s,TOP,code+'-top'))
                    expected=d['states'][pos]
                    for link in ('exercise','bar'):
                        readback=d['clickBeforeReset'][link]
                        if readback['pixelHash']!=expected.get('imageSha256') or not readback['href'].endswith('#page='+str(expected.get('pdf'))):problem.append(pos+1)
                s.p.locator('.exBody [data-reset]').first.tap();s.settle(3)
            a0=s.p.locator('.xr-source').first.get_attribute('data-act')
            b0=s.p.locator(TOP).first.get_attribute('data-act');d['reset']=dict(label=a0,bar=b0)
            d['misaligned']=sorted(set(problem))
            ok=not problem and len(steps)==len(d['states']) and trace['restored']and a0==b0==d['states'][0]['sourceButton']
            e.record(k,'每步按印刷原题定位。图内和标题栏入口、步骤出处、SQL 与问题一致，复位可返回原题首步。',d,ok,'P0',
                     '打开 #'+k+'，按记录中参数逐步选择。比较原题按钮、标题栏、分步 JSON 和 SQL 的 states.source。另查教材页与参看页的区别。',shot)
            if not ok:print('review-mismatch',k,d['misaligned'],d['reset'],flush=True)
            if len(e.data['cases'])%10==0:print('reviews',len(e.data['cases']),dict(stat),flush=True)
        e.record('review-sources/count','所有讲评主题和步骤已覆盖，无脚本或读取错误。',dict(reviews=len(reviews),summary=dict(stat),errors=s.errors,failed=s.failed,external=s.external),
            len(reviews)>0 and stat['steps']==sum(x['stepCount']for x in reviews) and not(s.errors or s.failed or s.external))
    e.data['inventory']=dict(reviews=len(reviews),**stat);e.save()
if __name__=='__main__':run(cmdline().parse_args())
