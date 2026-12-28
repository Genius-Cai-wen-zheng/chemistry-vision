"""Check short selections in a filtered crystal. Run filtered_sites.cjs first.

Distances in these three face diagonals are derived independently from the
published conventional cell lengths, not the application measurement output.
"""
import argparse,json,re,math
from pathlib import Path
from tools.screens import launch,page,sync_playwright
from tools.measure_view_qa import sha,LAYOUT
TRACE="""(()=>{
 const original=CanvasRenderingContext2D.prototype
 const fn=original.fillText,cl=original.clearRect
 original.fillText=function(text,x,y,...args){
   if(this.canvas.matches('.overlay')&&!text.includes('·#')){
    (this.canvas.centres??=[]).push([text,x,y])
   }
   return fn.call(this,text,x,y,...args)
 }
 original.clearRect=function(...args){this.canvas.centres=[];return cl.apply(this,args)}
})()"""
def run(browser,mode,opt,states):
    actual=opt.page.resolve()
    url='https://sites.invalid/'
    t=page(browser,1366,768,force_webgl=mode=='webgl')
    t.context.set_offline(True)
    t.add_init_script(TRACE)
    root=actual.as_uri() if mode=='firefox' else url
    out=opt.out/mode;out.mkdir(parents=True,exist_ok=True)
    result=dict(engine=mode,version=browser.version,input=sha(actual.read_bytes()),script=sha(Path(__file__).read_bytes()),inventory=sha(opt.inventory.read_bytes()),trials=[],errors=[],complete=False)
    errors=result['errors']
    def recv(r):
        if r.request.url==url and mode!='firefox':
            return r.fulfill(path=actual,content_type='text/html;charset=utf-8')
        errors.append(r.request.url[:100]);r.abort()
    t.context.route('http**://**/*',recv)
    t.on('pageerror',lambda e:errors.append(str(e)[:185]))
    t.set_default_timeout(17000)
    def frames():t.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1)))))')
    def save():(out/'checks.json').write_text(json.dumps(result,indent=1,ensure_ascii=False)+'\n')
    def tap(name):
        t.locator('[data-act="'+name+'"]:visible').first.tap()
        frames()
    def check(q):
        key=q['id'];path='lab/solid/'+key;count=q['n']
        trial=dict(id=path,cut=q['cut'],expected=count,checks={})
        result['trials'].append(trial)
        def note(k,condition,level):trial['checks'][k]='pass' if condition else level
        if t.url==root+'#'+path:t.reload(wait_until='domcontentloaded')
        else:t.goto(root+'#'+path,wait_until='domcontentloaded')
        t.wait_for_function("v=>document.querySelector('main')?.dataset.visual===v&&document.querySelector('#scene0[data-pipeline] canvas')",arg=path)
        frames()
        assert t.locator('#scene0').get_attribute('data-pipeline')==('webgl-mesh' if mode=='webgl' else 'raycast-zbuffer')
        tap('kind:body')
        if q['cut']:tap('mv:cut')
        tap('mv:labels');tap('mv:measure')
        text=lambda:t.locator('#measured').inner_text()
        trial['initial']=label=text()
        centres=t.locator('canvas.overlay').first.evaluate('c=>c.centres')
        trial['centres']=centres
        assert centres and len(centres)==count,(path,centres)
        assert sorted(z[0] for z in centres)==sorted(z[0] for z in q['sites'])
        note('hint',('三点' not in label and '测角' not in label and (('仅有一个粒子' in label and '全部' in label) if count==1 else '测距' in label)),'P2')
        canvas=t.locator('#scene0 canvas').first.bounding_box()
        for symbol,x,y in centres:
            t.touchscreen.tap(canvas['x']+x,canvas['y']+y);frames()
            trial.setdefault('readings',[]).append(text())
        current=trial['readings'][-1]
        note('noAngle',all('再选一点测角' not in s and '°' not in s for s in trial['readings']) and t.locator('#angleTools').is_hidden(),'P2')
        note('identified',all('双原子' not in s and '分子' not in s for s in [label]+trial['readings']),'P0')
        if count==1:
            note('needMore','再选一点' not in current and '全部' in current and 'pm' not in current,'P2')
        else:
            # COD 9011998, 2300702, 1010995. The two retained sites differ
            # by 1/2 along each of two axes of the conventional cubic cell.
            cell={'C':356.6636,'Si':543.0941,'SiC':434.8}[key]
            reference=cell/math.sqrt(2)
            trial['derivedPm']=reference
            assert abs(reference-q['pm'])<.0001,(q,reference)
            match=re.search(r'(\d+\.\d+)\s*pm',current)
            note('distance',match and abs(float(match[1])-q['pm'])<=.05001 and abs(float(match[1])-reference)<=.15,'P0')
            note('twoSites','仅测距' in current and '再选' not in current,'P2')
        layout=t.evaluate(LAYOUT)
        note('touch',layout['horizontal']<=1 and layout['overflow']<=1 and all(min(b['width'],b['height'])>=43.99 and b['hit'] for b in layout['buttons']),'P1')
        if count==2 or (key=='NaCl' and not q['cut'])or opt.photos:
            f=out/(key+('-cut' if q['cut'] else '-whole')+'.png')
            t.screenshot(path=f);trial['shot']=[f.name,sha(f.read_bytes())]
        tap('kind:all')
        note('restoreAll','三点测角' in text() and '双原子' not in text(),'P1')
        tap('mv:reset')
        note('reset',not t.locator('#measured').is_visible(),'P1')
    try:
        for q in states:
            if q['n']>2 or opt.short and q['id'] not in ('NaCl','C'):continue
            assert q['repeat']==1 and q['kind']=='body'
            check(q);save()
        assert not errors
        result['complete']=True
    except Exception as e:
        result['failure']=str(e)[:360]
        t.screenshot(path=out/'failure.png')
        raise
    finally:
        save()
        t.context.close()
    v=[c for q in result['trials']for c in q['checks'].values()]
    print(mode,len(result['trials']),{k:v.count(k) for k in ['pass','P0','P1','P2']},flush=True)
    return all(c=='pass'for c in v)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--page',type=Path,default=Path('output/ChemistryVision-3D.html'))
    p.add_argument('--inventory',type=Path,default=Path('work/filtered/states.json'))
    p.add_argument('--out',type=Path,default=Path('work/filtered/observations'))
    p.add_argument('--engines',nargs='+',choices=['software','webgl','firefox'],default=['software','webgl','firefox'])
    p.add_argument('--short',action='store_true')
    p.add_argument('--photos',action='store_true')
    opt=p.parse_args()
    states=json.loads(opt.inventory.read_bytes())
    ok=True
    with sync_playwright() as pw:
        for kind in opt.engines:
            b=pw.firefox.launch() if kind=='firefox' else launch(pw,kind=='webgl')
            try:ok=run(b,kind,opt,states) and ok
            finally:b.close()
    if not ok:raise SystemExit(1)
