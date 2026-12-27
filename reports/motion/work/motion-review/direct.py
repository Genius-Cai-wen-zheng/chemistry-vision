"""Decoded video vs independent glyph masks, projected radii and guide lines.
The 5x text montage tests all individual readings against a fresh rendering.
The atom glyphs, bond and cursor tests use only the independent geometry."""
from decode import data,ref,folder,frames
from tools.films import clock,configure
from tools.screens import launch,sync_playwright,page
import numpy as np
import json,sys,io,base64
from PIL import Image
prepare="""() => {
 const src=document.querySelector('#app')
 const field=document.createElement('div')
 field.style.cssText='position:fixed;inset:0;background:#fff;z-index:100000'
 window.scenes=[]
 for(let i=0;i<5;i++){
  const cap=document.createElement('div')
  cap.style.cssText='position:absolute;left:0;top:'+i*160+'px;width:1440px;height:160px;overflow:hidden'
  const copy=src.cloneNode(true)
  copy.style.cssText='position:absolute;left:0;top:-512px'
  cap.append(copy);field.append(cap);scenes.push(copy)
 }
 document.body.append(field)
 return scenes.map(k=>k.querySelector('#trajClock').getBoundingClientRect().top)
}"""
create="""({rows,proj})=>{
 const cv=document.createElement('canvas')
 cv.width=64;cv.height=42
 const c=cv.getContext('2d',{willReadFrequently:true});c.textAlign='center';c.textBaseline='middle'
 return rows.map((values,i)=>{
   const node=scenes[i]
   ;['#trajClock','#trajState','#distCl','#distH','#potE','#kinE','#allE'].forEach((q,j)=>node.querySelector(q).textContent=values[j])
   return proj[i].map(([x,y,r],j)=>{
     const x0=Math.round(x)-32,y0=Math.round(y)-21
     const s=['Cl','H(A)','H(B)'][j]
     const draw=t=>{
       c.clearRect(0,0,64,42);c.font='bold '+Math.min(25,Math.max(12,.59*r))+'px "Segoe UI",Arial,sans-serif'
       if(t)c.fillText(t,x-x0,y-y0)
       return c.getImageData(0,0,64,42).data
     }
     const a=draw(s),b=draw(j===0?'':j===1?'H(B)':'H(A)')
     let yes=[],no=[]
     for(let k=3;k<a.length;k+=4){
       if(a[k]>215&&b[k]<40)yes.push(k>>2)
       if(b[k]>215&&a[k]<40)no.push(k>>2)
     }
     return [x0,y0,yes,no]
   })
 })
}"""
def audit(b,slug,a,key,meta,f):
 j=int(slug[-1]) if slug[-1].isdigit() else 0
 mode=ref['modes'][j];q=np.array(mode['frames'])[:,:6].reshape(-1,3,2)
 n=len(q);selector=a['id'][6:];pre=meta['preroll']
 assert meta['frames'][0][0].startswith('模拟时间')
 t=page(b,1440,810);t.add_init_script(clock);configure(t,selector)
 cdp=t.context.new_cdp_session(t)
 offsets=t.evaluate(prepare)
 assert all(abs(z-19.046875-160*i)<.001 for i,z in enumerate(offsets)),offsets
 yref=[0,-.28,0,0,1.69][j]
 s=min(.464*1332/(2.77+.52),425*.46/max(1.08,[.42,.91,.42,.42,1.96][j]+.52))
 projection=(q-[-2.34,yref])*[s,-s]+[666,212.5]
 rad=np.array([.49,.26,.26])*s
 proj=np.dstack((projection,np.broadcast_to(rad,(n,3))))
 assert (projection-rad[None,:,None]>0).all() and (projection+rad[None,:,None]<[1332,425]).all()
 theta=np.arange(.23,3,.12)
 circle=np.stack((np.cos(theta),np.sin(theta)),1)
 warnings=[];record=[]
 for z,actual in enumerate(frames(f,True)):
  i=z-pre
  if not 0<=i<n:continue
  if i%5==0:
   masks=t.evaluate(create,{'rows':meta['frames'][i:i+5],'proj':proj[i:i+5].tolist()})
   jpg=base64.b64decode(cdp.send('Page.captureScreenshot',dict(format='jpeg',quality=97,fromSurface=True,captureBeyondViewport=False,optimizeForSpeed=True))['data'])
   expected=np.asarray(Image.open(io.BytesIO(jpg)).convert('L'),dtype='i2')
  y0=i%5*160+15
  delta=np.abs(expected[y0:y0+140,65:1373]-actual[527:667,65:1373])
  qa={'highErr':int((delta>=45).sum()),'maxErr':int(delta.max()),'absMean':float(delta.mean())}
  if qa['maxErr']>75 or qa['highErr']>35:
   warnings.append((i,'text',qa['maxErr'],qa['highErr']))
   if len(warnings)==1:
    Image.fromarray(np.vstack([expected[y0:y0+140].astype('u1'),actual[527:667]])).save(folder/(slug+'-direct-warning.png'))
  cursor=np.maximum(0,195-actual[673:726].astype('i2')).sum(axis=0)
  ink=np.where(cursor>2200)[0]
  qa['cursorErr']=float(abs(np.average(ink+.5,weights=cursor[ink])-(97.1875+1245.625*(8+730*i/(n-1))/746)))
  if qa['cursorErr']>.75:warnings.append((i,'cursorErr',qa['cursorErr']))
  centers=projection[i]+[54,100]
  for k,(x,y,glyph,other) in enumerate(masks[i%5]):
   name=['Cl','H(A)','H(B)'][k]
   patch=actual[y+100:y+142,x+54:x+118].ravel()
   black=float(patch[glyph].mean())
   qa[name+'ink']=black
   if black>90:warnings.append((i,'faint',name,black))
   if other:
    gap=float(patch[other].mean()-black);qa[name+'IDgap']=gap
    if gap<35:warnings.append((i,'identity',name,gap))
   def brightness(delta):
    v=(centers[k]+circle*(rad[k]+delta)).astype('i4')
    return actual[v[:,1],v[:,0]].astype('i2')
   # A lower arc of surface shading should terminate at the predicted radius.
   edge=float(np.median(brightness(3)-brightness(-3)));qa[name+'edge']=edge
   if edge<30:warnings.append((i,'edge',name,edge))
  d=np.linalg.norm(q[i,1]-q[i,2]);dh=np.linalg.norm(q[i,0]-q[i,1])
  lim=lambda x:min(1,max(0,x))
  guide=[lim((1.04-d)/.22),lim((d-1.04)/.36)*lim((1.55-dh)/.18)]
  for k,(aidx,bidx) in enumerate([(1,2),(0,1)]):
   x,y=((centers[aidx]+centers[bidx])/2).astype('i4')
   level=float(actual[y-1:y+2,x-1:x+2].mean())
   if guide[k]>.6 and level>204:warnings.append((i,'missing rod',k,level))
   if guide[k]==0 and level<215:warnings.append((i,'extra rod',k,level))
  record.append(qa)
 t.close()
 assert len(record)==n
 limits={key:[min(q[key]for q in record),max(q[key]for q in record)]for key in record[0]}
 out={'limits':limits,'warnings':warnings,'metrics':record}
 (folder/(slug+'.direct.json')).write_text(json.dumps(out,ensure_ascii=False))
 print(slug,n,limits,len(warnings),warnings[:3],flush=True)
if __name__=='__main__':
 with sync_playwright() as p:
  b=launch(p,False)
  for item in data():
   if not item[0].startswith('motion') or len(sys.argv)>1 and item[0]not in sys.argv[1:]:continue
   audit(b,*item)
  b.close()
