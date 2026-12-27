import {companions,companionNote} from './companions'
import {companionView} from './companionView'
import {containsWord} from './lexicon'
import {extras} from './extras'
import {$,$$,btn,ic,seg,on,go,esc,norm,books,ref,lessons,modal,close} from './core'
import './explore.css'
const palette=['#097c71','#1770a2','#99502b','#7656ae','#216749']
const picts=['Beaker','Atom','ChartSpline','Orbit','Workflow']
export function explore(id=''){
 const app=$('#app')
 let x=extras.find(x=>x.id===id);if(x)app.dataset.visual='explore/'+x.id
 function panel(clip){
  let latest=clip?x.ref[0]:'all'
  let html=`<div class="row between gap wrap eHead">
   <h1>教材探究</h1>
   <label class="row gapSmall queryE">${ic('Search')}<input id="exSearch" type="search" placeholder="搜索实验、模型或主题" aria-label="搜索探究"></label>
   ${clip?'':btn('go:demos','ArrowLeft','回到动态演示')}
   </div><div class="row between gap wrap"><div id="exBooks"></div><span class="caption" id="eCount"></span></div><div class="exGallery scroll flex"></div>`
  if(clip)modal('切换探究主题',html,'bigmodal explorePicker')
  else app.innerHTML=html
  function draw(){
   $('#exBooks').innerHTML=seg([['all','全部'],...books.map((b,i)=>[i,b.short])],latest,'exBook')
   let q=$('#exSearch').value,prev=''
   const hits=extras.filter(e=>{
    const l=lessons.find(v=>v.id===e.lesson)
    return (latest==='all'||e.ref[0]==latest)&&(!q||containsWord([e.name,l?.title,...e.keywords].join('|'),q))
   })
   $('#eCount').textContent=hits.length+' 个探究主题'
   $('.exGallery').innerHTML=hits.map(e=>{
    let [b,p]=e.ref,k=lessons.find(l=>l.id===e.lesson),s=''
    if(b!==prev){s=`<h3 style="color:${palette[b]}">${esc(books[b].short)}　${esc(b>1?books[b].name2:'')}</h3>`;prev=b}
    return s+`<button class="lessonTile" data-act="go:explore:${e.id}" style="--ex:${palette[b]}"><div class="row between gapSmall"><span class="row gapSmall">${ic(picts[b])}第 ${k.ch} 章　${k.sec}</span><small>第 ${p} 页</small></div><b>${esc(e.name)}</b><span class="caption truncate">${esc(e.keywords.slice(0,4).join(' · '))}</span></button>`
   }).join('')||'<p class="muted">没有找到相关探究。试试换用教材中的关键词。</p>'
  }
  $('#exSearch').oninput=draw
  on({exBook:b=>{latest=b;draw();$('.exGallery').scrollTop=0}})
  draw()
 }
 if(!x){panel(false);return}
 const current=extras.indexOf(x),models=companions(x.id)
 const l=lessons.find(v=>v.id===x.lesson)
 app.innerHTML=`<div class="row between gap wrap exTop ${models.length?'withModels':''}">
  <div class="row gap">
   ${btn('go:explore','LayoutGrid','教材探究')}
   <button class="titleEx ghost" data-act="exPick"><b>${esc(x.name)}</b>${ic('ChevronDown')}</button>
  </div>
  <div class="row gapSmall wrap">${models.length?btn('exModels','Box','三维','cmLink','查看本主题的三维模型'):''}${ref(...x.ref)}
   ${window.chemRoute?'':btn('go:prep:'+l.id,'Presentation','备课')}
   ${btn('exPrev:-1','ChevronLeft','','','上一个主题')+btn('exPrev:1','ChevronRight','','','下一个主题')}
  </div>
 </div><div class="exBody col flex"></div>`
 $('[data-act="exPrev:-1"]').disabled=current===0
 $('[data-act="exPrev:1"]').disabled=current===extras.length-1
 on({exModels:()=>companionView(models,companionNote(x.id)),exPick:()=>panel(true),exPrev:d=>{let target=extras[current+Number(d)];if(target)go('explore',target.id)}})
 // Source buttons must follow the displayed question, not the beginning of
 // the exercise section. Keep the original element to preserve touch focus.
 const currentRef=$('.exTop button.ref'),book=x.ref[0]
 return x.render($('.exBody'),page=>{
  const action='page:'+book+':'+page
  if(currentRef.dataset.act===action)return
  currentRef.dataset.act=action
  currentRef.querySelector('span').textContent=books[book].short+' · 第 '+page+' 页'
 })
}
