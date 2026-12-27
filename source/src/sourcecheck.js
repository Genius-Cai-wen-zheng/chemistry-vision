import {$,btn,ic,esc,on,modal,close} from './core'
import {localCall} from './collection'
import {placeImage} from './refs'
import './sourcecheck.css'

const api=(route,data)=>localCall('personal/'+route,data)
const remote=ref=>/^https:\/\//i.test(ref)
const navigable=ref=>/^https:\/\/[A-Za-z0-9.-]+\/[^\s<>"\\]*$/.test(ref)&&!/(token|session|password|api.?key|authorization|secret|signature|[?&](key|code)=)/i.test(ref)
const text=(label,value,cl='')=>value?`<article class="${cl}"><h3>${esc(label)}</h3><p>${esc(value)}</p></article>`:''
function listFor(input,record,accept){
 const content=input.content||record?.revision.input.content||{}
 const base=input.base||record?.revision.input.base||''
 const pages=[],seen=new Map()
 function put(ref,label,evidence){
  if(!ref)return
  const prev=seen.get(ref)
  if(prev){
   if(evidence)prev.evidence.push(evidence)
   if(label!==prev.label)prev.label+=' · '+label
   return
  }
  const item={label,ref,evidence:evidence?[evidence]:[]}
  pages.push(item);seen.set(ref,item)
 }
 if(record&&!accept)pages.push({label:'上版图文',id:record.revision.id,step:0})
 for(const e of input.evidence)put(e.ref,remote(e.ref)?'公开资料':'教材依据',e)
 if(base){
  put(base,'原始底稿')
  for(const [i,v] of (content.stepFrames||[]).entries()){
   if(v>0)put(base.split('@')[0]+'@'+v,'配图 '+(i+1))
  }
 }
 if(accept){
  const steps=['图文总览',...(content.reactions||[]).map((x,i)=>'反应 '+(i+1)),...(content.panels||[]).map(x=>x.heading)]
  steps.forEach((label,step)=>pages.push({label,id:record.revision.id,step}))
 }
 if(!accept&&!input.parent&&content.molecule){
  const cid='https://pubchem.ncbi.nlm.nih.gov/compound/'+content.molecule.cid
  for(const p of pages)if(p.ref?.split('#')[0]===cid)p.readOnSave=true
 }
 return pages
}
// Present each referenced object at full resolution, only requesting a public
// record after the teacher activates the explicit lookup button.
export function reviewSources(input,record,accept=false){
 const pages=listFor(input,record,accept)
 if(!pages.length)throw Error('请先填写实际查阅的教材页号或公开来源。')
 return new Promise(resolve=>{
  modal(accept?'选用前复核':'另存前核对',`<div class="auditView">
    <div class="auditPicture"></div><aside class="auditAside scroll"></aside>
    <footer class="row between gapSmall">
    ${btn('auditBack','ChevronLeft','上一个')}<div class="auditMeter flex"><small></small><progress aria-label="复核进度"></progress></div>
    ${btn('auditNext','ChevronRight','已核对，继续','primary')}
    </footer></div>`,'auditModal')
  const dialog=$('#modal'),view=$('.auditView'),details=$('.auditAside',view),screen=$('.auditPicture',view),next=$('[data-act="auditNext"]',view),prev=$('[data-act="auditBack"]',view)
  let current=0,pic,disposed=false,request=0
  function end(ok){
   if(disposed)return
   disposed=true
   request++;pic?.destroy()
   dialog.onclose=null
   if(ok&&dialog.open)close()
   resolve(ok)
  }
  dialog.onclose=()=>end(false)
  const active=i=>!disposed&&i===request&&view.isConnected&&dialog.open
  async function show(fetchPublic=false){
   const i=++request
   pic?.destroy();pic=null
   const page=pages[current],external=remote(page.ref)
   prev.disabled=!current
   next.disabled=true
   next.innerHTML=current===pages.length-1?ic('Check')+(accept?'记录意见':'核对并另存'):ic('ChevronRight')+'已核对，继续'
   $('.auditMeter small').textContent=`${current+1} / ${pages.length}　${page.label}`
   const meter=$('.auditMeter progress');meter.max=pages.length;meter.value=current+1
   const header=`<span class="auditKind">${esc(page.label)}</span>`
   details.scrollTop=0
   details.innerHTML=header
   screen.innerHTML=`<div class="auditPending">${fetchPublic?'正在读取公开编号…':'正在读取原件…'}</div>`
   try{
    let item={}
    if(page.id)item=await api('read',{id:page.id,image:true,step:page.step})
    else if(!external)item=await api('evidence',{ref:page.ref})
    else{
     if(page.supported===undefined)page.supported=(await api('reference-support',{ref:page.ref})).supported
     if(!active(i))return
     page.mustRead=page.supported&&!page.readOnSave
     if(fetchPublic&&page.supported)page.record=await api('reference',{ref:page.ref})
     item=page.record||{}
    }
    if(!active(i))return
    const r=item.revision,c=r?.input.content,rx=c?.reactions||[],k=page.step-1,part=k>=0&&(k<rx.length?rx[k]:c?.panels?.[k-rx.length])
    const metadata=(page.evidence||[]).map(e=>text('核对位置',[e.locator,e.quote].filter(Boolean).join('　'))+text('查阅发现',e.finding)).join('')
    const scope=item.support?.caution||item.table?.notes?.join('\n')
    details.innerHTML=header+`<h2>${esc(item.title||c?.title||page.evidence?.[0]?.title||'资料')}</h2>`+
     (page.ref&&!external?`<small>${esc(page.ref)}</small>`:'')+metadata+
     text('本步',part&&(part.equation||part.heading))+text('核查内容',part?(part.condition||part.text):c?.summary)+text('适用条件',c?.scope)+
     text('核对提示',scope,'auditWarning')+text('讲解依据',item.frame?.explanation||item.guide&&!r&&item.guide)+
     text('身份核验',r?.geometry&&[r.geometry.title,r.geometry.formula,r.geometry.inchiKey,r.geometry.note].join('\n'))+
     (r&&page.step===0?text('讲解全文',c.body)+text('查证记录',r.input.verified):'')
    if(external){
     const url=navigable(page.ref)
     screen.innerHTML=`<div class="auditPublic scroll"><h2>${esc(item.title||'请对照公开原文')}</h2>
       <p>${esc(page.ref)}</p><div class="row wrap gapSmall">
       ${url?'<a class="btn" target="_blank" rel="noreferrer noopener" href="'+esc(page.ref)+'">'+ic('ExternalLink')+' 打开原文</a>':''}
       ${!item.text&&page.supported?btn('auditLook','BookOpen','联网读取公开编号','chosen'):''}</div>
       <p>${item.text?esc(item.note):page.mustRead?'这条公开资料须单独查阅。请点上方按钮联网读取，核对内容后再继续。':page.readOnSave?'另存新分子时会按此 CID 联网读取结构和身份数据。请先核对物质名称、编号和构象。':'请核对原文中的物质身份、适用范围和单位。仅在主动读取时联网。'}</p>
       ${item.text?'<pre>'+esc(item.text)+'</pre>':''}</div>`
     next.disabled=Boolean(page.mustRead&&!item.text)
    }else{
     screen.innerHTML=`<div class="auditSurface"></div><div class="row gapSmall center">
       ${btn('auditZoom:out','ZoomOut','','','缩小')+btn('auditZoom:reset','Focus','适合画面')+btn('auditZoom:in','ZoomIn','','','放大')}
       </div>`
     pic=placeImage($('.auditSurface'),item.preview)
     const image=$('.auditSurface img')
     image.alt=page.label
     await image.decode()
     if(active(i))next.disabled=false
    }
   }catch(e){
    if(!active(i))return
    screen.innerHTML=`<div class="auditPending"><p>${esc(e.message||'无法读取原件')}</p>${btn(external&&page.supported?'auditLook':'auditRetry','RefreshCcw','重试')}</div>`
    next.disabled=true
   }
  }
  on({
   auditZoom:how=>how==='reset'?pic?.reset():pic?.zoom(how==='out'?1/1.36:1.36),
   auditBack:()=>{if(current>0){current--;show()}},
   auditRetry:()=>show(),auditLook:()=>show(true),
   auditNext:()=>{if(next.disabled||disposed)return;if(current+1<pages.length){current++;show()}else end(true)}
  })
  show()
 })
}
