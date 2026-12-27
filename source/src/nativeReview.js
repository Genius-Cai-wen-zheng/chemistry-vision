import {$,$$,btn,ic,on,go,esc,sub,modal,save} from './core'
import {decodeGLB,interact} from './nativeMesh'
import {inspectFile,meshDigest} from './nativeFiles'
import './nativeReview.css'

const labels={
 same:'原件一致',other:'与库内原件不匹配',invalid:'GLB 文件异常',
 external:'外部链接，未读取',broken:'未找到内嵌文件',large:'超出单个文件大小限制'
}
const format=n=>n.toLocaleString('zh-CN')
const nameOf=name=>esc(name.replace(/( · )([A-Za-z][A-Za-z0-9()]+)$/,(_,s,f)=>s+sub(f)))
const exposure='只在本机读取，不上传或修改原文件。'
const readable=e=>e instanceof Error&&/[\u4e00-\u9fff]/.test(e.message)?e.message:'无法读取此文件。请重新选择完整的 GLB 或未加密的 PPTX。'
const slide=x=>x.slide?'第 '+x.slide+' 页'+(x.hidden?' · 隐藏':''):'GLB'
const shapeButton=(k,name,icon)=>btn('meshView:'+k,icon,'','ghost',name)
export function meshButtons(id){
 return id?btn('meshShow:'+id,'Grid3x3','查看网格','chosen'):
   btn('meshFile','FileSearch','核对 PPTX 或 GLB','ghost')
}
export function nativeInspector(index){
 const lookup=new Map(Object.entries(index).map(([id,row])=>[row.sha256,id]))
 let active=null
 async function show(ident){
  modal('三维文件核对',`<div class="meshBox">
   <div class="meshTop"><div><b id="meshTitle">选择本机文件</b><small id="meshNote">${exposure}</small></div>
   <span id="meshSave"></span><input type="file" id="meshFile" accept=".pptx,.glb" aria-label="选择课件或三维文件" hidden>
   ${btn('meshPick','FolderOpen','打开 PPTX 或 GLB','primary')}</div>
   <div id="meshStatus" role="status"></div><div id="meshBody"></div>
  </div>`,'nativeReview')
  const dialog=$('#modal'),root=$('.meshBox',dialog)
  let view=null,file=null,selected=-1,serial=0
  function stop(){
   view?.dispose()
   view=null
  }
  function release(){
   ++serial;stop();file=null
   if(active===actions)active=null
   if(dialog.onclose===release)dialog.onclose=null
  }
  const current=token=>token===serial&&root.isConnected&&dialog.open
  function reset(){
   ++serial;stop();file=null;selected=-1
   dialog.classList.remove('meshOpen')
   $('#meshSave',root).replaceChildren()
   $('#meshBody',root).replaceChildren()
   $('#meshStatus',root).textContent=''
   $('#meshNote',root).textContent=exposure
   return serial
  }
  function empty(){
   $('#meshBody',root).innerHTML=`<section class="meshEmpty">
    <div>${ic('Box',40)}</div>
    <h3>课件里放了哪些三维模型？</h3>
    <p>打开 PPTX，按幻灯片顺序查看内嵌对象。也可以打开一个 GLB，核对它与库中 ${lookup.size} 份原件是否相同。</p>
    <p class="caption">图片、视频、网页链接不计入内嵌模型。检查结果仅说明文件对应关系，课堂放映和科学表述需另外核对。</p>
   </section>`
  }
  function status(s,failed=false){
   const el=$('#meshStatus',root)
   el.textContent=s
   el.classList.toggle('meshError',failed)
  }
  function error(e){
   reset()
   $('#meshTitle',root).textContent='未能完成核对'
   status(readable(e),true)
   empty()
  }
  function preview(i){
   if(!file||!file.rows[i])return
   stop()
   selected=i
   const selectedRow=file.rows[i]
   const {state,sha256,id}=selectedRow
   const obj=index[id],art=$('#meshArt',root)
   for(const el of $$('.meshList button',root))el.setAttribute('aria-pressed',el.dataset.act==='meshRow:'+i?'true':'false')
   delete art.dataset.id
   const stamp=sha256?`<details class="meshHash"><summary>查看 SHA-256</summary><code>${esc(sha256)}</code></details>`:''
   if(state!=='same'){
    art.innerHTML=`<div class="meshEmpty">${ic('CircleAlert',40)}
     <h3>${esc(slide(selectedRow))} · ${labels[state]}</h3>
     <p>此项没有与库内文件完全匹配。可能是其他来源、个人版本，或保存课件时被转换。请在原软件中查证，不能据此判断构型对错。</p>
     ${stamp}</div>`
    return
   }
   // Read exactly the bytes that came from this attachment, including the
   // embedded model from this slide. Ignore the Office fallback picture.
   const mesh=decodeGLB(file.objects.get(id))
   const {stats}=mesh
   art.innerHTML=`<div class="meshCap"><div>
      <b>${nameOf(obj.name)}</b><small>${file.kind==='pptx'?esc(slide(selectedRow))+' · ':''}${file.kind==='library'?'库内 GLB':'与库内 GLB 原件一致'}</small></div>
      <div class="seg" aria-label="曲面模式">${btn('meshView:solid','Box','实体')+btn('meshView:grid','Grid3x3','网格','chosen')}</div>
    </div>
    <div class="meshStage">
     <canvas tabindex="0" role="img" aria-label="${esc(obj.name)} 真实网格，可拖动旋转或使用下方按钮"></canvas>
     <div class="meshScale">100%</div>
     <div class="meshTip">${ic('Hand',17)} 拖动旋转　双指缩放</div>
    </div>
    <div class="meshPad">
     <div>${shapeButton('left','向左旋转','ArrowLeft')+shapeButton('right','向右旋转','ArrowRight')+shapeButton('up','向上旋转','ArrowUp')+shapeButton('down','向下旋转','ArrowDown')}</div>
     <div>${shapeButton('near','放大','ZoomIn')+shapeButton('far','缩小','ZoomOut')+btn('meshView:home','RotateCcw','复位','ghost')}</div>
    </div>
    <dl class="meshStats">${[['球体',stats.spheres],['杆段',stats.rods],['三角面',stats.triangles]].map(([k,v])=>'<div><dt>'+k+'</dt><dd>'+format(v)+'</dd></div>').join('')}</dl>
    <div class="meshFoot"><span>网格线表示曲面的分片。一个化学键可用多段杆表示。晶体中的连线可表示近邻或晶胞边界。</span>
     ${btn('meshStudy','Move3d','打开模型','chosen')}</div>
    ${stamp}`
   art.dataset.id=id
   const canvas=$('canvas',art),factor=$('.meshScale',art)
   canvas.dataset.triangles=stats.triangles
   canvas.dataset.renderer='glb-indexed-zbuffer'
   view=interact(canvas,mesh,(scale,grid)=>{
    factor.textContent=Math.round(scale*100)+'%'
    for(const el of $$('.meshCap button',art)){
     const yes=el.dataset.act==='meshView:'+(grid?'grid':'solid')
     el.classList.toggle('chosen',yes)
     el.setAttribute('aria-pressed',String(yes))
    }
   })
  }
  function results(doc,name){
   file=doc
   const pres=file.kind==='pptx',items=file.rows
   const count=items.filter(r=>r.state==='same').length
   const note=pres?file.slides+' 页　·　'+items.length+' 个三维对象　·　'+count+' 个匹配':
       (file.kind==='library'?'从 GLB 文件直接读取三角面':'仅核对文件。教学内容与实际放映需另验。')
   status('')
   $('#meshTitle',root).textContent=name
   $('#meshNote',root).textContent=note
   const rows=items.map((r,i)=>{
    const matched=r.state==='same'
    const icon=matched?'Box':'CircleAlert'
    return `<button data-act="meshRow:${i}">${ic(icon)}
      <span><small>${esc(slide(r))}</small>${matched?nameOf(index[r.id].name):esc(labels[r.state])}</span>
      ${ic('ChevronRight',17)}</button>`
   }).join('')
   const report='<p class="meshCaveat">只核对页面中直接嵌入的对象。原件一致仅说明文件相同，仍需核对讲解和放映。</p>'
   if(file.kind!=='library')$('#meshSave',root).innerHTML=btn('meshReport','FileDown','保存核对记录','ghost')
   if(items.length)dialog.classList.add('meshOpen')
   $('#meshBody',root).innerHTML=`<div class="meshSplit${pres&&items.length?' inDeck':''}">
    ${pres&&items.length?'<aside class="meshAside"><div class="meshList">'+rows+'</div>'+report+'</aside>':''}
    <section id="meshArt"></section>
   </div>${pres&&!items.length?'<div class="meshSummary">'+report+'</div>':''}`
   if(!items.length){
    $('#meshArt',root).innerHTML=`<div class="meshEmpty">${ic('Presentation',40)}<h3>没有识别到原生三维对象</h3>
      <p>检查的是幻灯片里的原生三维模型。静态图片、视频、跳转链接和母版里的内容不计入本次结果。</p></div>`
   }else preview(0)
  }
  async function openFile(blob){
   if(!blob)return
   const token=reset()
   $('#meshTitle',root).textContent=blob.name
   status('正在本机核对…')
   try{
    const doc=await inspectFile(blob,lookup)
    if(current(token))results(doc,blob.name)
   }catch(e){if(current(token))error(e)}
  }
  const input=$('#meshFile',root)
  input.onchange=()=>{
   const file=input.files[0]
   input.value=''
   openFile(file)
  }
  const actions={
   pick:()=>input.click(),control:k=>view?.control(k),
   preview:i=>{try{preview(i)}catch(e){error(e)}},
   study:()=>{const r=file?.rows[selected];if(r?.state==='same')go(...r.id.split('/'))},
   report:()=>{
    if(!file)return
    const rows=file.rows.map(r=>({...r,name:index[r.id]?.name,conclusion:labels[r.state]}))
    const out={format:'chemistry-vision/model-check/v1',kind:file.kind,slides:file.slides,
     supported:lookup.size,found:rows.length,identical:rows.filter(x=>x.state==='same').length,
     scope:'按放映文件中的幻灯片顺序，包含隐藏页。仅核对页面原生三维对象与内置 GLB 的 SHA-256。教学内容、放映兼容性另验。',rows}
    save('三维文件核对.json',JSON.stringify(out,null,2)+'\n','application/json')
   }
  }
  active=actions;dialog.onclose=release
  if(!ident){empty();return}
  const entry=index[ident]
  if(!entry)return error(new Error('未收录此三维文件。'))
  const token=reset()
  $('#meshTitle',root).textContent='原生三维模型'
  status('正在读取本地网格…')
  try{
   const b=await entry.bytes()
   if(!current(token))return
   const digest=await meshDigest(b)
   if(!current(token))return
   if(digest!==entry.sha256)throw new Error('三维文件与此版本的记录不符。请先检查安装文件。')
   results({kind:'library',rows:[{state:'same',id:ident,sha256:digest}],objects:new Map([[ident,b]])},'原生三维模型')
  }catch(e){if(current(token))error(e)}
 }
 on({meshFile:()=>show(),meshShow:id=>show(id),meshPick:()=>active?.pick(),
     meshRow:i=>active?.preview(+i),meshView:k=>active?.control(k),meshStudy:()=>active?.study(),meshReport:()=>active?.report()})
}
