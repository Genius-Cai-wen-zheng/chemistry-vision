import {transferQuery,transferScore} from './reactionSearch'
import {keyFor,canonical,equivalents,indexWords} from './lexicon'
import {books,chapters,lessons,texts,findLesson,esc,btn,ic,norm,ref,run,$,$$,on,go,seg,modal,close,toast} from './core'
import {label,locator,sourceFor,parseSource,sourcePaper} from './refs'
import {captionFor} from './reader'
import cards from './cards.json'
import figures from './figures.json'
import evidence from './evidence.json'
import short from './short.json'
import links from './links.json'
import {assets,assetById,assetIcon,assetName,linkedAssets} from './assets'
import './kb.css'
import {tableWords} from './rows'
export {cards,figures,short,links}
export const lessonById=id=>lessons.find(l=>l.id===id)
export const lessonsIn=b=>lessons.filter(l=>l.book===+b)
export const terms=[...new Set(lessons.flatMap(l=>cards[l.id].terms))]
export const allTopics=lessons.flatMap(l=>cards[l.id].topics.map(([p,t])=>({p,t,l})))
export const typeLabel=b=>b<2?'必修'+['一','二'][b]:'选必 '+(b-1)
export const bookColors=['#097b6d','#2769a2','#aa561d','#7151a7','#32733e']
export const bookColor=b=>'--book:'+bookColors[b]
export const slicesOf=(t,length)=>Array.from({length:Math.ceil(t.length/length)},(_,i)=>t.slice(i*length,(i+1)*length))
export function neighbors(id){
 return links.flatMap(([a,b,line,why])=>a===id||b===id?[{id:a===id?b:a,from:a,to:b,line,why}]:[])
}
export function pathTo(a,b){
 let queue=[[a]],seen=new Set([a])
 while(queue.length){
  const chain=queue.shift(),last=chain.at(-1)
  if(last===b)return chain
  for(const node of neighbors(last))if(!seen.has(node.id)){seen.add(node.id);queue.push([...chain,node.id])}
 }
 return []
}
export function catalogueOptions(sel){
 return books.map((b,i)=>`<optgroup label="${b.short}">${lessonsIn(i).map(l=>`<option value="${l.id}" ${sel===l.id?'selected':''}>${typeLabel(i)} · ${l.title}</option>`).join('')}</optgroup>`).join('')
}
export const assetBtn=(a,s='')=>btn('go:'+a.id.replaceAll('/',':'),assetIcon(a),a.name,s||'actLink')
export const termBtn=(term,s='')=>`<button type="button" data-term="${esc(term)}" data-act="searchTerm" class="kwBtn ${s}">${esc(term)}</button>`
on({searchTerm:el=>go('graph',el.dataset.term),textSearch:()=>searchAll()})
export function bookSeg(cur,action){
 return seg([['all','五册'],...books.map((b,i)=>[i,b.short])],cur,action)
}
export const pageCatalog=books.flatMap((book,b)=>Array.from({length:book.pages},(_,i)=>{
 const num=i+1,p=num-book.offset,l=findLesson(b,p),figs=figures[(b+1)+'/'+num]||[]
 const title=captionFor(b,num),head=indexWords([title,evidence[sourceFor(b,num)]?.tags||'',...(cards[l?.id]?.topics||[]).filter(t=>t[0]===p).map(t=>t[1])].join('|')),fign=indexWords(figs.map((f,j)=>[f[0],f[1],f[6],tableWords(sourceFor(b,num)+'#'+(j+1))].filter(Boolean).join(' ')).join('|'))
 const txt=texts[b][i].replace(/[\s\uFEFF]/g,''),text=norm(txt),bodyIndex=indexWords(texts[b][i]),source=sourceFor(b,num)
 return {b,num,p,l,figs,fign,title,head,txt,text,bodyIndex,source}
}))
export const pageFor=s=>pageCatalog.find(z=>z.source===s)
const aliases={'vsepr':'价电子对互斥理论','分子极性':'分子的极性','氧还':'氧化还原','氧化还原反应':'氧化还原','物质的量浓度':'物质的量浓度','酸碱滴定':'酸碱中和滴定','氯化银':'AgCl','乙酸乙酯':'CH3COOCH2CH3','氨气':'氨','苯环':'苯','原电池':'原电池','价层电子对互斥理论':'价电子对互斥','化学平衡':'平衡常数','甲烷':'CH4','乙醇':'CH3CH2OH','乙醛':'CH3CHO'}
const normalize=keyFor
export function wordsFor(t,extend=true){
 let q=normalize(t),keys=new Set([q])
 if(extend){
  let a=Object.hasOwn(aliases,q)&&aliases[q];if(a)keys.add(normalize(a))
  for(const term of equivalents(t))keys.add(keyFor(term))
  let model=assets.find(a=>a.kind==='mol'&&(a.keywords[0]===t||a.keywords[1]===t.normalize('NFKC')))
  if(model){const [name,chem]=model.keywords;if(name.length>1)keys.add(normalize(name));keys.add(normalize(chem))}
  let parts=canonical(t).split(/[\s，。、/；]+|\+(?=\S)|(?:转化为|转变为|生成|到|与|和|以及|对比|比较)/).filter(s=>s.length>1)
  if(!equivalents(t).length&&/[\u4e00-\u9fff]{4}/.test(t)){
   const included=terms.filter(w=>w.length>=2&&w!==t&&t.includes(w)).sort((a,b)=>b.length-a.length)
   for(const word of included.slice(0,4))if(!included.some(u=>word!==u&&u.includes(word)))keys.add(normalize(word))
  }
  for(let w of parts){keys.add(normalize(w));for(const t of equivalents(w))if(t.length>1)keys.add(keyFor(t))}
 }
 return [...keys].filter(Boolean).slice(0,10)
}
export function findPages(t,{book='all',lesson='',fig=false,extend=false}={}){
 const keys=wordsFor(t,extend)
 const direct=parseSource(canonical(t).toUpperCase())?.source
 const pair=transferQuery(t),context=new Map()
 if(pair&&extend)for(const a of assets){
  const score=transferScore(a.reaction,pair)
  if(score)for(const [i,id] of a.reaction.sources.entries())context.set(id,Math.max(context.get(id)||0,(i?20:54)+15*score))
 }
 let hits=[]
 for(const p of pageCatalog){
  if(book!=='all'&&p.b!=book||lesson&&p.l?.id!==lesson||fig&&!p.figs.length)continue
  const k=cards[p.l?.id],terms=k?.terms||[]
  let score=0,matched='',exact=false
  if(!keys.length)score=1
  for(let [j,q] of keys.entries()){
   const head=p.head.includes(q),figure=p.fign.includes(q),body=p.bodyIndex.includes(q),id=direct===p.source||norm(p.source)===q
   if(!head&&!figure&&!body&&!id)continue
   let n=(id?1000:0)+(head?12:0)+(figure?16:0)+(body?4+Math.min(8,p.bodyIndex.split(q).length-2):0)+(terms.some(u=>norm(u)===q)?5:0)
   if(p.l&&norm(p.l.title).includes(q))n+=4
   score+=n*(j===0?1:.5)
   if(!matched&&body)matched=q.replaceAll("~","")
   if(!j)exact=true
  }
  score+=context.get(p.source)||0
  if(!score)continue
  if(keys.length&&!p.l)score*=p.p>0?.72:.35
  hits.push({...p,score,matched,exact})
 }
 return hits.sort((a,b)=>b.score-a.score)
}
export function snippet(p,length=86){
 const q=p.matched
 const whole=canonical(p.txt)
 const test=q&&q!==q.toLowerCase()?whole:whole.toLowerCase()
 const index=q?test.indexOf(q):-1
 const start=index>=0?Math.max(0,index-24):0,end=start+length
 const txt=p.txt.slice(start,end),pos=index>=0?index-start:-1
 return (start?'…':'')+(q&&pos>=0&&canonical(txt.slice(pos,pos+q.length)).toLowerCase()===q.toLowerCase()?esc(txt.slice(0,pos))+'<mark>'+esc(txt.slice(pos,pos+q.length))+'</mark>'+esc(txt.slice(pos+q.length)):esc(txt))+(p.txt.length>end?'…':'')
}
export function pageBtn(p,{full=false}={}){
 let figStr=p.figs.map(f=>f.slice(0,2).join(' ')).join('　')
 return `<div class="hitEntry"><button class="pageHit" data-act="page:${p.b}:${p.p}" style="${bookColor(p.b)}"><span class="row between gapSmall"><b>${label(p.b,p.num)}</b>${ic('ArrowUpRight')}</span><span class="trailTitle">${esc(p.title)}</span>${figStr?`<span class="hintFigure">${ic('Image')} ${esc(figStr)}</span>`:''}<span class="hitFragment">${snippet(p,full?122:66)||'图像页'}</span></button>
 ${full?`<div class="row gapSmall wrap">${p.l?btn('go:graph:'+p.l.id,'Network',short[p.l.id],'ghost'):''}${p.figs.length?btn('pagePlates:'+p.b+':'+p.num,'Image','图表 '+p.figs.length,'ghost'):''}${btn('pageCollect:'+p.b+':'+p.num,'FilePlus2','加入素材夹','ghost accent')}</div>`:''}</div>`
}
export function searchAll(query='',initialBook='all',justFigures=false){
 modal('检索五册教材',`<div class="searchFields col gap">
  <div class="row gapSmall"><input class="flex" id="searchFull" type="search" placeholder="输入概念、化学式、图表号或一段原文" aria-label="教材全文检索" maxlength="100" value="${esc(query)}">${btn('hitGraph','Network','知识图谱')}</div>
  <div class="row gapSmall between wrap"><div id="hitBook"></div><div id="hitFig"></div></div>
  <div class="caption" id="hitCount"></div></div><div id="allHits" class="scroll"></div>`,'bigmodal searchModal')
 const input=$('#searchFull')
 let book=initialBook,fig=!!justFigures,n=0,list=[],time
 function add(){
  if(n>0)$('#moreHit')?.remove()
  $('#allHits').insertAdjacentHTML('beforeend',list.slice(n,n+16).map(p=>pageBtn(p,{full:true})).join(''))
  n+=16
  if(n<list.length)$('#allHits').insertAdjacentHTML('beforeend','<div id="moreHit" class="row center">'+btn('moreHit','ChevronDown','更多结果')+'</div>')
 }
 function draw(){
  if(!input.isConnected)return
  $('#hitBook').innerHTML=bookSeg(book,'hitBook')
  $('#hitFig').innerHTML=btn('hitFig','Image','有图表',fig?'chosen':'')+btn('lookupPlates','LayoutGrid','图表库','ghost accent')
  const t=input.value.trim();list=findPages(t,{book,fig})
  n=0;$('#allHits').innerHTML='';$('#allHits').scrollTop=0
  $('#hitCount').textContent=list.length+' 页　·　按原文及主题匹配，图表题名供定位，公式与条件以原图为准。'
  $('[data-act="hitGraph"]').disabled=!t
  if(!list.length){$('#allHits').innerHTML='<p class="muted">没有匹配页。试试缩短关键词，或将化学式换成物质名称。</p>';return}
  add()
 }
 input.oninput=()=>{clearTimeout(time);time=setTimeout(draw,120)}
 input.onkeydown=e=>{if(e.key==='Enter'){draw();e.target.blur()}}
 on({lookupPlates:()=>run('searchPlates', {book,q:input.value.trim()}),hitBook:b=>{book=b;draw()},hitFig:()=>{fig=!fig;draw()},moreHit:add,hitGraph:()=>go('graph',input.value.trim())})
 draw()
}
export function bookPicker(title,action,current='111'){
 let start=lessonById(current)?.book||0
 modal(title,`<div id="pickNav"></div><div class="bookPicker"></div>`,'bigmodal')
 function draw(b){
  b=+b
  $('#pickNav').innerHTML=seg(books.map((x,i)=>[i,x.short]),b,'pickBook')
  $('.bookPicker').innerHTML=chapters.filter(c=>c.book===b).map(c=>`<section class="rowUnit"><h3>第 ${c.ch} 章　${esc(c.title)}</h3><div>${lessonsIn(b).filter(l=>l.ch===c.ch).map(l=>`<button data-act="chooseLesson:${l.id}" class="${l.id===current?'chosen':''}"><small>${l.sec}　·　第 ${l.start} 页</small><b>${esc(l.title)}</b></button>`).join('')}</div></section>`).join('')
 }
 on({pickBook:draw,chooseLesson:id=>{close();action(id)}});draw(start)
}
