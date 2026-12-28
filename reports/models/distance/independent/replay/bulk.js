(()=>{
const raf=()=>new Promise(r=>requestAnimationFrame(r))
const scene=()=>document.querySelector('#scene0>canvas:not(.overlay)')
const e=a=>audit.by(a), fire=a=>{let b=e(a);if(!b||b.disabled)throw new Error("Missing or disabled UI "+a);b.click()}
const extract=(canvas,mode)=>{
 const c=canvas,w=c.width,h=c.height,d=c.getContext('2d').getImageData(0,0,w,h).data
 let minx=w,maxx=-1,miny=h,maxy=-1,num=0,hash=0,flags=[],previous=0,at=0
 const emit=n=>{while(n>=128){flags.push((n&127)|128);n>>>=7}flags.push(n)}
 for(let i=0,j=3;j<d.length;i++,j+=4){
  const now=d[j]>>7
  if(mode&&previous!==now){emit(i-at);at=i;previous=now}
  if(!now)continue
  let x=i%w,y=(i/w)|0;minx=Math.min(x,minx);maxx=Math.max(x,maxx);miny=Math.min(y,miny);maxy=Math.max(y,maxy)
  hash=(Math.imul(hash,31)+i+((d[j-3]<<16)+(d[j-2]<<8)+d[j-1]))|0;num++
 }
 let rle
 if(mode){emit(w*h-at);let str='';for(let n=0;n<flags.length;n+=8192)str+=String.fromCharCode(...flags.slice(n,n+8192));rle=btoa(str)}
 return {w,h,bounds:[minx,miny,maxx+1,maxy+1],num,hash,rle,box:audit.box(c),proj:c.parentNode.dataset.projection,raw:d}
}
const settled=async()=>{
 let last='',count=0
 for(let j=0;j<115;j++){
  await raf();let c=scene();if(!c)continue
  let x=extract(c,false),key=[x.w,x.h,x.num,x.hash].join(':')
  if(x.num&&key===last){if(++count>=2)return j+1}
  else count=0
  last=key
 }
 throw new Error('viewport did not stabilize')
}
const text=()=>document.body.innerText.split(/分子库|晶体与离子库/)[0].trim()
const capture=async(mask=true)=>{
 let nframes=await settled(),c=scene(),v=extract(c,mask),d=v.raw;delete v.raw
 let sha=[...new Uint8Array(await crypto.subtle.digest('SHA-256',d))].map(v=>v.toString(16).padStart(2,'0')).join('')
 let overlay=document.querySelector('#scene0>canvas.overlay')
 const events=audit.events.splice(0).filter(v=>v[0]==='pointerdown')
 audit.history.splice(0)
 return {...v,nframes,sha,ink:audit.inks.get(overlay)||[],txt:text(),buttons:['front','side','back'].map(d=>{const b=e('angleLook:'+d);return b?[b.innerText,audit.hit(b),!!b.disabled]:null}),events}
}
const setup=async key=>{
 let [kind,id]=key.split('/');if(!e('model:'+id)){fire('domain:'+kind);await raf()}
 const previous=scene()
 fire('model:'+id);await raf()
 for(let n=0;n<6&&scene()===previous;n++)await raf()
 if(!scene())throw new Error('active canvas missing')
 if(e('clearPick'))fire('clearPick')
 if(scene().parentNode.dataset.projection!=='orthographic')fire('mv:projection')
 if(!e('mv:measure').classList.contains('chosen'))fire('mv:measure')
 await settled();let v=extract(scene(),false);delete v.raw
 return {...v,title:e('lib')?.innerText,model:e('model:'+id)?.innerText}
}
window.bulk={capture,settled,extract,setup,fire,text}
})()
