"""Legacy diagnostic: inspect header actions for the 4b5639af source mismatch.
Use step_pages.py to repeat the stronger, image-level check on subsequent versions.
"""
from collections import Counter
import re
from evidence import DIST,cmdline,Evidence,sha,read
from panels import SET
from screen import Screen
from review_sources import open_page,TOP
SELECT=SET.replace('return {title,sub,',"""const top=[...document.querySelectorAll('main button[data-act^="page:"]')].find(el=>!el.closest('.exBody')&&el.getClientRects().length)
   return {header:top?.innerText,link:top?.dataset.act,shown:txt('.xh-source,.x45-source,.x45-heading span'),inside:q('.xh-source,.x45-source')?.dataset.act,title,sub,""")
KEEP=SELECT.replace('states=series.map(execute)\n reset()','states=series.map(execute)')
TAP={'x1-origins','x2-cells','x3-enthalpy','x5-numbering','x5-mass'}
def run(o):
    library=DIST/'data/library.json';lib=read(library)
    e=Evidence('legacy-headings',o.out,[library,DIST/'app.css',DIST/'app.js'])
    pages={m['id']:m for m in lib['pages']};summary=Counter()
    e.data['scope']='对比旧版的显示出处和标题栏教材按钮。逐步检查可见文字和跳转目标，指定样例另有实际触按记录。'
    with Screen(e)as s:
        for asset in lib['assets']:
            if asset['kind']!='extra'or '讲评'in asset['name']:continue
            k=asset['id'];code=k.split('/')[-1];path=DIST/'data/media'/(asset['key']+'.steps.json')
            steps=read(path);off=[i for i,row in enumerate(steps)if row['source']!=asset['source']]
            if not off:continue
            s.route(k);trace=s.p.evaluate(SELECT,steps)
            result=dict(home=asset['source'],steps=[],different=[],stepFile=path.name,fileSha256=sha(path));pic=None
            for j,(t,q)in enumerate(zip(steps,trace['states']),1):
                p=pages[t['source']];expected='page:%d:%d'%(p['book']-1,p['paper'])
                record=dict(no=j,source=t['source'],pdf=p['pdf'],expected=expected,parameters=q.get('trace'),shown=q.get('shown'),inside=q.get('inside'),header=q.get('header'),action=q.get('link'))
                if q.get('link')!=expected or not re.search(r'(?<!\d)'+str(p['paper'])+r'\s*页',q.get('header','')):
                    result['different'].append(j);summary['mismatch']+=1
                summary['other'if j-1 in off else'home']+=1;result['steps'].append(record)
            if code in TAP:
                j=off[0];s.p.evaluate(KEEP,[steps[j]]);s.settle(2)
                record=result['steps'][j];record['before']=pic=s.snapshot(code+'-'+str(j+1))
                record['opened']=open_page(s,TOP,code+'-header')
                if record.get('inside'):record['bodyOpened']=open_page(s,'.exBody [data-act="'+record['inside']+'"]',code+'-body')
            e.record(k,'切换步骤后标题栏实际指向本步标注的原页。',result,not result['different']and trace['restored'],'P0',
                     '打开 #'+k+'，按 parameters 切换。检查上方按钮页码及指向，部分案例另点原页。',pic)
    e.data['inventory']=dict(summary);e.save()
if __name__=='__main__':run(cmdline().parse_args())
