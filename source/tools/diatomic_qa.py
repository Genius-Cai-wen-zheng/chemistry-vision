"""Read distances from the shipped model shelf and exercise the two-site UI.
Run after tools/model_pack.py. P2 hints never mask P0 distances or P1 touch errors.
"""
from pathlib import Path
import argparse,json,math,re
from tools.measurementqa import geometry,target
from tools.measure_view_qa import LAYOUT,sha
from tools.screens import launch,page,sync_playwright

def cases(short):
    data=json.loads(Path('src/models.json').read_bytes())
    ids=[m['id'] for m in data if len(m['atoms'])==2]
    assert len(ids)==14 and all(len(m['atoms'])>=2 for m in data)
    for key in (['HCl','I2'] if short else ids):
        yield key,1366,768,[2]
    yield 'HCl/H2O',1366,768,[2,3]
    yield 'CH4/I2',1366,768,[5,2]
    yield 'N2/O2',1024,768,[2,2]
    yield 'I2',320,640,[2]
    yield 'HCl',568,320,[2]
    yield 'H2O',1366,768,[3]

def run(b,kind,args):
    source=args.page.resolve()
    html=source.read_bytes()
    out=args.out/kind
    out.mkdir(exist_ok=True,parents=True)
    host='https://distances.invalid/'
    origin=source.as_uri() if kind=='firefox' else host
    result=dict(version=b.version,engine=kind,library=sha(html),script=sha(Path(__file__).read_bytes()),requests=[],errors=[],cases=[],complete=False)
    errors=result['errors']
    def intercept(r):
        if r.request.url==host and kind!='firefox':
            result['requests'].append(host)
            return r.fulfill(body=html,content_type='text/html; charset=utf-8')
        errors.append(r.request.url[:100]);r.abort()
    t=page(b,1366,768,force_webgl=kind=='webgl')
    t.context.set_offline(True)
    # Exercise the product's own visible "select and copy" fallback without
    # reading or writing the system clipboard. Leave event handlers untouched.
    t.add_init_script("Object.defineProperty(navigator,'clipboard',{value:undefined})")
    t.context.route('http**://**/*',intercept)
    t.on('pageerror',lambda e:errors.append(str(e)[:220]))
    t.set_default_timeout(25000)
    def save():
        (out/'checks.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
    def act(action):
        t.locator('[data-act="'+action+'"]:visible').first.tap()
    def tick():
        t.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true)))))')
    def hint():return t.locator('#measured').inner_text()
    def check(d,key,condition,severity):
        d['tests'][key]='pass' if condition else severity
    def snapshot(d,identifier):
        f=out/(identifier+'.png')
        t.screenshot(path=f)
        d.setdefault('snapshots',{})[f.name]=sha(f.read_bytes())
    def test(ids,w,h,counts):
        key='lab/mol/'+ids
        name=f'{w}-'+ids.replace('/','-')
        d=dict(id=key,size=[w,h],counts=counts,tests={},steps=[])
        result['cases'].append(d)
        t.set_viewport_size(dict(width=w,height=h))
        if t.url==origin+'#'+key:t.reload(wait_until='domcontentloaded')
        else:t.goto(origin+'#'+key,wait_until='domcontentloaded')
        t.wait_for_function('v=>document.querySelector("main")?.dataset.visual===v&&document.querySelector("#scene0[data-pipeline] canvas")',arg=key)
        tick()
        for i in range(len(counts)):
            assert t.locator('#scene'+str(i)).get_attribute('data-pipeline')==('webgl-mesh' if kind=='webgl' else 'raycast-zbuffer')
        act('mv:measure');tick()
        start=hint()
        d['initial']=start
        if max(counts)==2:
            check(d,'twoOnly','测距' in start and not any(term in start for term in ('三点','测角','顶点')),'P2')
        else:
            check(d,'threeAvailable','测距' in start and '测角' in start,'P2')
        for side,(id,n) in enumerate(zip(ids.split('/'),counts)):
            loc=geometry('lab/mol/'+id,n)
            chosen=[1,2] if n==2 else [2,1,3]
            pts=[loc[i-1][:3] for i in chosen]
            prefix=f'{side}-'
            expected=math.dist(*pts[:2])*100
            step=dict(id=id,side=side,sites=loc,order=chosen,expectedPm=expected,readouts=[])
            d['steps'].append(step)
            for k,atom in enumerate(chosen):
                canvas=t.locator('#scene'+str(side)+' canvas').first.bounding_box()
                x,y=target(canvas,loc,atom)
                t.touchscreen.tap(x,y)
                tick()
                text=hint()
                step['readouts'].append(dict(at=[x,y],text=text))
                check(d,prefix+'sequence'+str(k+1),[int(v) for v in re.findall(r'#(\d+)',text)]==chosen[:k+1],'P1')
                if k==0:check(d,prefix+'next','测距' in text,'P2')
                if k==1:
                    m=re.search(r'(\d+(?:\.\d+)?)\s*pm',text)
                    seen=float(m[1]) if m else None
                    step['seenPm']=seen
                    check(d,prefix+'distance',seen is not None and abs(seen-expected)<=.05001,'P0')
                    check(d,prefix+'noPseudoAngle','°' not in text and t.locator('#angleTools').is_hidden(),'P0')
                    check(d,prefix+'prompt',('测角' in text)==(n>2) and (n>2 or not any(word in text for word in ('三点','再选一点','顶点'))),'P2')
                    layout=t.evaluate(LAYOUT)
                    step['layout']=layout
                    check(d,prefix+'fit',layout['area']['bottom']<=layout['line']['y']+.5 and layout['line']['bottom']<=layout['tools']['y']+.5 and layout['overflow']<=1 and layout['horizontal']<=1,'P1')
                    check(d,prefix+'clearButton',len(layout['buttons'])==1 and all(min(x['width'],x['height'])>=43.99 and x['hit'] for x in layout['buttons']),'P1')
                    if n==2 and (id in ['HCl','I2','O2'] or args.photos):snapshot(d,name+'-'+str(side))
                if k==2:
                    check(d,prefix+'angle','空间角' in text and t.locator('#angleTools').is_visible(),'P1')
        act('clearPick');tick()
        check(d,'clear',hint()==start and t.locator('#angleTools').is_hidden(),'P1')
        act('mv:reset');tick()
        check(d,'reset',t.locator('#measured').is_hidden(),'P1')
        act('sources')
        about=t.locator('#modal').inner_text()
        d['instructions']=about.splitlines()[-1]
        if max(counts)==2:
            check(d,'help','双原子分子' in about and '选完三点' not in about,'P2')
        act('close')
        act('fileInfo')
        check(d,'noComposer',not t.locator('#modal textarea,[data-act="shareShelf"]').count(),'P1')
        act('modelRefs')
        text=t.locator('#modal .prose').inner_text()
        d['references']=text
        check(d,'references',all('lab/mol/'+k in text for k in ids.split('/')),'P1')
        check(d,'diatomicRefs',('双原子分子' in text)==(2 in counts) and ('核间距' in text)==(2 in counts),'P2')
        check(d,'angleRefs',('空间角' in text)==(max(counts)>2),'P2')
        for i,k in enumerate(counts):
            one=t.locator('#modal .refModel').nth(i).inner_text()
            check(d,'perModel-'+str(i),('空间角' in one)==(k>2) and ('双原子分子' in one)==(k==2),'P2')
        act('close')
    try:
        for args1 in cases(args.short):
            test(*args1);save()
        assert not errors
        result['complete']=True
    finally:
        save()
        t.context.close()
    tests=[v for d in result['cases'] for v in d['tests'].values()]
    print(kind,len(result['cases']),{v:tests.count(v) for v in ['pass','P0','P1','P2']},flush=True)
    return all(v=='pass' for v in tests)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--page',type=Path,default=Path('output/ChemistryVision-3D.html'))
    p.add_argument('--out',type=Path,default=Path('work/diatomic'))
    p.add_argument('--short',action='store_true')
    p.add_argument('--photos',action='store_true')
    p.add_argument('--engines',nargs='+',choices=['software','webgl','firefox'],default=['software','webgl','firefox'])
    args=p.parse_args()
    success=True
    with sync_playwright() as pw:
        for engine in args.engines:
            browser=pw.firefox.launch() if engine=='firefox' else launch(pw,engine=='webgl')
            try:success=run(browser,engine,args) and success
            finally:browser.close()
    if not success:raise SystemExit(1)
