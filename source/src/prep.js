import {plates,plateBank,findPlates,plateCards} from './plates'
import {collectTheme,themeList} from './teaching'
import {books,lessons,chapters,$,$$,esc,ic,btn,ref,seg,on,run,go,modal,close,toast,setStore,getStore,clamp,copy} from './core'
import {cards,links,terms,short,lessonById,neighbors,bookPicker,termBtn,typeLabel,bookColor,assetBtn,searchAll,pageCatalog} from './kb'
import {sourcePaper,label,sourceFor} from './refs'
import {pageData,captionFor} from './reader'
import {assets,assetKinds,assetById,assetName,assetIcon,linkedAssets} from './assets'
import {collect,count} from './collection'
import curation from './lesson_media.json'
const variantsFor=id=>[...new Set([...(curation[id]||[]).map(x=>assetById(x.visual)),...linkedAssets(id)])]
import {kimiHelp} from './kimi'
import './prep.css'

const cache=new Map()
function thumb(el,b,num){
 const key=b+'-'+num
 if(cache.has(key)){el.src=cache.get(key);return}
 pageData(b,num).then(async url=>{
  const img=new Image();img.src=url;await img.decode()
  const pic=document.createElement('canvas'),ctx=pic.getContext('2d')
  pic.width=140;pic.height=Math.floor(140*img.height/img.width);ctx.drawImage(img,0,0,pic.width,pic.height)
  const data=pic.toDataURL('image/webp',.81)
  if(cache.size>=100)cache.delete(cache.keys().next().value)
  cache.set(key,data);if(el.isConnected)el.src=data
 }).catch(()=>el.alt='查看原页')
}
export function prep(id,pos){
 let l=lessonById(id)||lessonById(getStore('lastLesson','422'))||lessonById('422')
 const b=l.book,book=books[b],c=cards[l.id],ch=chapters[l.cid],app=$('#app')
 const media=variantsFor(l.id),here=pageCatalog.filter(p=>p.l===l)
 const imageCount=here.reduce((n,p)=>n+p.figs.length,0)
 const valid=['guide','topic','media','fig']
 let tab=valid.includes(pos)?pos:'guide',material=imageCount?'plates':'pages'
 setStore('lastLesson',l.id)
 app.innerHTML=`<div class="row gap between wrap prepHead"><div class="row gap">
  <h1>备课资料</h1><div class="row gapSmall libMeta">${ic('LibraryBig')}五册 · 15 章 · 65 课目</div></div>
  <div class="row gapSmall wrap prepTools">
   ${btn('textSearch','Search','查教材')+btn('plateGallery','Image','图表库')+btn('browseAssets','LayoutGrid','演示库')}<button data-act="showCart">${ic('FolderOpen')}素材夹 <span data-cart-count>${count()||''}</span></button>
   ${btn('personal','Notebook','个人资料')+btn('kimiHelp:'+l.id,'Sparkles','Kimi 备课','primary')}
  </div></div>
  <div class="booksRow">
   ${books.map((bk,i)=>`<button class="bookTile ${i===b?'activeBook':''}" style="${bookColor(i)}" data-act="bookSel:${i}">
    <img src="pages/${i+1}/cover.webp" alt=""><div><b>${i<2?['必修第一册','必修第二册'][i]:bk.short}</b><small>${i<2?'化学基础 · '+(i?'下':'上'):bk.name2}</small></div>
   </button>`).join('')}
  </div>
  <div class="grid prepLayout flex">
  <aside class="panel col bookNav">
   <div class="row between gapSmall catTitle"><h2>章节目录</h2>${btn('readBook','BookOpen','整册','ghost accent')}</div>
   <div class="scroll flex allChaps">
   ${chapters.filter(z=>z.book===b).map(z=>`<section class="chapBox"><button data-act="setChapter:${z.ch}" class="row between chapBtn ${z===ch?'selectedChap':''}"><b>第 ${z.ch} 章　${esc(z.title)}</b>${ic(z===ch?'ChevronUp':'ChevronDown')}</button>
    <div class="chapList" ${z===ch?'':'hidden'}>
     ${lessons.filter(x=>x.book===b&&x.ch===z.ch).map(x=>`<button class="lessonJump ${x===l?'chosen':''}" data-act="go:prep:${x.id}"><small>${x.sec}</small><span class="flex">${esc(x.title)}</span></button>`).join('')}
     <div class="row gapSmall">${ref(b,z.start,'章首页')+ref(b,z.review,'本章自评')}</div>
    </div></section>`).join('')}
    <div class="bookOther"><h3>全册资料</h3><div class="row gapSmall wrap">
     ${ref(b,1-book.offset,'卷首')+ref(b,book.appendix,'附录')+ref(b,book.periodic-book.offset,'周期表')}
    </div><a class="btn full" href="books/${book.asset}" rel="noopener" target="_blank">${ic('FileText')}打开原始 PDF</a></div>
   </div>
  </aside>
  <section class="panel col guidePanel">
   <div class="row between guideHeader gap wrap">
    <div class="col gapSmall flex"><div class="row gapSmall prepRef"><b>${book.short}　·　第 ${l.ch} 章　${l.sec}</b><button class="ghost" data-act="page:${b}:${l.start}">${ic('BookOpen')}第 ${l.start}–${l.end} 页</button></div><h2>${esc(l.title)}</h2></div>
    <div class="row gapSmall">
     ${btn('go:graph:'+l.id,'Network','','','查看知识图谱')+btn('collectLesson:'+l.id,'Plus','收录本课','primary')}
    </div>
   </div>
   <div class="row gapSmall prepTabs"></div><div id="prepMaterial" class="scroll flex"></div>
  </section>
 </div>`
 let observer
 function content(){
  observer?.disconnect()
  const area=$('#prepMaterial')
  $('.prepTabs').innerHTML=[['guide','教学思路'],['topic','主题 '+c.topics.length],['media','演示 '+media.length],['fig','原页与图表 '+imageCount]].map(([key,t])=>btn('prepTab:'+key,null,t,tab===key?'tabChosen':'')).join('')
  area.scrollTop=0
  if(tab==='guide'){
   area.innerHTML=`<div class="askBox row gap"><div class="flex"><h3>${ic('Lightbulb')}　${esc(c.topic)}</h3><p>${esc(c.question)}</p></div>${btn('addIntro','Plus','','ghost','将导入加入素材夹')}</div>
    <div class="sectionTitle row between wrap gapSmall"><h3>建议讲解顺序</h3><span class="caption">展开查看追问、讲稿与原文短引</span></div>
    <div class="guideSteps">${c.steps.map((s,i)=>`<div class="oneStep">
    <button class="stepToggle" aria-expanded="false" data-act="stepMore:${i}"><i>0${i+1}</i><span class="flex"><b>${esc(s.title)}</b><span>${esc(s.point)}</span></span>${ic('ChevronDown')}</button>
    <div class="expStep" hidden><p><b>追问　</b>${esc(s.task)}</p><p><b>讲稿　</b>${esc(s.note)}</p>
    <div class="shortQuote">“${esc(s.evidence)}”</div><div class="row gapSmall wrap">${ref(b,s.page)+btn('addBlock:'+i,'Plus','加入素材夹')}</div></div>
    </div>`).join('')}</div>
    <h3 class="sectionTitle">易错提醒</h3><p>${esc(c.pitfall)}</p>
    <h3 class="sectionTitle">小结与板书</h3><div class="boardIdea col gap"><p>${esc(c.takeaway)}</p><div class="row between gapSmall"><b>${esc(c.board)}</b>${btn('addBoard','Plus','','ghost','将板书加入素材夹')}</div></div>
    <h3 class="sectionTitle">本课概念</h3><div class="row gapSmall wrap">${c.terms.map(t=>termBtn(t)).join('')}</div>
    <h3 class="sectionTitle">关联课目</h3><div class="row gapSmall wrap">${neighbors(l.id).map(x=>btn('go:graph:'+x.id,'Network',short[x.id])).join('')}</div>`
  }else if(tab==='topic'){
   area.innerHTML=themeList(l.id)
  }else if(tab==='media'){
   area.innerHTML=`<div class="row between gapSmall wrap"><small>按本课主题匹配，可引用其他册的演示。</small>${btn('browseAssets','LayoutGrid','全部演示','ghost accent')}</div>
    <div class="mediaCards">${media.map(a=>`<article><span class="itemHead">${ic(assetIcon(a))}${assetName(a)}</span><h3>${esc(a.name)}</h3><p>${esc(a.tip)}</p>
     <div class="row gapSmall between wrap">${btn('go:'+a.id.replaceAll('/',':'),'Play','打开','ghost accent')+btn('mediaInfo:'+a.id,'Image','取素材')}</div>
    </article>`).join('')}</div>`
  }else{
   const controls=`<div class="plateHeader row between gapSmall wrap">${seg([['plates','图表 '+imageCount],['pages','原页 '+here.length]],material,'chooseMaterial')}${btn('allFig','FileSearch','查五册图表','ghost accent')}</div>`
   if(material==='plates'){
    const set=findPlates({lesson:l.id})
    area.innerHTML=controls+`<div class="plateGrid">${plateCards(set,'lesson')||'<p>本课内容请翻阅原页。</p>'}</div>`
    return
   }
   area.innerHTML=controls+`
    <div class="materialPages">${here.map(p=>`<div class="row gap"><button class="paperMini row flex" data-act="page:${b}:${p.p}"><img data-pdf="${p.num}" alt="原页缩略图"><span class="flex"><b>第 ${p.p} 页</b>　${esc(p.title)}${p.figs.map(([name,caption])=>`<small>${esc(name)}　${esc(caption)}</small>`).join('')}</span></button>
    ${btn('pageCollect:'+b+':'+p.num,'Plus','','ghost','加入素材夹')}</div>`).join('')}</div>`
   observer=new IntersectionObserver(items=>{for(let it of items)if(it.isIntersecting){observer.unobserve(it.target);thumb(it.target,b,+it.target.dataset.pdf)}},{root:area,rootMargin:'90px'})
   $$('img[data-pdf]',area).forEach(el=>observer.observe(el))
  }
 }
 on({bookSel:k=>go('prep',lessons.find(x=>x.book==k).id),
  setChapter:(n,el)=>{const unit=el.parentElement,list=$('.chapList',unit)
   list.hidden=!list.hidden;el.classList.toggle('selectedChap',!list.hidden);$('svg',el).outerHTML=ic(list.hidden?'ChevronDown':'ChevronUp')
   if(!list.hidden)unit.scrollIntoView({block:'nearest'})
  },prepTab:k=>{tab=k;content()},readBook:()=>run('page:'+b+':'+(1-book.offset)),
  allFig:()=>plateBank(),chooseMaterial:k=>{material=k;content()},
  stepMore:(k,el)=>{const u=el.parentElement,t=$('.expStep',u);t.hidden=!t.hidden;el.setAttribute('aria-expanded',!t.hidden);$('svg',el).outerHTML=ic(t.hidden?'ChevronDown':'ChevronUp');if(!t.hidden)u.scrollIntoView({block:'nearest'})},
  addIntro:()=>collect('lessons',l.id,'关注导入问题　'+c.question),addBoard:()=>collect('lessons',l.id,'关注板书　'+c.board),
  addBlock:i=>{let s=c.steps[i];collect('sources',sourcePaper(b,s.page),s.title+'　'+s.point)},
  topicCollect:k=>collectTheme(l.id,k)
 })
 content()
 const selected=$('.lessonJump.chosen')
 if(selected)selected.scrollIntoView({block:'nearest'})
 return ()=>observer?.disconnect()
}
on({kimiHelp:id=>kimiHelp(typeof id==='string'?id:getStore('lastLesson','422'))})
