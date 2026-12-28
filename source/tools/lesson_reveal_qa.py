"""Measure a real touch on a prepared HTML lesson without injecting a click.
Keep immediate visibility and eventual outcomes as distinct observations.
"""
import argparse,json,hashlib
from pathlib import Path
from tools.screens import page,launch,sync_playwright
observe="""(()=>{
 if(window.top!==window)return
 window.taps=[]
 const log=(kind,o)=>{
   const a=document.querySelector('#answer'),b=document.querySelector('[data-action=show]')
   taps.push({kind,t:performance.now(),hidden:a?.hidden,caption:b?.innerText,...o})
 }
 for(const event of ['pointerdown','pointerup','touchstart','touchend','pointercancel','touchcancel','click','contextmenu']){
   addEventListener(event,e=>{
    const p=e.changedTouches?.[0]||e,x=p.clientX,y=p.clientY
    const q=e.target.closest?.('button')?.dataset.action
    log(event,{trusted:e.isTrusted,target:q,hit:document.elementFromPoint(x,y)?.closest?.('button')?.dataset.action,
               type:e.pointerType,age:performance.now()-e.timeStamp,xy:[x,y],detail:e.detail})
   },{passive:true,capture:true})
 }
 window.revealWatch=()=>{
  window.observer?.disconnect()
  window.observer=new MutationObserver(records=>{for(const entry of records)log('hidden',{old:entry.oldValue})})
  observer.observe(document.querySelector('#answer'),{attributeFilter:['hidden'],attributeOldValue:true})
 }
})()"""
def run(pc,kind,args):
    b=pc.firefox.launch() if kind=='firefox' else launch(pc,False)
    raw=args.input.read_bytes()
    origin='https://reveal.invalid/' if kind!='firefox' else args.input.resolve().as_uri()
    info=dict(file=hashlib.sha256(raw).hexdigest(),script=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              engine=kind,version=b.version,size=[1366,768],cycles=[],errors=[],complete=False)
    t=page(b,*info['size'])
    t.set_default_timeout(20000)
    t.context.set_offline(True)
    t.add_init_script(observe)
    t.on('pageerror',lambda e:info['errors'].append(str(e)[:165]))
    def block(r):
        if kind!='firefox' and r.request.url==origin:return r.fulfill(body=raw,content_type='text/html;charset=utf-8')
        info['errors'].append(r.request.url[:150]);r.abort()
    t.context.route('http**://**/*',block)
    out=args.out/kind;out.mkdir(exist_ok=True,parents=True)
    def save():(out/'checks.json').write_text(json.dumps(info,ensure_ascii=False,indent=1)+'\n')
    failed=[]
    try:
        for i in range(args.rounds):
            if i==0:
                t.goto(origin+'#p4',wait_until='domcontentloaded',timeout=45000)
            else:
                t.locator('[data-action=prev]').last.tap()
                t.wait_for_function("()=>document.querySelector('#counter').innerText.startsWith('03')")
                t.locator('[data-action=next]').last.tap()
            t.wait_for_function("()=>document.querySelector('#counter')?.innerText.startsWith('04')&&document.querySelector('#answer')?.hidden")
            t.wait_for_timeout([290,600,950,145][i%4])
            t.evaluate('revealWatch()')
            for expected in (True,False):
                before=t.evaluate('()=>({i:taps.length,t:performance.now()})')
                t.locator('[data-action=show]').last.tap()
                immediate=t.locator('#answer').is_visible()
                t.evaluate("()=>taps.push({kind:'immediate',t:performance.now(),hidden:document.querySelector('#answer').hidden})")
                t.wait_for_timeout(530)
                if t.locator('#answer').is_visible()!=expected:t.wait_for_timeout(1900)
                state=t.evaluate("""i=>({after:performance.now(),visible:!document.querySelector('#answer').hidden,
                    caption:document.querySelector('[data-action=show]').innerText,events:taps.slice(i)})""",before['i'])
                q=dict(round=i+1,show=expected,immediateVisible=immediate,**state)
                info['cycles'].append(q)
                got=[e for e in q['events'] if e['kind']=='hidden']
                down=[e for e in q['events'] if e['kind']=='pointerdown']
                up=[e for e in q['events'] if e['kind']=='pointerup']
                q['upToChangeMs']=got[0]['t']-up[0]['t'] if up and got else None
                q['ok']=bool(len(got)==1 and len(down)==len(up)==1 and down[0]['trusted'] and up[0]['trusted']
                    and state['visible']==expected and state['caption']==('收起答案' if expected else '看答案'))
                if i==0 or not q['ok'] or immediate!=expected:
                    f=out/('%02d'%i+('-show' if expected else '-hide')+'.png')
                    t.screenshot(path=f)
                    q['shot']=[f.name,hashlib.sha256(f.read_bytes()).hexdigest()]
                save()
                if not q['ok']:
                    failed.append(i)
                    break
            print(kind,i+1,len(info['cycles']),len(failed),flush=True)
        info['complete']=True
    finally:
        save();b.close()
    print(kind,'events',len(info['cycles']),'immediate mismatch',sum(v['show']!=v['immediateVisible']for v in info['cycles']),'failed',len(failed))
    return not failed and not info['errors']
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path,default=Path('output/Polarity-Live.html'))
    ap.add_argument('--rounds',type=int,default=12)
    ap.add_argument('--engines',nargs='+',choices=['firefox','chromium'],default=['firefox','chromium'])
    ap.add_argument('--out',type=Path,default=Path('work/reveal'))
    args=ap.parse_args()
    with sync_playwright()as pc:
        checks=[run(pc,k,args) for k in args.engines]
        if not all(checks):raise SystemExit(1)
