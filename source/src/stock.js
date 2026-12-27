import {$,$$,ic,btn,seg,modal,esc,toast,clamp,on,go,run,copy} from './core'
import {assets,assetKinds,assetById,assetIcon,assetName} from './assets'
import {parseSource} from './refs'
import {transferQuery,transferScore} from './reactionSearch'
import {containsWord} from './lexicon'
import files from '../work/build/visuals.json'
import {nativeInspector,meshButtons} from './nativeReview'
import digests from '../work/build/native-check.json'
import './stock.css'

const types={png:'配图',svg:'矢量图',glb:'三维模型',mp4:'视频',steps:'分步图',html:'互动网页',json:'结构数据'}
const data=id=>files[id]||['',[],[]]
nativeInspector(Object.fromEntries(Object.entries(digests).map(([id,sha256])=>[id,{
 name:assetById(id).name,sha256,bytes:async()=>{
  const url=new URL('data/media/'+data(id)[0]+'.glb',location.href)
  if(url.protocol==='file:')throw new Error('静态浏览时请直接选择已保存的 GLB 文件。')
  const result=await fetch(url,{mode:'same-origin',redirect:'error'})
  if(!result.ok)throw new Error('无法打开模型文件。请检查安装文件是否完整。')
  return new Uint8Array(await result.arrayBuffer())
 }
}])))
export const mediaCount=id=>data(id)[2].length
export const mediaStepSource=(id,n)=>data(id)[2][Number(n)-1]?.[5]
export const mediaStepNames=id=>data(id)[2].map(x=>x[0])
export const poster=id=>'data/media/'+data(id)[0]+'.thumb.webp'
const kinds=id=>data(id)[1]
const denotation={svg:'SVG',glb:'3D',mp4:'MP4'}
const labels=a=>[...kinds(a.id).filter(k=>denotation[k]).map(k=>denotation[k]),...(mediaCount(a.id)?[mediaCount(a.id)+' 步']:[])]
const clean=s=>s.replace(/[\\/?*:|"<>]/g,'-').slice(0,90)
const two=n=>String(n).padStart(2,'0')
export const mediaArtwork=(id,n)=>'data/media/'+data(id)[0]+(n?'.s'+two(n):'')+'.webp'

let last={q:'',kind:'',fmt:'',position:0,limit:24}
export function stockGallery(resume=false){
 if(resume!==true)last={q:'',kind:'',fmt:'',position:0,limit:24}
 const opts=(o,key)=>Object.entries(o).map(([k,v])=>`<option value="${k}" ${k===last[key]?'selected':''}>${typeof v==='string'?v:v[0]}</option>`).join('')
 modal('演示库',`<div class="row gapSmall wrap stockTools">
 <label class="stockSearch row flex">${ic('Search')}<input id="assetQ" class="flex" type="search" placeholder="演示名称、关键词或化学式" aria-label="搜索演示" value="${esc(last.q)}"></label>
 <select id="assetFilter" aria-label="素材类别"><option value="">全部类别</option>${opts(assetKinds,'kind')}</select>
 <select id="assetFormat" aria-label="文件格式"><option value="">全部格式</option>${opts(types,'fmt')}</select>
 ${btn('showCart','FolderOpen','素材夹')}</div>
 <div class="row between gapSmall stockInfo"><small id="matches"></small><small>点缩略图可预览文件和分步图</small></div>
 <div id="assetList" class="scroll flex"></div>`,'stockroom')
 const box=$('#assetList')
 let list
 const paint=()=>{
   const r=last
   const tiles=list.slice(0,r.limit).map(a=>`<article class="stockCard">
    <button data-act="stockLook:${a.id}" class="stockThumb" aria-label="取用${esc(a.name)}"><img src="${poster(a.id)}" alt="${esc(a.name)}" loading="lazy" decoding="async">
    <span class="row gapSmall stockTags">${labels(a).map(t=>'<i>'+t+'</i>').join('')}</span></button>
    <small class="row gapSmall">${ic(assetIcon(a))}${assetName(a)}　·　${parseSource(a.source).label}</small>
    <h3>${esc(a.name)}</h3>
    <div class="row gapSmall between">${btn('go:'+a.id.replaceAll('/',':'),'Play','演示','ghost accent')+btn('plusAsset:'+a.id,'Plus','收录')}</div></article>`)
   box.innerHTML=tiles.length?`<div class="stockGrid">${tiles.join('')}</div>`+(r.limit<list.length?`<div class="row center stockMore">${btn('stockNext','ChevronDown','再看 '+Math.min(24,list.length-r.limit)+' 项')}</div>`:''):`<div class="col center gap stockEmpty">${ic('FileSearch')}<h3>没有符合条件的演示</h3><p>可以尝试化学式，或将格式改为“全部格式”。</p>${btn('browseAssets','RotateCcw','重置条件')}</div>`
   $('#matches').textContent=`共 ${list.length} 项　已显示 ${tiles.length} 项`
 }
 function draw(reset=true){
  if(reset)Object.assign(last,{q:$('#assetQ').value.trim(),kind:$('#assetFilter').value,fmt:$('#assetFormat').value,position:0,limit:24})
  const {q,kind,fmt,position}=last
  const pair=transferQuery(q)
  list=assets.filter(a=>(!kind||a.kind===kind)&&(!fmt||kinds(a.id).includes(fmt))&&(transferScore(a.reaction,pair)>0||containsWord([a.name,a.id,...a.keywords].join('|'),q)))
  if(pair)list.sort((a,b)=>transferScore(b.reaction,pair)-transferScore(a.reaction,pair))
  paint();box.scrollTop=position
 }
 $('#assetQ').oninput=()=>draw();$('#assetFilter').onchange=()=>draw();$('#assetFormat').onchange=()=>draw()
 draw(false)
 on({stockNext:()=>{last.limit+=24;let y=box.scrollTop;paint();box.scrollTop=y},stockLook:id=>{last.position=box.scrollTop;run('mediaInfo:'+id+':stock')}})
}

export function mediaInfo(id,source,chosen=[]){
 const a=assetById(id)
 if(!a)return
 const [key,f,steps]=data(id),base='data/media/'+key
 const canStep=!!steps.length,canPlay=f.includes('mp4')
 const path=()=>base+(frame?'.s'+two(frame):'')
 const origin=parseSource(a.source)
 let frame=chosen[0]||0,picks=new Set(chosen)
 let movie=false,view=frame?'steps':'intro'
 const back=source==='stock'?btn('stockResume','ArrowLeft','演示库','ghost'):source==='cart'?btn('showCart','ArrowLeft','素材夹','ghost'):''
 modal(a.name,`<div class="stockSplit">
  <div class="col gapSmall stockLeft">
   <div class="row gapSmall wrap">${back}<small class="row gapSmall stockCredit">${ic(assetIcon(a))}${assetName(a)}　·　${origin.label}</small><div class="flex"></div>${btn('go:'+id.replaceAll('/',':'),'Play','互动演示','chosen')}</div>
   <div class="stockImage flex"></div>
   <div class="stockCaption row gapSmall"></div>
   <div class="row gapSmall wrap stockFiles"></div>
  </div>
  <div class="col gap stockAside">
    <div id="stockModes"></div>
    <div id="stockDetails" class="scroll flex"></div>
    <div class="stockActions row gapSmall"></div>
  </div></div>`,'stockSingle')
 function draw(){
  const info=frame&&steps[frame-1],n=steps.length
  const ref=frame&&parseSource(info?.[5])||origin
  $('.stockCredit').innerHTML=ic(assetIcon(a))+esc(assetName(a))+'　·　'+esc(ref.label)
  const download=movie?base+'.mp4':path()+'.webp'
  const label=movie?'动态视频':frame?'分步图 '+two(frame)+' / '+two(n):'课堂配图'
  const note=frame?info[0]:a.name
  const box=$('.stockImage')
  box.innerHTML=movie?`<video controls playsinline preload="metadata" src="${download}" poster="${poster(id)}" aria-label="${esc(a.name)}"></video>`:`<img src="${download}" alt="${esc(note)}">`
  $('.stockCaption').innerHTML=`<strong>${label}</strong><span class="flex truncate" title="${esc(note)}">${esc(note)}</span>`+(frame?btn('stockMove:-1','ChevronLeft','','','上一张')+btn('stockMove:1','ChevronRight','','','下一张'):'')
  if(frame){
   $('[data-act="stockMove:-1"]').disabled=frame===1
   $('[data-act="stockMove:1"]').disabled=frame===n
  }
  $('.stockFiles').innerHTML=`<a href="${download}" download="${esc(clean(a.name+'-'+label))}${movie?'.mp4':'.webp'}" class="btn">${ic('Download')}${movie?'保存 MP4':'保存 WebP'}</a>`+
    (a.kind==='compare'?id.split('/').slice(2).map((key,i)=>localFile('lab/mol/'+key,'glb',(i?'右侧':'左侧')+' GLB')).join(''):localFile(id,'glb','保存 GLB'))+
    (!movie&&f.includes('svg')?`<a href="${path()}.svg" download="${esc(clean(a.name+'-'+label))}.svg" class="btn">${ic('Image')}保存 SVG</a>`:'')+
    btn('mineBase:'+id+(frame?'@'+frame:''),'Pencil','改稿')+btn('stockCopy','Copy','复制给 Kimi','ghost accent')
  $('#stockModes').innerHTML=seg([['intro','资料','Info'],...(canStep?[['steps','分步 '+n,'Layers']]:[]),...(canPlay?[['movie','视频','PlayCircle']]:[])],view,'stockTab')
  const pane=$('#stockDetails'),before=pane.scrollTop
  if(view==='steps'){
   const stepRef=id=>{
    const r=parseSource(id||a.source)
    return r?btn('page:'+r.b+':'+r.p,'BookOpen',r.label,'ref'):''
   }
   pane.innerHTML=`<div class="row gapSmall between stockAll"><small>选中要带走的步骤</small>${btn('stockAll',picks.size===n?'Minus':'Check',picks.size===n?'取消全选':'全选','ghost accent')}</div>
     <div class="col">${steps.map(([name,caption,explain,params,question,stepSource],i)=>`<div class="stepRow ${frame===i+1?'active':''}">
       <div class="row gapSmall"><button class="flex" data-act="stockAt:${i+1}"><b>${two(i+1)}</b><span>${esc(name)}</span></button>
        <button class="stepTake ${picks.has(i+1)?'picked':''}" data-act="stockPick:${i+1}" aria-label="选择第 ${i+1} 张" aria-pressed="${picks.has(i+1)}">${ic(picks.has(i+1)?'Check':'Plus')}</button></div>
       ${frame===i+1?`<div class="stepExplain">${params.length?`<dl>${params.map(([k,v])=>`<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join('')}</dl>`:''}${question?'<p><b>'+esc(question)+'</b></p>':''}<p>${esc(explain)}</p><small>${esc(caption)}</small><div>${stepRef(stepSource)}</div></div>`:''}
     </div>`).join('')}</div>`
   pane.scrollTop=before
   const active=$('.stepRow.active',pane)
   if(active){
    const y=active.offsetTop,bottom=y+Math.min(active.offsetHeight,pane.clientHeight)
    if(y<pane.scrollTop||bottom>pane.scrollTop+pane.clientHeight)pane.scrollTop=Math.max(0,y-5)
   }
  }else{
   pane.innerHTML=`<div class="stockNotes"><div class="row wrap gapSmall">${f.map(k=>`<span>${types[k]} ${k==='steps'?n:k.toUpperCase()}</span>`).join('')}</div>
    ${movie?'<h3>用于放映</h3><p>可把录制的演示直接插入支持 H.264 的课件。要调节参数，请打开互动演示。</p>':''}
    <h3>课堂观察</h3><p>${esc(a.tip)}</p>
    ${a.origin?`<h3>模型来源</h3><p>${esc(a.origin)}</p>`:''}
    <h3>取用方式</h3><p>收录后从素材夹导出，或复制编号给 Kimi Code、Kimi Work。网页课件可直接内嵌互动演示。${canStep?'纯 PPT 可用分步图逐次揭示。':''}</p>
    ${btn('page:'+ref.b+':'+ref.p,'BookOpen','查看关联教材','ref')}
    <small>${esc(a.id)}</small></div>`
   pane.scrollTop=0
  }
  $('.stockActions').innerHTML=btn('showCart','FolderOpen','','','我的素材夹')+btn('stockSelect','Plus',picks.size?'收录演示和 '+picks.size+' 张图':'收录到素材夹','primary flex')
 }
 on({
   stockCopy:()=>copy('化学视界　'+a.name+'\n调用 read_visual 查看 '+id+'，按需结合教材、公开资料与独立推理。用 export_materials 获取文件。\n'+JSON.stringify(args())),
   stockTab:k=>{view=k;movie=k==='movie';frame=k==='steps'?(frame||1):0;$('#stockDetails').scrollTop=0;draw()},
   stockAt:k=>{frame=+k;draw()},
   stockMove:d=>{frame=clamp(frame+Number(d),1,steps.length);draw()},
   stockAll:()=>{picks=picks.size===steps.length?new Set():new Set(steps.map((_,i)=>i+1));draw()},
   stockPick:k=>{const n=+k;frame=n;picks.has(n)?picks.delete(n):picks.add(n);draw()},
   stockSelect:()=>run('frameSave:'+id+':'+[...picks].join('-'))
 })
 function args(){
  const selected=picks.size?[...picks]:frame?[frame]:[]
  const settings={visuals:[id]}
  if(selected.length)settings.stepSelection=[{id,numbers:selected}]
  return settings
 }
 draw()
}
on({browseAssets:()=>stockGallery(),stockResume:()=>stockGallery(true)})


// Only the fully installed GUI exposes downloads. An exported HTML scene is
// standalone, and must never show dead links to the teacher's local library.
function localFile(id,ext,text){
 const meta=assetById(id),[key,formats]=data(id)
 if(!meta||!key||!formats.includes(ext))return ''
 return `<a class="btn" href="data/media/${key}.${ext}" download="${esc(clean(meta.name))}.${ext}">${ic(ext==='glb'?'Box':'PlayCircle')}${esc(text)}</a>`
}
export function labDownloads(type,models){
 const pair=models.length>1
 const ids=models.map(m=>'lab/'+type+'/'+m.id)
 const video=pair?localFile(ids[0]+'/'+models[1].id,'mp4','保存并排旋转视频 · MP4'):''
 const rows=ids.map((id,i)=>{
  const controls=(digests[id]&&location.protocol!=='file:'?meshButtons(id):'')+localFile(id,'glb','保存 GLB')+(video?'':localFile(id,'mp4','保存 MP4'))
  return controls?`<div class="row gapSmall wrap"><b class="flex">${esc(models[i].name)}</b>${controls}</div>`:''
 }).join('')
 return rows?`<section class="labFiles col gapSmall"><div class="row between wrap gapSmall"><h3>用于课件</h3>${meshButtons()}</div>${rows}${video}
   <small>${type==='cloud'?'轨道点云可保存为旋转视频。':'GLB 保存原始三维模型，可用支持三维的 PowerPoint 打开。'}MP4 播放预设旋转。需要测量和触控时，请在素材夹导出互动网页。</small></section>`:''
}
