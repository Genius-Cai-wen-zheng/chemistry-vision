"""Exercise the real self-contained scene straight out of MCP.
HTML, frame messaging, fullscreen and pointer controls run in a browser.
No network or installed Kimi account is used. Simulated touch only.
"""
import hashlib,asyncio,sys,json,tempfile,base64,os
from pathlib import Path
from tools.session import chem
from tools.screens import page,launch,sync_playwright
from tools.personalqa import prepare
out=Path('work/inline');out.mkdir(exist_ok=True)
ids=['lab/mol/CH4','lab/mol/H2O/CO2','lab/mol/H2O/NH3','lab/mol/C6H6','lab/solid/ice-Ih','lab/solid/graphite','lab/solid/NaCl','lab/cloud/2p_x','lab/mol/C60']
async def export(path):
 prepare(path)
 async with chem(path)as tool:
  folder=Path((await tool('export_materials',title='课堂嵌入复验',visuals=ids,visualFormats=['html']))['folder'])
  return {a['id']:folder/a['files']['html']for a in json.loads((folder/'materials.json').read_bytes())['materials']}
def state(f):
 f.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
 return f.evaluate('''()=>{
 const elements=s=>[...document.querySelectorAll(s)]
 let issue=[]
 for(let b of elements('#app button')){
  let r=b.getBoundingClientRect()
  if(r.height<43.99||r.width<43.99||r.x<-.1||r.y<-.1||r.right>innerWidth+.1||r.bottom>innerHeight+.1
   ||!b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)))issue.push([b.title,r.x,r.y,r.width,r.height])
 }
 const views=elements('.viewport').map(e=>{
  const c=e.querySelector('canvas'),r=e.getBoundingClientRect()
  const t=document.createElement('canvas');t.width=160;t.height=148
  const ctx=t.getContext('2d');ctx.drawImage(c,0,0,t.width,t.height)
  const a=ctx.getImageData(0,0,t.width,t.height).data;let filled=0,clip=0,k=123
  for(let i=3;i<a.length;i+=4)if(a[i]>4){
    filled++
    let p=(i-3)/4
    k=(Math.imul(k,65599)+Math.imul(p,703)+a[i]+13*a[i-2])|0
    if(p<160||p>=160*147||p%160===0||p%160===159)clip++
  }
  return {width:r.width,height:r.height,pipeline:e.dataset.pipeline,engine:e.dataset.engine,projection:e.dataset.projection,filled,clip,k}
 })
 const app=document.querySelector('main')
 return {issue,views,id:app.dataset.visual,width:innerWidth,height:innerHeight,overflow:app.scrollHeight-app.clientHeight}
}''')
def inspect(b,files,config):
 # Test with raw file: in Firefox. Managed Chromium forbids file: through
 # policy, so feed the identical bytes into an inert test document.
 chrome=config!='file'
 errors=[];requests=[];results=[]
 t=page(b,1366,768,force_webgl=config=='gpu')
 t.set_default_timeout(30000)
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.on('request',lambda r:requests.append(r.url.split(':')[0]))
 t.context.set_offline(True)
 for i,id in enumerate(ids):
  w,h=[(648,460),(320,300),(672,445),(480,384),(620,460),(800,500),(960,540),(440,360),(1366,768)][i]
  t.set_viewport_size(dict(width=w,height=h))
  flags=['theme=dark','labels=1','pairs=1','style=space','labels=1','theme=dark','','','style=stick'][i]
  file=files[id];url=file.as_uri()+'#model?'+flags
  if chrome:
   # Normal-origin HTTP(S) harness with every network response intercepted locally.
   origin='http://127.0.0.1:34567/'+str(i)+'.html'
   t.route(origin,lambda r:r.fulfill(path=str(file),content_type='text/html;charset=utf-8'))
   t.goto(origin+'#model?'+flags)
  else:t.goto(url)
  t.wait_for_selector('.inlineTools')
  first=state(t)
  assert first['id']==id and not first['issue'] and first['overflow']<=1,(id,first)
  assert len(first['views'])==1+(id.count('/')==3)
  assert all((config!='gpu'or r['engine']=='WebGL')and r['filled']>45 and r['clip']<=9 and r['height']>105 for r in first['views']),(id,config,first)
  t.screenshot(path=out/(config+str(i)+'.png'))
  def press(act):t.locator('button[data-act="'+act+'"]').first.tap()
  def keys():return [r['k']for r in state(t)['views']]
  old=[r['k']for r in first['views']]
  press('mini:left')
  turned=keys()
  assert all(x!=y for x,y in zip(old,turned)),(id,'rotate',old,turned)
  press('mini:in')
  assert all(x!=y for x,y in zip(turned,keys())),(id,'zoom')
  press('mini:reset')
  assert old==keys(),(id,'reset')
  if i in (0,2):
   press('mini:toggle')
   t.wait_for_timeout(320)
   press('mini:toggle')
   steady=keys()
   assert steady!=old and keys()==steady
   press('visualGuide')
   assert t.locator('#modal').is_visible()
   press('close')
   t.set_viewport_size(dict(width=1366,height=768))
   press('expandModel')
   t.wait_for_selector('#scene0')
   t.wait_for_selector('[data-act=collapseModel]')
   assert t.locator('#app').get_attribute('data-visual')==id
   press('collapseModel')
   t.wait_for_selector('.inlineTools')
   t.wait_for_function('()=>!document.fullscreenElement')
  results.append(dict(**first,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),turned=turned))
  print(config,id,w,h,[(v['engine'],v['filled'],v['clip'])for v in first['views']],flush=True)
 t.close()
 assert sum(x=='http' for x in requests)==(len(ids) if chrome else 0),requests
 assert not errors and set(requests)<=set(['http','file','data','blob']),(errors,requests)
 return dict(browser=b.version,configuration=config,errors=errors,requests=requests,results=results)
def embed(b,file,mode):
 t=page(b,1280,720);fail=[];requests=[]
 t.context.set_offline(True)
 t.on('request',lambda r:requests.append(r.url.split(':')[0]))
 t.on('pageerror',lambda e:fail.append(str(e)))
 t.set_content('''<!doctype html><iframe title="模型" allowfullscreen sandbox="allow-scripts" width=660 height=440></iframe>
 <script>window.events=[]
 const scene=document.querySelector("iframe")
 window.onmessage=e=>{
  if(e.source===scene.contentWindow&&e.data?.type==='chemistry-vision/v1'){
   events.push(e.data.event);window.info=e.data
  }
 }
 function cmd(command){scene.contentWindow.postMessage({type:'chemistry-vision/v1',...command},'*')}</script>''')
 t.evaluate('''([raw,mode])=>{
 if(mode==='blob'){
   const u=URL.createObjectURL(new Blob([raw],{type:'text/html;charset=utf-8'}))
   scene.src=u+'#model?labels=1'
   scene.onload=()=>URL.revokeObjectURL(u)
 }else{
   scene.onload=()=>cmd({action:'model',options:{labels:true}})
   scene.srcdoc=raw
 }
 }''',[file.read_text(),mode])
 t.wait_for_function('events.includes("model")')
 f=t.frames[-1];f.wait_for_selector('.inlineDouble')
 start=state(f)
 def press(cmd,act='modelControl'):
  t.evaluate('([action,command])=>cmd({action,command})',[act,cmd])
  t.wait_for_timeout(160)
  return [v['k']for v in state(f)['views']]
 orig=[v['k']for v in start['views']]
 assert press('right')!=orig
 assert press('','reset')==orig
 assert press('bad')==orig
 assert press('left','foreign')==orig
 press('left');current=press('in')
 assert current!=orig
 t.evaluate("cmd({action:'capturePose'})")
 t.wait_for_function("window.info?.event==='pose'")
 stored=t.evaluate("info")
 pose=stored['pose']
 assert all(b['width']>60 and b['height']>60 for b in stored['boxes'])
 assert pose['id']==ids[1]and len(pose['views'])==2
 assert press('','reset')==orig
 t.evaluate("pose=>cmd({action:'restorePose',pose})",pose)
 t.wait_for_function("info.event==='poseRestored'")
 assert press('pause')==current
 t.evaluate("cmd({action:'modelBounds'})")
 t.wait_for_function("info.event==='modelBounds'")
 assert t.evaluate('info.boxes')==stored['boxes']
 assert press('','reset')==orig
 for mutant in ["p.id='lab/mol/CH4'","p.mode='other'","p.views.pop()","delete p.views[1]","p.views[1].zoom=0","p.views[1].zoom=Infinity","p.views[1].q[3]=NaN","p.views[1].q[2]=2","p.views[1].q=[0,0,0,0]","p.views[1].q=[1,1,1,1]","p.views[1].q=[1,0,0,0,0]","p.views[1].q=[1,0,0,'0']"]:
  t.evaluate("p=>{info=null;"+mutant+";cmd({action:'restorePose',pose:p})}",pose)
  t.wait_for_function("info?.event==='invalidPose'")
  assert [v['k']for v in state(f)['views']]==orig,mutant
 assert not fail and set(requests)<={'blob','file','data'},(fail,requests)
 t.close()
 return dict(mode=mode,requests=requests,errors=fail,ok=True,camera=pose,invalidPoses=12)
if __name__=='__main__':
 reports=[]
 with tempfile.TemporaryDirectory(dir=out.resolve())as tmp:
  bundle=asyncio.run(export(Path(tmp)))
  with sync_playwright()as p:
   for config in ['cpu','gpu','file']:
    if len(sys.argv)>1 and config not in sys.argv[1:]:continue
    b=p.firefox.launch()if config=='file'else launch(p,config=='gpu')
    qa=inspect(b,bundle,config)
    qa['embed']=[embed(b,bundle[ids[1]],k)for k in ['blob','srcdoc']]
    reports.append(qa);b.close()
    (out/(config+'.json')).write_text(json.dumps(qa,ensure_ascii=False,indent=1))
 print('OK',len(reports),'browser configurations',len(ids),'real exports')
