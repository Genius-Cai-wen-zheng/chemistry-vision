'use strict'
const $=s=>document.querySelector(s),by=id=>document.getElementById(id)
const {pages,art,template,entries,ico,titles}=JSON.parse(by('source').textContent)
const host=by('page'),ink=by('ink'),dlg=by('dialog'),panel=by('dialogBody')
const num=n=>String(n).padStart(2,'0')
const btn=(id,title,cls='secondary',icon='')=>`<button class="${cls}" data-action="${id}">${icon?ico[icon]:''}${title}</button>`
const fig=(key,name)=>`<button class="image" aria-label="放大${name}" data-action="image/${key}"><img alt="${name}" src="${art[key]}"></button>`
const text=t=>`<p>${t}</p>`
const row=(view,copy,cls='')=>`<section class="row ${cls}"><div class="view">${view}</div><div class="copy">${copy}</div></section>`
const decision=(value,more='')=>`<p class="answer" hidden id="answer">${value}</p><div class="buttons">${btn('show','看答案','primary')+more}</div>`
const model=(id,flags='')=>`<div class="view" data-model="${id}" data-flags="${flags}"></div>`
const withModel=(id,copy,flags='')=>`<section class="row">${model(id,flags)}<div class="copy">${copy}</div></section>`
const step=(id,n,label,cls='secondary')=>btn('step/'+id+'/'+n,label,cls)
const openLab=(id,label='打开实验室',cls='primary')=>btn('lab/'+id,label,cls,'expand')
let at=1,returnPage=0,focused=null,activeURL='',largeURL='',strokes={},color='#d44a28',writing=false,point=null
const slide=()=>pages[at-1]
const saved={},pairChoice={}
let hiddenInk=false,waiting=false,boxes=[]
function refreshPairs(pairs){
 const btn=host.querySelector('[data-action="pairs"]')
 if(btn){
  btn.textContent=pairs?'隐藏孤电子对':'显示孤电子对'
  btn.setAttribute('aria-pressed',String(pairs))
 }
}
function syncPairs(pairs){
 if(!host.querySelector('[data-action="pairs"]'))return false
 const changed=!!pairChoice[at]!==!!pairs
 pairChoice[at]=!!pairs
 refreshPairs(pairs)
 if(changed)message('model',{options:{pairs}})
 return changed
}
function hideInk(){
 hiddenInk=true
 waiting=false
 repaint()
}
function restoreInk(){
 hiddenInk=false
 if(!saved[at]||!strokes[at]?.length||!host.querySelector('iframe'))return false
 waiting=true
 if(!syncPairs(saved[at].pairs))message('restorePose',{pose:saved[at].pose})
 return true
}
const body=[
 ()=>`<section class="row hero"><div class="copy"><div class="book">选择性必修 2　物质结构与性质</div><h1 id="title">分子的空间结构<br><span class="accent">与极性</span></h1><p>两个极性键，为什么可能互相抵消？</p><div class="buttons">${btn('next','开始讲课','primary','play')}</div></div>${model(6,'theme=dark&spin=1')}</section>`,
 ()=>`<div class="formulaQuiz"><div class="formulae"><div><h3>水</h3><b>H—O—H</b></div><div><h3>二氧化碳</h3><b>O=C=O</b></div></div><p>先画出两个分子的形状，再标出电子云偏移的方向。</p>${decision('结构式交代原子怎样连接。纸上写成一行，不能说明三个原子一定共线。')}</div>`,
 ()=>row(fig('experiment','教材图 2-2-17'),`<h3>左图是四氯化碳，右图是水</h3><p>从管尖竖直向下作参考线，比较两股液流偏离参考线的方向。</p><p class="safe">四氯化碳有毒，本课只观察教材图片。</p>${decision('图中水流明显向橡胶棒偏转，四氯化碳液流未见明显偏转。',btn('goto/11',returnPage===11?'返回四氯化碳':'看四氯化碳'))}`,'experiment'),
 ()=>withModel(2,`<h3>先转动，再测量</h3><p>拖动左侧模型，从侧面看看这四个氢。画面中的角度变了吗？</p><p>打开测量工具，依次点氢、碳、另一个氢。换一组氢再试一次。</p><div class="buttons">${openLab(2,'打开三维测量')}</div>${decision('任取两条 C—H 键，夹角都约为 109.5°。教材写作 109°28′。')}`),
 ()=>withModel(3,`<h3>观察中心原子</h3><p>碳原子与 4 个氢成键，氮原子与 3 个氢成键。还有一个空间取向在哪里？</p>${decision('氮上还有一对孤电子。氨分子呈三角锥形。',btn('pairs','显示孤电子对'))}<p class="fine">青色标记只示意孤电子对的方向。</p>`),
 ()=>withModel(4,`<h3>比较孤电子对数</h3><p>氧上有 2 对，氮上有 1 对。哪一个分子的键角更小？</p>${decision('教材值为水 104.5°、氨 107.3°。可用价电子对之间的排斥定性解释这一趋势。',openLab(4,'并排测量','secondary'))}<p class="fine">按 NIST 参考坐标测量，水约为 104.5°，氨约为 106.7°。</p>`,'pairs=1'),
 ()=>row(fig('pairs','甲烷、氨和水的取向示意'),`<h3>只看原子的位置</h3><p>甲烷呈正四面体形。<br>氨呈三角锥形。<br>水呈角形（折线形）。</p><p class="fine">孤电子对占据空间，描述分子形状时不把它当作顶点。</p><div class="buttons">${step(10,1,'逐步数电子对','primary')}</div>`),
 ()=>withModel(6,`<h3>沿 O—H 键看方向</h3><p>先复位，在模型上画出由 δ⁺ 指向 δ⁻ 的两个箭头，表示电子云的偏移。</p><p class="fine">每个箭头取单位长度。收笔后先隐藏批注，再转动模型。</p>${decision('两个箭头沿角平分线的分量同向，合量不为零。',step(9,1,'看箭头图'))}`),
 ()=>withModel(8,`<h3>从中心碳向两端看</h3><p>O、C、O 三个原子共线。两条 C=O 键的箭头分别指向哪里？</p>${decision('两个箭头等长反向，恰好抵消。',step(9,2,'看箭头图'))}<div class="buttons">${step(9,3,'改变假设模型的键角')}</div>`),
 ()=>`<div class="charge">${fig('charge','教材图 2-2-20')}<div class="chargeLabels"><div><b>水　<span class="accent">极性分子</span></b><p>正、负电荷重心不重合</p></div><div><b>二氧化碳　<span class="accent">非极性分子</span></b><p>正、负电荷重心重合</p></div></div><div class="buttons" style="justify-content:center">${openLab(1,'并排旋转')+step(11,2,'对照电荷重心')}</div></div>`,
 ()=>withModel(5,`<h3>四个氯原子在哪里？</h3><p>在空间中找出四条 C—Cl 键的方向。转动分子，结论会变吗？</p>${decision('四个氯位于正四面体的四个顶点。各键的极性作用相互抵消，CCl₄ 分子没有极性。',btn('goto/3','回看液流实验'))}`),
 ()=>`<div class="board"><div><h3>数取向</h3><p>数出与中心原子相连的原子，再加上中心原子的孤电子对数。</p></div><div><h3>定形状</h3><p>看原子的位置。孤电子对影响键角，但不作为分子形状的顶点。</p></div><div><h3>判极性</h3><p>比较正、负电荷重心。重合时分子没有极性。</p></div><p>H₂O 有极性。CO₂ 和 CCl₄ 中各键的极性作用相互抵消，分子没有极性。</p></div>`
]
function bytes(s){return Uint8Array.from(atob(s),c=>c.charCodeAt(0))}
const common=template.map(bytes)
function embed(id,where,fragment){
 const frame=document.createElement('iframe')
 frame.allowFullscreen=true
 frame.setAttribute('sandbox','allow-scripts')
 frame.title=titles[id]
 const url=URL.createObjectURL(new Blob([common[0],bytes(entries[id]),common[1]],{type:'text/html;charset=utf-8'}))
 frame.src=url+fragment
 where.replaceChildren(frame)
 return url
}
const message=(action,rest={})=>host.querySelector('iframe')?.contentWindow.postMessage({type:'chemistry-vision/v1',action,...rest},'*')
window.addEventListener('message',e=>{
 const el=host.querySelector('iframe')
 if(!el||e.source!==el.contentWindow||e.data?.type!=='chemistry-vision/v1')return
 const {event}=e.data
 if(['expanded','model'].includes(event))el.classList.toggle('open',event==='expanded')
 if(event==='model'){
  if(waiting&&saved[at])message('restorePose',{pose:saved[at].pose})
  else if(writing)message('capturePose')
  else message('modelBounds')
 }
 if(event==='invalidPose'){hideInk();return}
 if(['pose','poseRestored','modelBounds'].includes(event)){
  boxes=e.data.boxes
  if(event==='pose'){saved[at]={pose:e.data.pose,pairs:!!pairChoice[at]};waiting=false}
  if(event==='poseRestored'){
   const target=at
   requestAnimationFrame(()=>{if(target===at&&el.isConnected){waiting=false;repaint()}})
  }
  repaint()
 }
})
function drawSlide(n){
 if(n<1||n>pages.length)return
 if(dlg.open)dlg.close()
 if(writing)pen()
 returnPage=at;at=n
 if(activeURL)URL.revokeObjectURL(activeURL)
 activeURL=''
 const info=slide()
 document.body.classList.toggle('night',n===1||n===pages.length)
 document.title=info.title+' · 互动课件'
 const kicker=`<div class="kicker"><span>物质结构与性质</span><i></i><span>第 2 章　第 2 节</span><small>${info.source}</small></div>`
 host.innerHTML=(n===1?'':kicker+'<h1 id="title">'+info.title+'</h1>')+body[n-1]()
 host.scrollTop=0
 const view=host.querySelector('[data-model]')
 boxes=[];hiddenInk=false;waiting=false
 if(view){
  if(strokes[at]?.length&&saved[at]){waiting=true;pairChoice[at]=saved[at].pairs}
  const flags=view.dataset.flags+(pairChoice[at]?'&pairs=1':'')
  activeURL=embed(+view.dataset.model,view,'#model?'+flags)
  view.insertAdjacentHTML('beforeend','<div class="poseWait" hidden role="status">正在恢复三维视角…</div><button class="inkGate" hidden data-action="hideInk"><span>隐藏批注，继续转动</span></button>')
  refreshPairs(!!pairChoice[at])
 }
 host.classList.remove('pageTurn')
 void host.offsetWidth
 host.classList.add('pageTurn')
 host.onanimationend=()=>host.classList.remove('pageTurn')
 by('line').style.setProperty('--at',100*n/pages.length+'%')
 $('[data-action="prev"]').disabled=n===1
 by('counter').textContent=num(n)+' / '+pages.length
 by('next').textContent=n===pages.length?'回到首页':'下一页'
 $('nav [data-action=next]').ariaLabel=by('next').textContent
 by('live').textContent=info.title
 repaint()
 try{history.replaceState(null,'','#p'+n)}catch{}
}
function openPanel(title,html='',wide=false){
 focused=document.activeElement
 by('dialogTitle').textContent=title
 dlg.classList.toggle('wide',wide)
 panel.innerHTML=html
 dlg.showModal();panel.scrollTop=0
 message('modelControl',{command:'pause'})
}
dlg.addEventListener('close',()=>{
 panel.replaceChildren()
 if(largeURL)URL.revokeObjectURL(largeURL)
 largeURL=''
 if(focused?.isConnected)focused.focus({preventScroll:true})
})
function action(k,el){
 const [name,arg,step]=k.split('/')
 if(name==='index'){
  const choices=pages.map((v,i)=>`<li><button class="${at===i+1?'active':''}" data-action="goto/${i+1}"><b>${num(i+1)}</b>${v.title}</button></li>`).join('')
  openPanel('选择课件页','<ol>'+choices+'</ol>');panel.querySelector('.active')?.scrollIntoView({block:'center'})
 }
 if(name==='notes'){
  const x=slide()
  openPanel('教师讲稿　'+num(at),`<div class="dialogMeta">鲁科版选择性必修 2　${x.source}</div>${x.cues.map(text).join('')}${x.molecules.length?'<div class="dialogMeta">三维坐标依据 NIST CCCBDB，可在模型的教学参考中核对。</div>':''}`)
 }
 if(name==='lab'||name==='step'){
  openPanel(titles[+arg])
  dlg.classList.add('wide')
  largeURL=embed(+arg,panel,step?'#step='+step:'')
 }
 if(name==='image')openPanel('观察教材与图解',`<img alt="当前页图像" src="${art[arg]}">`,true)
 if(name==='show'){
  by('answer').hidden=!by('answer').hidden
  el.textContent=by('answer').hidden?'看答案':'收起答案'
  el.setAttribute('aria-expanded',String(!by('answer').hidden))
 }
 if(name==='pairs'){
  if(waiting)return
  const pairs=el.getAttribute('aria-pressed')!=='true'
  if(strokes[at]?.length)hideInk()
  syncPairs(pairs)
 }
 if(name==='goto')drawSlide(+arg)
 if(name==='prev'&&at>1)drawSlide(at-1)
 if(name==='next')drawSlide(at===pages.length?1:at+1)
 if(name==='close')dlg.close()
 if(name==='hideInk')hideInk()
 if(name==='pen')pen()
 if(name==='undo'){strokes[at]?.pop();repaint()}
 if(name==='clear'){strokes[at]=[];repaint()}
 if(name==='full'){
  if(document.fullscreenElement)document.exitFullscreen()
  else document.documentElement.requestFullscreen().catch(()=>openPanel('全屏演示','<p>可按 F11 全屏，或用浏览器菜单切换全屏。</p>'))
 }
}
function pen(){
 writing=!writing
 by('tools').hidden=!writing
 $('nav [data-action=pen]').setAttribute('aria-pressed',writing)
 $('nav [data-action=pen] span').textContent=writing?'收笔':'批注'
 if(writing&&!restoreInk()&&host.querySelector('iframe')){waiting=true;message('capturePose')}
 if(!writing)point=null
 repaint()
}
// Coordinates on the molecule panel use the camera's uniform projected scale.
function centers(){
 const frame=host.querySelector('iframe')
 if(!frame||!boxes?.length)return []
 const a=frame.getBoundingClientRect(),b=ink.getBoundingClientRect()
 return boxes.map(v=>[a.x-b.x+v.x+v.width/2,a.y-b.y+v.y+v.height/2,Math.max(1,Math.min(v.width,v.height)),v.width,v.height])
}
function repaint(){
 const ss=strokes[at]||[]
 const el=host.querySelector('iframe'),frozen=!!(ss.length&&!hiddenInk)
 if(el){
  el.inert=waiting||writing||frozen
  host.querySelector('.poseWait').hidden=!(waiting&&frozen)
  host.querySelector('.inkGate').hidden=writing||waiting||!frozen
 }
 $('nav [data-action=pen] span').textContent=writing?'收笔':hiddenInk&&ss.length?'恢复批注':'批注'
 ink.hidden=waiting||(!writing&&!frozen)
 if(ink.hidden)return
 ink.style.pointerEvents=writing?'auto':'none'
 const {width:w,height:h}=ink.getBoundingClientRect(),r=Math.min(devicePixelRatio,2)
 if(!w||!h)return
 ink.width=Math.round(w*r);ink.height=Math.round(h*r)
 const ctx=ink.getContext('2d')
 ctx.scale(r,r);ctx.lineJoin=ctx.lineCap='round'
 const anchors=centers()
 for(const stroke of ss){
  if(!stroke.length)continue
  const id=stroke[0][2],anchor=anchors[id]
  if(id>=0&&!anchor)continue
  const [cx,cy,r]=anchor||[0,0,null]
  ctx.beginPath()
  stroke.forEach(([x,y],i)=>ctx[i?'lineTo':'moveTo'](cx+x*(r||w),cy+y*(r||h)))
  if(stroke.length===1)ctx.lineTo(cx+stroke[0][0]*(r||w)+.1,cy+stroke[0][1]*(r||h))
  const dark=document.body.classList.contains('night'),thickness=Math.max(3,w*.00265)
  ctx.strokeStyle=dark?'#142936':'#fff'
  ctx.lineWidth=thickness*1.75;ctx.stroke()
  ctx.strokeStyle=dark?'#ffb354':color
  ctx.lineWidth=thickness;ctx.stroke()
 }
}
function line(e){
 if(!point||e.pointerId!==point.id)return
 const {left,top,width,height}=ink.getBoundingClientRect()
 const x=e.clientX-left,y=e.clientY-top
 const anchors=centers()
 if(point.index===undefined)point.index=anchors.findIndex(([a,b,r,w,h])=>Math.abs(x-a)<=w/2&&Math.abs(y-b)<=h/2)
 const [cx,cy,r]=anchors[point.index]||[0,0,null]
 point.nodes.push([(x-cx)/(r||width),(y-cy)/(r||height),point.index])
 repaint()
}
ink.onpointerdown=e=>{
 if(!writing||point||e.button>0)return
 ink.setPointerCapture(e.pointerId)
 point={id:e.pointerId,nodes:[]};(strokes[at]??=[]).push(point.nodes)
 line(e)
}
ink.onpointermove=line
ink.onpointerup=ink.onpointercancel=ink.onlostpointercapture=e=>{if(point?.id===e.pointerId)point=null}
// Some touch hosts omit the compatibility click just after a pen stroke.
// Commit toolbar taps on release, never when a drag leaves the target.
// Keep native clicks for keyboard, mouse, assistive and pen input.
const touchButtons='nav button[data-action],button.inkGate'
let pendingTap=null,lastTap=null
function abortTap(e){
 if(pendingTap?.id===e.pointerId)pendingTap=null
}
document.addEventListener('pointerdown',e=>{
 pendingTap=null
 if(e.pointerType!=='touch'){lastTap=null;return}
 const el=e.target.closest(touchButtons)
 if(el&&e.isPrimary&&e.button===0&&!el.disabled)pendingTap={el,id:e.pointerId}
})
document.addEventListener('pointermove',e=>{
 if(pendingTap?.id===e.pointerId&&!pendingTap.el.contains(document.elementFromPoint(e.clientX,e.clientY)))pendingTap=null
})
document.addEventListener('pointercancel',abortTap)
document.addEventListener('lostpointercapture',abortTap)
document.addEventListener('pointerup',e=>{
 if(e.pointerType!=='touch')return
 const tap=pendingTap
 abortTap(e)
 if(tap?.id!==e.pointerId||tap.el.disabled||!tap.el.contains(document.elementFromPoint(e.clientX,e.clientY)))return
 lastTap={el:tap.el,at:performance.now(),x:e.clientX,y:e.clientY}
 action(tap.el.dataset.action,tap.el)
})
document.addEventListener('click',e=>{
 const el=e.target.closest('button[data-action]')
 const duplicate=lastTap&&performance.now()-lastTap.at<1100&&
   (lastTap.el===el||Math.hypot(lastTap.x-e.clientX,lastTap.y-e.clientY)<5)
 if(e.detail>0&&(e.pointerType==='touch'&&el?.matches(touchButtons)||duplicate)){
  e.preventDefault();return
 }
 if(el&&!el.disabled)action(el.dataset.action,el)
})
document.addEventListener('keydown',e=>{
 if(e.altKey||e.ctrlKey||e.metaKey)return
 if(dlg.open)return
 if(e.key==='Escape'&&writing){pen();return}
 if(['PageDown','ArrowRight','PageUp','ArrowLeft','Home','End'].includes(e.key)){
  e.preventDefault()
  if(e.key==='Home')drawSlide(1)
  else if(e.key==='End')drawSlide(pages.length)
  else action(['PageUp','ArrowLeft'].includes(e.key)?'prev':'next')
 }
})
document.addEventListener('fullscreenchange',()=>by('full').textContent=document.fullscreenElement?'退出全屏':'全屏')
window.addEventListener('blur',()=>{point=null;pendingTap=null;lastTap=null})
window.addEventListener('resize',()=>{
 repaint()
 message('modelBounds')
})
host.addEventListener('scroll',repaint,{passive:true})
const first=Number(location.hash.match(/^#p(\d+)$/)?.[1]||1)
drawSlide(first>0&&first<=pages.length?first:1)
