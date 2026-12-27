import {books,$,$$,btn,ic,esc,go,on,run,modal,close,copy,save,toast} from './core'
import {label,placeImage,sourceFor} from './refs'
import {pageCatalog,pageFor,bookSeg,wordsFor,bookColor} from './kb'
import {keyFor,canonical,indexWords} from './lexicon'
import {pageData} from './reader'
import './plates.css'
import {tabular,tableWords,showRows} from './rows'

export const plates=pageCatalog.flatMap(p=>p.figs.map(([name,caption,x,y,crop,kind,keywords],i)=>({
 page:p, code:p.source+'#'+(i+1), source:p.source,name,caption,crop,kind,
 preview:'previews/'+[p.b+1,p.num,i+1].join('_')+'.webp',
 index:indexWords([name,caption,keywords,tableWords(p.source+'#'+(i+1))].filter(Boolean).join('|'))
})))
const ids=new Map(plates.map(f=>[f.code,f]))
export const figureFor=code=>ids.get(code)
const families=[...new Set(plates.map(f=>f.kind))]
const link=new Map()
for(const f of plates)if(f.kind==='续表'){
 const g=plates.find(t=>t.page.b===f.page.b&&t.page.num+1===f.page.num&&t.name+'（续）'===f.name)
 if(!g)throw Error('缺少相邻表格 '+f.code)
 link.set(f,g);link.set(g,f)
}
export function findPlates({q='',book='all',kind='all',lesson='',source=''}={}){
 const raw=canonical(q).replace(/[–‐]/g,'-').replace(/\s/g,'')
 const number=/^[图表]\d+-\d+-\d+(\(续\))?$/.test(raw)
 const words=raw?wordsFor(q):[]
 const out=[]
 for(const f of plates){
  const p=f.page
  if(book!=='all'&&p.b!=book||lesson&&p.l?.id!==lesson||kind!=='all'&&f.kind!==kind||source&&source!==p.source)continue
  let score=0
  if(raw){
   if(raw.toUpperCase()===f.code||raw.toUpperCase()===f.source||canonical(f.name)===raw||canonical(f.caption).replace(/\s/g,'')===raw)score=10000
   else if(raw+'（续）'===f.name)score=9900
   else if(number||raw.includes('#'))continue
   else{
    for(const [i,t] of words.entries()){
     const w=i===0?2:1
     if(f.index.includes(t))score+=w*(10+Math.min(12,t.length))
     if(p.head.includes(t)&&score)score+=w*2
    }
    if(!score)continue
   }
  }
  out.push([score,f])
 }
 return out.sort((a,b)=>b[0]-a[0]).map(row=>row[1])
}
const shortCap=f=>f.caption.length<=50?f.caption:f.caption.slice(0,48)+'…'
export function plateCards(entries,mode='bank',choose='加入素材夹'){
 return entries.map(f=>`<article class="plateTile" style="${bookColor(f.page.b)}">
  <button type="button" class="plateMain" data-act="${mode}View:${f.code}" title="${esc(f.caption)}">
  <img loading="lazy" src="${f.preview}" alt="${esc(f.name)}">
  <span class="plateLabel"><small>${label(f.page.b,f.page.num)}　${esc(f.name)}</small><b>${esc(shortCap(f))}</b></span>
  </button><div class="row between gapSmall">
  ${btn(mode+'View:'+f.code,'Expand','查看','ghost')+btn(mode+'Add:'+f.code,'Plus',choose,'ghost accent')}
  </div></article>`).join('')
}
export function plateBank({q='',book='all',kind='all',source='',lesson='',pick,button,focus=''}={}){
 const choose=button||'加入素材夹'
 let list=[],start=0,top=0,timeout
 const dismiss=()=>{clearTimeout(timeout);$('#modal').onclose?.()}
 const add=f=>{if(!f)return;if(pick){dismiss();pick(f)}else run('plateInsert:'+f.code)}
 function launch(){
  dismiss()
  modal('教材图表库',`<div class="plateFilters col gapSmall">
   <div class="row gapSmall"><input id="findPlate" type="search" aria-label="查教材图表" placeholder="搜索图号、图名或内容，例如 铜锌原电池" autocomplete="off" class="flex" maxlength="90" value="${esc(q)}">
    <select id="plateKind" aria-label="图表类别"><option value="all">所有类别</option>${families.map(t=>`<option value="${esc(t)}" ${kind===t?'selected':''}>${esc(t)}</option>`).join('')}</select></div>
   <div class="row between wrap gapSmall"><div id="plateBooks"></div>
    <div class="row gapSmall"><span id="plateTotal" aria-live="polite"></span><div id="plateScope"></div></div></div>
  </div><div id="plateScroll" class="scroll flex"><div id="plateResults" class="plateGrid"></div><div id="plateMore"></div></div>`,'plateModal')
  const inp=$('#findPlate'),sc=$('#plateScroll')
  function grow(amount=24){
   const next=list.slice(start,start+amount)
   $('#plateResults').insertAdjacentHTML('beforeend',plateCards(next,'bank',choose))
   start+=next.length
   $('#plateMore').innerHTML=start<list.length?btn('bankMore','ChevronDown','更多图表　'+start+' / '+list.length,'full'):''
  }
  function draw(keep=false){
   clearTimeout(timeout)
   if(!inp.isConnected)return
   let prev=start;start=0
   q=inp.value.trim()
   $('#plateBooks').innerHTML=bookSeg(book,'plateBook')
   $('#plateScope').innerHTML=source||lesson?btn('clearScope','X',source?'仅此页':'仅本课','chosen'):''
   list=findPlates({q,book,kind,source,lesson})
   $('#plateTotal').textContent=list.length+' 张'
   $('#plateResults').innerHTML=list.length?'':'<div class="plateEmpty"><h3>没有匹配的图表</h3><p>可缩短关键词，或在五册完整原文中查找。</p>'+btn('plateAll','RotateCcw','重置条件')+'</div>'
   grow(keep?Math.max(prev,24):24)
   sc.scrollTop=keep?top:0
  }
  inp.oninput=()=>{clearTimeout(timeout);timeout=setTimeout(()=>draw(),110)}
  inp.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing){draw();inp.blur()}}
  $('#plateKind').onchange=e=>{kind=e.target.value;draw()}
  on({plateBook:b=>{book=b;source=lesson='';draw()},clearScope:()=>{source=lesson='';draw()},
   plateAll:()=>{source=lesson=inp.value='';book=kind=$('#plateKind').value='all';draw()},
   bankMore:()=>grow(),bankView:code=>{top=sc.scrollTop;view(ids.get(code))},bankAdd:code=>add(ids.get(code))})
  draw(true)
 }
 function view(f){
  if(!f)return
  dismiss()
  let viewer
  const p=f.page,pageLabel=label(p.b,p.num),other=link.get(f),at=list.indexOf(f)
  modal(pageLabel+'　'+f.name,`<div class="plateDisplay col flex">
    <div class="plateStage flex"></div>
    <div class="plateInfo col gapSmall">
    <div class="row between gapSmall wrap"><h3>${esc(f.caption)}</h3><div class="row gapSmall">
     ${tabular(f.code)?btn('plateTable','TableProperties','读取表格','plateTable'):''}
     ${btn('plateZoom:-1','ZoomOut','','','缩小')+btn('plateZoom:1','ZoomIn','','','放大')+btn('plateZoom:0','Focus','','','适应窗口')}
    </div></div>
    <div class="row between gapSmall wrap">
    <div class="row gapSmall">
    ${btn('backPlates','ArrowLeft','图表库')+btn('flipPlate:-1','ChevronLeft','','','上一张')+btn('flipPlate:1','ChevronRight','','','下一张')}
    ${other?btn('matePlate','BookOpenText',f.kind==='续表'?'表格上页':'查看续表'):''}</div>
    <div class="row gapSmall wrap">
    ${btn('platePage','BookOpen','完整原页')+btn('mineBase:'+f.code,'Pencil','','','用此图改稿')+btn('plateCode','Copy','','','复制给 Kimi 的图号 '+f.code)+btn('platePNG','Download','','','保存带出处的 PNG')+btn('selectPlate','Plus',choose,'primary')}
    </div></div></div></div>`,'plateViewer')
  const dialog=$('#modal'),area=$('.plateStage')
  let active=true
  const bye=()=>{active=false;viewer?.destroy();dialog.onclose=null;document.removeEventListener('keydown',keys)}
  const flip=n=>{if(at>=0&&list[at+n])view(list[at+n])}
  const keys=e=>{if(e.key==='ArrowLeft')flip(-1);if(e.key==='ArrowRight')flip(1)}
  document.addEventListener('keydown',keys);dialog.onclose=bye
  $('[data-act="flipPlate:-1"]').disabled=at<=0
  $('[data-act="flipPlate:1"]').disabled=at<0||at>=list.length-1
  pageData(p.b,p.num).then(url=>{
   if(active&&area.isConnected)viewer=placeImage(area,url,f.crop,p.num===books[p.b].periodic?1:0)
  }).catch(e=>area.textContent=e.message)
  on({backPlates:launch,plateTable:()=>{bye();showRows(f,view,other,add)},flipPlate:k=>flip(+k),matePlate:()=>view(other),platePage:()=>{bye();run('page:'+p.b+':'+p.p)},
   plateZoom:t=>+t?viewer?.zoom(+t>0?1.4:1/1.4):viewer?.reset(),selectPlate:()=>add(f),
   plateCode:()=>copy(f.name+' '+f.caption+'（'+pageLabel+'），figure 用 '+f.code),
   platePNG:async()=>{try{await savePlate(f)}catch(e){toast('保存失败，请确认教材页文件完整。')}}})
 }
 if(focus&&ids.has(focus)){list=findPlates({q,book,kind,lesson,source});view(ids.get(focus))}else launch()
}
async function savePlate(f){
 const p=f.page,img=new Image()
 img.src=await pageData(p.b,p.num)
 await img.decode()
 const [x,y,w,h]=f.crop
 const X=u=>Math.round(img.width*u/1000),Y=u=>Math.round(img.height*u/1000)
 const a=X(x),b=Y(y),w0=X(x+w)-a,h0=Y(y+h)-b
 const rotate=p.num===books[p.b].periodic,W=rotate?h0:w0,H=rotate?w0:h0
 const cv=document.createElement('canvas'),c=cv.getContext('2d')
 const credit=label(p.b,p.num)+'　'+f.name+'　·　山东科学技术出版社'
 const fontSize=Math.max(13,Math.min(23,Math.round(W/32)))
 const font=fontSize+'px "Microsoft YaHei",sans-serif'
 c.font=font
 cv.width=Math.max(W,Math.ceil(c.measureText(credit).width)+40)
 cv.height=H+fontSize*3
 c.fillStyle='#fff';c.fillRect(0,0,cv.width,cv.height)
 c.save()
 c.translate(Math.round((cv.width-W)/2),0)
 if(rotate){c.translate(h0,0);c.rotate(Math.PI/2)}
 c.drawImage(img,a,b,w0,h0,0,0,w0,h0)
 c.restore()
 c.fillStyle='#425e75';c.font=font;c.textAlign='center';c.fillText(credit,cv.width/2,H+fontSize*1.95)
 const blob=await new Promise(resolve=>cv.toBlob(resolve,'image/png'));if(!blob)throw Error('无法生成图片')
 const name=(f.source+' '+f.name+' '+shortCap(f)).replace(/[\\/:*?"<>|]/g,'-')
 save(name+'.png',blob)
}
on({searchPlates:options=>plateBank(options),plateGallery:()=>plateBank(),pagePlates:(b,num)=>plateBank({book:+b,source:sourceFor(+b,+num)}),
   lessonView:code=>{let page=ids.get(code)?.page;if(page)plateBank({book:page.b,lesson:page.l?.id||'',focus:code})},
   lessonAdd:code=>run('plateInsert:'+code)})
