"""Additional independent navigation, hidden source buttons, reset and chemical state checks."""
from pathlib import Path
import re,sys
from playwright.sync_api import sync_playwright
from collections import Counter
from export import IDS,sha,read,now,save,decode,digest,need
from operation import Run,source,compact

class Cross(Run):
 def dialog(self):return self.p.locator('#modal[open]')
 def record(self,ident,steps,want,a,ok,level='P2',shot=False):
  return self.check(ident,steps,want,a,bool(ok),level,shot)
 def facts(self,ident,expected,take=False,original=False):
  m=self.md['materials'][expected];same=expected==self.entry
  title=self.p.title();head=self.p.locator('#visual-controls').inner_text()
  active=self.live()
  a=dict(title=title,header=head,expectedId=expected,primary=m['primary'])
  self.record(ident+'-heading','查看当前主图、浏览器标题和返回按钮。','正确显示“'+m['name']+'”，'+('复位' if same else'回到演示')+'按钮可见。',a,
   active==expected and m['name']in title and m['name']in head and ('复位' if same else'回到演示')in head,'P2',take)
  self.tap('visualGuide');q=self.dialog()
  labels=q.locator('[data-act^="source:"]').evaluate_all("els=>els.map(e=>[e.dataset.act.slice(7),e.innerText])")
  txt=q.inner_text();expectedKeys=[m['primary']]+m['additional']
  a=dict(text=txt,expectedId=expected,links=labels,tip=m['tip'])
  correct=(q.locator('h3').first.inner_text().strip()==m['name']and (not m['tip'] or compact(m['tip'])in compact(txt)) and [k for k,lab in labels]==expectedKeys and all(('定位'in lab)==(k not in self.mat['images'])for k,lab in labels))
  self.record(ident+'-guide','点教学参考，逐项检查标题、讲解、主来源顺序和标记。','本课为'+m['name']+'，先显示'+m['primary']+'。未内嵌的引用须预先写明定位。',a,correct,'P2',take)
  if original:
   self.tap('originalGuide')
   txt=q.inner_text();links=q.locator('[data-act^="source:"]').evaluate_all("els=>els.map(e=>e.dataset.act.slice(7))")
   a=dict(text=txt,links=links);m0=self.mat
   self.record(ident+'-orig','点原课参考。','明确标注原课及返回方式，主来源回到 '+m0['primary']+'。',a,
     m0['name'] in txt and '原课参考'in txt and '回到演示'in txt and links==[m0['primary']]+m0['additional'],'P2',True)
   self.opened(ident+'-origlink',m0['primary'],source(m0['primary'],True),'原课参考的主来源',False)
  else:self.tap('close')
 def opened(self,ident,k,button,context,rotation=False):
  p=self.p;q=self.dialog();prior=self.live();caption=self.action(button).inner_text();modalLabel=bool(q.count()and button.startswith('source:'))
  entry=self.entry;expectedLocal=k in self.mat['images'];ref=self.md['sources'][k]
  self.tap(button)
  count=q.locator('img').count();text=q.inner_text()
  correct=('第'+str(ref['paper'])+'页·PDF第'+str(ref['pdf'])+'页')in compact(text)
  a=dict(button=button,caption=caption,page=k,modal=text,images=count,expectedImage=expectedLocal)
  if count:
   im=q.locator('img').first;im.evaluate('i=>i.decode()')
   a['imageSHA']=digest(decode(im.get_attribute('src')))
   a['dimensions']=im.evaluate('i=>[i.naturalWidth,i.naturalHeight]')
   correct=correct and count==1 and min(a['dimensions'])>=500 and a['imageSHA']==ref['sha256']==self.mat['images'].get(k)
  elif expectedLocal:correct=False
  else:correct=correct and '教材定位'in text and '教材库'in text and ('定位'in caption or not modalLabel)
  self.record(ident,context+' → '+button,('实际显示'+k+'，字节与原页一致。'if expectedLocal else'跨题未打包时明确显示教材定位和 PDF 页号。'),a,correct,'P2',rotation or not expectedLocal)
  if not expectedLocal and not modalLabel:
   self.record(ident+'-label','回查该入口点按前的可见文字。','跨题纯定位按钮预先标明定位，避免误认为自带原图。',dict(title=caption,locationOnly=True),'定位'in caption,'P2')
  if rotation and count:
   def geom():return im.evaluate("i=>{const r=i.getBoundingClientRect();return {matrix:getComputedStyle(i).transform,box:[r.x,r.y,r.width,r.height]}}")
   original=geom();self.tap('paperZoom:in');zoom=geom();self.tap('paperZoom:rot');rot=geom();self.tap('paperZoom:reset');reset=geom()
   self.record(ident+'-rotation','放大→旋转一次→复位。','旋转前后矩阵改变，复位恢复初始转角、适配缩放与位置。',
     dict(initial=original,zoom=zoom,rotated=rot,after=reset),original==reset and zoom['box'][2]>original['box'][2] and rot['matrix']!=zoom['matrix'],'P2')
  self.tap('close')
  a=dict(sameMode=self.live()==prior,modalClosed=q.count()==0,sameFile=p.url==self.url)
  self.record(ident+'-back','关闭教材窗口。','留在同一文件与装置，弹窗完全关闭。',a,all(a.values()),'P1')
 def unbundled(self,ident,expected,k):
  self.facts(ident,expected,True,True)
  self.tap('visualGuide');self.opened(ident+'-locator',k,source(k,True),'教学参考的定位按钮')
  before=self.out/(self.file[:3]+'-'+ident+'-heading.jpg')
  self.opened(ident+'-direct',k,source(k),'切换到另一主题后的侧栏')
  self.tap('initial');self.facts(ident+'-returned',self.entry)
 def help(self,act,pages,base):
  for i,k in enumerate(pages):
   self.tap(act);self.opened(base+'-help-'+k,k,source(k),act+' 弹窗',i==0)
 def equilibrium(self):
  p=self.p
  self.help('eqNote',['B3-P85','B3-P87'],'eq')
  self.opened('eq-side-B3-P84','B3-P84',source('B3-P84'),'合成氨侧栏')
  for k in self.mat['images']:
   self.tap('visualGuide');self.opened('eq-guide-'+k,k,source(k,True),'合成氨教学参考')
  self.tap('eqEnd')
  def display():
   return dict(text=p.locator('.readouts').inner_text(),amounts=p.locator('.amounts').inner_text(),state=p.locator('#eqState').inner_text(),temperature=self.val('kt'),pressure=self.val('kp'),hydrogen=self.val('kh'))
  a=display();self.tap('catEq');self.tap('eqEnd');b=display()
  self.tap('eqNote');body=self.dialog().inner_text();self.tap('close')
  K=float(re.search(r'([0-9]+\.[0-9]+e[-+][0-9]+)',body).group(1))
  # One mole N2, three moles H2, ideal gas. Q = y_NH3²/(y_N2 · y_H2³) × (1 bar/P)².
  lo=0.;hi=1.
  for _ in range(70):
   x=(lo+hi)/2;n=4-2*x;Q=(2*x/n)**2/(((1-x)/n)*(3*(1-x)/n)**3*10**2)
   if Q<K:lo=x
   else:hi=x
  goal=[100*2*x/n]*2+[100*x]
  amounts=[1-x,3*(1-x),2*x]
  vals=[float(s)for s in re.findall(r'([0-9.]+)%',a['text'])]
  observed=[float(s)for s in re.findall(r'([0-9.]+)\s*mol',a['amounts'])]
  ok=(a['text']==b['text']and a['amounts']==b['amounts'] and '无催化剂'in a['state']and '有催化剂'in b['state']and a['temperature']==700 and a['pressure']==10 and a['hydrogen']==3 and len(observed)==len(vals)==3 and all(abs(n-v)<.006 for n,v in zip(goal,vals))and all(abs(n-v)<.0006 for n,v in zip(amounts,observed)))
  self.record('eq-goal','无催化剂到平衡→加催化剂→再到平衡。','以页面 K 值按分压独立求解平衡组成，催化剂不改变平衡值。',dict(K=K,calculatedMol=amounts,calculatedPercent=goal,without=a,withCatalyst=b,statement=body),ok,'P0',True)
  self.tap('eqReset');r=display()
  self.record('eq-reset','点实验复原，检查初始物质的量。','700 K、10 bar，氮气 1 mol，氢气 3 mol，氨气 0 mol，无催化剂。',r,all(s in r['amounts']for s in ('1.000','3.000','0.000'))and '无催化剂'in r['state']and r['temperature']==700 and r['pressure']==10,'P1')
 def elements(self):
  p=self.p
  self.help('eInfo',['B2-P14','B4-P21'],'elements')
  for k in self.mat['images']:
   self.tap('visualGuide');self.opened('table-guide-'+k,k,source(k,True),'周期表教学参考')
  for metric,k in [('cat','B4-P16'),('block','B4-P18'),('r','B4-P21'),('ie','B4-P23'),('en','B4-P26')]:
   self.tap('metric:'+metric);self.opened('metric-'+metric,k,source(k),'切换周期表着色 '+metric)
  self.tap('elem:11');self.tap('pinEl');self.tap('elem:17')
  t=p.locator('.elInfo').inner_text();self.tap('eInfo');note=self.dialog().inner_text();self.tap('close')
  self.record('elements-compare','电负性 → 选钠 → 固定钠 → 选氯 → 数据说明。','并排显示 Cl、Na，说明范德华半径、鲍林电负性、第一电离能及缺值。',dict(info=t,definition=note),all(q in t for q in ['Cl','Na','氯','17']) and all(q in note for q in ['范德华半径','鲍林','第一电离能','缺值']),'P0',True)
  self.tap('initial');text=p.locator('.elInfo').inner_text()
  self.record('elements-reset','顶栏复位。','恢复默认氧元素、类别和未固定的比较状态。',dict(body=text),'氧'in text and '固定 O'in text and self.action('page:3:16').is_visible(),'P1',True)
 def run(self):
  self.store['script']=sha(Path(__file__));self.store['baseRun']=sha(Path(__file__).with_name('operation.py'))
  with sync_playwright()as pw:
   b=pw.firefox.launch(headless=True);self.store['browser']='Firefox '+b.version
   for i,(entry,m)in enumerate(self.md['materials'].items()):
    f=self.root/'fixtures'/m['file'];need(sha(f)==m['sha256'],'输入不符')
    self.entry=entry;self.mat=m;self.file=m['file'];self.url=f.resolve().as_uri()
    p=b.new_page(**self.store['options']);self.p=p;p.set_default_timeout(10000)
    p.on('request',lambda req:self.store['external'].append(req.url[:100])if req.url.startswith(('http:','https:'))else None)
    p.on('pageerror',lambda err:self.store['errors'].append(type(err).__name__))
    self.store['steps'].append(dict(file=self.file,open=entry));p.goto(self.url);p.wait_for_selector('main[data-visual]')
    self.facts('initial',entry)
    if i==0:
     self.help('precipHelp',['B3-P120'],'ions')
     self.tap('demoNav:cell');self.unbundled('toBattery',IDS[1],'B3-P14')
     self.tap('demoNav:cell');self.tap('cellTab:electrolysis');self.unbundled('toElectrolysis',IDS[2],'B3-P25')
    elif i in (1,2):
     alt=3-i
     self.tap('cellTab:'+('electrolysis' if alt==2 else 'battery'));self.facts('switched',IDS[alt],True,True)
     self.tap('initial');self.facts('returned',entry,True)
     if i==1:self.tap('demoNav:ions');self.unbundled('toIons',IDS[0],'B1-P58')
    elif i==3:self.equilibrium()
    elif i==4:self.elements()
    p.close();print('完成',entry,len(self.store['cases']),flush=True)
   b.close()
  self.store['finished']=now();self.store['counts']=dict(Counter(c['conclusion'] for c in self.store['cases']))
  self.dump();print(self.store['counts'])
  need(not self.store['external'] and not self.store['errors'],'浏览器异常')
if __name__=='__main__':Cross(*(Path(v)for v in sys.argv[1:])).run()
