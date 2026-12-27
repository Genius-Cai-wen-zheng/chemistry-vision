"""Drive both classroom citations for cross-page steps and every worked exercise."""
import re
from collections import Counter
from checks import require
from evidence import DIST,cmdline,read,sha,Evidence
from screen import Screen
from panels import SET
from review_sources import open_page

INNER='.exBody :is(.xh-source,.xr-source,.x45-source)'
HEADER='.exTop button.ref'
SELECT=SET.replace('return {title,sub,','return {primary:txt(".xh-source,.xr-source,.x45-source"),action:q(".xh-source,.xr-source,.x45-source")?.dataset.act,question:txt(".xh-question"),title,sub,')
SELECT=SELECT.replace('states=series.map(execute)\n reset()','states=series.map(execute)')
TRACE=r"""()=>[...document.querySelectorAll('.exTop button.ref,.exBody .xh-source,.exBody .xr-source,.exBody .x45-source')].map(b=>[b.dataset.act,b.innerText])"""
SAMPLES={('x5-numbering',3),('x5-numbering',1),('x5-mass',6),('x5-mass',1),('x1-walk132',1),('x2-walk222',1),('x3-walk313',1),('x1-origins',4),('x1-walk113',4)}

def run(o):
    base=DIST/'data';file=base/'library.json';lib=read(file)
    e=Evidence('step-pages',o.out,[file,DIST/'app.js',DIST/'app.css'])
    pages={v['id']:v for v in lib['pages']};books=lib['books'];stats=Counter();clicks=Counter()
    e.data['scope']='用真实控件选步，分别点本步和顶栏出处，将已载入原图与本地书页逐字节比对。纳入每个非主页步骤、相邻主页步骤与所有讲评，最后复位。页面文义单独核查。'
    with Screen(e)as s:
        for a in lib['assets']:
            if a['kind']!='extra':continue
            k=a['id'];code=k.split('/')[-1];f=base/'media'/(a['key']+'.steps.json')
            steps=read(f);reviews='讲评'in a['name']
            indices=[i for i,m in enumerate(steps) if m['source']!=a['source']]
            if not indices and not reviews:continue
            s.route(k)
            home=[i for i,m in enumerate(steps) if m['source']==a['source']]
            indices.extend(home if reviews else home[:1])
            values=dict(primary=a['source'],stepFile=f.name,stepsHash=sha(f),clicked=[],initial=s.p.evaluate(TRACE));ok=True;picture=None
            for i in indices:
                state=steps[i];p=pages[state['source']];book=books[p['book']-1]
                d=dict(sequence=i+1,name=state['name'],source=p['id'],book=book['asset'],pdf=p['pdf'],paper=p['paper'])
                values['clicked'].append(d)
                stamp=code+'-'+str(i+1) if (code,i+1)in SAMPLES else None
                try:
                    u=s.p.evaluate(SELECT,[{q:state[q]for q in ('input','parameters')}])['states'][0]
                    expected='page:%d:%d'%(p['book']-1,p['paper'])
                    require('fault'not in u,'步骤控件不存在或不可用')
                    d.update(parameters=u.get('trace'),action=u.get('action'),label=u.get('primary'))
                    if stamp:
                        d['before']=s.snapshot(stamp+'-before')
                        if not picture:picture=d['before']
                    require(p['paper']+book['offset']==p['pdf'],'纸页和 PDF 偏移错误')
                    require(d['action']==expected,'本步引用错误')
                    if u.get('question'):require(u['question']==state.get('question'),'界面问题与当前步文件不同')
                    d['imageSha256']=sha(DIST/'pages'/str(p['book'])/(str(p['pdf'])+'.webp'))
                    d['controls']=s.p.evaluate(TRACE)
                    for key,selector in [('step',INNER),('header',HEADER)]:
                        target=s.p.locator(selector)
                        require(target.count()==1,'入口找不到或重叠 '+key)
                        action=target.get_attribute('data-act')
                        result=open_page(s,selector,stamp+'-'+key if stamp else None)
                        d[key]=dict(action=action,**result)
                        require(action==expected,'出处动作不符 '+key)
                        require(re.search(r'(?<!\d)'+str(p['paper'])+r'\s*页',result['label']),'出处标签没有当前页 '+key)
                        require(result['href'].endswith(book['asset']+'#page='+str(p['pdf'])),'原始 PDF 链接错误 '+key)
                        require(result['pixelHash']==d['imageSha256'],'打开的教材图和引用页字节不符 '+key)
                        require(s.p.evaluate(TRACE)==d['controls'],'关闭原页后引用意外跳回 '+key)
                        clicks[key]+=1
                    stats['home'if p['id']==a['source']else'other']+=1
                    if reviews:clicks['reviews']+=1
                except Exception as err:
                    ok=False;d['error']=str(err)[:240]
                    if not picture or not picture.startswith('step-pages/failure-'):picture=s.snapshot('failure-'+code+'-'+str(i+1))
                    print('ERROR',k,i+1,d['error'],flush=True)
                finally:
                    if s.p.locator('#modal[open]').count():s.tap('close')
            try:
                # Start at a changed page to make a broken reset visible.
                s.p.evaluate(SELECT,[steps[indices[0]]])
                s.p.locator('.exBody [data-xreset],.exBody [data-reset],.exBody [data-rx3="reset"]').first.tap(timeout=4500)
                s.settle(2);values['reset']=s.p.evaluate(TRACE)
                require(values['reset']==values['initial']and len(values['initial'])==2,'复位未恢复原页与两处按钮')
                require(values['reset'][0][0]==values['reset'][1][0],'复位后原页与标题栏不同')
                clicks['reset']+=1
            except Exception as err:
                ok=False;values['resetError']=str(err)[:240];picture=s.snapshot('failure-'+code+'-reset')
            e.record(k,'每次选步后两处按钮、纸书页、实际打开的图像及 PDF 页都相符。复位后两处入口恢复原页。',values,ok,'P0',
                '打开 #'+k+'，按 clicked.parameters 切换。依次点选图旁出处与顶栏原页，检查图像和原始 PDF 链接，返回再复位。',picture)
            if len(e.data['cases'])%5==0:print('pages',len(e.data['cases']),dict(stats),dict(clicks),flush=True)
        e.record('steps/network','无外部联网或无效资源。',dict(errors=s.errors,external=s.external,failed=s.failed),not(s.errors or s.external or s.failed))
    e.data['inventory']=dict(stats);e.data['clicks']=dict(clicks);e.save()
if __name__=='__main__':run(cmdline().parse_args())
