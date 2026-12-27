// Optional, in-memory only. No analytics, network requests, text capture or
// device identifiers. Keep browser rendering proxies separate from field data.
import {$,$$,ic,btn,on,esc,go,save,toast,modal,close} from './core'
import stamp from '../work/build/scene-version.json'
import './rehearsal.css'

const routes=[
 ['lab/mol/H2O','水分子','Atom'],['lab/mol/H2O/NH3','水与氨','GitCompareArrows'],['lab/mol/C6H6','苯','Shapes'],
 ['demos/motion','分子碰撞','Orbit'],['demos/ions','氯化银沉淀','Beaker'],['demos/cell','原电池','Magnet'],['lab/mol/unknown-id','测试无效编号','CircleAlert']
]
const manual=[
 ['model','设备型号','如希沃整机型号'],['os','操作系统与版本','如 Windows 11 版本号'],['browser','浏览器与版本','查看浏览器的「关于」'],
 ['resolution','实际分辨率','如 3840×2160'],['osScale','系统缩放','如 150%'],
 ['offlineColdStartMs','断网冷启动（ms）','现场计时',true],['screenResponseMs','屏幕响应（ms）','外部拍摄实测',true],
 ['memoryBefore','切换前内存（MB）','任务管理器',true],['memoryAfter','切换后内存（MB）','同一统计口径',true]
]
const cases=[
 ['OFFLINE','P0','断网启动','0–2 分钟','断网，彻底退出程序和浏览器。开始计时，打开化学视界，进入水分子。拖动成功时停止计时。进入分子碰撞页，播放、暂停、返回。','字体、脚本、模型和画面完整。全程无白屏，不用登录或调用模型服务。','lab/mol/H2O → demos/motion'],
 ['TOUCH','P1','手指操作','2–4 分钟','单指拖旋，双指缩放，抬起一指继续拖动。手指滑出画布，触发系统取消后重新触屏。再在画布外滚动资料栏。','姿态无突跳，松手即止。可再次缩放和拖动，画布外可正常操作。','lab/mol/H2O'],
 ['BUTTONS','P1','只用按钮','4–5 分钟','打开水与氨对比。只用「微调」的箭头旋转，按加、减号缩放，再按「复位」。','无需键盘、鼠标或双指即可完成。两处分子和两组控件都清晰可见。','lab/mol/H2O/NH3'],
 ['FULLSCREEN','P1','全屏与缩放','5–6 分钟','全屏、退出、再次全屏。改变系统缩放和分辨率，做完恢复原设置。查看苯环和反应页。','文字与模型互不遮挡，控制按钮无裁切。触控目标建议不小于 44 CSS 像素。','lab/mol/C6H6 → demos/ions'],
 ['LASTROW','P1','最后一排可读性','6–7 分钟','走到教室最后一排，读出 H₂O、NH₃、Ag⁺、Cl⁻ 和播放、暂停、复位等标签。写下读到的内容。','可分辨数字下标、电荷上标、正负号及操作标签。','lab/mol/H2O/NH3 → demos/ions'],
 ['STABILITY','P0','二十轮往返','7–12 分钟','从水分子开始，交替打开分子与反应，播放、暂停、继续，再复原并返回分子。界面左上角计数。做满 20 轮，切换前后用同一方式记录进程内存。','不留旧动画，无黑屏、卡死或误操作。复位回到初态，内存无持续上升趋势。','lab → demos → lab × 20'],
 ['METRICS','P2','性能记录','12–13 分钟','核对计时、帧间隔和内存。用机外慢动作拍摄估算从指尖接触到屏幕首次响应的延迟，记录拍摄帧率、帧号与证据号。','建议冷启动到可交互 ≤5 秒，活动帧间隔 p95 ≤33.3 ms，实拍响应 ≤100 ms。按设备与资产判断。','运行环境与实拍视频'],
 ['TEACH','P0','独立讲一遍','13–15 分钟','独立演示氯化银沉淀。改变溶液比例，说明微观示意的含义，暂停、继续、复原。尝试打开一个无效的资料编号，检查提示和恢复，再离开并重新打开原演示页。','教师可独立完成，错误提示清楚，可回到正确画面。','demos/ions']
]
const pending='待实机验证'
const fresh=()=>({hardwareConfirmed:false,fields:{},notes:cases.map(()=>({conclusion:pending,actual:'',evidence:''}))})
let journal=fresh(),session,selected=0
const iso=()=>new Date().toISOString()
const viewport=()=>innerWidth+'×'+innerHeight
const runtime=()=>({viewport:viewport(),dpr:devicePixelRatio,screenCss:screen.width+'×'+screen.height,
 touchPoints:navigator.maxTouchPoints,userAgent:navigator.userAgent,onlineHint:navigator.onLine,fullscreen:Boolean(document.fullscreenElement)})
const percentile=values=>values.length?Math.round(values.slice().sort((a,b)=>a-b)[Math.ceil(values.length*.95)-1]*100)/100:null
const fmt=x=>x==null?'待采集':x+' ms'
const activeScene=()=>/^#(lab|demos)(?:\/|$)/.test(location.hash)
const record=(list,v)=>{if(Number.isFinite(v)&&v>=0&&list.length<150000)list.push(v)}
function routeID(){
 const s=$('#app').dataset.visual
 if(!activeScene()||!s)return ''
 // Store the scene key only, never the URL or search terms.
 return /^(lab|demos)\/[A-Za-z0-9()+_.=/\-]+$/.test(s)?s:''
}
function brand(){
 const b=$('header .brand')
 if(!b)return
 const live=!!session
 b.dataset.act=live?'go:rehearsal':'help'
 b.classList.toggle('isRecording',live)
 b.setAttribute('aria-label',live?'返回课堂演练':'化学视界 使用说明')
 $('div',b).textContent=live?'演练 '+session.trips+'/20':'化学视界'
}
function track(){
 const data={started:iso(),clock:performance.now(),samples:[],touch:[],trips:0,profile:runtime(),scenes:[],errors:[],first:null,counts:{},changes:[],memory:[]}
 let raf=0,last=0,before='',until=0,primed=false,left=false,previousHeap=0
 const controller=new AbortController(),opts={passive:true,capture:true,signal:controller.signal}
 const events=name=>{data.counts[name]=(data.counts[name]||0)+1}
 const update=key=>{
  if(data.changes.length<160)data.changes.push({reason:key,ms:Math.round(performance.now()-data.clock),...runtime()})
 }
 const heap=()=>{
  if(performance.memory?.usedJSHeapSize&&data.memory.length<600)data.memory.push({ms:Math.round(performance.now()-data.clock),jsHeapMiB:Math.round(performance.memory.usedJSHeapSize/1048576*10)/10})
 }
 function loop(now){
  if(document.visibilityState==='visible'){
   const id=routeID()
   if(before!==id){
    before=id;last=0;until=0
    if(id){
     const canvas=$('.viewport canvas')
     const ready=!id.startsWith('lab/')||canvas?.width>0
     if(!ready)before=''
     else{
      if(data.scenes.length<640)data.scenes.push({id,ms:Math.round(performance.now()-data.clock),engine:$('.viewport')?.dataset.engine||'',viewport:viewport(),dpr:devicePixelRatio})
      if(id.startsWith('lab/')){
       if(primed&&left){data.trips++;brand()}
       primed=true;left=false
       if(data.first==null)data.first=Math.round(performance.now()-data.clock)
      }else if(primed&&id.startsWith('demos/'))left=true
     }
    }else if(location.hash!=='#rehearsal'){primed=false;left=false}
   }
   const playing=id&&($('#app button[data-act="mv:spin"].chosen')||
    Array.from(document.querySelectorAll('#app .dFoot button')).some(b=>b.textContent.trim()==='暂停'))
   if(id&&(now<until||playing)){
    if(last>0&&now>last)record(data.samples,now-last)
    last=now
   }else last=0
   if(now-previousHeap>4000){heap();previousHeap=now}
  }else last=0
  raf=requestAnimationFrame(loop)
 }
 const touch=(e)=>{
  if(!activeScene())return
  if(e.type==='pointerdown'||e.type==='pointermove'&&e.buttons!==0)until=performance.now()+350
  if(e.pointerType!=='touch')return
  events(e.type)
  if(e.type!=='pointerdown'||!e.isTrusted)return
  const start=e.timeStamp
  requestAnimationFrame(()=>{if(!controller.signal.aborted&&document.visibilityState==='visible')record(data.touch,performance.now()-start)})
 }
 for(const type of ['pointerdown','pointermove','pointerup','pointercancel','lostpointercapture'])window.addEventListener(type,touch,opts)
 for(const type of ['resize','orientationchange','fullscreenchange','visibilitychange','offline','online']){
  const dest=type==='fullscreenchange'||type==='visibilitychange'?document:window
  dest.addEventListener(type,()=>{update(type);last=0;events(type)},opts)
 }
 for(const type of ['error','unhandledrejection','webglcontextlost']){
  window.addEventListener(type,e=>{
   if(!activeScene()||data.errors.length>=80)return
   // Headless graphics contexts may be deliberately disposed on route exit.
   if(e.type==='webglcontextlost'&&!e.target?.isConnected)return
   data.errors.push({id:routeID(),type,ms:Math.round(performance.now()-data.clock)})
  },opts)
 }
 heap();raf=requestAnimationFrame(loop)
 data.stop=()=>{controller.abort();cancelAnimationFrame(raf)}
 return data
}
function report(){
 const fields=Object.fromEntries(manual.map(([k,,,num])=>{
  const s=String(journal.fields[k]||'').trim()
  return [k,num?(s&&Number.isFinite(+s)&&+s>=0?+s:null):s]
 }))
 const s=session
 const data={format:'chemistry-vision.rehearsal/v1',...stamp,started:s?.started||null,exported:iso(),hardwareConfirmed:journal.hardwareConfirmed,
  ...fields,...runtime(),frameP95Ms:percentile(s?.samples||[]),touchToFrameMs:percentile(s?.touch||[]),switchCount:s?.trips||0,
  sampleCount:s?.samples.length||0,touchCount:s?.touch.length||0,profileAtStart:s?.profile,counts:s?.counts||{},observedScenes:s?.scenes||[],
  environmentChanges:s?.changes||[],renderWarnings:s?.errors||[],browserMemorySamples:s?.memory||[],
  firstLabVisibleMs:s?.first,notes:'仅教师主动开启后在本地采样。firstLabVisibleMs 从进入演练至首次出现三维画布。frameP95Ms 为活动期间浏览器 rAF 时间间隔。touchToFrameMs 为触摸事件到下次 rAF 回调的等待。二者均不等于屏幕实测延迟。JS 堆为浏览器估值，与进程内存不同。实拍延迟、冷启动、型号、系统与现场证据由教师填写。'}
 const ready=data.hardwareConfirmed&&s&&manual.slice(0,5).every(([k])=>fields[k])
 data.cases=cases.map(([id,severity,title,minute,steps,expected,resource],i)=>{
  const {actual,evidence,conclusion}=journal.notes[i]
  let permitted=!!(ready&&actual.trim()&&evidence.trim())
  if(id==='STABILITY')permitted&&=!data.renderWarnings.length&&data.switchCount>=20&&fields.memoryAfter>0&&fields.memoryBefore>0
  if(id==='OFFLINE')permitted&&=fields.offlineColdStartMs>0
  if(id==='TOUCH')permitted&&=data.touchCount>0
  if(id==='FULLSCREEN')permitted&&=(data.counts.fullscreenchange||0)>=3
  if(id==='METRICS')permitted&&=fields.screenResponseMs>0&&fields.offlineColdStartMs>0&&data.sampleCount>0
  return {id,severity,title,minute,steps,expected,resource,actual,evidence,conclusion:conclusion==='失败'?'失败':permitted?conclusion:pending}
 })
 data.conclusion=data.cases.some(c=>c.conclusion==='失败')?'失败':data.cases.some(c=>c.conclusion!== '通过')?pending:'现场记录已填，证据待独立复核'
 return data
}

const group=(icon,title,explanation)=>`<div class="rhHeading"><span>${ic(icon)}</span><div><h2>${title}</h2><p>${explanation}</p></div></div>`
const total=cases.length
function draw(root){
 const r=report(),live=!!session
 const buttons=(entries)=>entries.map(([p,n,i])=>btn('rhScene:'+routes.findIndex(x=>x[0]===p),i,n)).join('')
 const steps=r.cases
 root.innerHTML=`<div class="rhTop row wrap gapSmall">
  <h1>希沃课堂演练</h1><span class="rhBadge">${live?'本机采集中':'15 分钟'}</span>
  <div class="flex"></div>
  ${live?btn('rhStop','Square','结束演练','ghost'):btn('rhStart','Play','开始演练','primary')}
  ${btn('rhExport','Download',live?'导出现场记录':'导出记录',live?'primary':'')}
 </div>
 <div class="rhStage flex">
  <aside class="panel col rhOutline scroll">
   <h2>现场检查</h2>
   <button data-act="rhGo:0" class="${!selected?'chosen':'ghost'}">${ic('Monitor')}设备与计时</button>
   ${steps.map((c,i)=>`<button data-act="rhGo:${i+1}" class="${selected===i+1?'chosen':'ghost'}"><b>${String(i+1).padStart(2,'0')}</b><span>${c.title}</span><i class="${c.conclusion==='通过'?'ok':c.conclusion==='失败'?'bad':''}" title="${c.conclusion}">${ic(c.conclusion==='通过'?'Check':c.conclusion==='失败'?'CircleAlert':'Circle')}</i></button>`).join('')}
   <small>数据只留在本次窗口。离开前请导出，证据文件另存。系统实拍与教室后排视读须在真机完成。</small>
  </aside>
  <section class="panel rhPage scroll">
   <div class="rhMetrics">
    ${[['完整往返',r.switchCount+' / 20'],['活动帧间隔 p95',fmt(r.frameP95Ms)],['触摸到下次回调 p95',fmt(r.touchToFrameMs)]].map(([name,v])=>`<div><small>${name}</small><strong>${v}</strong></div>`).join('')}
   </div>
   <p class="rhHint">浏览器采样　·　${r.sampleCount} 个帧间隔，${r.touchCount} 次触摸。测量的是前端回调，屏幕实际响应需另拍。${r.renderWarnings.length?'检测到运行提示，见导出记录。':''}</p>
   <div id="rhDetail"></div>
  </section>
 </div>`
 const detail=$('#rhDetail')
 const swatch=r.hardwareConfirmed?'已声明现场实机':'待实机验证'
 if(!selected){
  detail.innerHTML=group('Monitor','设备与计时','先断开网络并关闭浏览器。从打开程序到第一次成功拖动水分子，用秒表计时。回到「课堂演练」后在这里记录。')+
  `<div class="rhSummary"><b>当前窗口</b>　${r.viewport} CSS px　·　DPR ${r.dpr}　·　最多 ${r.touchPoints} 个触点　·　${r.onlineHint?'浏览器报告可能在线':'浏览器报告离线'}
  <small>${esc(r.userAgent)}<br>版本 ${esc(stamp.version)}　·　程序 ${stamp.build}　·　场景 ${stamp.sceneVersion}</small></div>
  <label class="rhConfirm"><input type="checkbox" id="rhDevice" ${journal.hardwareConfirmed?'checked':''}>我正在实际教室的希沃设备上操作，能提供现场证据。</label>
  <div class="rhFields">${manual.map(([k,label,idea,num])=>`<label>${label}<input data-key="${k}" type="${num?'number':'text'}" ${num?'min="0" step="any"':'maxlength="160"'} value="${esc(journal.fields[k]||'')}" placeholder="${idea}"></label>`).join('')}</div>
  <p class="rhHint">不知道的值留空。物理分辨率和系统缩放请查看 Windows 的显示设置。退出或关机前先导出。${swatch}。</p>
  <div class="row gapSmall wrap between">${btn('rhGo:1','ArrowRight','检查断网启动','chosen')}${!live?btn('rhStart','Play','开始演练','primary'):btn('rhScene:0','Atom','返回水分子','primary')}</div>`
  $('#rhDevice').onchange=e=>{journal.hardwareConfirmed=e.target.checked;const y=$('.rhPage').scrollTop;draw(root);$('.rhPage').scrollTop=y}
  for(const field of $$('[data-key]',detail))field.oninput=()=>{journal.fields[field.dataset.key]=field.value}
 }else{
  const index=selected-1,c=steps[index],note=journal.notes[index]
  const related=c.id==='BUTTONS'?[1]:c.id==='TOUCH'?[0]:c.id==='FULLSCREEN'?[2,4]:c.id==='LASTROW'?[1,4]:c.id==='TEACH'?[4,6]:c.id==='STABILITY'?[0,3,1,4]:[0,3]
  detail.innerHTML=group('ShieldCheck',esc(c.title),c.minute+'　·　'+c.severity)+
   `<div class="rhBrief"><p>${esc(c.steps)}</p><strong>预期结果</strong><p>${esc(c.expected)}</p></div>
   <div class="row gapSmall wrap">${buttons(related.map(i=>routes[i]))}</div>
   <p class="rhHint">在演示中点左上角的「演练」返回。完整往返按进入三维、切到反应、再返回三维计数。${live?'':'需先开始演练才会采样。'}</p>
   <label>实际结果<textarea id="rhActual" rows="2" maxlength="1500" placeholder="记录读数、观察结果或可重现的问题">${esc(note.actual)}</textarea></label>
   <label>现场证据编号<input type="text" id="rhProof" maxlength="380" value="${esc(note.evidence)}" placeholder="如相机录像文件名和时间点，不填学生姓名"></label>
   <div class="row wrap gapSmall rhChoice">
   ${[pending,'通过','失败'].map((k,i)=>btn('rhResult:'+i,['Circle','Check','CircleAlert'][i],k,k===note.conclusion?'chosen':'')).join('')}
   <div class="flex"></div>${btn('rhGo:'+(selected%total+1),'ArrowRight',selected===total?'返回首项':'下一项','primary')}
   </div>
   <p class="rhHint" id="rhStatus"></p>`
  const update=()=>{
   const effective=report().cases[index].conclusion
   $('#rhStatus').textContent=effective!==note.conclusion?'现场资料或测量项尚不完整，导出时保留「待实机验证」。':'当前记录　'+effective+'。保留现场录像或截图供独立复核。'
   const stat=$('[data-act="rhGo:'+selected+'"] i')
   if(stat){
    stat.title=effective;stat.className=effective==='通过'?'ok':effective==='失败'?'bad':''
    stat.innerHTML=ic(effective==='通过'?'Check':effective==='失败'?'CircleAlert':'Circle')
   }
  }
  $('#rhActual').oninput=e=>{note.actual=e.target.value;update()}
  $('#rhProof').oninput=e=>{note.evidence=e.target.value;update()}
  on({rhResult:n=>{
   note.conclusion=[pending,'通过','失败'][Number(n)]
   $$('[data-act^="rhResult:"]',detail).forEach((el,i)=>el.classList.toggle('chosen',i===Number(n)))
   update()
  }})
  update()
 }
}
function download(){
 const r=report()
 save('化学视界-课堂演练-'+r.exported.replace(/[^0-9]/g,'').slice(0,14)+'.json',JSON.stringify(r,null,2)+'\n','application/json;charset=utf-8')
 toast('本地记录已生成。请单独保留照片和视频。')
}
export function rehearsal(){
 const root=$('#app')
 root.className='rehearsal'
 document.title='希沃课堂演练 · 化学视界'
 $('header nav .active')?.classList.remove('active')
 $('header nav [aria-current]')?.removeAttribute('aria-current')
 function start(page=0){
  if(!session){session=track();brand()}
  go(...routes[page][0].split('/'))
 }
 on({
  rhGo:i=>{selected=Number(i);draw(root);$('.rhPage').scrollTop=0},
  rhStart:()=>start(),rhScene:i=>start(Number(i)),
  rhExport:download,rhStop:()=>{
   modal('结束课堂演练',`<div class="prose"><p>演练记录只存于这次窗口。可先导出现场记录，核对文件后再结束。结束时清除本次记录。</p><div class="row wrap gapSmall">
   ${btn('close','ArrowLeft','继续演练')+btn('rhExport','Download','导出记录','chosen')+btn('rhConfirm','Square','结束并清空','primary')}</div></div>`)
   on({rhConfirm:()=>{close();session?.stop();session=null;journal=fresh();selected=0;brand();draw(root)}})
  }
 })
 draw(root)
}
