"""End-to-end graph, lesson and deck checks, via the actual DOM & storage."""
from screens import *
import math,json,os,re
lib=json.loads(Path('dist/data/library.json').read_text())
out=Path('work/checkgraph');out.mkdir(exist_ok=True)
errors=[];count={};results=[]
decks={}
def expected(t,x):
 if not t:errors.append(x)
def add(k,n=1):count[k]=count.get(k,0)+n
with sync_playwright() as p:
 b=launch(p,False)
 pg=page(b,1366,768)
 pg.set_default_timeout(4500);pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.on('console',lambda m: errors.append(m.text[:120]) if m.type=='error' else None)
 def goto(to,key):
  pg.goto(url+'#'+to)
  pg.wait_for_selector(key)
  pg.evaluate('()=>new Promise(r=>requestAnimationFrame(r))')
 def hit(act):
  pg.locator('[data-act="'+act+'"]').first.tap()
 def testDeck(key,v):
  pg.wait_for_selector('#deckTitle')
  d=pg.evaluate('JSON.parse(localStorage.getItem("chem1:deck"))')
  expected(len(d['slides'])>=6,key)
  expected(any(s.get('visual') for s in d['slides']),(key,'no visual'))
  expected(d['slides'][-1]['kind']=='board',key)
  if v:expected(v==[s['visual']for s in d['slides'] if s.get('visual')],(key,'media'))
  else:expected(len([s for s in d['slides'] if s.get('evidence')])==3,(key,'quotes'))
  expected(d['title']==pg.locator('#deckTitle').input_value(),key)
  decks[key]=d;add('decks');add('slides',len(d['slides']))
 for w,h in [(1024,600),(1280,720),(1366,768),(1920,1080)]:
  pg.set_viewport_size({'width':w,'height':h})
  goto('graph/atlas/422','.atNode')
  e=pg.evaluate("""()=>{let issues=[],hits=[];
   const pick=k=>document.querySelector('[data-act="'+k+'"]'),all=s=>[...document.querySelectorAll(s)]
   for(let j=0;j<15;j++){
    pick('atPick:'+j).click()
    if(all('.atLabel').length!==15||all('.atNode.chosen').length!==1)issues.push(j)
    for(let b of all('.atLabel,.atQty,.atLesson,#atlasTabs button,.gHead button')){
     let box=b.getBoundingClientRect()
     if(b.scrollWidth>b.clientWidth+2||b.scrollHeight>b.clientHeight+2||box.height<42)issues.push([j,b.textContent,b.clientWidth,b.scrollWidth,b.scrollHeight,b.clientHeight])
    }
    let ids=all('.atQty').map(b=>b.dataset.act)
    for(let k of ids){
     pick(k).click()
     let n=all('.edgePair').length;hits.push(n)
     if(n!==Number(pick(k).textContent))issues.push(['links',j,k])
    }
    pick('atTab:threads').click()
    if(!all('.pathEntry').length)issues.push([j,'no paths'])
    pick('atlasMode:other').click()
    pick('atlasMode:all').click()
   }
   if(document.querySelector('#app').scrollWidth>innerWidth)issues.push('horizontal overflow')
   return [issues,hits]}""")
  expected(not e[0],(w,e[0][:4]));add('chapters',15);add('linked pairs',len(e[1]))
  if w==1024:shoot(pg,'checkgraph/tablet',100)
  hit('atlasBack');pg.wait_for_selector('#graphQuery')
  hit('relMode:topics');pg.wait_for_selector('.graphTopics button')
  expected(not pg.evaluate("()=>['#graphForm','#relTabs','.gHead','.graphTop'].some(s=>{let e=document.querySelector(s);return e.scrollWidth>e.clientWidth+3})"),(w,'head'))
  if w==1366:shoot(pg,'checkgraph/theme',100)
 pg.set_viewport_size({'width':1366,'height':768})
 goto('graph/atlas/422','.atNode')
 hit('allThreads');shoot(pg,'checkgraph/all',120)
 for i,t in enumerate(lib['threads']):
  if i:
   goto('graph/atlas/422','.atNode');hit('allThreads')
  hit('thread:'+str(i))
  if i==3:shoot(pg,'checkgraph/selected',120)
  expected(pg.locator('.threadCard').count()==len(t['ids']),(i,'thread'))
  hit('makeThread:'+str(i));testDeck('thread'+str(i+1),t['visuals'])
 print('routes OK',count,errors[:3],flush=True)
 for j,l in enumerate(lib['lessons']):
  id=l['id']
  goto('graph/'+id,'.graphCenter')
  hit('relMode:topics')
  seen=pg.evaluate("""()=>{let all=s=>[...document.querySelectorAll(s)],out=[]
   for(let topic of all('.graphTopics button')){
    topic.click()
    let h=document.querySelector('.modalHead h2')?.textContent
    let media=all('.themeModal button[data-act^="themeUse:"]').length
    out.push([h,media,document.querySelector('.themeModal button.ref')?.dataset.act])
    document.querySelector('#modal .modalHead button').click()
   } return out
  }""")
  for item,topic in zip(seen,l['topics']):
   expected(item[0]==topic['text'] and item[1]==len(topic.get('visuals',[])),(id,item))
   src=re.search(r'B(\d)-P(\d+)',topic['source'])
   expected(item[2]==f'page:{int(src[1])-1}:{src[2]}',(id,item[2],topic['source']))
  add('topics',len(seen))
  expected(len(seen)==len(l['topics']),(id,len(seen)))
  hit('go:prep:'+id)
  hit('cardDeck:'+id)
  testDeck(id,None)
  if j%15==0:print(j,count,errors[:2],flush=True)
 (out/'decks.json').write_text(json.dumps(decks,ensure_ascii=False))
 # The continuous animation must use the same volume on the slider, the
 # numeric display and the chemistry calculation.
 goto('demos/ph','#pHAmount')
 for kind,eq in [('book',23.5),('standard',25)]:
  hit('phPreset:'+kind);hit('phEq');hit('phStep:-0.01')
  rows=pg.evaluate("""()=>new Promise(resolve=>{
   let states=[]
   const play=document.querySelector('[data-act="phPlay"]');play.click()
   const tick=()=>{
    const [v,ph,state]=[...document.querySelectorAll('.readouts b')].map(k=>k.textContent)
    states.push([parseFloat(v),+ph,state,+document.querySelector('#pHAmount').value])
    if(states.length>=68)return resolve(states)
    requestAnimationFrame(tick)
   };requestAnimationFrame(tick)
  })""")
  for v,ph,state,slider in rows:
   d=.1*(eq-v)/(25+v);c=(d+math.hypot(d,2e-7))/2 if d>=0 else 2e-14/(math.hypot(d,2e-7)-d)
   expected(v==slider and abs(ph+math.log10(c))<.00501 and state==('恰好中和' if v==eq else 'NaOH' if v>eq else '盐酸'),[v,ph,state,slider])
  expected(any(v==eq for v,*_ in rows) and any(v>eq for v,*_ in rows),(kind,rows[0],rows[-1]))
  add('titrationFrames',len(rows))
 b.close()
 (out/'summary.json').write_text(json.dumps(dict(counts=count,errors=errors),ensure_ascii=False,indent=2))
 print(count,errors[:10]);assert not errors,errors[:10]

