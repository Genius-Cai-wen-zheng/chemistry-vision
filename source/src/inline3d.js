// A compact view of the same world-coordinate scene for HTML slides.
// No CSS rotations, screenshots, sprite sheets or frame lookup tables.
import {viewer,linkPair} from './render3d'
import molecules from './models.json'
import {crystals,orbitals,solidModel} from './solid'
import {$,$$,esc,sub,on,btn} from './core'
import './inline3d.css'
const groups={mol:molecules,solid:crystals,cloud:orbitals}
const nudges=['left','right','up','down']
const menu=nudges.map((command,i)=>[command,['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'][i],'向'+['左','右','上','下'][i]+'旋转 15°']).concat([['in','ZoomIn','放大'],['out','ZoomOut','缩小']])
export function inline3d(app,id,options={}){
 const [,kind,first,other]=id.split('/')
 if(!Object.hasOwn(groups,kind))return
 const list=(other?[first,other]:[first]).map(key=>groups[kind].find(d=>d.id===key))
 if(list.some(x=>!x)||other&&(other===first||kind!=='mol'))return
 const mirror=Boolean(other&&first.slice(0,-1)===other.slice(0,-1)&&/[RS]$/.test(first)&&/[RS]$/.test(other))
 const enabled=x=>[true,1,'1'].includes(options[x])
 const pairs=enabled('pairs')&&list.some(x=>['H2O','NH3'].includes(x.id))
 const style=kind==='mol'&&(options.style==='stick'||options.style==='space'&&!pairs)?options.style:'ball'
 let rotating=enabled('spin')&&!matchMedia('(prefers-reduced-motion: reduce)').matches
 const display=d=>d.cloud?d.shape:sub(d.formula)
 const titles=list.map(d=>`<span class="inlineLabel" title="${esc(d.name)}"><b>${esc(display(d))}</b><span>${esc(d.name)}</span></span>`)
 document.body.classList.add('modelOnly')
 app.className='inline3D'+(options.theme==='dark'?' inlineDark':'')+(other?' inlineDouble':'')
 app.dataset.visual=id
 app.innerHTML=`<div class="inlineTop">
 <div class="inlineNames">${titles.join('')}</div>
 ${btn('visualGuide','BookOpen','','ghost','教学参考和来源')+btn('expandModel','Expand','','ghost','打开完整实验室')}
 </div>
 <div class="inlineScenes">${list.map(d=>`<div class="viewport" role="img" aria-label="${esc(d.name+' · 三维模型，可拖动旋转')}"></div>`).join('')}</div>
 ${pairs?'<div class="inlineNote">仅示意水或氨中中心原子的孤电子对'+(list.some(x=>x.id==='CO2')?'，CO₂ 端氧上各两对未画出':'')+'</div>':''}
 <div class="inlineTools">
 <div>${menu.slice(0,4).map(([k,icon,title])=>btn('mini:'+k,icon,'','ghost',title)).join('')}</div>
 <div>${menu.slice(4).map(([k,icon,title])=>btn('mini:'+k,icon,'','ghost',title)).join('')}
 <span class="inlineSpin"></span>${btn('mini:reset','RotateCcw','复位','ghost','停止自转并复位')}</div>
 </div>`
 const views=$$('.viewport',app).map((el,i)=>{
  const d=list[i]
  return viewer(el,d.solid?solidModel(d):d,{style,spin:rotating,labels:enabled('labels'),pairs,axis:true,links:true,perspective:!d.cloud})
 })
 linkPair(views,true,mirror)
 function spin(s){
  rotating=s
  for(const v of views)v.spin(s)
  const slot=$('.inlineSpin',app),wasFocused=slot.contains(document.activeElement)
  slot.innerHTML=btn('mini:toggle',s?'Pause':'Play',s?'暂停':'自转',s?'chosen':'ghost',s?'暂停自转':'开始自转')
  if(wasFocused)$('button',slot).focus({preventScroll:true})
 }
 function control(command){
  if(nudges.includes(command)){spin(false);views[0].nudge(command)}
  if(command==='in'||command==='out')views.forEach(v=>v.zoom(command==='in'?1.18:1/1.18))
  if(command==='toggle')spin(!rotating)
  if(command==='play'||command==='pause')spin(command==='play')
  if(command==='reset'){spin(false);views.forEach(v=>v.reset())}
 }
 // A snapshot is camera data only. It never carries atom positions, radii,
 // connectivity or transforms that can stretch the teaching model by axis.
 const mode=JSON.stringify([style,pairs,enabled('labels')])
 function bounds(){
  return $$('.viewport',app).map(el=>{
   const {x,y,width,height}=el.getBoundingClientRect()
   return {x,y,width,height}
  })
 }
 function capturePose(){
  spin(false)
  return {id,mode,views:views.map(v=>{
   const [q,zoom]=v.pose()
   return {q:q.toArray(),zoom}
  })}
 }
 function restorePose(data){
  if(data?.id!==id||data?.mode!==mode||!Array.isArray(data?.views)||data.views.length!==views.length)return false
  const valid=item=>{
   const q=item?.q,zoom=item?.zoom
   return Array.isArray(q)&&q.length===4&&[0,1,2,3].every(i=>Number.isFinite(q[i]))&&
    Math.abs(Math.hypot(...q)-1)<1e-7&&Number.isFinite(zoom)&&zoom>=.39&&zoom<=3.25
  }
  // Validate every view before mutating either side of a comparison.
  if(!views.every((_,i)=>valid(data.views[i])))return false
  spin(false)
  views.forEach((v,i)=>{
   const {q,zoom}=data.views[i],rot=v.pose()[0].fromArray(q)
   if(Math.abs(rot.lengthSq()-1)>1e-14)rot.normalize()
   v.reset()
   v.restore([rot,zoom],true)
  })
  return true
 }
 spin(rotating)
 on({mini:control})
 return {control,capturePose,restorePose,bounds,destroy(){
  on({mini:undefined})
  views.forEach(v=>v.destroy())
  document.body.classList.remove('modelOnly')
 }}
}
