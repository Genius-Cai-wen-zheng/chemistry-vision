import {$,$$,ic,btn,on,seg,ref,range,clamp,go,modal,toast,sub,findLesson,scenePaused} from './core'
import {equilibrium,composition,kp,titration} from './science'
import {motion} from './motion'
import {organic} from './organic'
import {cell,precip} from './apparatus'
import './demos.css'
const units=[
 ['balance','合成氨平衡','ChartSpline',ammonia],
 ['motion','分子碰撞','Atom',motion],
 ['ph','酸碱滴定','FlaskConical',ph],
 ['cell','电化学','Magnet',cell],
 ['ions','离子沉淀','Beaker',precip],
 ['organic','有机转化','Workflow',organic]]
export function demos(id,part){
 const unit=units.find(m=>m[0]===id)||units[0]
 $('main').dataset.visual='demos/'+unit[0]
 $('main').innerHTML=`<div class="row between wrap gap demoHead"><h1>动态演示</h1>${seg(units.map(([v,t,i])=>[v,t,i]),unit[0],'demoNav')}${btn('go:explore','LayoutGrid','教材探究','primary')}</div>
 <section class="split dGrid"><div class="panel demoDisplay col"><div class="dTitle row between gap wrap"></div><div class="stageD flex"></div><div class="dFoot row gap wrap"></div></div><aside class="panel controlD scroll col"></aside></section>`
 const title=$('.dTitle'),stage=$('.stageD'),foot=$('.dFoot'),side=$('.controlD')
 let frame,last=0,tick=null
 function anim(now){if(tick&&!scenePaused())tick(Math.min(.08,(now-(last||now))/1000));last=now;frame=requestAnimationFrame(anim)}
 on({demoNav:k=>go('demos',k)})
 const setTick=f=>{tick=f}
 const extraCleanup=unit[3]({title,stage,foot,side,setTick,part})
 if(tick)frame=requestAnimationFrame(anim)
 return ()=>{cancelAnimationFrame(frame);extraCleanup?.()}
}
export const explanation=(text,b,p,extra='')=>`<div class="notebox"><h3>${ic('Lightbulb')}观察要点</h3><p>${text}</p></div><div class="row wrap gapSmall">${ref(b,p)}${extra}</div>`
export const slider=(id,label,val,min,max,step=1,unit='')=>`<label class="dSlider"><div class="row between"><b>${label}</b><output for="${id}" id="${id}V">${val} ${unit}</output></div>${range(id,val,min,max,step,label)}</label>`
const line=(x,y,x2,y2,c='#cbd7e0',extra='')=>`<line x1="${x}" x2="${x2}" y1="${y}" y2="${y2}" stroke="${c}" ${extra}/>`
const txt=(x,y,t,c='#4e667b',size=17,anchor='middle')=>`<text x="${x}" y="${y}" fill="${c}" font-size="${size}" text-anchor="${anchor}">${t}</text>`
const curve=(pts,col,extra='')=>`<polyline points="${pts.map(a=>a.join(',')).join(' ')}" fill="none" stroke="${col}" stroke-width="3.6" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`
const dot=(x,y,c)=>`<circle cx="${x}" cy="${y}" r="6.7" fill="${c}" stroke="white" stroke-width="2.5"/>`
function axes({x,y,w,h,n,m,maxX,maxY,xt='',yt='',dig=0}){
 let el=''
 for(let i=0;i<=m;i++){let py=y+h*(1-i/m);el+=line(x,py,x+w,py,'#dce4ec')+txt(x-12,py+6,(maxY*i/m).toFixed(dig),'#62768a',17,'end')}
 for(let i=0;i<=n;i++){let px=x+w*i/n;el+=line(px,y+h,px,y+h+6,'#8fabb8')+txt(px,y+h+25,(maxX*i/n).toFixed(0))}
 return el+line(x,y,x,y+h,'#8fabb8')+line(x,y+h,x+w,y+h,'#8fabb8')+txt(x-8,y-17,yt,'#3d5368',18,'start')+txt(x+w/2,y+h+54,xt)
}
const teal='#087d72',rust='#d37828',blue='#3564bd'
function ammonia({title,stage,foot,side,setTick}){
 let T=700,P=10,H=3,removed=0,cat=false,playing=false,time=0,initial=0,goal=0,base=0,dir='正向',state
 title.innerHTML=`<h2>N₂(g) + 3H₂(g) ⇌ 2NH₃(g)</h2>${btn('eqNote','Info','模型说明','ghost')}`
 side.innerHTML=`<h2>改变反应条件</h2>${slider('kt','温度',T,500,900,10,'K')}${slider('kp','总压强',P,1,30,1,'bar')}${slider('kh','初始 H₂',H,1,6,.25,'mol')}<small>初始 N₂ 为 1 mol，NH₃ 为 0 mol。拖动滑条会重置为新的一批原料。</small>
 <div id="catBtn"></div>${btn('removeA','ArrowDownToLine','平衡后移走一半氨','full')}
 ${explanation('定温、定压下对比两条曲线。催化剂改变达到平衡的快慢，不改变平衡组成。降温或增压有利于生成氨。',2,84,btn('go:board:4','NotebookPen','板书'))}`
 stage.innerHTML=`<div class="readouts"></div><div class="chartKey row center wrap gap"><span style="color:${teal}">●　未加催化剂</span><span style="color:${rust}">●　加入催化剂</span><span class="muted">┄　平衡值</span></div><svg class="dChart" viewBox="0 0 780 360"></svg><div class="amounts"></div>`
 foot.innerHTML=`<div id="playEq"></div>${btn('eqReset','RotateCcw','复原')}${btn('eqEnd','ArrowRight','到平衡')}${range('eqProgress',0,0,1000,1,'合成氨演示进度')}<span class="caption" id="eqState"></span>`
 $('#eqProgress').oninput=e=>{time=Number(e.target.value)/100;playing=false;updateBtns();show()}
 function value(t,catalyst){let factor=catalyst?5:1;return t>=10?goal:goal+(initial-goal)*Math.exp(-t*factor*.82)}
 function updateBtns(){
  $('#catBtn').innerHTML=btn('catEq','Sparkles',cat?'已加入催化剂':'加入催化剂','full '+(cat?'chosen':''))
  $('#playEq').innerHTML=btn('eqPlay',playing?'Pause':'Play',playing?'暂停':time>=10?'重播':'播放','primary')
  $('[data-act=removeA]').disabled=time<10||composition(goal,H,removed).a<.0005||removed>0
 }
 function ymax(){let v=100*composition(goal,H,removed).frac;return v<.1?.1:v<.5?.5:v<1?1:v<5?5:v<10?10:Math.ceil(v/10)*10}
 function graph(){
  let mx=ymax()
  const X=t=>66+t*67,Y=x=>277-composition(x,H,removed).frac*100/mx*230
  const lineFor=c=>curve(Array.from({length:251},(_,i)=>[X(i/25),Y(value(i/25,c))]),c?rust:teal,c?'':'')
  $('.dChart').innerHTML=axes({x:66,y:47,w:670,h:230,n:5,m:5,maxX:10,maxY:mx,dig:mx<.5?2:mx<5?1:0,yt:'NH₃ 物质的量分数 / %',xt:'演示进度（相对时间）'})+line(X(0),Y(goal),X(10),Y(goal),'#738292','stroke-dasharray="5 6" stroke-width="2"')+lineFor(false)+lineFor(true)+'<g id="eqdots"></g>'
 }
 function show(){
  $('#eqProgress').value=Math.round(time*100)
  $('#eqProgress').setAttribute('aria-valuetext','演示进度 '+(time*10).toFixed(1)+'%')
  const x=value(time,cat),co=composition(x,H,removed)
  $('#eqdots').innerHTML=[false,true].map(c=>dot(66+time*67,277-coord(value(time,c)),c?rust:teal)).join('')
  function coord(x){return composition(x,H,removed).frac*100/ymax()*230}
  $('.readouts').innerHTML=[['当前氨占比',(co.frac*100).toFixed(2)+'%'],['平衡氨占比',(composition(goal,H,removed).frac*100).toFixed(2)+'%'],['平衡时氮气转化率',(goal*100).toFixed(2)+'%']].map(([name,v])=>'<div><small>'+name+'</small><b>'+v+'</b></div>').join('')
  $('.amounts').innerHTML=[['N₂',co.n,blue],['H₂',co.h,'#7396bc'],['NH₃',co.a,teal]].map(([f,v,c])=>`<div><b>${f}</b><div><span style="width:${100*v/co.total}%;background:${c}"></span></div><small>${v.toFixed(3)} mol</small></div>`).join('')
  $('#eqState').textContent=(removed?'已移出 '+removed.toFixed(3)+' mol NH₃　':'')+(cat?'有催化剂':'无催化剂')+' · '+(time>=10?'动态平衡':playing?'进行中':'已暂停')
 }
 function reset(keep=false){
  time=0;playing=false;if(!keep){removed=0;initial=0}
  goal=equilibrium(T,P,H,removed);updateBtns();graph();show()
 }
 function finish(){playing=false;time=10;updateBtns();show()}
 on({eqPlay:()=>{if(time>=10)time=0;playing=!playing;updateBtns();show()},eqEnd:finish,eqReset:()=>{T=700;P=10;H=3;cat=false;for(let [id,v,u] of [['kt',T,'K'],['kp',P,'bar'],['kh',H,'mol']]){$('#'+id).value=v;$('#'+id+'V').textContent=v+' '+u}reset()},catEq:()=>{cat=!cat;time=0;playing=true;updateBtns();show()},removeA:()=>{if(time<10||removed>0)return;removed=goal;initial=goal;reset(true);playing=true;updateBtns()},
 eqNote:()=>modal('合成氨平衡的计算范围',`<div class="prose"><p>各批次恒温、恒压，视作理想气体。按 1 bar 标准态，K = exp(−ΔG°/RT)。以反应进度 ξ 求解平衡条件 Q = K，计算值仅供比较趋势。当前无量纲 K 约 ${kp(T).toExponential(4)}。</p><p>从 1 mol 氮气开始，每反应 ξ mol 氮气，同时消耗 3ξ mol 氢气并生成 2ξ mol 氨。移去产物后维持相同温度和总压强，再求新平衡。</p><p>时间曲线是对同一平衡值的指数趋近示意，演示终点按极限显示。催化剂切换会从本轮起点重播。演示速率倍率为示意，不能用于估算实际反应时间或工业产量。</p><p>热化学参数取自 NIST Chemistry WebBook 的 Shomate 方程（Chase, 1998）。</p>${['氨','氮气','氢气'].map((n,i)=>'<a target="_blank" rel="noopener" href="https://webbook.nist.gov/cgi/cbook.cgi?ID=C'+['7664417','7727379','1333740'][i]+'&amp;Units=SI&amp;Mask=1">'+n+' ↗　</a>').join('')}<p>${ref(2,85)} ${ref(2,87)}</p></div>`)})
 for(let el of $$('.dSlider input'))el.oninput=()=>{T=+$('#kt').value;P=+$('#kp').value;H=+$('#kh').value;$('#'+el.id+'V').textContent=el.value+' '+({kt:'K',kp:'bar',kh:'mol'})[el.id];reset()}
 setTick(dt=>{if(!playing)return;time+=dt;if(time>=10)finish();else show()});reset()
}
function ph({title,stage,foot,side,setTick}){
 let v=0,playing=false,acid=.094,eq=23.5,indicator='酚酞',path='',mode='book'
 title.innerHTML=`<h2>NaOH 溶液滴定盐酸</h2>${btn('phNote','Info','模型说明','ghost')}`
 stage.innerHTML=`<div class="readouts"></div><svg viewBox="0 0 825 410" class="titrGraph"></svg><div class="pHSlide">${range('pHAmount',0,0,50,.01,'氢氧化钠体积')}<div class="row between muted"><span>0 mL</span><span>拖动查看任意滴定体积</span><span>50 mL</span></div></div>`
 function options(){
  side.innerHTML=`<h2>滴定条件</h2><div class="col gapSmall"><small>盐酸 25.00 mL</small>${seg([['book','课本示例'],['standard','等浓度']],mode,'phPreset')}</div>
  <p class="phConc">c(HCl) = ${acid.toFixed(4)} mol/L<br>c(NaOH) = 0.1000 mol/L</p>
  <div class="col gapSmall"><small>指示剂</small>${seg([['酚酞','酚酞'],['甲基橙','甲基橙']],indicator,'indicator')}</div>
  <div id="swatchPH"></div><div class="row gapSmall">${btn('phStep:-0.01','Minus','0.01 mL','flex')}${btn('phStep:0.01','Plus','0.01 mL','flex')}</div>
  ${btn('phEq','Focus','定位等量点 · '+eq.toFixed(2)+' mL','full chosen')}
  ${explanation('先看等量点前后各 0.01 mL 的 pH。等量点由物质的量决定，滴定终点由指示剂变色等信号判断。',2,135,btn('go:board:7','NotebookPen','板书'))}`
 }
 const X=v=>310+v*9.55,Y=y=>332-y*20
 function graph(){
  let vals=[];for(let i=0;i<=5000;i+=Math.abs(i-eq*100)<12?1:5)vals.push([X(i/100),Y(titration(i/100,acid))])
  $('.titrGraph').innerHTML=`<defs><clipPath id="flask"><path d="M108 195V235L42 339 Q32 355 54 355 H216 Q237 355 227 339L161 235V195Z"/></clipPath><linearGradient id="glass"><stop stop-color="#e9f5fb"/><stop offset=".25" stop-color="#fff"/><stop offset=".72" stop-color="#eaf7ff"/><stop offset="1" stop-color="#d6ecf7"/></linearGradient></defs>
   <g stroke="#7895aa" stroke-width="2.5" fill="url(#glass)"><path d="M123 16V121L131 129V155H139V129L147 121V16"/><path d="M109 123H161" stroke-width="7"/><path d="M106 195H163"/><path d="M108 195V235L42 339 Q32 355 54 355 H216 Q237 355 227 339L161 235V195"/></g>
   <rect id="columnPH" x="125" y="20" width="20" height="99" fill="#c9eaff"/>${Array.from({length:10},(_,i)=>line(124,25+i*9,131+(i%5?0:5),25+i*9,'#719bb0')).join('')}
   ${txt(162,79,'NaOH','#455e75',17,'start')}<g clip-path="url(#flask)"><rect id="liquidPH" x="37" width="200"/><path fill="white" opacity=".55" d="M108 259L59 342H74L116 259Z"/></g>
   <circle id="drop" cx="135" r="4.7" fill="#78bfdf"/>${txt(135,385,'锥形瓶 · 颜色示意','#63768a',16)}
   ${axes({x:310,y:52,w:477.5,h:280,n:5,m:7,maxX:50,maxY:14,xt:'加入 NaOH 溶液的体积 / mL',yt:'pH'})}
   ${line(X(eq),Y(7),X(eq),Y(0),rust,'stroke-dasharray="4 5"')}${line(X(0),Y(7),X(eq),Y(7),rust,'stroke-dasharray="4 5"')}
   ${curve(vals,teal)}<g id="phDot"></g>`
 }
 function display(){
  const ml=Math.round(v*100)/100
  let ph=titration(ml,acid),pp=indicator==='酚酞',c=pp?clamp((ph-8.2)/1.8,0,1):clamp((ph-3.1)/1.3,0,1)
  let color=pp?'rgb(235,'+(248-c*178)+','+(255-c*86)+')':'rgb(250,'+(60+c*161)+',54)'
  let h=34+ml*1.21
  $('#liquidPH').setAttribute('fill',color);$('#liquidPH').setAttribute('y',355-h);$('#liquidPH').setAttribute('height',h)
  $('#columnPH').setAttribute('y',20+ml*1.97);$('#columnPH').setAttribute('height',99-ml*1.97)
  $('#phDot').innerHTML=dot(X(ml),Y(ph),rust)
  $('#drop').setAttribute('opacity',playing?1:0);$('#drop').setAttribute('cy',164+(v*4%1)*99)
  $('#pHAmount').value=ml
  $('.readouts').innerHTML=[['已加碱液',ml.toFixed(2)+' mL'],['溶液 pH',ph.toFixed(2)],['过量组分',Math.abs(ml-eq)<1e-7?'恰好中和':ml<eq?'盐酸':'NaOH']].map(([a,b])=>'<div><small>'+a+'</small><b>'+b+'</b></div>').join('')
  $('#swatchPH').innerHTML='<i style="background:'+color+'"></i> '+(pp?(c===0?'无色':c===1?'红色':'变色中'):(c===0?'红色':c===1?'黄色':'变色中'))+'　<span class="caption">'+(pp?'变色范围约 8.2～10.0':'变色范围约 3.1～4.4')+'</span>'
 }
 function controls(){foot.innerHTML=btn('phPlay',playing?'Pause':'Play',playing?'暂停':'自动滴定','primary')+btn('phReset','RotateCcw','复原')+'<span class="flex"></span><small>25 ℃　·　等量点附近自动减速</small>'}
 function set(x){playing=false;v=clamp(Math.round(x*100)/100,0,50);display();controls()}
 on({phStep:k=>set(v+Number(k)),phEq:()=>set(eq),phPlay:()=>{if(v>=50)v=0;playing=!playing;controls();display()},phReset:()=>set(0),phPreset:k=>{mode=k;acid=k==='book'?.094:.1;eq=mode==='book'?23.5:25;options();graph();set(0)},indicator:t=>{indicator=t;options();display()},phNote:()=>modal('滴定模型',`<div class="prose"><p>强酸强碱完全电离，忽略活度和指示剂的消耗，体积相加。在 25 ℃ 取 K<sub>w</sub> = 1.0 × 10⁻¹⁴。</p><p>用 D 表示酸相对碱的过量浓度（带符号），由电荷守恒得到 c(H⁺) − c(OH⁻) = D。结合水的离子积解二次方程，避免在等量点直接对零取对数。</p><p>课本例题由 23.50 mL 的 NaOH 反算盐酸浓度为 0.0940 mol/L。此处只用变色区间近似显示颜色。指示剂颜色、液面和滴速为示意，不作实际滴定读数。</p>${ref(2,135)}</div>`)})
 $('#pHAmount').oninput=e=>set(+e.target.value)
 setTick(dt=>{if(playing){const a=Math.abs(v-eq);v+=dt*(a<.06?.035:a<.65?.35:a<2.5?1:3.6);if(v>=50)set(50);else display()}})
 options();graph();set(0)
}
