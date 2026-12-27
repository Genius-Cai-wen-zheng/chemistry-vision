"""Teacher recovery and scrolling verification in the same UI, including 1080p."""
from pathlib import Path
from export import save,read,sha,need,now
from mesh_gui import run
from mesh_touch import TouchTrial
import sys

class Recovery(TouchTrial):
 def run(self,url,model,ppt,glb,withTouch):
  self.env['recoveryScript']=sha(Path(__file__));self.env['gestureScript']=sha(Path(__file__).with_name('mesh_touch.py'))
  p=self.p;p.goto(url);p.wait_for_selector('main[data-visual]')
  self.env['offline']=p.evaluate('!navigator.onLine')
  self.tap('fileInfo');self.tap('meshFile')
  with p.expect_file_chooser()as ch:self.tap('meshPick')
  ch.value.set_files(dict(name='空白.glb',mimeType='model/gltf-binary',buffer=b''))
  p.wait_for_selector('#meshStatus.meshError, #meshArt .meshEmpty')
  a=dict(error=p.locator('#meshStatus.meshError, #meshArt .meshEmpty').first.inner_text(),canChooseAgain=self.act('meshPick').is_enabled(),activeCanvas=self.c.count())
  self.record('empty-file','保存与取材→核对 PPTX 或 GLB，选一个 0 字节的空白 GLB。','显示可理解的异常提示，保留重选按钮，不能显示上一文件的模型。',a,('异常'in a['error']or '错误'in a['error'])and a['canChooseAgain'] and a['activeCanvas']==0,'P2',True)
  self.choose(ppt);s=self.state()
  a=dict(canvas=s,note=p.locator('#meshNote').inner_text(),error=p.locator('#meshStatus.meshError').count())
  self.record('retry','点打开文件，重新选择原始 PPTX。','无须刷新即可回到 7 个原生三维对象的首项。',a,s['id']=='lab/mol/H2O' and a['error']==0 and '7 个匹配'in a['note'],'P0',True)
  if withTouch:
   self.touch('ppt')
   self.choose(glb);self.touch('glb')
   self.tap('meshStudy');p.wait_for_function('()=>document.querySelector("main").dataset.visual==="lab/mol/C6H6"&&!document.querySelector("#modal[open]")')
   self.record('after-scroll','点按滑动后的打开模型。','关闭窗口，回到苯三维模型。',dict(current=p.locator('main').get_attribute('data-visual')),p.locator('main').get_attribute('data-visual')=='lab/mol/C6H6','P1',True)
  else:
   self.choose(glb);self.tap('meshView:near');self.tap('meshView:home')
   a=self.state();self.record('after-retry','再选独立 GLB，点放大、复位。','显示苯，回到 100%，没有遗留空白文件的错误提示。',a,a['id']=='lab/mol/C6H6'and a['zoom']==1,'P1',True)
 def touch(self,prefix):
  p=self.p;a=self.act('meshStudy');b=self.act('meshReport')
  first=self.controls();self.shot(prefix+'-before')
  h=p.locator('.meshStats').bounding_box()
  target=b if prefix=='glb'else a
  res=self.scroll(target,h['x']+h['width']/2,min(h['y']+h['height']/2,self.env['viewport'][1]-52))
  after=self.controls()
  summary=p.locator('.meshHash summary')
  def shown(t):
   return t.evaluate('e=>{let r=e.getBoundingClientRect(),v=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return(e===v||e.contains(v))&&r.bottom<=innerHeight}')
  x=dict(before=first['hidden'],after=after['hidden'],control=res,report=shown(b),model=shown(a),summary=shown(summary))
  self.record(prefix+'-scroll','在画布下方的统计行单指上滑。','打开模型、查看 SHA-256 与保存核对记录均能触及。',x,x['model'] and x['summary'] and x['report'],'P1',True)
  summary.tap();self.tick();t=p.locator('.meshHash code').inner_text()
  h=self.expected['rows'][0]['sha256'] if prefix=='ppt'else self.expected['glb']['sha256']
  self.record(prefix+'-hash','展开 SHA-256，查看当前对象。','与独立读取的被选对象字节摘要完全一致。',dict(shown=t,expected=h),t.strip()==h,'P2')
  summary.tap()
if __name__=='__main__':
 for v in sys.argv[5:]:
  kind,w,h=v.split('x');method='chromium'if kind=='touch'else'firefox';run(*(Path(s)for s in sys.argv[1:5]),'recovery-'+v,method,[int(w),int(h)],Recovery)
