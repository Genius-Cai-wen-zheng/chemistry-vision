import {$,$$,ic,esc,btn,seg,go,run,on,modal,close,copy,toast,books,lessons,findLesson} from './core'
import {nativeMode,localCall} from './collection'
import {assetById} from './assets'
import {lessonById} from './kb'
import {parseSource} from './refs'
import {figureFor} from './plates'
import {mediaArtwork,mediaCount,mediaStepNames,mediaStepSource} from './stock'
import {reviewSources} from './sourcecheck'
import {pageData} from './reader'
import './personal.css'

const api=(name,fields)=>localCall('personal/'+name,fields)
const isRevision=id=>/^CV-[a-f0-9]{20}$/.test(id)
const readable=t=>new Date(t).toLocaleString('zh-CN',{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit',hour12:false})
const identity=id=>isRevision(id)?' · '+id.slice(-5):''
const version=v=>'第 '+v.depth+' 版'+identity(v.id)
const errorOf=ex=>ex?.message||'请刷新后再试'
const stamp=s=>`<span class="mineMark ${s==='已选用'?'active':s==='草稿'?'new':''}">${esc(s)}</span>`
const lessonName=id=>{const l=lessonById(id);return l?books[l.book].short+' · '+l.title:id}
const time=t=>`<time datetime="${esc(t)}">${esc(readable(t))}</time>`
function lookup(base=''){
 const [code,at]=base.split('@')
 const figure=figureFor(code),visual=assetById(code)
 const ref=figure?.source||(at?mediaStepSource(code,at):'')||visual?.source||code
 const src=parseSource(ref)
 const name=figure?figure.name+' '+figure.caption:visual?visual.name+(at?' · 分步 '+at:''):src?.label||''
 const lesson=(at&&src&&findLesson(src.b,src.p)?.id)||visual?.lessons[0]||figure?.page?.l?.id||(src?findLesson(src.b,src.p)?.id:'')
 return {code,at,name,figure,visual,lesson,ref,src}
}
function consult(code='',title='查看出处'){
 const {src,figure,visual,at}=lookup(code)
 if(figure)return btn('lessonView:'+code,'Image',title)
 if(visual)return btn('mediaInfo:'+visual.id+(at?':step-'+at:''),'Box',title)
 if(src)return btn('page:'+src.b+':'+src.p,'BookOpen',title)
 return ''
}
const chosen=(items,v)=>items.map(([key,label])=>`<option value="${esc(key)}"${key===v?' selected':''}>${esc(label)}</option>`).join('')
const lectureOptions=[['','选择关联课目'],...lessons.map(l=>[l.id,lessonName(l.id)])]
function requestText(idea,item={},mode='new'){
 const {id,title,base}=item
 const parent=id?'先用 read_personal_material 读取 '+id+' 并看实图，核对父版依据后保留原稿，另存时 parent 为 '+id+'。':'请新建一份个人资料草稿。'
 return [idea||'请帮我整理这份化学教学素材。',title?'当前素材《'+title+'》。':'',parent,
 base?'沿用化学视界底稿 '+base+'。先核对 read_visual 或 read_chemistry_page 对应的原始画面和出处，不改原文件。':'',
 mode==='style'&&id?'仅改样式，设置 styleOnly=true，省略 content。保留已有依据并逐一重新查证，保持元素图例、坐标、键角、轨迹、单位和计算方式不变。':'核实概念、语言、适用边界、反应条件和守恒关系。涉及反应式用 reactions 填写。涉及新三维分子先确认精确异构体及具体来源，再按技能规范建模。',
 '每次另存前用 image=true 调阅对应教材原页或图号、上版和底稿的每个所用分步，模型加 geometry=true。讲解步骤用 stepFrames 逐步指定配图，核对各步 state.source 并逐页列入 evidence。动态演示未绑定的步骤不配图。查本地教材，也可查公开权威资料，分清引用和自编解释。在 evidence 中逐条记录实际查阅的出处、位置和结论，verified 写复核结果。没有证据就先报告缺口，不能编造。',
 '凡内置可读的 PubChem 和 NIST WebBook 记录，即使同时引用教材也逐条调用 read_chemistry_reference。用 save_personal_material 另存新草稿。用 read_personal_material(image=true) 检查总览与每一步，告诉我版本号、核查过程及仍需确认的内容，留给我在「个人资料」选用。'].filter(Boolean).join('\n')
}
function askKimi(item={},kind='new'){
 const isOld=!!item.id,example=kind==='style'?'换成深蓝底，图在右边，文字放大，提高投影对比度。':item.base?'用这幅图讲清观察顺序，改成两步讲解，保留原图，适合教室大屏。':'为我整理一份氨和水的键角对比，分两步呈现，写清数据来源。'
 modal('交给 Kimi 修改或新建',`<div class="col gap mineAsk">
 <p>${esc(item.title||'新建个人素材')}${isOld?esc(' · '+version(item)):''}</p>
 ${isOld?`<div>${seg([['style','只改外观'],['full','修改内容']],kind,'mineAskKind')}</div>`:''}
 <label>说明你的想法<textarea id="mineIdea" rows="4" maxlength="3200" placeholder="${esc(example)}"></textarea></label>
 <div class="row gapSmall wrap">${btn('mineExample','Lightbulb','填入示例','ghost accent')}<div class="flex"></div>${btn('mineSend','Copy','复制给 Kimi','primary')}</div>
 <small>粘贴到已连接的 Kimi Work 或 Kimi Code。复制的文字会附上素材编号、查证和另存要求。只有你能在本机选用新版。</small>
 </div>`)
 on({mineAskKind:key=>{kind=key;$$('[data-act^="mineAskKind:"]').forEach(el=>el.classList.toggle('chosen',el.dataset.act==='mineAskKind:'+key))},
 mineExample:()=>{$('#mineIdea').value=example},mineSend:()=>{
 const idea=$('#mineIdea').value.trim()
 if(!idea){toast('写下想法，或先填入示例');return}
 copy(requestText(idea,item,kind))
 }})
}
function placeToolbar(tools){
 return `<div class="mineTop row wrap gapSmall">
 ${btn('go:prep','ChevronLeft','备课资料','ghost')}<div class="mineTrail"></div><h1>个人资料</h1>
 <div class="flex"></div>${tools}</div>`
}
function offline(el,base){
 const {name}=lookup(base)
 el.innerHTML=placeToolbar(btn('mineAsk','Sparkles','交给 Kimi','primary'))+`<div class="mineStandalone">
 <div class="mineSign">${ic('NotebookPen')}</div>
 <h2>${esc(name||'在本机管理你的素材版本')}</h2>
 <p>你正在静态浏览。请从「01-打开化学视界」启动本机应用，进入「备课资料 → 个人资料」，即可对照、改稿和选用版本。原版教材和模型一直保留。</p>
 <p>你也可以现在复制要求，直接发给已连接的 Kimi Work 或 Kimi Code。</p>
 <div class="row wrap gapSmall center">${btn('mineAsk','Copy','写下想法','primary')+btn('kimiHelp:422','Link2','连接说明')}</div></div>`
 on({mineAsk:()=>askKimi({base,title:name})})
}
let filter={query:'',all:true,family:'',offset:0,lesson:''}
const inProgress=new Map()
export function personal(action='',param=''){
 let el=$('#app')
 el.className='mine'
 const screen=document.createElement('div')
 screen.className='mineRoot col'
 el.appendChild(screen)
 if(!nativeMode()){offline(screen,action==='new'?param:'');return}
 if(['new','style','edit'].includes(action)){
  editView(screen,action,param).catch(e=>fault(screen,e))
  return
 }
 browse(screen,isRevision(action)?action:'')
}
function fault(root,err){
 if(!root.isConnected)return
 root.innerHTML=placeToolbar(btn('go:personal','RefreshCcw','重新打开'))+`<div class="mineStandalone"><h2>未能打开这份资料</h2><p>${esc(errorOf(err))}</p></div>`
}
function browse(root,active){
 root.innerHTML=placeToolbar(
  btn('mineRefresh','RefreshCcw','','','刷新 Kimi 新增的资料')+btn('mineNewAsk','Sparkles','交给 Kimi')+btn('go:personal:new','Plus','新建素材','primary'))+
  `<div class="mineDesk flex">
  <aside class="mineShelf col">
   <label class="mineSearch row gapSmall">${ic('Search')}<input type="search" id="mineFilter" placeholder="搜索我的素材" aria-label="搜索我的素材" maxlength="180" value="${esc(filter.query)}"></label>
   <div class="row gapSmall wrap mineScopes">${seg([['all','所有版本'],['used','已选用']],filter.all?'all':'used','mineScope')}${btn('mineMore','ListFilter','','','按课目筛选')}</div>
   <div id="mineHint"></div>
   <div id="mineList" class="scroll flex" role="list"></div>
   <div id="minePager"></div>
  </aside>
  <section id="mineSheet" aria-live="polite" class="col"><div class="mineFiller">正在读取版本记录…</div></section>
 </div>`
 let serial=0,loading=0,current=null,stageSerial=0,shownStep=0,view='refs',timer
 const activeSheet=()=>root.isConnected&&$('#mineSheet',root)
 const frame=(id,n=0)=>api('read',{id,step:n,image:true})
 function noEntry(empty){
  const title=empty?'第一份素材，从课堂需要开始':'暂时没有匹配的版本'
  const body=empty?'可以用教材原图、三维模型或演示的任一步作底稿，也可以从空白讲解卡开始。Kimi 新建的草稿也会出现在这里。':'试试其他关键词，或切换到所有版本。'
  $('#mineSheet').innerHTML=`<div class="mineFiller"><div class="mineSign">${ic(empty?'NotebookPen':'Search')}</div><h2>${title}</h2><p>${body}</p>
   <div class="row wrap gapSmall center">${empty?btn('browseAssets','LayoutGrid','从演示改稿')+btn('plateGallery','Image','从教材图改稿')+btn('go:personal:new','Plus','新建','primary'):btn('mineClear','RefreshCcw','显示全部','primary')}</div>
   ${empty?`<div class="minePolicy">${ic('ShieldCheck')} 另存新版本　·　查阅依据　·　教师复核后选用</div>`:''}</div>`
 }
 function showActive(){
  $$('[data-mine-id]',root).forEach(x=>{let chosen=x.dataset.mineId===active;x.classList.toggle('here',chosen);x.setAttribute('aria-current',chosen?'true':'false')})
 }
 async function refresh(select='',keep=false){
  const id=++loading
  const list=$('#mineList',root),top=keep?list.scrollTop:0
  const {query,lesson,family,all,offset}=filter
  const old=$('#mineHint',root)
  if(!old)return
  old.innerHTML=(lesson||family)?btn('mineClear','X',family?'仅此系列':lessonName(lesson),'chosen full'):''
  try{
   const r=await api('list',{query,lesson,family,allVersions:all,offset,limit:40})
   if(id!==loading||!activeSheet())return
   if(r.skipped)old.innerHTML+=`<small class="warn">有 ${r.skipped} 份记录读取异常，已跳过</small>`
   list.innerHTML=r.items.map(v=>`<button type="button" data-mine-id="${esc(v.id)}" data-act="mineOpen:${esc(v.id)}"><span class="row gapSmall">${stamp(v.status)}<small class="truncate flex">${esc(v.group)}</small></span><b>${esc(v.title)}</b><span class="row between"><small>${esc(version(v))}</small>${time(v.created)}</span></button>`).join('')
   list.scrollTop=top
   $('#minePager').innerHTML=`<div class="row between"><small>共 ${r.total} 个版本</small>${offset?btn('minePrev','ChevronLeft','','','上一批'):''}${r.next?btn('mineNext','ChevronRight','','','下一批'):''}</div>`
   if(!r.total&&!select){serial++;current=null;noEntry(!query&&!lesson&&!family&&all);return}
   const target=select||r.items[0]?.id
   if(target)await open(target)
  }catch(e){if(activeSheet()&&id===loading)fault(root,e)}
 }
 async function open(id){
  let pending=++serial
  active=id;showActive()
  try{
   const d=await frame(id)
   if(!activeSheet()||pending!==serial)return
   current=d;view='refs';shownStep=0;paint()
  }catch(e){
   if(pending===serial&&activeSheet()){
    current=null
    $('#mineSheet').innerHTML=`<div class="mineFiller"><h2>无法预览这个版本</h2><p>${esc(errorOf(e))}</p>${btn('mineRefresh','RefreshCcw','重新检查')}</div>`
   }
  }
 }
 function paint(){
  const {revision:v,summary:s,prior,contentChanged}=current
  const c=v.input.content,total=(c.reactions?.length||0)+(c.panels?.length||0)
  const approved=s.status==='已选用',stale=s.status==='底稿有更新'
  $('#mineSheet').innerHTML=`<div class="mineLead">
   <div class="row gapSmall wrap">${stamp(s.status)}<small>${esc(version(v))}　${time(v.created)}</small>${prior?`<small class="mineChange">${contentChanged?'内容有改动':'内容与上版一致'}</small>`:''}
   <div class="flex"></div>${btn('mineHistory','Layers','版本记录','ghost accent')}</div>
   <h2>${esc(s.title)}</h2>
   </div>
   <div class="mineSpread flex">
    <div class="minePicture col gapSmall">
     <button type="button" class="minePreview flex" data-act="mineLarge" title="点击放大"><img src="${current.preview}" alt="${esc(c.title)} 讲解图"><i>${ic('ZoomIn')}</i></button>
     <div class="row gapSmall between">
      ${total?`${btn('mineStep:-1','ChevronLeft','','','上一张')}<b class="flex truncate" id="mineStepLabel"></b>${btn('mineStep:1','ChevronRight','','','下一张')}`:`<small class="flex">${esc(v.input.style.ratio)} · 讲解图</small>`}
      ${stale?'<small>原稿预览</small>':btn('minePlay','MonitorPlay','试讲','chosen')}
     </div>
     <div class="row gapSmall wrap mineActions">
       ${btn('mineAsk','Sparkles','让 Kimi 改','accent')+(stale?btn('mineShowRefs','BookOpen','查看依据'):btn('go:personal:style:'+s.id,'SlidersHorizontal','调外观')+btn('go:personal:edit:'+s.id,'Pencil','改内容'))}
     </div>
    </div>
    <div class="mineDetails col">
     ${seg([['refs','依据'],['notes','内容'],['diff','版本']],view,'mineTab','full')}
     <div class="scroll flex" id="mineInfo"></div>
    </div>
   </div>
   <div class="mineBar row gapSmall wrap">
     <div class="flex"><small>${approved?'已纳入默认检索，可供 Kimi 引用。':stale?'底稿或播放器有更新，旧稿已保留。请查证并另存，选用后才能用于默认检索。':'未纳入默认检索，原稿已保留。'}</small></div>
     ${approved?btn('mineChoose:off','Unlink','停用','ghost')+btn('mineCart','FolderOpen','加入素材夹')+btn('mineExport','Download','导出','primary'):stale?btn('go:personal:edit:'+s.id,'Pencil','核对并另存新版','primary'):btn('mineChoose:on','ShieldCheck',s.status==='曾选用'?'复核并恢复':'复核并选用','primary')}
   </div>`
   setStep(0,current.preview);detail(view)
 }
 function setStep(n,image){
  const c=current.revision.input.content,reactions=c.reactions||[],parts=c.panels||[],total=reactions.length+parts.length
  shownStep=n
  $('.minePreview img').src=image
  if(!total)return
  $('#mineStepLabel').textContent=n?`${n} / ${total}　`+(n<=reactions.length?'反应式':parts[n-reactions.length-1].heading):'总览 · '+total+' 步'
  $('[data-act="mineStep:-1"]').disabled=n<=0
  $('[data-act="mineStep:1"]').disabled=n>=total
 }

 function detail(kind){
  view=kind
  $$('[data-act^="mineTab:"]').forEach(b=>b.classList.toggle('chosen',b.dataset.act==='mineTab:'+kind))
  const {revision:v,prior,summary:s}=current
  const {input:a,geometry:g,checks=[]}=v,c=a.content
  const area=$('#mineInfo')
  const block=(title,value)=>value?`<article><h3>${esc(title)}</h3><p>${esc(value)}</p></article>`:''
  const sum=c=>[c.title,c.summary,c.scope,...(c.reactions||[]).map(x=>x.equation+'　'+x.condition),...(c.panels||[]).map(x=>x.heading+'　'+x.text),c.body].filter(Boolean).join('\n')
  const formulas=checks.map(({display,eachSide},i)=>`<article>
   <h3>反应 ${i+1} · 两侧元素和电荷相符</h3><b class="mineEquation">${esc(display)}</b><p>${esc(c.reactions[i].condition)}</p>
   <small>每侧　${esc(Object.entries(eachSide).map(([k,n])=>(k==='charge'?'电荷':k)+' '+n).join('，'))}</small></article>`).join('')
  const links=v.input.evidence.map((x,i)=>{
    const paper=consult(x.ref,'查看原件')
    return `<article class="mineRef"><h3><i>${i+1}</i> ${esc(x.title)}</h3>
    ${x.locator&&!x.title?.endsWith(x.locator)?`<small>${esc(x.locator)}</small>`:''}
    ${x.quote?`<blockquote>${esc(x.quote)}</blockquote>`:''}<p>${esc(x.finding)}</p>
    <div class="row gapSmall wrap">${paper||`<a class="btn" rel="noreferrer noopener" target="_blank" href="${esc(x.ref)}">${ic('ExternalLink')} 公开来源</a>`}
    ${btn('mineCopyRef:'+i,'Copy',paper?x.ref:'复制链接','ghost accent')}</div></article>`
  }).join('')
  const style=t=>[({left:'左文右图',right:'左图右文',stack:'上下分区',center:'居中'})[t.layout],t.size+'%',t.ratio,t.background,t.ink,t.accent,t.orientation?.join('° / ')].filter(Boolean).join('　')
  if(kind==='refs')area.innerHTML=block('适用条件',c.scope)+links+formulas+
    (g?block('三维身份 · PubChem CID '+g.cid,[g.title,g.inchiKey,g.note].join('\n')):'')+
    block('本次查证与复核',a.verified)+`<small>${esc(current.guide)}</small>`
  if(kind==='notes')area.innerHTML=block('核心讲解',c.summary)+block('适用条件',c.scope)+formulas+
    (c.panels||[]).map(x=>block(x.heading,x.text)).join('')+block('详细说明',c.body)+block('关联课目',s.lessons.map(lessonName).join('\n'))+block('主题词',c.tags?.join('、'))+
    (s.base?`<article><h3>原底稿</h3><p>${esc(lookup(s.base).name)}</p>${consult(s.base,'查看底稿')}</article>`:'')
  const evidenceList=z=>z.evidence.map(q=>[q.ref,q.locator,q.quote,q.finding].filter(Boolean).join('　')).join('\n')
  const frameList=z=>z.content.stepFrames?.map((n,i)=>(i+1)+'　'+(n===-1?'无图':n===0?'总览图':'原演示第 '+n+' 步')).join('\n')
  if(kind==='diff')area.innerHTML=block('改动说明',a.reason)+block('复核意见',s.review?.note)+
    (prior?`<div class="row wrap gapSmall">${btn('mineCompare','GitCompareArrows','两版对照','chosen')+btn('mineOpen:'+prior.id,'ArrowLeft','打开上版')}</div>`:'')+
    block('当前排版',style(a.style))+(prior?block('上版排版',style(prior.input.style)):'')+
    (prior&&current.contentChanged?block('上版内容',sum(prior.input.content))+block('当前内容',sum(c)):'')+
    (prior&&evidenceList(prior.input)!==evidenceList(a)?block('上版依据',evidenceList(prior.input))+block('当前依据',evidenceList(a)):'')+
    (prior&&frameList(prior.input)!==frameList(a)?block('上版配图',frameList(prior.input))+block('当前配图',frameList(a)):'')+
    `<article><h3>版本号</h3><p>${esc(v.id)}</p>${btn('mineId','Copy','复制版本号')}</article>`
  area.scrollTop=0
 }
 async function compare(){
  const d=current
  try{
   const before=await frame(d.prior.id)
   if(current!==d||!activeSheet())return
   modal('上版和当前版本',`<div class="mineCompare">${[before,d].map((r,i)=>`<section>
    <h3>${i?'当前版本':'上一个版本'}　${esc(version(r.revision))}　${stamp(r.summary.status)}</h3><img src="${r.preview}" alt="${esc(r.summary.title)}">
    <b>${esc(r.revision.input.reason)}</b><p>${esc(r.summary.summary)}</p><p>${esc(r.revision.input.content.scope)}</p>
    </section>`).join('')}</div><div class="row wrap gapSmall between">${btn('minePrevOpen','ArrowLeft','查看上版')+btn('close','Check','回到当前版','primary')}</div>`,'mineWide')
  }catch(e){toast(errorOf(e))}
 }
 async function choose(how){
  const d=current,id=d.summary.id
  const yes=how==='on'
  if(yes){
   if(!await reviewSources(d.revision.input,d,true)||!activeSheet()||current!==d)return
  }
  modal(yes?'复核后选用':'停止默认使用',`<div class="col gap mineApprove">
  <h3>${esc(d.summary.title)}　${esc(version(d.revision))}</h3>
  <p>${yes?'选用后，Kimi 会在相关备课时检索到此版。同系列原来选用的版本会保留，可随时恢复。':'此版将从默认检索中移除，原文件和修改记录保留。'}</p>
  ${yes?`<label class="row gapSmall"><input type="checkbox" id="mineSources">我已核对实际出处、适用条件和全部图文。涉及反应或模型时，也核对了化学与物理含义。</label>`:''}
  <label>教师记录<textarea id="mineReview" maxlength="320" rows="3" placeholder="${yes?'写下核对结果、适合的课时或使用边界':'记录停用原因'}"></textarea></label>
  <div class="row gapSmall wrap between">${btn('close','','取消','ghost')+btn('mineConfirm','Check',yes?'确认选用':'确认停用','primary')}</div>
  </div>`)
  on({mineConfirm:async el=>{
   if(yes&&!$('#mineSources').checked){toast('请先查证并核对全部素材');return}
   const note=$('#mineReview').value.trim()
   if([...note].length<2){toast('请记录复核意见');return}
   el.disabled=true
   try{
    await api('choose',{id,digest:d.digest,use:yes,note})
    if(activeSheet()&&current===d){close();toast(yes?'已选用此版，其他版本仍保留':'已停用，素材仍保留');await refresh(id,true)}
   }catch(e){toast(errorOf(e))}finally{el.disabled=false}
  }})
 }
 async function play(el){
  const ref=current
  el.disabled=true
  try{
   const response=await api('stage',{id:ref.summary.id})
   if(current!==ref||!activeSheet())return
   modal((ref.summary.status==='已选用'?'':ref.summary.status+'预览　·　')+ref.summary.title,`<iframe sandbox="allow-scripts" title="试讲" allow="fullscreen"></iframe>`,'mineStage')
   const child=$('.mineStage iframe')
   child.srcdoc=response.html
   $('#modal').onclose=()=>{child.remove();$('#modal').onclose=null}
  }catch(e){toast(errorOf(e))}finally{el.disabled=false}
 }
 async function deliver(el){
  const {summary:s}=current
  el.disabled=true
  try{
   const r=await localCall('materials',{title:s.title.replace(/[\\/:*?"<>|]/g,'-').trim()||'个人讲解卡',personal:[s.id]})
   if(!activeSheet())return
   modal('已导出个人素材',`<div class="col gap"><p>独立网页、配图和引用依据已保存。私人复核笔记保留在本机。三维模型等附件以随包清单为准。</p>
    <p class="minePath">${esc(r.folder)}</p>${btn('mineCopyFolder','Copy','复制文件夹路径','primary')}</div>`)
   on({mineCopyFolder:()=>copy(r.folder)})
  }catch(e){toast(errorOf(e))}finally{el.disabled=false}
 }
 function all(){filter={all:true,query:'',family:'',lesson:'',offset:0};go('personal')}
 function change(){clearTimeout(timer);filter.offset=0;refresh()}
 $('#mineFilter').oninput=e=>{filter.query=e.target.value;clearTimeout(timer);timer=setTimeout(()=>{if(activeSheet())change()},180)}
 on({
  mineOpen:open,mineRefresh:()=>refresh('',true),mineTab:detail,mineCompare:compare,
  mineHistory:()=>{filter={all:true,query:'',family:current.summary.family,lesson:'',offset:0};go('personal',current.summary.id)},
  minePrevOpen:()=>{close();open(current.prior.id)},
  minePrev:()=>{filter.offset-=40;refresh()},mineNext:()=>{filter.offset+=40;refresh()},
  mineNewAsk:()=>askKimi(),mineAsk:()=>askKimi(current.summary,'style'),
  mineClear:all,mineId:()=>copy(current.summary.id),mineScope:key=>{filter.all=key==='all';filter.offset=0;go('personal')},
  mineMore:()=>{
   modal('按课目筛选',`<div class="col gap mineSelect"><select id="mineCourse" aria-label="关联课目">${chosen([['','全部课目'],...lectureOptions.slice(1)],filter.lesson)}</select>${btn('mineLimit','Check','确定','primary')}</div>`)
   on({mineLimit:()=>{filter.lesson=$('#mineCourse').value;filter.family='';filter.offset=0;go('personal')}})
  },
  mineCopyRef:n=>copy(current.revision.input.evidence[+n].ref),
  minePlay:play,mineExport:deliver,mineChoose:choose,mineShowRefs:()=>{detail('refs');$('#mineInfo').scrollIntoView({block:'nearest'})},
  mineCart:()=>run('takePersonal:'+current.summary.id),
  mineLarge:()=>modal(current.summary.title,`<img class="mineLarge" src="${$('.minePreview img').src}" alt="配图大图">`,'mineWide'),
  mineStep:async x=>{
   const d=current,n=shownStep+Number(x),no=++stageSerial
   try{
    const image=n?(await frame(d.summary.id,n)).preview:d.preview
    if(d===current&&activeSheet()&&no===stageSerial)setStep(n,image)
   }catch(e){toast(errorOf(e))}
  }
 })
 refresh(active)
}

const colors=[
 ['松青','#F4F8FA','#183249','#00685D'],
 ['夜幕','#0D2942','#F5FAFF','#68E5C9'],
 ['暖白','#FFF8EA','#362B20','#944525'],
 ['墨紫','#F5F3FB','#27213C','#6949A2'],
 ['黑板','#173C34','#FFFEF2','#FFE99C']
]
function wizardStyle(st,custom){
 const field=(k,text)=>`<label class="row gapSmall flex"><input type="color" id="me-${k}" value="${esc(st[k])}">${text}</label>`
 return `<div class="meThemes row gapSmall wrap">${colors.map(([n,b,k,a],i)=>`<button type="button" style="background:${b};color:${k}" data-act="meTheme:${i}"><i style="background:${a}"></i>${n}</button>`).join('')}</div>
 <div class="meInks row gap wrap">${field('background','底色')+field('ink','文字')+field('accent','重点')}</div>
 <div class="row gap wrap">
 <label class="flex">版式<select id="me-layout">${chosen([['right','左图右文'],['left','左文右图'],['stack','上图下文'],['center','上下居中']],st.layout)}</select></label>
 <label class="flex">画幅<select id="me-ratio">${chosen([['16:9','16∶9 宽屏'],['4:3','4∶3 标准'],['1:1','1∶1 方图']],st.ratio)}</select></label>
 </div>
 <label>目标字级 <output id="me-size-value">${st.size}%</output><input type="range" id="me-size" min="85" max="140" step="1" value="${st.size}"></label>
 ${custom?`<div class="meRotate"><label>三维视角<select id="me-angleMode">${chosen([['auto','自动选角，尽量避免原子遮挡'],['custom','手动旋转整体，单位为度']],st.orientation?.length?'custom':'auto')}</select></label><div class="row gapSmall" id="me-axis" ${st.orientation?.length?'':'hidden'}>${['x','y','z'].map((k,i)=>`<label class="flex">${k} 轴<input type="number" id="me-angle${i}" value="${esc(st.orientation?.[i]||0)}" step="any" min="-360" max="360"></label>`).join('')}</div></div>`:''}
 <small>配图保留元素图例和科学标记。文字会自动适应版面。</small>`
}
async function editView(root,mode,param){
 const clone=mode!=='new',locked=mode==='style',key=mode+'/'+param
 if(clone)root.innerHTML=placeToolbar('')+'<div class="mineStandalone">正在读取上版与配图…</div>'
 const record=clone?await api('read',{id:param,image:true}):null
 if(!root.isConnected)return
 if(locked&&record.summary.status==='底稿有更新'){
  go('personal','edit',param)
  return
 }
 const src=record?.revision.input,base=clone?src.base||'':param,ref=lookup(base)
 if(ref.at&&!(Number.isInteger(+ref.at)&&+ref.at>=1&&+ref.at<=mediaCount(ref.code)&&String(+ref.at)===ref.at))throw Error('请选择已有的分步图。')
 if(base&&!ref.name)throw Error('未找到这份底稿，请从演示或教材图表中选择。')
 const old=inProgress.get(key)
 const c=old?.content||src?.content||{title:ref.name.slice(0,54),group:ref.lesson?lessonById(ref.lesson)?.title?.slice(0,36):'',lessons:ref.lesson?[ref.lesson]:[]}
 const st=old?.style||src?.style||{layout:'right',ratio:'16:9',size:100,background:colors[0][1],ink:colors[0][2],accent:colors[0][3]}
 const ev=old?.evidence||src?.evidence||[{ref:ref.figure?.code||ref.src?.source||''}]
 const get=k=>$('#me-'+k,root)
 const input=(k,label,value='',max=80,placeholder='',lines=0)=>{
   const attr=`id="me-${k}" maxlength="${max}" placeholder="${esc(placeholder)}"`
   return `<label>${esc(label)}${lines?`<textarea ${attr} rows="${lines}">${esc(value)}</textarea>`:`<input type="text" ${attr} value="${esc(value)}">`}</label>`
 }
 const select=(k,label,v)=>`<label>${label}<select id="me-${k}">${chosen(lectureOptions,v)}</select></label>`
 const section=(title,html,open=false)=>`<details ${open?'open':''}><summary>${title}${ic('ChevronDown')}</summary><div class="meBlock col gap">${html}</div></details>`
 const molecule=(c.molecule||{})
 const subject=!locked?section('讲解内容',`
 ${input('title','标题',c.title,54,'给这份资料一个标题')}
 ${input('group','个人分组',c.group,36,'如 分子结构')}
 ${select('lesson','关联课目',c.lessons?.[0])}
 ${input('related','其他课目编号 · 可选',c.lessons?.slice(1).join(' '),82,'例如 142、422')}
 ${input('tags','检索词 · 可选',c.tags?.join('、'),520,'用顿号分开')}
 ${input('summary','核心讲解',c.summary,128,'一两句话说明关键现象或结论',3)}
 ${input('scope','适用条件和边界',c.scope,140,'数据条件、简化假定和适用范围',3)}
 ${input('body','详细说明 · 可选',c.body,6000,'讲稿或教学提示，反应方程式请单列',5)}
 `,true)+section('方程式与分步图　·　可选',`<small>反应式之间单独添加。每条反应式和每一小步都会生成一张图，共可加 12 张。</small>
 <div id="me-reactionRows" class="meRows"></div>${btn('meAdd:reaction','Plus','增加反应')}
 <div id="me-panelRows" class="meRows"></div>${btn('meAdd:panel','Plus','增加讲解步骤')}`,!!(c.panels?.length||c.reactions?.length))+
 (!base?section('新分子模型　·　可选',`<p>先核对具体物质，填齐四项，并在依据中添加 https://pubchem.ncbi.nlm.nih.gov/compound/ 后接数字 CID 的资料页。本库外分子名采用登记的 Title。另存时只向 PubChem 发送数字 CID。仅支持可独立复核的单个中性分子。</p>
 ${input('cid','PubChem CID',molecule.cid,9,'数字')+input('compound','已核对的中文名或登记名',molecule.name,54)+input('formula','登记分子式',molecule.formula,60,'C2H5Br')+input('inchikey','InChIKey',molecule.inchiKey,27,'完整的 27 字符物质标识')}<small>计算构象需标明来源，不能当作实测结果。此处不接受自填坐标。</small>`,!!c.molecule):''):''
 const art=ref.figure?.preview||(ref.visual?mediaArtwork(ref.code,ref.at):ref.src&&!record?await pageData(ref.src.b,ref.src.num):'')
 if(!root.isConnected)return
 root.innerHTML=placeToolbar(btn('meBack','ArrowLeft','返回')+btn('meAsk','Sparkles','让 Kimi 改')+btn('meSave','Save','另存草稿','primary'))+
 `<div class="mineEdit flex">
 <form class="meForm scroll" autocomplete="off">
   <div class="meHeading"><h2>${locked?'调整外观':clone?'另存新版本':'新建个人素材'}</h2>
    <p>${base?'底稿 · '+esc(ref.name):clone?esc(record.summary.title):'填写内容与查证信息，另存后可在版本记录中继续修改。'}</p>
    <div class="row wrap gapSmall">${base?consult(base,'查看底稿'):''}${record?stamp(record.summary.status)+`<small>${esc(version(record.revision))} · 上版始终保留</small>`:''}</div>
    ${record?.summary.status==='底稿有更新'?'<small class="accent">可沿用原来的文字和外观。请查看当前底稿与依据，填写本次复核结果，再另存草稿。完成复核并选用后，旧稿仍保留。</small>':''}
    ${locked?`<small class="row gapSmall">${ic('LockKeyhole')} 仅改外观，沿用上版讲解和科学数据</small>`:''}</div>
   ${subject}
   ${section('外观与版式',wizardStyle(st,!!c.molecule||!clone&&!base),locked||clone)}
   ${section('查阅依据',`<small>${locked?'请逐项重查上版资料。':'至少提供一条实际查阅的依据。'}教材填页号或图表编号，可补充公开资料的 HTTPS 地址。至少应查阅一份教材依据或直接核对 PubChem、NIST 记录。不要填写私有链接或密钥。</small>
    <div id="me-refRows" class="meRows"></div>${locked?'':btn('meAdd:ref','Plus','增加依据')}`,true)}
   ${section('本次复核',`${input('reason','本次意图或具体改动',old?.reason,300,'如 让后排看得清标注',2)}
    ${input('verified','复核结果 · 至少 8 字',old?.verified,1200,'核对了哪些图文和条件？是否有适用限制？',3)}
    <label class="meCheck row gapSmall"><input type="checkbox" id="me-checked">我已实际查阅本次所列资料，确认科学含义准确。</label>`,true)}
   <div class="meEnd row gapSmall">${btn('meDiscard','Trash2','放弃编辑','ghost')+btn('meSave','Save','另存草稿','primary flex')}</div>
 </form>
 <aside class="meSight col gap">
   <div class="row gapSmall wrap"><h2>课堂配图</h2><div class="flex"></div>${btn('mePreview','Eye','核对预览','chosen')}</div>
   <div class="flex meViewport">${art||record?`<img alt="上版或底稿" src="${record?.preview||art}">`:`<div class="mineSign">${ic('Notebook')}</div>`}</div>
   <div id="me-status" role="status">${record?'上版配图，修改后请刷新预览。':art?'原配图，核对预览时会套用你的版式。':'填写内容和依据后可生成配图预览。'}</div>
   <small>仅保存为个人草稿。教材原图和既有版本不会改写。</small>
 </aside></div>`
 const from=(key)=>get(key)?.value.trim()||''
 const split=(k)=>from(k).split(/[，、,；;\s]+/u).filter(Boolean)
 let rows=0,lastReq=0,delayed,modified=!!old
 function addRow(type,r={},n=-1){
  const box=get(type+'Rows')
  const row=document.createElement('div'),id='row'+(++rows)+'-'
  row.className='meRow col gapSmall'
  row.dataset.prefix=id
  const field=(k,...args)=>input(id+k,args[0],r[k],...args.slice(1))
  const fields={
    ref:()=>`${field('ref','页号、图号或网址',1600,'如 B3-P66 或 B3-P66#2')}
      <div class="meOpenRef"></div>
      ${field('title','公开资料标题',160,'教材出处会自动补充')}
      ${field('locator','查阅位置',200,'如 图中横轴、数据表的温度栏')}
      ${field('quote','教材原句 · 可选',160,'逐字核验，图示数据请填查阅位置',2)}
      ${field('finding','该依据能支持什么',560,'写清实际发现及所需条件',3)}`,
    reaction:()=>`${field('equation','配平的方程式',350,'2NO2(g) ⇌ N2O4(g)')}<small>物质用「 + 」分隔，电荷如 Cu^2+ 。</small>${field('condition','条件或半反应说明',95,'温度、介质及反应范围')}`,
    panel:()=>field('heading','小标题',36)+field('text','分步说明',160,'观察、解释或对照',3)
  }
  row.innerHTML=`<div class="row gapSmall between"><h3>${({ref:'依据',reaction:'反应',panel:'步骤'})[type]}</h3>${locked?'':btn('meDel','Trash2','','ghost','移除此项')}</div>`+fields[type]()
  if(type!=='ref'&&(base||c.molecule)){
   const names=mediaStepNames(ref.code)
   const options=[[-1,'无配图，单独讲解'],[0,ref.at?'沿用底稿第 '+ref.at+' 步':'沿用总览图'],...names.map((x,i)=>[i+1,(i+1)+'　'+x])]
   const pick=(n<0?-1:c.stepFrames?.[n])??(ref.visual&&(names.length||['demo','extra'].includes(ref.visual.kind))?-1:0)
   row.insertAdjacentHTML('beforeend',`<label>此步配图<select id="me-${id}frame">${chosen(options,pick)}</select></label><div class="meStepThumb"></div>`)
  }
  box.append(row)
  if(get(id+'frame')){
   const frame=get(id+'frame')
   const update=()=>{
    const v=Number(frame.value),n=v===0?ref.at:v
    const page=mediaStepSource(ref.code,n)||ref.ref
    const cite=page&&parseSource(page)
    const tip=cite?'<small>配图依据　'+esc(cite.label)+'　'+esc(page)+(page!==ref.ref?'　请在下方补充这页依据':'')+'</small>':''
    $('.meStepThumb',row).innerHTML=v>=0&&ref.visual?'<img alt="此步原图" src="'+mediaArtwork(ref.code,n)+'">'+tip:''
   }
   frame.addEventListener('input',update);update()
  }
  if(type==='ref'){
   if(locked)$$('input,textarea',row).forEach(x=>x.readOnly=true)
   function setRef(){
    const code=from(id+'ref'),url=/^https:\/\//i.test(code),paper=!!lookup(code).src
    get(id+'title').parentElement.hidden=!url&&paper
    get(id+'quote').parentElement.hidden=url
    $('.meOpenRef',row).innerHTML=paper?consult(code,'核对出处'):url&&/^https:\/\/[^ <>@\s]+$/i.test(code)?`<a class="btn" target="_blank" rel="noreferrer noopener" href="${esc(code)}">${ic('ExternalLink')}打开来源</a>`:''
   }
   get(id+'ref').addEventListener('input',setRef)
   setRef()
  }
  return row
 }
 ev.forEach(e=>addRow('ref',e))
 if(!locked){c.reactions?.forEach((e,i)=>addRow('reaction',e,i));c.panels?.forEach((e,i)=>addRow('panel',e,i+(c.reactions?.length||0)))}
 function collect(type,keys){
  return $$('.meRow',get(type+'Rows')).map(r=>Object.fromEntries(keys.map(k=>[k,get(r.dataset.prefix+k).parentElement.hidden?'':from(r.dataset.prefix+k)])))
 }
 function read(){
  let s={layout:from('layout'),background:from('background'),accent:from('accent'),ink:from('ink'),ratio:from('ratio'),size:+from('size')}
  const input={evidence:locked?src.evidence:collect('ref',['ref','title','locator','quote','finding']),style:s,verified:from('verified'),reason:from('reason')}
  if(clone)input.parent=param
  else if(base)input.base=base
  if(locked)input.styleOnly=true
  else{
   const data={title:from('title'),group:from('group'),summary:from('summary'),scope:from('scope'),body:from('body'),
    lessons:[from('lesson'),...split('related')],tags:split('tags'),
    panels:collect('panel',['heading','text']),reactions:collect('reaction',['equation','condition'])}
   if(['cid','compound','formula','inchikey'].some(from))data.molecule={cid:+from('cid')||0,name:from('compound'),formula:from('formula'),inchiKey:from('inchikey')}
   const selectors=$$('#me-reactionRows select,#me-panelRows select',root)
   if(selectors.length)data.stepFrames=selectors.map(x=>Number(x.value))
   input.content=data
  }
  if((input.content||c).molecule&&get('angle0')){
   if(from('angleMode')==='custom')s.orientation=[0,1,2].map(i=>+from('angle'+i))
   else if(src?.style.orientation?.length)s.orientation=[]
  }
  return input
 }

 function message(s,warning=false){get('status').textContent=s;get('status').classList.toggle('warn',warning)}
 let busy=false
 async function compose(save=false){
  if(!root.isConnected||busy)return
  const payload=read(),index=++lastReq
  if(save&&!get('checked').checked){message('请先实际查阅所列依据，并在“本次复核”中确认。',true);get('checked').focus();return}
  if(save){
   clearTimeout(delayed)
   busy=true
   $$('[data-act="meSave"]',root).forEach(el=>el.disabled=true)
  }else{
   payload.reason ||= '预览布局'
   payload.verified ||= '仅预览，尚未完成教师核查。'
  }
  message(save?'正在核对并另存…':'核对画幅、图文和记录…')
  try{
   if(save){
    await api('preflight',payload)
    if(index!==lastReq||!root.isConnected)return
    if(!await reviewSources(payload,record)){message('尚未另存。可继续调整内容或重新查阅。');return}
    if(index!==lastReq||!root.isConnected)return
    message('正在核对科学数据并保存新版本…')
   }
   const result=await api(save?'save':'preview',payload)
   if(save){
    if(lastReq===index)inProgress.delete(key)
    if(!root.isConnected)return
    filter={query:'',all:true,offset:0,lesson:'',family:''}
    if(lastReq!==index){message('已另存 '+result.id+'。之后的更改还没保存，请再核对。');return}
    go('personal',result.id);toast('已另存草稿，旧版保留')
   }else if(root.isConnected&&lastReq===index){
    $('.meViewport',root).innerHTML=`<img alt="当前讲解图预览" src="${result.preview}">`
    message('预览已更新。另存会逐步检查配图，之后仍需核实内容。')
   }
  }catch(e){
   if(root.isConnected&&(lastReq===index||save)){
    message(errorOf(e),true)
    if(save)toast(errorOf(e))
   }
  }finally{
   if(save){busy=false;$$('[data-act="meSave"]',root).forEach(el=>el.disabled=false)}
  }
 }
 function remember(){
  modified=true;lastReq++
  inProgress.set(key,read())
  get('size-value').textContent=from('size')+'%'
  const rotate=$('.meRotate',root)
  if(rotate)rotate.hidden=!c.molecule&&!from('cid')
  clearTimeout(delayed)
  message('编辑中。更改尚未保存，离开浏览器前请另存。')
  if(locked)delayed=setTimeout(()=>compose(),380)
 }
 const form=$('.meForm',root)
 form.onsubmit=e=>e.preventDefault()
 form.oninput=e=>{
  if(e.target===get('checked'))return
  if(e.target===get('angleMode'))get('axis').hidden=from('angleMode')!=='custom'
  if(e.target.closest('.meRows')||['title','summary','scope','body','inchikey','cid','formula','compound','lesson'].includes(e.target.id.slice(3)))get('checked').checked=false
  remember()
 }
 const rotate=$('.meRotate',root)
 if(rotate)rotate.hidden=!c.molecule&&!from('cid')
 const back=()=>clone?go('personal',param):go('personal')
 on({
  meTheme:n=>{['background','ink','accent'].forEach((k,i)=>{get(k).value=colors[+n][i+1]});remember()},
  meSave:()=>compose(true),mePreview:()=>compose(),
  meAdd:type=>{
   if(get(type+'Rows').children.length>=12){toast('请合并相近条目');return}
   const field=addRow(type)
   remember();get('checked').checked=false;field.querySelector('input').focus()
  },meDel:b=>{b.closest('.meRow').remove();remember();get('checked').checked=false},
  meBack:()=>{if(modified)toast('未保存的编辑暂留在本次窗口中');back()},
  meAsk:()=>askKimi(record?.summary||{title:from('title'),base},locked?'style':clone?'full':'new'),
  meDiscard:()=>{
   modal('放弃此次编辑？',`<div class="col gap"><p>只清除此窗口里尚未另存的更改，所有已保存版本均保留。</p><div class="row gapSmall wrap">${btn('close','','继续编辑')+btn('meClear','Trash2','确认放弃','primary')}</div></div>`)
   on({meClear:()=>{inProgress.delete(key);back()}})
  }
 })
 if(old){message('已恢复此窗口内的未保存内容，请检查后另存。');if(locked)compose()}
}
on({personal:()=>{filter={query:'',all:true,family:'',offset:0,lesson:''};go('personal')},
 mineBase:base=>go('personal','new',base)})

