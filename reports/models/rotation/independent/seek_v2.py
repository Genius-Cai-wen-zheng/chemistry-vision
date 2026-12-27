import json, hashlib, base64, subprocess,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
import numpy as np
P=Path(sys.argv[2] if len(sys.argv)>2 else 'output/Rotation-check.html').resolve()
Fx='firefox' in sys.argv[1]
out=Path('work/rot-independent')
key='lab/mol/NH3'
mediaKey=next(q['key']for q in json.load(open('dist/data/library.json'))['assets'] if q['id']==key)
media=Path('dist/data/media')/(mediaKey+'.mp4')
cmd=['ffmpeg','-nostdin','-v','error','-threads','1','-filter_threads','1','-i',media,'-vf','extractplanes=y,scale=96:96:flags=area','-pix_fmt','gray','-fps_mode','passthrough','-an','-f','rawvideo','pipe:1']
Y=np.frombuffer(subprocess.check_output(cmd),np.uint8).reshape(192,96*96).astype(np.int16)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
with sync_playwright()as pw:
 b=pw.firefox.launch(headless=True) if Fx else pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-webgl','--disable-background-networking'])
 page=b.new_page(viewport={'width':1280,'height':720},has_touch=True)
 page.context.set_offline(True)
 url=P.as_uri() if Fx else 'https://offline.invalid/test.html'
 page.context.route('http**://**/*',lambda r:r.fulfill(path=P,content_type='text/html; charset=utf-8') if r.request.url==url else r.abort())
 page.on('pageerror',lambda e:print('error',e))
 page.on('console',lambda m:print(m.type,m.text[:100]) if m.type=='error' else None)
 page.goto(url+'#'+key)
 page.wait_for_function("()=>document.querySelector('video').readyState>=2&&!document.querySelector('video').seeking",timeout=10000)
 page.evaluate("""() => {
    let v=document.querySelector('video'),p=document.querySelector('#pair'),obj=document.querySelector('#object')
    window.caps=[]
    let t=document.createElement('canvas'); t.width=t.height=96
    let ctx=t.getContext('2d',{willReadFrequently:true});ctx.imageSmoothingQuality='high'
    window.capture=(target,mode)=>{
      ctx.drawImage(target,0,0,96,96)
      let pixels=ctx.getImageData(0,0,96,96).data, y=''
      for(let k=0;k<pixels.length;k+=4)y+=String.fromCharCode(Math.round(16+219/255*(pixels[k]*.2126+pixels[k+1]*.7152+pixels[k+2]*.0722)))
      let layer=document.querySelector('#locating'),css=getComputedStyle(layer),l=layer.getBoundingClientRect(),b=v.getBoundingClientRect(),covered=css.display!=='none'&&css.visibility==='visible'&&css.opacity==='1'&&l.left<=b.left&&l.right>=b.right&&l.top<=b.top&&l.bottom>=b.bottom
      window.caps.push({covered,background:css.backgroundColor,number:+document.querySelector('#time').innerText.split(' ')[0]-1,ts:Math.round(performance.now()),mode,frame:+obj.dataset.frame,when:v.currentTime,seeking:v.seeking,ready:v.readyState,status:document.querySelector('#status').textContent,y:btoa(y)})
    }
    let draw=CanvasRenderingContext2D.prototype.drawImage
    CanvasRenderingContext2D.prototype.drawImage=function(...args){const res=draw.apply(this,args); if(this.canvas.id==='pair')capture(p,args[0].constructor.name);return res}
    window.check=()=>capture(p.hidden?v:p,p.hidden?'video':'canvas')
    window.jump=n=>{let s=document.querySelector('#seek');s.value=n;s.dispatchEvent(new Event('input',{bubbles:true}))}
 }""")
 results=dict(version=b.version,sha256=digest(P),mp4=digest(media),url=url,trials={})
 def read(mode):
  data=page.evaluate('window.caps.splice(0)')
  for q in data:
   y=np.frombuffer(base64.b64decode(q.pop('y')),np.uint8)
   mae=np.abs(Y-y[None,:]).mean(1)
   q.update(actual=int(mae.argmin()),minErr=round(float(mae.min()),3),desiredErr=round(float(mae[q['frame']]),3))
  results['trials'][mode]=data
  wrong=[q for q in data if not q['covered'] and (q['actual']!=q['frame'] or q['number']!=q['frame'])]
  print(mode,len(data),sum(q['covered'] for q in data),len(wrong),wrong[:2],data[-1]if data else None,flush=True)
  (out/('seeks'+(sys.argv[1] if len(sys.argv)>1 else '')+'.json')).write_text(json.dumps(results,ensure_ascii=False,indent=1))
 page.evaluate("""async()=>{check();for(let i of [186,47,93,110,45,156,35,28,170,68,101,30]){jump(i);await new Promise(requestAnimationFrame);check()}for(let i=0;i<14;i++){await new Promise(requestAnimationFrame);check()}}""")
 page.wait_for_function("()=>document.querySelector('#locating').hidden&&document.querySelector('#pair').hidden")
 page.evaluate('check()')
 read('scrub')
 page.evaluate("""async()=>{for(let i of [6,151,23,172]){jump(i);document.querySelector('#play').click();for(let j=0;j<7;j++){await new Promise(requestAnimationFrame);check()}document.querySelector('#play').click();await new Promise(requestAnimationFrame);check()}}""")
 page.wait_for_function("()=>document.querySelector('#locating').hidden&&document.querySelector('#pair').hidden")
 page.evaluate('check()')
 read('race')
 for mode in ['pts','native','clock']:
  if mode=='native':page.evaluate("Object.defineProperty(window,'VideoDecoder',{value:undefined});true")
  if mode=='clock':page.evaluate("Object.defineProperty(document.querySelector('video'),'requestVideoFrameCallback',{value:undefined});true")
  page.evaluate('jump(154)')
  page.wait_for_function("()=>!document.querySelector('video').seeking&&document.querySelector('video').readyState>=2")
  page.locator('#play').click()
  page.wait_for_function("()=>document.querySelector('#play').textContent==='重播'",timeout=15000)
  page.wait_for_function("()=>!document.querySelector('video').seeking&&document.querySelector('video').readyState>=2")
  page.wait_for_function("()=>document.querySelector('#locating').hidden&&document.querySelector('#pair').hidden")
  page.evaluate('check()')
  read(mode)
 b.close()
