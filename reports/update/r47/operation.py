"""Replay the same three files offline with real Firefox touch events. No screen timings."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from export import IDS,sha,save,read,now,digest,data,decode,need
import platform,re,sys
from importlib.metadata import version
from collections import Counter

def compact(v):return re.sub(r'\s+','',v)
def first(k):return 'ions' if k==IDS[0] else 'battery' if k==IDS[1] else 'electrolysis'
def key(v):return IDS[('ions','battery','electrolysis').index(v)]
def source(k,modal=False):
 b,p=map(int,re.findall(r'\d+',k))
 return 'source:'+k if modal else f'page:{b-1}:{p}'
def pages(v):return {'ions':['B1-P58'],'battery':['B3-P14'],'electrolysis':['B3-P24','B3-P25']}[v]
def short(name):return {'ions':'氯化银','battery':'原电池','electrolysis':'熔融电解'}[name]
def readnum(v):return [float(x) for x in re.findall(r'[0-9]+(?:\.[0-9]+)?',v)]

class Run:
 def __init__(self,path,folder):
  self.md=read(path/'export.json');self.root=path;self.out=folder
  self.out.mkdir(parents=True)
  self.store=dict(start=now(),materials=self.md['materials'],script=sha(Path(__file__)),build=self.md['stamp'],platform=platform.system()+' '+platform.machine(),python=platform.python_version(),playwright=version('playwright'),external=[],errors=[],steps=[],cases=[],options=dict(offline=True,viewport=dict(width=1366,height=768),has_touch=True,locale='zh-CN'))
 def dump(self):save(self.out/'operation.json',self.store)
 def action(self,act):
  scope=self.p.locator('#modal[open]')
  base=scope if scope.count() else self.p
  return base.locator('[data-act="'+act+'"]:visible').first
 def tick(self):self.p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1))))')
 def tap(self,act):
  el=self.action(act);el.wait_for(state='visible');el.scroll_into_view_if_needed()
  self.store['steps'].append(dict(file=self.file,mode=self.live(),tap=act,text=el.inner_text()[:75],box=el.bounding_box()))
  el.tap();self.tick()
 def live(self):return self.p.locator('main').get_attribute('data-visual')
 def set(self,k,v):
  self.store['steps'].append(dict(file=self.file,mode=self.live(),input=k,value=v))
  self.p.locator('#'+k).evaluate('(e,v)=>{e.value=v;e.dispatchEvent(new Event("input",{bubbles:true}))}',v);self.tick()
 def val(self,k):return int(self.p.locator('#'+k).input_value())
 def check(self,ident,desc,want,actual,ok,severity,shot=False):
  id=self.file[:3]+'-'+ident
  need(all(id!=a['id']for a in self.store['cases']),'重复编号 '+id)
  item=dict(id=id,severity=severity,file=self.file,entry=self.entry,mode=self.live(),expected=want,
            steps=desc,actual=actual,traceEnd=len(self.store['steps']),conclusion='通过'if ok else '失败')
  if shot or not ok:
   item['image']=id+'.jpg';self.p.screenshot(path=self.out/item['image'],type='jpeg',quality=70)
  self.store['cases'].append(item);self.dump()
  if not ok:print(id,'失败',str(actual)[:165],flush=True)
 def page(self,k,via,phase,zoom):
  p=self.p;q=p.locator('#modal[open]');stamp=self.md['sources'][k];book=stamp['book'];ref=stamp['paper'];pdf=ref+6
  act=source(k,via=='guide')
  scope='教学参考' if via=='guide' else '模型说明' if via=='help' else '侧栏'
  before=self.live();slider='mixProgress'if before==IDS[0]else 'cellProgress';state=self.val(slider)
  if via=='guide':self.tap('visualGuide')
  if via=='help':self.tap('cellExplain')
  self.tap(act)
  caption=q.inner_text();n=q.locator('img').count()
  a=dict(ref=k,via=via,caption=caption,images=n,progress=state)
  if via=='sidebar' and n:
   q.locator('img').first.evaluate('i=>i.decode()')
   a['beforeZoom']=self.file[:3]+'-'+phase+'-'+via+'-'+k+'-decoded.jpg'
   p.screenshot(path=self.out/a['beforeZoom'],type='jpeg',quality=59)
  correct=(('必修一' if book==1 else '选择性必修1')+f'·第{ref}页·PDF第{pdf}页')in compact(caption)
  orientation=None
  if n:
   img=q.locator('img').first;img.evaluate('i=>i.decode()')
   uri=img.get_attribute('src');a['format']=uri.partition(',')[0];a['sha256']=digest(decode(uri))
   a['decoded']=img.evaluate('i=>[i.naturalWidth,i.naturalHeight]')
   def rect():return [round(n,3) for n in img.evaluate('i=>{const r=i.getBoundingClientRect();return [r.x,r.y,r.width,r.height]}')]
   a['box']=rect();a['originalTransform']=img.evaluate('i=>getComputedStyle(i).transform')
   correct=correct and n==1 and min(a['decoded'])>=500 and min(a['box'][2:])>=250 and a['sha256']==stamp['sha256']==self.mat['images'][k]
   if zoom:
    self.tap('paperZoom:in');self.p.wait_for_timeout(320);a['zoomed']=rect()
    self.tap('paperZoom:rot');self.p.wait_for_timeout(320);a['rotated']=rect()
    self.tap('paperZoom:reset');self.p.wait_for_timeout(320);a['reset']=rect()
    x,y=a['box'][2:];w,h=a['rotated'][2:]
    correct=correct and a['zoomed'][2]>1.15*x and w>h
    a['resetTransform']=img.evaluate('i=>getComputedStyle(i).transform')
    orientation=max(abs(a['reset'][i]-a['box'][i]) for i in range(4))<=1 and a['resetTransform']==a['originalTransform']
  else:correct=False
  self.check(phase+'-'+via+'-'+k,short(first(before))+' → '+scope+' → '+act+(' → 放大、旋转、复位（有图时）'if zoom else''),
   f'{k} 对应 PDF 第 {pdf} 页，解码图与原书资源字节相同。'+('放大、旋转生效。'if zoom else''),a,correct,'P2')
  if orientation is not None:
   self.check(phase+'-'+via+'-'+k+'-orientation','放大、旋转一次，然后在原书窗口点复位。','按“复位”通常含义，页面恢复到初始正向。',dict(ref=k,initial=a['box'],after=a['reset'],baseTransform=a['originalTransform'],finalTransform=a['resetTransform']),orientation,'P2',phase=='ions' or phase=='battery')
  self.tap('close')
  back=dict(noModal=q.count()==0,progress=self.val(slider),sameMode=self.live()==before,sameFile=p.url==self.url)
  self.check(phase+'-'+via+'-'+k+'-return','关闭原页，继续当前演示。','不跳页、不换装置、不改进度。',back,back['progress']==state and all(back[t] for t in ('noModal','sameMode','sameFile')),'P1')
 def play(self,mode):
  p=self.p;prefix='mix'if mode=='ions'else 'cell';control=prefix+'Play';progress=prefix+'Progress'
  self.tap(control)
  p.wait_for_function('id=>Number(document.getElementById(id).value)>0',arg=progress)
  self.tap(control);a=dict(paused=self.val(progress),button=self.action(control).inner_text())
  p.wait_for_timeout(240);a['later']=self.val(progress)
  self.tap(control);p.wait_for_function('v=>Number(document.getElementById(v[0]).value)>v[1]',arg=[progress,a['later']]);self.tap(control)
  a['resumed']=self.val(progress)
  self.check(mode+'-play',short(mode)+' → 播放 → 暂停 → 继续 → 暂停。','暂停后进度不变，继续后进度上升。',a,0<a['paused']==a['later']<a['resumed'],'P0')
 def guide(self,mode):
  self.tap('visualGuide');q=self.p.locator('#modal[open]');links=q.locator('[data-act^="source:"]').evaluate_all('es=>es.map(e=>e.dataset.act.slice(7))')
  a=dict(title=self.p.title(),text=q.inner_text(),links=links)
  self.check(mode+'-sources',short(mode)+' → 教学参考。','链接与所导出文件的原书清单一致。',a,set(links)==set(self.mat['images'])and len(links)==len(set(links)),'P2')
  self.tap('close')
  return links
 def ions(self):
  p=self.p;txt=compact(p.locator('main').inner_text())
  self.set('cl',3);self.play('ions');self.set('mixProgress',100)
  a=dict(tally=p.locator('.ionTally').inner_text(),formula='Ag⁺+Cl⁻→AgCl↓'in txt,illustration='微观示意' in txt,white='白色沉淀'in txt)
  self.check('ions-mass','氯化银，硝酸银 4 份、氯化钠 3 份，滑块至末态。','Ag⁺、NO₃⁻、Na⁺、Cl⁻、AgCl 依次为 1、4、3、0、3 份，白色沉淀。',a,
    readnum(a['tally'])==[1,4,3,0,3]and all(a.values()),'P0',True)
  self.page('B1-P58','sidebar','ions',True)
  for k in self.guide('ions'):self.page(k,'guide','ions',k=='B1-P61')
  self.tap('mixReset');r=[self.val('ag'),self.val('cl'),self.val('mixProgress')]
  self.tap('initial');s=[self.val('ag'),self.val('cl'),self.val('mixProgress')]
  self.check('ions-reset','实验复原 → 顶栏复位。','实验保留 4∶3 的配比重播，顶栏恢复默认 4∶4。',dict(experiment=r,initial=s),r==[4,3,0]and s==[4,4,0],'P1')
 def cell(self,mode):
  p=self.p;e=mode=='electrolysis';body=p.locator('main').inner_text();t=compact(body)
  words=['阳极·氧化','阴极·还原','微观示意']+(['熔融NaCl','石墨（+）','铁（−）','2Cl⁻→Cl₂↑+2e⁻','2Na⁺+2e⁻→2Na','这里没有水参与']if e else['Zn→Zn²⁺+2e⁻','Cu²⁺+2e⁻→Cu','KCl盐桥','电子从锌极沿导线流向铜极','阴离子移向锌半电池，阳离子移向铜半电池'])
  a=dict(title=self.p.title(),body=body,missing=[w for w in words if w not in t],progress=self.val('cellProgress'))
  self.check(mode+'-mode','打开或切到'+short(mode)+'，检查半反应式、介质、极性、迁移方向。','应显示 '+ '、'.join(words)+'，进度置零。',a,self.live()==key(mode)and not a['missing'] and a['progress']==0,'P0',True)
  self.play(mode)
  for button in (['switchCell']if e else['switchCell','bridge']):
   self.tap(button)
   a=dict(playDisabled=self.action('cellPlay').is_disabled(),sliderDisabled=p.locator('#cellProgress').is_disabled(),text=p.locator('.statusCell').inner_text())
   self.tap(button)
   a['enabled']=self.action('cellPlay').is_enabled() and p.locator('#cellProgress').is_enabled()
   self.check(mode+'-'+button,short(mode)+('断开外电路再接通。' if button=='switchCell'else'移除盐桥再放回。'),'断开显示持续电流为零，阻止播放和拖动，恢复后可继续。',a,all(a.values())and '持续电流为零'in a['text'],'P0')
  self.set('cellProgress',1000)
  a=dict(text=p.locator('.cellData').inner_text(),status=p.locator('.statusCell').inner_text())
  want=[0.04,0.02,0.04]if e else [0.04,1.308,1.271]
  self.check(mode+'-mass',short(mode)+'，滑块至 100%。','转移 0.04000 mol 电子，'+('生成氯气 0.02000 mol、钠 0.04000 mol。'if e else'锌减轻 1.308 g，铜增重 1.271 g。'),a,readnum(a['text'])==want and '结束'in a['status'],'P0',True)
  for k in pages(mode):self.page(k,'sidebar',mode,True)
  for k in self.guide(mode):self.page(k,'guide',mode,False)
  self.tap('cellExplain')
  q=p.locator('#modal[open]');t=compact(q.inner_text())
  words=['电流效率100%','未按真实数目、时间和尺度绘制','回路断开时忽略瞬态电流','盐桥采用KCl举例','不是实验操作方案']
  self.check(mode+'-explain',short(mode)+' → 模型说明。','说明时间、数目、尺度和电流效率假设，区分教学示意和操作。',dict(text=q.inner_text()),all(w in t for w in words),'P0')
  self.tap('close')
  for k in ['B3-P14','B3-P24']:self.page(k,'help',mode,False)
  self.tap('cellReset');a=dict(progress=self.val('cellProgress'),text=p.locator('.cellData').inner_text())
  self.check(mode+'-reset',short(mode)+' → 实验复原。','进度、电子与产物恢复至零，保持所选电池。',a,a['progress']==0 and readnum(a['text'])==[0,0,0]and self.live()==key(mode),'P0')
 def run(self):
  with sync_playwright() as pw:
   b=pw.firefox.launch(headless=True);self.store['browser']='Firefox '+b.version
   for entry,m in self.md['materials'].items():
    if entry not in IDS[:3]:continue
    f=self.root/'fixtures'/m['file'];need(sha(f)==m['sha256'],'输入不符')
    self.entry=entry;self.mat=m;self.file=m['file'];self.url=f.resolve().as_uri()
    p=b.new_page(**self.store['options']);self.p=p;p.set_default_timeout(12000)
    p.on('request',lambda req:self.store['external'].append(req.url[:100])if req.url.startswith(('http:','https:'))else None)
    p.on('pageerror',lambda err:self.store['errors'].append(type(err).__name__))
    self.store['steps'].append(dict(file=self.file,open=entry));p.goto(self.url);p.wait_for_selector('main[data-visual]')
    a=dict(offline=p.evaluate('!navigator.onLine'),local=p.url==self.url,asset=self.live())
    self.check('entry','退出上一页后用全新断网上下文打开独立 HTML。','本地 file 路径直接进入目标演示。',a,a['asset']==entry and all(a.values()),'P0')
    if entry==IDS[0]:self.ions()
    else:
     mode=first(entry);alt='electrolysis'if mode=='battery'else'battery'
     self.cell(mode);self.tap('cellTab:'+alt);self.cell(alt)
     self.tap('cellTab:'+mode)
     for k in pages(mode):self.page(k,'sidebar','returned',False)
     self.tap('cellTab:'+alt);self.tap('initial')
     a=dict(mode=self.live(),progress=self.val('cellProgress'),sameFile=p.url==self.url)
     self.check('initial','再切换到另一装置，点顶栏复位。','返回初始文件的装置和起始步骤，仍在同一文件。',a,a['mode']==entry and a['progress']==0 and a['sameFile'],'P1')
    p.close();print('完成',entry,len(self.store['cases']),flush=True)
   b.close()
  self.store['finished']=now()
  self.store['counts']=dict(Counter(c['conclusion'] for c in self.store['cases']))
  self.dump();print(self.store['counts'])
  need(not self.store['errors']and not self.store['external'],'异常或外部请求')
  need(not any(c['conclusion']=='失败'and c['severity']!='P2'for c in self.store['cases']),'出现 P0 或 P1')
if __name__=='__main__':Run(*(Path(x) for x in sys.argv[1:])).run()
