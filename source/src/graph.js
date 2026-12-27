import {atlas,threadGallery} from './atlas'
import inventory from './coverage.json'
import {books,chapters,lessons,$,$$,ic,btn,seg,esc,norm,ref,on,go,modal,close,toast,clamp} from './core'
import {cards,links,short,lessonById,assetBtn,bookColor,typeLabel,neighbors,pathTo,catalogueOptions,termBtn,terms,allTopics,pageFor,findPages,pageBtn,bookPicker,searchAll} from './kb'
import {assets,linkedAssets} from './assets'
import {keyFor,equivalents} from './lexicon'
import './graph.css'
function byTerm(q){
 const lower=norm(q)
 const groups=new Map()
 const queryKey=keyFor(q), forms=new Set([q,...equivalents(q).filter(t=>t.length>1)].map(keyFor))
 const matched=new Map()
 for(const a of assets){
  const name=keyFor(a.name.split(' · ')[0])
  const value=name===queryKey?55:forms.has(name)?36:a.keywords.some(t=>forms.has(keyFor(t)))?18:0
  if(!value)continue
  for(const id of a.lessons){
   const p=pageFor(a.source),local=p?.l?.id===id
   const score=local?value:value*.45
   if(!matched.has(id)||matched.get(id).score<score)matched.set(id,{p:local?p:null,score})
  }
 }
 for(const p of findPages(q,{extend:true})){
  if(!p.l)continue
  const id=p.l.id
  if(!groups.has(id))groups.set(id,{id,from:'',to:id,pages:[],score:p.score})
  groups.get(id).pages.push(p)
 }
 for(const l of lessons){
  const words=cards[l.id].terms
  const term=words.some(t=>norm(t)===lower)
  const title=norm(l.title).includes(lower)
  let media=matched.get(l.id)
  if(!term&&!groups.has(l.id)&&!title&&!media)continue
  if(!groups.has(l.id))groups.set(l.id,{id:l.id,from:'',to:l.id,pages:[],score:0})
  const u=groups.get(l.id)
  if(media?.p&&!u.pages.some(p=>p.source===media.p.source))u.pages.push(media.p)
  if(!u.pages.length&&media){
   for(const step of cards[l.id].steps){const p=pageFor('B'+(l.book+1)+'-P'+step.page);if(p&&!u.pages.includes(p))u.pages.push(p)}
  }
  u.line=term?'核心概念':title?'本课主题':media&&(!u.pages.some(p=>p.exact)||media.score>=35)?'演示关联':u.pages.some(p=>p.head.includes(lower))?'相关主题':u.pages.some(p=>p.exact)?'页内提及':'关联检索'
  u.score+=(media?.score||0)+(term?160:0)+(title?20:0)+Math.min(u.pages.length*2,16)
  u.why=cards[l.id].takeaway
 }
 return [...groups.values()].sort((a,b)=>b.score-a.score)
}
function routePicker(a,previous){
 const opts=id=>catalogueOptions(id)
 modal('跨章备课路线',`<div class="col gap routeBox">
 <label>从哪一课开始<select id="startMap">${opts(a)}</select></label>
 <label>希望接到哪一课<select id="endMap">${opts(previous||(a==='53P'?'123':a==='422'?'532':'53P'))}</select></label>
 <p class="caption">按教学联系寻找经过课目最少的路线。方向可逆，可按课堂需要调整。</p></div><div id="routePlan" class="col"></div>`,'bigmodal')
 function update(){
  const start=$('#startMap').value,end=$('#endMap').value,path=pathTo(start,end)
  $('#routePlan').innerHTML=path.map((id,i)=>{
   const l=lessonById(id),edge=neighbors(id).find(t=>t.id===path[i+1])
   return `<div class="row gap walkItem" style="${bookColor(l.book)}">
    <b>${String(i+1).padStart(2,'0')}</b>
    <div class="flex"><small>${books[l.book].short}　第 ${l.ch} 章 · ${l.sec}</small><h3>${l.title}</h3></div>
    ${ref(l.book,l.start,'第 '+l.start+' 页')+btn('go:graph:'+id,'Network','','','查看本课关联')}
   </div>${edge?`<p class="walkLink"><strong>${esc(edge.line)}</strong>　${esc(edge.why)}</p>`:''}`
  }).join('')+`<div class="row between gap wrap"><span class="caption">共 ${path.length} 个课目　·　共用 ${new Set(path.map(id=>id[0])).size} 册教材</span>${btn('routeCollect:'+path.join('-'),'FolderOpen','按路线收录课目','primary')}</div>`
 }
 $('#startMap').onchange=$('#endMap').onchange=update;update()
}
export function graph(q='422',focus='422'){
 if(q==='atlas')return atlas(focus,routePicker)
 q=String(q||'422').trim().slice(0,100)
 const center=lessonById(q),key=center?short[q]:q
 const relations=center?neighbors(q):byTerm(q)
 const chunks=Math.ceil(relations.length/6)
 let selected=center?null:relations[0],sideMode=center?'lesson':'pages',chunk=0,screen=0
 const app=$('#app')
 app.innerHTML=`<div class="row between gap wrap gHead">
 <h1>知识图谱</h1><form id="graphForm" class="row gapSmall">
  <div class="graphFind row flex gapSmall">${ic('Search')}<input class="flex" value="${center?'':esc(q)}" id="graphQuery" placeholder="搜索概念、物质或化学式" type="search" maxlength="96" autocomplete="off" aria-label="知识图谱搜索"></div>
  <button type="submit" class="primary">查找</button><div class="suggestions panel" hidden></div></form>
 <div class="row gapSmall">${btn('openAtlas','Grid3x3','五册总览')+btn('mapPick','BookMarked','课目目录')+btn('mapPath','Waypoints','跨章路线')+btn('gHelp','CircleHelp','','ghost','图谱说明')}</div>
 </div>
 <div class="split graphSplit">
  <section class="panel col graphPanel">
   <div class="row between gap wrap graphTop">
    <div class="row gapSmall"><b>${center?'课目联系':'概念定位'}</b><span class="caption">${relations.length} 个关联课目</span></div>
    <div class="row gapSmall">${btn('pathsFor','Layers','主题串讲','ghost accent')}${btn('mapSearch','FileSearch','查原页','ghost accent')}</div>
   </div>
   <div class="mapScroll flex scroll"><div class="relationMap"></div></div>
   <div class="mapLegends row between wrap">
    <div class="row gap wrap">${books.map((b,i)=>`<span style="${bookColor(i)}"><i></i>${typeLabel(i)}</span>`).join('')}</div>
    <div class="row gapSmall" id="swapGraph"></div>
   </div>
   <div class="mapTerms row gapSmall scroll"></div>
  </section>
  <aside class="panel col graphDetails"><div class="graphFocus"></div>
   <div id="relTabs"></div>
   <div id="relBody" class="scroll flex"></div>
   <div id="relFoot" class="row gapSmall"></div>
  </aside>
 </div>`
 function renderMap(){
  const list=relations.slice(chunk*6,chunk*6+6)
  const e=$('.relationMap')
  const countLeft=Math.ceil(list.length/2),countRight=list.length-countLeft
  const arrange=(n,i)=>n===3?17+33*i:n===2?24+i*52:50
  const points=list.map((r,i)=>({r,x:i<countLeft?14.3:85.7,y:i<countLeft?arrange(countLeft,i):arrange(countRight,i-countLeft)}))
  const from=selected?.id
  e.innerHTML=`<svg class="linkMap" viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
   ${points.map(({r,x,y})=>`<path d="M50 50 L${x} ${y}" ${r.id===from?'class="edgeActive"':''}/><circle cx="${x}" cy="${y}" r=".32"/>`).join('')}
   </svg>
   <button class="graphCenter ${!center?'mapTerm':''}" data-act="node:center" title="${esc(center?.title||q)}"><span>${center?typeLabel(center.book)+' · 第 '+center.ch+' 章':'检索概念'}</span><b>${esc(key.length>18?key.slice(0,17)+'…':key)}</b></button>
   ${points.map(({r,x,y})=>{
     const t=lessonById(r.id),cl=r.id===from?' isPicked':''
     return `<button data-act="node:${r.id}" title="${esc(t.title)}" class="mapNode${cl}" style="left:${x}%;top:${y}%;${bookColor(t.book)}">
       <span>${typeLabel(t.book)} · 第 ${t.ch} 章</span>
       <b>${esc(short[t.id])}</b>
      </button>
      <button class="lineText${cl}" data-act="node:${r.id}" style="left:${(x+50)/2}%;top:${(y+50)/2}%" title="${esc(r.why)}">${esc(r.line)}</button>`
    }).join('')}
   ${list.length?'':'<p class="noRel">没有匹配的课目。可缩短检索词，或在五册原页中查找。</p>'}`
  $('#swapGraph').innerHTML=chunks>1?btn('mapFlip:-1','ChevronLeft','','ghost','上一组')+'<span class="caption">'+(chunk+1)+' / '+chunks+'</span>'+btn('mapFlip:1','ChevronRight','','ghost','下一组'):'<small>点选节点查看依据</small>'
  if(chunks>1){$('[data-act="mapFlip:-1"]').disabled=chunk===0;$('[data-act="mapFlip:1"]').disabled=chunk>=chunks-1}
  const suggestions=center?cards[q].terms:[...new Set(relations.slice(0,5).flatMap(e=>cards[e.id].terms.slice(0,4)))].filter(w=>norm(w)!==norm(q))
  $('.mapTerms').innerHTML='<b>相关概念</b>'+(suggestions.length?suggestions:['化学平衡','电负性','乙醇','氧化还原反应','原电池']).map(t=>termBtn(t)).join('')
  renderDetail()
 }
 function renderDetail(){
  const id=selected?.id||center?.id,l=lessonById(id),c=cards[id]
  let pages=(center?c?.steps.map(v=>pageFor('B'+(l.book+1)+'-P'+v.page)):selected?.pages)||[]
  if(!pages.length&&!center)pages=findPages(q,{extend:true})
  if(!l&&sideMode!=='media')sideMode='pages'
  const media=linkedAssets(id,center?'':q)
  $('.graphFocus').innerHTML=`${l?`<span class="row gapSmall detailBook" style="${bookColor(l.book)}">${ic('BookOpen')}${books[l.book].short}　第 ${l.ch} 章 · ${l.sec}</span><h2>${esc(l.title)}</h2>`:`<h2>${esc(key)}</h2>`}`
  $('#relTabs').innerHTML=seg([...(l?[['lesson','讲解'],['topics','主题 '+c.topics.length]]:[]),['pages','原页'],['media','演示 '+media.length]],sideMode,'relMode')
  let main=''
  if(sideMode==='lesson'){
   if(selected&&center)main+=`<div class="whyBox"><b>${esc(selected.line)}</b><p>${esc(selected.why)}</p></div>`
   if(selected&&!center)main+=`<div class="whyBox"><b>${selected.line}　·　${esc(key)}</b><p>${esc(c.takeaway)}</p></div>`
   if(!selected&&center)main+=`<div class="whyBox"><b>课堂主问题</b><p>${esc(c.question)}</p></div>`
   main+=`<h3>讲解线索</h3><div class="col stepList">${c.steps.map((s,i)=>`<button data-act="page:${l.book}:${s.page}" class="row"><i>${i+1}</i><span class="flex">${esc(s.title)}</span><small>第 ${s.page} 页</small></button>`).join('')}</div><p class="shortBoard">${esc(c.board)}</p>`
  }else if(sideMode==='topics'){
   main=`<div class="col gapSmall graphTopics">${c.topics.map(([p,title],i)=>{
    const t=inventory[id][i],n=t.visuals.length
    return `<button data-act="themeDetail:${id}:${i}"><div class="flex"><small>第 ${p} 页 · ${n?(t.mode==='直接'?'演示':'关联')+' '+n:'原页导读'}</small>${esc(title)}</div>${ic('ChevronRight')}</button>`
   }).join('')}</div>`
  }else if(sideMode==='pages'){
   main=`<p class="caption">${center?'按讲解线索定位原页。':'选择页码打开教材。文字层仅供检索。'}</p><div class="col gap">${pages.slice(0,18).map(p=>pageBtn(p)).join('')||'<p>没有找到直接相关的教材页。</p>'}${btn('mapSearch','Search','检索五册原文')}</div>`
  }else{
   main=`<div class="col gapSmall">${media.map(a=>assetBtn(a)).join('')||'<p>无直接匹配的演示。</p>'}${btn('go:explore','LayoutGrid','全部教材探究','ghost accent')}</div>`
  }
  $('#relBody').innerHTML=main;$('#relBody').scrollTop=0
  $('#relFoot').innerHTML=l?(selected?btn('go:graph:'+id,'Network','以此展开'):btn('mapPath','Waypoints','路线'))+btn('go:prep:'+id,'Presentation','本课备课','primary'):btn('textSearch','Search','查阅完整教材','primary')
 }
 const input=$('#graphQuery'),form=$('#graphForm'),sug=$('.suggestions')
 function search(){
  const t=input.value.trim();if(!t){sug.hidden=true;return}
  const words=terms.filter(w=>norm(w).includes(norm(t))).sort((a,b)=>a.length-b.length)
  const matches=lessons.filter(l=>norm(l.title).includes(norm(t))||norm(short[l.id]).includes(norm(t)))
  const list=words.slice(0,10).map(t=>termBtn(t)).join('')
  const other=matches.slice(0,4).map(l=>btn('go:graph:'+l.id,'Network',typeLabel(l.book)+' · '+short[l.id],'ghost')).join('')
  sug.hidden=false;sug.innerHTML=`<b>检索与展开</b><div class="row gapSmall wrap">${list||termBtn(t)}</div><div class="row gapSmall wrap">${other}</div>${btn('mapSearch','FileSearch','精确检索教材页','ghost accent')}`
 }
 form.onsubmit=e=>{e.preventDefault();let t=input.value.trim();if(t)go('graph',t);else{searchAll()}}
 input.oninput=search;input.onfocus=search;input.onkeydown=e=>{if(e.key==='Escape'){sug.hidden=true;input.blur()}}
 const hide=e=>{if(!form.contains(e.target))sug.hidden=true}
 document.addEventListener('pointerdown',hide)
 on({openAtlas:()=>go('graph','atlas',selected?.id||center?.id||'422'),pathsFor:()=>threadGallery(lessonById(selected?.id||center?.id)?.cid),mapPick:()=>bookPicker('选择图谱中心',id=>go('graph',id),selected?.id||center?.id),
 mapSearch:()=>{sug.hidden=true;searchAll(input.value.trim()||(center?(cards[selected?.id||q].terms[0]||center.title):q))},
 mapPath:()=>routePicker(center?.id||selected?.id||'123',center&&selected?.id),mapHome:()=>go('graph','422'),
 node:id=>{if(id==='center'&&!center)return searchAll(q)
 selected=id==='center'?null:relations.find(z=>z.id===id)
 sideMode=center?'lesson':'pages';renderMap()
 if(innerWidth<=800)$('.graphDetails').scrollIntoView({behavior:'smooth',block:'start'})},
 mapFlip:k=>{chunk=clamp(chunk+Number(k),0,chunks-1);selected=center?null:relations[chunk*6];renderMap()},
 relMode:k=>{sideMode=k;renderDetail()},gHelp:()=>modal('怎样使用知识图谱',`<div class="prose"><h3>从一个概念找到课目</h3><p>搜索中文名、化学式或关键词。核心概念来自按课整理的术语。页内提及表示匹配到文字，关联检索也可能匹配别名。</p><h3>沿课目联系展开</h3><p>共有 ${lessons.length} 个课目、${terms.length} 个去重术语和 ${links.length} 条教学联系。点选一条连线查看讲解思路和两课之间的联系，再点「以此展开」。跨章路线按联系步数推荐，供教师取舍。</p><h3>核对出处</h3><p>在「原页」查看原图。点「主题」展开逐项演示。讲解、连线和路线为教学整理，课内引文可在备课页核对。</p></div>`)})
 renderMap();return ()=>document.removeEventListener('pointerdown',hide)
}
