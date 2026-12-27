"""An exposed SHA string must be recoverable by a finger without a wheel or DOM scroll assignment."""
from mesh_gui import run,Path,sys,read,sha
from mesh_touch import TouchTrial
class Scroll(TouchTrial):
 def run(self,url,model,ppt,glb,withTouch):
  p=self.p;self.env['scrollScript']=sha(Path(__file__));self.env['gestureScript']=sha(Path(__file__).with_name('mesh_touch.py'))
  p.goto(url);p.wait_for_selector('main[data-visual]');self.env['offline']=p.evaluate('!navigator.onLine')
  self.tap('fileInfo');self.tap('meshFile');self.choose(ppt)
  for prefix,f,ident,expected in [('ppt',ppt,'lab/mol/H2O',self.expected['rows'][0]['sha256']),('glb',glb,'lab/mol/C6H6',self.expected['glb']['sha256'])]:
   if prefix=='glb':self.choose(glb)
   summary=p.locator('.meshHash summary')
   self.tapxy(summary);code=p.locator('.meshHash code');code.wait_for(state='attached')
   def observe(el):
    return el.evaluate("""e=>{
     const r=e.getBoundingClientRect(),a=document.createRange();a.selectNodeContents(e);
     function hit(x,y){const z=document.elementFromPoint(x,y);return z===e||e.contains(z)}
     const lines=[...a.getClientRects()].filter(t=>t.width>1&&t.height>1);
     return {text:e.innerText,box:[r.x,r.y,r.width,r.height],lineCount:lines.length,
      readable:lines.length>0&&lines.every(t=>hit(t.left+1,t.y+t.height/2)&&hit(t.right-1,t.y+t.height/2)&&t.top>=0&&t.bottom<=innerHeight),
      active:document.querySelector('#meshArt')?.dataset.id,zoom:document.querySelector('.meshStage canvas')?.dataset.zoom};
    }""")
   before=observe(code);h=p.locator('.meshStats').bounding_box()
   off=dict(allowed=False)
   if not before['readable']:
    off=self.scroll(code,h['x']+h['width']/2,min(h['y']+h['height']/2,self.env['viewport'][1]-51))
   after=observe(code)
   self.record(prefix+'-digest','手指点按查看 SHA-256。若末行暂不可见，在统计行向上滑动。','全文可见，内容与实际原件相同。手势未改变当前模型或缩放。',dict(before=before,swipe=off,after=after),after['readable']and after['text'].strip()==expected and after['active']==ident and after['zoom']=='1.0000','P2',True)
   self.tapxy(summary);self.tick()
   a=dict(open=p.locator('.meshHash').get_attribute('open'),zoom=self.state()['zoom'],hidden=self.controls()['hidden'])
   self.record(prefix+'-collapse','再次点摘要，收起详情。','同一模型恢复首屏，缩放保持 100%。',a,a['open']is None and a['zoom']==1 and not a['hidden'],'P2',False)
if __name__=='__main__':
 out,kit=map(Path,sys.argv[1:3]);d=read(kit/'课堂索引.json')
 for size in sys.argv[3:]:
  w,h=map(int,size.split('x'))
  run(out,kit/'三维/ChemistryVision-3D.html',kit/d['pptx'],kit/'三维/01-分子/006_苯 · C6H6.glb','scroll-'+size,'chromium',[w,h],Scroll)
