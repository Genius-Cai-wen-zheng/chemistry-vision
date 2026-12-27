import {books,chapters,lessons,$,$$,ic,btn,seg,esc,ref,on,go,modal,clamp} from './core'
import {cards,pageFor,links,short,lessonById,bookColor,bookColors,typeLabel,neighbors,allTopics,assetBtn} from './kb'
import {assetById} from './assets'
import {collectMany} from './collection'
import threads from './threads.json'
import './atlas.css'

const labels=['认识化学','元素与物质','性质与转化','原子与周期律','化学键与反应','简单有机物','反应与能量','反应方向与限度','水溶液','原子与性质','微粒间作用','聚集状态','有机结构与烃','官能团与反应','合成与高分子']
const byChapter=chapters.map((_,i)=>lessons.filter(l=>l.cid===i))
const chapterOf=id=>lessonById(id).cid
const all=links.map(([a,b,label,note])=>({a,b,label,note,from:chapterOf(a),to:chapterOf(b)}))
const cross=all.filter(e=>e.from!==e.to)
const outside=cross.filter(e=>e.a[0]!==e.b[0])
const color=i=>bookColors[chapters[i].book]
function groups(list){
 const table=new Map()
 for(const e of list){
  const pair=[e.from,e.to].sort((a,b)=>a-b)
  const key=pair.join(':')
  if(!table.has(key))table.set(key,{pair,links:[]})
  table.get(key).links.push(e)
 }
 return [...table.values()]
}
// Small chapter labels leave the centre free of text. Paths join the nearest
// inside edge of each chapter button, using the buttons' actual positions.
function edgeGeom(from,to){
 const offset=(i,sameSide)=>i<6?[sameSide?34:24,0]:i>=9?[sameSide?-34:-24,0]:[i===6?6:i===8?-6:0,sameSide?42:25]
 const side=i=>i<6?0:i<9?1:2
 const pos=i=>i<6?[28,23.2+(i%6)*13.55]:i<9?[29.3+(i-6)*20.7,13.6]:[72,23.2+((i-9)%6)*13.55]
 const [x,y]=pos(from),[u,v]=pos(to)
 const same=side(from)===side(to)
 const [a,b]=offset(from,same),[c,d]=offset(to,same)
 return `M${x} ${y} C${x+a} ${y+b},${u+c} ${v+d},${u} ${v}`
}
function position(i){
 return i<6?[15,23.2+i*13.55]:i<9?[17.2+(i-6)*32.8,8.1]:[85,23.2+(i-9)*13.55]
}
const threadMatches=cid=>threads.flatMap((t,i)=>t.ids.some(id=>chapterOf(id)===cid)?[i]:[])
function listThreads(ids){
 const groups=[...new Set(ids.map(i=>threads[i].group))]
 return groups.map(g=>`<section class="pathGroup"><h3>${g}</h3><div class="walkGrid">${ids.filter(i=>threads[i].group===g).map(i=>{
  let t=threads[i],books=new Set(t.ids.map(id=>id[0]))
  return `<button data-act="thread:${i}" class="pathEntry">
    <div class="col flex"><b>${t.title}</b><small>${t.ids.length} 个课目 · ${books.size} 册</small></div>${ic('ChevronRight')}</button>`
 }).join('')}</div></section>`).join('')
}
export function threadGallery(first){
 const ids=threads.map((_,i)=>i)
 const active=Number.isInteger(first)&&first>=0&&first<chapters.length
 modal('主题串讲 · '+threads.length+' 条备课路线',`<div class="col gapSmall"><p class="caption">沿课堂问题组织课目，每一步都可核对教材和试用演示。</p>
 ${active?`<div class="pathToggle">${seg([['near','与本章有关'],['all','全部路线']],'near','pathsList')}</div>`:''}
 <div id="pathChoices">${listThreads(active?threadMatches(first):ids)}</div></div>`,'bigmodal')
 on({pathsList:n=>{
  $('.pathToggle').innerHTML=seg([['near','与本章有关'],['all','全部路线']],n,'pathsList')
  $('#pathChoices').innerHTML=listThreads(n==='near'?threadMatches(first):ids)
 }})
}
export function thread(k){
 const t=threads[k]
 modal(t.title,`<div class="col gap">
  <div class="whyBox"><b>${t.question}</b></div>
  ${t.ids.map((id,i)=>{
   const l=lessonById(id),a=assetById(t.visuals[i])
   let edge=neighbors(id).find(n=>n.id===t.ids[i+1])
   return `<div class="threadCard" style="${bookColor(l.book)}">
    <div class="row gap"><span class="chainNumber">${i+1}</span>
      <div class="flex col"><small>${books[l.book].short}　·　第 ${l.ch} 章　${l.sec}</small><h3>${l.title}</h3></div>
      ${btn('go:graph:'+id,'Network','','ghost','以此课为中心')}</div>
    <p>${esc(a.tip)}</p><div class="row gapSmall wrap">${assetBtn(a)}${pageFor(a.source)?.l?.id!==id?ref(l.book,cards[id].steps[0].page):''}${ref(...a.ref)}</div>
   </div>${edge?`<p class="chainLink">${ic('ArrowDown')} ${edge.line}　${esc(edge.why)}</p>`:''}`
  }).join('')}
  <div class="whyBox"><b>回到课堂问题</b><p>${esc(t.summary)}</p></div>
  <div class="row wrap between gapSmall">${btn('allThreads','ArrowLeft','全部路线')+btn('makeThread:'+k,'FolderOpen','收录串讲资料','primary')}</div>
 </div>`,'bigmodal')
 $('.modalBody').scrollTop=0
}
on({thread,allThreads:()=>threadGallery(),makeThread:k=>collectMany(threads[k].ids.flatMap((id,i)=>[['lessons',id,i?'':threads[k].question],['visuals',threads[k].visuals[i]]]),true)})
export function atlas(focus,routePicker){
 let current=lessonById(focus)||lessonById('422'),cid=current.cid,limit=false,target=null,tab='courses'
 const html=$('#app')
 html.innerHTML=`<div class="row between gap wrap gHead allMap">
   <div class="row gap">${btn('atlasBack','ArrowLeft','','','回到课目图谱')}<h1>五册总览</h1><small>${chapters.length} 章 · ${lessons.length} 课 · ${allTopics.length} 个主题</small></div>
   <div class="row gapSmall">${btn('allThreads','Layers','主题串讲')+btn('atlasRoute','Waypoints','跨章路线')+btn('atlasInfo','CircleHelp','','ghost','如何阅读五册总览')}</div>
 </div>
 <div class="split graphSplit atlasSplit">
  <section class="panel col graphPanel">
   <div class="row graphTop between gapSmall wrap"><div class="col"><b>章节联系</b><small id="atlasCount"></small></div>
    <div id="atlasFilter"></div></div>
   <div class="atlasBox flex scroll"><div class="atlasFrame"></div></div>
   <div class="atlasFoot row between wrap gapSmall"><span>点章节查看课目，点数字查看与本章的联系</span>
    <span>${outside.length} 条跨册联系</span></div>
  </section>
  <aside class="panel col graphDetails">
    <div class="graphFocus"></div><div id="atlasTabs"></div>
    <div id="relBody" class="scroll flex"></div>
    <div id="relFoot" class="row gapSmall"></div>
  </aside>
 </div>`
 const same=()=>all.filter(e=>e.from===cid&&e.to===cid)
 const related=()=> (limit?outside:cross).filter(e=>e.from===cid||e.to===cid)
 const other=e=>e.from===cid?e.to:e.from
 function draw(){
  const list=limit?outside:cross
  const active=related()
  const areas=groups(list).sort((a,b)=>Number(a.pair.includes(cid))-Number(b.pair.includes(cid)))
  const counts=chapters.map((_,n)=>active.filter(e=>other(e)===n).length)
  $('#atlasFilter').innerHTML=seg([['all','全部跨章'],['other','只看跨册']],limit?'other':'all','atlasMode')
  $('#atlasCount').textContent=`本章与另外 ${counts.filter(n=>n).length} 章有 ${active.length} 条联系`
  const e=$('.atlasFrame')
  e.innerHTML=`<svg viewBox="0 0 100 100" preserveAspectRatio="none" aria-hidden="true">
  ${areas.map(({pair,links})=>{
   const hot=pair.includes(cid)&& (target===null||pair.includes(target))
   const shade=pair.includes(cid)&&!hot
   return `<path d="${edgeGeom(...pair)}" stroke="${hot||shade?color(cid):'#8ca5ba'}" stroke-width="${hot?1.6+Math.sqrt(links.length)*1.6:shade?2:1.15}" opacity="${hot?.85:shade?.24:.16}"/>`
  }).join('')}</svg>
  ${chapters.map((c,i)=>{
   const [x,y]=position(i)
   return `<div style="left:${x}%;top:${y}%;${bookColor(c.book)}" class="atNode row ${i===cid?'chosen':counts[i]?'connected':'idle'} ${i===target?'dest':''}">
   <button class="atLabel flex" data-act="atPick:${i}" title="${books[c.book].short} · 第${c.ch}章 ${c.title}"><span>${typeLabel(c.book)} · ${c.ch}</span><b>${labels[i]}</b></button>
   ${counts[i]?btn('atView:'+i,'',String(counts[i]),'atQty','与'+c.title+'的 '+counts[i]+' 条联系'):i===cid?ic('Check'):''}</div>`
  }).join('')}`
  details()
 }
 function details(){
  const c=chapters[cid],near=related(),inside=same(),paths=threadMatches(cid)
  $('.graphFocus').innerHTML=`<span class="row gapSmall detailBook" style="${bookColor(c.book)}">${ic('BookOpen')}${books[c.book].short}　第 ${c.ch} 章</span><h2>${c.title}</h2>`
  $('#atlasTabs').innerHTML=seg([['courses','课目 '+byChapter[cid].length],['edges','跨章 '+near.length],['threads','串讲 '+paths.length]],tab,'atTab')
  let body=''
  if(tab==='courses'){
   body=`<div class="col gapSmall">${byChapter[cid].map(l=>`<button class="atLesson row" data-act="go:graph:${l.id}"><div class="flex col">
     <small>${l.sec}　·　${cards[l.id].topics.length} 个主题</small><b>${l.title}</b></div>${ic('ChevronRight')}</button>`).join('')}</div>
    <h3 class="inHead">章内联系　${inside.length}</h3>${pairs(inside)}`
  }else if(tab==='edges'){
   body=(target!==null?btn('atClear','ArrowLeft','全部 '+near.length+' 条跨章联系','ghost accent')+`<h3 class="destTitle">${books[chapters[target].book].short} · ${chapters[target].title}</h3>`:'')+pairs(near.filter(e=>target===null||other(e)===target))
   if(!body)body='<p>当前筛选下没有跨册联系，请切换到全部跨章。</p>'
  }else body=listThreads(paths)
  $('#relBody').innerHTML=body;$('#relBody').scrollTop=0
  $('#relFoot').innerHTML=ref(c.book,c.start,'章首页')+btn('go:prep:'+current.id,'BookOpenText','进入本章','primary')
 }
 function pairs(rel){
  return rel.map(edge=>{
   const l=lessonById(edge.a),r=lessonById(edge.b)
   return `<div class="edgePair"><div class="row gapSmall">
    <button class="flex" data-act="go:graph:${l.id}" style="${bookColor(l.book)}">${short[l.id]}</button>
    ${ic('ArrowLeftRight',16)}<button class="flex" data-act="go:graph:${r.id}" style="${bookColor(r.book)}">${short[r.id]}</button></div>
    <p><b>${esc(edge.label)}</b>　${esc(edge.note)}</p>
    ${btn('atRoute:'+edge.a+':'+edge.b,'Waypoints','查看串联依据','ghost accent')}</div>`
  }).join('')
 }
 function reveal(){if(innerWidth<=800)$('.graphDetails').scrollIntoView({block:'start'})}
 on({
  atlasBack:()=>go('graph',current.id),atlasRoute:()=>routePicker(current.id),atRoute:(a,b)=>routePicker(a,b),
  atPick:key=>{cid=+key;current=byChapter[cid][0];tab='courses';target=null;draw();reveal()},
  atView:key=>{target=+key;tab='edges';draw();reveal()},atClear:()=>{target=null;draw()},
  atTab:key=>{tab=key;target=null;draw()},atlasMode:key=>{limit=key==='other';target=null;tab='edges';draw()},
  atlasInfo:()=>modal('如何阅读五册总览',`<div class="prose">
   <p>每个节点是一章，短标题方便定位。点选后，右侧显示教材原题、课目、章内联系与原页。</p>
   <p>一条线汇总两章之间的教学联系，数字是涉及的课目联系条数。点击数字看每一条的理由，也可以选择跨册筛选。</p>
   <p>横跨五册的 ${threads.length} 条「主题串讲」各有课堂问题、演示和小结。自选起点和终点用「跨章路线」。这些连接是教学建议，可逆向使用。</p></div>`)
 })
 draw()
}

