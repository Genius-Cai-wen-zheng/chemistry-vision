// Self-contained comparison of a verified, live GLB with a separately
// encoded, rigid-body turn. The saved observations never depend on a slider.
import './rotation_review.css'
import {playPair} from './rotation_decode'
import {Box,Info,Download,Search,ChevronRight,Grid3X3,MoveUp,Rotate3D,Minus,Plus,
 RotateCcw,Film,ChevronLeft,X,createElement} from 'lucide'
import {Quaternion as Q,Vector3 as V} from 'three'
import {clamp,touchDrag,sub} from '../src/core'
import {decodeGLB,painter} from '../src/nativeMesh'
import {meshDigest} from '../src/nativeFiles'
const icons={box:Box,info:Info,save:Download,search:Search,next:ChevronRight,
 mesh:Grid3X3,up:MoveUp,turn:Rotate3D,minus:Minus,plus:Plus,reset:RotateCcw,film:Film,prev:ChevronLeft,x:X}
for(const icon of document.querySelectorAll('[data-icon]')){
 icon.setAttribute('aria-hidden','true')
 icon.append(createElement(icons[icon.dataset.icon]))
}
const $=id=>document.getElementById(id),text=(id,s)=>{$(id).textContent=s}
const make=(tag,msg)=>{const node=document.createElement(tag);node.textContent=msg;return node}
const content=JSON.parse($('evidence').textContent)
$('evidence').remove()
const {rows,bin,samples,licenses,trace,release:manifest,source}=content
const items=new Map(rows.map(r=>[r.id,r])),chips=new Map()
const plane=$('object'),video=document.querySelector('video')
const pair=$('pair'),filmPaint=pair.getContext('2d',{alpha:false})
let filmBytes,stopDecode,nativeFallback=false,waiting=false,seekId=0,seekPaint=0
const data64=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0))
const binary=data64(bin),fraction=x=>(100*x).toFixed(2)+'%'
const titleOf=r=>r.name+' · '+sub(r.formula)
const N=192,fps=24
const q=new Q(),Xaxis=new V(1,0,0),Yaxis=new V(0,1,0)
const distance=3.65, aperture=1.078/Math.sqrt(1-1/distance**2)
const cameraZoom=distance/(2*aperture*.426*4.6)
let row,generation=0,filmToken=0,mesh,draw,glb,film,url,loaded=false,loading=false
let current=0,grid=true,free=false,zoom=1,playing=false,started,begin,epoch=0,pending=0,raf=0,timer
const pointers=new Map()
function tell(message){
 clearTimeout(timer)
 const p=$('notice')
 document.body.append(p)
 text('notice',message)
 p.hidden=false
 timer=setTimeout(()=>p.hidden=true,4200)
}
function paint(){
 pending=0
 if(!draw)return
 draw(q,zoom*cameraZoom,grid,playing||pointers.size>0)
 const a=plane.dataset
 a.id=row.id
 a.frame=String(current)
 a.pose=q.toArray().map(c=>c.toFixed(7)).join(' ')
 a.zoom=zoom.toFixed(5)
 a.grid=String(grid)
 a.free=String(free)
 a.dragging=String(pointers.size)
 a.triangles=String(mesh.stats.triangles)
 a.digest=row.glb
 text('phase',free?'自由观察 · '+Math.round(zoom*100)+'%':'GLB · '+mesh.stats.spheres+' 个球体')
 text('operation',free?'复位可对齐录像':'拖动看背面')
 $('operation').hidden=playing||pointers.size>0
}
function reserve(){if(!pending)pending=requestAnimationFrame(paint)}
new ResizeObserver(reserve).observe(plane)
function timeLabels(){
 const n=current+1
 text('time',n+' / '+N)
 text('angle',Number((current*360/N).toFixed(3))+'°')
 text('score',fraction(row.tube[current]/1e6))
 text('elapsed',(current/fps).toFixed(2)+' 秒')
 $('seek').value=current
 $('seek').setAttribute('aria-valuetext','第 '+n+' 帧，转角 '+$('angle').textContent)
 $('play').textContent=playing?'暂停':current===N-1?'重播':'播放'
 text('status',free?'已暂停 · 左侧可自由转动':!draw?'正在读取模型':loading?'正在读取视频':
  waiting?'正在定位视频':loaded?(playing?(nativeFallback?'兼容播放 · 可暂停':'同帧转动'):'按记录帧对齐'):(playing?'三维转动 · 无录像':'仅模型与记录'))
}
function align(i){
 current=clamp(Math.round(i),0,N-1)
 q.setFromAxisAngle(Yaxis,2*Math.PI*current/N)
 free=false
 zoom=1
 timeLabels()
 reserve()
}
function screenFrame(source,n,mode){
 if(!playing||!loaded)return
 // Both canvases are painted in this same turn. A slow computer can skip a
 // pair of images, but may never spend a frame displaying half a new pair.
 veil(false)
 align(n)
 if(pending){cancelAnimationFrame(pending);pending=0}
 paint()
 filmPaint.drawImage(source,0,0,960,960)
 pair.dataset.frame=String(n)
 pair.dataset.mode=mode
 pair.hidden=false
}
function veil(visible){
 waiting=visible
 $('locating').hidden=!visible
 if(visible)text('locating','正在定位第 '+(current+1)+' 帧…')
}
function cancelSeek(){
 ++seekId
 if(seekPaint)cancelAnimationFrame(seekPaint)
 seekPaint=0
}
function seekFrame(n,done){
 // The video clock can move immediately while the pixels still belong to
 // the previous seek. Do not reveal that frame under a new label.
 cancelSeek()
 const id=seekId,t=(n+.25)/fps,began=performance.now()
 function settled(){
  return !video.seeking&&video.readyState>=2&&Math.floor(video.currentTime*fps)===n
 }
 function check(){
  if(id!==seekId||!loaded)return
  seekPaint=0
  if(settled()){
   // Wait for the media element to present the result, then confirm again.
   seekPaint=requestAnimationFrame(()=>{
    seekPaint=0
    if(id===seekId&&loaded){
     if(settled())done()
     else check()
    }
   })
  }else if(performance.now()-began>14000)video.onerror?.()
  else seekPaint=requestAnimationFrame(check)
 }
 if(!settled())video.currentTime=t
 check()
}
function setTime(){
 if(!loaded||!Number.isFinite(video.duration))return
 const n=current
 const stable=(!pair.hidden&&pair.dataset.frame===String(n))||
  (pair.hidden&&!waiting&&!video.seeking&&video.readyState>=2&&Math.floor(video.currentTime*fps)===n)
 if(!stable)veil(true)
 timeLabels()
 seekFrame(n,()=>{
  if(n!==current||playing)return
  // Commit the new pose even if this callback ran before our queued paint.
  if(pending){cancelAnimationFrame(pending);pending=0;paint()}
  pair.hidden=true
  veil(false)
  timeLabels()
 })
}
function pause(sync=true){
 const was=playing
 ++epoch
 playing=false
 stopDecode?.()
 stopDecode=null
 video.pause()
 if(raf)cancelAnimationFrame(raf)
 raf=0
 if(was)cancelSeek()
 if(sync&&was)setTime()
 if(row)timeLabels()
 reserve()
}
function step(i){
 release()
 pause(false)
 align(i)
 setTime()
}
function advance(token){
 if(token!==epoch||!playing)return
 raf=requestAnimationFrame(t=>{
  raf=0
  if(token!==epoch||!playing)return
  const n=Math.floor((t-started)*fps/1000)
  if(n>=N){step(N-1);return}
  if(n!==current)align(n)
  advance(token)
 })
}
function run(){
 if(!draw)return
 if(playing){pause();return}
 release()
 if(current===N-1)step(0)
 if(free)align(current)
 const token=++epoch
 playing=true
 nativeFallback=false
 timeLabels()
 reserve()
 if(loaded){
  cancelSeek()
  stopDecode=playPair(filmBytes,row.stream,current,(frame,i)=>{
   if(token===epoch)screenFrame(frame,i,'pts')
  },()=>{if(token===epoch)step(N-1)},()=>nativeRun(token))
 }else{
  started=performance.now()-1000*current/fps
  advance(token)
 }
}
function nativeRun(token){
 if(token!==epoch||!playing)return
 nativeFallback=true
 timeLabels()
 // Older players: hold the last pair while the browser seeks the next
 // one. No guessed presentation index from a free-running media clock.
 const start=current
 let origin
 if(pair.hidden||pair.dataset.frame!==String(start))veil(true)
 function show(n){
  if(token!==epoch||!playing)return
  seekFrame(n,()=>{
   if(token!==epoch||!playing)return
   screenFrame(video,n,'seek')
   if(n===N-1){step(N-1);return}
   if(origin===undefined)origin=performance.now()
   function next(now){
    raf=0
    if(token!==epoch||!playing)return
    const due=Math.min(N-1,start+Math.floor((now-origin)*fps/1000))
    if(due<=n)raf=requestAnimationFrame(next)
    else show(due)
   }
   raf=requestAnimationFrame(next)
  })
 }
 show(start)
}
$('play').onclick=run
$('prev').onclick=()=>step(current-1)
$('next').onclick=()=>step(current+1)
$('seek').oninput=e=>step(Number(e.target.value))
$('start').onclick=()=>step(0)
$('low').onclick=()=>step(row.worst)
$('sync').onclick=()=>step(current)
$('grid').onclick=()=>{
 grid=!grid
 $('grid').setAttribute('aria-pressed',String(grid))
 reserve()
}
document.addEventListener('keydown',e=>{
 if(e.defaultPrevented||e.altKey||e.ctrlKey||e.metaKey||e.target instanceof HTMLInputElement||
    $('details').open||$('choice').open)return
 if(e.key==='ArrowLeft'||e.key==='ArrowRight'){
  e.preventDefault()
  step(current+(e.key==='ArrowLeft'?-1:1))
 }
})
function manual(x,y,k=1){
 if(!draw)return
 if(playing)pause()
 if(x)q.premultiply(new Q().setFromAxisAngle(Yaxis,x))
 if(y)q.premultiply(new Q().setFromAxisAngle(Xaxis,y))
 q.normalize()
 zoom=clamp(zoom*k,.45,3.8)
 free=true
 timeLabels()
 reserve()
}
$('tilt').onclick=()=>manual(0,Math.PI/8)
$('yaw').onclick=()=>manual(Math.PI/8,0)
$('in').onclick=()=>manual(0,0,1.22)
$('out').onclick=()=>manual(0,0,1/1.22)
touchDrag(plane)
function release(){
 const keys=[...pointers.keys()]
 pointers.clear()
 for(const k of keys)if(plane.hasPointerCapture(k))plane.releasePointerCapture(k)
 if(keys.length)reserve()
}
plane.addEventListener('pointerdown',e=>{
 if(e.button!==0||!draw||pointers.size===2)return
 if(playing)pause()
 plane.setPointerCapture(e.pointerId)
 pointers.set(e.pointerId,[e.clientX,e.clientY])
 reserve()
})
plane.addEventListener('pointermove',e=>{
 const a=pointers.get(e.pointerId)
 if(!a)return
 const b=[e.clientX,e.clientY],other=[...pointers.values()].find(p=>p!==a)
 pointers.set(e.pointerId,b)
 if(other){
  const span=p=>Math.hypot(p[0]-other[0],p[1]-other[1])
  if(Math.min(span(a),span(b))>10)manual(0,0,span(b)/span(a))
 }else{
  const unit=3.75/Math.max(120,Math.min(plane.clientWidth,plane.clientHeight))
  manual((b[0]-a[0])*unit,(b[1]-a[1])*unit)
 }
})
for(const type of ['pointerup','pointercancel','lostpointercapture']){
 plane.addEventListener(type,e=>{if(pointers.delete(e.pointerId))reserve()})
}
plane.addEventListener('wheel',e=>{
 if(e.ctrlKey)return
 e.preventDefault()
 manual(0,0,Math.exp(clamp(-e.deltaY*.0014,-.22,.22)))
},{passive:false})
window.addEventListener('blur',release)
document.addEventListener('visibilitychange',()=>{if(document.hidden){pause();release()}})

const fileName=ext=>row.name.replace(/[<>:"/\\|?*\x00-\x1f]/g,'-')+'-'+row.id.split('/').pop().replace(/[<>:"/\\|?*]/g,'-')+'.'+ext
function save(blob,name){
 if(!blob)return
 const link=document.createElement('a')
 link.href=URL.createObjectURL(blob)
 link.download=name
 link.click()
 setTimeout(()=>URL.revokeObjectURL(link.href),30000)
}
$('saveGLB').onclick=()=>save(new Blob([glb],{type:'model/gltf-binary'}),fileName('glb'))
$('saveFilm').onclick=()=>save(film,fileName('mp4'))
$('saveGeometry').onclick=()=>save(new Blob([JSON.stringify(row.geometry,null,2)+'\n'],
 {type:'application/json'}),fileName('geometry.json'))
$('json').onclick=()=>{
 const {video,prefix,tube,worst,others,margin,stream,geometry,...model}=row
 const measurements=tube.map((value,i)=>({frame:i+1,seconds:i/fps,
  angleDeg:i*360/N,dice:value/1e6,firstBestFrame:(others.find(r=>r[0]===i)?.[1]??i)+1}))
 const report={model,frameBase:1,framesPerSecond:fps,worstFrame:worst+1,bestOtherMargin:margin,
  sourceManifest:manifest,sourceCatalog:source,observations:trace,measurements,
  limits:{min:.85,mean:.90,bestOtherMargin:.005},
  method:'GLB 三角面投射与原视频轮廓比较。数据来自离线核对记录，与当前手动视角无关。判据为工程筛查阈值。'}
 save(new Blob([JSON.stringify(report,null,2)+'\n'],{type:'application/json'}),fileName('json'))
}
function sheet(title,note){
 $('sheet').hidden=false
 text('sheetTitle',title)
 text('sheetNote',note)
}
function detach(){
 clearTimeout(begin)
 cancelSeek()
 veil(false)
 ++filmToken
 loading=loaded=false
 video.onloadeddata=video.onerror=null
 if(url){
  video.removeAttribute('src')
  video.load()
  URL.revokeObjectURL(url)
 }
 url=film=filmBytes=null
 pair.hidden=true
 delete pair.dataset.frame
 delete pair.dataset.mode
 $('saveFilm').disabled=true
 delete video.dataset.digest
 text('format','MP4 · 24 帧/秒')
}
function noFilm(){
 sheet('已收录逐帧记录','可直接转动模型、查看全部 192 帧数据。选取原视频后可并排播放，文件只在本机读取。')
 text('format','待选择')
 timeLabels()
}
async function attach(blob,local=false){
 const token=++filmToken,r=row
 pause()
 const wrong='视频与当前模型的原文件不符。请从本机库导出未转码的 MP4。'
 try{
  if(blob.size!==r.bytes)throw new Error(wrong)
  const bytes=new Uint8Array(await blob.arrayBuffer())
  const checked=await meshDigest(bytes)
  if(token!==filmToken||r!==row)return
  if(checked!==r.mp4)throw new Error(wrong)
  detach()
  pause()
  const slot=filmToken
  film=blob
  filmBytes=bytes
  url=URL.createObjectURL(blob)
  video.dataset.digest=r.mp4
  $('saveFilm').disabled=false
  loading=true
  timeLabels()
  sheet('正在读取已核对的视频','如设备不支持 H.264 解码，可保存视频后使用本机播放器。')
  function fail(){
   if(slot!==filmToken)return
   clearTimeout(begin)
   loaded=loading=false
   cancelSeek()
   veil(false)
   pause(false)
   text('format','播放受限')
   sheet('本机未能播放 MP4','文件已核对。可以保存视频后使用本机播放器，或继续转动左侧的三维模型。')
  }
  video.onerror=fail
  video.onloadeddata=()=>{
   if(slot!==filmToken)return
   if(video.videoWidth!==960||video.videoHeight!==960||Math.abs(video.duration-8)>.001){fail();return}
   clearTimeout(begin)
   pause(false)
   loading=false
   loaded=true
   $('sheet').hidden=true
   text('format','MP4 · 24 帧/秒')
   setTime()
   timeLabels()
   if(local)tell('文件与原视频一致，可以对照播放。')
  }
  begin=setTimeout(fail,14000)
  video.src=url
 }catch(err){
  if(token!==filmToken||r!==row)return
  if(!loaded&&!film)noFilm()
  tell(err.message||wrong)
 }
}
$('pick').onclick=$('choose').onclick=()=>{
 if($('details').open)$('details').close()
 pause()
 $('local').value=''
 $('local').click()
}
$('local').onchange=e=>{
 const f=e.target.files?.[0]
 if(f)attach(f,true)
}
function controls(enabled){
 for(const id of ['grid','tilt','yaw','out','in','sync','prev','next','play','start','low','seek','saveGLB','metadata','report']){
  $(id).disabled=!enabled
 }
}
async function choose(r){
 if(!r)return
 const n=++generation
 pause(false)
 release()
 detach()
 $('notice').hidden=true
 plane.getContext('2d').clearRect(0,0,plane.width,plane.height)
 delete plane.dataset.id
 delete plane.dataset.digest
 draw=glb=mesh=null
 row=r
 align(0)
 controls(false)
 text('title',r.name)
 $('title').append(make('em',sub(r.formula)))
 text('book',r.location)
 text('phase','读取中')
 text('footText',r.category+' · '+r.triangles.toLocaleString('zh-CN')+' 个三角面 · 192 帧平均重合度 '+fraction(r.mean))
 text('operation','正在核对文件')
 sheet('准备对照','正在读取模型与测量记录。')
 for(const [id,b]of chips)b.setAttribute('aria-pressed',String(id===r.id))
 try{
  const prefix=data64(r.prefix)
  const whole=new Uint8Array(prefix.length+binary.length)
  whole.set(prefix)
  whole.set(binary,prefix.length)
  const hash=await meshDigest(whole)
  if(n!==generation)return
  if(hash!==r.glb)throw new Error('三维文件核对失败。请重新下载完整文件。')
  const parsed=decodeGLB(whole)
  if(parsed.stats.triangles!==r.triangles||parsed.stats.spheres!==r.spheres){
   throw new Error('三维几何与记录不符，已停止显示。')
  }
  // The inspector normally uses a display-centered bounding box. Undo
  // that recentering to match the movie's world origin and perspective.
  for(const {points}of parsed.batches){
   for(let j=0;j<points.length;j+=6)for(let k=0;k<3;k++)points[j+k]+=parsed.center[k]
  }
  glb=whole
  mesh=parsed
  draw=painter(plane,{...parsed,radius:r.radius*distance/4.6})
  controls(true)
  align(0)
  if(r.video){
   loading=true
   await attach(new Blob([data64(r.video)],{type:'video/mp4'}))
  }else noFilm()
 }catch(e){
  if(n!==generation)return
  controls(false)
  text('phase','无法载入')
  text('operation',e.message)
  sheet('核对中止',e.message)
  text('status','请重新打开完整文件')
 }
}
function navigate(id){
 if($('choice').open)$('choice').close()
 if(location.hash.slice(1)===id){if(row?.id!==id)choose(items.get(id));return}
 location.hash=id
}
for(const id of samples){
 const r=items.get(id)
 const b=make('button',r.name)
 b.title=titleOf(r)
 b.dataset.id=id
 b.onclick=()=>navigate(id)
 $('samples').append(b)
 chips.set(id,b)
}
function parseLocation(){
 let id=''
 try{id=decodeURIComponent(location.hash.slice(1))}catch{}
 for(const key of ['choice','details'])if($(key).open)$(key).close()
 const r=items.get(id)||items.get('lab/mol/H2O')
 choose(r)
 if(location.hash&&!items.has(id))tell('目录中没有这一编号，已打开水分子。')
}
addEventListener('hashchange',parseLocation)

const normalize=s=>String(s).normalize('NFKC').replace(/[\s\u200b]/g,'').replace(/[−—]/g,'-')
const index=rows.map(r=>[r,[r.formula,r.name,r.id,r.id.split('/').pop(),r.source,r.location,r.category,...r.additional||[]].map(normalize)])
function populate(){
 const key=normalize($('query').value),lower=key.toLowerCase()
 const sorted=[]
 for(const [r,kw]of index){
  let priority=9
  for(const term of kw){
   const common=term.toLowerCase()
   priority=Math.min(priority,key===''?0:term===key?0:common===lower?1:term.startsWith(key)?2:
    common.startsWith(lower)?3:term.includes(key)?4:common.includes(lower)?5:9)
  }
  if(priority<9)sorted.push({r,priority})
 }
 sorted.sort((a,b)=>a.priority-b.priority)
 text('count',sorted.length+' / '+rows.length)
 const content=document.createDocumentFragment()
 for(const {r}of sorted){
  const b=make('button','')
  b.append(make('span',titleOf(r)),make('small',r.category+' · '+r.source+(r.video?' · 含录像':'')))
  b.dataset.id=r.id
  b.setAttribute('aria-pressed',String(r===row))
  b.onclick=()=>navigate(r.id)
  content.append(b)
 }
 if(!sorted.length)content.append(make('p','未找到模型。请试试化学式、中文名称或教材页码。'))
 $('options').replaceChildren(content)
 $('options').scrollTop=0
}
$('query').oninput=populate
$('query').onkeydown=e=>{
 if(e.key==='Enter'&&!e.isComposing)$('options').querySelector('button')?.click()
}
$('catalog').onclick=()=>{
 pause()
 $('query').value=''
 populate()
 $('choice').showModal()
 $('query').focus()
}
for(const btn of document.querySelectorAll('.close'))btn.onclick=()=>btn.closest('dialog').close()
function plot(r){
 const x=i=>12+536*i/(N-1),y=d=>10+120*(1-d/1e6)/.15
 const path=r.tube.map((d,i)=>(i?'L':'M')+x(i).toFixed(2)+' '+y(d).toFixed(2)).join(' ')
 $('plot').innerHTML=`<svg viewBox="0 0 560 140" role="img" aria-label="192 帧重合度，最低 ${fraction(r.min)}">
  <path d="M12 90H548" fill="none" stroke="#779aa8" stroke-dasharray="5 5"/>
  <path d="${path}" fill="none" stroke="#05786f" stroke-width="2.5" stroke-linejoin="round"/>
  <circle cx="${x(r.worst)}" cy="${y(r.tube[r.worst])}" r="5.4" fill="#d35819" stroke="white" stroke-width="2"/>
 </svg>`
}
function table(place,caption,labels,rows){
 const el=$(place)
 el.replaceChildren()
 if(!rows?.length)return
 const table=make('table','')
 table.append(make('caption',caption))
 const tr=table.createTHead().insertRow()
 for(const s of labels)tr.append(make('th',s))
 const body=table.createTBody()
 for(const values of rows){
  const line=body.insertRow()
  for(const x of values)line.insertCell().textContent=String(x)
 }
 el.classList.add('table')
 el.append(table)
}
function modelDetails(r){
 const {shape,structure,unit,positions,bonds,angles,links}=r.geometry
 const length=unit||'Å'
 text('descriptor',[shape||structure,positions.length+' 个坐标点','坐标单位 '+length].filter(Boolean).join(' · '))
 text('note',r.note)
 $('geometry').open=false
 table('points','原始坐标 · '+length,['行号','标记','x','y','z'],positions.map((p,i)=>[i+1,...p]))
 table('bondTable','连接与核间距',['行号 A','行号 B','模型标记','距离 (pm)'],bonds)
 table('angleTable','以中间一列原子为顶点',['行号 A','顶点 B','行号 C','∠ABC (°)'],angles)
 if(links?.length&&!bonds)text('bondTable','原始连接记录见可下载的模型数据 JSON。')
}
function details(help,focus){
 pause()
 $('figures').hidden=help
 $('help').hidden=!help
 text('detailTitle',help?'核对说明':'模型与逐帧记录')
 if(!help){
  const r=row
  text('selected',titleOf(r))
  const near=r.bestSelf===N?'每帧在预定角度都达到最高重合度或并列最高。':
   `其中 ${N-r.bestSelf} 帧在其他角度的重合度略高，最大差距 ${(100*r.margin).toFixed(3)} 个百分点。导出的记录包含各帧的首个最高分帧号，可按 (帧号 − 1) × 1.875° 还原角度。`
  text('summary',`192 帧平均 ${fraction(r.mean)}，最低 ${fraction(r.min)}，出现在第 ${r.worst+1} 帧。${near}`)
  plot(r)
  const extra=$('followup')
  extra.hidden=!r.audit
  if(r.audit){
   const info=r.audit
   text('followup','对第 '+r.others.map(p=>p[0]+1).join('、')+' 帧另以原视频分辨率复查。比较预定角度及前后各两帧，'+info.native+' 帧在预定角度达到最高轮廓重合度。再比较球面投影边缘，整段 '+info.checked+' 帧均在预定角度取得最高边缘反差。原视频与重新渲染的文件逐字节一致。')
  }
  text('guide',r.guide)
  text('credit',r.category+' · '+r.credit+(r.url?'\n'+r.url:''))
  text('source',r.location+'（'+r.source+'）'+(r.additional?.length?'。另见 '+r.additional.join('、')+'。':''))
  modelDetails(r)
  text('instruction','请用化学视界的 export_materials 导出「'+r.name+'」的原始 MP4，告诉我保存位置。请保留原文件，不转码。调用参数如下。\n'+JSON.stringify({visuals:[r.id],visualFormats:['mp4']}))
  text('digests',r.id+'\nGLB SHA-256\n'+r.glb+'\nMP4 SHA-256\n'+r.mp4)
  text('copy','复制请求')
 }
 $('details').showModal()
 document.querySelector('.scroll').scrollTop=0
 if(focus)$(focus).scrollIntoView({block:'center'})
}
$('about').onclick=()=>details(true)
$('report').onclick=()=>details(false)
$('metadata').onclick=()=>details(false,'guide')
$('showCmd').onclick=()=>details(false,'instruction')
$('worst').onclick=()=>{$('details').close();step(row.worst)}
$('copy').onclick=async()=>{
 const target=$('instruction')
 try{
  await navigator.clipboard.writeText(target.textContent)
  text('copy','已复制')
 }catch{
  const selection=window.getSelection()
  selection.removeAllRanges()
  selection.selectAllChildren(target)
  text('copy','请手动复制所选文字')
 }
}
text('licenses','原始记录 SHA-256\n'+trace+'\n测量版本清单 SHA-256\n'+manifest+'\n目录 SHA-256\n'+source+'\n\n'+licenses.join('\n\n'))
parseLocation()
