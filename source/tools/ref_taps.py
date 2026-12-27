"""Reproduce the offline lecture path for organic elimination, including tab switches."""
from pathlib import Path
import json,time,re,argparse,hashlib,sys
from tools.screens import sync_playwright,page
from playwright.sync_api import TimeoutError as Deadline

init="""(()=>{
 const events=window.refTrace=[]
 const mark=(e)=>{
    const target=e.target.closest?.('[data-act]')?.dataset.act||e.target.tagName||''
    events.push({type:e.type,x:e.clientX,y:e.clientY,target,t:Math.round(e.timeStamp),
       prevented:e.defaultPrevented,open:!!document.querySelector('dialog[open]')})
 }
 for(const key of ['pointerdown','pointerup','pointercancel','click','close','touchcancel'])
    document.addEventListener(key,mark,true)
})()"""
def sha(b):return hashlib.sha256(b).hexdigest()

def exercise(browser,options):
    out=options.out;out.mkdir(parents=True,exist_ok=True)
    files=options.pack
    target=next((files/'演示').glob('06-*.html'))
    b=target.read_bytes()
    m=re.search(br'<script[^>]+id="visual-data"[^>]*>',b)
    payload=json.loads(b[m.end():b.index(b'</script>',m.end())])
    asset=payload['asset']
    assert asset['id']=='demos/organic/56'
    attached=payload['images']
    errors=[];checks=[]
    d=dict(sha256=sha(b),browser=browser.version,id=asset['id'],errors=errors,checks=checks,requestedRounds=options.rounds)
    t=page(browser,1366,768)
    context=t.context
    context.set_offline(True)
    context.add_init_script(init)
    context.set_default_timeout(25000)
    context.on('request',lambda e:errors.append(('request',e.url[:80]))if e.url.startswith('http')else None)
    t.goto((files/'00-打开化学视界.html').resolve().as_uri())
    def save():(out/'taps.json').write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    def probe(action):
        a=p.locator(f'[data-act="{action}"]:visible').first
        target=a.evaluate("""el=>{let b=el.getBoundingClientRect();return {
            act:el.dataset.act,box:[b.x,b.y,b.width,b.height],hit:document.elementFromPoint(b.x+b.width/2,b.y+b.height/2)?.closest('[data-act]')?.dataset.act
        }}""")
        p.evaluate('refTrace.length=0')
        at=time.monotonic()
        a.tap()
        target['tapMs']=round((time.monotonic()-at)*1000)
        return target
    for n in range(options.rounds):
        with context.expect_page()as pending:t.locator('#activities a').nth(5).click()
        p=pending.value
        p.on('pageerror',lambda e:errors.append(('page',str(e)[:120])))
        p.wait_for_function("document.querySelector('main')?.dataset.visual==='demos/organic/56'")
        for i in range(3):
            p.locator('[data-act="orgStep:'+str(i)+'"]').tap()
            assert p.locator('[data-act="orgStep:'+str(i)+'"]').get_attribute('aria-pressed')=='true'
        p.wait_for_timeout(180)
        p.screenshot(path=out/'start.png')
        main=p.locator('[data-act^="page:"]:visible').evaluate_all('els=>els.map(x=>x.dataset.act)')
        refs=[(k,'source:'+k,True)for k in [asset['source'],*asset['additional']]]
        for act in sorted(set(main)):
            _,book,paper=act.split(':')
            refs.append((f'B{int(book)+1}-P{paper}',act,False))
        assert len(refs)==9
        for ref,act,guide in refs:
            if guide:
                p.locator('[data-act=visualGuide]').tap()
                p.locator('dialog[open] h3').first.wait_for()
            if options.gap:p.wait_for_timeout(options.gap)
            rec=probe(act)
            rec.update(round=n+1,ref=ref,guide=guide)
            checks.append(rec)
            at=time.monotonic()
            try:
                p.wait_for_function("""()=>document.querySelector('#modal[open] .standImg img')?.naturalWidth>0""",timeout=7500)
                rec['waitMs']=round((time.monotonic()-at)*1000)
                img=p.locator('dialog[open] .standImg img')
                rec['verified']=img.get_attribute('src')==attached[ref]
                assert rec['verified']
            except Deadline:
                rec['verified']=False
                rec['waitMs']=round((time.monotonic()-at)*1000)
                rec['screen']='fail-%02d-%d.png'%(n+1,len(checks))
                p.screenshot(path=out/rec['screen'])
                rec['message']=p.locator('#modal').inner_text()[:180]if p.locator('#modal[open]').count()else ''
                errors.append((n,act,'timeout',rec.get('screen')))
            rec['events']=p.evaluate('refTrace')
            if p.locator('#modal[open]').count():
                p.locator('#modal[open] [data-act=close]').first.tap()
                p.locator('#modal[open]').wait_for(state='hidden')
            save()
            print(n+1,act,rec['verified'],rec['tapMs'],rec['waitMs'],len(errors),flush=True)
        p.close()
    context.close()
    save()
    assert not errors,errors[:4]

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--pack',type=Path,default=Path('work/classroom-pack/classroom'))
    cli.add_argument('--out',type=Path,default=Path('work/taps'))
    cli.add_argument('--rounds',type=int,default=3)
    cli.add_argument('--gap',type=int,default=0)
    opt=cli.parse_args()
    with sync_playwright()as pc,pc.firefox.launch()as browser:exercise(browser,opt)
