"""Exercise classroom routes at large CSS resolutions without zooming the OS.
Check real clickable rectangles and clip regions, including deeply nested controls.
This deliberately does not infer a physical device or whether a pupil can read the screen.
"""
from tools.screens import *
import json
from collections import Counter
out=Path('work/large-bounds');out.mkdir(exist_ok=True)
records=json.loads(Path('dist/data/library.json').read_bytes())['assets']
brief=['lab/mol/C60','lab/mol/CH4','lab/mol/H2O/NH3','lab/mol/CH4/NH3','lab/mol/C6H6','lab/mol/C2H2',
 'lab/mol/halothaneR','lab/solid/NaCl','lab/cloud/2p_z','demos/motion','demos/ph','demos/organic/55',
 'demos/organic/56','demos/balance','demos/cell','demos/ions','explore/x4-pairs','explore/x4-xyz',
 'explore/x3-no2','explore/x5-ring','explore/x1-origins','explore/x3-mission','explore/x4-centers',
 'explore/x4-flow','explore/x4-vectors','graph','table','board','prep/422','rehearsal','personal']
full='--all'in sys.argv
sweep='--steps'in sys.argv
valid={a['id'] for a in records}
selected=[r['id']for r in records if r.get('stepCount')]if sweep else sorted(valid) if full else brief
ids=[a for a in selected if a in valid or a.split('/')[0]not in ['lab','demos','explore']]
if sweep or full:ids+=[a for a in brief if a not in valid and a.split('/')[0]not in ['lab','demos','explore']]
watch="""() => {
 const root=document.querySelector('main'),issues=[],small=[]
 let total=0
 const cs=e=>getComputedStyle(e)
 const ignored=e=>e.closest('[hidden], .thumbScroll, .routeList, .bookNav, .eqList, .scroll, .scrollable, .visually-hidden')!==null
 const buttons=document.querySelectorAll('header button,main button,main a.btn,main select')
 for(const b of buttons) {
  const rect=b.getBoundingClientRect()
  if(!b.getClientRects().length||!rect.width||!rect.height||cs(b).visibility==='hidden'||b.disabled)continue
  const key=(b.dataset.act||b.id||b.textContent).trim().slice(0,58)
  const info=[key,Math.floor(rect.width+.01),Math.floor(rect.height+.01)]
  if(Math.min(rect.width,rect.height)<43.96 && !ignored(b))small.push(info)
  total++
  if(b.scrollWidth-b.clientWidth>3&&cs(b).overflowX!=='auto'&&b.innerText.trim()&&!b.matches('select,.el,.elGrid button')&&!b.closest('.routeList'))issues.push(['textOverflow',...info,b.scrollWidth])
  if(ignored(b))continue
  let clipped=null,p=b.parentElement
  while(p&&p!==document.body) {
   const a=cs(p),box=p.getBoundingClientRect()
   if(a.overflowX==='auto'||a.overflowY==='auto'||a.overflowX==='scroll'||a.overflowY==='scroll')break
   if((a.overflowX==='hidden'&&(rect.left<box.left-3||rect.right>box.right+3))||
      (a.overflowY==='hidden'&&(rect.top<box.top-3||rect.bottom>box.bottom+3))){
       clipped=p.className;break
   }
   p=p.parentElement
  }
  if(clipped)issues.push(['clip',...info,clipped])
 }
 if(root.scrollWidth-root.clientWidth>5)issues.push(['main X',root.scrollWidth-root.clientWidth])
 if(root.scrollHeight-root.clientHeight>5)issues.push(['main Y',root.scrollHeight-root.clientHeight])
 for(const el of document.querySelectorAll('.x45-body,.rx3-grid,.xb-deck,.dGrid,.exBody,.x45-main,.rx3-stage,.screenArea,.tools,.dFoot,.demoDisplay,.orgStage,.mapScroll,.relationMap,.graphSplit,.labGrid,.stage,.dTitle,.dFoot,.exTop')){
  if(el.clientWidth&&el.scrollWidth-el.clientWidth>5)issues.push(['pane X',el.className,el.scrollWidth-el.clientWidth])
  if(el.clientHeight&&el.scrollHeight-el.clientHeight>5&&!el.matches('.screenArea,.stage,.mapScroll'))issues.push(['pane Y',el.className,el.scrollHeight-el.clientHeight])
 }
 return {total,issues,small,id:root.dataset.visual||''}
}"""
def check(w,h):
  rows=[];errors=[]
  t=page(browser,w,h);t.set_default_timeout(16000)
  t.on('pageerror',lambda e:errors.append([active,str(e)[:150]]))
  try:
   for n,active in enumerate(ids):
    if n and n%90==0:t.goto('about:blank')
    t.goto(url+'#'+active)
    t.wait_for_function("""id=>document.querySelector('main')?.children.length>0&&decodeURIComponent(location.hash)==='#'+id&&
     (id.startsWith('explore/')||id.startsWith('lab/')?document.querySelector('main').dataset.visual===id:true)""",arg=active)
    t.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
    c=t.evaluate(watch)
    if c['total']<3:errors.append([active,'empty screen'])
    rows.append({'route':active,**c})
    if n%35==0 or n==len(ids)-1:
     print(w,n+1,len(ids),'reported',sum(bool(x['issues'])for x in rows),len(errors),flush=True)
     key='full'if full else 'steps'if sweep else 'guide'
     (out/f'{key}-{w}x{h}.json').write_text(json.dumps(dict(width=w,height=h,version=browser.version,errors=errors,rows=rows),ensure_ascii=False,indent=1))
  finally:t.context.close()
  primary=Counter((x[0],x[1])for r in rows for x in r['issues'])
  print(w,'top',primary.most_common(7),'small',Counter(k for r in rows for k,*_ in r['small']).most_common(6),flush=True)
  return len(errors)+sum(bool(x['issues'])for x in rows)
with sync_playwright()as api:
 browser=launch(api,False)
 runs=[(3840,2160)] if sweep or full else [(3840,2160),(2560,1440),(2000,1120),(2560,1200)]
 total=sum(check(w,h) for w,h in runs)
 browser.close()
 if total:raise SystemExit(1)
