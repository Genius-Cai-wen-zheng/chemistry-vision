"""Regression for the downloadable inspection page. Source geometry and SHA
are taken from the local release. Run after tools/measure_atlas.py.

Example
    python tools/measure_atlas_qa.py --engines firefox chromium --all
"""
from pathlib import Path
import argparse, json, hashlib, math, platform, re, base64
from importlib.metadata import version
from tempfile import TemporaryDirectory
from tools.screens import launch,page,sync_playwright

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def ordered(geo):
    return geo['formula'].translate(str.maketrans("0123456789","₀₁₂₃₄₅₆₇₈₉"))

def readmeta(filename):
    return json.loads(filename.read_bytes())

def export(out,raw):
    out.write_text(json.dumps(raw,ensure_ascii=False,indent=1,allow_nan=False)+'\n',encoding='utf-8')

CHECK="""async () => {
 const b=s=>document.querySelector(s),c=b('#mesh canvas')
 const w=c.width,h=c.height
 const {data}=c.getContext('2d').getImageData(0,0,w,h)
 let n=0,lo=w,hi=0,top=h,bottom=0
 for(let x=0,y=0,k=3;k<data.length;k+=4){
  if(data[k]){
   n++
   lo=Math.min(lo,x);hi=Math.max(hi,x)
   top=Math.min(top,y);bottom=Math.max(bottom,y)
  }
  if(++x>=w){x=0;y++}
 }
 const sum=await crypto.subtle.digest('SHA-256',data)
 const t=s=>b(s).textContent
 return {id:c.dataset.id,mode:c.dataset.mesh,engine:c.dataset.renderer,triangles:+c.dataset.triangles,
  orientation:c.dataset.pose,zoom:+c.dataset.zoom,busy:c.dataset.busy==='true',
  size:[w,h],ink:n,box:[lo,top,hi,bottom],digest:Array.from(new Uint8Array(sum),x=>x.toString(16).padStart(2,'0')).join(''),
  title:b('#name').firstChild.nodeValue,formula:t('#name span'),checked:t('#check'),
  sites:[...document.querySelectorAll('#sample b')].map(x=>x.textContent.trim()),
  readings:[...document.querySelectorAll('.read strong')].map(x=>x.textContent.trim()),
  figures:[...document.querySelectorAll('#meshFacts b')].map(x=>Number(x.textContent.replace(/,/g,''))),
  book:t('#book .mono'),source:t('#origin'),active:b('#items button[aria-current=true]')?.dataset.key,
  count:document.querySelectorAll('#mesh canvas').length}
}"""
LAYOUT="""() => {
 const by=s=>document.querySelector(s)
 const rect=s=>by(s).getBoundingClientRect()
 const errors=[]
 const layout={errors}
 const outOfFlow=(parent,child)=>rect(child).top<rect(parent).top-1||rect(child).bottom>rect(parent).bottom+1
 const overlap=(a,b)=>rect(a).bottom>rect(b).top+1
 for(const el of document.querySelectorAll('button,#find')){
  if(!el.getClientRects().length)continue
  const r=el.getBoundingClientRect(),label=el.id||el.ariaLabel||el.textContent.trim().slice(0,30)
  if(Math.min(r.width,r.height)<43.9)errors.push([label,'tap',r.width,r.height])
  if(el.scrollWidth>el.clientWidth+1||el.scrollHeight>el.clientHeight+1)errors.push([label,'content',el.scrollWidth,el.clientWidth,el.scrollHeight,el.clientHeight])
  if(r.left<-.5||r.right>innerWidth+.5)errors.push([label,'horizontal',r.left,r.right])
 }
 for(const tag of ['main','.mast','.headline','#name','.viewer','.fileBar','#meshFacts','.record','.readings','#sample','.metrics','.toolbar','#items','.categories']){
  const b=by(tag)
  if(b.scrollWidth>b.clientWidth+1)errors.push([tag,'scroll-x',b.scrollWidth,b.clientWidth])
 }
 for(const pair of [['.headline','.frame'],['.frame','.toolbar'],['.toolbar','.fileBar'],['.cap','.readings'],['.readings','.record footer']]){
  if(overlap(...pair))errors.push(['overlap',...pair])
 }
 if(innerWidth<=830||innerHeight<=520){
  if(overlap('.viewer','.record'))errors.push(['cards'])
  if(overlap('#origin','.record footer'))errors.push(['source-footer'])
 }
 if(outOfFlow('.viewer','.fileBar')||outOfFlow('.record','.record footer'))errors.push(['bottom'])
 if(rect('.frame').height<155||rect('.frame').width<245)errors.push(['frame',rect('.frame').width,rect('.frame').height])
 for(const b of ['.viewer','.record','.readings','.frame','.fileBar','.record footer']){
  const r=rect(b)
  layout[b]=[r.x,r.y,r.width,r.height].map(v=>+v.toFixed(2))
 }
 if(document.body.scrollWidth>innerWidth+1||document.body.scrollHeight>innerHeight+1)errors.push(['body'])
 return layout
}"""
WAIT="""key=>{ const c=document.querySelector('#mesh canvas')
 return c&&c.dataset.id===key&&c.dataset.mesh&&c.dataset.busy==='false'&&document.querySelector('#check').textContent==='GLB 一致' }"""
MOTION=['right','up','left','down','near','far','home','grid','solid']
KEYS=['mol/H2O','mol/CH4','mol/HCl','mol/C6H6','mol/diphenylbutadiene','solid/NaCl','solid/C','solid/SO4-ion','mol/CO2']
SIZES=[(320,568),(375,812),(390,844),(640,360),(768,1024),(831,600),(1024,600),(1080,650),(1081,600),
       (1200,675),(1201,675),(1280,720),(1366,768),(1536,864),(1920,1080),(3840,2160)]

def primary(browser,opt,engine):
    chromium=engine=='chromium'
    active=opt.page.resolve()
    data=readmeta(opt.work/'measurements.json')
    info=readmeta(opt.work/'metadata.json')
    assert info['output']==sha(active.read_bytes())
    models=readmeta(Path('dist/data/models.json'))
    entries={item['id']:item for item in data['rows']}
    out=opt.out/engine
    out.mkdir(parents=True,exist_ok=True)
    summary=dict(input=info['output'],reference=info['table'],library=info['source'],runner=sha(Path(__file__).read_bytes()),
                 browser=browser.version,engine=engine,network='Chromium interception of local HTML' if chromium else 'file:',
                 os=platform.system(),arch=platform.machine(),python=platform.python_version(),playwright=version('playwright'),target=len(entries) if opt.all else len(KEYS),
                 errors=[],models=[],breakpoints=[],actions=[],search=[],exports=[],complete=False)
    errors=summary['errors']
    def watch(t,filename):
        u='https://atlas.invalid/'
        def route(r):
            if chromium and r.request.url==u:
                return r.fulfill(path=filename,content_type='text/html;charset=utf-8')
            errors.append({'network':r.request.url[:120]})
            r.abort()
        t.context.route('http**://**/*',route)
        t.on('pageerror',lambda e:errors.append({'pageerror':str(e)[:240]}))
        t.context.set_offline(True)
        t.set_default_timeout(22000)
        return u if chromium else filename.as_uri()
    def save():export(out/'result.json',summary)
    def frames():t.evaluate("()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(()=>ok(1))))")
    def screenshot(name,force=False):
        if force or opt.photos:
            t.screenshot(path=out/(name+'.png'),timeout=30000)
    def check(got,k):
        r=entries[k];g=models[k]
        assert got['title']==g['name'] and got['formula']==ordered(g),(k,got)
        assert got['id']==got['active']==k and got['checked']=='GLB 一致'
        assert got['figures']==[r['centres'],r['rods'],got['triangles']] and got['triangles']>100
        assert got['engine']=='glb-indexed-zbuffer' and got['count']==1 and got['ink']>280 and not got['busy']
        assert got['sites']==[g['positions'][n-1][0]+' #'+str(n)for n in r['order']]
        wanted=[f"{r['distancePm']['shown']:.1f} pm"]
        if r['angleDeg']:wanted+=[f"{r['angleDeg']['shown']:.1f}°"]
        assert got['readings']==wanted,(k,got['readings'],wanted)
        assert re.fullmatch('B[1-5]-P[0-9]+',got['book']) and got['source']
        assert got['mode']=='solid' and got['zoom']==1
        assert all(x>0 for x in got['box'][:2]) and all(x+1<y for x,y in zip(got['box'][2:],got['size'])),(k,got)
    def go(k):
        t.evaluate("id=>document.querySelector('[data-key=\"'+CSS.escape(id)+'\"]').click()",k)
        t.wait_for_function(WAIT,arg=k)
    def rec(label,read=False):
        if read:
            obj=t.evaluate(CHECK)
            summary['actions'].append(dict(phase=label,**obj))
            return obj
        z=t.evaluate(LAYOUT)
        if z['errors']:
            errors.append([label,z['errors'][:6]])
            if len(errors)<=10:screenshot('issue-'+label.replace('/','-'),True)
        return z
    def group(name):
        return t.locator('[data-act="'+name+'"]')
    def download(selector,suffix):
        with t.expect_download(timeout=30000)as pending:t.locator(selector).tap()
        raw=pending.value
        assert raw.suggested_filename.endswith(suffix)
        return raw.path().read_bytes()
    t=page(browser,1366,768)
    dest=watch(t,active)
    try:
        t.goto(dest,wait_until='domcontentloaded',timeout=60000)
        t.wait_for_function(WAIT,arg='lab/mol/H2O')
        frames()
        btn=t.locator('#items button')
        assert btn.count()==438
        if not opt.layout_only:
            for i,key in enumerate(entries if opt.all else ['lab/'+k for k in KEYS]):
                go(key)
                fact=t.evaluate(CHECK)
                summary['models'].append(fact)
                check(fact,key)
                rec(key)
                if i%24==0:
                    print(engine,'models',i+1,len(errors),flush=True)
                    save()
        for i,(w,h) in enumerate(SIZES):
            k='lab/'+KEYS[i%len(KEYS)]
            t.set_viewport_size(dict(width=w,height=h))
            go(k);frames()
            label=f'{w}x{h}'
            look=rec(label);look.update(size=[w,h],id=k)
            summary['breakpoints'].append(look)
            screenshot(label)
            if w<=1080:
                t.locator('#openLibrary').tap()
                assert t.locator('#find').is_visible() and t.locator('main').evaluate('b=>b.inert')
                if w in (320,390,1024):screenshot(label+'-drawer')
                rec(label+'-drawer')
                t.locator('#closeList').tap()
                assert t.locator('#sidebar').is_hidden() and t.locator('main').evaluate('b=>!b.inert')
            if w in (320,390,1366):
                t.locator('#detail').tap()
                assert t.locator('dialog[open]').count()==1 and t.locator('tbody tr').count()==len(entries[k]['order'])
                assert entries[k]['raw']['源 SHA-256'] in t.locator('#details').inner_text()
                screenshot(label+'-detail')
                t.locator('#dismiss').tap()
            save()
        if opt.layout_only:
            print(engine,'layout',len(errors),errors[:2])
            assert not errors,errors[:2]
            return
        t.set_viewport_size(dict(width=1366,height=768))
        for f,limit in [('solid',24),('mol',414),('all',438)]:
            t.locator('[data-filter="'+f+'"]').tap()
            assert btn.count()==limit
        for term,key in [('H₂O','mol/H2O'),('SO4^2-','solid/SO4-ion'),('硫酸根','solid/SO4-ion'),('NaCl','solid/NaCl'),
                         ('lab/mol/diphenylbutadiene','mol/diphenylbutadiene'),('甲烷','mol/CH4'),('二氧化碳','mol/CO2')]:
            k='lab/'+key
            t.locator('#find').fill(term)
            summary['search'].append(dict(term=term,first=btn.first.get_attribute('data-key'),count=btn.count()))
            assert summary['search'][-1]['first']==k,summary['search'][-1]
            btn.first.tap()
            t.wait_for_function(WAIT,arg=k)
            check(t.evaluate(CHECK),k)
        t.locator('#find').fill('zzUnknownEntry90411')
        assert btn.count()==0 and t.locator('#prev').is_disabled() and t.locator('#next').is_disabled()
        t.locator('#find').fill('')
        for k in ['lab/mol/H2O','lab/mol/HCl','lab/solid/NaCl','lab/solid/SO4-ion','lab/mol/diphenylbutadiene']:
            go(k)
            glb=download('#glb','.glb')
            assert glb==Path('dist/data/media',entries[k]['file']).read_bytes()
            js=download('#data','.json')
            item=json.loads(js)
            assert item['geometry']==models[k] and item['sample']==entries[k] and item['glb']==sha(glb) and item['source']==t.locator('#book .mono').inner_text()
            summary['exports'].append(dict(id=k,glb=sha(glb),json=sha(js)))
            t.locator('#detail').tap()
            assert js==download('#saveDetail','.json')
            t.locator('#dismiss').tap()
            save()
        go('lab/mol/H2O')
        screenshot('water')
        t.locator('#next').tap()
        t.wait_for_function(WAIT,arg='lab/mol/NH3')
        t.locator('#prev').tap()
        t.wait_for_function(WAIT,arg='lab/mol/H2O')
        t.locator('#how').tap()
        assert info['version']['build'] in t.locator('#details').inner_text()
        t.locator('#dismiss').tap()
        start=rec('init',True)
        pos=t.locator('canvas').bounding_box()
        x,y=[pos['x']+pos['width']*.46,pos['y']+pos['height']*.51]
        t.mouse.move(x,y);t.mouse.down()
        t.mouse.move(x+88,y-58,steps=6);t.mouse.up()
        frames()
        rotated=rec('drag',True)
        assert rotated['digest']!=start['digest'] and rotated['orientation']!=start['orientation']
        for m in ['home']+MOTION:
            group(m).tap()
            frames()
            current=rec(m,True)
            assert current['sites']==start['sites'] and current['readings']==start['readings'] and not current['busy']
            if m in ('up','right','left','down','grid','near'):assert current['digest']!=start['digest']
            if m in ('home','solid'):assert current['digest']==start['digest'] and current['zoom']==1
            if m=='near':assert abs(current['zoom']-1.22)<.001
            if m=='grid':screenshot('wire')
        if chromium:
            device=t.context.new_cdp_session(t)
            from tools.verify_contacts import transition
            summary['contacts']=[]
            for lift in (1,2):
                proof={}
                summary['contacts'].append(proof)
                phases=transition(device,t,t.locator('canvas'),lift,proof,lambda name:rec('lift-'+str(lift)+'-'+name,True))
                pinch=phases['pinch'];one=phases['continuation'];reset=phases['finish']
                assert 1.3<pinch['zoom']<1.48 and pinch['busy'] and one['orientation']!=pinch['orientation']
                assert pinch['digest']==phases['lift']['digest'] and pinch['orientation']==start['orientation']
                assert not reset['busy'] and reset['zoom']==one['zoom']==pinch['zoom']
                assert reset['orientation']==one['orientation']!=phases['first']['orientation']!=pinch['orientation']
                def distance(p,q):
                    v=[list(map(float,obj['orientation'].split())) for obj in (p,q)]
                    return 2*math.degrees(math.acos(min(1,abs(sum(x*y for x,y in zip(*v)))/math.prod(math.hypot(*r) for r in v))))
                assert 0<distance(phases['first'],pinch)<9
                assert distance(one,pinch)>10
                group('home').tap()
                frames()
                assert rec('recovered-'+str(lift),True)['digest']==start['digest']
                save()
            device.detach()
        t.set_viewport_size(dict(width=390,height=844))
        t.locator('#openLibrary').tap()
        t.locator('#find').fill('SO₄²⁻')
        btn.first.tap()
        t.wait_for_function(WAIT,arg='lab/solid/SO4-ion')
        t.locator('#detail').tap()
        assert t.locator('#topic').inner_text().startswith('硫酸根')
        t.locator('#dismiss').tap()
        screenshot('mobile-end')
        t.close()
        with TemporaryDirectory() as temp:
            provisional=Path(temp)/'injected.html'
            original=active.read_text(encoding='utf-8')
            data=original.split('<script type="application/json" id="records">',1)[1].split('</script>',1)[0]
            old=json.loads(data)['base']['catalog']['lab/mol/H2O']['prefix']
            assert original.count(old)==1
            upset=bytearray(base64.b64decode(old));upset[-10]^=1
            provisional.write_text(original.replace(old,base64.b64encode(upset).decode()),encoding='utf-8')
            t=page(browser,1366,768)
            t.goto(watch(t,provisional),wait_until='domcontentloaded',timeout=60000)
            t.wait_for_function("()=>document.querySelector('#check').textContent==='未核对'")
            assert not t.locator('#mesh canvas').count()
            assert all(t.locator('#'+k).is_disabled() for k in ['detail','glb','data'])
            summary['injected']={'input':sha(provisional.read_bytes()),'status':t.locator('#meshStatus').inner_text()}
            screenshot('changed-data')
            t.locator('#next').tap()
            t.wait_for_function(WAIT,arg='lab/mol/NH3')
            summary['injected']['recovered']=t.locator('#name').inner_text()
            screenshot('recovery')
        summary['complete']=True
        print(engine,len(summary['models']),len(errors),errors[:1])
    except Exception as issue:
        summary['abort']=str(issue)[:620]
        if not t.is_closed():screenshot('abort',True)
        raise
    finally:
        save()
        if not t.is_closed():t.close()
    assert not errors,(engine,len(errors),errors[:2])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--page',type=Path,default=Path('output/Measure-Review.html'))
    p.add_argument('--work',type=Path,default=Path('work/measure-atlas'))
    p.add_argument('--out',type=Path,default=Path('work/measure-atlas/qa'))
    p.add_argument('--engines',nargs='+',default=['firefox','chromium'],choices=['firefox','chromium'])
    p.add_argument('--all',action='store_true')
    p.add_argument('--layout-only',action='store_true')
    p.add_argument('--photos',action='store_true')
    opt=p.parse_args()
    if not __debug__:raise SystemExit('Run Python with assertions enabled')
    with sync_playwright()as p:
        for engine in opt.engines:
            b=p.firefox.launch() if engine=='firefox' else launch(p,False)
            try:primary(b,opt,engine)
            finally:b.close()

if __name__=='__main__':main()
