"""Re-read offline index IDs, citation records, controls, touch flows, and responsive layouts."""
from tools.screens import launch,page,sync_playwright
from playwright.sync_api import expect
from pathlib import Path
import json,sys,hashlib
root=Path('work/coverage').resolve()
proof=Path('work/coverage-qa');proof.mkdir(parents=True,exist_ok=True)
index=root/'index.html'
summary=json.loads((root/'summary.json').read_bytes())
html=index.read_text()
assert hashlib.sha256(index.read_bytes()).hexdigest()==summary['files']['index.html']
issues=[];runs=[]
layout="""()=>{
 const controls=[...document.querySelectorAll("button,input,select")].filter(x=>x.offsetWidth)
 const small=controls.filter(x=>Math.min(x.getBoundingClientRect().width,x.getBoundingClientRect().height)<43.9).map(x=>x.id||x.innerText.slice(0,20))
 const clip=[...document.querySelectorAll("body,main,#hits,#info,header,section,article,.filters,button,.tabs,footer")].filter(x=>x.offsetWidth&&x.scrollWidth>x.clientWidth+3).map(x=>x.id||x.className||x.nodeName)
 const columns=innerWidth<=840||document.querySelector('main').offsetHeight>=220
 const vertical=innerWidth<=840||document.documentElement.scrollHeight<=innerHeight+2
 return {small,clip,columns,vertical}
}"""
with sync_playwright()as pc:
 for firefox in [False,True]:
  engine='firefox'if firefox else 'chromium'
  b=pc.firefox.launch()if firefox else launch(pc,False)
  t=page(b,1366,768)
  t.set_default_timeout(30000)
  t.on('pageerror',lambda e:issues.append(str(e)))
  t.on('request',lambda r:issues.append(r.url) if r.url.startswith('http')else None)
  t.context.set_offline(True)
  if firefox:t.goto(index.as_uri())
  else:t.set_content(html)
  assert not issues,issues[:3]
  t.wait_for_selector('.line[aria-current=true]')
  def choose(k):t.locator('[data-type="'+k+'"]').tap()
  def query(q,first):
   t.fill('#query',q)
   t.wait_for_function('v=>selected?.key===v',arg=first)
  def hit(key):t.locator('#'+key).tap()
  def snap(name,w=1366,h=768):
   t.set_viewport_size(dict(width=w,height=h))
   t.wait_for_timeout(140)
   data=t.evaluate(layout)
   runs.append(dict(browser=engine,version=b.version,name=name,size=[w,h],layout=data))
   if data['small']or data['clip']or not (data['vertical']and data['columns']):issues.append(runs[-1])
   if not firefox or name=='molecule':t.screenshot(path=str(proof/(engine+'-'+name+'.png')),full_page=False)
  snap('main')
  counts=t.evaluate("""()=>{
    const bad=[]
    for(const [k,rows] of Object.entries(every))for(const x of rows){
      const body=citationRecord(x)
      if(!body.includes(x.p.id)||body.includes('undefined')||body.includes('\\\\n')||!body.includes('\\n'))bad.push(x.key)
      if(k==='topics'&&!x.r.visuals.every(v=>body.includes(v)))bad.push(x.key+' assets')
      if(k==='assets')for(const [i,step]of (db.states[x.key]||[]).entries()){
        const msg=citationRecord(x,i+1)
        if(!msg.includes(step[0])||!msg.includes(step[1]))bad.push(x.key+' steps')
      }
    }
    return [bad.slice(0,12),Object.fromEntries(Object.entries(byKey).map(([k,v])=>[k,v.size]))]
  }""")
  print(engine,counts,flush=True)
  assert not counts[0]and counts[1]==dict(topics=753,figures=4874,pages=778,assets=1369)
  hit('next');assert t.inner_text('#index').startswith('2 /')
  hit('prev')
  t.select_option('#book','4');t.select_option('#lesson','422')
  assert t.evaluate('results.every(x=>x.l.id==="422")')
  t.locator('#info button[data-ref]').first.tap()
  assert t.evaluate("tab==='assets'")
  hit('back')
  assert t.locator('#lesson').input_value()=='422'
  hit('clear');choose('assets')
  t.select_option('#lesson','review');assert t.inner_text('#count')=='51 项'
  hit('clear')
  query('C₆H₆','lab/mol/C6H6')
  assert '三维 GLB' in t.inner_text('#info')
  snap('molecule')
  hit('sourceInfo');v=t.locator('#citations').input_value()
  assert t.locator('#citations').get_attribute('readonly') is not None and 'Kimi' not in v and not t.locator('#prompt').count()
  assert 'lab/mol/C6H6' in v and '\n' in v and '\\n' not in v
  hit('copy')
  expect(t.locator('#status')).not_to_be_empty()
  hit('close')
  query('explore/x3-no2','explore/x3-no2')
  t.locator('[data-step="2"]').tap()
  assert '第 2 步' in t.locator('#citations').input_value()
  hit('close')
  hit('clear');choose('figures');query('B4-P57#1','B4-P57#1')
  assert '分子极性实验'in t.inner_text('#info')
  t.locator('#info button[data-ref]').first.tap()
  assert t.evaluate('selected.key')=='B4-P57'
  snap('reader',1024,600)
  additional=t.locator('button[data-more]').last
  count=t.locator('button[data-later]').count();assert count>60
  additional.tap();assert t.locator('button[data-later]').count()==count-12
  t.locator('#info').evaluate('el=>el.scrollTop=0')
  if not firefox:
   for w,h in [(3840,2160),(1440,900),(1280,720),(1024,768),(820,1024),(480,820),(360,730)]:
    snap(str(w),w,h)
  hit('help');assert '2,359' in t.inner_text('#content')
  hit('close');b.close()
(proof/'result.json').write_text(json.dumps(dict(summary=summary,runs=runs,issues=issues),ensure_ascii=False,indent=1))
print(len(runs),'layouts',len(issues),'issues')
assert not issues,issues[:3]
