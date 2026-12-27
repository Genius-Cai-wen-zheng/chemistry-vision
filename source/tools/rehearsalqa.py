"""Teacher rehearsal tester. Simulated touch in a Chromium context, no field claims."""
from pathlib import Path
import json, time, os
from screens import sync_playwright,launch,page,url
out=Path('work/rehearsal-qa');out.mkdir(parents=True,exist_ok=True)
def check(b,w,h,n):
 p=page(b,w,h); errors=[];requests=[]
 p.on("pageerror",lambda e:errors.append(str(e)))
 p.on("requestfailed",lambda req:errors.append(req.url))
 p.on("request",lambda req:requests.append(req.url))
 p.set_default_timeout(15000)
 t0=time.perf_counter()
 p.goto(url+'#lab/mol/H2O')
 p.wait_for_function('document.querySelector(".viewport canvas")?.width>100')
 t1=time.perf_counter()
 p.wait_for_function('document.querySelector(".tile.current canvas")?.dataset.ready==="1"')
 def readnow():
  return p.evaluate('Array.from(document.querySelectorAll(".tile canvas")).filter(i=>i.dataset.ready).length')
 cold=readnow()
 assert 1<=cold<80,cold
 p.locator('.thumbScroll').evaluate('e=>e.scrollLeft=e.scrollWidth')
 p.wait_for_function('Array.from(document.querySelectorAll(".tile canvas")).at(-1)?.dataset.ready==="1"')
 def act(name):
  return p.locator('[data-act="'+name+'"]:visible').first
 def tap(name):
  act(name).tap()
 def save(tag):
  with p.expect_download() as pending:tap('rhExport')
  path=out/(str(w)+'-'+tag+'.json')
  pending.value.save_as(path)
  return json.loads(path.read_bytes())
 def shot(tag):
  p.screenshot(path=str(out/(str(w)+'-'+tag+'.png')))
 tap('lib')
 p.wait_for_function('document.querySelector(".libgrid canvas")?.dataset.ready==="1"')
 p.locator('#modelSearch').fill('苯')
 p.wait_for_function('document.querySelector(".libgrid canvas")?.dataset.ready==="1"')
 tap('close')
 tap('help');tap('go:rehearsal')
 p.locator('.rhFields').wait_for()
 init=save('blank')
 assert init['conclusion']=='待实机验证' and not init['hardwareConfirmed'] and init['sampleCount']==0
 assert len(init['cases'])==8 and all(row['conclusion']=='待实机验证' for row in init['cases'])
 shot('form')
 p.locator('input[data-key=model]').fill('模拟浏览器，仅测试导出流程')
 tap('rhGo:2')
 p.locator('#rhActual').fill('这是浏览器模拟')
 p.locator('#rhProof').fill('模拟记录，不是真机证据')
 tap('rhResult:1')
 assert save('incomplete')['cases'][1]['conclusion']=='待实机验证'
 tap('rhResult:2')
 assert save('negative')['conclusion']=='失败'
 tap('rhResult:0')
 tap('rhStart')
 p.locator('.viewport canvas').first.wait_for()
 for i in range(n):
  p.wait_for_function('document.querySelector(".viewport canvas")?.width>100')
  tap('mv:plus');tap('mv:reset')
  tap('go:rehearsal');tap('rhGo:6')
  motion=i%2==0
  tap('rhScene:3' if motion else 'rhScene:4')
  trigger='trajPlay' if motion else 'mixPlay'
  reset='trajReset' if motion else 'mixReset'
  tap(trigger);p.wait_for_timeout(280);tap(trigger)
  tap(trigger);tap(reset)
  tap('go:rehearsal')
  tap('rhScene:1' if i%2==0 else 'rhScene:0')
  p.wait_for_function('n=>document.querySelector(".brand div").innerText.includes(n+"/20")',arg=i+1)
 if n>=20:shot('counter')
 tap('go:rehearsal')
 snap=save('simulated')
 shot('simulated')
 assert snap['switchCount']==n and snap['sampleCount']>0 and snap['touchCount']>0 and not snap['hardwareConfirmed']
 assert snap['frameP95Ms']>0 and snap['touchToFrameMs']>=0
 assert snap['conclusion']=='待实机验证' and snap['cases'][1]['actual']=='这是浏览器模拟'
 assert snap['model']=='模拟浏览器，仅测试导出流程'
 assert snap['renderWarnings']==[],snap['renderWarnings']
 assert len(snap['observedScenes'])==1+n*2,snap['observedScenes']
 tap('rhGo:8');tap('rhScene:6')
 p.locator('#notify.show').wait_for()
 assert '没有找到该模型编号' in p.locator('#notify').inner_text()
 tap('go:rehearsal')
 tap('rhStop');tap('rhConfirm')
 assert save('cleared')['started']==None
 assert not errors and all(x.startswith((url,'blob:','data:')) for x in requests),(errors,requests[:6])
 print(w,h,'first canvas',round(1000*(t1-t0)),'ms, previews',cold,'switches',n,'rAF',snap['sampleCount'],'touch',snap['touchCount'],'warnings',len(snap['renderWarnings']),snap['build'],flush=True)
 p.close()
with sync_playwright() as pc:
 b=launch(pc,os.getenv('WEBGL')=='1')
 for w,h,n in [(1024,600,2),(1366,768,20),(1920,1080,2)]:
  check(b,w,h,n)
 b.close()
