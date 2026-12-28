(()=>{
let serial=0,on=false,zero=0,logs=[],seen=new WeakMap,target=''
const id=e=>{if(!e)return null;if(!seen.has(e))seen.set(e,++serial);return seen.get(e)}
const control=name=>{
 const e=audit.by(name)
 if(!e)return null
 const [x,y,w,h]=audit.box(e),hit=document.elementFromPoint(x+w/2,y+h/2)?.closest('[data-act]')
 return {node:id(e),visible:w*h>0,disabled:e.disabled,hit:hit?.dataset.act,hitNode:id(hit),cls:e.className,text:e.textContent.trim(),at:[x+w/2,y+h/2]}
}
const take=(phase,ev)=>{
 if(!on)return
 let c=document.querySelector('#scene0>canvas:not(.overlay)'),o=ev?.target?.closest('[data-act]')
 logs.push({dt:+(performance.now()-zero).toFixed(2),phase,event:ev?{name:ev.type,client:[ev.clientX,ev.clientY],type:ev.pointerType,target:ev.target.tagName,receiver:o?.dataset.act,receiverNode:id(o),targetConnected:ev.target.isConnected,trusted:ev.isTrusted,cancelled:ev.defaultPrevented}:null,title:audit.by('lib')?.textContent.trim(),stage:id(c?.parentNode),canvas:id(c),projection:c?.parentNode.dataset.projection,projectionButton:control('mv:projection'),measure:control('mv:measure'),model:control(target)})
}
for(const evt of ['click','pointerdown','pointerup','pointercancel']){
 window.addEventListener(evt,e=>take('capture',e),true)
 window.addEventListener(evt,e=>{
  take('bubble',e)
  if(on&&evt==='click'&&e.target.closest('[data-act]')?.dataset.act===target){
   requestAnimationFrame(()=>{take('first RAF');requestAnimationFrame(()=>take('second RAF'))})
  }
 },false)
}
window.listener={
 start:name=>{logs=[];target=name;on=true;zero=performance.now();take('start')},
 take,control,
 stop:()=>{take('stable');on=false;return logs}
}
})()
