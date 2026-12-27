"""Compare every decoded dynamic frame against a fresh browser playback.
Coordinates checked separately against the model and observed atom ink."""
from decode import data,ref,folder,frames
from tools.screens import launch,page,sync_playwright
from tools.films import configure,clock,animations
import json,base64,io,sys,math,statistics
import numpy as np
from PIL import Image,ImageChops
logscript="""(()=>{
const p=CanvasRenderingContext2D.prototype,text=p.fillText;
window.labels=[];
p.fillText=function(s,x,y,...r){
 if(this.canvas.classList.contains('overlay'))labels.push([s,x,y,this.font])
 return text.call(this,s,x,y,...r)
}
})()"""
framejs="""([i,isMotion,duration])=>{
 const $=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)]
 const texts=q=>$$(q).map(e=>e.textContent)
 if(isMotion){
  const v=$('#trajAt');v.value=i;v.dispatchEvent(new Event('input',{bubbles:true}));
  labels.length=0;tickFilm(1000/48)
  const text=['#trajClock','#trajState','#distCl','#distH','#potE','#kinE','#allE'].map(q=>$(q).textContent)
  const cv=$('.overlay'),ctx=cv.getContext('2d')
  const alter=document.createElement('canvas');alter.width=64;alter.height=42
  const c=alter.getContext('2d');c.fillStyle='#23344b';c.textBaseline='middle';c.textAlign='center'
  const masks=labels.map(([s,x,y,font])=>{
    const x0=Math.round(x)-32, y0=Math.round(y)-21
    const a=ctx.getImageData(x0,y0,64,42).data
    c.clearRect(0,0,64,42);c.font=font
    if(s!=='Cl')c.fillText(s==='H(A)'?'H(B)':'H(A)',x-x0,y-y0)
    const b=c.getImageData(0,0,64,42).data
    let yes=[],no=[]
    for(let j=3;j<a.length;j+=4){
      if(a[j]>215&&b[j]<40)yes.push(j>>2)
      if(b[j]>215&&a[j]<40)no.push(j>>2)
    }
    return [s,x,y,x0+54,y0+100,yes,no]
  })
  return {masks,text}
 }
 tickFilm(!i?0:1000/24+(duration&&i===24*duration?1e-7:0))
 const points=sel=>$$(sel).map(n=>[+n.getAttribute('cx'),+n.getAttribute('cy')])
 return {text:[!$('.dFoot').textContent.includes('暂停'),$('.readouts,.cellData,.ionTally')?.innerText||'', $('#pHAmount,#mixProgress')?.value||''],
  values:texts('.readouts b,.amounts small,.cellData b,.ionTally b'),
  circles:points('#eqdots circle,#phDot circle,#flow>circle'),
  label:$('#mixLabels')?.textContent,
  tokens:$$('#particlesI g[transform],#flow g[transform]').map(n=>[n.textContent,...n.getAttribute('transform').slice(10,-1).split(' ').map(Number)]),
  fill:$('#liquidPH')?.getAttribute('fill'),extents:$$('#an,#ca').map(n=>+n.getAttribute('width')),
  visibility:$('#bath1')?.getAttribute('fill-opacity'),swatch:$('#swatchPH')?.innerText}
}"""
def movie_check(b,slug,a,k,meta,f):
 m=slug.startswith('motion');j=int(slug[-1]) if m and slug[-1].isdigit() else 0
 scenario=ref['modes'][j];key=a['id'][6:]
 t=page(b,1440,810);t.add_init_script(clock);t.add_init_script(logscript)
 configure(t,key);cdp=t.context.new_cdp_session(t)
 if not m:t.evaluate("btn=>document.querySelector('[data-act='+btn+']').click()",animations[key][3])
 else:assert t.evaluate("document.querySelector('.trajectory').dataset.engine")=='WebGL'
 n=len(meta['frames']);p=meta['preroll']
 qa=[];truth=[];warn=[]
 for z,arr in enumerate(frames(f,True)):
  i=z-p
  if not 0<=i<n:continue
  probe=t.evaluate(framejs,[i,m,animations[key][-1]])
  assert probe['text']==meta['frames'][i],(i,probe['text'],meta['frames'][i])
  raw=cdp.send('Page.captureScreenshot',dict(format='jpeg',quality=97,fromSurface=True,captureBeyondViewport=False,optimizeForSpeed=True))['data']
  original=Image.open(io.BytesIO(base64.b64decode(raw))).convert('L')
  diff=ImageChops.difference(original,Image.fromarray(arr))
  h=np.asarray(diff.histogram());d=int(h[50:].sum());dmax=int(np.nonzero(h)[0][-1])
  total=int(h@np.arange(256));metric=dict(diff50=d,maxdiff=dmax,mae=total/arr.size)
  if d>25:warn.append((i,'diff',d))
  if m:
   labels=probe['masks'];assert [x[0]for x in labels]==['Cl','H(A)','H(B)']
   fit=[.42,.91,.42,.42,1.96][j];offset=[0,-.28,0,0,1.69][j]
   scale=min(1332*.464/(2.77+.52),425*.46/max(fit+.52,1.08))
   F=scenario['frames'][i]
   for aidx,(sym,x,y,x0,y0,yes,no)in enumerate(labels):
    xwant=1332/2+(F[2*aidx]+2.34)*scale;ywant=425/2-(F[2*aidx+1]-offset)*scale
    assert abs(x-xwant)<1e-6 and abs(y-ywant)<1e-6,(i,sym,x,y,xwant,ywant)
    radius=scale*(.49 if aidx==0 else .26)
    assert radius<x<1332-radius and radius<y<425-radius
    patch=arr[y0:y0+42,x0:x0+64].ravel()
    assert len(yes)>0
    ink=np.mean(patch[yes]);metric[sym+'ink']=float(ink)
    if aidx:
     assert no
     gain=np.mean(patch[no])-ink;metric[sym+'IDgap']=float(gain)
     if gain<35:warn.append((i,sym,'id',round(float(gain),2)))
    if ink>90:warn.append((i,sym,'ink',float(ink)))
   # Position of the vertical energy-plot cursor independent of browser DOM.
   darkness=np.maximum(0,195-arr[673:726].astype('i2')).sum(axis=0)
   valid=np.where(darkness>2200)[0]
   xcur=np.average(valid+.5,weights=darkness[valid])
   metric['cursorPx']=float(abs(xcur-(97.1875+1245.625*(8+730*i/(n-1))/746)))
   if metric['cursorPx']>.75:warn.append((i,'cursor',metric['cursorPx']))
   metric['readoutsDiff45']=sum(diff.crop((65,527,1373,667)).histogram()[45:])
   if metric['readoutsDiff45']>5:warn.append((i,'text',metric['readoutsDiff45']))
  else:truth.append(probe)
  qa.append(metric)
  if i%180==0:print(slug,i,metric,'warnings',len(warn),flush=True)
 t.close()
 summary={k:[min(a[k]for a in qa),max(a[k]for a in qa)]for k in qa[0]}
 print(slug,'n',len(qa),summary,'warn',len(warn),warn[:4],flush=True)
 (folder/(slug+'.pixels.json')).write_text(json.dumps(dict(metrics=qa,limits=summary,warnings=warn,states=truth),ensure_ascii=False))
 assert len(qa)==n
if __name__=='__main__':
 with sync_playwright() as p:
  b=launch(p)
  for item in data():
   if len(sys.argv)>1 and item[0]not in sys.argv[1:]:continue
   movie_check(b,*item)
  b.close()
