(()=>{
const q=s=>document.querySelector(s),qa=s=>[...document.querySelectorAll(s)],by=a=>q('[data-act="'+a+'"]')
const history=[],inks=new WeakMap,events=[],canvas0=()=>q('.viewport > canvas:not(.overlay)')
for(const e of ['pointerdown','pointerup','pointercancel','lostpointercapture','click']) addEventListener(e,ev=>events.push([ev.type,ev.pointerType,Math.round(ev.clientX),Math.round(ev.clientY),ev.target.closest('[data-act]')?.dataset.act||ev.target.tagName,ev.isTrusted]),true)
const p=CanvasRenderingContext2D.prototype
for(const k of ['clearRect','fillText','arc']){
 const f=p[k];p[k]=function(...args){
  if(this.canvas.classList.contains('overlay')){
   let log=inks.get(this.canvas)||[]
   if(k==='clearRect'){if(log.length){history.push(log);while(history.length>80)history.shift()}log=[]}
   else if(k==='fillText'||k==='arc')log.push([k,...args.slice(0,3)])
   inks.set(this.canvas,log)
  }
  return f.apply(this,args)
 }
}
const box=e=>{if(!e)return null;let {x,y,width,height}=e.getBoundingClientRect();return [x,y,width,height]}
const hit=e=>{if(!e)return null;let[x,y,w,h]=box(e);return !!(w*h)&&e.contains(document.elementFromPoint(x+w/2,y+h/2))}
const read=(c,full=false)=>{
 const {width:w,height:h}=c,dat=c.getContext('2d').getImageData(0,0,w,h),d=dat.data
 let minx=w,maxx=-1,miny=h,maxy=-1,num=0,hash=0
 for(let i=3;i<d.length;i+=4)if(d[i]>=128){
  let x=(i>>2)%w,y=((i>>2)/w)|0;minx=Math.min(x,minx);maxx=Math.max(x,maxx);miny=Math.min(y,miny);maxy=Math.max(y,maxy)
  hash=(Math.imul(hash,31)+i+((d[i-3]<<16)+(d[i-2]<<8)+d[i-1]))|0;num++
 }
 return {w,h,num,hash,box:box(c),bounds:[minx,miny,maxx+1,maxy+1],png:full?c.toDataURL():null,proj:c.parentNode.dataset.projection,src:c.parentNode.dataset.pipeline}
}
const buttons=()=>Object.fromEntries(qa('[data-act]').filter(a=>/^(angleLook:|clearPick|syncPair|mv:|domain:|repeat:)/.test(a.dataset.act)).map(a=>[a.dataset.act,[a.innerText,a.className,!!a.disabled,box(a),hit(a),a.title]]))
const shot=(full=false)=>({t:performance.now(),vw:innerWidth,vh:innerHeight,txt:document.body.innerText.split(/分子库|晶体与离子库/)[0].trim(),controls:buttons(),models:qa('.viewport>canvas:not(.overlay)').map(c=>read(c,full)),ink:qa('.viewport>canvas.overlay').map(c=>[c.width,c.height,inks.get(c)||[]]),events:events.splice(0),history:history.splice(0)})
window.audit={by,box,hit,read,shot,inks,events,history}
})()
