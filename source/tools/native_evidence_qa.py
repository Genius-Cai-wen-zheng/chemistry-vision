"""Read the offline evidence index, verify all PNG links, test classroom shortcuts."""
from pathlib import Path
import argparse,json,hashlib
from tools.screens import sync_playwright,page

def run(where,folder,small):
    folder.mkdir(exist_ok=True,parents=True)
    file=where/'index.html'
    errors=[];requests=[];checks=[]
    with sync_playwright()as pw,pw.firefox.launch()as web:
        t=page(web,1366,768)
        c=t.context
        c.set_offline(True)
        c.on('request',lambda r: requests.append(r.url.split(':',1)[0]))
        t.on('pageerror',lambda e:errors.append(str(e)[:160]))
        t.set_default_timeout(30000)
        t.goto(file.resolve().as_uri())
        v=t.evaluate("JSON.parse(document.getElementById('data').textContent)")
        assert small==v['pilot']
        def active():
            t.evaluate('async()=>Promise.all(Array.from(document.images).map(a=>a.decode()))')
            assert t.locator('article:not([hidden]) #live').count()==1
            assert t.locator('#list button[aria-pressed="true"]:visible').count()==1
            return t.locator('#live').get_attribute('href').split('#',1)[-1]
        assert active()=='lab/mol/H2O'
        expected=len(v['rows'])
        assert t.locator('#list button:visible').count()==expected
        if not small:assert expected==438
        for w,h in [(320,640),(390,844),(820,1180),(1024,600),(1366,768),(1920,1080),(3840,2160)]:
            t.set_viewport_size(dict(width=w,height=h))
            r=t.evaluate("""async()=>{
              await document.fonts.load('600 16px '+getComputedStyle(document.body).fontFamily,'化学视界课件三维核验记录')
              await document.fonts.ready
              await new Promise(requestAnimationFrame)
              await new Promise(requestAnimationFrame)
              const rect=x=>x.getBoundingClientRect()
              const els=Array.from(document.querySelectorAll('nav button,header a,.group button,#q,#live,summary'))
              const small=els.filter(el=>rect(el).width<43.95||rect(el).height<43.95).map(e=>e.id||e.innerText)
              const crossed=els.filter(el=>rect(el).x<-1||rect(el).right>innerWidth+1).map(e=>e.id||e.innerText)
              return {w:innerWidth,h:innerHeight,offset:document.body.scrollWidth-innerWidth,small,crossed}
            }""")
            checks.append(r)
            if r['offset']>1 or r['small'] or r['crossed']:errors.append(r)
            if w in (320,1024,1366,1920,3840):
                t.screenshot(path=folder/(str(w)+'.png'))
        t.set_viewport_size(dict(width=1366,height=768))
        t.fill('#q','C₆H₆')
        assert active()=='lab/mol/C6H6'
        t.fill('#q','not-a-resource')
        assert t.locator('#empty:visible').count()==1
        t.fill('#q','')
        t.locator('#next').tap()
        assert active()==v['rows'][1]['id']
        t.locator('#prev').tap()
        assert active()==v['rows'][0]['id']
        if not small:
            t.locator('nav button').nth(2).tap()
            assert t.locator('#list button:visible').count()==24
            t.fill('#q','NaCl')
            assert active()=='lab/solid/NaCl'
            t.locator('nav button').nth(1).tap()
            t.fill('#q','')
            assert t.locator('#list button:visible').count()==414
        t.fill('#q','lab/mol/NH3')
        assert active()=='lab/mol/NH3'
        with c.expect_page()as new:t.locator('#live').tap()
        model=new.value
        model.wait_for_function("document.querySelector('main')?.dataset.visual==='lab/mol/NH3'&&document.querySelector('#scene0 canvas')")
        engine=model.locator('#scene0').get_attribute('data-pipeline')
        assert engine in ('raycast-zbuffer','webgl-mesh')
        model.close()
        t.fill('#q','')
        t.locator('nav button').first.tap()
        with t.expect_download()as dl:t.locator('header .link').tap()
        assert dl.value.path().read_bytes()==(where/'views.csv').read_bytes()
        print('index, search, filters, real model and CSV',len(checks),'sizes',len(errors),'errors',flush=True)
        count=0
        for start in range(0,expected,12):
            # Independent link and decode check. Do not count DOM clicks as hardware taps.
            hits=t.evaluate("""async start=>{
              const rows=JSON.parse(document.getElementById('data').textContent).rows
              const buttons=document.querySelectorAll('#list button')
              let count=0
              for(let n=start;n<Math.min(rows.length,start+12);n++){
                buttons[n].click()
                const r=rows[n]
                await Promise.all([...document.images].map(async x=>{
                  if(!x.complete)await new Promise((ok,fail)=>{
                    const deadline=setTimeout(()=>fail(new Error('timeout '+r.id+' '+x.id)),12000)
                    x.addEventListener('load',()=>{clearTimeout(deadline);ok()},{once:true})
                    x.addEventListener('error',()=>{clearTimeout(deadline);fail(new Error('load '+r.id+' '+x.id))},{once:true})
                  })
                  if(!x.naturalWidth||!document.getElementById('pictureError').hidden)throw new Error('missing '+r.id+' '+x.id)
                  try{await x.decode()}catch(e){throw new Error('decode '+r.id+' '+x.id+' '+e)}
                }))
                if(document.getElementById('name').innerText!==r.name||
                    document.getElementById('digest').innerText!==r.sha256||
                    document.getElementById('live').hash!=='#'+r.id||
                    [...document.images].some(img=>!img.naturalWidth||img.getAttribute('src')!==r[img.id]))throw new Error(r.id)
                count++
              }
              return count
            }""",start)
            count+=hits
        assert count==expected
        assert all(s in ('file','data','blob')for s in requests)
        res=dict(index=hashlib.sha256(file.read_bytes()).hexdigest(),version=web.version,
                 actualModel='lab/mol/NH3',pipeline=engine,indexed=count,decoded=2*count,layouts=checks,
                 errors=errors,schemes=sorted(set(requests)))
        (folder/'checks.json').write_text(json.dumps(res,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
        print(count,'records',2*count,'captures',len(errors),'errors',flush=True)
        assert not errors,errors[:6]

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dir',type=Path,default=Path('work/model-evidence/inspection'))
    p.add_argument('--out',type=Path,default=Path('work/evidence-checks'))
    p.add_argument('--pilot',action='store_true')
    opt=p.parse_args()
    run(opt.dir,opt.out,opt.pilot)
