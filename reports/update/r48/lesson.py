"""Follow the packaged teacher directions in a fresh Firefox offline file session."""
from pathlib import Path
from mesh_gui import run,Trial,sha,read,need,local_text
from urllib.parse import unquote,urlsplit
import sys
class Lesson(Trial):
 def run(self,url,model,ppt,glb,withTouch):
  self.env['lessonScript']=sha(Path(__file__));home=self.p;root=model.parent.parent
  index=root/'00-打开化学视界.html';self.env['homeSHA']=sha(index)
  home.goto(index.resolve().as_uri(),wait_until='load')
  self.env['offline']=home.evaluate('!navigator.onLine')
  menu=home.locator('a.shelf');link=menu.get_attribute('href')
  with home.expect_popup(timeout=25000)as popup:menu.tap()
  p=popup.value
  p.on('pageerror',lambda err:self.env['errors'].append(local_text(err)))
  p.on('request',lambda req:self.env['external'].append(req.url[:90])if req.url.startswith(('http:','https:'))else None)
  p.set_default_timeout(25000);p.wait_for_selector('main[data-visual]')
  self.__init__(p,None,self.root,self.expected,self.folder,self.env)
  a=dict(link=link,actual=Path(unquote(urlsplit(p.url).path)).relative_to(root.resolve()).as_posix(),
    visual=p.locator('main').get_attribute('data-visual'),offline=p.evaluate('!navigator.onLine'))
  self.record('classroom-home','解压后以文件形式打开首页，点三维模型库。','打开包内原始三维网页，默认显示甲烷。',a,link==a['actual']=='三维/ChemistryVision-3D.html'and a['visual']=='lab/mol/CH4'and a['offline'],'P0',True)
  self.tap('fileInfo');self.tap('meshFile');self.choose(ppt)
  a=dict(file=p.locator('#meshTitle').inner_text(),summary=p.locator('#meshNote').inner_text(),scope=p.locator('.meshCaveat').first.inner_text())
  self.record('packaged-deck','按随堂包使用说明进入保存与取材 → 核对 PPTX 或 GLB，原样选择课件文件。','保留中文文件名，列出 12 页、7 个匹配，提示讲解与放映仍需另查。',a,a['file']==ppt.name and '7 个匹配'in a['summary'] and '12 页'in a['summary'] and '讲解和放映'in a['scope'],'P0',True)
  self.layout('ppt')
  for i,r in enumerate(self.expected['rows']):
   el=self.act('meshRow:'+str(i));box=el.bounding_box()
   x,y=[round(box[u]+box[v]/2)for u,v in [('x','width'),('y','height')]]
   p.touchscreen.tap(x,y);self.tick()
   a=self.state();a.update(title=p.locator('.meshCap').inner_text(),target=[x,y],active=el.get_attribute('aria-pressed'),ref=r)
   self.record('slide-'+str(i+1),'点按列表中第 '+str(i+1)+' 个对象的实际中心坐标。','显示课件第 '+str(r['number'])+' 页 '+r['id']+'，活动项正确，网格可见。',a,a['id']==r['id'] and a['mesh']=='grid'and a['active']=='true'and a['paintedSamples']>200 and ('第 '+str(r['number'])+' 页') in a['title'],'P0',i in (3,6))
  self.report('ppt',self.expected['rows'])
  self.tap('meshView:solid');t=self.state();self.tap('meshView:grid');g=self.state();tip=p.locator('.meshFoot').inner_text()
  self.record('teaching-caveat','实物表面与网格来回切换，阅读下方说明。','保留四氯化碳，网格呈现曲面分片。说明化学键与杆段数不同，晶体连线可表示近邻或晶胞边界。',dict(current=g['id'],solid=t['pixelHash'],grid=g['pixelHash'],tip=tip),t['mesh']=='solid'and g['mesh']=='grid' and t['pixelHash']!=g['pixelHash']and t['id']==g['id']=='lab/mol/CCl4' and all(k in tip for k in ('曲面','化学键','杆','近邻','晶胞')),'P0',True)
  self.tap('meshStudy');p.wait_for_function('()=>!document.querySelector("#modal[open]")&&document.querySelector("main").dataset.visual==="lab/mol/CCl4"')
  main=p.locator('main').inner_text();a=dict(current=p.locator('main').get_attribute('data-visual'),text=main[:380])
  self.record('teach','点打开模型，回到三维主页面，阅读四氯化碳讲解与来源。','显示正四面体、分子非极性、键偶极矩合为零，关联第 57 页。',a,all(k in main for k in ('四氯化碳','正四面体','非极性','偶极矩','57')),'P0',True)
  self.tap('fileInfo');p.get_by_text('查看网格',exact=True).first.tap()
  self.c.wait_for(state='visible');a=self.state()
  self.record('back-to-grid','讲解页再次点保存与取材 → 查看网格。','保持本次选择的四氯化碳，恢复 100% 比例。',a,a['id']=='lab/mol/CCl4'and a['mesh']=='grid'and a['zoom']==1 and a['paintedSamples']>200,'P1',True)
  self.choose(glb);a=self.state();a.update(title=p.locator('#meshTitle').inner_text())
  self.record('original-name','在同一窗口选择包内苯 GLB。','支持含下划线、间隔点及中文的原文件名，显示苯。',a,a['title']==glb.name and a['id']=='lab/mol/C6H6'and a['paintedSamples']>200,'P1',True)
  self.tap('close');p.close();home.bring_to_front()
  self.record('return-home','关闭核对页与三维标签，切回首页。','原始入口仍可点击。',dict(visible=menu.is_visible()),menu.is_visible(),'P1')
if __name__=='__main__':
 out,kit=map(Path,sys.argv[1:3]);m=read(kit/'课堂索引.json')
 pp=kit/m['pptx'];glb=kit/'三维/01-分子/006_苯 · C6H6.glb'
 run(out,kit/'三维/ChemistryVision-3D.html',pp,glb,'lesson-1366x768','firefox',[1366,768],Lesson)
