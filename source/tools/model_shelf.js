// Standalone export of the app's own lab. The live view and picking use
// src/lab, not alternate renders. Prebuilt native objects retain their bytes.
import '../src/app.css'
import {lab} from '../src/lab'
import {ink} from '../src/ink'
import '../src/large.css'
import {$,btn,books,close,copy,esc,ic,modal,on,run,save,toast} from '../src/core'
import {nativeInspector,meshButtons} from '../src/nativeReview'
import './model_shelf.css'

const data=JSON.parse($('#native-data').textContent)
const {catalog,geometries}=data
const decode=b64=>Uint8Array.from(atob(b64),s=>s.charCodeAt(0))
const shared=decode(data.mesh)
const makeGLB=id=>new Blob([decode(catalog[id].prefix),shared],{type:'model/gltf-binary'})
nativeInspector(Object.fromEntries(Object.entries(catalog).filter(([,v])=>v.file).map(([id,v])=>
 [id,{name:v.name,sha256:v.sha256,bytes:async()=>new Uint8Array(await makeGLB(id).arrayBuffer())}])))
const refName=ref=>{
 const [b,p]=ref
 return books[b].name2+'　纸书第 '+p+' 页　/　PDF 第 '+(p+books[b].offset)+' 页'
}
const title=id=>catalog[id].name
const unit=t=>t.model==='分子'?'Å':t.unit
const record=id=>{
 const {source,additional,kind,name,file,sha256,origin,tip}=catalog[id]
 return {id,name,kind,source,additional,origin,tip,file,sha256,geometry:geometries[id]}
}
function current(){
 const [root,part,left,right]=$('#app').dataset.visual.split('/')
 return [left,right].filter(Boolean).map(k=>[root,part,k].join('/')).filter(id=>Object.hasOwn(catalog,id))
}
function files(ids){
 return ids.map((id,i)=>{
  const obj=geometries[id],v=catalog[id]
  return `<div class="shelfRow"><div class="shelfMeta"><b>${esc(title(id))}</b><div>${esc(v.origin||obj.source||obj.model)}${unit(obj)?'　·　'+esc(unit(obj)):''}</div></div>
   <div class="row wrap gapSmall">${v.file?meshButtons(id)+btn('getBinary:'+i,'Box','三维文件 GLB','primary'):''}
    ${btn('getData:'+i,'FileText','数据 JSON','ghost')}</div></div>`
 }).join('')
}
function fileInfo(){
 const ids=current(),cloud=ids.some(id=>!catalog[id].file)
 modal('保存与取材',`<div class="shelfContent prose">
  ${files(ids)}
  ${cloud?'<p>原子轨道按概率密度 |ψ|² 抽样显示。可保存参数和说明，动态点云请用本页演示。</p>':
  '<p>GLB 保留三维网格和原始姿态。当前视角、缩放、标记和辅助线不写进文件。坐标、结构说明和数据来源见 JSON。</p>'}
  <h3>保存当前模型组合</h3>
  <p>双击保存的文件会先看到这组模型。文件内含整个三维库，断网也可以切换模型、旋转和测量。</p>
  <div class="row wrap gapSmall">${btn('saveEntry','MonitorPlay','保存互动网页','chosen')+btn('shareShelf','Copy','复制给 Kimi','ghost')}</div>
  <h3>在 PowerPoint 中使用</h3>
  <div class="row wrap gapSmall">${meshButtons()}<small>从课件中核对原生三维文件</small></div>
  <p>在支持三维的桌面版 PowerPoint 中使用「插入 → 3D 模型 → 此设备」，选取 GLB。要测角、对比和切换结构，可把互动网页一起带到教室。放映模式的手势和外部链接须用学校电脑实测。</p>
 </div>`)
}
function hint(id){
 const a=record(id)
 return [a.name,id,a.source,...a.additional,a.geometry.source||a.origin,a.geometry.url].filter(Boolean).join('　')
}
function explain(){
 modal('三维模型库使用说明',`<div class="prose">
  <h3>直接触摸三维结构</h3>
  <p>点「全部」按化学式或名称找模型。单指拖旋，双指缩放。也可以点「微调」和加减按钮。点「测量」后依次选两个或三个粒子，双原子分子只能测距。三个点须在同一结构中，第二点是角顶。</p>
  <p>试着选水分子的氢、氧、氢。点「正视」看清夹角，再点「侧视」看两个氢前后重合，空间角始终约为 104.5°。点「转回」回到选完三点时的视角。三点共线时，按钮改为「横看」和「沿轴」。</p>
  <p>在分子中点「对比」可以同时观察两种结构。点「设置与下载」查看数据来源和渲染方式。模型的大小与屏幕投影不能直接作为距离或键角读数。</p>
  <h3>从课件直接看网格</h3>
  <p>点「保存与取材 → 查看网格」，可转动 GLB 中真实的三角面。要核对课件中的对象，请选「核对 PPTX 或 GLB」，打开完整课件，点左侧页码切换模型。只在本机读取文件。</p>
  <h3>备课时带走</h3>
  <p>点「保存与取材」保存三维对象、数据或本组互动网页，或复制选材要求给 Kimi。此文件是化学视界的离线三维导出，原页与课件索引在完整教材库中。</p>
  <p>分子用核间距，晶体用对应的晶格或归一化单位。晶体片段不表示一个独立分子。计算构象、理想化与实验坐标须分别说明。</p>
  <div class="row wrap gapSmall">${btn('fileInfo','Download','保存与取材','primary')+btn('credits','Info','版本和许可','ghost')}</div>
 </div>`)
}
let cleanup
function show(){
 const [root,type,id,right]=location.hash.slice(1).split('/').map(k=>{try{return decodeURIComponent(k)}catch{return ''}})
 if(!location.hash)return render(data.entry.split('/').slice(1))
 render(root==='lab'?[type,id,right]:['mol','CH4'])
}
function render([type,key,right]){
 close()
 ink.end()
 cleanup?.()
 document.body.classList.remove('focusMode')
 const app=$('#app')
 app.className='lab';app.replaceChildren();app.scrollTop=0
 cleanup=lab(type,key,right,()=>files(current()))
 const ids=current()
 document.title=ids.map(title).join(' 与 ')+' · 化学视界'
 $('#native-count').textContent=ids.length===2?'结构对比':({'mol':'414 个分子','solid':'24 个晶体与离子','cloud':'7 种原子轨道'}[catalog[ids[0]].kind]||'')
}
window.chemRoute=(...parts)=>{
 if(parts[0]!=='lab')return explain()
 const route='#'+parts.map(encodeURIComponent).join('/')
 if(location.hash===route)show()
 else location.hash=route
}
on({
 close,help:explain,fileInfo,ink:()=>ink.start(),
 full:async()=>{try{
  if(document.fullscreenElement)await document.exitFullscreen()
  else await document.documentElement.requestFullscreen()
 }catch{toast('请使用浏览器菜单进入全屏')}},
 go:(...parts)=>window.chemRoute(...parts.slice(0,-1)),
 page:(b,p)=>{
  const code='B'+(+b+1)+'-P'+p
  const phrase=refName([+b,+p])
  modal('教材定位',`<div class="prose"><h3>${esc(phrase)}</h3><p>本文件只收录三维结构。需要原图和教学上下文时，在化学视界完整版的备课资料中打开这一页。</p><p>教材来源 ID　<b>${esc(code)}</b></p>${btn('referenceCopy:'+code,'Copy','复制原页取材要求','chosen')}</div>`)
 },
 referenceCopy:code=>copy('请用化学视界 read_chemistry_page 查看原图，传入 '+JSON.stringify({source:code,image:true})+'。请把原书表述和模型说明分开。'),
 getBinary:index=>{
  const id=current()[Number(index)]
  if(!catalog[id]?.file)return
  const name=catalog[id].file.split('/').pop()
  save(name,makeGLB(id))
 },
 getData:index=>{
  const id=current()[Number(index)]
  if(!catalog[id])return
  save(catalog[id].stem+'.json',JSON.stringify(record(id),null,2)+'\n','application/json')
 },
 shareShelf:()=>{
  const ids=current(),route=$('#app').dataset.visual
  const modelName=id=>geometries[id].name||title(id)
  const two=ids.filter(id=>geometries[id].model==='分子'&&geometries[id].positions.length===2)
  const angles=ids.filter(id=>geometries[id].positions?.length>=3)
  copy('请在我的高中化学课件中采用以下结构，版式按我的要求。通过化学视界 read_visual 核对模型和数据来源，使用 read_chemistry_page 核验教材原图。可结合其他可靠资料，分别注明条件。\n'+
   ids.map(hint).join('\n')+'\n'+(ids.every(id=>catalog[id].file)?'PPTX 可插入三维文件 '+ids.map(id=>catalog[id].file.split('/').pop()).join('、')+'。':'原子轨道使用互动点云。')+
   ' HTML 可使用本机三维模型库的入口 #'+route+' 或通过 export_materials 导出独立交互。请保留可追溯的结构、计量、单位和出处。'+
   (two.length?' '+two.map(modelName).join('、')+'为双原子分子，只测核间距，不安排分子内测角。':'')+
   (angles.length?' 讲解'+angles.map(modelName).join('、')+'的空间角时，可在同一结构中选三点，第二点为顶点。用正视与侧视观察投影变化，空间角取自坐标。三点共线时用横看与沿轴。':''))
 },
 saveEntry:()=>{
  const ids=current(),route=$('#app').dataset.visual
  // Copy the trusted static document, never the current DOM or annotations.
  const head=$('#shelf-head').textContent
  const start=JSON.stringify({...data,entry:route}).replace(/</g,'\\u003c')
  const code=$('#shelf-script').textContent
  const root=JSON.parse(head)
  save(ids.map(k=>catalog[k].stem).join(' 与 ')+'.html',
    root.a+head+root.b+start+root.c+code+root.d,'text/html;charset=utf-8')
 },
 credits:()=>modal('版本与开源许可',`<div class="prose"><p>化学视界 ${esc(data.stamp.version)}　·　${esc(data.stamp.sceneVersion)}</p><p>只在获授权的教学范围内使用。三维模型的参考资料见「设置与下载」及数据文件。使用的开源组件如下。</p><pre style="font:inherit;white-space:pre-wrap;overflow-wrap:anywhere">${esc(data.licenses)}</pre></div>`)
})
$('header').innerHTML=`<button class="brand" data-act="help" aria-label="化学视界 使用说明">${ic('Box',30)}<span>化学视界</span></button>
 <div class="shelfLabel"><b>三维模型库</b><small id="native-count"></small></div>
 <div class="utilities">${btn('help','CircleHelp','使用说明','ghost','使用说明')+btn('fileInfo','Download','保存与取材','primary')+btn('ink','PenLine','','ghost','批注')+btn('full','Maximize','','ghost','全屏')}</div>`
document.addEventListener('fullscreenchange',()=>{
 const button=$('[data-act="full"]'),f=!!document.fullscreenElement
 button.innerHTML=ic(f?'Minimize':'Maximize')
 button.title=f?'退出全屏':'全屏'
 button.setAttribute('aria-label',button.title)
})
document.addEventListener('click',e=>{
 const el=e.target.closest('[data-act]')
 if(el&&!el.disabled)run(el.dataset.act,el)
})
$('#modal').addEventListener('click',e=>{
 if(e.target!==$('#modal'))return
 const b=e.target.getBoundingClientRect()
 if(e.clientX<b.left||e.clientX>b.right||e.clientY<b.top||e.clientY>b.bottom)close()
})
window.addEventListener('hashchange',show)
show()
