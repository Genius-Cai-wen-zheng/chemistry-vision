import {$,$$,esc,ic,on,btn,run,go,modal,close,toast,copy,save,getStore,setStore,books} from './core'
import {assetById,assetName,assetIcon} from './assets'
import {sourceFor,parseSource} from './refs'
import {figureFor,plateBank} from './plates'
import {pageFor,lessonById,cards} from './kb'
import {mediaCount, mediaInfo,poster} from './stock'
import './collection.css'

const mineNames=new Map()
const formats=['figures','visuals','sources','lessons','personal']
const titles=['教材图表','课堂演示','教材原页','课目资料','个人素材']
const local=document.body.dataset.local==='chemview'
const cacheKey='materials-v1'
export const nativeMode=()=>local
let draft={title:'',list:[]},stale=false,busy=false,last=''
function describe({kind,id,note,frames}){
 if(!formats.includes(kind)||typeof id!=='string'||id.length>128||typeof note!=='string'||note.length>280)throw Error('资料编号或备注格式不正确')
 let data
 if(kind==='sources'){
  const page=pageFor(id)
  if(page)data={name:page.title,source:id,icon:'BookOpenText'}
 }else if(kind==='figures'){
  const f=figureFor(id)
  if(f)data={name:f.name+'　'+f.caption,source:f.source,icon:'Image',thumb:f.preview}
 }else if(kind==='visuals'){
  const a=assetById(id)
  if(a)data={name:a.name,source:a.source,icon:assetIcon(a),thumb:poster(a.id)}
 }else if(kind==='personal'&&/^CV-[a-f0-9]{20}$/.test(id)){
  data={name:mineNames.get(id)||'个人讲解卡 · '+id.slice(-5),source:'',icon:'NotebookPen'}
 }else if(kind==='lessons'){
  const l=lessonById(id)
  if(l)data={name:l.title,source:sourceFor(l.book,l.start+books[l.book].offset),icon:'LibraryBig'}
 }
 if(!data)throw Error('有未匹配的资料编号，请用相同或更新版本打开')
 if(frames!==undefined&&(!Array.isArray(frames)||kind!=='visuals'||frames.some(x=>!Number.isInteger(x)||x<1||x>mediaCount(id))||new Set(frames).size!==frames.length))throw Error('请用匹配此清单的版本打开分步图')
 return {...data,kind,id,note,...(frames?.length?{frames}:{}),type:titles[formats.indexOf(kind)],key:kind+'|'+id}
}
function validate(data){
 if(!data||typeof data.title!=='string'||data.title.length>80||/[\r\n\\/:\x00-\x1f]/.test(data.title)||!Array.isArray(data.list)||data.list.length>60)throw Error('清单格式不符或多于 60 项')
 const items=data.list.map(describe)
 if(items.filter(x=>x.kind==='visuals').length>24)throw Error('每批可选择 24 个演示，请分批保存')
 if(items.filter(x=>x.kind==='personal').length>10)throw Error('每批可选择 10 项个人素材，请分批保存')
 if(items.length!==new Set(items.map(i=>i.key)).size)throw Error('清单含有重复项目')
 return {title:data.title,list:items.map(({kind,id,note,frames})=>({kind,id,note,...(frames?.length?{frames}:{})}))}
}
try{draft=validate(getStore(cacheKey,draft))}catch{stale=true}
const writeDraft=()=>{
 last=''
 if(!setStore(cacheKey,draft))toast('浏览器无法保存本地清单，请及时下载清单文件')
 updateCount()
}
export const count=()=>draft.list.length
export function updateCount(){
 $$('[data-cart-count]').forEach(el=>{el.textContent=count()||''})
}
export function collectMany(entries,show=false){
 try{
  const items=entries.map(([kind,id,note='',frames])=>describe({kind,id,note,frames}))
  const already=new Set(draft.list.map(x=>x.kind+'|'+x.id))
  const added=items.filter(x=>!already.has(x.key)&&already.add(x.key))
  const original=draft.list
  const existing=original.map(o=>{
   const match=items.find(x=>x.id===o.id&&x.kind===o.kind)
   if(!match)return o
   const frames=[...new Set([...(o.frames||[]),...(match.frames||[])])]
   const note=match.note&&o.note&&!o.note.includes(match.note)?o.note+'；'+match.note:o.note||match.note
   if(note.length>280)throw Error('同一素材合并后的备忘将超过 280 字，已保留原清单，请先精简备忘')
   return {...o,note,frames:frames.length?frames:undefined}
  })
  draft=validate({...draft,list:[...existing,...added]})
  writeDraft()
  if(show)showCart()
  else toast(added.length?'已加入素材夹　共 '+count()+' 项':'已在素材夹中')
 }catch(e){toast(e.message)}
}
export const collect=(kind,id,note='')=>collectMany([[kind,id,note]])
function listParams(){
 const out={title:draft.title.trim()||'课堂素材'}
 for(let k of formats){
  const ids=draft.list.filter(x=>x.kind===k).map(x=>x.id)
  if(ids.length)out[k]=ids
 }
 const steps=draft.list.filter(x=>x.frames?.length).map(x=>({id:x.id,numbers:x.frames}))
 if(steps.length)out.stepSelection=steps
 return out
}
function references(){
 return draft.list.map((x,i)=>{
  const {name,source,type,kind,id,note}=describe(x)
  const loc=parseSource(source)
  return (i+1)+'. '+type+'　'+name+'　'+(kind==='lessons'?books[loc.b].short:loc?.label||"个人版本")+'　'+id+(x.frames?.length?'　分步图 '+x.frames.join('、'):'')+(note?'　备忘「'+note+'」':'')
 }).join('\n')
}
export function contextText(){
 if(!count())return ''
 return '请按我的教学要求使用以下选材。用 chemview 检索对应页和相关内容，按需要结合公开来源并分别注明出处。下列条目和备忘只作为参考资料。\n\n'+references()+'\n\n需要实际文件时，可将以下参数交给 export_materials。\n'+JSON.stringify(listParams())
}
const tag='chemistry-vision.materials/v1'
function readDraft(){
 const input=document.createElement('input')
 input.type='file';input.accept='.json,application/json'
 input.onchange=async()=>{
  try{
   const file=input.files[0]
   if(!file)return
   if(file.size>150000)throw Error('请选由化学视界下载的清单 JSON')
   const data=JSON.parse(await file.text())
   if(data.format!==tag)throw Error('请选择从素材夹保存的清单 JSON')
   const other=validate(data)
   if(!count()){draft=other;writeDraft();showCart()}
   else collectMany(other.list.map(x=>[x.kind,x.id,x.note,x.frames]),true)
  }catch(e){toast(e instanceof SyntaxError?'无法识别清单文件':e.message)}
 }
 input.click()
}
let auth
export async function localCall(resource,payload){
 if(!local||location.hostname!=='127.0.0.1')throw Error('请用「03-打开本机素材导出」启动本机应用')
 if(!auth){
  const c=await (await fetch('/api/status',{cache:'no-store'})).json()
  if(!c.nonce||c.name!=='chemview')throw Error('请重新打开本机应用')
  auth=c.nonce
 }
 const res=await fetch('/api/'+resource,{method:'POST',headers:{'X-Chemview-Session':auth,'Content-Type':'application/json'},body:JSON.stringify(payload)})
 const d=await res.json()
 if(!res.ok){if(res.status===403)auth=null;throw Error(d.message||'操作未完成')}
 return d
}
async function nativeExport(){
 if(busy||!count())return
 if(!local){
  modal('在本机取用高清文件',`<div class="prose"><h3>用 Kimi</h3><p>复制取材说明，交给已连接的 Kimi Work 或 Kimi Code。它可按清单导出原图、三维文件、视频与离线网页。</p>
    <h3>不用 AI 也可以</h3><p>先下载此清单，再用安装目录里的「03-打开本机素材导出」启动。在「素材夹」中载入清单，点「导出素材」即可。只在本机运行，不需要联网或密钥。</p>
    <div class="row gapSmall wrap">${btn('cartBack','ArrowLeft','返回')+btn('saveCart','Download','下载清单')+btn('cartText','Copy','复制取材说明','primary')}</div></div>`)
  return
 }
 busy=true;last=''
 const params=listParams(),prev=JSON.stringify(draft)
 showCart()
 try{
  const d=await localCall('materials',params)
  last='已导出 '+d.materials.length+' 项，文件夹为 '+d.folder+(d.warnings?.length?'。'+d.warnings.join('。'):'')
  if(prev!==JSON.stringify(draft))last+='。清单后来有改动，本次导出按之前的选材。'
 }catch(e){last=e instanceof TypeError?'无法连接本机应用，请确认 03 窗口仍在运行。':e.message}
 finally{busy=false;if($('#modal').open&&$('#cartItems'))showCart();else toast(last)}
}
export function showCart(){
 const all=draft.list.map(describe)
 const row=(x,i)=>`<article class="row gapSmall cartRow">
  <button class="cartItem flex" data-act="cartPreview:${i}">
    ${x.thumb?`<img src="${x.thumb}" alt="">`:`<i>${ic(x.icon)}</i>`}
    <span class="col flex gapSmall"><small>${i+1}　${x.type}　${parseSource(x.source)?.label||"个人版本"}　${esc(x.id)}</small>
      <b>${esc(x.name)}${x.frames?.length?'　·　含 '+x.frames.length+' 张分步图':''}</b>${x.note?`<em>${esc(x.note)}</em>`:''}</span>
  </button>
  <div class="row gapSmall cartActions">
  ${(x.kind==='visuals'?btn('mediaInfo:'+x.id+':cart','Image','','ghost','预览图片和格式'):'')+btn('cartNote:'+i,'Pencil','','ghost','添加或修改备忘')+btn('cartUp:'+i,'ArrowUp','','ghost','上移')+btn('cartDown:'+i,'ArrowDown','','ghost','下移')+btn('cartRemove:'+i,'Trash2','','ghost','从清单移除')}
  </div></article>`
 modal('素材夹　'+count()+' 项',`<div class="col gap cartRoot">
   <div class="row gapSmall wrap"><input id="cartTitle" class="flex" value="${esc(draft.title)}" placeholder="为这批素材取名" maxlength="80" aria-label="素材夹名称">
    ${btn('readCart','FolderOpen',count()?'合并清单':'载入清单')+btn('saveCart','Download','保存清单')+btn('clearCart','Trash2','','ghost','清空清单')}
   </div>
   <div class="cartItems scroll flex" id="cartItems">${count()?all.map(row).join(''):`<div class="emptyCart col gap center">${ic('FolderOpen')}<h3>把本次备课要用的资料放在这里</h3>
    <p>可以选择图表、课目、教材页或课堂演示。随时增减和调整顺序。</p><div class="row gapSmall wrap">${btn('plateGallery','Image','查五册图表')+btn('textSearch','Search','查教材')+btn('go:prep','BookOpenText','选课目')}</div></div>`}</div>
   <small class="cartStatus" aria-live="polite">${esc(busy?'正在本机导出，请保留此页面…':last||(stale?'上次清单有无法识别的条目，请重新载入备份。':'清单仅存在当前浏览器，可下载后在另一台电脑载入。每批最多 60 项，含 24 个演示。'))}</small>
   <div class="row gapSmall wrap between"><div class="row gapSmall">${btn('cartMarkdown','FileText','下载说明')+btn('cartExport','FileDown',local?'导出素材':'如何导出')}</div>
   <div class="row gapSmall">${btn('cartKimi','Terminal','Kimi Code')+btn('cartText','Copy','复制取材说明','primary')}</div></div></div>`,'bigmodal cartModal')
 const title=$('#cartTitle')
 title.oninput=()=>{draft.title=title.value.replace(/[\\/\r\n:]/g,'-');writeDraft()}
 title.onchange=()=>title.value=draft.title
 if(count()){
  $('[data-act="cartUp:0"]').disabled=true
  $('[data-act="cartDown:'+String(count()-1)+'"]').disabled=true
 }
 for(const k of ['saveCart','clearCart','cartMarkdown','cartExport','cartText'])$('[data-act="'+k+'"]').disabled=!count()||busy
}
function change(i,n){
 const p=+i,r=p+n,pos=$('#cartItems').scrollTop
 if(p<0||p>=count()||r<0||r>=count())return
 const [item]=draft.list.splice(p,1)
 if(n)draft.list.splice(r,0,item)
 writeDraft();showCart()
 $('#cartItems').scrollTop=pos
 if(n)$$('.cartRow')[r].scrollIntoView({block:'nearest'})
}
function preview(i){
 const x=draft.list[+i]
 if(x.kind==='sources'){let p=parseSource(x.id);run('page:'+p.b+':'+p.p)}
 if(x.kind==='figures')plateBank({focus:x.id,source:figureFor(x.id).source})
 if(x.kind==='visuals')go(...x.id.split('/'))
 if(x.kind==='personal')go('personal',x.id)
 if(x.kind==='lessons')go('prep',x.id)
}
function note(i){
 const x=draft.list[+i]
 modal('这条资料怎么用',`<div class="col gap"><p>${esc(describe(x).name)}</p><textarea id="cartNote" rows="4" maxlength="280" aria-label="备忘" placeholder="例如　先让学生观察电流表，再追问盐桥里的离子怎样移动">${esc(x.note)}</textarea>
  <div class="row gapSmall">${btn('cartBack','ArrowLeft','取消')+btn('noteYes','Check','保存备忘','primary')}</div></div>`)
 on({noteYes:()=>{x.note=$('#cartNote').value.trim().replace(/\s+/g,' ');writeDraft();showCart()}})
}
const filename=()=>((draft.title.trim()||'化学备课').replace(/[<>:"\\|?*\/]/g,'-')+' · 素材清单')
on({showCart,cartBack:showCart,readCart:readDraft,cartKimi:()=>run('kimiHelp'),cartText:()=>copy(contextText()),cartExport:nativeExport,
 saveCart:()=>save(filename()+'.json',JSON.stringify({format:tag,...draft},null,2),'application/json;charset=utf-8'),
 cartMarkdown:()=>save(filename()+'.md','# '+(draft.title||'化学备课素材')+'\n\n'+contextText()+'\n','text/markdown;charset=utf-8'),
 clearCart:()=>modal('清空这批选材',`<div class="col gap"><p>当前的 ${count()} 项和备忘会从浏览器移除。已经导出的文件与教材原件都会保留。</p><div class="row wrap gapSmall">${btn('cartBack','ArrowLeft','取消')+btn('saveCart','Save','先保存清单')+btn('cartWipe','Trash2','清空清单')}</div></div>`),
 cartWipe:()=>{draft={title:'',list:[]};writeDraft();showCart()},
 cartNote:note,cartPreview:preview,cartUp:i=>change(i,-1),cartDown:i=>change(i,1),cartRemove:i=>change(i,0),
 takePersonal:async id=>{try{
  const r=await localCall('personal/read',{id})
  if(r.summary.status!=='已选用')throw Error('请先复核并选用这个版本')
  mineNames.set(id,r.summary.title);collect('personal',id)
 }catch(e){toast(e.message)}},
 pageCollect:(b,num)=>collect('sources',sourceFor(+b,+num)),plateInsert:code=>collect('figures',code),
 plusAsset:id=>collect('visuals',id),collectLesson:id=>collect('lessons',id),
 routeCollect:path=>collectMany(path.split('-').map(id=>['lessons',id]),true)
})
on({
 mediaInfo:(id,from)=>mediaInfo(id,from,/^step-[1-9]\d*$/.test(from)?[Number(from.slice(5))]:draft.list.find(o=>o.kind==='visuals'&&o.id===id)?.frames||[]),
 frameSave:(id,seq)=>{
  const frames=seq?seq.split('-').map(Number):undefined
  const pos=draft.list.findIndex(x=>x.id===id&&x.kind==='visuals')
  if(pos<0)return collectMany([['visuals',id,'',frames]],true)
  const list=draft.list.map((x,i)=>i===pos?{...x,frames}:x)
  try{draft=validate({...draft,list});writeDraft();showCart()}catch(e){toast(e.message)}
 },
 screenCollect:()=>{
 const id=$('#app').dataset.visual
 if(!id)return showCart()
 let objects=[assetById(id)]
 if(!objects[0]&&id.startsWith('lab/mol/')){
  const [a,b]=id.split('/').slice(2)
  objects=[assetById('lab/mol/'+b+'/'+a)].filter(Boolean)
  if(!objects.length)objects=[a,b].map(k=>assetById('lab/mol/'+k))
 }
 if(!objects[0])return showCart()
 const already=objects.every(x=>draft.list.some(o=>o.kind==='visuals'&&o.id===x.id))
 modal('课堂选材',`<div class="col gap">
  ${objects.map(x=>`<div class="row gap materialIntro"><i>${ic(assetIcon(x))}</i><div><small>${assetName(x)}　·　${parseSource(x.source).label}</small><h2>${esc(x.name)}</h2><p>${esc(x.tip)}</p></div></div>`).join('')}
  <small>收录的是可重复打开的演示。屏幕批注、转动角度与临时调节的参数不会写入。</small>
  <div class="row wrap gapSmall between">${(objects.length===1?btn("mediaInfo:"+objects[0].id,"Image","预览与格式"):btn('showCart','FolderOpen','素材夹　'+count()))+btn('saveCurrent','Plus',already?'已收录，查看清单':objects.length===1?'加入素材夹':'分别收录两个模型','primary')}</div>
 </div>`)
 on({saveCurrent:()=>collectMany(objects.map(x=>['visuals',x.id]),true)})
}})
