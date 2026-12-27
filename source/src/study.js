// Teacher-authored data never supplies executable content or CSS rules.
import {btn,esc,$,$$,on,modal,toast,ic} from './core'
import molecules from './models.json'
import {parseSource} from './refs'
import './study.css'

export function applyTeacher(teacher){
 if(!teacher)return
 const {revision:r,pose,ref}=teacher, {content:d,style}=r.input
 const {geometry:g}=r
 document.body.classList.add('authored')
 for(const name of ['background','ink','accent']){
  if(/^#[\da-f]{6}$/i.test(style[name]))document.body.style.setProperty('--card-'+name,style[name])
 }
 if(g){
  // One rigid orientation; original Å positions, element identities and
  // connectivity are kept intact. Convert only SDF's one-based row numbers.
  if(!/^CV-[a-f0-9]{20}$/.test(r.id)||!Number.isInteger(g.cid)||!/^[A-Za-z0-9()]+$/.test(g.formula))throw Error('请核实个人分子记录')
  molecules.unshift({id:r.id,group:'个人资料',name:esc(d.molecule.name),formula:g.formula,ref,pose,
    source:'PubChem CID '+g.cid+' · '+esc(g.title),tag:'计算构象',shape:'单一构象',info:esc(d.scope)+' '+esc(g.note),
    atoms:g.atoms.map(x=>[x.symbol,...x.xyz]),bonds:g.bonds.map(([i,j,o])=>[i-1,j-1,o]),keys:[String(g.cid)]})
 }
}
export function resetState(teacher){
 if(!teacher?.state)return true
 // The authored states use the same discrete option and slider events as
 // the live demonstrations. Hidden conditional controls are re-read per step.
 try{
  const seek=$('#trajAt,#pHAmount,#mixProgress,#eqProgress,#cellProgress')
  if(seek&&teacher.state.length===1){
    seek.value=teacher.state[0][1]
    seek.dispatchEvent(new Event('input',{bubbles:true}));return true
  }
  for(const [i,x]of teacher.state){
   const node=$$('.xb-options,.xb-slider,.rx3-option,.rx3-player,.x45-controls>div,.orgSteps').filter(e=>!e.hidden)[i]
   const bar=$('input[type=range]',node)
   if(bar){bar.value=x;bar.dispatchEvent(new Event('input',{bubbles:true}))}
   else{
    const b=$$('[aria-pressed]',node)[x]
    if(!b||b.disabled)throw Error('control')
    b.click()
   }
  }
  return true
 }catch{toast('未能复现所选状态，请使用演示中的控件手动设置。');return false}
}
export function showLectern(stage,teacher,asset){
 const {revision:r,pictures,sequence}=teacher,{content:d,style,evidence}=r.input
 const isVisual=asset.id!=='study'
 const slides=[{heading:'核心解释',text:d.summary},...(r.checks||[]).map(({display,eachSide},i)=>({heading:'反应条件',equation:display,text:d.reactions[i].condition,totals:eachSide})),...d.panels||[]]
 let current=teacher.stepNow||0
 stage.innerHTML=`<div class="studyTop row gapSmall between wrap">
   <span>${esc(d.group)}</span><div class="row gapSmall wrap">
   ${d.body?btn('studyLong','FileText','讲解全文'):''}${btn('studyEvidence','BookMarked','资料依据')}
   ${isVisual?btn('studyRun','Play','互动演示','primary'):''}
   </div></div>
   <h1 class="studyTitle">${esc(d.title)}</h1>
   <div class="studyLayout flex layout_${esc(style.layout)}">
    <div class="studyArt" hidden></div>
    <section class="studyText scroll"></section>
   </div>
   <div class="studyFoot row gap between"></div>`
 stage.style.setProperty('--card-size',Number(style.size)/100)
 const render=()=>{
  teacher.stepNow=current
  const part=slides[current],sel=sequence[current],art=$('.studyArt'),picture=pictures[sel]
  art.replaceChildren()
  art.hidden=!picture
  $('.studyLayout').classList.toggle('noArt',!picture)
  if(picture){
   const img=new Image()
   img.alt=sel>0?'演示第 '+sel+' 步':'素材原图'
   img.src=picture;art.append(img)
  }
  const open=$('[data-act="studyRun"]')
  if(open)open.innerHTML=ic('Play')+(sel<0?'查看原演示':sel>0?'演示这一步':'互动演示')
  $('.studyText').innerHTML=`<div>
   ${part.equation?`<div class="studyEq">${esc(part.equation)}</div>`:''}
   <h3>${esc(part.heading)}</h3>
   <p>${esc(part.text)}</p>
   <h3>适用条件与范围</h3>
   <p>${esc(d.scope)}</p>
   ${part.totals?btn('studyCount','TableProperties','查看两侧计数'):''}</div>`
  $('.studyText').scrollTop=0
  const pageId=teacher.stepPages?.[current]||r.source
  $('.studyFoot').innerHTML=`<span class="truncate flex">${pageId?'关联　'+esc(parseSource(pageId).label)+'　·　':''}教师资料</span>`+(slides.length>1?
    `<div class="row gapSmall">${btn('studyPage:-1','ChevronLeft','','','上一步')}<b>${current+1} / ${slides.length}</b>${btn('studyPage:1','ChevronRight','','','下一步')}</div>`:'')
  if(slides.length>1){
   $('[data-act="studyPage:-1"]').disabled=current===0
   $('[data-act="studyPage:1"]').disabled=current===slides.length-1
  }
 }
 on({
  studyPage:n=>{current=Math.max(0,Math.min(slides.length-1,current+Number(n)));render()},
  studyLong:()=>modal('讲解全文','<div class="prose"><p style="white-space:pre-wrap;word-break:break-word">'+esc(d.body)+'</p></div>'),
  studyEvidence:()=>modal('资料依据',`<div class="prose">
    ${evidence.map(a=>{
     const key=a.ref.split('#')[0]
     return `<h3>${esc(a.title)}</h3><p>${esc(a.finding)}</p><p class="caption">${esc([a.locator,a.quote].filter(Boolean).join("　·　"))}</p>${parseSource(key)?btn('source:'+key,'BookOpen','查看教材原页'):'<p class="caption" style="word-break:break-all">'+esc(a.ref)+'</p>'}`
    }).join('')}
    ${r.geometry?`<h3>PubChem CID ${r.geometry.cid}　·　${esc(r.geometry.title)}　·　${esc(r.geometry.formula)}</h3><p>${esc(r.geometry.note)}</p><p class="caption">${esc(r.geometry.inchiKey)}</p>`:''}
    </div>`),
  studyCount:()=>modal('元素与电荷守恒',`<div class="prose"><h3>${esc(slides[current].equation)}</h3>
    ${Object.entries(slides[current].totals).map(([symbol,n])=>`<p>${esc(symbol)}　左侧 ${n}　右侧 ${n}</p>`).join('')}<p>按式中系数计数。反应是否发生还需依据条件与证据判断。</p></div>`)
 })
 render()
}

