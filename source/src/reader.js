import {touchDrag,$,$$,btn,ic,on,ref,esc,books,chapters,lessons,texts,clamp,modal,findLesson,copy,toast,go,setStore,getStore} from './core'
import cards from './cards.json'
import figures from './figures.json'
import './reader.css'
const mem=new Map(),waiting=new Map()
window.chemPage=(id,data)=>{
 if(!waiting.has(id))return
 mem.set(id,data)
 if(mem.size>8)mem.delete(mem.keys().next().value)
 waiting.get(id).resolve(data);waiting.delete(id)
}
export function pageData(b,num){
 const id=(b+1)+'/'+num
 if(mem.has(id))return Promise.resolve(mem.get(id))
 if(waiting.has(id))return waiting.get(id).promise
 const script=document.createElement('script')
 let resolve,reject
 let promise=new Promise((yes,no)=>{resolve=yes;reject=no})
 waiting.set(id,{resolve,reject,promise})
 script.onload=script.onerror=()=>{script.remove();if(waiting.has(id)){waiting.delete(id);reject(new Error('未找到教材图像，请解压完整资源包。'))}}
 script.src='pages/'+id+'.js';document.head.append(script)
 return promise
}
import {paper,locator,label,sourceFor,parseSource} from "./refs"
import evidence from './evidence.json'
function support(b,num){
 const s=evidence[sourceFor(b,num)]
 if(!s)return ''
 const pages=(s.connect||[]).map(key=>{const p=parseSource(key);return btn('page:'+p.b+':'+p.p,'BookOpen',p.label,'ref')})
 return `<div class="rHint col gapSmall"><b>教学参考</b>${s.brief?'<p>'+esc(s.brief)+'</p>':''}${s.caution?'<p class="rWarn">'+esc(s.caution)+'</p>':''}
  ${[s.authority,s.also].map((url,i)=>url?'<a href="'+esc(url)+'" rel="noreferrer" target="_blank">'+esc((i?s.alsoName:s.authorityName)||'参考资料')+' ↗</a>':'').join('')}${pages.join('')}</div>`
}
export {paper,locator,label}
export const captionFor=(b,num)=>{
 let p=paper(b,num),l=findLesson(b,p)
 if(l)return cards[l.id].topics.filter(x=>x[0]===p).map(x=>x[1]).join(' / ')||l.title
 let c=chapters.find(ch=>ch.book===b&&p>=ch.review&&p<=ch.end)
 if(c)return c.title+' · 章末自我评价'
 let ch=chapters.find(ch=>ch.book===b&&ch.start===p)
 if(ch)return ch.title
 if(num===books[b].periodic)return '元素周期表'
 if(num===1)return '封面'
 if(num===books[b].pages)return '封底'
 if(p>=books[b].appendix&&num<books[b].periodic)return '附录'
 if(num>books[b].periodic)return '书后页'
 if(p<=0)return '书前页'
 return '章间页'
}
export function viewPage(b,p){
 b=+b;p=+p
 if(!books[b]||!Number.isInteger(p))return
 let num=books[b].offset+p
 if(num<1||num>books[b].pages)return
 let layer='image',turn=0,zoom=1,X=0,Y=0,mask=false,io,dispose,gen=0
 const d=$('#modal')
 function show(){
  let book=books[b],l=findLesson(b,paper(b,num)),ci=captionFor(b,num),gv=++gen
  dispose?.();turn=num===book.periodic?1:0;zoom=1;X=Y=0;mask=false
  modal(label(b,num)+'　'+ci,`
   <div class="readerMain"><div class="readFrame"><div class="readerMedia"></div><div class="curtain" hidden><button id="curtainGrip" aria-label="拖动遮挡条">拖动揭示</button></div></div>
    <aside class="rRail col gap scroll">
    <div class="row gapSmall">${btn('pv:-1','ChevronLeft','','','上一页')}<input id="pgNum" type="number" inputmode="numeric" min="1" max="${book.pages}" value="${num}" aria-label="PDF 页号">${btn('pv:1','ChevronRight','','','下一页')}</div>
    <small>PDF 页号 / ${book.pages}　${paper(b,num)>0&&paper(b,num)<=book.last?'纸书 '+paper(b,num):''}</small>
    <div class="row gapSmall wrap">${btn('rzoom:-1','ZoomOut','','','缩小')}${btn('rzoom:1','ZoomIn','','','放大')}${btn('rotPage','RotateCw','','','顺时针旋转')}${btn('resetPage','Focus','','','适应页面')}</div>
    ${btn('maskPage','EyeOff','遮挡下方')}${btn('togglePage','FileText',layer==='image'?'检索文字':'返回图像')}
    ${figures[(b+1)+'/'+num]?.length?btn('pagePlates:'+b+':'+num,'Image','本页图表 '+figures[(b+1)+'/'+num].length):''}
    ${l?btn('go:prep:'+l.id,'Presentation','本节备课'):''}
    ${btn('mineBase:'+sourceFor(b,num),'Pencil','','','用本页改稿')+btn('pageCollect:'+b+':'+num,'FilePlus2','加入素材夹','primary')}
    <a class="btn origLink" rel="noopener" target="_blank" href="books/${book.asset}#page=${num}">${ic('ExternalLink')}原始 PDF</a>
    ${support(b,num)}<p class="caption">在图像上拖动或双指缩放。可用方向键翻页。</p></aside>
   </div>`,'reader')
  $('.reader .modalHead h2').title=ci
  const area=$('.readerMedia'),frame=$('.readFrame')
  $('#pgNum').onchange=e=>to(+e.target.value)
  $('#pgNum').onkeydown=e=>{if(e.key==='Enter')e.target.blur()}
  $('[data-act="pv:-1"]').disabled=num<=1
  $('[data-act="pv:1"]').disabled=num>=books[b].pages
  function to(n){if(Number.isInteger(n)&&n>=1&&n<=book.pages){num=n;show()}else $('#pgNum').value=num}
  let pic,pointers=new Map()
  function paint(){
   if(!pic||!pic.naturalWidth)return
   let w=pic.naturalWidth,h=pic.naturalHeight,swap=turn%2
   const ratio=Math.min(area.clientWidth/(swap?h:w),area.clientHeight/(swap?w:h))
   const scale=zoom*ratio
   const mx=Math.max(0,((swap?h:w)*scale-area.clientWidth)/2),my=Math.max(0,((swap?w:h)*scale-area.clientHeight)/2)
   X=clamp(X,-mx,mx);Y=clamp(Y,-my,my)
   pic.style.width=w*scale+'px';pic.style.height=h*scale+'px'
   pic.style.transform='translate(-50%, -50%) translate('+X+'px,'+Y+'px) rotate('+turn*90+'deg)'
  }
  function amplify(k,x=area.clientWidth/2,y=area.clientHeight/2){
   let old=zoom;zoom=clamp(zoom*k,1,6)
   X+=(zoom/old-1)*(X+area.clientWidth/2-x)
   Y+=(zoom/old-1)*(Y+area.clientHeight/2-y)
   paint()
  }
  if(layer==='image'){
   area.innerHTML='<span class="rWait">正在打开原页…</span>'
   pageData(b,num).then(data=>{
    if(gv!==gen||!area.isConnected)return
    area.innerHTML='<img draggable="false" alt="教材原页">'
    pic=$('img',area);pic.onload=paint;pic.src=data
   }).catch(e=>{area.textContent=e.message})
   const distance=()=>{let [a,c]=[...pointers.values()];return Math.hypot(a.x-c.x,a.y-c.y)}
   area.onwheel=e=>{e.preventDefault();let r=area.getBoundingClientRect();amplify(Math.exp(-e.deltaY*.0016),e.clientX-r.left,e.clientY-r.top)}
   touchDrag(area);area.onpointerdown=e=>{pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});area.setPointerCapture(e.pointerId)}
   area.onpointermove=e=>{const orig=pointers.get(e.pointerId);if(!orig)return
    let pre=pointers.size===2?distance():0
    pointers.set(e.pointerId,{x:e.clientX,y:e.clientY})
    if(pre){let [a,c]=[...pointers.values()],r=area.getBoundingClientRect();amplify(distance()/pre,(a.x+c.x)/2-r.left,(a.y+c.y)/2-r.top)}
    else{X+=e.clientX-orig.x;Y+=e.clientY-orig.y;paint()}
   }
   area.onpointercancel=area.onlostpointercapture=area.onpointerup=e=>pointers.delete(e.pointerId)
   area.ondblclick=e=>{let r=area.getBoundingClientRect();amplify(zoom>1?.1:2.2,e.clientX-r.left,e.clientY-r.top)}
   io=new ResizeObserver(paint);io.observe(area)
  }else{
   area.classList.add('textpage')
   area.innerHTML='<p>下列文字供检索定位，图表、公式、角标及条件请回到原图核对。</p><article class="excerpt">'+esc(texts[b][num-1]||'图像页或空白页，没有可提取的文字。')+'</article>'
   $$('[data-act^="rzoom:"],[data-act="rotPage"],[data-act="resetPage"],[data-act="maskPage"]').forEach(btn=>btn.disabled=true)
  }
  const grip=$('#curtainGrip')
  touchDrag(grip);grip.onpointerdown=e=>grip.setPointerCapture(e.pointerId)
  grip.onpointermove=e=>{if(grip.hasPointerCapture(e.pointerId))$('.curtain').style.top=clamp(e.clientY-frame.getBoundingClientRect().top,28,frame.clientHeight-20)+'px'}
  function key(e){
   if(!d.contains(area)||e.target.tagName==='INPUT')return
   if(['ArrowRight','PageDown','ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();to(num+(['ArrowLeft','PageUp'].includes(e.key)?-1:1))}
  }
  document.addEventListener('keydown',key)
  dispose=()=>{io?.disconnect();document.removeEventListener('keydown',key)}
  d.onclose=()=>{dispose?.();d.onclose=null}
  on({pv:n=>to(num+Number(n)),rzoom:n=>amplify(n>0?1.36:1/1.36),rotPage:()=>{turn=(turn+1)%4;paint()},resetPage:()=>{zoom=1;X=Y=0;paint()},togglePage:()=>{layer=layer==='image'?'text':'image';show()},maskPage:()=>{mask=!mask;$('.curtain').hidden=!mask;$('[data-act="maskPage"]').innerHTML=ic(mask?'Eye':'EyeOff')+' '+(mask?'移除遮挡':'遮挡下方')}})
 }
 show()
}
