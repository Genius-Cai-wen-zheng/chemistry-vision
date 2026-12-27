"""Human-facing actions through Playwright. No product functions are called and no scene state is assigned."""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as xml
from playwright.sync_api import sync_playwright
from export import read,save,digest,sha,need,now
from collections import Counter
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
import sys,json,re,posixpath,math,traceback,platform
from importlib.metadata import version

REL='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
def deck_objects(path,by_hash):
 def attrs(z,n):return {x.get('Id'):x.get('Target')for x in xml.fromstring(z.read(n))}
 expected=[]
 with ZipFile(path) as z:
  slides=xml.fromstring(z.read('ppt/presentation.xml')).findall('.//{*}sldId')
  deck=attrs(z,'ppt/_rels/presentation.xml.rels')
  for i,x in enumerate(slides,1):
   s=posixpath.normpath(posixpath.join('ppt',deck[x.get(REL+'id')])).lstrip('/');folder,name=posixpath.split(s)
   links=attrs(z,folder+'/_rels/'+name+'.rels')
   for m in xml.fromstring(z.read(s)).findall('.//{*}model3d'):
    emb=m.get(REL+'embed');target=posixpath.normpath(posixpath.join(folder,links[emb])).lstrip('/');h=digest(z.read(target))
    expected.append(dict(number=i,slide=s,relation=emb,object=target,sha256=h,id=by_hash.get(h)))
 return len(slides),expected

@contextmanager
def address(f,local):
 if local:
  yield f.resolve().as_uri();return
 content=f.read_bytes()
 class Serve(BaseHTTPRequestHandler):
  def do_GET(self):
   if self.path=='/':
    self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8')
    self.send_header('Content-Length',str(len(content)));self.end_headers();self.wfile.write(content)
   else:self.send_response(204);self.end_headers()
  def log_message(self,*a):pass
 service=ThreadingHTTPServer(('127.0.0.1',0),Serve)
 job=Thread(target=service.serve_forever,daemon=True);job.start()
 try:yield 'http://127.0.0.1:'+str(service.server_port)+'/'
 finally:service.shutdown();service.server_close();job.join()

def local_text(x):
 return re.sub('(?:file:|https?://127[.]0[.]0[.]1|/w'+'orkspace/|/o'+'pt/codex/)[^\\s]*','本地文件或运行时',str(x))[:680]

class Trial:
 def __init__(self,p,cdp,root,expected,folder,env):
  self.p=p;self.cdp=cdp;self.root=root;self.expected=expected;self.folder=folder;self.env=env
  self.c=p.locator('.meshStage canvas');self.art=p.locator('#meshArt');self.q=p.locator('#modal[open]')
 def tick(self):
  self.p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))')
 def act(self,key):
  return (self.q if self.q.count()else self.p).locator('[data-act="'+key+'"]:visible').first
 def tap(self,key):
  el=self.act(key);el.scroll_into_view_if_needed();el.tap();self.tick()
 def shot(self,name):
  file=name+'.jpg';self.p.screenshot(path=self.folder/file,type='jpeg',quality=70);return file
 def record(self,id,steps,want,a,ok,level='P1',photo=False):
  item=dict(id=id,steps=steps,expected=want,actual=a,severity=level,conclusion='通过'if ok else '失败')
  if photo or not ok:item['image']=self.shot(id)
  if not ok:print('失败',self.folder.name,id,str(a)[:155],flush=True)
  self.env['cases'].append(item);save(self.folder/'actual.json',self.env)
 def state(self):
  self.c.wait_for(state='visible');self.tick()
  a=self.c.evaluate("""e=>{let c=e.getContext('2d'),n=0,s=0,x=0,y=0;const b=c.getImageData(0,0,e.width,e.height).data;
    for (let i=0;i<b.length;i+=16) {if(b[i+3]>0){n++;x+=i/4%e.width;y+=Math.floor(i/4/e.width)}
      s=Math.imul(s^b[i],16777619);s=Math.imul(s^b[i+1],16777619);s=Math.imul(s^b[i+2],16777619)}
    return {id:e.closest('#meshArt').dataset.id,pose:e.dataset.pose.split(' ').map(Number),zoom:Number(e.dataset.zoom),mesh:e.dataset.mesh,busy:e.dataset.busy,
     dimensions:[e.width,e.height],control:e.getAttribute('aria-label'),touch:getComputedStyle(e).touchAction,scale:document.querySelector('.meshScale').innerText,paintedSamples:n,pixelHash:s>>>0}}""")
  return a
 def controls(self):
  return self.q.evaluate("""d=>{
   let dialog=d.getBoundingClientRect(),s=d.querySelector('.meshStage canvas').getBoundingClientRect()
   let buttons=[...d.querySelectorAll('button[data-act],summary')].map(e=>{
    let r=e.getBoundingClientRect(),c=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)
    return {key:e.dataset.act||'summary',label:e.innerText||e.getAttribute('aria-label')||e.title,box:[r.x,r.y,r.width,r.height],hit:c===e||e.contains(c),inside:r.left>=dialog.left-.5&&r.right<=dialog.right+.5&&r.top>=dialog.top-.5&&r.bottom<=dialog.bottom+.5,overrun:e.scrollWidth-e.clientWidth}
   })
   return {dialog:[dialog.x,dialog.y,dialog.width,dialog.height],bodyWidth:document.documentElement.scrollWidth,pageWidth:innerWidth,
    scrollH:d.scrollHeight-d.clientHeight,scrollW:d.scrollWidth-d.clientWidth,stage:[s.x,s.y,s.width,s.height],
    buttons:buttons,small:buttons.filter(t=>Math.min(...t.box.slice(2))<43.9).map(b=>b.key),hidden:buttons.filter(e=>!e.hit||!e.inside).map(b=>b.key),overflow:buttons.filter(e=>e.overrun>2).map(b=>b.key)}
  }""")
 def layout(self,prefix):
  a=self.controls()
  keys={x['key']for x in a['buttons']};important={x for x in keys if x.startswith('meshView:')}|{'meshPick','close'}
  missing=important.intersection(a['hidden'])
  self.record(prefix+'-fit','首次打开，不滚动。核对画布、开文件、关闭、视图切换、四向旋转、加减、复位按钮。','画布与核心按钮在屏内可点，弹窗没有横向溢出。',a,
    len(important)==11 and not missing and a['scrollW']<=1 and a['stage'][1]>=0 and a['stage'][1]+a['stage'][3]<=self.env['viewport'][1]+.5,'P1',True)
  self.record(prefix+'-size','量取可见按钮、切换条与摘要的 CSS 边界。','建议交互目标至少 44 × 44 CSS px，文字无水平溢出。',dict(small=a['small'],overflow=a['overflow']),not a['small'] and not a['overflow'],'P2')
 def choose(self,file):
  with self.p.expect_file_chooser()as ch:self.tap('meshPick')
  ch.value.set_files(file.resolve())
  self.p.wait_for_function("name=>document.querySelector('#meshTitle')?.innerText===name&&!!document.querySelector('.meshStage canvas[data-pose]')&&!document.querySelector('#meshStatus')?.innerText.includes('正在')",arg=file.name)
  self.tick()
 def controls_demo(self,prefix):
  original=self.state();s={}
  for key in ['solid','grid','left','right','up','down','near','far','near','left','home']:
   self.tap('meshView:'+key);s[key if key not in s else key+'2']=self.state()
  solid=s['solid'];grid=s['grid']
  self.record(prefix+'-mode','点实体再点网格。','两种模式的画面不同，回到网格后保留初始姿态。',dict(solid=solid,grid=grid),solid['mesh']=='solid'and grid['mesh']=='grid'and solid['pixelHash']!=grid['pixelHash'] and original['pose']==grid['pose'],'P1')
  move={k:s[k]for k in ['left','right','up','down']}
  self.record(prefix+'-turn','依次触控左、右、上、下，不使用键盘。','四方向均能改变视角，反向可回到原始姿态。',move,
    s['left']['pose']!=original['pose']==s['right']['pose'] and s['up']['pose']!=original['pose']==s['down']['pose'] and s['up']['pixelHash']!=s['down']['pixelHash'] and s['left']['pixelHash']!=s['right']['pixelHash'])
  self.record(prefix+'-zoom','点放大、缩小。','初始 100%，放大到 122%，缩小回 100%，画面同步变化。',dict(near=s['near'],far=s['far']),s['near']['zoom']>s['far']['zoom']==1 and s['near']['scale']=='122%'and s['far']['scale']=='100%'and s['near']['pixelHash']!=s['far']['pixelHash'])
  self.record(prefix+'-reset','再次放大及向左旋转，然后点复位。','比例、姿态和画面采样指纹回到初始值。',dict(initial=original,changed=s['left2'],after=s['home']),
    s['left2']['pixelHash']!=original['pixelHash'] and all(s['home'][k]==original[k]for k in ['id','pose','zoom','mesh','busy','pixelHash']),'P1')
 def report(self,prefix,required):
  goal=self.act('meshReport');goal.scroll_into_view_if_needed();self.tick()
  screen=goal.bounding_box()
  with self.p.expect_download()as report:goal.tap()
  doc=self.folder/(prefix+'-record.json');report.value.save_as(doc);r=read(doc)
  ids=[x.get('id')for x in r['rows']];h=[x.get('sha256')for x in r['rows']]
  expected=[x['sha256']for x in required]
  self.record(prefix+'-report','在窗口内向下滚动找到保存核对记录，触屏点按，读取下载文件。','有记录可下载，页序、文件和匹配结果与原始对象逐个一致。',dict(button=screen,file=doc.name,ids=ids,digestList=h,expected=expected,kind=r.get('kind'),matching=r.get('identical')),
   h==expected and ids==[x['id']for x in required]and r.get('identical')==len(required),'P2',self.env['viewport'][0]==1024)
 def run(self,url,model,ppt,glb,withTouch):
  p=self.p
  p.goto(url,wait_until='load');p.wait_for_selector('main[data-visual]')
  self.env['offline']=p.evaluate('!navigator.onLine')
  self.tap('fileInfo');p.get_by_text('查看网格',exact=True).first.tap()
  self.c.wait_for(state='visible');a=self.state()
  self.record('start','在三维模型库点保存与取材，再点查看网格。','打开默认甲烷的可交互三维网格，比例为 100%。',a,a['id']=='lab/mol/CH4'and a['mesh']=='grid'and a['zoom']==1 and a['paintedSamples']>200,'P0',True)
  self.choose(ppt)
  a=dict(note=p.locator('#meshNote').inner_text(),rows=p.locator('.meshList button').all_inner_texts(),title=p.locator('#meshTitle').inner_text())
  self.record('ppt-file','通过“打开 PPTX 或 GLB”调用浏览器选取课件。','12 页，7 个原生对象均匹配。',a,len(a['rows'])==len(self.expected['rows'])==7 and '12 页'in a['note'] and '7 个匹配'in a['note'],'P0')
  self.layout('ppt')
  if withTouch:self.touch('ppt')
  self.controls_demo('ppt')
  for i,want in enumerate(self.expected['rows']):
   self.tap('meshRow:'+str(i));a=self.state()
   a.update(label=self.act('meshRow:'+str(i)).inner_text(),active=self.act('meshRow:'+str(i)).get_attribute('aria-pressed'),title=p.locator('.meshCap').inner_text(),ref=want)
   check=(a['id']==want['id'] and f"第 {want['number']} 页"in a['title'] and '原件一致'in a['title']and a['active']=='true'and a['paintedSamples']>200 and a['zoom']==1)
   self.record('slide-'+str(i+1),'实际点按左栏第 '+str(i+1)+' 项，必要时滚动列表。','定位到课件第 '+str(want['number'])+' 页 '+want['id']+'，正确回显网格。',a,check,'P0',i in (3,6))
  self.report('ppt',self.expected['rows'])
  self.choose(glb)
  a=self.state();a.update(label=p.locator('.meshCap').inner_text(),title=p.locator('#meshTitle').inner_text(),listItems=p.locator('.meshList button').count())
  self.record('glb-file','再次打开文件，选择单个苯 GLB。','正确显示苯和 100% 视角，旧 PPTX 列表清除。',a,a['id']=='lab/mol/C6H6'and a['zoom']==1 and a['title']==glb.name and '原件一致'in a['label']and a['listItems']==0,'P0')
  self.layout('glb')
  if withTouch:self.touch('glb')
  self.controls_demo('glb')
  self.report('glb',[self.expected['glb']])
  self.tap('meshStudy');p.wait_for_function('()=>!document.querySelector("#modal[open]")&&document.querySelector("main").dataset.visual==="lab/mol/C6H6"')
  a=dict(current=p.locator('main').get_attribute('data-visual'),title=p.title(),canvas=p.locator('main canvas:visible').count())
  self.record('study','点打开模型，检查是否回到三维库的正确条目。','退出核对窗口，切到苯的主模型。',a,a['current']=='lab/mol/C6H6'and a['canvas']>0,'P1',True)
  self.tap('fileInfo');self.tap('meshFile');self.choose(glb)
  self.tap('meshView:near');self.tap('close');self.tap('fileInfo');p.get_by_text('查看网格',exact=True).first.tap();a=self.state()
  self.record('return','从保存与取材点核对 PPTX 或 GLB，打开苯、放大、关闭，重新从查看网格打开。','再次打开时比例恢复 100%，条目和初始姿态正确。',a,a['id']=='lab/mol/C6H6'and a['pose']==[0,0,0,1]and a['zoom']==1)
  self.tap('close')
 def touch(self,prefix):
  raise RuntimeError('触摸用例需单独传入 Chromium 的触控操作者。')

def run(root,model,ppt,glb,name,engine,viewport,actor=Trial):
 record=root/name;record.mkdir(parents=True)
 raw=model.read_text();src=json.JSONDecoder().raw_decode(raw.split('id="native-data">',1)[1])[0]
 byhash={v['sha256']:k for k,v in src['catalog'].items() if v.get('sha256')}
 ns,rows=deck_objects(ppt,byhash)
 expected=dict(slides=ns,rows=rows,glb=dict(id=byhash.get(sha(glb)),sha256=sha(glb)))
 need(ns==12 and all(r['id']for r in rows)and expected['glb']['id']=='lab/mol/C6H6','原件未匹配')
 local=engine=='firefox'
 env=dict(start=now(),system=platform.system()+' '+platform.machine(),playwright=version('playwright'),script=sha(Path(__file__)),stamp=src['stamp'],sources={p.name:sha(p)for p in (model,ppt,glb)},
  method='offline file'if local else'local HTTP, external requests blocked',viewport=viewport,expected=expected,external=[],errors=[],cases=[])
 save(record/'actual.json',env)
 with sync_playwright()as pw,address(model,local)as url:
  b=pw.firefox.launch(headless=True)if local else pw.chromium.launch(headless=True,executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
  p=b.new_page(offline=local,accept_downloads=True,has_touch=True,locale='zh-CN',viewport=dict(width=viewport[0],height=viewport[1]))
  env['browser']=engine+' '+b.version
  p.set_default_timeout(18000)
  if not local:p.route('**/*',lambda a:a.continue_()if a.request.url.startswith(url)else a.abort('internetdisconnected'))
  p.on('request',lambda req:env['external'].append(req.url[:90]) if req.url.startswith(('http:','https:'))and not req.url.startswith(url)else None)
  p.on('pageerror',lambda e:env['errors'].append(local_text(e)))
  client=p.context.new_cdp_session(p)if not local else None
  try:
   actor(p,client,root,expected,record,env).run(url,model,ppt,glb,not local)
  except Exception as err:
   env['exception']=local_text(err);p.screenshot(path=record/'interrupted.jpg',type='jpeg',quality=75);save(record/'actual.json',env)
   print('运行中断',env['exception'],flush=True);raise
  finally:b.close()
 env['counts']=dict(Counter(c['conclusion']for c in env['cases']));env['finished']=now()
 save(record/'actual.json',env)
 print('完成',name,env['counts'],flush=True)
if __name__=='__main__':
 for v in sys.argv[5:]:
  w,h=map(int,v.split('x'));run(*(Path(s)for s in sys.argv[1:5]),'ff-'+v,'firefox',[w,h])
