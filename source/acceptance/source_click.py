from pathlib import Path
from screen import Screen
from step_pages import SELECT
from checks import require
from evidence import DIST,cmdline,read,sha,Evidence
o=cmdline().parse_args()
e=Evidence('source-click',o.out,[DIST/'app.js',DIST/'app.css',DIST/'data/library.json'])
lib=read(DIST/'data/library.json')
with Screen(e,size=(1366,768))as s:
 for k,seq in [('x5-numbering',3),('x5-mass',6),('x5-numbering',1),('x5-mass',1)]:
    asset=next(a for a in lib['assets']if a['id']=='explore/'+k)
    states=read(DIST/'data/media'/(asset['key']+'.steps.json'))
    d=states[seq-1];s.route(asset['id']);s.settle(3)
    u=s.p.evaluate(SELECT,[{q:d[q]for q in ('input','parameters')}])['states'][0];s.settle(3)
    nodes=s.p.evaluate("""()=>Array.from(document.querySelectorAll('main [data-act^="page:"],main [data-current-page],main [data-act^="source:"]'),a=>[a.tagName,a.className,a.getAttribute('data-act'),a.dataset.currentPage,a.innerText.slice(0,55)])""")
    expected='page:4:'+d['source'].split('P')[1]
    buttons=s.p.locator('main [data-act^="page:"]');print(k,seq,d['source'],nodes,flush=True)
    if not buttons.count():continue
    target=s.p.locator('main [data-act="'+expected+'"]')
    if not target.count():target=buttons
    before=s.snapshot(k+'-'+str(seq)+'-before')
    target.first.tap(timeout=8500)
    s.p.wait_for_function("()=>document.querySelector('#modal[open] .readerMedia img')?.naturalWidth>0",timeout=12000)
    link=s.p.locator('.reader .origLink').get_attribute('href')
    ref=next(p for p in lib['pages']if p['id']==d['source'])
    print('opened',link, 'want',ref['pdf'],flush=True)
    e.record(asset['id']+'/steps/'+str(seq),'选中该项后，点击课件中的教材按钮应到 '+d['source'],dict(options=u.get('trace'),nodes=nodes,pdf=link,expectedPdf=ref['pdf'],firstScreenshot=before),link.endswith('#page='+str(ref['pdf'])),'P0','选择对应选项，点当前课件可见的教材页入口。',s.snapshot(k+'-'+str(seq)+'-after'))
    s.tap('close')
e.save()
