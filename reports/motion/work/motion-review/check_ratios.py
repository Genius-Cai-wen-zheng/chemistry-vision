"""Browser exercise of the built precipitation scene at every public slider setting."""
from tools.screens import launch,page,url,sync_playwright
from pathlib import Path
import json
js="""()=>{
 const $=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s))
 function seek(q,x){
  const e=$(q);e.value=x;e.dispatchEvent(new Event('input',{bubbles:true}))
  if (+e.value!==x || !e.checkValidity())throw Error(q+' '+x)
 }
 const results=[];
 function state(l,r,k){
  const particles=all('#particlesI g[transform]').map(g=>[g.textContent,...g.getAttribute('transform').slice(10,-1).trim().split(/[, ]+/).map(Number)])
  const type=['Ag⁺','NO₃⁻','Na⁺','Cl⁻']
  const [ag,no,na,cl,solid]=all('.ionTally b').map(e=>+e.textContent.match(/[0-9]+/)[0])
  if (no!==l||na!==r||ag+solid!==l||cl+solid!==r||ag+na!==cl+no||particles.length!==2*l+2*r)throw Error('mass/charge '+[l,r,k])
  if(!k&&solid!==0||k===100&&solid!==Math.min(l,r))throw Error('conversion '+[l,r,k])
  particles.forEach(([label,x,y],i)=>{
   if(label!==type[i<l?0:i<2*l?1:i<2*l+r?2:3]||!(x>=67&&x<=723&&y>=82&&y<=356))throw Error('particle '+[l,r,k,i,label,x,y])
  })
  if(k===100){
   for(let j=0;j<solid;j++)for(let d=0;d<=1;d++){
    const x0=395+49*(j-(solid-1)/2),y0=291+49*d
    const found=particles.filter(([,x,y])=>Math.hypot(x-x0,y-y0)<1e-6)
    if(found.length!==1||found[0][0]!==type[(j+d)%2?3:0])throw Error('crystal '+[l,r,k,j,d])
   }
  }
  return {particles,solid}
 }
 for(let l=1;l<=5;l++)for(let r=1;r<=5;r++){
  seek('#ag',l);seek('#cl',r)
  if(+$('#mixProgress').value!==0)throw Error('refresh')
  let old, min=1000,max=0, formed=0, increments=[]
  for(let k=0;k<=100;k++){
   seek('#mixProgress',k)
   const {particles,solid}=state(l,r,k)
   if(solid<formed)throw Error('conversion regression')
   if(solid>formed)increments.push([k,solid])
   formed=solid
   particles.forEach(([,x,y],i)=>{
     for(let j=0;j<i;j++)min=Math.min(min,Math.hypot(x-particles[j][1],y-particles[j][2]))
     if(old)max=Math.max(max,Math.hypot(x-old[i][1],y-old[i][2]))
   })
   old=particles
  }
  if(!(min>48.99&&max<10))throw Error('geometry '+[l,r,min,max])
  const end=JSON.stringify(state(l,r,100))
  $('[data-act=mixHide]').click()
  if(all('#particlesI>g[opacity]').filter(e=>+e.getAttribute('opacity')<1).length!==l+r||JSON.stringify(state(l,r,100))!==end)throw Error('fading')
  $('[data-act=mixReset]').click();state(l,r,0)
  if(+$('#mixProgress').value!==0)throw Error('reset')
  seek('#mixProgress',100)
  if(JSON.stringify(state(l,r,100))!==end)throw Error('seek')
  results.push({l,r,min,max,increments})
 }
 return results
}"""
with sync_playwright() as p:
 b=launch(p,False);t=page(b);errors=[]
 t.on('pageerror',lambda e:errors.append(str(e)))
 t.goto(url+'#demos/ions');t.wait_for_selector('#mixProgress')
 res=t.evaluate(js)
 assert len(res)==25 and not errors
 Path('work/motion-review/ion-browser.json').write_text(json.dumps(res,indent=1))
 print('Checked 25 ratios x 101 slider positions plus fade and reset. Minimum center distance',min(s['min'] for s in res),'maximum movement per 1%',max(s['max']for s in res))
 b.close()
