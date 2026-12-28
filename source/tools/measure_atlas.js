// Offline companion to a particular shelf build. Selection changes the active
// record and the raw GLB together. Do not use pictures as geometry.
import {ic,$,$$,esc,norm,sub,save} from '../src/core'
import {decodeGLB,interact} from '../src/nativeMesh'
import {meshDigest} from '../src/nativeFiles'

const {meta,rows,base}=JSON.parse($('#records').textContent)
const {geometries,mesh,catalog}=base
const byID=new Map(rows.map(q=>[q.id,q]))
const preferred=['mol/H2O','mol/NH3','mol/CH4','mol/CO2','mol/C6H6','mol/HCl','solid/NaCl','solid/C','solid/SiC']
const rank=k=>preferred.includes(k.slice(4))?preferred.indexOf(k.slice(4)):99
const ordered=rows.map(q=>q.id).sort((x,y)=>rank(x)-rank(y))
const available=k=>byID.has(k)
const bookNames=['必修第一册','必修第二册','选择性必修 1','选择性必修 2','选择性必修 3']
const descPage=ref=>ref.replace(/^B([1-5])-P([0-9]+)$/,(all,b,n)=>bookNames[Number(b)-1]+' · 第 '+n+' 页')
const plain=(x,m=4)=>Number(x.toFixed(m)).toString()
const formula=id=>sub(geometries[id].formula)
const getHash=()=>{try{return decodeURIComponent(location.hash.slice(1))}catch{return ''}}
const mode=m=>matchMedia(m).matches
const narrow='(max-width:1080px)'
const decode=s=>Uint8Array.from(atob(s),ch=>ch.charCodeAt(0))
const shared=decode(mesh)
const asBytes=id=>{
 const head=decode(catalog[id].prefix)
 const raw=new Uint8Array(head.length+shared.length)
 raw.set(head);raw.set(shared,head.length)
 return raw
}
const simplify=s=>norm(s).replace(/−/g,'-').replace(/\^/g,'')
const pipeline=new Map(ordered.map(id=>{
 const v=catalog[id],g=geometries[id]
 return [id,[g.name,g.formula,v.name,v.source,descPage(v.source),v.origin,g.source,id,byID.get(id).file].filter(Boolean).map(simplify)]
}))
const icoHTML=(name,content)=>ic(name)+esc(content)
const catalogName=id=>esc(geometries[id].name)
const words=document.querySelector('#find')
const colors=$$('.mode button')
const smallNumber=n=>n.toLocaleString('zh-CN')
const atom=(geo,k)=>geo.positions[k-1][0]
let id=available(getHash())?getHash():'lab/mol/H2O',display='solid',filter='all',shown=[]
let view,serial=0,bytes=null
for(const mark of $$('[data-i]')){
 mark.innerHTML=ic(mark.dataset.i)
 if(mark.ariaLabel)mark.title=mark.ariaLabel
}
function onMode(scale,grid){
 display=grid?'grid':'solid'
 $('#level').textContent=Math.round(scale*100)+'%'
 for(const b of colors)b.setAttribute('aria-pressed',String(b.dataset.act===display))
}
function filters(){
 const s=simplify(words.value)
 shown=ordered.filter(k=>(filter==='all'||catalog[k].kind===filter)&&(!s||pipeline.get(k).some(q=>q.includes(s))))
 if(s)shown.sort((a,b)=>Number(pipeline.get(b).includes(s))-Number(pipeline.get(a).includes(s)))
 $('#count').textContent=shown.length+' 项'
 $('#items').innerHTML=shown.map(k=>`<button data-key="${esc(k)}" aria-current="${id===k}"><span>${catalogName(k)}<small>${esc(formula(k))}</small></span><span class="marker">${k===id?ic('ChevronRight'):''}</span></button>`).join('')||'<p>没找到对应结构。可试试化学式、常用名或教材页码。</p>'
 $('#items').scrollTop=0
 for(const q of $$('[data-filter]'))q.setAttribute('aria-pressed',String(q.dataset.filter===filter))
 arrows()
}
function arrows(){
 const p=shown.indexOf(id)
 $('#prev').disabled=p<=0
 $('#next').disabled=shown.length===0||p===shown.length-1
}
function drawer(open,focus=false){
 const nav=$('#sidebar')
 const mobile=mode(narrow)
 nav.classList.toggle('open',mobile&&open)
 $('main').inert=mobile&&open
 $('.mast').inert=mobile&&open
 if(mobile&&open&&focus)$('#closeList').focus()
 if(mobile&&!open&&focus)$('#openLibrary').focus()
}
function active(){
 for(const b of $$('#items [data-key]')){
  const yes=b.dataset.key===id
  if(b.getAttribute('aria-current')!==String(yes)){
   b.setAttribute('aria-current',String(yes))
   $('.marker',b).innerHTML=yes?ic('ChevronRight'):''
  }
 }
 const sel=$('#items [aria-current=true]')
 if(sel)sel.scrollIntoView({block:'nearest'})
 arrows()
}
function titlebar(){
 const g=geometries[id],r=byID.get(id)
 $('#cat').textContent=g.model+'　·　'+id
 $('#name').innerHTML=esc(g.name)+'<span>'+esc(formula(id))+'</span>'
 $('#name').classList.toggle('long',g.name.length+formula(id).length>17)
 $('#check').replaceChildren()
 $('#meshFacts').replaceChildren()
 $('.readings').scrollTop=0
 $('#level').textContent=''
 $('#sample').innerHTML='<p>课堂选点顺序</p><div>'+r.order.map((k,i)=>`<b class="${i===1&&r.angleDeg?'mid':''}">${esc(atom(g,k))} <span>#${k}</span></b>`).join('<i></i>')+'</div><p>'+(r.angleDeg?'第二点为角顶。前两点用于测距。':'该分子只有两个原子，仅测距。')+'</p>'
 const row=(label,model,unit)=>`<div class="read"><h3>${label}</h3><strong>${model.shown.toFixed(1)}<small>${unit}</small></strong><p>按 GLB 坐标复算　${plain(model.computed,5)}${unit}</p></div>`
 $('#measures').innerHTML=row('中心间距',r.distancePm,' pm')+(r.angleDeg?row('空间角',r.angleDeg,'°'):'')
 $('#note').textContent=g.model==='分子'?
  (!r.angleDeg?'拖动可查看两个原子的相对位置。数值来自核间距，球面间距不表示键长。':
    r.angleDeg.linear?'所选三点共线。转到沿轴观察时，投影重合，三维中心仍彼此分离。':
    '选点处的空间角取自三维坐标。只有顶点与两端都成键，才称为键角。'):
  g.model==='晶体内多原子离子'?'读数只对应所示离子内的选点。该离子是晶体的组成部分。':
  '这里显示晶体的局部结构。连线可能表示近邻或晶胞边界，中心间距本身不能证明成键。'
 const v=catalog[id]
 $('#book').innerHTML=`<span>${esc(descPage(v.source))}</span><span class="mono">${esc(v.source)}</span>`
 $('#origin').textContent=g.source||v.origin
}
function disable(on){
 for(const btn of $$('[data-act],#glb,#detail,#data'))btn.disabled=on
}
async function load(next){
 if(!available(next))return
 id=next
 const saved=++serial
 if(view){view.dispose();view=null}
 $('#mesh').replaceChildren()
 $('#meshStatus').textContent='正在核对原始三维文件'
 $('#meshStatus').hidden=false
 bytes=null
 disable(true)
 titlebar()
 active()
 try{
  const raw=asBytes(next)
  if(!globalThis.crypto?.subtle)throw Error('当前页面无法校验三维文件。请将本页保存到本机，用新版 Edge、Chrome 或 Firefox 打开。')
  const actual=await meshDigest(raw)
  if(saved!==serial)return
  if(actual!==catalog[next].sha256||actual!==byID.get(next).raw['源 SHA-256'])throw Error('三维文件与报告中的原件不一致。请重新取得完整核对册。')
  const glb=decodeGLB(raw),{stats}=glb
  if(stats.spheres!==byID.get(next).centres||stats.rods!==byID.get(next).rods)throw Error('网格计数与记录不符。')
  const canvas=document.createElement('canvas')
  canvas.tabIndex=0
  canvas.role='img'
  canvas.setAttribute('aria-label',geometries[next].name+'的三维网格，可拖动或用下方按钮旋转')
  canvas.dataset.id=next
  canvas.dataset.renderer='glb-indexed-zbuffer'
  canvas.dataset.triangles=String(stats.triangles)
  $('#mesh').appendChild(canvas)
  view=interact(canvas,glb,onMode)
  view.control(display)
  $('#meshFacts').innerHTML=[['粒子',stats.spheres],['杆段',stats.rods],['三角面',stats.triangles]].map(([lab,v])=>'<div><span>'+lab+'</span><b>'+smallNumber(v)+'</b></div>').join('')
  $('#check').innerHTML=icoHTML('Check','GLB 一致')
  bytes=raw
  $('#meshStatus').hidden=true
  disable(false)
 }catch(e){
  if(saved!==serial)return
  $('#meshStatus').textContent=e.message||'当前浏览器无法读取三维文件。请用新版浏览器打开。'
  $('#mesh').replaceChildren()
  $('#check').textContent='未核对'
 }
}
function change(k){
 if(!k||!available(k))return
 drawer(false,mode(narrow))
 if(k!==getHash())location.hash=k
 if(id!==k)load(k)
 if(mode('(max-width:830px)'))$('main').scrollTop=0
}
function dialog(title,body){
 $('#topic').textContent=title
 $('#details').innerHTML=body
 $('#modal').setAttribute('aria-labelledby','topic')
 $('#modal').showModal()
 $('#details').scrollTop=0
}
function jsonOut(){
 const row=byID.get(id)
 const v=catalog[id]
 const data={...meta,id,name:v.name,source:v.source,geometry:geometries[id],glb:v.sha256,sample:row}
 save(v.stem+'-测量记录.json',JSON.stringify(data,null,2)+'\n','application/json')
}
function detail(){
 const g=geometries[id],r=byID.get(id),v=catalog[id]
 const cells=`<div class="tablewrap"><table><thead><tr><th>选点</th><th>x</th><th>y</th><th>z</th></tr></thead><tbody>${r.order.map(k=>{
  const [element,...xyz]=g.positions[k-1]
  return `<tr><td>${esc(element)} · #${k}</td>${xyz.map(x=>'<td>'+plain(x,6)+'</td>').join('')}</tr>`
 }).join('')}</tbody></table></div>`
 const scale=!g.unit||g.unit==='Å'?'下表使用 Å，1 Å = 100 pm。':
  `表中为已转成直角坐标、再按晶格常数 a 归一化的坐标。各轴使用相同单位。1 个单位 = ${plain(r.pmPerUnit/100,7)} Å = ${plain(r.pmPerUnit,5)} pm。`
 const link=/^https?:\/\//i.test(g.url)?` · <a href="${esc(g.url)}" target="_blank" rel="noreferrer noopener">打开来源网页</a>`:''
 const guide=g.guide?'<p>'+esc(g.guide)+'</p>':''
 const intro=`<h3>本次选点</h3><p>${scale} 编号从 1 开始，按完整默认模型排列。过滤晶胞、剖切或扩展后，编号可能改变。坐标取自库内结构记录，GLB 会调整原点和朝向。</p>`
 const result=`<p>实读间距 ${r.distancePm.shown.toFixed(1)} pm，复算 ${plain(r.distancePm.computed,7)} pm。${r.angleDeg?'实读空间角 '+r.angleDeg.shown.toFixed(1)+'°，复算 '+plain(r.angleDeg.computed,7)+'°。':'该记录无三点空间角。'}</p>`
 const back=r.angleDeg?`<p>${esc(r.raw['测角'])}后转回，前后画布像素摘要一致。${r.angleDeg.centresVisible?r.angleDeg.linear?'横看时可见三个中心标记。':'正视时可见三个中心标记。':'本次正视抽查没有取得三个可测的中心标记，角度仍可用三维坐标核对。'}</p>`:''
 const ref=`<h3>出处与范围</h3>
   <p>相关教材　${esc(descPage(v.source))}　<code>${esc(v.source)}</code></p>
   <p>结构参数　${esc(g.source||v.origin)}${link}</p>
   <p>教材关联页用于定位课题，复算值来自本模型。实验参考值、理想化结构和计算构象应按来源区分。</p>
   ${guide}${g.note?'<p>'+esc(g.note)+'</p>':''}
   <h3>文件标识</h3><p><code>${esc(id)}<br>${esc(r.file)}<br>SHA-256　${v.sha256}</code></p>
   <button id="saveDetail">${icoHTML('FileDown','保存本条 JSON')}</button>`
 dialog(g.name+' · 测量记录',intro+cells+result+back+ref)
 $('#saveDetail').onclick=jsonOut
}
function about(){
 const m=meta.observations
 dialog('怎样读这份记录',`
  <h3>先看模型，再读选点</h3>
  <p>拖动或点方向按钮改变观察方向。切换「网格」能看到构成曲面的三角形。两种显示都用原生 GLB 的顶点、法线和三角面，根据深度逐帧绘制。球体大小、颜色和杆段用于辨认结构，杆段数不能直接当作化学键数。</p>
  <p>「GLB 一致」表示浏览器加载的文件与独立记录中的 SHA-256 一致。保存 GLB 后，可在支持三维对象的桌面版 PowerPoint 里插入。</p>
  <h3>记录来自一次指定选点</h3>
  <p>这里展示独立测试在离线三维模型库上实际选取的一组粒子。读数随所选记录切换，转动不会改变该组数值。若要自行选点，请在完整模型库打开同名结构，点「测量」。只在同一结构中选择不同的粒子。</p>
  <p>复算中心间距用三维欧氏距离。夹角以第二点为顶点，用两臂向量的叉积模与点积计算。受遮挡或透视影响，屏幕上看到的夹角可能不同。</p>
  <h3>本轮范围</h3>
  <ul><li>414 个分子、24 个晶体或离子模型，共 ${smallNumber(m.sites)} 个粒子中心。</li>
  <li>${m.models} 条距离、${m.angleModels} 条空间角。读数保留一位小数，与复算值最大相差 ${plain(m.distanceMaxPm,6)} pm 和 ${plain(m.angleMaxDeg,6)}°。</li>
  <li>每条对应实际抽查的点序。没有第三个原子的 14 个分子仅检查距离。7 个轨道点云不在 GLB 抽查范围内。</li>
  <li>Linux 浏览器检查。Windows、希沃触摸屏、放映器和后排可读性仍须在教室验证。</li></ul>
  <h3>取用数据</h3>
  <p>「导出记录」保存本条 JSON，包含原始结构、教材定位、点序、单位、复算结果和验收表原行。文件只在本机读取。请遵循教材和资料的使用权限。</p>
  <p>模型库构建　<code>${meta.version.build}</code></p>
  <details><summary>输入文件摘要与第三方许可</summary>
  <p class="mono">模型库 SHA-256　${meta.source}<br>验收表 SHA-256　${meta.table}</p>
  <pre>${esc(base.licenses)}</pre></details>`)
}
$('#dismiss').onclick=()=>$('#modal').close()
$('#how').onclick=about
$('#glb').onclick=()=>{if(bytes)save(catalog[id].stem+'.glb',bytes,'model/gltf-binary')}
$('#detail').onclick=detail
$('#data').onclick=jsonOut
$('#openLibrary').onclick=()=>{drawer(true,true);active()}
$('#closeList').onclick=()=>drawer(false,true)
$('#prev').onclick=()=>change(shown[shown.indexOf(id)-1])
$('#next').onclick=()=>change(shown[shown.indexOf(id)+1])
for(const b of $$('[data-act]'))b.onclick=()=>view?.control(b.dataset.act)
for(const b of $$('[data-filter]'))b.onclick=()=>{filter=b.dataset.filter;filters()}
words.oninput=filters
words.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing&&shown.length)change(shown[0])}
$('#items').onclick=e=>change(e.target.closest('[data-key]')?.dataset.key)
matchMedia(narrow).addEventListener('change',()=>drawer(false))
document.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&$('#sidebar').classList.contains('open'))drawer(false,true)
})
document.addEventListener('pointerdown',e=>{
 if($('#sidebar').classList.contains('open')&&!$('#sidebar').contains(e.target))drawer(false,true)
})
addEventListener('hashchange',()=>{const route=getHash();if(available(route)&&id!==route)load(route)})
filters()
load(id)
