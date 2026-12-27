"""Capture every molecule, pair and crystal/orbital in the built UI."""
from screens import *
import json, math, io, os, re, time
from PIL import ImageDraw, ImageChops, ImageStat
from collections import Counter
name=os.environ.get('OUT','modelsweb')
out=Path('work')/name;out.mkdir(exist_ok=True)
library=json.loads(Path('dist/data/library.json').read_text())
gpu=not os.getenv('CPU')
shots=[a for a in library['assets']if a['id'].startswith('lab/')]
w,h=map(int,[os.environ.get('W',1366),os.environ.get('H',768)])
if 'SAMPLE' in os.environ:
 shots=[x for x in shots if x['id'].split('/')[2] in os.getenv('SAMPLE').split()]
errors=[];states=Counter()
with sync_playwright() as p:
 b=launch(p,gpu)
 pg=page(b,w,h,force_webgl=gpu)
 target=''
 pg.set_default_timeout(45000)
 pg.on('pageerror',lambda e: errors.append((target,str(e))))
 pg.on('console',lambda m: errors.append((target,m.text[:240]))if m.type=='error'else None)
 galleries=[];rows=[]
 for i,a in enumerate(shots):
  target=a['id'];rel=target[4:].replace('/','-')
  started=time.perf_counter()
  pg.goto(url+'#'+target)
  pg.wait_for_function('''([id,n])=>decodeURIComponent(location.hash)==='#'+id&&document.querySelectorAll('.screenArea .viewport[data-engine]').length===n&&document.querySelector('.thumbScroll .current')?.dataset.act==='model:'+id.split('/')[2]''',arg=[target,2 if a['kind']=='compare'else 1])
  pg.evaluate("()=>new Promise(res=>requestAnimationFrame(()=>requestAnimationFrame(res)))")
  stats=pg.evaluate("""()=>{const $=k=>document.querySelector(k),box=k=>$(k)?.getBoundingClientRect(),visible=t=> t?.width>0&&t.height>0,over=(a,b)=>visible(a)&&visible(b)&&a.x<b.right-3&&a.right>b.x+3&&a.y<b.bottom-3&&a.bottom>b.y+3
   const issues=[]
   for(const [i,j] of [['.double small','.legend'],['.double small','.hint'],['.screenHead .viewTitle','#mode'],['.double .viewTitle','#mode'],['.legend','.hint'],['#tools','.legend']])if(over(box(i),box(j)))issues.push(i+' '+j)
   for(const sel of ['.infoRows','.sideBody','.screenHead','.screenArea','.legend','.stage','.viewTitle','#tools','.libitem']){
    for(const el of document.querySelectorAll(sel))if(el.scrollWidth>el.clientWidth+4)issues.push('overflow '+sel+' '+el.scrollWidth+'/'+el.clientWidth)
   }
   const vals=[...document.querySelectorAll('.screenArea .viewport')].map(el=>{
    const c=el.querySelector('canvas'),t=document.createElement('canvas');t.width=128;t.height=96
    const cx=t.getContext('2d');cx.drawImage(c,0,0,128,96)
    const pix=cx.getImageData(0,0,128,96).data
    let count=0,clip=0;for(let k=3;k<pix.length;k+=4)if(pix[k]>8){count++;let i=(k-3)/4;if(i<128||i>=128*95||i%128===0||i%128===127)clip++}
    return [el.dataset.engine,count,clip]
   })
   if(document.documentElement.scrollWidth>innerWidth+2)issues.push('document horizontal overflow')
   return {issues,vals}
  }""")
  for engine,count,clip in stats['vals']:
   states[engine]+=1
   if engine!=('WebGL'if gpu else 'Canvas')or count<40 or clip>12:errors.append((target,'render',engine,count,clip))
  if stats['issues']:errors.append((target,stats['issues']))
  box=pg.locator('.screenArea').bounding_box()
  rows.append(dict(id=target,ms=round((time.perf_counter()-started)*1000),**stats))
  if i%10==9 or i==len(shots)-1:
   (out/'progress.json').write_text(json.dumps(dict(engine=states,n=len(rows),size=[w,h],errors=errors,rows=rows),ensure_ascii=False))
  if not gpu and not os.getenv('SHOTS'):continue
  raw=pg.screenshot(clip=box,timeout=45000)
  im=Image.open(io.BytesIO(raw)).convert('RGB')
  im.save(out/(rel+'.jpg'),quality=92)
  if i%30==0:
   gallery=Image.new('RGB',(270*5,160*6),'white')
   galleries.append(gallery)
   dr=ImageDraw.Draw(gallery)
  im.thumbnail((265,131));x=(i%30)%5*270;y=(i%30)//5*160
  gallery.paste(im,(x+(270-im.width)//2,y));dr.text((x+10,y+134),str(i+1)+' '+a['id'][4:],fill='black')
  if i%10==0:print(i,target,stats,flush=True)
  if i%30==29 or i==len(shots)-1:gallery.save(out/('review-%d.jpg'%(i//30)),quality=91)
 b.close()
 print('errors',len(errors),str(errors)[:1400],flush=True)
 (out/'verify.json').write_text(json.dumps(dict(engine=states,n=len(shots),size=[w,h],errors=errors,rows=rows),ensure_ascii=False,indent=2))
