// Portable experiment reached directly from any teacher-designed resource.
import './app.css'
import {applyTeacher,showLectern,resetState} from './study'
import './stage.css'
import {lab} from './lab'
import {inline3d} from './inline3d'
import evidence from './evidence.json'
import {demos} from './demos'
import {board} from './board'
import {table} from './table'
import {explore} from './explore'
import {ink} from './ink'
import {parseSource,sourcePaper,placeImage} from './refs'
import {$,esc,btn,modal,toast,books,on,run,go,close} from './core'
import './large.css'
const {asset,images,teacher,states}=JSON.parse($('#visual-data').textContent)
applyTeacher(teacher)
const app=$('#app'),bar=$('#visual-controls')
const engines={lab,demos,board,table,explore}
document.title=(teacher?.revision.input.content.title||asset.name)+' · 化学视界'
let cleanup,closePage,active='',mini,expanded=false,ownedFullscreen=false
const canInline=asset.id.startsWith('lab/')
let inlineOptions=canInline&&/^#model(?:\?|$)/.test(location.hash)?Object.fromEntries(new URLSearchParams(location.hash.slice(6))):null
function tell(event,extra={}){
 if(parent!==window)parent.postMessage({type:'chemistry-vision/v1',event,...extra},'*')
}
function clear(){
 close();ink.end();cleanup?.();cleanup=null;mini=null;closePage?.();closePage=null
 document.body.classList.remove('focusMode')
 app.innerHTML='';app.scrollTop=0;app.scrollLeft=0
}
function controls(){
 if(mini)return
 const same=active===asset.id||active==='study'&&asset.id==='study'
 const secondary=active.startsWith('lab/')&&!same
 const heading=secondary?Array.from(app.querySelectorAll('.viewTitle b'),t=>t.textContent).join(' 与 '):active==='study'&&teacher?teacher.revision.input.content.title:asset.name
 document.title=(heading||asset.name)+' · 化学视界'
 bar.innerHTML=`<div class="row gapSmall flex">
  ${expanded?btn('collapseModel','ArrowLeft','回到模型','chosen'):btn('initial',same?'RotateCcw':'ArrowLeft',same?'复位':'回到演示','chosen')}
  <b class="truncate">${teacher?.status?esc(teacher.status)+'预览　·　':''}${esc(heading||asset.name)}</b>
 </div><div class="row gapSmall">
  ${(teacher&&active!=='study'?btn('studyCard','Notebook','讲解卡','chosen'):'')+btn('visualGuide','BookOpen',secondary?'原课参考':'教学参考','ghost')+btn('ink','PenLine','批注','ghost')+btn('full',document.fullscreenElement?'Minimize':'Maximize','','ghost','全屏')}
 </div>`
}
function demo(...route){
 if(!Object.hasOwn(engines,route[0])){toast('请在化学视界完整版中打开此栏目');return}
 clear();active=route.join('/')
 app.className=route[0]
 cleanup=engines[route[0]](...route.slice(1))
 controls()
}
window.chemRoute=demo
function card(){
 if(!teacher)return
 clear();active='study';app.className='study'
 showLectern(app,teacher,asset)
 controls()
}
function model(options){
 if(!canInline)return
 clear()
 expanded=false
 inlineOptions=options&&typeof options==='object'?options:{}
 active=asset.id
 bar.innerHTML=''
 mini=inline3d(app,asset.id,inlineOptions)
 if(!mini){inlineOptions=null;return initial()}
 cleanup=mini.destroy
 tell('model')
}
function expandModel(){
 if(!mini)return
 expanded=true
 document.body.classList.remove('compactBar')
 tell('expanded')
 if(!document.fullscreenElement&&document.fullscreenEnabled){
  ownedFullscreen=true
  document.documentElement.requestFullscreen().catch(()=>{ownedFullscreen=false})
 }
 demo(...asset.id.split('/'))
 resetState(teacher)
}
function collapseModel(){
 if(!expanded)return
 const exit=ownedFullscreen&&document.fullscreenElement
 ownedFullscreen=false
 model(inlineOptions)
 if(exit)document.exitFullscreen().catch(()=>{})
}
function viewStep(n,withFallback=false){
 if(teacher||!Array.isArray(states)||!Number.isSafeInteger(n)||n<1||n>states.length){
  if(withFallback)demo(...asset.id.split('/'))
  toast('没有这一演示步骤，请核对分步编号。');tell('invalidStep');return
 }
 demo(...asset.id.split('/'))
 if(resetState({state:states[n-1]}))tell('step',{step:n})
 else tell('invalidStep')
}
function initial(){
 if(mini){close();return mini.control('reset')}
 if(inlineOptions&&!expanded)return model(inlineOptions)
 if(!teacher&&location.hash.startsWith('#step='))return viewStep(/^#step=[1-9][0-9]?$/.test(location.hash)?Number(location.hash.slice(6)):0,true)
 if(teacher)teacher.stepNow=0
 if(asset.id==='study')return card()
 demo(...asset.id.split('/'))
 resetState(teacher)
}
function runStep(){
 if(!teacher)return initial()
 const n=teacher.sequence[teacher.stepNow]
 demo(...asset.id.split('/'))
 if(n>=0)resetState({state:teacher.vectors[n]})
}
function full(){
 if(document.fullscreenElement)return document.exitFullscreen()
 document.documentElement.requestFullscreen().catch(()=>toast('请按 F11 切换全屏'))
}
function viewSource(id){
 const item=parseSource(id)
 if(!item)return
 closePage?.();closePage=null
 if(!images[id]){
  modal('教材定位',`<div class="prose"><h3>${esc(item.label)}　·　PDF 第 ${item.num} 页</h3><p>这份演示只带入所选主题关联的原页。其他内容请在化学视界的教材库中查看。</p></div>`)
  return
 }
 const rotate=books[item.b].periodic===item.num?1:0
 modal(item.label+'　·　PDF 第 '+item.num+' 页',`<div class="standImg flex"></div>${contextNote(id)}<div class="row gap center standBar">
 ${btn('paperZoom:out','ZoomOut','','','缩小')+btn('paperZoom:in','ZoomIn','','','放大')+btn('paperZoom:reset','Focus','复位')+btn('paperZoom:rot','RotateCw','旋转')}
 </div>`,'standPaper')
 const img=placeImage($('.standImg'),images[id],null,rotate)
 closePage=()=>img.destroy()
 $('#modal').onclose=()=>{closePage?.();closePage=null;$('#modal').onclose=null}
 on({paperZoom:k=>k==='reset'?img.reset():k==='rot'?img.rotate():img.zoom(k==='in'?1.36:1/1.36)})
}
function contextNote(id){
 const s=evidence[id]
 if(!s?.caution)return ''
 return `<div class="sceneCaution"><b>${esc(parseSource(id)?.label)} · 教学提示</b>　${esc(s.caution)}
  ${[s.authority,s.also].map((u,i)=>u?' <a target="_blank" rel="noreferrer" href="'+esc(u)+'">'+esc((i?s.alsoName:s.authorityName)||'参考资料')+' ↗</a>':'').join('')}</div>`
}
function guide(){
 const live=active===asset.id&&asset.kind==='extra'
 const specific=live?(app.querySelector('.xh-source,.xr-source')?.dataset.act||app.querySelector('.x45[data-current-page]')?.dataset.currentPage)?.match(/^page:(\d+):(\d+)$/):null
 const stepRef=active==='study'?teacher?.stepPages?.[teacher.stepNow]:''
 const here=specific?sourcePaper(+specific[1],+specific[2]):stepRef||asset.source
 const sources=[...new Set([here,asset.source,...(asset.additional||[])].filter(Boolean))]
 const question=live?app.querySelector('.x45-q p:not(.x45-note),.xb-screen h2')?.textContent:''
 const note=live?app.querySelector('.x45-note,.xb-answer p,.rx3-hint p')?.textContent:''
 modal('教学参考',`<div class="prose">
 <h3>${esc(asset.name)}</h3>
 ${[question||asset.question,asset.tip,note||asset.guide,asset.origin].filter(Boolean).map(s=>'<p>'+esc(s)+'</p>').join('')}
 ${sources.map(contextNote).join('')}
 ${asset.source?'<h3>关联教材</h3>':''}<div class="row wrap gapSmall">
 ${sources.map(id=>btn('source:'+id,'BookOpen',((specific||stepRef)&&id===here?'本步 · ':'')+parseSource(id).label,'ref')).join('')}</div>
 <p class="caption">数值、模型或推演的适用范围见演示说明。</p>${teacher?.revision?.input?.evidence?.filter(x=>x.ref.startsWith('https://')).map(x=>'<h3>'+esc(x.title)+'</h3><p>'+esc(x.finding)+'</p><p class="caption" style="word-break:break-all">'+esc(x.ref)+'</p>').join('')||''}</div>`)
}
on({close,expandModel,collapseModel,studyCard:card,studyRun:runStep,go:(...r)=>go(...r.slice(0,-1)),page:(b,p)=>viewSource(sourcePaper(+b,+p)),source:viewSource,initial,ink:()=>ink.start(),full,visualGuide:guide})
document.addEventListener('fullscreenchange',()=>{
 if(ownedFullscreen&&!document.fullscreenElement)return collapseModel()
 controls()
})
document.addEventListener('click',e=>{let el=e.target.closest('[data-act]');if(el&&!el.disabled)run(el.dataset.act,el)})
if(parent!==window){
 document.body.classList.add('embedded')
 window.addEventListener('message',e=>{
  if(e.source!==parent||typeof e.data!=='object'||!e.data||e.data.type!=='chemistry-vision/v1')return
  if(e.data.action==='reset')initial()
  if(e.data.action==='step')viewStep(e.data.step)
  if(e.data.action==='model'){
   if(expanded)collapseModel()
   if(!mini||e.data.options)model(e.data.options||inlineOptions)
  }
  if(e.data.action==='modelControl')mini?.control(e.data.command)
  if(e.data.action==='capturePose'&&mini)tell('pose',{pose:mini.capturePose(),boxes:mini.bounds()})
  if(e.data.action==='restorePose'){
   if(mini?.restorePose(e.data.pose)){
    // Wait until these pixels have been composited before a parent slide
    // may overlay saved annotations. A replacement frame owns its own ack.
    const target=mini
    requestAnimationFrame(()=>requestAnimationFrame(()=>{
     if(mini===target)tell('poseRestored',{boxes:target.bounds()})
    }))
   }else tell('invalidPose')
  }
  if(e.data.action==='modelBounds'&&mini)tell('modelBounds',{boxes:mini.bounds()})
  if(e.data.action==='card'&&teacher)card()
  if(e.data.action==='guide')guide()
  if(e.data.action==='compact')document.body.classList.toggle('compactBar',Boolean(e.data.enabled))
 })
}
if(!teacher&&states)window.addEventListener('hashchange',()=>initial())
if(teacher&&location.hash==='#card')card();else initial()

