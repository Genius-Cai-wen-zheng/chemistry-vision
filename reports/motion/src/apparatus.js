import {$,$$,btn,ic,on,seg,ref,range,clamp,modal} from './core'
import {explanation,slider} from './demos'
const text=(x,y,t,c='#25475f',size=20)=>`<text x="${x}" y="${y}" text-anchor="middle" font-weight="550" font-size="${size}" fill="${c}">${t}</text>`
const glow=(k,c)=>`<radialGradient id="${k}" cx=".28" cy=".2" r=".9"><stop stop-color="white"/><stop offset=".41" stop-color="${c}"/><stop offset="1" stop-color="${c}" stop-opacity=".66"/></radialGradient>`
const token=(x,y,c,t,r=21)=>`<g transform="translate(${x} ${y})"><circle r="${r}" fill="url(#${c})" stroke="#637788" stroke-width="1.2"/>${text(0,6,t,'#143346',r*.77)}</g>`
export function cell({title,stage,foot,side,setTick,part}){
 let elec=part==='electrolysis',closed=true,bridge=true,playing=false,progress=0,t=0,show=true
 const color='#087e72',orange='#b05b25'
 const operating=()=>closed&&(bridge||elec)&&playing&&progress<1
 function controls(){
  $('main').dataset.visual=elec?'demos/cell/electrolysis':'demos/cell'
  title.innerHTML=seg([['battery','铜锌原电池'],['electrolysis','熔融 NaCl 电解']],elec?'electrolysis':'battery','cellTab')+'<small class="microNote">微观示意 · 迁移方向</small>'+btn('cellExplain','Info','模型说明','ghost')
  side.innerHTML=`<h2>控制电路</h2><div class="row gapSmall wrap">${btn('switchCell','Unlink',closed?'断开电路':'接通电路','flex')}${elec?'':btn('bridge','Magnet',bridge?'移除盐桥':'放回盐桥','flex')}</div>
  ${btn('cellVis',show?'EyeOff':'Eye',show?'隐藏迁移方向':'显示迁移方向','full')}<div class="halfEq"><b>阳极 · 氧化</b><p>${elec?'2Cl⁻ → Cl₂↑ + 2e⁻':'Zn → Zn²⁺ + 2e⁻'}</p><b>阴极 · 还原</b><p>${elec?'2Na⁺ + 2e⁻ → 2Na':'Cu²⁺ + 2e⁻ → Cu'}</p></div>
  ${explanation(elec?'电源正极连接阳极，负极连接阴极。熔盐中只有离子迁移，电子在外电路传递。这里没有水参与。':'电子从锌极沿导线流向铜极。盐桥中的阴离子移向锌半电池，阳离子移向铜半电池。移除盐桥后观察变化。',2,elec?24:14,!elec?btn('go:board:1','NotebookPen','板书'):ref(2,25))}`
  foot.innerHTML=btn('cellPlay',playing?'Pause':'Play',playing?'暂停':progress>=1?'重播':'播放','primary')+btn('cellReset','RotateCcw','复原')+range('cellProgress',Math.round(progress*1000),0,1000,1,'反应进度回放')+'<b class="statusCell"></b>'
  $('#cellProgress').disabled=!closed||(!elec&&!bridge)
  $('#cellProgress').oninput=e=>{
   progress=Number(e.target.value)/1000;t=14*progress;playing=false
   $('[data-act=cellPlay]').innerHTML=ic('Play')+(progress>=1?' 重播':' 播放')
   $('.statusCell').textContent=progress>=1?'本段演示结束':'已暂停'
   draw()
  }
  $('.statusCell').textContent=!closed?'外电路断开，持续电流为零':!bridge&&!elec?'盐桥移除，持续电流为零':progress>=1?'本段演示结束':playing?'闭合回路 · 有电流':'已暂停'
  $('[data-act=cellPlay]').disabled=!closed||(!bridge&&!elec)
 }
 function setup(){
  controls()
  let wire1='M175 152 V52 H320',wire2='M445 52 H605 V152',join=closed?'M320 52 H350':'M320 52 L350 27'
  let bath=elec?`<path d="M65 206V388H715V206" fill="#f9e7bd" stroke="#8b9dab" stroke-width="4"/><path d="M390 170V336" stroke="#b39879" stroke-width="9" stroke-dasharray="6 4"/>${text(390,371,'熔融 NaCl（隔离产物）','#926d2b',18)}`:
  [0,390].map((off,i)=>`<g transform="translate(${off},0)"><path d="M42 175V388H348V175" fill="none" stroke="#87a4b7" stroke-width="4"/><rect x="44" y="212" width="302" height="174" id="bath${i}" fill="${i?'#7ec4f4':'#def2f9'}"/>${text(195,368,i?'CuSO₄ 溶液':'ZnSO₄ 溶液')}</g>`).join('')
  let salt=!elec&&bridge?`<path d="M291 278V177 Q291 147 321 147H459Q489 147 489 177V278" stroke="#90abae" stroke-width="39" fill="none"/><path d="M291 278V177 Q291 147 321 147H459Q489 147 489 177V278" stroke="#e2f4e9" stroke-width="34" fill="none"/>${text(390,154,'KCl 盐桥','#296456',17)}`:''
  stage.innerHTML=`<svg class="device" viewBox="0 0 780 454"><defs>${glow('zn','#9ab3cc')+glow('cu','#65bdff')+glow('k','#c1a5fa')+glow('cl','#82e097')}
   <linearGradient id="electrode"><stop stop-color="${elec?'#494951':'#879fae'}"/><stop offset=".38" stop-color="${elec?'#757885':'#c0d6e0'}"/><stop offset="1" stop-color="${elec?'#3e3f43':'#73899b'}"/></linearGradient>
   <linearGradient id="copper"><stop stop-color="#9f542c"/><stop offset=".46" stop-color="#eda070"/><stop offset="1" stop-color="#b46744"/></linearGradient></defs>
   <g fill="none" stroke="#586d7d" stroke-width="5" stroke-linecap="round"><path id="wire1" d="${wire1}"/><path d="${join}"/><path d="M350 52H445"/><path id="wire2" d="${wire2}"/></g>
   ${elec?`<rect x="350" y="29" width="95" height="46" rx="8" fill="#24485e"/>${text(398,59,'+  DC  −','#fff')}`:`<circle cx="395" cy="52" r="27" fill="white" stroke="#8ba9ba" stroke-width="3"/>${text(395,59,'A')}`}
   ${bath}${salt}
   <rect id="an" x="151" y="127" width="48" height="185" rx="3" fill="url(#electrode)"/>
   <rect id="ca" x="581" y="127" width="48" height="185" rx="3" fill="${elec?'url(#electrode)':'url(#copper)'}"/>
   ${text(105,111,elec?'石墨（+）':'Zn（−）',orange)}${text(675,111,elec?'铁（−）':'Cu（+）',color)}
   ${text(183,429,'阳极 · 氧化',orange,22)}${text(600,429,'阴极 · 还原',color,22)}
   <g id="products"></g><g id="flow"></g>
   </svg><div id="progressC"></div>`
  draw()
 }
 function draw(){
  const r=operating(),s=r?'#047c72':'#82929b',f=t%1
  let particles=''
  if(show&&r){
   for(let id of ['wire1','wire2']){
    let p=$('#'+id)
    for(let i=0;i<3;i++){
     let a=p.getPointAtLength(p.getTotalLength()*((t*.57+i/3)%1))
     particles+='<circle fill="#08796f" stroke="white" stroke-width="1.5" r="6.8" cx="'+a.x+'" cy="'+a.y+'"/>'
    }
   }
  }
  if(show&&closed&&(bridge||elec)){
   particles+=text(244,34,'e⁻ →',s,21)+text(527,34,'e⁻ →',s,21)
   if(elec){
    particles+=token(326-70*f,272,'cl','Cl⁻')+token(454+70*f,272,'k','Na⁺')+text(300,308,'←',s,27)+text(480,308,'→',s,27)
   }else{
    particles+=token(291,190+80*f,'cl','Cl⁻',17)+token(489,190+80*f,'k','K⁺',17)+text(257,217,'↓',s,23)+text(523,217,'↓',s,23)+token(134-53*f,277,'zn','Zn²⁺',23)+token(710-49*f,277,'cu','Cu²⁺',23)
   }
  }
  $('#flow').innerHTML=particles
  if(elec){
   $('#products').innerHTML=progress<=0?'':text(97,195,'Cl₂ ↑',orange)+text(674,195,'Na',color)+[0,1,2].map(i=>`<circle cx="${123+i*7}" cy="${280-75*((i/3+t)%1)}" r="5" fill="#bcc573" stroke="#869b4c"/>`).join('')+'<circle cx="647" cy="221" r="'+(6+12*progress)+'" fill="#afb5bd" stroke="#7c8b96"/>'
  }else{
   for(let [k,dx] of [['an',-1],['ca',1]]){
    let span=progress*8*dx
    $('#'+k).setAttribute('width',48+span*2);$('#'+k).setAttribute('x',(k==='an'?151:581)-span)
   }
   $('#bath1').setAttribute('fill-opacity',1-.64*progress)
  }
  $('#cellProgress').value=Math.round(progress*1000)
  $('#cellProgress').setAttribute('aria-valuetext','演示进度 '+(progress*100).toFixed(1)+'%')
  let n=progress*.02
  const mol=v=>(v>0&&v<.000005?'＜0.00001':v.toFixed(5))+' mol'
  $('#progressC').innerHTML=`<div class="cellData">${[["转移电子",mol(2*n)],elec?['生成 Cl₂',mol(n)]:['锌极减轻',(65.38*n+1e-12).toFixed(3)+' g'],elec?['生成 Na',mol(2*n)]:['铜极增重',(63.55*n+1e-12).toFixed(3)+' g']].map(([k,v])=>'<span>'+k+'　<b>'+v+'</b></span>').join('')}</div>`
 }
 function reset(){playing=false;progress=0;t=0;bridge=true;closed=true;show=true;setup()}
 on({cellTab:k=>{elec=k==='electrolysis';reset()},cellVis:()=>{show=!show;setup()},switchCell:()=>{closed=!closed;if(!closed)playing=false;setup()},bridge:()=>{bridge=!bridge;if(!bridge)playing=false;setup()},cellReset:reset,cellPlay:()=>{if(progress>=1)progress=t=0;playing=!playing;controls();draw()},cellExplain:()=>modal('电路与物质变化',`<div class="prose"><p>按每转移 2 mol 电子计，原电池消耗 1 mol 锌并析出 1 mol 铜。熔盐电解生成 2 mol 钠与 1 mol 氯气。以电流效率 100% 为例，假定反应物足量，锌、铜的摩尔质量分别取 65.38、63.55 g/mol。</p><p>粒子符号循环标记迁移方向，未按真实数目、时间和尺度绘制。回路断开时忽略瞬态电流。盐桥采用 KCl 举例。图中装置为原理示意，不是实验操作方案。</p>${ref(2,14)} ${ref(2,24)}</div>`)})
 setTick(dt=>{if(operating()){progress=Math.min(1,progress+dt/20);t=14*progress;if(progress>=1){playing=false;controls()}draw()}})
 setup()
}
// Each token denotes an equal amount of ions. Every ion remains on screen.
// Alternate sites in the solid are lattice sites, not discrete AgCl molecules.
export function precip({title,stage,foot,side,setTick}){
 let left=4,right=4,t=0,playing=false,hide=false
 const names=['Ag⁺','NO₃⁻','Na⁺','Cl⁻'],ks=['silver','nitrate','sodium','chloride']
 title.innerHTML='<h2>AgNO₃ 与 NaCl 溶液混合</h2><small class="microNote">微观示意 · 粒子计数</small>'+btn('precipHelp','Info','模型说明','ghost')
 side.innerHTML=`<h2>混合比例</h2>${slider('ag','硝酸银',4,1,5,1,'份')}${slider('cl','氯化钠',4,1,5,1,'份')}
 <div class="ionTally"></div><div class="hideIons"></div>
 ${explanation('先比较 Ag⁺ 与 Cl⁻ 的份数。沉淀中二者比例为 1∶1，过量的离子和旁观离子仍在水中。',0,58,btn('go:board:6','NotebookPen','板书'))}`
 stage.innerHTML=`<svg viewBox="0 0 790 405" class="device"><defs>${['#bec6d1','#8bd4fb','#c7abff','#95e491'].map((c,i)=>glow(ks[i],c)).join('')}</defs><rect x="45" y="60" width="700" height="318" rx="18" fill="#e8f6fe"/><path d="M45 40V360 Q45 378 63 378H727Q745 378 745 360V40" fill="none" stroke="#7fa4bc" stroke-width="4"/><g id="mixLabels"></g><g id="particlesI"></g></svg><div class="mixEq"></div>`
 function bar(){
  foot.innerHTML=btn('mixPlay',playing?'Pause':'Play',playing?'暂停':t>=1?'重播':'开始混合','primary')+btn('mixReset','RotateCcw','复原')+range('mixProgress',Math.round(t*100),0,100,1,'过程回放')
  $('.hideIons').innerHTML=btn('mixHide',hide?'Eye':'EyeOff',hide?'显示旁观离子':'淡化旁观离子','full')
  $('#mixProgress').oninput=e=>{t=+e.target.value/100;playing=false;draw();$('[data-act=mixPlay]').innerHTML=ic('Play')+' 继续'}
 }
 function draw(){
  let amount=Math.min(left,right),settled=0,out='',tokens=[]
  let ease=x=>(1-Math.cos(Math.PI*clamp(x,0,1)))/2
  const step=ease(t/.48)
  // Keep the original order of surplus ions on each side. Alternate columns
  // turn on opposite semicircles, then close up after the labels have passed.
  // These are paths for legible bookkeeping, not molecular dynamics.
  const turn=Math.PI*ease((t-.48)/0.34)
  const spacing=80-(80-49)*ease((t-0.68)/0.315)
  $('#mixLabels').innerHTML=t===0?text(215,36,'AgNO₃ 溶液')+text(570,36,'NaCl 溶液')+'<line x1="395" y1="50" x2="395" y2="378" stroke="#8cb5c9" stroke-width="4"/>':text(395,36,t<.48?'溶液混合 · 示意':t===1?'沉淀形成 · 上层仍含可溶离子':'Ag⁺ 与 Cl⁻ 进入晶格')
  for(let k=0;k<4;k++){
   const n=k<2?left:right
   for(let j=0;j<n;j++){
    const reactive=k===0||k===3,rank=k===0?j-(left-amount):j
    let x=99+355*(k>=2)+57*j,y=[205,110,110,267][k]
    if(reactive&&rank>=0&&rank<amount){
     const sign=k===0?-1:1
     const z=ease((t-.48-.015*rank)/.46)
     const radius=31-6.5*z,angle=rank%2?turn:0
     const tx=395+(rank-(amount-1)/2)*spacing+sign*radius*Math.sin(angle)
     const ty=236+79.5*z+sign*radius*Math.cos(angle)
     x+=(tx-x)*step;y+=(ty-y)*step
     if(k===0&&z>=.99999)settled++
    }else{
     const tx=[96+54*j,110+59*j,445+59*j,694-54*(right-1-j)][k]
     x+=(tx-x)*step;y+=((reactive?180:101)-y)*step
    }
    tokens.push({x,y,k,reactive})
   }
  }
  for(const {x,y,k,reactive} of tokens)out+='<g opacity="'+(hide&&!reactive?.16:1)+'">'+token(x,y,ks[k],names[k],22)+'</g>'
  $('#particlesI').innerHTML=out
  $('.ionTally').innerHTML='<h3>溶液中剩余份数</h3><div>'+[left-settled,left,right,right-settled].map((v,i)=>'<span>'+names[i]+'　<b>'+v+'</b></span>').join('')+'</div><b>AgCl 固体　'+settled+' 份</b>'
  $('.mixEq').innerHTML='<b>Ag⁺ + Cl⁻ → AgCl↓</b><small>白色沉淀　·　每个符号代表等物质的量</small>'
  $('#mixProgress').value=t*100
 }
 function reset(){playing=false;t=0;bar();draw()}
 for(let id of ['ag','cl'])$('#'+id).oninput=e=>{left=+$('#ag').value;right=+$('#cl').value;$('#'+id+'V').textContent=e.target.value+' 份';reset()}
 on({mixPlay:()=>{if(t>=1)t=0;playing=!playing;bar();draw()},mixReset:()=>{hide=false;reset()},mixHide:()=>{hide=!hide;bar();draw()},precipHelp:()=>modal('离子计数的边界','<div class="prose"><p>假定混合后离子积远大于 AgCl 的溶度积，忽略微量残余、络合和光分解。按化学计量近似计数，显示 0 份并不代表真实浓度严格为零。</p><p>符号位置用于说明离子重新分布。底部交错排列代表晶格局部，未画水和溶剂化层。移动路径与时间为分步讲解设计，不表示真实的扩散、成核或沉降轨迹。</p>'+ref(2,120)+'</div>')})
 setTick(dt=>{if(!playing)return;t=Math.min(1,t+dt/7);if(t>=1){playing=false;bar()}draw()});reset()
}
