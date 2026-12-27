"""Independent Firefox playback against the exact, pre-verified files."""
import re,math,unicodedata
from urllib.parse import unquote,urlparse
from playwright.sync_api import sync_playwright
from audit import payload,HOME,IDS,MODELS,PAGES,ACT,LINKS,need,text,sha,blob,clean

def flat(s):return text(unicodedata.normalize('NFKC',s))
def tick(p):p.evaluate('()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)))')
def loc(p,k):return p.locator('[data-act="'+k+'"]').first
def tap(p,k):loc(p,k).tap();tick(p)
def snap(e,p,a,k):
 out=e.out/'images';out.mkdir(exist_ok=True)
 f=out/(k+'.jpg');p.screenshot(path=f,type='jpeg',quality=60,timeout=30000)
 a.setdefault('shots',[]).append(str(f.relative_to(e.out)))
def body(p):return text(p.locator('body').inner_text())
def sample(p,i=0):
 tick(p)
 return p.locator('.viewport canvas:first-child').nth(i).evaluate("""el=>{
 const t=document.createElement('canvas');t.width=240;t.height=180;const ctx=t.getContext('2d')
 ctx.drawImage(el,0,0,t.width,t.height);let n=0,h=0;const d=ctx.getImageData(0,0,t.width,t.height).data
 for(let i=0;i<d.length;i+=4)if(d[i+3]>48){h=(Math.imul(h,16777619)+d[i]*65536+d[i+1]*256+d[i+2])>>>0;n++}
 return {pixels:n,rgbHash:h,pipeline:el.parentElement.dataset.pipeline,view:el.parentElement.dataset.projection}
}""")
def load(p,e,k):
 f,_,ref=k.partition('#');p.goto((e.root/f).as_uri()+('#'+ref if ref else''),wait_until='load',timeout=60000);tick(p)
def setinput(p,k,val):
 p.locator('#'+k).evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}",val);tick(p)
def targets(p,css):
 return p.locator(css).evaluate_all("""xs=>xs.filter(t=>t.offsetWidth>0).map(el=>{let r=el.getBoundingClientRect();return {name:el.dataset.act||el.dataset.mol||el.innerText.slice(0,22),w:r.width,h:r.height,hit:el.contains(document.elementFromPoint((r.left+r.right)/2,(r.top+r.bottom)/2))}})""")

def home(e,p):
 load(p,e,HOME)
 for k,(name,shape,pol,pg,cas,deg,length,c,order)in MODELS.items():
  with e.case('HOME/'+k,HOME+'#models','在首页点选'+name+'，读公式、构型与角度。点模型依据并核来源、第一段键长、所选角度和跳转地址。','页面标注与首页真实坐标一致。')as a:
   p.locator('[data-mol="'+k+'"]').tap();tick(p);g=e.geo[k]
   v=p.locator('#formula').inner_text();a.update(display=v,formula=p.locator('#formula b').text_content(),model=sample(p))
   need(flat(a['formula'])==k and shape in v and f"{g['angles'][0]:.1f}°"in v,'首页标注不同')
   need(p.locator('#model').get_attribute('data-id')==k and a['model']['pixels']>120,'初始画面为空')
   tap(p,'sources');u=p.locator('#body').inner_text();a['source']=u[:240]
   key='O—C—O' if k=='CO2'else 'H—'+g['atoms'][0][0]+'—H'
   need(all(t in u for t in [key,f"{g['angles'][0]:.2f}°",f"{g['lengths'][0]:.3f} Å",'NIST CCCBDB',f'第 {pg} 页']),'来源、角度或长度不同')
   if k=='NH3':need('107.3°'in u and '106.7°'in u,'氨的两类读数未区分')
   a['destination']=p.locator('#body a').first.get_attribute('href')
   need(a['destination']==e.idx['shelf']+'#lab/mol/'+k,'查看模型的链接不符')
   snap(e,p,a,'basis-'+k);tap(p,'close')
  with e.case('HOME/ACTION/'+k,HOME,'点模型后操作右转、缩放、自动旋转、暂停和复位。','无需双指即可改变视角和放大，复位后恢复初始画面。','P1')as a:
   if p.locator('#modal').is_visible():tap(p,'close')
   p.locator('[data-mol="'+k+'"]').tap();p.evaluate('scrollTo(0,0)');tick(p)
   a['start']=sample(p);snap(e,p,a,'home-'+k)
   for cmd in ('right','plus','minus','spin','spin','reset'):
    tap(p,cmd)
    if cmd=='spin':tick(p)
    a[cmd if cmd!='spin'else'play'if 'play'not in a else'pause']=sample(p)
   need(a['right']['rgbHash']!=a['start']['rgbHash']and a['plus']['pixels']>a['right']['pixels']and a['minus']['pixels']<a['plus']['pixels'],'不能旋转或缩放')
   need(a['pause']['rgbHash']!=a['minus']['rgbHash'] and loc(p,'spin').get_attribute('aria-pressed')=='false','自动旋转或暂停失效')
   need(a['reset']==a['start'],'初始状态未恢复')
 with e.case('HOME/PPT',HOME,'点“用 PPT 上课”并核对文件名和两个链接。','提示原生三维动作受版本限制，七个文件配套。链接落在真实文件。','P1')as a:
  tap(p,'pptx');a['note']=p.locator('#body').inner_text();a['paths']=p.locator('#body a').evaluate_all("els=>els.map(x=>x.getAttribute('href'))")
  need(all(x in a['note']for x in ['7 个原生三维对象','编辑视图','放映','分子的空间结构与极性.pptx'])and all(f in e.hashes for f in a['paths']),'首页 PPT 说明和目标不符')
  snap(e,p,a,'ppt-help');tap(p,'close')
 with e.case('HOME/SMALL',HOME,'切到 1024×600，按首页分子标签，检查模型与按钮中心。','模型、四种分子和旋转缩放复位按钮可见且中心可操作。','P1')as a:
  p.set_viewport_size(dict(width=1024,height=600));p.evaluate('scrollTo(0,0)');tick(p)
  a['buttons']=targets(p,'.stage button');a['width']=p.evaluate('document.documentElement.scrollWidth')
  snap(e,p,a,'home-small');need(len(a['buttons'])>=12 and all(b['hit']for b in a['buttons'])and a['width']<=1024,'按钮遮挡或裁切')
 p.set_viewport_size(dict(width=1366,height=768))

def measure(p,atom,which,a):
 points={'H2O':[(.322,.61),(.50,.383),(.678,.61)],'NH3':[(.36,.402),(.51,.42),(.489,.661)],
         'CH4':[(.396,.665),(.5,.5),(.606,.34)],'CH4-2':[(.45,.29),(.5,.5),(.546,.72)]}
 expected={'H2O':'104.5°','NH3':'106.7°','CH4':'109.5°','CH4-2':'109.5°'}
 if not p.locator('#measured').is_visible():tap(p,'mv:measure')
 if loc(p,'clearPick').count():tap(p,'clearPick')
 rect=p.locator('.viewport canvas:first-child').nth(which).bounding_box()
 a[atom]=[]
 for x,y in points[atom]:
  xx,yy=round(rect['x']+x*rect['width']),round(rect['y']+y*rect['height'])
  p.touchscreen.tap(xx,yy);tick(p)
  msg=p.locator('#measured').inner_text()
  a[atom].append(dict(x=xx,y=yy,reading=msg))
 need(expected[atom]in msg,'三点测角未显示应有的读数 '+msg)

def exercise(e,p,i,a):
 if i==0:
  need('Ag⁺+Cl⁻→AgCl↓'in body(p)and '白色沉淀'in body(p)and '微观示意'in body(p),'净离子式、现象或示意标注错误')
  setinput(p,'cl',3);tap(p,'mixPlay');p.wait_for_function("Number(document.querySelector('#mixProgress').value)>0")
  tap(p,'mixPlay');setinput(p,'mixProgress',100)
  a['final']=p.locator('.ionTally').inner_text();nums=[int(x)for x in re.findall(r'\d+',a['final'])]
  need(nums==[1,4,3,0,3],'剩余离子或沉淀计数不符')
  snap(e,p,a,'agcl');tap(p,'mixReset');need(p.locator('#mixProgress').input_value()=='0','进度未归零')
  tap(p,'precipHelp');a['limits']=p.locator('#modal').inner_text();tap(p,'close')
  need('溶度积'in a['limits']and '晶'in a['limits'],'沉淀边界不清')
 elif i in (1,5):
  a['steps']=[]
  for j in [0,1,2]:
   tap(p,'orgStep:'+str(j));a['steps'].append(p.locator('.orgTitle').inner_text())
  eq='2CH₃CH₂OH+O₂→2CH₃CHO+2H₂O' if i==1 else 'CH₃CH₂Br+KOH→CH₂=CH₂↑+KBr+H₂O'
  cond='铜或银催化，加热' if i==1 else '氢氧化钾的乙醇溶液，加热'
  a.update(conditions=p.locator('.orgConditions').inner_text(),balance=p.locator('.orgCheck').inner_text(),limits=p.locator('.orgScope').inner_text())
  need(text(a['steps'][-1])==eq and cond in a['conditions']and'微观示意'in a['limits']and'时间尺度'in a['limits'],'方程式、条件或示意范围不符')
  expected=['C4=4','H12=12','O4=4']if i==1 else['C2=2','H6=6','O1=1','K1=1','Br1=1']
  need(all(k in text(a['balance'])for k in expected),'守恒读数不符')
  if i==1:need('羟基'in body(p)or '羟基'in a['guide'],'乙醇氧化定位未涉及羟基')
  if i==5:need('X为Br'in body(p)or'X为Br'in text(a['guide']),'未说明 X 取 Br')
  snap(e,p,a,'organic-'+str(i+1))
 elif i==2:
  need('H₂+Cl·→HCl+H·'in body(p)and'微观示意'in body(p)and'经典轨迹计算'in body(p),'基元反应及边界不符')
  tap(p,'trajPlay');p.wait_for_function("Number(document.querySelector('#trajAt').value)>1");tap(p,'trajPlay')
  a['pause']=p.locator('#trajAt').input_value();tick(p)
  need(a['pause']==p.locator('#trajAt').input_value(),'暂停无效')
  a['states']=[]
  for j in range(5):
   tap(p,'trajectory:'+str(j));a['states'].append(p.locator('main h2').all_inner_texts()[:3])
  need('散射'in str(a['states'])and 'HCl'in str(a['states']),'未对应反应与散射两种情况')
  snap(e,p,a,'motion');tap(p,'motionHelp');a['limits']=p.locator('#modal').inner_text()[:460];tap(p,'close')
  need('G3'in a['limits']and '经典'in a['limits'],'计算轨迹来源缺失')
 elif i==3:
  need(all(t in body(p)for t in ['25℃','25.00mL','0.0940mol/L','0.1000mol/L','滴定终点']),'浓度、体积或等量点说明不清')
  a['readouts']=[]
  for k,ml in [('phEq',23.5),('phStep:-0.01',23.49),('phEq',23.5),('phStep:0.01',23.51)]:
   tap(p,k);r=p.locator('.readouts').inner_text();a['readouts'].append(r)
   c=(.094*25-.1*ml)/(25+ml)
   v=7 if abs(c)<1e-12 else -math.log10(c)if c>0 else 14+math.log10(-c)
   need(f'{ml:.2f}'in r and f'{v:.2f}'in r,'等量点附近读数不符 '+r)
  snap(e,p,a,'titration')
 elif i==4:
  measure(p,'H2O',0,a);measure(p,'NH3',1,a);snap(e,p,a,'pair')
def activities(e,p):
 expectations=['Ag⁺+Cl⁻→AgCl↓，4 份银盐加 3 份氯化钠得 3 份固体，银离子余 1 份。','乙醇经铜或银催化加热氧化生成乙醛和水，计量 2∶1∶2∶2。','氯原子与氢分子碰撞为经典轨迹的微观示意。能暂停，能看反应和非反应散射。','25 ℃ 下等量点 23.50 mL，前后 ±0.01 mL 的 pH 符合强酸强碱近似。','水、氨并列，实际点按显示 104.5° 及 106.7°。','图 3-1-4 的 X 取 Br，KOH 的乙醇溶液加热，生成乙烯、KBr 和水。']
 for i,(k,t)in enumerate(zip(IDS,expectations)):
  with e.case('LINK/'+str(i+1),e.idx['entries'][i]['href'],'由首页点开第 '+str(i+1)+' 个入口，核实文件、课题、教材原页和操作结果。'+(['把 NaCl 改为 3，播放、暂停、拖至末尾并复位。','依次切到预测、变化、核对。','播放并暂停，逐一切换五种入射条件。','定位等量点，前后各移动 0.01 mL。','点测量，依次点 H、O、H，再点 H、N、H。','逐步进入核对，阅读试剂、条件及产物。'][i]),t)as a:
   load(p,e,HOME);item=p.locator('#activities a').nth(i);record=e.idx['entries'][i]
   a['card']=item.inner_text();need(all(text(x)in text(a['card'])for x in [record['title'],record['book'],record['activity'],'第'+PAGES[i].split('-P')[1]+'页']),'卡片标注不符')
   dest=item.get_attribute('href');need(dest==record['href'],'链接不同')
   with p.expect_popup(timeout=18000)as popup:item.tap()
   q=popup.value
   try:
    q.wait_for_load_state('load',timeout=60000);tick(q)
    src=urlparse(q.url);file=dest.split('#')[0]
    need(src.scheme=='file'and unquote(src.path)==str(e.root/file),'实际没有打开对应本地文件')
    a['href']=dest;a['visible']=q.locator('main').get_attribute('data-visual')
    need(a['visible']==k,'目标 ID 不符 '+str(a['visible']))
    if i!=4:
     tap(q,'visualGuide');dialog=q.locator('#modal');a['guide']=dialog.inner_text()[:355]
     ref=PAGES[i];b,n=map(int,re.findall(r'\d+',ref));page=n+(7 if b in (2,5)else 6)
     tap(q,'source:'+ref);img=dialog.locator('img').first
     img.evaluate('i=>i.decode()')
     a['caption']=dialog.inner_text()[:185];a['imageSHA']=sha(blob(img.get_attribute('src')))
     need(f'PDF第{page}页'in text(a['caption'])and a['imageSHA']==sha(blob(e.views[k]['images'][ref])),'没有显示原图')
     tap(q,'close')
     direct=q.locator('button[data-act^="page:"]').first;a['sideButton']=direct.inner_text();direct.tap();tick(q)
     a['sideResponse']=dialog.inner_text()[:155];a['sideImages']=dialog.locator('img').count()
     if i==0:
      snap(e,q,a,'agcl-locator')
      need('第58页'in text(a['sideResponse'])and 'PDF第64页'in text(a['sideResponse']),'左栏原页提示错误')
     else:need(a['sideImages']and f'PDF第{page}页'in text(a['sideResponse']),'原图没有出现')
     tap(q,'close')
    exercise(e,q,i,a)
   finally:q.close()
  print('link',i+1,e.do[-1]['conclusion'],flush=True)

def browser(e,phase):
 with sync_playwright()as api:
  b=api.firefox.launch(headless=True)
  c=b.new_context(viewport=dict(width=1366,height=768),has_touch=True,locale='zh-CN',offline=True)
  c.set_default_timeout(10000);issues=[]
  c.on('request',lambda r:issues.append('网络请求 '+r.url[:100])if r.url.startswith(('http:','https:'))else None)
  c.on('page',lambda page:page.on('pageerror',lambda err:issues.append(clean(err))))
  p=c.new_page();e.d.update(browser='Firefox '+b.version,viewport=[1366,768],offline=p.evaluate('!navigator.onLine'))
  if phase in ['all','home']:home(e,p)
  if phase in ['all','links']:activities(e,p)
  if phase in ['all','links','ions']:ionlinks(e,p)
  if phase in ['all','deck']:deck(e,p);sidecars(e,p)
  b.close()
  with e.case('ENV','file://','浏览器离线模式新建上下文，检查实际页面请求及脚本异常。','没有远端请求或脚本错误。')as a:
   a['issues']=issues;need(not issues and e.d['offline'],'离线检查异常')

def action(p,k,area='#page'):
 p.locator(area+' [data-action="'+k+'"]').first.tap();tick(p)
def ready(p,n):
 p.wait_for_function('n=>location.hash==="#p"+n&&!document.querySelector("#page").classList.contains("pageTurn")',arg=n,timeout=18000)
 need(text(p.locator('#counter').inner_text())==f'{n:02}/12','课件序号与页码不符')
def close_slide(p):
 p.locator('#done').tap();p.locator('#dialog').wait_for(state='hidden')
def embedded(p,host,x):
 child=p.locator(host+' iframe').first.element_handle().content_frame()
 child.wait_for_function('()=>document.querySelector("main[data-visual]")?.dataset.visual',timeout=30000)
 k=child.locator('main').get_attribute('data-visual')
 need(k==x,'打开对象与讲稿不同 '+str(k))
 if k.startswith('lab/'):
  child.wait_for_function('()=>document.querySelector(".viewport")?.dataset.pipeline')
  return {'id':k,'canvases':child.locator('.viewport').evaluate_all('els=>els.map(t=>t.dataset.pipeline)')}
 child.wait_for_selector('.exBody')
 return {'id':k,'display':child.locator('.exBody').inner_text()[:200]}
def deck(e,p):
 links={4:['lab/2'],6:['lab/4'],7:['step/10/1'],8:['step/9/1'],9:['step/9/2','step/9/3'],10:['lab/1','step/11/2']}
 answers={2:['连接','共线'],3:['水流明显','四氯化碳'],4:['109.5°'],5:['一对孤电子','三角锥形'],6:['104.5°','107.3°'],8:['不为零'],9:['等长反向','抵消'],11:['正四面体','没有极性']}
 expected={1:'lab/mol/H2O',4:ACT[2],5:ACT[3],6:ACT[4],8:'lab/mol/H2O',9:'lab/mol/CO2',11:ACT[5]}
 targets={**ACT,11:'explore/x4-centers'}
 load(p,e,HOME)
 with p.expect_popup(timeout=18000)as opened:p.locator('a.primary').tap()
 q=opened.value;q.wait_for_load_state('load',timeout=60000)
 for i,v in enumerate(e.lesson['pages'],1):
  with e.case(f'WEB/{i}',e.idx['lesson']+'#p'+str(i),'从首页开始授课，逐页阅读讲稿，对有答案、图解和三维的页面实际点开。','课题、教师出处和可用动作符合相应页面。弹出图解后可回到当前页。')as a:
   if i>1:action(q,'next','nav')
   ready(q,i);a['title']=q.title();a['controls']=q.locator('#page button[data-action]').evaluate_all("bs=>bs.filter(b=>b.offsetWidth).map(b=>[b.dataset.action,b.innerText||b.getAttribute('aria-label')])")
   need(a['title'].startswith(v['title']),'标题与讲稿不符')
   if i in expected:a['model']=embedded(q,'#page',expected[i])
   action(q,'notes','nav');t=q.locator('#dialogBody').inner_text();a.update(source=v['source'],notesSHA=sha(t.encode()),cue=v['cues'][0][:100])
   need(all(text(k)in text(t)for k in [v['source'],*v['cues']]),'讲稿不完整')
   close_slide(q)
   if i==3:need('四氯化碳有毒'in body(q)and '只观察教材图片'in body(q),'网页缺安全提醒')
   if i in answers:
    action(q,'show');q.locator('#answer').wait_for(state='visible');a['answer']=q.locator('#answer').inner_text()
    need(all(k in text(a['answer'])for k in answers[i]),'答案与预期不符')
   if i==5:
    a['pairs']=[]
    for word in ['隐藏孤电子对','显示孤电子对']:
     action(q,'pairs');a['pairs'].append(q.locator('#page [data-action="pairs"]').inner_text())
     need(a['pairs'][-1]==word,'孤电子对未切换')
   if i in [3,5,6,9,11]:snap(e,q,a,'web-'+str(i))
   if i==3:
    action(q,'goto/11');ready(q,11);action(q,'goto/3');ready(q,3);a['branch']=[3,11,3]
   for key in links.get(i,[]):
    action(q,key);k=int(key.split('/')[1])
    a[key]=embedded(q,'#dialogBody',targets[k])
    if key=='step/9/2':need('180°'in a[key]['display']and 'CO₂'in a[key]['display'],'反向合成未显示')
    if key=='step/9/3':need('AX₂'in a[key]['display']or'假设'in a[key]['display'],'未进入假设模型')
    if i in (4,7,9):snap(e,q,a,'web-'+str(i)+'-'+key.replace('/','-'))
    close_slide(q);ready(q,i)
  if e.do[-1]['conclusion']=='失败':
   if q.locator('#dialog[open]').count():close_slide(q)
   if q.evaluate('location.hash')!='#p'+str(i):load(q,e,e.idx['lesson']+'#p'+str(i))
  print('webpage',i,e.do[-1]['conclusion'],flush=True)
 q.close()

def sidecars(e,p):
 for page,link in LINKS.items():
  if not link.endswith('.html'):continue
  n=int(link[1:3])
  intended={1:'水与二氧化碳可旋转、复位。',2:'甲烷清除后重测另一对 C—H，均约 109.5°。',3:'点击氨的孤电子对方向示意，可以开关。',4:'水和氨分别显示 104.5° 和 106.7°。',5:'四氯化碳可以转动、复位。',9:'切换水、二氧化碳和自定 AX₂。图中合量没有实测偶极矩单位。',10:'选择甲烷、氨、水并开关孤电子对。'}
  with e.case(f'COMPANION/{link}',f'课件/{link}',f'按第 {page} 页 PPTX 链接关系直接打开配套本地网页。',intended[n],'P1')as a:
   load(p,e,'课件/'+link);a['id']=p.locator('main').get_attribute('data-visual')
   need(a['id']==ACT[n],'文件内容与链接不符')
   if n in (1,5):
    a['initial']=sample(p);tap(p,'mv:fine');tap(p,'rotateStep:0:left');a['rotated']=sample(p)
    need(a['rotated']['rgbHash']!=a['initial']['rgbHash'],'按钮未转动')
    tap(p,'mv:reset');a['reset']=sample(p)
    need(a['reset']['pixels']>100,'复位后模型空白')
    if n==1:need(sample(p,1)['pixels']>100,'第二个模型未显示')
   if n==2:
    measure(p,'CH4',0,a);measure(p,'CH4-2',0,a)
   if n==3:
    btn=loc(p,'mv:pairs');need('氨的孤电子对方向示意'in btn.inner_text(),'氨的孤电子对按钮缺失')
    def observe():
     tick(p)
     return {'ammonia':sample(p,1),'methane':sample(p,0),'active':btn.evaluate("b=>b.classList.contains('chosen')"),'ariaPressed':btn.get_attribute('aria-pressed'),'hint':'仅示意水或氨的中心原子上的孤电子对'in body(p)}
    a['before']=observe();tap(p,'mv:pairs');a['on']=observe()
    snap(e,p,a,'pair-on');tap(p,'mv:pairs');a['off']=observe()
    need(a['on']['active']and a['on']['hint']and a['on']['ammonia']['pixels']>a['before']['ammonia']['pixels']and a['on']['methane']==a['before']['methane']and a['off']==a['before'],'氨方向标记开关或甲烷同步变化异常')
   if n==4:measure(p,'H2O',0,a);measure(p,'NH3',1,a)
   if n in (9,10):
    labels=['H₂O','CO₂','自定 AX₂']if n==9 else['CH₄','NH₃','H₂O','只看原子','显示孤电子对']
    a['options']={}
    for label in labels:
     target=p.get_by_role('button',name=label,exact=True).first
     target.tap();tick(p)
     a['options'][label]=p.locator('.exBody').inner_text()[:180]
    if n==9:
     need('1.22'in a['options']['H₂O']and '180°'in a['options']['CO₂'],'合量或角度不符')
    else:need('109°28′'in a['options']['CH₄']and '107.3°'in a['options']['NH₃']and '104.5°'in a['options']['H₂O'],'教材值不符')
   snap(e,p,a,'side-'+str(n))
  print('side',link,e.do[-1]['conclusion'],flush=True)


def ionlinks(e,p):
 path=e.idx['entries'][0]['href']
 load(p,e,path);tap(p,'initial')
 v=payload(e.z.read(path),'visual-data')
 for key,caption,where,level in [('B1-P61',67,'guide','P0'),('B1-P58',64,'direct','P2'),('B1-P58',64,'guide','P2'),('B1-P61',67,'again','P0')]:
  if where=='guide'and key=='B1-P58'and key not in v['images']:continue
  name='PAGE/'+key+'/'+where
  with e.case(name,path,'复位后打开'+('侧栏页码'if where=='direct'else'教学参考内的教材按钮')+'，读取实际页图、纸页、PDF 页。','第 '+key.split('-P')[1]+' 页对应 PDF '+str(caption)+'，可直接看到本页原图。',level)as a:
   if p.locator('#modal').is_visible():tap(p,'close')
   if where=='direct':tap(p,'page:0:58')
   else:tap(p,'visualGuide');tap(p,'source:'+key)
   dlg=p.locator('#modal');s=dlg.inner_text();a.update(shown=s[:205],available=list(v['images']),nImages=dlg.locator('img').count())
   if a['nImages']:
    im=dlg.locator('img').first;im.evaluate("i=>i.decode()")
    src=im.get_attribute('src');a.update(e.compare_page(key,src))
    need(sha(blob(src))==sha(blob(v['images'][key])),'显示图像并非包内对应页')
   snap(e,p,a,'ion-'+key+'-'+where)
   tap(p,'close')
   need('PDF第'+str(caption)+'页'in text(s),'错误 PDF 页码')
   need(a['nImages']==1,'正确标出了第 58 页和 PDF 64，仅显示定位及完整版提示，离线页图未随包提供。')
