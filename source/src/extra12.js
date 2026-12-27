import {ic,esc,clamp,scenePaused} from './core'
import './extra12.css'

// Required chemistry, volumes 1 and 2. State and events are local to the slide.
export const extras=[]
const teal='#077b6d',blue='#335fa9',ochre='#af5b14',ink='#193a50',muted='#536e81',
      faint='#d4e1e8',pale='#f1f6f9',mint='#e1f5ed',sky='#eaf1fe',cream='#fff0dd',
      plum='#884d94',rose='#b75057',white='#fff'
const fmt=(n,d=3)=>Number(n.toFixed(d)).toString()
const tenths=n=>(Math.round(n*10+1e-8)/10).toFixed(1)
const signed=(n,d=2)=>n>1e-8?'+'+fmt(n,d):n<-1e-8?'−'+fmt(-n,d):'0'
const times=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('')
const text=(x,y,value,size=21,color=ink,bold=false,align='middle')=>
 `<text x="${x}" y="${y}" font-size="${size}" font-weight="${bold?650:500}" fill="${color}" text-anchor="${align}">${esc(value).replace('N_A','N<tspan dy="5" font-size="72%">A</tspan>')}</text>`
const box=(x,y,w,h,fill=pale,r=13,stroke='none',sw=1.5)=>
 `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`
const line=(x,y,u,v,c=faint,w=2,extra='')=>
 `<line x1="${x}" y1="${y}" x2="${u}" y2="${v}" stroke="${c}" stroke-width="${w}" stroke-linecap="round" ${extra}/>`
const dot=(x,y,r,c,stroke='none',sw=2)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="${stroke}" stroke-width="${sw}"/>`
const path=(d,fill='none',stroke='none',sw=2,extra='')=>`<path d="${d}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}" stroke-linejoin="round" stroke-linecap="round" ${extra}/>`
const dash='stroke-dasharray="6 6"'
const arrow=(x,y,u,v,c=teal,w=3,flow=false)=>{
 const angle=Math.atan2(v-y,u-x), dx=Math.cos(angle), dy=Math.sin(angle)
 return line(x,y,u-11*dx,v-11*dy,c,w,flow?'stroke-dasharray="11 9" class="xb-dash"':'')+
   path(`M${u} ${v}l${-14*dx-7*dy} ${-14*dy+7*dx}l${14*dy} ${-14*dx}Z`,c)
}
const tag=(x,y,value,color=teal,fill=mint,w=128,h=45,size=21)=>box(x-w/2,y-h/2,w,h,fill,h/2)+text(x,y+size*.34,value,size,color,true)
const selectable=(key,v,label,body)=>`<g role="button" tabindex="0" data-xkey="${key}" data-xval="${v}" aria-label="${esc(label)}">${body}</g>`
const pop=content=>`<g class="xb-pop">${content}</g>`
const gridLine=(x,y,w,label,color=muted)=>line(x,y,x+w,y,faint,1.4)+text(x-12,y+6,label,18,color,false,'end')
const chars=(s,n=2)=>String(s).padStart(n,'0')
const select=(key,label,items,cols=2)=>({key,label,items,cols,min:0,max:items.length-1,step:1})
const slide=(key,label,min,max,step,display=v=>v)=>({key,label,min,max,step,display})
const controlHTML=c=>{
 const title=`<div class="xb-title">${esc(c.label)}${c.items?'':`<output data-xout="${c.key}"></output>`}</div>`
 if(c.items)return `<div>${title}<div class="xb-options" role="group" aria-label="${esc(c.label)}" style="--x-cols:${c.cols}">${c.items.map((v,i)=>`<button type="button" data-xkey="${c.key}" data-xval="${i}">${esc(v)}</button>`).join('')}</div></div>`
 return `<label class="xb-slider">${title}<input aria-label="${esc(c.label)}" type="range" min="${c.min}" max="${c.max}" step="${c.step}" data-xbar="${c.key}"></label>`
}
function add(lesson,slug,name,page,keys,config){
 const book=+lesson[0]-1
 extras.push({id:`x${book+1}-${slug}`,lesson,name,ref:[book,page],keywords:keys.split(' '),tip:config.task,question:config.question,guide:config.source,refs:(config.pages||[]).filter(p=>p!==page).map(p=>[book,p]),render(root){
   const {question,controls,view,initial={},change,play,source}=config
   const fresh=()=>Object.fromEntries(controls.map(c=>[c.key,initial[c.key]??c.min]))
   let state=fresh(),shown=true,timer=null,byKey=false
   const host=document.createElement('div')
   host.className='xb'
   host.innerHTML=`<div class="xb-deck">
     <div class="xb-screen">
       <h2>${ic('CircleHelp')}${esc(question)}</h2>
       <div class="xb-board"><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 322" role="group" aria-label="${esc(name)}"></svg></div>
       <div class="xb-metrics"></div>
       <div class="xb-bottom">${play?'<button type="button" class="primary xb-run" data-xplay></button>':''}<span class="xb-source"></span></div>
     </div>
     <div class="xb-panel">
       <div class="xb-top"><h3>${esc(config.panel||'改变条件')}</h3><button type="button" class="ghost" data-xreset>${ic('RotateCcw')}复原</button></div>
       ${controls.map(controlHTML).join('')}
       <div class="xb-answer"><button type="button" class="ghost" data-xshow></button><p></p></div>
     </div>
   </div>`
   root.replaceChildren(host)
   const find=s=>host.querySelector(s)
   const board=find('.xb-board svg'), metrics=find('.xb-metrics'), caption=find('.xb-source'),
         tip=find('.xb-answer p'), reveal=find('[data-xshow]'), run=find('[data-xplay]')
   const buttons=[...host.querySelectorAll('.xb-options button')]
   const bars=controls.filter(c=>!c.items).map(c=>[c,find(`[data-xbar="${c.key}"]`),find(`[data-xout="${c.key}"]`)])
   const playback=play&&controls.find(c=>c.key===play[0])
   function showTip(){
     tip.hidden=!shown
     reveal.setAttribute('aria-expanded',String(shown))
     reveal.innerHTML=ic('Lightbulb')+(shown?'讲解要点':'展开讲解')+ic(shown?'ChevronUp':'ChevronDown')
   }
   function playText(){
     if(run)run.disabled=!!config.noPlay?.(state)
     if(run)run.innerHTML=timer?ic('Pause')+'暂停':ic('Play')+(state[playback.key]>=playback.max?'重播':'播放')
   }
   function draw(){
     const focus=byKey&&board.contains(document.activeElement)&&document.activeElement.dataset
     const scene=view(state)
     board.innerHTML=scene.art
     if(focus)board.querySelector(`[data-xkey="${focus.xkey}"][data-xval="${focus.xval}"]`)?.focus({preventScroll:true})
     metrics.innerHTML=scene.stats.map(([label,value])=>`<div><span>${esc(label)}</span><b>${esc(value)}</b></div>`).join('')
     tip.textContent=scene.tip
     caption.textContent=scene.source||source
     for(const b of buttons){
       const on=state[b.dataset.xkey]===+b.dataset.xval
       b.classList.toggle('chosen',on)
       b.disabled=!!config.disabled?.(state,b.dataset.xkey,+b.dataset.xval)
       b.setAttribute('aria-pressed',String(on))
     }
     for(const [c,bar,out] of bars){
       const val=state[c.key],s=c.display(val,state)
       if(+bar.value!==val)bar.value=val
       bar.setAttribute('aria-valuetext',s)
       out.textContent=s
     }
     playText()
   }
   function stop(){if(timer)clearInterval(timer);timer=null}
   function update(key,val){
     const c=controls.find(c=>c.key===key)
     if(!c)return
     state[key]=clamp(val,c.min,c.max)
     change?.(state,key)
     draw()
   }
   function press(ev){
     const e=ev.target.closest('button,[data-xkey]')
     if(!e||!host.contains(e))return
     if(e===reveal){shown=!shown;showTip();return}
     if(e===run){
       if(timer){stop();playText();return}
       const {key,min,max,step}=playback
       if(state[key]>=max)update(key,min)
       timer=setInterval(()=>{
         if(scenePaused())return
         const next=Math.min(max,+fmt(state[key]+step,6))
         if(next>=max)stop()
         update(key,next)
       },play[1])
       playText();return
     }
     stop()
     if(e.hasAttribute('data-xreset')){state=fresh();shown=true;showTip();draw()}
     else update(e.dataset.xkey,+e.dataset.xval)
   }
   host.addEventListener('click',press)
   host.addEventListener('input',ev=>{const {xbar}=ev.target.dataset;if(xbar){stop();update(xbar,+ev.target.value)}})
   board.addEventListener('pointerdown',()=>{byKey=false})
   board.addEventListener('keydown',ev=>{if(ev.key==='Enter'||ev.key===' '){byKey=true;ev.preventDefault();press(ev)}})
   showTip();draw()
   return ()=>{stop();host.remove()}
 }})
}

// 第一章　认识化学科学
const milestones=[
 [1661,'波义耳','元素概念','怎样描述复杂物质的组成？','把物质的组成追问到元素，逐步摆脱用少数直观性质解释万物的旧观念。','用氢、氧两种元素描述水的组成。'],
 [1777,'拉瓦锡','氧化学说','金属在空气里氧化，为什么会增重？','金属结合了来自空气的氧。考察质量时，需把参与反应的气体也算进去。','封闭体系应比较反应前后的总质量。'],
 [1803,'道尔顿','原子论','反应前后，构成物质的微粒怎样变化？','原子论为理解化学变化中的元素守恒与定量关系提供了微观解释。','观察水分子模型，每个模型有三个原子。'],
 [1811,'阿伏加德罗','分子学说','相同数目的分子含有相同数目的原子吗？','分子和原子是不同层次的概念。一个氧分子含两个氧原子，一个水分子含三个原子。','同温同压下，等体积气体含相同数目的分子。'],
 [1869,'门捷列夫','元素周期律','能否用已知元素的性质预测未知元素？','利用性质的周期性，可把许多孤立的事实联系起来。现代周期表按原子序数排列。','同一主族的元素有相似性，也有递变性。']
]
function bead(x,y,s,col,r=21){return dot(x,y,r,col,white,2)+text(x,y+6,s,18,white,true)}
function water(x,y){return line(x-34,y-21,x+2,y+7,muted,6)+line(x+34,y-21,x-2,y+7,muted,6)+bead(x-34,y-21,'H',blue,18)+bead(x+34,y-21,'H',blue,18)+bead(x,y+6,'O',rose,22)}
add('111','milestones','五次突破与化学观念',3,'近代化学 化学史 原子论 分子学说 元素周期律',{
 task:'点选时间轴的五个年份，把当时的研究问题与今天的化学实例配对。',pages:[2,3],
 question:'从认识元素到发现周期律，化学家提出了哪些新问题？',panel:'沿时间轴观察',
 controls:[select('i','选择历史节点',milestones.map(m=>m[0]+' 年'),3),select('mode','展开信息',['研究问题','现代例子'])],
 initial:{i:2},play:['i',4500],source:'图 1-1-4 的年份按教材列示，节点等距。下方是今天的课堂例子。可点选时间轴。',
 view:({i,mode})=>{
   const [year,who,idea,q,why,eg]=milestones[i]
   let art=line(82,65,678,65,faint,5)+line(82,65,82+149*i,65,teal,5)
   art+=milestones.map(([yr,n,t],k)=>{
     const x=82+149*k,c=k===i?teal:muted
     return selectable('i',k,n,box(x-72,0,144,117,'transparent')+text(x,34,yr,25,c,k===i)+dot(x,65,k===i?15:10,k<=i?teal:white,k<=i?teal:faint,4)+text(x,105,n,21,c,k===i))
   }).join('')+box(8,130,744,184,pale,17)
   const pic=[
     ()=>bead(85,193,'H',blue,25)+bead(170,193,'O',rose,25)+water(127,267),
     ()=>dot(128,217,62,'none',faint,4)+tag(128,248,'金属',ink,white,93,37,18)+bead(111,192,'O',rose,17)+bead(145,192,'O',rose,17),
     ()=>water(127,208)+text(127,274,'2 H + 1 O',23,muted,true),
     ()=>bead(107,181,'O',rose)+bead(149,181,'O',rose)+water(127,257),
     ()=>['Li','Na','K'].map((s,k)=>box(99,146+51*k,59,47,teal,7)+text(129,178+51*k,s,24,white,true)).join('')
   ][i]()
   art+=pop(pic+text(245,180,who+' · '+idea,28,teal,true,'start')+text(245,234,q,21,ink,true,'start')+text(245,278,mode?eg:'先解释图示，再切换到“现代例子”。',18,muted,false,'start'))
   return {art,stats:[['时间',year+' 年'],['关注的概念',idea],['距前一节点',i?year-milestones[i-1][0]+' 年':'起点']],tip:why}
 }
})

const studies=[
 {names:['空气中初步氧化','空气中受热'],seen:['金属光泽消失','出现淡黄色固体'],matter:['Na₂O','Na₂O₂'],result:['氧化钠','过氧化钠'],variable:'受热情况等',reason:'金属钠与氧气反应，条件不同，产物可以不同。图中的白色物质指初步氧化产物，不能据此断定长期暴露后的成分。',next:'只知道反应物，能确定产物吗？',p:'图 1-2-4、图 1-2-5'},
 {names:['干燥红纸条','湿润红纸条'],seen:['红色保持','红色褪去'],matter:['未见褪色','水参与变化'],result:['干燥','湿润'],variable:'纸条干湿',reason:'干湿对照支持水参与变化。还需结合氯水中有新物质的证据及次氯酸的漂白性，才能解释褪色。氯气有毒，严禁自行实验。',next:'只凭褪色，能确定是哪种成分起作用吗？',p:'图 1-2-12'}
]
add('112','inquiry','观察与推断的分界',14,'研究物质性质 观察 实验 比较 金属钠 氯气 漂白',{
 task:'先对照两份记录找变量，再区分直接看到的现象和根据现象作出的解释。',pages:[12,13,14,18],
 question:'对照两份观察记录，我们可以据此推断什么？',panel:'对照教材记录',
 controls:[select('sample','对照材料',['钠的氧化','红纸条']),select('i','推理过程',['找变量','看现象','作解释','再追问'])],initial:{i:1},play:['i',3500],
 view:({i,sample})=>{
   const d=studies[sample]
   let art=times(2,k=>{
     const x=193+374*k,clr=k?ochre:blue
     const strip=box(x-105,103,210,43,i&&k?white:'#c84b50',4,'#b9c8d4')
     const sodium=path(`M${x-60} 96l72 -15l48 23l-8 55l-77 13l-43 -21Z`,i?k?'#f8e890':white:'#b2c3d0','#9db0bd',2)+path(`M${x-68} 151l8 -55l42 24l-7 52Z`,'#44607820')+path(`M${x-60} 96l42 24l78 -16M${x-18} 120l-7 52`,'none','#889eae',1.5)
     return box(x-180,13,360,236,k?'#fff7ed':'#edf5fc',17)+text(x,53,d.names[k],23,clr,true)+(sample?strip:sodium)+text(x,198,i?d.seen[k]:'条件已知',21,ink,true)+text(x,231,i>1?d.matter[k]:'观察后再解释',20,clr,true)
   })
   art+=text(380,297,[`考察变量　${d.variable}`,'先记录颜色和外观，暂不填写成分。','联系其他证据，区分现象与推断。',d.next][i],23,teal,true)
   return {art,stats:[['比较依据',d.variable],['当前环节',['找变量','看现象','作解释','再追问'][i]],['资料页码',sample?'第 18 页':'第 13 页']],tip:d.reason,source:d.p+'。只据教材图文作对照，不演示危险操作。'}
 }
})

const molecules=[['H₂',2,2],['O₂',32,2],['CO₂',44,3],['H₂O',18,3]]
add('113','moles','物质的量与宏微换算',26,'物质的量 气体摩尔体积 阿伏加德罗常数 物质的量浓度 摩尔质量 微粒数',{
 task:'固定为 1 mol，切换物质和温压条件，比较分子数、原子数、质量和体积。',pages:[23,24,25,26,27],
 question:'同样是 1 mol，分子数、原子数、质量和体积都相同吗？',panel:'切换物质与条件',
 controls:[select('gas','以分子为计数对象',molecules.map(m=>m[0]),4),slide('n','物质的量',.25,2,.25,v=>fmt(v)+' mol'),select('temp','温度与压强',['0 ℃ / 101 kPa','20 ℃ / 101 kPa','0 ℃ / 202 kPa'],3)],
 initial:{n:1,gas:1},source:'第 24—26 页。阿伏加德罗常数取 6.02×10²³ mol⁻¹。每项条件按温度、压强排列。',
 view:({gas,n,temp})=>{
   const [s,m,num]=molecules[gas],g=gas!==3,vm=[22.4,24,11.2][temp]
   let art=tag(380,158,fmt(n)+' mol '+s,white,teal,212,76,26)
   const vals=[
     ['m = n × M',fmt(m*n)+' g',`M = ${m} g·mol⁻¹`,blue,sky],
     ['N = n × N_A',fmt(6.02*n)+'×10²³','分子数，约值',teal,mint],
     [g?'V = n × Vₘ':'体积换算',g?'约 '+fmt(vm*n)+' L':'不适用',g?`Vₘ ≈ ${vm} L·mol⁻¹`:'非气体',ochre,cream],
     ['所含原子的总数',fmt(6.02*n*num)+'×10²³',`分子数 × ${num}，约值`,plum,'#f6eff9']
   ]
   vals.forEach(([f,v,u,c,b],i)=>{
     const x=i%2?630:130,y=i<2?78:244
     art+=arrow(380+(x-380)*.31,158+(y-158)*.38,x+(380-x)*.49,y+(158-y)*.45,c)
     art+=box(x-117,y-65,234,130,b)+text(x,y-26,f,21,c,true)+text(x,y+14,v,27,ink,true)+text(x,y+47,u,19,muted)
   })
   return {art,stats:[['计数微粒',s+' 分子'],['分子的物质的量',fmt(n)+' mol'],['原子的总物质的量',fmt(n*num)+' mol']],tip:g?'按近似摩尔体积计算。表 1-3-1 中 1 mol CO₂ 在标准状况下占 22.3 L，20 ℃、101 kPa 时占 23.9 L。模型分别约取 22.4 L、24 L。':'改变温度和压强选项，纯水仍不满足气体模型。1 mol 水分子含 2 mol 氢原子和 1 mol 氧原子。'}
 }
})

add('113','flask','容量瓶定容误差',28,'容量瓶 配制溶液 物质的量浓度 氯化钠 定容 误差',{
 task:'先让液面刚好对准刻度线，再减少转入的溶质，判断实际浓度和误差方向。',pages:[27,28,29],
 question:'凹液面与刻度线相切，浓度就一定准确吗？',panel:'放大定容误差',
 controls:[slide('volume','实际溶液体积',99,101,.1,v=>v.toFixed(1)+' mL'),slide('retained','溶质转入比例',98,100,.1,v=>v.toFixed(1)+'%'),select('preset','典型情况',['无误差','有损失','线下','线上'],4)],
 initial:{volume:100,retained:100},change:(s,k)=>{if(k==='preset'&&s.preset<4)[s.volume,s.retained]=[[100,100],[100,99.5],[99.5,100],[100.5,100]][s.preset];else s.preset=4},
 source:'第 27—29 页的 NaCl 配制任务，目标 0.040 mol、100 mL。偏差值为假设，液面位移放大显示。',
 view:({volume,retained})=>{
   const n=.04*retained/100,c=n*1000/volume,err=(c/.4-1)*100,y=139-(volume-100)*78
   const cLab=Math.abs(err)<1e-6?'与目标相等':err>0?'浓度偏高':'浓度偏低'
   const flask='M107 24V128C107 161 45 218 45 271Q45 291 67 291H185Q207 291 207 271C207 218 145 161 145 128V24'
   const yf=78-(volume-100)*13
   let art=path(flask,'#f3f9fd','#608e9f',4)+path(`M111 ${yf-4}Q126 ${yf+4} 141 ${yf-4}V128C141 162 203 220 203 271Q203 287 185 287H67Q49 287 49 271C49 220 111 162 111 128Z`,'#addce6')
   art+=box(98,18,56,10,white,4,'#608e9f',3)+line(98,78,154,78,rose,3)+text(126,242,'100 mL',22,ink,true)+text(126,272,'NaCl',21,muted)
   art+=line(166,52,285,23,muted,1.5,dash)+line(166,107,285,262,muted,1.5,dash)
   art+=box(283,15,202,250,'#f1f8fb',9)+path(`M296 ${y-29}C330 ${y+9.667} 438 ${y+9.667} 472 ${y-29}V265H296Z`,'#b2e0eb')+path(`M296 ${y-29}C330 ${y+9.667} 438 ${y+9.667} 472 ${y-29}`,'none',teal,4)
   art+=line(296,16,296,265,'#608e9f',4)+line(472,16,472,265,'#608e9f',4)+line(270,139,489,139,rose,3)+dot(384,y,6,teal,white,1.5)+text(384,301,'瓶颈局部放大',20,muted)
   art+=text(622,60,'c = n / V',28,ink,true)+text(622,112,n.toFixed(5)+' mol',24,blue,true)+line(518,132,726,132,ink,2.5)+text(622,166,(volume/1000).toFixed(4)+' L',24,blue,true)+tag(622,229,cLab,err>1e-6?ochre:teal,err>1e-6?cream:mint,190,57,24)
   return {art,stats:[['实际浓度',c.toFixed(4)+' mol·L⁻¹'],['目标浓度','0.4000 mol·L⁻¹'],['相对偏差',signed(err,3)+'%']],tip:retained<100?'转移损失使溶质的物质的量减小。体积偏小有时恰好抵消损失，数值碰巧正确不能证明操作规范。':'保持溶质的量不变。凹液面最低点高于刻度线时，体积偏大，浓度偏低。容量瓶限定的是最终溶液的体积。'}
 }
})

add('11P','bubbles','小苏打的碳去了哪里',36,'碳酸氢钠 膨松剂 产气量 碳守恒 二氧化碳',{
 task:'设两组小苏打的起始量相同，数一数反应后各有多少份碳进入二氧化碳。',pages:[34,35,36],
 question:'等量小苏打完全反应，两条路径释放的二氧化碳一样多吗？',panel:'比较理论产气量',
 controls:[slide('n','两组各含 NaHCO₃',2,12,2,v=>v+' 份'),select('step','追踪碳元素',['反应前','反应后'])],
 initial:{n:8,step:1},source:'每个圆点代表一份等物质的量的碳原子。按教材方程式作理论比较，非食品配方。',
 view:({n,step})=>{
   let art=times(2,k=>{
     const y=18+151*k,co2=step?n/(2-k):0
     return box(8,y,744,134,pale,14)+text(33,y+42,k?'酸足量':'完全分解',24,ink,true,'start')+text(33,y+99,k?'1∶1':'2∶1',25,k?teal:blue,true,'start')+
       times(n,j=>{const x=196+46*j
         return dot(x,y+45,18,j<co2?teal:step?ochre:blue)+text(x,y+51,'C',17,white,true)})+
       text(180,y+98,step?`${co2} 份进入 CO₂${k?'':'，'+co2+' 份留在碳酸钠中'}`:`${n} 份碳均在碳酸氢钠中`,22,muted,false,'start')
   })
   return {art,stats:[['完全分解产生 CO₂',step?n/2+' 份':'待比较'],['与足量酸反应产生 CO₂',step?n+' 份':'待比较'],['后者 / 前者',step?'2 倍':'—']],tip:'左侧数字为消耗 NaHCO₃ 和产生 CO₂ 的物质的量之比。膨松效果还与气体逸出的时机、能否被面团保留有关。'}
 }
})

// 第二章　元素与物质世界
const dispersions=['溶液','胶体','浊液']
add('121','dispersion','胶体、滤纸与半透膜',48,'胶体 分散系 溶液 浊液 丁达尔现象 渗析 过滤',{
 task:'切换滤纸、半透膜和侧看光束，归纳哪些现象可以区分溶液与胶体。',pages:[47,48,49],
 question:'能透过滤纸的分散质微粒，也都能透过半透膜吗？',panel:'改变观察方式',
 controls:[select('mode','比较方式',['滤纸','半透膜','侧看光束'],3),slide('step','示意进度',0,100,2,v=>v+'%')],initial:{step:70},play:['step',50],
 source:'据图 2-1-7、2-1-8 简化。孔隙与粒径不按实际比例，光束只用于对比典型溶液与胶体。',
 view:({mode,step})=>{
   const lighting=mode===2, t=step/100
   let art=''
   for(let i=0;i<3;i++){
     const y=55+106*i, c=[blue,teal,ochre][i],r=[4,10,19][i],pass=i<(mode===1?1:2)
     const result=lighting?['通路不明显','可见亮路','散射、遮挡'][i]:(pass?'可透过':'被截留')
     art+=box(139,y-45,453,90,'#edf4f8',10)+text(66,y-4,dispersions[i],23,c,true)+text(66,y+26,['＜1 nm','1～100 nm','＞100 nm'][i],17,muted)
     if(lighting){
       art+=box(139,y-45,453,90,'#153748',10)
       const p=[0,.8,.55][i]
       art+=`<g opacity="${t}">`+dot(150,y,7,'#fcb63e')+(p?line(163,y,i===1?577:275,y,'#ffe4a2',10,`opacity="${p}"`)+times(i===1?17:6,j=>dot(167+j*24,y+Math.sin(j)*6,2.6,'#fff4b1')):'')+'</g>'
       if(i===2)art+=times(12,j=>dot(285+26*j,y+Math.sin(j*1.6)*20,16,'#b49e7b'))
     }else{
       const gap=mode===1?19:29
       for(let m=0;m<3;m++){
         const yy=y+30*(m-1)
         if(m<2)art+=line(375,yy+gap/2,375,yy+30-gap/2,muted,8)
       }
       art+=line(375,y-44,375,y-39,muted,8)+line(375,y+39,375,y+44,muted,8)
       if(mode===0)art+=line(375,y-44,375,y-24,muted,9)+line(375,y+24,375,y+44,muted,9)
       const count=i===2?3:5
       art+=times(count,j=>{
         const x0=348-j*(i===2?65:41)-r, x=pass?x0+t*226:Math.min(x0+124*t,364-r-j*(r*2+6))
         return dot(x,y,r,c)
       })
     }
     art+=tag(678,y,step===0?'待观察':result,c,[sky,mint,cream][i],148,44,19)
   }
   return {art,stats:lighting?[['观察方向','入射光侧面'],['特征现象','丁达尔现象']]:[['分隔材料',mode?'半透膜':'滤纸'],['胶体分散质',mode?'被截留':'可透过'],['小分子、离子','可透过']],tip:lighting?'侧面能看到胶体中光的通路，原因是微粒散射了可见光。浑浊体系也能散射光，不能只凭散射断定是胶体。':'按教材模型，半透膜能让小分子和离子通过而截留胶体微粒。这样可除去胶体中的小分子或离子杂质，称为渗析。'}
 }
})

add('122','conductivity','电导率曲线中的离子去向',58,'电离 离子反应 复分解反应 电导率 氢氧化钡 硫酸钡',{
 task:'移动酸碱比滑条，分别追踪生成水和形成沉淀的离子，解释曲线的最低点。',pages:[57,58],
 question:'电导率为什么先降后升？最低点时溶液里还有离子吗？',panel:'沿曲线追踪离子',
 controls:[slide('r','酸与初始碱的物质的量之比',0,2,.05,v=>v.toFixed(2)),select('focus','突出显示',['全部离子','生成水','形成沉淀'],3)],initial:{r:.5},play:['r',140],
 source:'图 2-2-8 的定性趋势，横轴改为投料比。按教材简化电离模型计量，忽略水的电离及微量溶解。',
 view:({r,focus})=>{
   const p=Math.min(1,r),a=Math.max(0,1-r),b=Math.max(0,r-1),x=60+160*r,y=243-185*Math.abs(r-1)
   let art=text(25,32,'电导率趋势',20,ink,true,'start')+
      line(60,52,60,257,muted)+line(60,257,386,257,muted)+path('M60 58L220 243L380 58','none',teal,4)+
      line(x,257,x,y,blue,2,dash)+dot(x,y,8,teal,white,2)+
      times(3,j=>text(60+160*j,282,j,18,muted))+text(222,311,'n(H₂SO₄) / n₀[Ba(OH)₂]',19,muted)
   art+=box(410,12,341,296,pale)+text(430,46,'剩余主要离子 · 相对份数',20,ink,true,'start')
   ;[['Ba²⁺',a,2],['OH⁻',2*a,1],['H⁺',2*b,1],['SO₄²⁻',b,2]].forEach(([s,n,group],j)=>{
     const yy=85+43*j,c=focus&&focus!==group?'#9eafbf':group===1?blue:ochre
     art+=text(430,yy,s,21,c,true,'start')+box(512,yy-14,160,14,'#d9e5ec',6)+box(512,yy-14,80*n,14,c,6)+text(731,yy,fmt(n),20,c,true,'end')
   })
   art+=text(580,284,[r===0?'尚未引入硫酸':r>1?'酸已过量':'两种反应同时发生','2H⁺ + 2OH⁻ → 2H₂O','Ba²⁺ + SO₄²⁻ → BaSO₄↓'][focus],21,teal,true)
   return {art,stats:[['主要过量物质',r===1?'恰好反应':r<1?'Ba(OH)₂':'H₂SO₄'],['新生成 H₂O',fmt(2*p)+' 份'],['生成 BaSO₄',fmt(p)+' 份']],tip:r<1?'以初始 Ba(OH)₂ 为 1 份。中和、沉淀同时消耗离子，溶液的电导率总体下降。两种反应的生成物份数之比为 2∶1。':r>1?'超过恰好反应点后，沉淀量不再明显增加。过量酸带入的离子使电导率回升。':'主要离子按计量关系恰好反应。实际溶液中仍有极少量离子，电导率最低不等于绝对为零。'}
 }
})

const copperCases=[
 ['铜与氧气','2Cu + O₂ → 2CuO',['Cu',0,2,2],['O',0,-2,2],'化合反应','每个铜原子的化合价升高 2，两个铜原子共失去 4 个电子。氧气作氧化剂。'],
 ['氢气与氧化铜','H₂ + CuO → Cu + H₂O',['Cu',2,0,1],['H',0,1,2],'置换反应','铜由 +2 价降为 0 价，氢由 0 价升为 +1 价。氢气作还原剂，氧化铜作氧化剂。'],
 ['铁与硫酸铜','Fe + CuSO₄ → Cu + FeSO₄',['Cu',2,0,1],['Fe',0,2,1],'置换反应','铁原子失电子，铜离子得到电子，硫酸根未发生改变。判断时要跟踪实际参加反应的微粒。'],
 ['硫酸铜与碱','CuSO₄ + 2NaOH → Cu(OH)₂↓ + Na₂SO₄',['Cu',2,2,1],['Na',1,1,2],'复分解反应','铜仍为 +2 价，钠仍为 +1 价，硫、氧、氢也都未变价。出现蓝色沉淀不能作为发生氧化还原反应的证据。']
]
add('123','copper','四种铜反应中的升降价',67,'氧化还原反应 电子转移 置换反应 铜 氧化剂 还原剂',{
 task:'切换四个含铜反应，从原子数查到电子数，找出没有化合价变化的一组。',pages:[66,67,68,69],
 question:'同样有铜元素参加，哪种反应不伴随电子转移？',panel:'追踪两种元素',
 controls:[select('c','比较反应',copperCases.map(d=>d[0])),select('i','查看变化',['原子数','化合价','电子数'],3)],initial:{c:2,i:1},play:['c',4300],
 source:'按第 67 页反应式对照。前两式需加热，后两式在溶液中进行。电子数按所示化学计量数计算。',
 view:({c,i})=>{
   const [,eq,first,second,type,tip]=copperCases[c],count=Math.abs(first[2]-first[1])*first[3]
   let art=box(8,7,744,72,pale)+text(380,52,(c<2?'加热　':'')+eq,c===3?27:31,ink,true)
   ;[first,second].forEach(([el,v,w,n],j)=>{
     const y=144+111*j,delta=w-v,clr=delta>0?ochre:delta<0?blue:muted
     art+=tag(89,y,el+' × '+n,clr,delta>0?cream:delta<0?sky:pale,142,55)+text(226,y+10,i?signed(v):'？',32,ink,true)+arrow(269,y,452,y,clr,4,i>0&&delta!==0)+
       text(357,y-20,i?delta?signed(delta)+' / 原子':'不变':'追踪价态',19,clr,true)+text(488,y+10,i?signed(w):'？',32,ink,true)+
       text(636,y+8,i===0?'待比较':i===1?delta>0?'发生氧化':delta<0?'发生还原':'化合价不变':delta?(delta>0?'共失 ':'共得 ')+count+' e⁻':'无电子转移',23,clr,true)
   })
   return {art,stats:[['基本反应类型',type],['按价态分类',i===0?'待判断':count?'氧化还原':'非氧化还原'],['转移电子数',i<2?'待推算':count+' 个']],tip}
 }
})

const safety=[
 ['有效成分','NaClO','次氯酸钠','主要有效成分为次氯酸钠','氯在 NaClO 中为 +1 价，可被还原。产品标注的有效氯含量是按氧化能力折算的数值，不能当成游离氯气的含量。'],
 ['适用材质','脱色风险','先核对材质','不用于钢、铝及指定织物','含氯产品的氧化性可能导致有色织物脱色。不同材质对化学品的耐受性不同，需核对具体产品的适用范围。'],
 ['避光保存','光照影响','阴凉、避光','按标签要求保存','次氯酸在光照下易分解，保存条件会影响有效成分。还要留意有效期，并远离儿童、食品和饮料。'],
 ['严禁混用','有毒气体风险','绝不试混','不得与酸性产品同时使用','含氯消毒剂严禁与酸性清洁剂等混用。误混可释放有毒气体，应立即远离危险区域并寻求专业应急帮助。']
]
add('12P','label','读懂含氯消毒剂标签',76,'84消毒液 氧化性 次氯酸钠 安全 标签 化学品',{
 task:'选取标签中的一项安全要求，再用对应的化学性质解释这条要求。',pages:[76,77,78],
 question:'标签上的哪条信息最能提醒我们避免危险？',panel:'查找标签证据',
 controls:[select('i','选取说明区域',safety.map(r=>r[0])),select('mode','查看重点',['标签要求','背后原因'])],
 source:'根据图 2-4-1 的一种产品归纳。不同产品以各自标签为准。只读标签，不作试混或操作演示。',
 view:({i,mode})=>{
   const [section,reason,rule,detail,tip]=safety[i],c=i===3?rose:teal
   let art=box(45,12,280,298,'#fafcfd',17,faint)+box(63,28,244,43,teal,9)+text(185,57,'含氯消毒剂 · 示例',22,white,true)
   safety.forEach(([s],j)=>{
     const y=81+55*j
     art+=selectable('i',j,s,box(63,y,244,48,j===i?c:pale,9)+text(86,y+31,chars(j+1),18,j===i?white:muted,true,'start')+text(188,y+31,s,21,j===i?white:ink,true))
   })
   art+=arrow(319,105+55*i,371,166,c,3,true)+box(384,24,363,274,i===3?'#fff0ef':mint,18)+text(565,79,mode?'化学与安全':'标签信息',21,c,true)+
     text(565,151,mode?reason:detail,mode?31:24,ink,true)+line(429,197,703,197,c,1.5)+text(565,251,rule,22,c,true)
   return {art,stats:[['当前区域',section],['阅读原则','先核对标签'],['安全底线','严禁混用']],tip}
 }
})

// 第三章　物质的性质与转化
// Class–valence diagrams use categorical axes. Each selected route follows one element.
function valence(lesson,slug,name,page,keys,d){
 const {cols,rows,nodes,routes,element}=d
 const w=664/cols.length,h=261/rows.length
 const xy=i=>[77+w*(nodes[i][1]+.5),20+h*(rows.indexOf(nodes[i][2])+.5)]
 add(lesson,slug,name,page,keys,{
   task:d.task,pages:d.pages,question:d.question,panel:'选择转化路径',
   controls:[select('i','跟踪'+element+'元素',routes.map(a=>a[0]),3),select('detail','图中信息',['突出路径','标出价态'])],
   initial:{detail:1},source:d.source,play:['i',4500],
   view:({i,detail})=>{
     const [,steps,tip]=routes[i],active=steps.map(j=>nodes[j]),arrows=[]
     let art=text(48,28,'价态',17,muted,true)+text(36,310,'类别',17,muted,true)
     cols.forEach((s,j)=>{const x=77+w*(j+.5);art+=line(x,16,x,283,faint,1.4,dash)+text(x,310,s,19,muted,true)})
     rows.forEach((v,j)=>{const y=20+h*(j+.5);art+=text(48,y+7,signed(v),20,ink,true)+line(77,y,741,y,faint,1.5)})
     for(let j=1;j<steps.length;j++){
       const a=steps[j-1],b=steps[j],p=xy(a),q=xy(b),dx=q[0]-p[0],dy=q[1]-p[1],diff=nodes[b][2]-nodes[a][2]
       arrows.push(diff>0?'氧化':diff<0?'还原':'同价')
       const t=Math.min(.45,Math.min((w*.34)/Math.abs(dx),21/Math.abs(dy)))
       const c=diff>0?ochre:diff<0?blue:teal
       if((slug==='nitrogen'&&a===0&&b===2)||(slug==='carbon'&&a===0&&b===3)){
         art+=path(`M${p[0]} ${p[1]-22}V${q[1]+12}Q${p[0]} ${q[1]} ${p[0]+12} ${q[1]}`,'none',c,4,'stroke-dasharray="11 9" class="xb-dash"')+arrow(p[0]+12,q[1],q[0]-w*.34,q[1],c,4,true)
       }else art+=arrow(p[0]+dx*t,p[1]+dy*t,q[0]-dx*t,q[1]-dy*t,c,4,true)
     }
     nodes.forEach(([label,col,val],j)=>{
       const [x,y]=xy(j),pos=steps.indexOf(j),on=pos!==-1
       const c=pos===0?blue:pos===steps.length-1?teal:plum
       art+=box(x-w*.335,y-20,w*.67,40,on?c:pale,9,on?c:faint,1)+text(x,y+7,label,label.length>6?18:21,on?white:muted,true)
       if(detail&&on)art+=dot(x-w*.33,y-16,15,white,c,2)+text(x-w*.33,y-11,signed(val),15,c,true)
     })
     return {art,stats:[['转化顺序',active.map(a=>a[0]).join(' → ')],['价态变化',active.map(a=>signed(a[2])).join(' → ')],['逐段判断',arrows.join(' → ')]],tip}
   }
 })
}
valence('131','iron','铁的价态与物质类别',93,'铁 氧化还原反应 价类二维图 氢氧化亚铁 氢氧化铁 亚铁盐',{
 task:'对照沉淀变色和沉淀溶解两条路径，找出铁的化合价改变的步骤。',pages:[87,88,89,90,91,93],
 question:'白色沉淀变成红褐色，含铁物质的类别与铁的价态都变了吗？',
 element:'铁',cols:['单质','氧化物','碱','盐中的离子'],rows:[3,2,0],
 nodes:[['Fe',0,0],['FeO',1,2],['Fe₂O₃',1,3],['Fe(OH)₂',2,2],['Fe(OH)₃',2,3],['Fe²⁺',3,2],['Fe³⁺',3,3]],
 routes:[
  ['沉淀变色',[5,3,4],'亚铁离子形成白色 Fe(OH)₂ 沉淀时铁仍为 +2 价。沉淀在空气中迅速变为灰绿色，最终变成红褐色 Fe(OH)₃，铁被氧化。'],
  ['铁变亚铁',[0,5],'铁单质可转化为亚铁离子，每个铁原子失去两个电子，作为还原剂。图中箭头只突出铁的去向。'],
  ['铁盐还原',[6,5],'铁离子得到一个电子转化为亚铁离子。Fe + 2Fe³⁺ → 3Fe²⁺ 中，Fe³⁺ 为氧化剂，Fe 为还原剂。'],
  ['亚铁氧化',[5,6],'亚铁离子失去一个电子可转化为铁离子。其与氧化剂接触时会发生这种变化，保存亚铁盐溶液需要考虑氧化问题。'],
  ['沉淀溶解',[4,6],'氢氧化铁与酸反应生成铁盐和水，铁仍为 +3 价。Fe(OH)₃ + 3H⁺ → Fe³⁺ + 3H₂O。'],
  ['生成沉淀',[6,4],'Fe³⁺ 与 OH⁻ 结合生成红褐色的氢氧化铁沉淀。颜色变化也可能来自同价态含铁物质的转化。']
 ],
 source:'据第 90—93 页归纳。箭头表示铁元素的转化方向，蓝色为起点，绿色为终点。'
})
valence('132','sulfur','硫的变价与酸雨路径',105,'硫 氧化还原反应 价类二维图 酸雨 二氧化硫 亚硫酸 硫酸',{
 task:'切换先氧化和先遇水两条路径，分别指出硫从 +4 价升到 +6 价的位置。',pages:[98,102,105,106],
 question:'两条硫酸型酸雨路径中，硫元素在哪一步升价？',
 element:'硫',cols:['氢化物','单质','氧化物','酸','盐'],rows:[6,4,0,-2],
 nodes:[['H₂S',0,-2],['S',1,0],['SO₂',2,4],['SO₃',2,6],['H₂SO₃',3,4],['H₂SO₄',3,6],['Na₂SO₃',4,4],['Na₂SO₄',4,6]],
 routes:[
  ['先氧化',[2,3,5],'SO₂ 中的硫先升至 +6 价，随后 SO₃ 与水反应，硫的价态保持不变。这是教材的简化大气转化路径之一。'],
  ['先遇水',[2,4,5],'按教材模型，SO₂ 与水反应形成亚硫酸时硫为 +4 价，随后才被氧化。两条路径都有硫升至 +6 价的环节。'],
  ['硫被氧化',[1,2,3],'从硫单质到 SO₂ 再到 SO₃，硫元素连续升价。SO₂ 转化成 SO₃ 的反应可逆，箭头只表示跟踪方向。'],
  ['硫被还原',[2,1],'SO₂ 中的硫由 +4 价降到 0 价时，SO₂ 作氧化剂。与升价的情形对比，可见中间价态的硫能升也能降。'],
  ['亚硫酸盐',[4,6],'亚硫酸形成亚硫酸钠，硫的化合价保持 +4 价。判断是否变价应逐一核对元素，不能从名称改变直接推断。'],
  ['硫酸盐',[5,7],'硫酸转化成硫酸盐时，硫保持 +6 价。治理酸雨需关注含硫污染物的来源、排放和后续的环境转化。']
 ],
 source:'第 98、102、105 页的简化路径。仅追踪硫元素，不代表单向不可逆反应或操作过程。'
})
valence('133','nitrogen','氮的固定与价态变化',111,'固氮 氮循环 氨 铵盐 一氧化氮 二氧化氮 硝酸 氧化还原反应',{
 task:'比较两条固氮路径，判断氮气的价态变化，并区分固氮和后续转化。',pages:[111,112,113,114,115,116,117],
 question:'闪电固氮与工业固氮中，氮元素的价态怎样改变？',
 element:'氮',cols:['氢化物','单质','氧化物','酸','盐中离子'],rows:[5,4,2,0,-3],
 nodes:[['NH₃',0,-3],['N₂',1,0],['NO',2,2],['NO₂',2,4],['HNO₃',3,5],['NO₃⁻',4,5],['NH₄⁺',4,-3]],
 routes:[
  ['闪电固氮',[1,2,3],'氮气转化为一氧化氮时已实现固氮。一氧化氮还能继续被氧化为二氧化氮，后一步属于含氮化合物间的转化。'],
  ['工业固氮',[1,0,6],'工业合成氨采用高温、高压和催化剂。氮从 0 价降为 −3 价，氮气作氧化剂。生成铵盐时氮的化合价不再变化。'],
  ['形成硝酸',[3,4,5],'二氧化氮与水反应，部分氮由 +4 价升至 +5 价，另有一部分转入 NO。此处只追踪最终进入硝酸盐的氮。'],
  ['另产 NO',[3,2],'二氧化氮与水反应时，也有一部分氮由 +4 价降至 +2 价。与“形成硝酸”合看，能解释同一反应中氮有升有降。'],
  ['氨被氧化',[0,2],'氨在催化剂作用下加热，可与 O₂ 反应生成 NO。由 NH₃ 到 NO，氮从 −3 价升至 +2 价，与生成铵盐的路径不同。'],
  ['形成铵盐',[0,6],'氨转化为铵盐时，氮仍为 −3 价。由氮气形成氨才是这条路径中的固氮环节。']
 ],
 source:'第 111—117 页。图中只追踪部分含氮物质的去向，不表示完整反应式。'
})

const cycleSteps=[
 ['固氮','大气中氮气','含氮化合物','游离态 → 化合态','生物固氮、闪电固氮、工业合成氨的具体产物不同，但都能将空气中的氮气转化为含氮化合物。'],
 ['吸收','土壤中的氮','植物蛋白','无机氮 → 有机氮','植物吸收土壤中的铵根离子和硝酸根离子，经多种转化形成氨基酸和蛋白质。'],
 ['摄食','植物蛋白','动物蛋白','有机氮转移','动物通过食物获得含氮物质，再用于合成自身需要的蛋白质。'],
 ['分解','动植物遗体','土壤中的氮','有机氮 → 无机氮','有机氮经过分解等过程可重新进入环境，被植物再次利用。这一过程与把氮气转化成含氮化合物的固氮不同。'],
 ['迁移','土壤中的氮','地下水等','氮进入水体','过量的可溶性含氮物质可能随水迁移。流入水体的氮、磷等营养元素过多会增加水体富营养化风险。']
]
add('133','cycle','从空气到农田的氮循环',110,'氮循环 固氮 NH₄⁺ NO₃⁻ 氮肥 蛋白质 富营养化',{
 task:'依次追踪固氮、吸收、摄食和分解，再找出氮从土壤迁移到水体的路径。',pages:[110,111,120,121],
 question:'农田中的氮会进入哪些物质，又可能迁移到哪里？',panel:'跟踪氮的去向',
 controls:[select('i','突出一段转化',cycleSteps.map(v=>v[0]),3)],play:['i',3300],
 source:'依据图 3-3-2 选画主要去向。虚线表示当前跟踪路径，图中未列出所有含氮物质和循环环节。',
 view:({i})=>{
   const [,start,end,what,tip]=cycleSteps[i]
   let art=box(10,5,740,115,'#eaf5fc')+box(10,125,740,106,'#edf7ef')+box(10,236,740,81,'#fcf2e4')
   const nodes=[[132,57,'大气 N₂'],[150,273,'NH₄⁺、NO₃⁻'],[352,174,'植物蛋白'],[609,174,'动物蛋白'],[421,273,'动植物遗体'],[640,273,'水体中的氮']]
   const edges=[[0,1,0],[1,2,1],[2,3,2],[2,4,3],[3,4,3],[4,1,3],[1,5,4]]
   const active=new Set()
   for(const [a,b,k] of edges){
     const [x,y]=nodes[a],[u,v]=nodes[b],on=k===i,c=on?teal:'#96acb5'
     if(on){active.add(a);active.add(b)}
     if(k===4){
       art+=path('M171 291Q174 307 202 307H600Q625 307 626 292','none',c,on?4:2,on?'stroke-dasharray="11 9" class="xb-dash"':'')+path('M619 299L628 290L633 302Z',c)
     }else{
       const dx=u-x,dy=v-y,p=Math.min(86/Math.abs(dx),26/Math.abs(dy))
       art+=arrow(x+dx*p,y+dy*p,u-dx*p,v-dy*p,c,on?4:2,on)
     }
   }
   nodes.forEach(([x,y,label],j)=>{const on=active.has(j);art+=box(x-86,y-23,172,46,on?teal:white,11,on?teal:faint)+text(x,y+7,label,21,on?white:ink,true)})
   art+=text(330,51,what,25,ink,true,'start')+text(330,86,'追踪的是氮元素，分子结构可能改变。',19,muted,false,'start')
   return {art,stats:[['本段起点',start],['环节',cycleSteps[i][0]],['主要去向',end]],tip}
 }
})

add('13P','emission','限行与排放量的证据',130,'限行 汽车尾气 氮氧化物 光化学烟雾 雾霾 科学论证',{
 task:'固定行驶量降幅，改变机动车排放占比与单位里程排放，观察总排放怎样变化。',pages:[128,130,131],
 question:'机动车行驶量减少 20%，城市氮氧化物总排放也会少 20% 吗？',panel:'设定讨论情境',
 controls:[slide('share','原排放中机动车占比',0,100,5,v=>v+'%'),slide('cut','行驶量降幅',0,100,5,v=>v+'%'),slide('factor','单位里程排放变化',-30,30,5,v=>signed(v)+'%')],initial:{share:40,cut:20,factor:0},
 source:'假设原总排放为 100 份，其他来源不变。滑条为课堂假设，非实测数据。未模拟气象与大气化学。',
 view:({share,cut,factor})=>{
   const now=share*(1-cut/100)*(1+factor/100),other=100-share,d=now-share
   let art=text(110,39,'氮氧化物排放量 / 相对份数',21,muted,true,'start')+line(578,68,578,263,muted,1.6,dash)+text(578,44,'基准 100',19,muted)
   ;[share,now].forEach((n,i)=>{
     const y=86+i*102
     art+=text(52,y+33,i?'调整后':'调整前',22,ink,true)+box(108,y,n*4.7,48,teal,2)+box(108+n*4.7,y,4.7*other,48,'#a7c3d6',2)+text((n+other)>113?97+(n+other)*4.7:120+(n+other)*4.7,y+33,fmt(n+other,4),20,(n+other)>113?white:ink,true,(n+other)>113?'end':'start')
   })
   art+=dot(148,290,9,teal)+text(170,297,'机动车',21,ink,false,'start')+dot(373,290,9,'#a7c3d6')+text(395,297,'其他来源',21,ink,false,'start')
   return {art,stats:[['总排放变化',signed(d,4)+'%'],['调整后机动车排放',fmt(now,4)+' 份'],['其他来源排放',other+' 份']],tip:'机动车排放量取决于行驶量和单位里程排放量。排放变化不能直接等同于空气中污染物浓度的变化，还要看气象条件及二次污染物生成。'}
 }
})

// 必修第二册 • 第 1 章　原子结构与元素周期律
const hydrogen=['氕','氘','氚'],hLabels=['¹₁H','²₁H','³₁H']
add('211','isotopes','氢的三种核素',4,'核素 同位素 中子 质子 核外电子 质量数 氢原子',{
 task:'点选氕、氘、氚，再同步增减电子，辨认决定元素、核素和电荷的粒子。',pages:[2,3,4],
 question:'增加一个中子和增加一个电子，改变的分别是什么？',panel:'比较粒子组成',
 controls:[select('type','点选核素',hydrogen,3),select('ion','三个模型的电子数同步变化',['少 1 个','中性','多 1 个'],3)],
 initial:{type:1,ion:1},source:'据图 1-1-3 改绘。圆环只提示核外区域，电子位置和粒子大小均为示意。',
 view:({type,ion})=>{
   const suffix=['⁺','','⁻'][ion]
   let art=times(3,i=>{
     const x=130+250*i,y=151,on=i===type
     const nuc=[[x-19*(i>0),y+11*(i>1),'p',rose],[x+19,y+11*(i>1),'n',blue],[x,y-22,'n',blue]]
     return selectable('type',i,hydrogen[i],box(x-116,7,232,251,on?mint:pale,15,on?teal:faint,on?2:1)+
       text(x,45,hydrogen[i]+'　'+hLabels[i]+suffix,28,on?teal:ink,true)+
       dot(x,y,74,white,'#9ab1c2',2)+
       nuc.slice(0,i+1).map(([u,v,s,c])=>bead(u,v,s,c,20)).join('')+
       pop(times(ion,j=>bead(x+[61,-61][j],y+[42,-42][j],'−',teal,15))))
   })
   art+=[['p','质子',rose],['n','中子',blue],['−','电子',teal]].map(([s,n,c],i)=>bead(134+i*195,292,s,c,18)+text(162+i*195,300,n,21,ink,false,'start')).join('')
   return {art,stats:[['质量数 A','1 + '+type+' = '+(type+1)],['质子数 Z','1'],['中子数 N',type],['电子数',ion]],
     tip:ion===1?'三种氢原子的质子数都为 1，中子数不同，互为同位素。质量数等于质子数与中子数之和。':
     '得失电子改变电荷，不改变原子核。三种粒子仍属于氢元素，质量数由质子数与中子数决定。'}
 }
})

add('211','abundance','丰度与相对原子质量',4,'同位素 丰度 加权平均 氯元素 相对原子质量 核素',{
 task:'调整氯两种核素的比例，比较加权和等权结果，找出两种算法相同的条件。',pages:[4],
 question:'在教材所列天然丰度下，氯的相对原子质量为什么更接近较轻的核素？',panel:'改变核素比例',
 controls:[slide('a','³⁵Cl 丰度',0,100,.01,v=>v.toFixed(2)+'%'),select('check','比较两种算法',['按丰度加权','对照等权法'])],
 initial:{a:75.77},source:'第 4 页“资料在线”。复原为教材所列天然丰度，其他比例是假设样品。相对原子质量无单位。',
 view:({a,check})=>{
   const b=100-a,w=34.97+2*b/100,x=82+596*b/100
   const scale=check?1e4:100,weighted=(Math.round(w*scale+1e-8)/scale).toFixed(check?4:2)
   let art=tag(147,32,'³⁵Cl　'+a.toFixed(2)+'%',teal,mint,241,44,21)+tag(613,32,'³⁷Cl　'+b.toFixed(2)+'%',blue,sky,241,44,21)
   art+=box(46,71,668,33,blue,3)+box(46,71,6.68*a,33,teal,3)+text(380,145,
       '34.97 × '+a.toFixed(2)+'% + 36.97 × '+b.toFixed(2)+'% ≈ '+weighted,24,ink,true)
   art+=line(82,207,678,207,faint,7)+line(82,207,x,207,teal,6)+line(x,207,678,207,blue,6)
   art+=times(9,i=>line(82+74.5*i,201,82+74.5*i,213,muted,2))
   art+=text(82,243,'34.97',22,teal,true)+text(678,243,'36.97',22,blue,true)
   if(check)art+=line(380,182,380,228,ochre,2,dash)+text(380,245,'等权　35.97',20,ochre,true)
   art+=path(`M${x} 203l-11 -20h22Z`,ink)+dot(x,207,7,ink)
   art+=text(380,299,check?'等权值 − 加权值 ≈ '+signed(35.97-w,4):'越靠近哪一端，哪种核素所占比例就越大。',21,check?ochre:muted,true)
   return {art,stats:[['样品的加权值',weighted],['³⁵Cl 相对原子质量','34.97'],['³⁷Cl 相对原子质量','36.97']],
     tip:Math.abs(a-50)<.001?'两种核素的丰度各占一半，加权结果恰好等于两者的算术平均值。':
       '用核素的相对原子质量乘其丰度，再求和。质量数 35 和 37 都是整数，不能直接当作这里的精确相对原子质量。'}
 }
})

const atomRadius=[['Li','Be','B','C','N','O','F'],['Na','Mg','Al','Si','P','S','Cl']]
const rdata=[[.152,.111,.086,.077,.070,.066,.064],[.186,.160,.143,.117,.110,.106,.099]]
const groups=['ⅠA','ⅡA','ⅢA','ⅣA','ⅤA','ⅥA','ⅦA']
add('212','radius','主族元素的原子半径',12,'元素周期律 原子半径 元素周期表 最外层电子数 主族 周期',{
 task:'点选一列同主族元素，对照折线和等比例圆盘，读出横向与纵向的半径趋势。',pages:[12,13],
 question:'从左到右和从上到下，原子半径分别如何变化？',panel:'选择同族元素',
 controls:[slide('g','所在主族',0,6,1,v=>groups[v]+' 族'),select('chart','切换图示',['半径折线','等比例圆盘'])],
 initial:{g:1},play:['g',1600],source:'第 12 页表中原子半径，单位为 nm。只取第 2、3 周期前七种元素。点击图中元素可比较同族数据。',
 view:({g,chart})=>{
   const sym=atomRadius.map(r=>r[g]),rs=rdata.map(r=>r[g])
   let art=tag(208,27,'第 2 周期　'+sym[0],teal,mint,194,40,20)+tag(552,27,'第 3 周期　'+sym[1],blue,sky,194,40,20)
   if(!chart){
     const X=i=>112+i*98,Y=r=>268-(r-.04)*1290
     art+=box(X(g)-40,60,80,250,'#f3f7fb',12)+text(39,49,'nm',17,muted,true)
     for(const t of [.04,.08,.12,.16])art+=gridLine(73,Y(t),660,t.toFixed(2))
     art+=rdata.map((a,j)=>path(a.map((r,i)=>(i?'L':'M')+X(i)+' '+Y(r)).join(' '),'none',j?blue:teal,3)).join('')
     art+=times(7,i=>selectable('g',i,groups[i],box(X(i)-44,53,88,260,'transparent')+
       text(X(i),301,groups[i],19,i===g?ink:muted,i===g)+times(2,j=>{
         const c=j?blue:teal,r=rdata[j][i]
         return dot(X(i),Y(r),i===g?10:6,c,white)+text(X(i),Y(r)+(j?-14:27),atomRadius[j][i],20,c,true)
       })))
   }else{
     const circles=times(2,j=>{
       const x=208+j*344,y=172,r=rs[j]*585
       return dot(x,y,r,j?sky:mint,j?blue:teal,2.5)+line(x,y,x+r,y,j?blue:teal,2.5)+dot(x,y,4,j?blue:teal)+text(x,y-10,sym[j],21,j?blue:teal,true)+text(x,308,rs[j].toFixed(3)+' nm',21,j?blue:teal,true)
     })
     art+=pop(circles)
   }
   return {art,stats:[['最外层电子数',g+1],...sym.map((n,i)=>[n+' 的半径',rs[i].toFixed(3)+' nm'])],
     tip:'同周期从左向右，核电荷数增加，电子层数相同，图中半径逐渐减小。同主族向下多一层电子，半径增大。'}
 }
})


const period3=[
 ['Na','Na₂O','NaOH','强碱','H⁺ + OH⁻ → H₂O','最外层 1 个电子。比较同周期前三种元素，钠原子失电子能力最强，NaOH 是强碱。'],
 ['Mg','MgO','Mg(OH)₂','碱','Mg(OH)₂ + 2H⁺ → Mg²⁺ + 2H₂O','Mg(OH)₂ 可与酸反应，碱性弱于 NaOH。不能只凭一种物质在水中溶解的多少比较碱性。'],
 ['Al','Al₂O₃','Al(OH)₃','两性氢氧化物','与强酸或强碱均可反应','Al(OH)₃ 既溶于强酸，也溶于强碱溶液。再比较右侧非金属元素对应水化物的酸性。'],
 ['Si','SiO₂','H₂SiO₃','很弱的酸','硅酸难溶于水','SiO₂ 的对应水化物为硅酸。这里的对应关系只说明组成联系，不表示 SiO₂ 可直接与水反应。'],
 ['P','P₂O₅','H₃PO₄','中强酸','磷酸的酸性比硅酸强','同周期中，磷原子得电子能力比硅强。比较时要选最高价氧化物对应的水化物。'],
 ['S','SO₃','H₂SO₄','强酸','硫酸的酸性比磷酸强','SO₃ 中硫为 +6 价。比较硫、磷时应选硫酸，不能用较低价硫的亚硫酸替换。'],
 ['Cl','Cl₂O₇','HClO₄','强酸','高氯酸的酸性比硫酸强','最高价氧化物对应水化物为高氯酸。盐酸是氯化氢水溶液，不能用于这一组比较。']
]
add('213','period3','横看第三周期的酸碱性',23,'最高价氧化物 对应水化物 元素周期律 酸性 碱性 两性 得电子能力',{
 task:'沿第三周期逐个选取元素，预测最高价氧化物对应水化物的酸碱性，再核对。',pages:[21,22,23,24],
 question:'同周期元素的最高价氧化物对应水化物有何规律？',panel:'从位置推断性质',
 controls:[slide('i','选择元素',0,6,1,v=>period3[v][0]),select('show','核对预测',['只看位置','看对应物'])],
 initial:{i:2,show:1},play:['i',3000],source:'第 22—24 页。图中连线表示组成上的对应关系，不代表都能直接反应生成。',
 view:({i,show})=>{
   const [el,ox,h,detail,eg,tip]=period3[i]
   let art=arrow(50,38,708,38,teal,3)+box(209,14,342,43,white,6)+text(380,44,'失电子能力减弱，得电子能力增强',20,teal,true)
   art+=times(7,k=>{
     const x=71+k*103,c=k<2?blue:k>2?ochre:teal
     return selectable('i',k,period3[k][0],box(x-45,72,90,94,i===k?c:pale,13,i===k?c:faint)+
       text(x,111,period3[k][0],25,i===k?white:ink,true)+text(x,148,'+'+(k+1),21,i===k?white:c,true))
   })
   art+=pop(tag(161,224,show?ox:'最高价氧化物',blue,sky,236,57,24)+line(285,224,477,224,faint,3)+text(380,213,'对应',21,muted,true)+tag(596,224,show?h:'水化物',ochre,cream,236,57,24))
   art+=text(380,299,show?eg:'先根据最高化合价写出化学式，再预测酸碱性。',23,ink,true)
   return {art,stats:[['所选元素',el],['最高化合价','+'+(i+1)],['水化物类型',show?detail:'待预测']],
     tip:show?tip:'由元素所在主族推断最高化合价。从 Na 到 Cl，最高价氧化物对应水化物的碱性减弱，酸性增强。'}
 }
})

const precipitate=[
 [['Mg(OH)₂ + 2H⁺ → Mg²⁺ + 2H₂O','Mg²⁺','可与酸反应'],['未发生明显反应','Mg(OH)₂','难溶于过量强碱溶液']],
 [['Al(OH)₃ + 3H⁺ → Al³⁺ + 3H₂O','Al³⁺','可与酸反应'],['Al(OH)₃ + OH⁻ → [Al(OH)₄]⁻','[Al(OH)₄]⁻','也可与强碱反应']]
]
add('213','amphoteric','两种白色沉淀的去向',24,'两性 氢氧化铝 氢氧化镁 离子方程式 四羟基合铝酸根',{
 task:'在同一试剂条件下切换两种白色沉淀，再改变试剂，找出能区分它们的证据。',pages:[23,24],
 question:'白色沉淀都能被酸溶解，怎样进一步区分它们？',panel:'比较反应记录',
 controls:[select('base','白色沉淀',['Mg(OH)₂','Al(OH)₃']),select('alkali','过量试剂',['盐酸','NaOH 溶液']),select('end','过程',['反应前','反应后'])],
 initial:{base:1,alkali:1,end:1},source:'第 24 页。示意图只追踪含镁或铝的微粒，省略旁观离子和水分子。白色颗粒示意沉淀。',
 view:({base,alkali,end})=>{
   const [eq,formula,detail]=precipitate[base][alkali],dissolve=base||!alkali,sol=end&&dissolve
   const c=alkali?blue:ochre
   let art=box(14,7,732,61,pale,13)+text(380,48,end?eq:'先预测白色沉淀是否消失',25,ink,true)
   art+=box(60,144,284,137,'#ddf0f7',6)+path('M60 89V268Q60 281 75 281H329Q344 281 344 268V89','none','#7297aa',3)
   art+=pop(sol?times(6,j=>tag(110+j%3*94,180+Math.floor(j/3)*60,formula,c,white,88,37,16)):times(18,j=>dot(79+(j%9)*30+(j<9?0:6),269-Math.floor(j/9)*17,10,white,'#a5bdc9',1.3)))
   art+=tag(201,111,end?(alkali?'强碱过量':'强酸过量'):'白色沉淀',end?c:muted,end?alkali?sky:cream:pale,198,44,20)
   art+=text(546,135,base?'Al(OH)₃':'Mg(OH)₂',27,ink,true)+arrow(430,180,662,180,c,3,end)+box(483,157,126,45,white,6)+text(546,188,alkali?'OH⁻':'H⁺',24,c,true)+
     text(546,236,end?(dissolve?'沉淀消失':'沉淀仍在'):'加入后会怎样？',24,ink,true)+text(546,279,end?detail:'切换到反应后',20,muted)
   return {art,stats:[['初始物质',base?'Al(OH)₃':'Mg(OH)₂'],['反应环境',alkali?'强碱性':'强酸性'],['最终含金属微粒',end?formula:'待预测']],
     tip:'氢氧化铝表现两性。在过量氢氧化钠溶液中，铝以四羟基合铝酸根 [Al(OH)₄]⁻ 形式存在。'}
 }
})


add('21P','partition','两种溶剂间的分配',34,'萃取 分液 富集 分离 海带提碘 海水提溴 分配比',{
 task:'保持两相总体积和浓度比不变，改变 B 相的分份数，比较溶质剩余比例。',pages:[34,35],
 question:'两种溶剂互不相溶，溶质会全部转到另一相吗？',panel:'比较分配模型',
 controls:[select('ratio','平衡时的浓度比 B 相 / A 相',['1','2','5','10'],4),select('parts','B 相总体积与 A 相相同，均分为',['1 份','2 份','3 份','4 份'],4),select('show','图示内容',['溶质占比','计算过程'])],
 initial:{ratio:2,parts:1},source:'第 34 页“萃取与分液”的拓展模型。比例为假设值，忽略体积变化和化学反应，每份 B 相起初均不含溶质。',
 view:({ratio,parts,show})=>{
   const k=[1,2,5,10][ratio],n=parts+1,p=n/(n+k),r=p**n
   let art=tag(213,28,'留在 A 相的溶质',blue,sky,238,41,20)+tag(547,28,'转到 B 相的溶质',teal,mint,238,41,20)
   if(!show){
     const row=(i,f)=>{
       const y=88+54*i
       return text(92,y+6,i?'第 '+i+' 份后':'起始',19,muted,true)+box(165,y-15,413,30,teal,3)+box(165,y-15,413*f,30,blue,3)+text(670,y+6,(100*f).toFixed(1)+'%',20,blue,true)
     }
     art+=row(0,1)+times(n,i=>row(i+1,p**(i+1)))
     if(n<4)art+=text(380,295,'右侧百分数表示 A 相中所余溶质占起始总量的比例。',19,muted)
   }else{
     art+=box(23,70,714,223,pale,17)+text(380,116,'每份 B 相体积为 A 相体积的 1/'+n,23,ink,true)+
       text(380,167,'平衡后，B、A 两相中溶质质量之比为 '+k+' ∶ '+n,22,ink,true)+
       text(380,216,'每次留下上一次的 '+n+' / ('+n+' + '+k+') ≈ '+(100*p).toFixed(1)+'%',22,blue,true)+
       text(380,266,'共 '+n+' 次后，A 相余量占起始总量的 '+(r*100).toFixed(1)+'%',22,teal,true)
   }
   return {art,stats:[['累计转移',((1-r)*100).toFixed(1)+'%'],['留在 A 相',(r*100).toFixed(1)+'%'],['若只分配一次，转移',(100*k/(1+k)).toFixed(1)+'%']],
     tip:'固定溶剂总量，比较不同份数。平衡时的浓度比固定，两相中溶质总量的比值还与体积有关。'}
 }
})


// 第 2 章　化学键与化学反应规律
add('221','water','水的汽化与分解',45,'化学键 分子间作用力 共价键 水分子 汽化 分解',{
 task:'切换汽化与分解，播放后突出化学键，判断水分子在两种变化中是否保留。',pages:[44,45],
 question:'水变成气体时，水分子中的化学键一定会断裂吗？',panel:'跟踪同一批原子',
 controls:[select('reaction','选择变化',['汽化','分解']),slide('i','图示进度',0,100,2,v=>v+'%'),select('mark','显示方式',['标明元素','突出化学键'])],
 initial:{i:0,reaction:1},play:['i',70],source:'第 45 页。只示意变化前后原子的组合与键的变化，过程已简化，不表示实际反应途径、轨迹和时间。',
 view:({reaction,i,mark})=>{
   const t=i/100,u=t*t*(3-2*t),paint=(a,b,r)=>a+(b-a)*r
   const start=[[285,181],[239,145],[331,145],[475,181],[429,145],[521,145]]
   const end=reaction?[[346,178],[118,158],[174,158],[414,178],[586,158],[642,158]]:
       start.map(([x,y],j)=>[x+(j<3?-145:145),y+(j<3?38:-38)])
   const p=start.map(([x,y],j)=>[paint(x,end[j][0],u),paint(y,end[j][1],u)-(reaction&&j%3!==0?47*Math.sin(Math.PI*u):0)])
   const bond=(a,b,c,w=6,dy=0)=>line(p[a][0],p[a][1]+dy,p[b][0],p[b][1]+dy,mark?c:muted,mark?w+2:w)
   const old=reaction?Math.max(0,1-u*3):1,fresh=reaction?Math.max(0,3*u-2):0
   let art=tag(380,39,reaction?'通电　2H₂O → 2H₂↑ + O₂↑':'H₂O（液态） → H₂O（气态）',teal,mint,411,52,24)
   art+=`<g opacity="${old}">${[1,2,4,5].map(j=>bond(j,j<3?0:3,ochre)).join('')}</g>`
   art+=`<g opacity="${fresh}">${bond(0,3,teal,5,7)+bond(0,3,teal,5,-7)+bond(1,2,teal)+bond(4,5,teal)}</g>`
   art+=times(6,j=>{
     const h=j%3!==0
     return bead(...p[j],h?'H':'O',h?blue:rose,h?20:27)
   })
   const conclusion=reaction?(u<.32?'观察 4 个 O—H 键':u>.68?'形成 2 个 H—H 键和 1 个 O＝O 双键':'比较原子数与原子重新组合的方式'):'水分子之间的距离增大，分子内 O—H 键保留。'
   art+=text(380,295,conclusion,23,ink,true)
   return {art,stats:[['H 原子数',4],['O 原子数',2],['变化类型',reaction?'化学变化':'物理变化'],['有无新物质',reaction?'有':'无']],
     tip:reaction?'水分解时旧化学键断裂，新化学键形成，原子的种类和数目不变。图中的孤立原子仅便于计数。':'汽化主要克服水分子间的相互作用。水分子在气相中仍含氢、氧原子间的共价键。'}
 }
})

add('222','bondenergy','断键与成键的能量收支',52,'能量变化 断键 成键 吸热反应 放热反应 水蒸气',{
 task:'分别核算断键吸收和成键释放的能量，再颠倒反应方向，比较净能量变化。',pages:[51,52],
 question:'断键需要吸收能量，为什么整个反应还能放热？',panel:'切换能量收支',
 controls:[select('reverse','反应方向',['生成水蒸气','水蒸气分解']),slide('n','水蒸气的物质的量',1,4,1,v=>v+' mol'),select('show','核算步骤',['断键','成键','求差'],3)],
 initial:{show:2},play:['show',2500],source:'按第 52 页给出的断键、成键数据估算。两段箭头用于能量核算，不代表反应实际经过游离原子。',
 view:({reverse,n,show})=>{
   const q=n*(reverse?930:685),r=n*(reverse?685:930),y1=reverse?262:206,y2=reverse?206:262
   const names=['H₂ 与 O₂','H₂O(g)']
   const formula=[n*436+' + '+n*249+' = '+685*n+' kJ',n+' × 930 = '+n*930+' kJ']
   let art=arrow(57,299,57,25,muted,2)+text(91,36,'能量',19,muted,true)+line(91,y1,225,y1,ink,4)+text(158,y1+35,names[reverse],22,ink,true)
   art+=line(308,59,452,59,ink,4)+text(380,38,'气态原子',21,ink,true)+arrow(221,y1-7,307,64,ochre,4,true)
   art+=text(166,96,'断键吸热',21,ochre,true)+text(166,129,formula[reverse],19,ochre,true)
   if(show>=1)art+=pop(line(531,y2,714,y2,ink,4)+text(622,y2+35,names[1-reverse],22,ink,true)+arrow(455,63,534,y2-5,teal,4,true)+text(610,96,'成键放热',21,teal,true)+text(610,129,formula[1-reverse],19,teal,true))
   if(show===2)art+=pop(line(229,y1,371,y1,muted,2,dash)+line(391,y2,526,y2,muted,2,dash)+arrow(380,y1,380,y2,reverse?ochre:teal,4)+tag(380,173,(reverse?'净吸热 ':'净放热 ')+245*n+' kJ',reverse?ochre:teal,reverse?cream:mint,196,45,21))
   return {art,stats:[['断键吸收',q+' kJ'],['成键释放',show?r+' kJ':'待计算'],['反应能量变化',show===2?signed(q-r)+' kJ':'待计算']],
     tip:reverse?'逆向考虑同一过程，吸收与释放的能量互换。用吸收量减去释放量，得到正值，反应吸热。':
     '每生成 1 mol 水蒸气，断键约吸热 685 kJ，成键约放热 930 kJ。作差得负值，反应放热。'}
 }
})

const series=[[1,.8,.67,.57,.5,.5,.5],[1,.6,.5,.5,.5,.5,.5],[1,.4,.25,.2,.2,.2,.2]]
add('223','rate','从浓度曲线求平均速率',61,'化学反应速率 可逆反应 平衡状态 催化剂 浓度 时间',{
 task:'选取相同终点，比较最近十分钟与从起点算起的平均速率，再换组读图。',pages:[60,61,75],
 question:'两组实验最终浓度一样，到达平台的快慢也一样吗？',panel:'选取一段时间',
 controls:[select('group','反应 2A ⇌ B + C',['实验 1','实验 2','实验 3'],3),slide('i','终点时刻',1,6,1,v=>v*10+' min'),select('period','计算区间',['最近 10 min','从起点算起'])],
 initial:{i:2},play:['i',1700],source:'速率定义见第 61 页，数据取自第 75 页第 11 题。折线仅连接采样点，v(A) 的单位为 mol·L⁻¹·min⁻¹。',
 view:({group,i,period})=>{
   const data=series[group],s=period?0:i-1,dc=data[s]-data[i],rate=dc/(10*(i-s))
   const X=k=>85+100*k,Y=c=>261-190*c,clr=k=>[teal,blue,ochre][k]
   let art=text(83,22,'c(A) / (mol·L⁻¹)',18,ink,true)+times(3,k=>selectable('group',k,'实验 '+(k+1),tag(269+181*k,27,(k+1)+'　'+(k===2?'820 ℃':'800 ℃'),group===k?white:clr(k),group===k?clr(k):pale,160,40,19)))
   art+=box(X(s),59,X(i)-X(s),202,'#e0f4ee',3)
   art+=times(6,k=>gridLine(73,Y(k*.2),637,(k*.2).toFixed(1)))
   art+=times(7,k=>text(X(k),293,k*10,19,i===k?teal:muted,i===k))+text(741,294,'min',16,muted)
   art+=times(3,j=>{
     const k=(j+group+1)%3,a=series[k],sel=group===k,c=clr(k)
     return path(a.map((r,b)=>(b?'L':'M')+X(b)+' '+Y(r)).join(' '),'none',c,sel?3.8:2.4,sel?'':dash)+times(7,b=>dot(X(b),Y(a[b]),sel?5.5:3.6,c,white,1))
   })
   art+=path(`M${X(s)} ${Y(data[s])}H${X(i)}V${Y(data[i])}`,'none',ink,2,dash)
   art+=[s,i].map((b,k)=>{
     const y=Y(data[b])
     return dot(X(b),y,9,white,clr(group),4)+tag(X(b),k?y+28:y-24,data[b].toFixed(2),ink,white,68,33,18)
   }).join('')
   art+=times(6,k=>selectable('i',k+1,(k+1)*10+' min',box(X(k+1)-43,49,86,255,'transparent')))
   return {art,stats:[['平均速率 v(A)',fmt(rate,5)],['浓度减少量',dc.toFixed(2)+' mol·L⁻¹'],['时间间隔',10*(i-s)+' min']],
     tip:!dc?'浓度保持不变时，按浓度变化求得的净速率为零。达到动态平衡时，正、逆反应仍以相等速率进行。':
       group===2?'实验 3 的平台浓度更低。比较三组数据时应同时看温度、浓度变化快慢和最终平台高度。':
       '用 A 的浓度减少量除以时间间隔。实验 1 和 2 的温度、初始浓度和平台高度都相同，实验 2 更早到达平台。'}
 }
})


const fuels=[['A','最少','较多',11.3,41.7],['B','居中','最多',24.3,45.7],['C','最多','最少',35.1,17.2]]
add('22P','fuel','读懂车用燃料的能量图',70,'燃烧 燃点 能量变化 车用燃料 放热反应',{
 task:'切换三种可燃物，分别比较达到燃点与燃烧放热所对应的能量高差。',pages:[69,70],
 question:'容易点燃和燃烧时放热多，能从同一段高差读出吗？',panel:'比较三种燃料',
 controls:[select('i','选取可燃物',['A','B','C'],3),select('mode','突出图中的一段能量差',['达到燃点','燃烧放热'])],
 play:['i',2100],source:'按图 2-4-3 重绘，纵向表示能量。只按教材图示进行定性比较，图中没有给出每千克燃料的数据。',
 view:({i,mode})=>{
   const [s,heat,release]=fuels[i]
   let art=times(3,j=>{
     const [n,a,b,h,r]=fuels[j],x=130+j*250,y=250-r*2.55,high=y-h*2.55
     const c=mode?teal:ochre,active=j===i
     return selectable('i',j,'可燃物 '+n,box(x-118,5,236,309,active?mode?mint:cream:pale,14,active?c:faint)+
      text(x,38,'可燃物 '+n,22,active?c:ink,true)+
      line(x-91,y,x-27,y,ink,3.5)+line(x-11,high,x+44,high,ochre,3.5,dash)+line(x+35,250,x+92,250,teal,3.5)+
      path(`M${x-27} ${y}L${x-11} ${high}M${x+44} ${high}L${x+66} 250`,'none',muted,1.8,dash)+line(x-27,y,x+35,250,muted,1.8)+
      text(x-60,y-12,'反应物',17,ink,true)+text(x+62,276,'生成物',17,teal,true)+
      (mode?arrow(x-62,y+5,x-62,250,c,4,active)+line(x-60,250,x+30,250,c,1.4,dash):arrow(x+78,y,x+78,high,c,4,active)+line(x-21,y,x+78,y,c,1.4,dash)+line(x+45,high,x+78,high,c,1.4,dash))+
      text(x,302,mode?'释放能量'+b:'需吸热'+a,19,c,true))
   })
   return {art,stats:[['所选燃料',s],['达到燃点需吸热',heat],['图示放热量',release]],
     tip:mode?'比较起始反应物与最终生成物之间的能量差。选燃料还要考虑储运安全、来源、价格与排放。':'比较反应物能量线到燃点虚线的高差。A 对应的差值最小，仍需综合考虑放热量和实际使用条件。'}
 }
})

const catalytic=[
 ['一氧化碳','CO','CO₂','2CO + O₂ → 2CO₂','碳','+2','+4','一氧化碳中碳元素化合价升高。催化净化减少一氧化碳，生成的二氧化碳仍有温室效应。'],
 ['碳氢化合物','C₂H₄','CO₂ 和 H₂O','C₂H₄ + 3O₂ → 2CO₂ + 2H₂O','碳','−2','+4','以乙烯为例，碳与氢元素分别进入二氧化碳和水中。尾气的实际组成更复杂，净化效果也受条件影响。'],
 ['氮氧化物','NO','N₂','2NO + 2CO → N₂ + 2CO₂','氮','+2','0','以 NO 为例，氮元素化合价降低，CO 中碳元素化合价升高。一个反应可以同时减少两种污染物。']
]
add('22P','exhaust','三元催化器中的元素去向',71,'三元催化器 汽车尾气 氧化还原反应 氮氧化物 碳氢化合物 一氧化碳',{
 task:'逐一追踪一氧化碳、乙烯和一氧化氮，核对反应示例中碳、氮两种元素的去向。',pages:[70,71],
 question:'催化净化能同时减少哪三类污染物？它们去了哪里？',panel:'跟踪目标元素',
 controls:[select('i','追踪有代表性的成分',['CO','C₂H₄','NO'],3),select('show','选择观察层次',['元素去向','反应示例'])],
 initial:{i:2},play:['i',3200],source:'依据第 70—71 页图 2-4-4，代表性反应仅说明物质转化。催化剂位于载体上，转化受实际工况影响。',
 view:({i,show})=>{
   const [kind,a,b,eq,e,v,w,tip]=catalytic[i]
   let art=text(116,37,'尾气成分',21,muted,true)+text(380,37,'催化区域',21,ink,true)+text(644,37,'主要去向',21,muted,true)
   art+=box(278,57,204,164,'#eaf0f5',16,'#aec1d0',2)+times(7,k=>box(301+k*24,70,13,138,'#c1d1de',6))
   art+=times(3,j=>{
     const [,s,t]=catalytic[j],y=85+54*j,c=j===i?teal:muted
     return selectable('i',j,s,tag(116,y,s,j===i?white:muted,j===i?teal:pale,169,44,22)+arrow(211,y,548,y,c,j===i?4.3:2,j===i)+tag(644,y,t,c,j===i?mint:pale,183,44,21))
   })
   art+=pop(box(69,245,622,66,pale,15)+text(380,287,show?eq:a+' 中'+e+'元素的化合价　'+v+' → '+w,24,ink,true))
   return {art,stats:[['追踪成分',a],['主要去向',b],['该元素的变化',i===2?'被还原':'被氧化']],tip}
 }
})


// 第 3 章　简单的有机化合物
const skeletons=[
 [[[199,222],[380,222],[561,222]],[[0,1],[1,2]]],
 [[[116,222],[292,222],[468,222],[644,222]],[[0,1],[1,2],[2,3]]],
 [[[199,159],[380,159],[561,159],[380,268]],[[0,1],[1,2],[1,3]]]
]
add('231','isomers','移动一个甲基辨异构',90,'同分异构体 正丁烷 异丁烷 戊烷 碳骨架 结构简式',{
 task:'在同一碳骨架的不同位置接上一个甲基，数出氢原子，辨认重复的连接方式。',pages:[89,90],
 question:'把甲基换到另一个碳上，得到的一定是新分子吗？',panel:'重排碳骨架',
 controls:[select('base','起始碳骨架',['三碳直链','四碳直链','四碳支链'],3),select('pos','用甲基替换哪处的一个氢',['①','②','③','④'],4),select('show','碳上氢原子数',['自己数','显示'])],
 initial:{base:1,pos:1,show:1},
 disabled:({base},key,v)=>key==='pos'&&v>=skeletons[base][0].length,
 change:s=>{if(s.pos>=skeletons[s.base][0].length)s.pos=0},
 source:'图 3-1-14、图 3-1-15。编号只为选位，表示碳原子之间的连接关系，不表示空间键角或化学反应。',
 view:({base,pos,show})=>{
   const [coords,edges]=skeletons[base],n=coords.length
   const [x,y]=coords[pos]
   const points=[...coords,base===2&&pos===3?[561,268]:[x,base===2?50:88]]
   const bonds=[...edges,[pos,n]],degree=points.map((_,j)=>bonds.filter(e=>e.includes(j)).length)
   const order=Math.max(...degree),name=(n===3?['正丁烷','异丁烷']:['正戊烷','异戊烷','新戊烷'])[order-2]
   let art=bonds.map(([j,k])=>line(...points[j],...points[k],k===n?teal:muted,5)).join('')
   art+=times(n+1,j=>{
     const [cx,cy]=points[j],c=j===n?teal:j===pos?blue:ink
     const piece=box(cx-50,cy-32,100,64,j===n?mint:j===pos?sky:pale,12,j===n?teal:j===pos?blue:faint,2.2)+
       text(cx,cy+9,show?['','CH₃','CH₂','CH','C'][degree[j]]:'C',26,c,true)
     return j===n?pop(piece):selectable('pos',j,'碳 '+(j+1),piece+dot(cx-47,cy-30,16,white,c,1.8)+text(cx-47,cy-24,j+1,17,c,true))
   })
   if(base!==2)art+=text(380,303,'浅绿色是新接入的甲基，点击任一编号碳原子可换位。',19,muted)
   return {art,stats:[['分子式',n===3?'C₄H₁₀':'C₅H₁₂'],['最长碳链',n+3-order+' 个碳'],['异构体名称',show?name:'待判断']],
     tip:degree[pos]===4?'中心碳与其他四个碳直接相连，不再连氢。四个末端等价，任意旋转骨架都不改变碳与碳的连接关系。':
       '按碳的四价补氢，再找最长碳链。链的方向和画法可以不同，关键是碳原子的连接关系。'}
 }
})

const fractions=[
 ['石油气','气体燃料','塔顶','较低','石油气在常温、常压下主要为气体，组成中含碳原子数较少的烃。'],
 ['汽油','汽车燃料','上部','较低','汽油是多种烃的混合物，包含一定的沸点范围，不能用单一的分子式代表。'],
 ['煤油','航空燃料','中上部','居中','煤油在汽油下方引出。图中表示典型用途，不同等级燃料还需进一步处理。'],
 ['柴油','柴油机燃料','中下部','居中','柴油比汽油在更靠下的位置引出。相较于汽油，其组分的沸点总体更高。'],
 ['石蜡油、润滑油','润滑等用途','下部','较高','图中润滑油所在位置偏下，所含烃的沸点总体比汽油高。各馏分都可能含多种烃。'],
 ['重油等','道路材料等','塔底','较高','重油等是较难挥发的重质组分，教材列举沥青等作为用途示例。']
]
add('232','tower','分馏塔中的石油组分',95,'石油 分馏 沸点 馏分 燃料 混合物',{
 task:'沿塔顶到塔底移动滑条，配对各馏分的名称和用途，解释分馏的依据。',pages:[95],
 question:'汽油和柴油从不同高度引出，依据的是哪种性质？',panel:'观察分馏塔',
 controls:[slide('i','由塔顶到塔底',0,5,1,v=>fractions[v][0]),select('mode','右侧标注',['馏分名称','典型用途'])],
 initial:{i:1},play:['i',2400],source:'按图 3-2-6 改绘。位置和色带只示意相对高低。分馏利用沸点差异，各馏分通常仍是混合物。',
 view:({i,mode})=>{
   const [name,use,loc,bp,tip]=fractions[i]
   let art=box(149,9,175,302,pale,41,'#668ca3',3)
   art+=text(75,42,'较冷',21,blue,true)+text(75,298,'较热',21,ochre,true)+arrow(75,63,75,258,muted,3)+text(37,164,'升温',19,muted,true)
   art+=times(6,j=>{
     const y=35+50*j,active=i===j
     const inkColor=['#3776a8','#368796','#418875','#9a8238','#b87137','#a2522a'][j]
     return box(165,y-17,142,34,inkColor,11)+line(182,y+13,295,y+13,'#ffffff88',2)+
       (active?arrow(236,y+10,236,y-11,white,3):'')+
       selectable('i',j,fractions[j][0],
         box(326,y-22,417,44,'transparent')+
         arrow(324,y,448,y,active?teal:'#a1b7c5',active?5:3,active)+
         box(459,y-21,264,42,active?teal:pale,11)+text(591,y+7,fractions[j][mode],21,active?white:ink,true))
   })
   return {art,stats:[['所选馏分',name],['所在位置',loc],['相对沸点',bp]],tip}
 }
})


const sugars=[
 ['葡萄糖','单糖','C₆H₁₂O₆','不再水解为更小的糖分子','葡萄糖属于单糖。判断糖的类别要看它能否继续水解为更小的糖分子。'],
 ['蔗糖','双糖','C₁₂H₂₂O₁₁','1 mol 葡萄糖和 1 mol 果糖','蔗糖和麦芽糖分子式相同，但结构不同。比较两者完全水解所得到的单糖种类。'],
 ['麦芽糖','双糖','C₁₂H₂₂O₁₁','2 mol 葡萄糖','1 mol 麦芽糖水解生成 2 mol 葡萄糖。别把双糖中相连的两个结构单元看成游离的葡萄糖分子。'],
 ['淀粉','多糖','(C₆H₁₀O₅)ₙ','n mol 葡萄糖','淀粉可逐步水解为葡萄糖。图中仅展示聚合物局部，实际结构还可能存在支链。'],
 ['纤维素','多糖','(C₆H₁₀O₅)ₙ','n mol 葡萄糖','纤维素与淀粉的连接方式不同，人体自身缺乏分解纤维素的消化酶。两者的 n 也未必相同。']
]
add('233','sugars','糖类水解后的单元',114,'糖类 单糖 双糖 多糖 水解 葡萄糖 淀粉 纤维素 蔗糖 麦芽糖',{
 task:'先看糖的组成单元，再切换到水解结果，比较蔗糖和麦芽糖所得的单糖。',pages:[113,114,115,116],
 question:'完全水解后，哪些糖能得到同一种单糖？',panel:'追踪组成单元',
 controls:[select('i','选择 1 mol 糖',sugars.map(s=>s[0]),3),select('show','比较组成',['水解前','看结果'])],
 initial:{i:1},source:'第 114—116 页。按适宜条件下完全水解比较。多糖仅示局部，方块和连线不表示实际构型。',
 view:({i,show})=>{
   const [name,type,formula,product,tip]=sugars[i],n=i===0?1:i<=2?2:5
   const free=show||i===0,w=free?129:109
   let art=tag(380,37,name+'　'+formula,ink,pale,372,53,24)
   if(!free)art+=line(380-w*(n-1)/2,149,380+w*(n-1)/2,149,ink,5)
   if(n===5)art+=text(42,156,'…',22,muted,true)+text(718,156,'…',22,muted,true)
   art+=pop(times(n,k=>{
     const x=380+(k-(n-1)/2)*w,fructose=i===1&&k===1,c=fructose?ochre:teal
     return box(x-45,106,90,86,fructose?cream:mint,free?35:12,c,2)+
       text(x,free?156:144,fructose?'果糖':'葡萄糖',21,c,true)+(free?'':text(x,172,'残基',17,c))
   }))
   art+=text(380,241,free&&i!==0?'完全水解后所得单糖':'观察组成与连接关系',18,muted)+text(380,291,show?product:'预测能否继续水解，并写出可能的单糖。',23,ink,true)
   return {art,stats:[['糖类',name],['分类',type],['每分子所含单糖单元',i>2?'n 个':n+' 个']],tip}
 }
})

const nutrition=[['蛋白质',3.6,18,teal],['脂肪',1.3,39.3,ochre],['糖类',5.7,17.2,blue]]
add('233','milk','一盒牛奶的能量估算',117,'营养成分表 牛奶 蛋白质 糖类 油脂 能量 营养物质',{
 task:'改变牛奶体积，切换质量与能量两种条形图，找出贡献能量最多的营养物质。',pages:[117,129],
 question:'标签上写的是每 100 mL，整盒牛奶能提供多少能量？',panel:'读取一份营养标签',
 controls:[slide('ml','取用体积',50,500,50,v=>v+' mL'),select('mode','条形长度表示',['所含质量','放出能量']),select('i','查看换算',['蛋白质','脂肪','糖类'],3)],
 initial:{ml:250,mode:1},source:'第 129 页第 15 题的牛奶标签，按第 117 页图 3-3-10 的放热数据估算。各项均为题中给定的近似值。',
 view:({ml,mode,i})=>{
   const n=ml/100,amount=nutrition.map(([,g,e])=>n*g*(mode?e:1)),unit=mode?' kJ':' g'
   const [name,g,e,c]=nutrition[i],total=nutrition.reduce((v,[,g,e])=>v+n*g*e,0)
   let art=text(116,32,'每 100 mL',18,muted,true)+text(471,32,ml+' mL 中的'+(mode?'能量':'质量'),19,ink,true)
   art+=times(3,k=>{
     const [s,q,,color]=nutrition[k],y=78+57*k
     return selectable('i',k,s,box(22,y-25,716,50,k===i?pale:'transparent',10)+text(79,y+7,s,20,color,true)+text(166,y+7,q+' g',20,ink,true)+
       box(242,y-12,337,24,'#eaf0f3',7)+box(242,y-12,337*amount[k]/(mode?500:30),24,color,7)+text(655,y+7,(mode?tenths(amount[k]):fmt(amount[k],2))+unit,21,color,true))
   })
   art+=tag(380,276,name+'　'+g+' g × '+fmt(n)+' × '+e.toFixed(1)+' kJ/g ≈ '+tenths(n*g*e)+' kJ',c,pale,676,56,22)
   return {art,stats:[['估算总能量','≈ '+tenths(total)+' kJ'],['钙',fmt(105*n)+' mg'],['钠',fmt(53*n)+' mg']],
     tip:'按体积换算各营养素的质量，再乘每克对应的能量。三项相加估算总能量。钙、钠的标签单位是毫克，不计入本题的能量总和。'}
 }
})

const evidence=[
 ['酒精度先升高，随后在相近水平波动。',1,'图中酒精度先明显升高，后段只有较小波动。这一结论描述的是整体趋势。'],
 ['pH 总体下降，说明样品酸性在增强。',1,'在教材给出的酸性范围内，pH 越小，酸性越强。局部持平不影响对总体趋势的描述。'],
 ['由 pH 下降可唯一确定新生成的酸。',0,'pH 反映溶液的酸碱性。要确定是哪种酸，还需提供能够区分具体物质的证据。'],
 ['酒精度趋稳，说明所有化学变化都停止了。',0,'单个指标趋稳不能说明所有反应停止。注意酒精度变化趋缓后，pH 的趋势仍在改变。']
]
add('23P','evidence','从米酒资料中区分事实与推断',124,'自制米酒 证据推理 酒精度 酸碱性 pH 变化趋势',{
 task:'对照两条曲线，逐条判断哪些说法有资料支持，哪些说法还需要其他证据。',pages:[124],
 question:'仅凭酒精度和 pH 的曲线，哪些结论能得到支持？',panel:'判断证据是否充分',
 controls:[select('i','换一道判断题',['趋势','酸性','物质','变化'],4),select('answer','提交判断',['支持','证据不足','待判断'],3)],
 initial:{i:2,answer:2},change:(s,k)=>{if(k==='i')s.answer=2},source:'图 3-4-2 的定性趋势。两图纵轴含义不同，没有共同数值刻度，仅用于判断变化方向。',
 view:({i,answer})=>{
   const [claim,ok,tip]=evidence[i],judged=answer!==2,right=answer===1-ok
   let art=box(12,5,736,65,pale,14)+text(380,46,claim,24,ink,true)
   art+=times(2,k=>{
     const x=56+376*k,c=k?ochre:teal
     return text(x+130,111,k?'pH':'酒精度',22,c,true)+arrow(x,262,x,116,muted,2)+arrow(x,262,x+292,262,muted,2)+
       path(k?'M445 145L498 145L551 150Q605 158 647 202L703 235':'M68 243L107 220L135 207L161 190L194 166L225 149L255 133L279 135L308 134L330 132','none',c,5)+
       text(x+144,302,'记录顺序',18,muted)
   })
   return {art,stats:[['判断',judged?(right?'判断正确':'再看证据'):'等待选择'],['图中依据',['总体变化','pH 方向','物质鉴别','指标含义'][i]],['证据能否支持',judged?(ok?'支持':'证据不足'):'待判断']],
     tip:judged?tip:'先用自己的话描述两条曲线，再判断题干是否超出了图中证据。选择另一题可继续辨析。'}
 }
})


// 补充探究按独立课堂任务收录，目录按教材页码排序。
add('113','dilution','取样与稀释中的守恒量',29,'物质的量浓度 稀释 溶液配制 容量瓶 取样 氯化钠 溶质守恒',{
 task:'先改变取样体积，再改变最终体积，分别找出浓度不变和溶质的量不变的环节。',pages:[27,28,29],
 question:'从原液取出一部分再稀释，哪个阶段的溶质总量不变？',panel:'比较取样与定容',
 controls:[slide('v','取用原液体积',10,100,10,v=>v+' mL'),select('target','稀释后的总体积 / mL',['100','250','500','1000'],4),select('mode','强调守恒关系',['物质的量','浓度'])],
 initial:{v:50,target:1},source:'按第 27—29 页 NaCl 溶液改编。每点表示 0.004 mol 溶质，三个框只表示份数，面积不代表体积。',
 view:({v,target,mode})=>{
   const V=[100,250,500,1000][target],n=.4*v/1000,c=.4*v/V
   let art=times(3,j=>{
     const x=118+262*j,count=j===0?10:v/10
     return box(x-105,11,210,209,j===2?mint:pale,14)+text(x,49,['原液','取用部分','定容后'][j],22,ink,true)+
      text(x,86,[100,v,V][j]+' mL',21,j===2?teal:blue,true)+
      times(count,k=>dot(x+(k%5-2)*34,119+32*Math.floor(k/5),11,k<v/10?j===2?teal:blue:'#b1c3cf'))+
      text(x,201,mode?fmt(j<2?.4:c,4)+' mol·L⁻¹':fmt(j?n:.04)+' mol',21,ink,true)
   })
   art+=arrow(228,130,269,130,blue,3,true)+arrow(490,130,531,130,teal,3,true)
   art+=text(380,265,mode?'c₂ = c₁ × V₁ / V₂':'n（取用） = n（定容后）',22,teal,true)+
    text(380,305,mode?'0.4 mol·L⁻¹ × '+v+' / '+V+' = '+fmt(c,4)+' mol·L⁻¹':'0.4 mol·L⁻¹ × '+fmt(v/1000)+' L = '+fmt(n)+' mol',22,ink,true)
   return {art,stats:[['定容后的浓度',fmt(c,4)+' mol·L⁻¹'],['取用 NaCl',fmt(n)+' mol'],['原瓶剩余体积',100-v+' mL']],
     tip:v===V?'取用体积等于目标体积，无需稀释。若目标体积较大，代入公式的是最终溶液体积，不是加入的水的体积。':
      '均匀原液取样时浓度不变，溶质按体积分配。加水稀释时，取出部分的溶质不变，计算使用最终溶液体积。'}
 }
})

valence('121','carbon','碳的价态与物质分类',45,'物质分类 碳 价类二维图 化合价 氧化物 酸 碳酸盐',{
 task:'比较碳酸形成与一氧化碳氧化，分别沿横轴和纵轴读出类别与化合价的变化。',pages:[44,45],
 question:'二氧化碳转化为碳酸与一氧化碳转化为二氧化碳有何不同？',
 element:'碳',cols:['氢化物','单质','氧化物','酸','盐'],rows:[4,2,0,-4],
 nodes:[['CH₄',0,-4],['C',1,0],['CO',2,2],['CO₂',2,4],['H₂CO₃',3,4],['Na₂CO₃',4,4]],
 routes:[
  ['氧化物间',[2,3],'CO 和 CO₂ 都属于氧化物，碳从 +2 价升到 +4 价。物质类别相同，不代表化合价也相同。'],
  ['碳酸形成',[3,4],'CO₂ 与水相互作用可形成碳酸。物质由氧化物变为酸，碳的化合价仍为 +4。'],
  ['酸转为盐',[4,5],'碳酸形成碳酸钠时，碳保持 +4 价。碳酸氢钠也属于盐，在图中与碳酸钠位置相同。'],
  ['由盐放气',[5,4,3],'可用生成碳酸再分解的思路解释碳酸盐与酸反应放出 CO₂。碳的价态保持不变。'],
  ['碳的升价',[1,2,3],'沿 C、CO、CO₂ 依次观察，碳从 0 价到 +2 价，再到 +4 价。图中箭头只追踪选定路径。'],
  ['甲烷氧化',[0,3],'甲烷完全氧化时，碳从 −4 价升到 +4 价。图中没有绘出所有反应物与生成物。']
 ],
 source:'按图 2-1-3 选取代表物质。横轴按类别分列，纵轴仅列典型价态，各档的数值间隔不同。'
})

add('122','mobile','氯化钠何时可以导电',54,'氯化钠 导电性 电离 自由移动的离子 溶液 熔融状态 电解质',{
 task:'对照氯化钠的三种状态，切换外电场，观察离子能否沿一定方向移动。',pages:[53,54,55],
 question:'氯化钠晶体中已经有离子，为什么固态时难以导电？',panel:'追踪离子的移动',
 controls:[select('kind','氯化钠所处状态',['晶体','熔融态','水溶液'],3),select('field','电场条件',['无外电场','有外电场']),slide('i','短时间内的位置变化',0,100,2,v=>v+'%')],
 initial:{kind:2,field:1,i:30},play:['i',62],source:'图 2-2-2、图 2-2-3 的微观解释。位移放大表示，只追踪氯化钠中的离子，忽略水分子与电极反应。',
 view:({kind,field,i})=>{
   const mobile=kind>0,move=mobile&&field,t=i/100
   let art=box(96,43,568,234,kind===2?'#eaf5fc':kind?cream:pale,18)
   art+=text(380,29,field?'电场方向　左 → 右':'未施加外电场',21,ink,true)
   if(field)art+=box(33,72,34,180,rose,12)+box(693,72,34,180,blue,12)+text(50,173,'+',27,white,true)+text(710,173,'−',27,white,true)
   art+=times(24,k=>{
     const row=Math.floor(k/6),col=k%6,na=(col+row)%2===0,sgn=na?1:-1
     const x=380+(col-2.5)*88+(move?sgn*t*19:0)+(mobile?Math.sin(4*t+k*2.2)*4:Math.sin(7*t+k)*1.3)
     const y=161+(row-1.5)*54+(mobile?Math.cos(5*t+k*1.3)*4:Math.sin(7*t+2*k)*1.3)
     return dot(x,y,21,na?blue:teal)+text(x,y+6,na?'Na⁺':'Cl⁻',16,white,true)
   })
   if(move)art+=arrow(288,48,164,48,teal,4,true)+arrow(473,48,597,48,blue,4,true)
   art+=text(380,309,!mobile?'离子在固定位置附近振动':field?'Cl⁻ 向左，Na⁺ 向右，叠加无规则运动':'离子可自由移动，整体无定向迁移',21,ink,true)
   return {art,stats:[['能否导电',mobile?'能':'通常不能'],['是否含离子','是'],['是否有净定向移动',move?'有':'无']],
     tip:!mobile?'氯化钠晶体中的离子不能自由移动。电解质的判断要考虑其熔融状态或水溶液中的导电能力。':
       '熔融或溶于水后，离子可以自由移动。施加外电场后，正负离子向相反方向迁移，共同形成电流。'}
 }
})

const testSets=[
 {target:'SO₄²⁻',reaction:'Ba²⁺ + SO₄²⁻ → BaSO₄↓',probe:'Ba²⁺',rows:[
   ['Na₂SO₄','白色沉淀','白色沉淀','支持含 SO₄²⁻','硫酸钡难溶于水，在稀酸中仍为白色沉淀。结合限定的三种候选物，可支持硫酸根的判断。'],
   ['Na₂CO₃','白色沉淀','无沉淀','不能判为 SO₄²⁻','碳酸钡也呈白色，但碳酸根在酸性条件下会反应。只凭第一条记录无法区分两者。'],
   ['NaCl','无沉淀','无沉淀','未见目标证据','在题设范围内，氯化钠溶液与钡离子没有生成难溶物的条件。']]},
 {target:'Cl⁻',reaction:'Ag⁺ + Cl⁻ → AgCl↓',probe:'Ag⁺',rows:[
   ['NaCl','白色沉淀','白色沉淀','支持含 Cl⁻','氯化银在稀硝酸中不溶。若用含氯离子的酸代替稀硝酸，试剂本身就会引入待检离子。'],
   ['Na₂CO₃','浅黄色沉淀','无沉淀','不能判为 Cl⁻','碳酸银在水中难溶，遇稀硝酸可溶解。检验时既要看沉淀的颜色，也要分辨它在酸中的表现。'],
   ['KNO₃','无沉淀','无沉淀','未见目标证据','在本题候选物中，硝酸钾不与银离子形成沉淀。推断应结合已知的检测条件。']]}
]
function testRecord(x,label,tone){
 const c=label==='白色沉淀'?white:label==='浅黄色沉淀'?'#f9e493':null
 return box(x-118,28,236,201,pale,16)+box(x-53,87,106,77,'#cde4f2',5)+
    path(`M${x-53} 75V157Q${x-53} 168 ${x-41} 168H${x+41}Q${x+53} 168 ${x+53} 157V75`,'none','#6893a7',3)+
    (c?times(22,i=>dot(x-43+i%11*8.5,158-9*Math.floor(i/11),5,c,'#a7bcc9',.55)):'')+
    text(x,207,label,21,tone,true)
}
add('122','ions','白色沉淀足以鉴别离子吗',61,'离子检验 沉淀 硫酸根 氯离子 碳酸根 离子方程式 干扰',{
 task:'选择目标离子，对照三组沉淀记录，先排除干扰再揭晓样品身份。',pages:[61],
 question:'只看到沉淀就能作结论吗？再看酸性条件下的证据。',panel:'核对已有记录',
 controls:[select('set','目标离子',['SO₄²⁻','Cl⁻']),select('sample','选择一组对照记录',['甲','乙','丙'],3),select('answer','是否核对样品身份',['先推断','揭晓'])],
 change:(s,k)=>{if(k!=='answer')s.answer=0},
 source:'据第 61 页设计的单一溶质对照，假设浓度足以观察现象。仅比较记录，省略具体操作，蓝底提示液相。',
 view:({set,sample,answer})=>{
   const {rows,target,probe,reaction}=testSets[set],[name,first,second,claim,tip]=rows[sample]
   let art=testRecord(143,first,blue)+testRecord(617,second,teal)
   art+=text(143,61,set?'加 Ag⁺':'未酸化，含 Ba²⁺',19,ink,true)+text(617,61,set?'再加稀硝酸后':'稀盐酸酸化，再加 Ba²⁺',19,ink,true)
   art+=text(380,79,'候选物',19,muted,true)+times(3,k=>tag(380,116+k*45,rows[k][0],answer&&k===sample?white:ink,answer&&k===sample?teal:pale,149,38,19))
   art+=text(380,281,answer?claim:'能否支持样品中含 '+target+'？',23,ink,true)
   return {art,stats:[['目标离子',target],['对应沉淀',set?'AgCl':'BaSO₄'],['样品',answer?name:'待判断']],
     tip:answer?tip:'目标反应为 '+reaction+'。其他离子也可能形成沉淀。请在候选范围内推断。'}
 }
})


const brine=[
 ['Mg²⁺','OH⁻','Mg(OH)₂','Mg²⁺ + 2OH⁻ → Mg(OH)₂↓','镁离子形成难溶的氢氧化镁。若为充分反应引入过量的氢氧根，后续还需考虑如何除去多余碱。'],
 ['SO₄²⁻','Ba²⁺','BaSO₄','Ba²⁺ + SO₄²⁻ → BaSO₄↓','难溶的硫酸钡可带走硫酸根，但过量的钡离子会成为新杂质。比较“引入的杂质”一项。'],
 ['Ca²⁺','CO₃²⁻','CaCO₃','Ca²⁺ + CO₃²⁻ → CaCO₃↓','利用碳酸钙难溶的性质去除钙离子。若溶液里还有过量钡离子，碳酸根也能与之反应。'],
 ['Ba²⁺','CO₃²⁻','BaCO₃','Ba²⁺ + CO₃²⁻ → BaCO₃↓','这批钡离子来自除硫酸根的试剂。设计顺序时要让碳酸根能够除去过量钡离子，防止引入新杂质。']
]
add('122','brine','精制食盐水中的新杂质',62,'粗食盐水 除杂 精制 沉淀 离子反应 杂质离子',{
 task:'逐个点选杂质离子，找出哪些原有杂质已除去，哪些离子可能是后来引入的。',pages:[61,62,63],
 question:'原来没有的钡离子，为什么也在除杂清单里？',panel:'核对离子的去向',
 controls:[select('i','追踪一种杂质',['Mg²⁺','SO₄²⁻','Ca²⁺','Ba²⁺'],4),select('show','显示证据',['先预测','看反应'])],
 initial:{i:1,show:1},play:['i',3600],source:'据第 62—63 页设计。仅讨论离子间的作用，图中省略其他离子和过量试剂的后续处理。',
 view:({i,show})=>{
   const [metal,ion,solid,eq,tip]=brine[i]
   let art=box(13,6,734,69,pale,15)+text(86,49,'应保留',20,muted,true)+tag(207,40,'Na⁺',teal,mint,101,43,21)+tag(327,40,'Cl⁻',teal,mint,101,43,21)+text(539,48,'原有杂质与新杂质分开记录',17,muted)
   art+=times(4,k=>{
     const x=107+182*k,c=k===3?ochre:blue
     return selectable('i',k,brine[k][0],box(x-78,95,156,98,i===k?c:pale,13)+text(x,129,k===3?'引入的杂质':'原有杂质',18,k===i?white:muted,true)+text(x,171,brine[k][0],24,k===i?white:c,true))
   })
   art+=pop(box(46,219,668,85,show?mint:pale,12)+text(380,272,show?eq:metal+' 与哪种离子可形成难溶物？',23,ink,true))
   return {art,stats:[['需去除',metal],['与之结合',show?ion:'待选择'],['进入沉淀',show?solid:'待判断']],
     tip:show?tip:'考虑教材给出的 OH⁻、CO₃²⁻、Ba²⁺。选择能与目标离子形成难溶物的离子，再追问过量时的影响。'}
 }
})

const ores=[
 ['磁铁矿','Fe₃O₄',3,232,['#293a4e','#536377','#8694a4'],'按化学式计，四氧化三铁中的二价铁与三价铁个数比为 1∶2。不要把铁的平均价态看成每个铁的价态。'],
 ['赤铁矿','Fe₂O₃',2,160,['#8c4532','#b56145','#d39372'],'氧化铁中铁的质量占比为 70%。矿石还可能含有杂质，样品的含铁量随主要成分的含量而变。'],
 ['黄铁矿','FeS₂',1,120,['#8a6d32','#b49753','#ecd291'],'黄铁矿的主要成分为二硫化亚铁。比较矿物含铁量时，分母还要计入硫或氧的质量。']
]
function rock(x,y,k,cs){
 const [dark,mid,light]=cs
 const outline=['M-73 32L-55 -25L-13 -68L54 -34L74 23L20 63L-43 58Z','M-77 22L-43 -13L-51 -37L6 -62L58 -42L79 27L31 55L-37 62Z','M-65 -27L-4 -63L65 -32L69 33L12 65L-63 34Z'][k]
 const facets=[
  ['M-73 32L-13 -68L13 4L-43 58Z','M-13 -68L54 -34L13 4Z','M13 4L74 23L20 63Z'],
  ['M-77 22L-43 -13L-6 12L79 27L31 55L-37 62Z','M-51 -37L6 -62L58 -42L-43 -13Z','M-43 -13L-37 62L-6 12Z'],
  ['M-65 -27L-4 -63L65 -32L6 0Z','M6 0L65 -32L69 33L12 65Z','M-65 -27L6 0L-16 26L-63 34Z']
 ][k]
 return `<g transform="translate(${x} ${y})">${path(outline,dark)+facets.map((d,i)=>path(d,[mid,light,mid][i],'#ffffff40',1.5)).join('')}</g>`
}
add('131','ore','从矿物组成估算含铁量',86,'铁矿石 磁铁矿 赤铁矿 黄铁矿 质量分数 铁元素',{
 task:'比较三种矿物的化学式，再改变矿石纯度，判断相同质量的样品谁含铁更多。',pages:[86],
 question:'三种矿石都含铁，同样质量的样品含铁量相同吗？',panel:'从化学式算含量',
 controls:[select('i','比较矿石',ores.map(o=>o[0]),3),slide('purity','主成分质量分数',50,100,5,v=>v+'%'),select('show','显示的线索',['先看矿物','看化学式'])],
 initial:{purity:90,show:1},source:'按图 3-1-1 选取，外观示意。不能只凭颜色鉴定。假设杂质不含铁，相对原子质量取 Fe 56、O 16、S 32。',
 view:({i,purity,show})=>{
   const [name,formula,atoms,mass,cs,tip]=ores[i],f=atoms*56/mass
   let art=times(3,j=>{
     const x=130+250*j,[n,s,,,colors]=ores[j]
     return selectable('i',j,n,box(x-115,9,230,240,i===j?mint:pale,15,i===j?teal:faint)+text(x,46,n,22,i===j?teal:ink,true)+rock(x,133,j,colors)+text(x,232,show?s:'主要成分？',22,i===j?teal:muted,true))
   })
   art+=text(380,301,show?'100 g 样品含铁　'+purity+' g × ('+atoms+' × 56 / '+mass+') ≈ '+(purity*f).toFixed(1)+' g':'先依据矿物名称写出主要成分，再核对化学式。',22,ink,true)
   return {art,stats:[['每 100 g 样品含铁',show?(purity*f).toFixed(1)+' g':'待估算'],['主成分',show?formula:name],['主成分含铁质量分数',show?(100*f).toFixed(1)+'%':'待判断']],
     tip:show?tip:'按主成分化学式计算铁的质量分数，再乘样品中主成分的质量。猜一猜，主成分纯度相同的三种矿石谁含铁最多？'}
 }
})

const ironEvidence=[
 ['显红色','显红色','检出 Fe³⁺','不能确定','原样显红色说明有 Fe³⁺。即使后续仍显红色，也不能排除原样中同时含有 Fe²⁺。'],
 ['未显红色','显红色','未检出 Fe³⁺','支持有 Fe²⁺','原样没有明显红色，氧化后出现红色。若候选只含两种铁离子且无干扰，这组证据支持原样中含 Fe²⁺。'],
 ['未显红色','未显红色','未检出 Fe³⁺','未检出 Fe²⁺','在题设条件下，两项记录均为阴性。不宜把“未检出”直接解释为任何浓度下都绝对没有铁。']
]
add('131','ferrous','显色证据能区分哪种铁离子',88,'亚铁离子 铁离子 离子检验 硫氰酸钾 显色 氧化 证据',{
 task:'对照同一样品的两份显色记录，先推断能确认哪些铁离子，再检查结论。',pages:[88,89,92],
 question:'显红色能说明含有 Fe³⁺，还能排除 Fe²⁺ 吗？',panel:'比对两份记录',
 controls:[select('i','取自同一样品的两份记录',['甲组','乙组','丙组'],3),select('answer','展开结论',['观察现象','核对推断'])],
 initial:{i:1},change:(s,k)=>{if(k==='i')s.answer=0},
 source:'根据第 88—89 页显色原理设计。假设无干扰且含量达到检出范围。仅显示红色信号，底色与深浅不表示浓度。',
 view:({i,answer})=>{
   const [a,b,yes,ferrous,tip]=ironEvidence[i]
   let art=times(2,j=>{
     const x=191+378*j,r=j?b:a,red=r==='显红色'
     return box(x-178,8,356,233,pale,13)+text(x,46,j?'氧化后显色记录':'原样显色记录',21,ink,true)+
      path(`M${x-49} 75V153A49 34 0 0 0 ${x+49} 153V75`,white,'#8da8bc',3)+
      path(`M${x-45} 109V153A45 30 0 0 0 ${x+45} 153V109Z`,red?'#b92f37':'#dfecef')+
      line(x-30,122,x-30,154,'#ffffff60',8)+text(x,222,r,22,red?rose:muted,true)
   })
   art+=text(380,294,answer?'对原样的判断　'+yes+'，'+(i===0?'Fe²⁺ 情况未定':ferrous):'已知 Fe³⁺ 与 SCN⁻ 反应可使溶液显红色。',23,ink,true)
   return {art,stats:[['原样中的 Fe³⁺',answer?yes:'待判断'],['原样中的 Fe²⁺',answer?ferrous:'待判断']],
     tip:answer?tip:'先看原样有没有明显的红色信号，再看氧化后的另一份记录能否提供新信息。讨论对象限于 Fe²⁺ 和 Fe³⁺。'}
 }
})


add('132','scrubber','烟气脱硫后硫去了哪里',109,'二氧化硫 烟气脱硫 环境保护 亚硫酸钙 硫酸钙 元素守恒',{
 task:'分别改变脱除比例与氧化比例，核对硫原子的总份数，并指出改变价态的部分。',pages:[106,109],
 question:'排出的 SO₂ 减少了，能据此说硫元素消失了吗？',panel:'追踪每一份硫',
 controls:[slide('capture','SO₂ 被脱除的比例',0,100,5,v=>v+'%'),slide('convert','已脱除部分的氧化比例',0,100,5,v=>v+'%'),select('focus','对照依据',['硫的份数','硫的价态'])],
 initial:{capture:80,convert:75},source:'按第 109 页第 11 题简化。以 100 份硫原子为基准，比例均为假设。图中不表示实际设备、操作和工艺参数。',
 view:({capture,convert,focus})=>{
   const so2=100-capture,sulfate=capture*convert/100,sulfite=capture-sulfate
   const entries=[['排出烟气','SO₂',so2,ochre,cream,4],['未继续氧化','CaSO₃',sulfite,blue,sky,4],['已氧化','CaSO₄',sulfate,teal,mint,6]]
   let art=box(36,16,688,63,pale,10)+text(380,58,focus?'SO₂ → CaSO₃ → CaSO₄':'原烟气中 SO₂ 所含硫原子　100 份',24,ink,true)
   let x=36
   art+=entries.map(([title,substance,q,c,b,v],k)=>{
     const center=145+235*k,w=q*6.88
     const bar=box(x,94,w,32,c,2)
     x+=w
     return bar+box(center-108,150,216,159,b,13)+text(center,185,title,20,c,true)+
      text(center,236,substance,28,ink,true)+text(center,282,focus?'硫为 +'+v+' 价':fmt(q)+' 份',22,c,true)
   }).join('')
   return {art,stats:[['仍在气相',fmt(so2)+' 份'],['进入亚硫酸钙',fmt(sulfite)+' 份'],['进入硫酸钙',fmt(sulfate)+' 份']],
     tip:focus?'SO₂ 变为 CaSO₃ 时硫为 +4 价，CaSO₃ 再转化为 CaSO₄ 时硫升到 +6 价。':
     '被脱除的硫进入固体，不再随烟气排出。固定脱除比例，改变后续氧化比例，硫元素的总量保持不变。'}
 }
})

add('133','fountain','喷泉与显色是同一原因吗',117,'喷泉实验 氨气 溶解性 压强差 酚酞 氨水 碱性',{
 task:'先隐藏酚酞，再切换气体模型，分开解释液体上升和溶液变红的原因。',pages:[116,117],
 question:'喷泉的出现和溶液变红，分别提供了什么证据？',panel:'看两种作用',
 controls:[select('gas','气体模型',['氨气','难溶中性气体']),select('indicator','指示剂',['有酚酞','无酚酞']),slide('i','现象进度',0,100,2,v=>v+'%')],
 initial:{i:54},play:['i',70],source:'图 3-3-13 的原理解读。压差和流动只作定性示意，忽略温度等影响。氨气具有刺激性，请勿自行实验。',
 view:({gas,indicator,i})=>{
   const t=i/100,u=gas?0:t,z=Math.min(1,u*4),flow=gas?0:Math.min(z,1-(Math.max(0,u-.8)*4.5))
   const pink=!indicator&&!gas&&i>6,liquid=pink?'#ee9ab9':'#aacfe9',surface=222-u*122
   let art=box(26,13,345,298,pale,18)+box(63,32,271,201,white,15,'#7894a6',3)+
    box(67,surface,263,230-surface,liquid,5)
   art+=times(Math.ceil(18*(1-.9*u)),k=>{
     const x=87+k%6*45+Math.sin(k+i*.11)*4,y=49+Math.floor(k/6)*(surface-65)/3+Math.sin(k+i*.09)*3
     return dot(x,y,5.8,gas?muted:blue)
   })
   art+=line(197,270,197,180,'#7499a8',21)+line(197,270,197,182,'#a5d7ee',12)
   if(flow>.04){
     const h=182-119*flow
     art+=path(`M197 180V${h}`,'none','#7ebce6',9)
     for(const side of [-1,1]){
       art+=path(`M197 ${h}Q${197+40*side} ${h-28} ${197+75*side} ${h+49}`,'none',liquid,5,'class="xb-dash" stroke-dasharray="7 12"')
     }
   }
   art+=text(197,293,'外部液体',19,muted,true)
   const phase=!u?'未见明显喷泉':u>.8?'压差逐渐减小':'外部压强更大'
   art+=tag(561,55,'压强与流动',blue,sky,231,47,21)+text(561,108,phase,23,ink,true)+
      text(561,144,!u?'气相粒子数未明显减少':u>.8?'流动减弱':'水被外界压强推入',19,muted)+
      tag(561,208,'指示剂与酸碱性',teal,mint,231,47,21)+text(561,266,pink?'酚酞显红色':indicator?'无指示剂信号':'未显红色',23,pink?rose:ink,true)
   return {art,stats:[['气体',gas?'难溶中性气体':'氨气'],['流动原因',u?'内外压强差':'无明显压差'],['红色信号',pink?'支持溶液显碱性':'未观察到']],
     tip:gas?'当气体难溶、无其他反应且温度基本不变时，气相粒子数变化很小，难以产生明显喷泉。':
     '氨大量溶于水，气相粒子数减少引起压差。酚酞变红反映氨水显碱性。无酚酞时仍可有喷泉。'}
 }
})

const economy=[
 ['乙烯水合','C₂H₄ + H₂O → C₂H₅OH','乙醇',46,'无',0,'按方程式，反应物中的所有原子都进入乙醇。理论上原子利用率为 100%，仍需考虑实际产率和能耗。'],
 ['酯化反应','CH₃COOH + C₂H₅OH ⇌ CH₃COOC₂H₅ + H₂O','乙酸乙酯',88,'水',18,'指定乙酸乙酯为目标产物。反应物中的部分氢、氧原子进入水，即使完全转化也不能全部进入酯。'],
 ['合成氨','N₂ + 3H₂ ⇌ 2NH₃','氨',34,'无',0,'只生成一种产物时理论原子利用率可以达到 100%。合成氨是可逆反应，实际转化率受平衡等因素限制。'],
 ['石灰石分解','CaCO₃ → CaO + CO₂','氧化钙',56,'二氧化碳',44,'若以氧化钙为目标，碳和一部分氧进入二氧化碳。副产物能否回收也影响整个工艺的资源利用。']
]
add('133','economy','理想的原子利用率与实际产率',122,'原子经济性 原子利用率 绿色化学 产率 质量守恒',{
 task:'切换目标产物并调整假设产率，比较理论原子利用率与实际所得质量。',pages:[122],
 question:'原子利用率为 100%，实际产率也必然为 100% 吗？',panel:'比较理论与实际',
 controls:[select('i','指定目标产物',economy.map(r=>r[0])),slide('percent','假设实际产率',20,100,5,v=>v+'%')],
 initial:{i:2,percent:60},source:'第 122 页绿色化学的拓展。按所列反应的计量关系核算，省略反应条件。实际产率是假设值。',
 view:({i,percent})=>{
   const [,eq,target,main,other,rest,tip]=economy[i],total=main+rest,ae=100*main/total
   let art=box(12,10,736,69,pale,15)+text(380,54,eq,i===1?23:26,ink,true)
   art+=text(52,120,'投入反应物共 '+total+' g',21,ink,true,'start')+text(708,120,'理论质量分配',19,muted,false,'end')+
     box(52,138,656,43,ochre,6)+box(52,138,656*main/total,43,teal,6)+dot(68,218,8,teal)+text(87,225,target+' '+main+' g',21,teal,true,'start')
   if(rest)art+=dot(466,218,8,ochre)+text(485,225,other+' '+rest+' g',21,ochre,true,'start')
   art+=text(380,288,'原子利用率 = '+main+' / '+total+' × 100% '+(Math.abs(Math.round(ae)-ae)<1e-7?'= ':'≈ ')+fmt(ae,1)+'%',23,ink,true)
   return {art,stats:[['原子利用率',fmt(ae,1)+'%'],['目标产物理论质量',main+' g'],['按假设产率所得',fmt(main*percent/100)+' g']],tip}
 }
})


const shellSymbols=['','H','He','Li','Be','B','C','N','O','F','Ne','Na','Mg','Al','Si','P','S','Cl','Ar','K','Ca']
const commonIons={3:[1,'⁺'],8:[-2,'²⁻'],9:[-1,'⁻'],11:[1,'⁺'],12:[2,'²⁺'],13:[3,'³⁺'],16:[-2,'²⁻'],17:[-1,'⁻'],19:[1,'⁺'],20:[2,'²⁺']}
const shellShortcuts=[11,12,13,17]
function shellCounts(e){
 const layers=[]
 for(const cap of [2,8,8,2]){
   const n=Math.min(e,cap)
   if(n)layers.push(n)
   e-=n
 }
 return layers
}
function shellDrawing(x,y,z,e){
 const layers=shellCounts(e)
 return dot(x,y,29,mint,teal,2)+text(x,y+7,'+'+z,21,teal,true)+
    times(layers.length,k=>{
      const r=47+20*k,n=layers[k]
      return dot(x,y,r,'none','#a9bfd1',1.8)+times(n,j=>{
        const a=Math.PI*2*j/n+.21*k
        return dot(x+r*Math.cos(a),y+r*Math.sin(a),6.6,k===layers.length-1?ochre:blue,white,1)
      })
    })
}
add('211','shell','原子得失电子与离子形成',6,'原子结构示意图 电子层 核电荷数 离子形成 最外层电子 原子序数',{
 task:'选取钠和氯，先预测各自得失电子后的排布，再核对核电荷数与电子层数。',pages:[5,6,7,8,10],
 question:'原子得失电子时，原子核和电子层各发生什么变化？',panel:'选择前 20 号元素',
 controls:[slide('z','原子序数',1,20,1,v=>v+'　'+shellSymbols[v]),select('pick','快速比较',shellShortcuts.map(z=>shellSymbols[z]),4),select('show','右侧示意',['先预测','核对'])],
 initial:{z:11,pick:0,show:1},play:['z',2200],change:(s,k)=>{if(k==='pick')s.z=shellShortcuts[s.pick];else s.pick=shellShortcuts.indexOf(s.z)},
 source:'图 1-1-5。圆圈代表能层，电子点只表示数目，不是电子轨道。右侧只列本模型选取的常见单原子离子。',
 view:({z,show})=>{
   const el=shellSymbols[z],layers=shellCounts(z),ion=commonIons[z],d=ion?.[0]??0,e=z-d
   let art=text(153,31,el+' 原子',23,ink,true)+shellDrawing(153,161,z,z)+text(153,307,layers.join('，'),22,ink,true)
   if(show&&ion){
     const c=d>0?ochre:blue
     art+=pop(text(607,31,el+ion[1],26,ink,true)+shellDrawing(607,161,z,e)+text(607,307,shellCounts(e).join('，'),22,ink,true))
     art+=arrow(290,167,470,167,c,4,true)+text(380,137,(d>0?'失去 ':'得到 ')+Math.abs(d)+' e⁻',22,c,true)+text(380,208,'核电荷不变',18,muted)
   }else{
     art+=box(323,51,419,213,pale,13)+text(533,97,show?'中性原子的排布':'先数最外层电子',22,teal,true)+
      text(533,157,show?'共 '+layers.length+' 层，最外层有 '+layers.at(-1)+' 个':ion?'常见离子带几单位电荷？':'各层电子数之和是多少？',22,ink,true)+
      text(533,216,show?'此处不列该元素的离子模型。':'比较变化前后的质子数与电子数。',19,muted)
   }
   return {art,stats:[['核内质子数',z],['原子中电子数',z],['所示离子的电子数',!ion?'—':show?e:'待推断']],
    tip:ion?'电荷数按质子数减去电子数计算。形成单原子离子时，质子数不变，电子数改变。':
      '元素由核内质子数确定。化合物中元素的常见化合价，不一定对应相同电荷的单原子离子。'}
 }
})

const flameData=[
 ['Li','锂','深红','#fa3048','#ff8d75'],['Na','钠','黄','#ffc120','#fff697'],['K','钾','浅紫','#bd86ee','#f5c9ff'],
 ['Ca','钙','砖红','#ed6534','#ffc58c'],['Sr','锶','洋红','#ef165c','#ff7596'],['Ba','钡','黄绿','#b7d649','#effda8'],['Cu','铜','蓝绿','#27bf96','#86f9d5']
]
function flameIcon(x,y,i){
 const [,,,c,core]=flameData[i]
 const outer='M0 0C-27 -8 -34 -39 -20 -65C-15 -74 -9 -96 -5 -102C-6 -85 18 -75 20 -50C34 -27 22 -2 0 0Z'
 const inner='M0 0C-16 -6 -13 -20 -9 -34C-5 -42 0 -56 1 -63C8 -52 13 -39 12 -24C17 -14 10 -2 0 0Z'
 return `<g transform="translate(${x} ${y})"><g class="xb-flame">${times(7,k=>`<g opacity="${.07+k*.026}" transform="scale(${1.34-k*.10} ${1.19-k*.066})">${path(outer,c)}</g>`)+path(inner,core)+path('M-2 -5Q-9 -10 0 -33Q10 -11 -2 -5Z','#fff8d9')}</g></g>`
}
add('212','flame','从焰色反推金属元素',16,'焰色试验 焰色反应 金属元素 元素检验 钠 钾 钙 钡 铜',{
 task:'先只看模拟焰色，再核对颜色名和元素，找出仅凭颜色容易混淆的几组。',pages:[16],
 question:'颜色相近的几种焰色，能凭一次观察就确定样品成分吗？',panel:'看焰色识元素',
 controls:[slide('i','比较第几组',0,6,1,v=>v+1),select('show','显示提示',['只看焰色','给颜色名','核对元素'],3)],
 initial:{i:2,show:2},play:['i',2400],source:'依表 1-2-1 的颜色名称绘制。屏幕显示仅供比较，受显示器和投影影响，不能据此鉴定未知实物。',
 view:({i,show})=>{
   let art=box(6,8,748,301,'#142738',20)
   art+=times(7,k=>{
     const [symbol,name,color,c]=flameData[k],x=68+104*k
     return selectable('i',k,'第 '+(k+1)+' 组',
       box(x-47,22,94,273,k===i?'#294052':'transparent',12,k===i?c:'#324c5e',k===i?2.5:1)+
       text(x,54,chars(k+1),18,k===i?white:'#acc3d2',true)+flameIcon(x,195,k)+
       text(x,234,show?color:'？',20,white,true)+text(x,272,show===2?symbol+' '+name:'—',20,'#cae2ec',true))
   })
   const [s,name,color]=flameData[i]
   return {art,stats:[['所选组别','第 '+(i+1)+' 组'],['焰色名称',show?color:'待描述'],['金属元素',show===2?name+' '+s:'待判断']],
     tip:'焰色可以提供某些金属元素存在的线索。样品混合、颜色相近或背景干扰都可能影响判断，单凭焰色不能确定化合物。'}
 }
})

const halogens=[['F₂',-219.6,-188.1],['Cl₂',-101.5,-34.04],['Br₂',-7.25,58.8],['I₂',113.6,185.2]]
const alkalis=[['Li',180.5,1341],['Na',97.82,881.4],['K',63.38,759],['Rb',39.31,691],['Cs',28.44,668.2]]
const tempAt=(t,f)=>f?Math.max(0,15*t-5):5*t-250
add('213','melting','同主族单质的熔点与沸点',27,'卤族元素 碱金属 熔点 沸点 元素周期律 物质状态',{
 task:'切换卤素和碱金属，沿温度轴移动，比较各组单质熔点、沸点的变化趋势。',pages:[25,27],
 question:'同为主族元素，卤素和碱金属的熔沸点变化趋势一致吗？',panel:'沿温度刻度读图',
 controls:[select('f','选择元素组',['卤素','碱金属']),slide('t','当前温度',0,100,1,(t,s)=>tempAt(t,s.f)+' ℃'),select('room','定位温度',['0 ℃','25 ℃','100 ℃'],3)],
 initial:{t:55,room:1},change:(s,k)=>{
   if(k==='f'){s.t=s.f?2:55;s.room=1}
   if(k==='room'){
     s.t=s.f?[0,2,7][s.room]:[50,55,70][s.room]
   }else s.room=[0,25,100].indexOf(tempAt(s.t,s.f))
 },
 source:'表 1-3-1、表 1-3-2，温度单位为 ℃。依表内熔沸点判断常压下的状态，不涉及实物升温操作。',
 view:({f,t})=>{
   const data=f?alkalis:halogens,T=tempAt(t,f)
   const bar=v=>114+313*(v-tempAt(0,f))/(tempAt(100,f)-tempAt(0,f))
   const cols=[blue,teal,ochre],counts=[0,0,0,0]
   let art=text(54,32,'单质',19,ink,true)+text(508,32,'熔点',19,ink,true)+text(597,32,'沸点',19,ink,true)+text(694,32,'状态',19,ink,true)
   art+=times(3,k=>dot(136+102*k,25,7,cols[k])+text(153+102*k,32,['固态','液态','气态'][k],18,ink,false,'start'))
   art+=times(data.length,k=>{
     const [el,melt,boil]=data[k],y=f?67+k*46:77+56*k
     const at=T===melt||T===boil?3:T<melt?0:T<boil?1:2
     counts[at]++
     return text(54,y+8,el,22,ink,true)+box(114,y-11,bar(melt)-114,22,blue,1)+box(bar(melt),y-11,bar(boil)-bar(melt),22,teal,1)+box(bar(boil),y-11,427-bar(boil),22,ochre,1)+
       text(508,y+7,String(melt).replace('-','−'),19,ink)+text(597,y+7,String(boil).replace('-','−'),19,ink)+tag(694,y,['固态','液态','气态','相变点'][at],cols[at]||ink,[sky,mint,cream,pale][at],98,35,18)
   })
   art+=line(bar(T),44,bar(T),273,'#12384e',5)+line(bar(T),44,bar(T),273,white,2)+tag(bar(T),295,T+' ℃',ink,pale,110,39,19)
   return {art,stats:[['固态',counts[0]+' 种'],['液态',counts[1]+' 种'],['气态',counts[2]+' 种']],
     tip:f?'从 Li 到 Cs，表中熔点和沸点均逐渐降低。比较两组时请看右侧数值，两图的温度范围不同。':
       '从 F₂ 到 I₂，熔点和沸点均逐渐升高。在 25 ℃ 时，固、液、气三种状态在同一族中都能找到。'}
 }
})


const halogenNames=['Cl₂','Br₂','I₂'],halides=['Cl⁻','Br⁻','I⁻']
add('213','displace','卤素之间的置换方向',26,'卤素 卤族元素 置换反应 氧化性 得电子能力 氯 溴 碘',{
 task:'选择一种卤素单质和一种卤离子，先预测置换方向，再用氧化性顺序核对。',pages:[25,26],
 question:'三种卤素单质与三种卤离子，哪些配对能发生置换？',panel:'选择一行和一列',
 controls:[select('i','单质',halogenNames,3),select('j','卤离子',halides,3),select('show','判断依据',['先预测','看规律'])],
 initial:{j:1,show:1},source:'据第 25—26 页卤素递变规律。仅比较水溶液中典型置换反应，忽略副反应，不作操作演示。',
 view:({i,j,show})=>{
   const A=halogenNames[i],B=halides[j],pass=i<j,same=i===j
   let art=text(62,52,'行 / 列',18,muted,true)
   art+=times(3,k=>{
     const x=156+90*k,y=104+72*k
     return selectable('j',k,halides[k],tag(x,43,halides[k],j===k?white:blue,j===k?blue:sky,82,44,20))+
         selectable('i',k,halogenNames[k],tag(59,y,halogenNames[k],i===k?white:teal,i===k?teal:mint,86,47,20))+
       times(3,h=>{
         const match=i===k&&j===h,clr=k<h?teal:muted
         return box(116+90*h,y-30,80,60,match?(show?clr:blue):k<h&&show?mint:pale,11)+text(156+90*h,y+7,show?(k<h?'可置换':k===h?'同元素':'不利'):'？',19,match?white:clr,true)
       })
   })
   art+=box(398,13,353,257,pale,15)+text(575,64,'当前组合',20,muted,true)+text(575,125,A+' 与 '+B,29,ink,true)
   art+=text(575,182,show?(pass?'正向置换有利':same?'无净置换':'该方向不利'):'能否置换？',23,show&&pass?teal:muted,true)
   art+=text(575,229,show?(pass?'被氧化的离子为 '+B:'比较单质氧化性的相对强弱'):'先比较得电子能力',19,ink)
   art+=text(380,310,show?(pass?A+' + 2'+B+' → 2'+halides[i]+' + '+halogenNames[j]:'单质氧化性　Cl₂ ＞ Br₂ ＞ I₂'):'先预测矩阵中哪些格子会出现置换。',22,ink,true)
   return {art,stats:[['行对应的单质',A],['列对应的离子',B],['新生成的单质',!show?'待判断':pass?halogenNames[j]:'无']],
     tip:show?'氧化性较强的卤素可置换出氧化性较弱的卤素。对应卤离子的还原性顺序相反。':
       '先列出同主族的位置关系，再把预期的氧化性顺序写在黑板上。核对三组可发生的置换。'}
 }
})

const dotPairs=[
 ['Na','Cl','NaCl','离子键','钠原子失去一个电子，氯原子得到一个电子。异号离子靠静电作用结合。图中按离子数目比表示 NaCl。'],
 ['H','Cl','HCl','共价键','氢原子和氯原子各提供一个电子，形成一对共用电子。氢、氯原子可分别按 2 个和 8 个最外层电子计数。'],
 ['Cl','Cl','Cl₂','共价键','两个氯原子共用一对电子。每个氯原子还各有三对未共用的电子，两原子地位对称。'],
 ['H','H','H₂','共价键','两个氢原子各提供一个电子形成共用电子对。共用电子对只由两个电子构成，计数时可归入两个原子的外层。']
]
const electronPair=(x,y,col,vert=false)=>vert?dot(x,y-9,6,col)+dot(x,y+9,6,col):dot(x-9,y,6,col)+dot(x+9,y,6,col)
function valenceDots(x,y,s,left){
 const c=left?teal:blue
 return text(x,y+14,s,40,ink,true)+(s==='Cl'?electronPair(x,y-44,c)+electronPair(x,y+44,c)+electronPair(x+(left?-45:45),y,c,true):'')
}
add('221','dots','电子转移与共用电子对',47,'电子式 离子键 共价键 氯化钠 氯化氢 氯气 氢气',{
 task:'分步查看氯化钠和氯化氢的电子式，用两种颜色追踪电子转移或共用。',pages:[46,47],
 question:'原子的最外层电子怎样参与形成化学键？',panel:'用两色追踪电子',
 controls:[select('i','选择物质',dotPairs.map(row=>row[2]),4),select('stage','电子式分解观察',['原子','变化','结果'],3)],
 initial:{i:1,stage:1},play:['stage',2500],source:'依据第 46—47 页电子式。不同颜色只追踪电子来源，电子点的位置不表示运动轨迹。只绘出有关的外层电子。',
 view:({i,stage})=>{
   const [a,b,formula,type,tip]=dotPairs[i],ionic=i===0
   const x=stage===2?(ionic?272:334):189,y=stage===2?(ionic?475:426):571
   let art=dot(162,32,7,teal)+text(181,39,'左侧原子提供',19,muted,true,'start')+dot(461,32,7,blue)+text(482,39,'右侧原子提供',19,muted,true,'start')
   art+=box(16,64,728,190,pale,17)+valenceDots(x,158,a,true)+valenceDots(y,158,b,false)
   if(stage<2){
     art+=dot(x+45,158,6,teal)+dot(y-45,158,6,blue)
     if(!stage)art+=text(380,170,'+',32,ink,true)
     else if(ionic)art+=arrow(x+66,158,y-63,158,teal,4,true)+text(380,130,'转移电子',20,teal,true)
     else art+=arrow(x+66,158,366,158,teal,4,true)+arrow(y-66,158,394,158,blue,4,true)+text(380,130,'形成共用电子对',20,ink,true)
   }else if(ionic){
     art+=pop(text(x+42,136,'+',26,ink,true)+path('M427 96H412V220H427M523 96H538V220H523','none',ink,3)+
        dot(y-45,149,6,teal)+dot(y-45,167,6,blue)+text(556,113,'−',25,ink,true))
   }else art+=pop(dot(380,149,6,teal)+dot(380,167,6,blue))
   art+=text(380,299,stage===2?(ionic?'异号离子间的静电作用':'两原子之间是一对共用电子'):'观察参与成键的两个原子的最外层电子。',22,ink,true)
   return {art,stats:[['对象',formula],['原子提供的外层电子总数',(a==='Cl'?7:1)+(b==='Cl'?7:1)],['化学键类型',stage===2?type:'待判断']],tip}
 }
})

const variableRows=[
 ['实验 1','薄片','15 ℃','200 s'],['实验 2','粉末','15 ℃','t₂'],['实验 3','粉末','35 ℃','t₃']
]
add('223','variable','哪两组能检验单一变量',62,'控制变量 接触面积 温度 反应速率 锌 时间 探究',{
 task:'逐对查看三组记录，找出只改变温度的一对，判断其余两对能研究什么。',pages:[61,62,75],
 question:'想单独研究温度对速率的影响，应该比较哪两行记录？',panel:'配对分析',
 controls:[select('i','比较一组记录',['1 和 2','2 和 3','1 和 3'],3),select('show','判断控制变量',['找差别','核对结论'])],
 initial:{i:2,show:1},source:'记录摘自第 75 页第 10 题。等质量锌与足量同浓度盐酸反应，比较完全溶解时间，其他条件视为相同。',
 view:({i,show})=>{
   const [a,b]=[[0,1],[1,2],[0,2]][i],changed=[false,i!==1,i!==0,false]
   let art=['实验','锌的形态','温度','所用时间'].map((s,k)=>text(103+184*k,36,s,20,muted,true)).join('')
   art+=times(3,j=>{
     const selected=j===a||j===b
     return times(4,k=>{
       const x=103+184*k,y=84+62*j,diff=changed[k]&&selected
       return box(x-86,y-26,172,53,selected?(diff?cream:mint):pale,10)+text(x,y+8,variableRows[j][k],22,selected?(diff?ochre:teal):muted,selected)
     })
   })
   art+=text(380,290,show?['接触面积增大，预期 t₂ ＜ 200 s','温度升高，预期 t₃ ＜ t₂','形态和温度同时改变，无法单独归因。'][i]:'找出两行记录中改变的条件。',22,ink,true)
   return {art,stats:[['变化的条件数',i===2?2:1],['能否单独归因',show?(i===2?'不能':'能'):'待判断'],['观测指标','溶解用时']],
     tip:i===2?'实验 1 和 3 的锌形态和温度同时不同，即使用时缩短，也无法分辨两种因素各自的影响。':'反应物的量相同且其他条件一致，用时越短，平均反应速率越大。题中没有给出后两组的具体秒数。'}
 }
})

const tracerStates=[
 [[[0,0,0,0,0,0],[2,2,2],[]],'起始标记只在氧气里。'],
 [[[0,0],[2],[1,1,1,1]],'选取若干次正向转化，¹⁸O 进入 SO₃。'],
 [[[0,0,1,0],[2,1],[1,1]],'再追踪逆向转化，¹⁸O 也可进入 SO₂。']
]
function oxygenCluster(x,y,type,labelled,highlight){
 const offsets=type===0?[[-25,14],[25,14]]:type===1?[[-14,0],[14,0]]:[[0,-24],[-23,13],[23,13]]
 let art=type!==1?dot(x,y,13,'#e4ae39')+text(x,y+5,'S',15,ink,true):''
 return art+offsets.map(([dx,dy],j)=>{
   const marked=j<labelled&&highlight
   return dot(x+dx,y+dy,13,marked?rose:blue,white,1.5)+text(x+dx,y+dy+5,marked?'¹⁸O':'O',marked?12:15,white,true)
 }).join('')
}
add('223','tracer','追踪氧同位素的去向',64,'氧同位素 示踪 可逆反应 二氧化硫 三氧化硫 动态平衡',{
 task:'打开氧同位素标记，比较正向和逆向事件，解释原来没有标记的物质为何出现标记。',pages:[63,64,65],
 question:'起初只有 O₂ 含 ¹⁸O，为什么后来 SO₂ 中也能检测到？',panel:'追踪几个转化事件',
 controls:[select('stage','用一组粒子举例',['起始','正向举例','逆向举例'],3),select('color','氧原子标记',['隐藏标记','突出 ¹⁸O'])],
 initial:{color:1},play:['stage',3300],source:'据第 64 页“信息 1”，有催化剂并加热。正逆反应可同时发生，各图只追踪选定事件，不表示实际浓度、比例或反应机理。',
 view:({stage,color})=>{
   const [groups,note]=tracerStates[stage],counts=groups.map(g=>g.reduce((a,b)=>a+b,0))
   let art=groups.map((group,k)=>{
     const x=130+k*250
     return box(x-116,4,232,255,pale,12)+text(x,39,['SO₂','O₂','SO₃'][k],23,ink,true)+
       pop(group.map((n,j)=>oxygenCluster(x+(j%2-.5)*103,78+69*Math.floor(j/2),k,n,color)).join('')||text(x,154,'尚无',20,muted))
   }).join('')
   art+=text(380,302,color?note:'催化剂、加热　2SO₂ + O₂ ⇌ 2SO₃',22,ink,true)
   return {art,stats:counts.map((n,j)=>[['SO₂','O₂','SO₃'][j]+' 中的 ¹⁸O',color?n+' 个':'待追踪']),
     tip:'正向反应使 ¹⁸O 进入 SO₃，逆向反应能让标记重新分配到 SO₂ 和 O₂。三幅图中标记氧原子总数相同。'}
 }
})


const functional=[
 ['乙酸',1,0,[[261,151,'CH₃'],[473,151,'COOH',1]],[[0,1]],'乙酸含一个羧基。把 —COOH 作为整体辨认，其中的 —OH 不再单独算作醇羟基。'],
 ['柠檬酸',3,1,[[344,151,'C'],[178,151,'HO',2],[562,151,'COOH',1],[344,56,'CH₂'],[562,56,'COOH',1],[344,246,'CH₂'],[562,246,'COOH',1]],[[0,1],[0,2],[0,3],[0,5],[3,4],[5,6]],'柠檬酸含三个羧基和一个醇羟基。沿中央碳原子向上、向下、向右分别找到完整的羧基。'],
 ['乙醇',0,1,[[177,151,'CH₃'],[380,151,'CH₂'],[583,151,'OH',2]],[[0,1],[1,2]],'乙醇含有醇羟基，却没有羧基。在教材的除水垢情境中，乙醇不表现出乙酸的酸性。'],
 ['乳酸',1,1,[[177,195,'CH₃'],[380,195,'CH'],[583,195,'COOH',1],[380,73,'OH',2]],[[0,1],[1,2],[1,3]],'乳酸同时含有醇羟基和羧基。识别官能团时，应检查 —OH 所连碳原子的周围结构。']
]
add('231','functional','羧基与醇羟基怎么数',88,'官能团 乙酸 柠檬酸 乙醇 乳酸 羧基 羟基',{
 task:'分别突出羧基与醇羟基，核对乙醇、乙酸和乳酸中两类官能团的个数。',pages:[87,88,89],
 question:'同样能看到 —OH，哪些结构要把 —COOH 看成整体？',panel:'按连接方式找官能团',
 controls:[select('i','选择结构',functional.map(r=>r[0])),select('focus','突出显示',['先辨认','羧基','醇羟基'],3)],
 initial:{i:1,focus:1},play:['i',3000],source:'第 88—89 页结构简式。连线只表示连接关系，图中将羧基作为整体统计，不重复计算其中的 —OH。',
 view:({i,focus})=>{
   const [name,carboxyl,hydroxyl,nodes,edges,tip]=functional[i]
   let art=edges.map(([j,k])=>line(nodes[j][0],nodes[j][1],nodes[k][0],nodes[k][1],muted,3.5)).join('')
   art+=nodes.map(([x,y,s,g=0])=>{
     const selected=focus&&focus===g,c=selected?focus===1?teal:ochre:ink,w=s.length===1?71:s.length>3?134:110
     return box(x-w/2,y-31,w,62,selected?focus===1?mint:cream:pale,12,selected?c:faint,2)+text(x,y+10,s,30,c,true)
   }).join('')
   art+=text(380,312,!focus?'先圈出完整的羧基，再找其余羟基。':focus===1?'羧基　—COOH':'醇羟基　—OH',21,focus===2?ochre:teal,true)
   return {art,stats:[['分子',name],['羧基数',focus?carboxyl:'待判断'],['醇羟基数',focus?hydroxyl:'待判断']],tip}
 }
})

function benzene(x,y,localized){
 const corners=6
 const pt=(i,r)=>[x+r*Math.cos(Math.PI*i/3-Math.PI/2),y+r*Math.sin(Math.PI*i/3-Math.PI/2)]
 let art=times(corners,k=>line(...pt(k,70),...pt(k+1,70),ink,4))
 if(localized)art+=times(3,k=>line(...pt(2*k,53),...pt(2*k+1,53),blue,4))
 else art+=dot(x,y,43,'none',teal,4)
 return art
}
function ethene(x,y){
 let art=line(x-24,y-7,x+24,y-7,teal,4)+line(x-24,y+7,x+24,y+7,teal,4)
 for(const k of [-1,1]){
    const cx=x+41*k
    art+=text(cx,y+10,'C',30,ink,true)
    for(const d of [-1,1])art+=line(cx+k*11,y+17*d,cx+36*k,y+55*d,ink,3)+text(cx+46*k,y+72*d+8,'H',23,muted,true)
 }
 return art
}
add('232','benzene','苯环与乙烯的碳碳双键',100,'苯 乙烯 碳碳双键 溴 高锰酸钾 加成反应 苯环 凯库勒式',{
 task:'先观察苯与乙烯的结构式，再对照褪色记录，判断苯环能否看作交替单双键。',pages:[98,100,101],
 question:'把苯画成交替单双键，能据此预测它像乙烯一样反应吗？',panel:'比较结构与已有证据',
 controls:[select('i','比较依据',['碳碳键','酸性 KMnO₄','溴溶液'],3),select('mode','图示层次',['看结构式','看实验记录'])],
 initial:{i:2,mode:1},change:(s,k)=>{if(k==='i')s.mode=s.i?1:0;if(k==='mode'&&s.i===0&&s.mode)s.i=1},
 source:'按第 98、100—101 页对照图。溴溶液指教材中的有机溶液，仅讨论原书记录，不作实验或操作演示。',
 view:({i,mode})=>{
   let art=times(2,k=>{
     const x=193+k*374
     let body=k?benzene(x,154,!!i):ethene(x,154)
     if(mode){
       const reagent=i===1?'#904797':'#c15d35',fluid=k?reagent:'#e5f3f7'
       body=box(x-116,96,232,110,white,11,'#b1c7d2',2)+box(x-112,k&&i===1?157:100,224,k&&i===1?45:102,fluid,8)+
         text(x,241,k?'仍有颜色':'原有颜色褪去',21,k?ochre:teal,true)
     }
     const explain=mode?(k?i===1?'分层，紫色保留':'仍有溴的颜色':i===1?'乙烯被氧化':'发生加成反应'):k?i?'凯库勒式是常用表示法':'六个碳碳键等同':'含一个碳碳双键'
     return box(x-179,8,358,306,pale,15)+text(x,49,k?'苯　C₆H₆':'乙烯　C₂H₄',23,ink,true)+body+text(x,288,explain,20,ink,true)
   })
   return {art,stats:[['比较对象','乙烯和苯'],['左侧碳碳键','双键'],['苯环的碳碳键','六键等同']],
     tip:mode?'教材条件下，乙烯使两种有色溶液褪色，苯无此变化。苯的碳碳键不能当成三个独立双键。':
       '苯分子中六个碳碳键等同。两种常见的苯环画法都指同一个分子，不应理解成在两种结构间来回切换。'}
 }
})

function folded(x,y,stretched,c){
 const d=stretched?'M-31 7Q-22 -12 -11 0T8 -4T31 4':'M-15 7C-35 0 -12 -21 0 -8S11 19 18 4S2 -8 -8 5S-26 -1 -9 -3'
 return `<g transform="translate(${x} ${y})">${path(d,'none',c,4)}</g>`
}
add('233','protein','蛋白质析出与变性辨析',119,'蛋白质 盐析 变性 溶解度 生理活性 加热 显色反应',{
 task:'比较两组蛋白质析出后再稀释的现象，切换到微观图，解释能否重新溶解。',pages:[118,119],
 question:'蛋白质都从溶液里析出，怎样判断两组变化是否相同？',panel:'比较教材观察记录',
 controls:[select('i','观察时点',['起始','出现析出','稀释后'],3),select('view','观察层次',['宏观现象','微观解释','显色对照'],3)],
 initial:{i:1},play:['i',2800],disabled:(s,k)=>s.view===2&&k==='i',noPlay:s=>s.view===2,source:'据第 118—119 页鸡蛋清记录简化。线条只表示分散、聚集及构象变化，不代表具体蛋白质的真实结构。',
 view:({i,view})=>{
   if(view===2){
    const art=times(2,j=>{
     const x=193+374*j
     return box(x-179,7,358,298,pale,17)+text(x,48,j?'显色后':'显色前',23,j?ochre:teal,true)
      +box(x-99,70,198,149,j?'#f8d03a':'#eef3f6',17,'#a6c3d4')
      +text(x,269,j?'呈黄色':'观察初始颜色',22,ink,true)
    })
    return {art,stats:[['样品','鸡蛋清'],['观察指标','颜色'],['显色剂','浓硝酸']],
      tip:'教材第 119 页记录了含苯环的蛋白质与浓硝酸作用呈黄色的现象。显色和析出是不同的观察指标。图示只比较颜色，不表示真实操作。'}
   }
   let art=times(2,j=>{
     const x=193+374*j,gather=i===1||i===2&&j,c=j?ochre:teal,unfold=j&&i>0
     let body=box(x-149,70,298,149,'#e6f2fa',14,'#a6c3d4',1.5)
     if(view)body+=times(9,k=>{
       const dx=(k%3-1)*(gather?42:85),dy=(Math.floor(k/3)-1)*(gather?17:44)
       return folded(x+dx,144+dy,unfold,unfold?ochre:teal)
     })
     else if(gather)body+=times(25,k=>dot(x+(k%9-4)*26+Math.cos(k)*7,204-Math.floor(k/9)*17+Math.sin(k*2)*5,13,white,'#c9d9e2',1))
     const caption=i===0?'分散在水中':view?(unfold?'构象改变，发生聚集':gather?'结构保持，溶解度降低':'恢复分散'):(i===1?'出现析出物':j?'凝固物仍在':'再次溶解')
     return box(x-179,7,358,298,pale,17)+text(x,48,j?'受热凝固组':'盐析组',23,c,true)+body+text(x,269,caption,22,c,true)
   })
   return {art,stats:[['盐析组',i===0?'起始状态':i===1?'溶解度降低':'重新溶解'],['受热组',i===0?'起始状态':'蛋白质变性']],
     tip:'教材的盐析示例中，蛋白质可以重新溶解。鸡蛋清受热凝固时发生变性，原有生理活性丧失。两组的析出原因不同。'}
 }
})


add('111','membrane','水能通过，油为何被拦住',9,'油水分离膜 材料 超亲水性 超疏油性 性质与用途 环境保护',{
 task:'让同样大小的水团与油滴经过两种膜，比较材料选择性怎样影响分离结果。',pages:[9],
 question:'把油滴和水团画成同样大小，膜还能把它们分开吗？',panel:'比较材料性质',
 controls:[select('kind','膜的选择性',['无选择性的孔隙','水润湿的分离膜']),slide('i','通过进度',0,100,2,v=>v+'%'),select('phase','追踪对象',['同时观察','水','油'],3)],
 initial:{kind:1,i:72},play:['i',60],source:'图 1-1-15 的原理示意。蓝点代表水团，橙点代表油滴，位置和大小仅为示意。无选择性孔隙为假设对照。',
 view:({kind,i,phase})=>{
   const t=i/100
   let passed=0,oilPassed=0
   let art=box(18,9,724,304,'#f4f8fb',17)+
     dot(100,37,10,blue)+text(121,44,'水',20,ink,true,'start')+dot(208,37,10,ochre)+text(229,44,'油',20,ink,true,'start')+
     text(529,44,kind?'水中疏油，油被阻隔':'假设水和油都可以通过',20,ink,true)
   const col=kind?teal:muted
   art+=times(9,k=>box(96+k*71-12,176,24,14,col,4))+text(36,190,'膜',19,col,true)+text(700,190,'膜',19,col,true)
   art+=times(8,k=>{
     const x=131.5+k*71,oil=k%3===0,blocked=kind&&oil
     const u=Math.max(0,Math.min(1,t*1.21-(k%3)*.105))
     return times(2,j=>{
       const y=83+42*j+u*(blocked?29:157)
       if(y>190){passed++;if(oil)oilPassed++}
       const emphasis=!phase||phase===(oil?2:1)
       return dot(x,y,15,emphasis?(oil?ochre:blue):'#cad8df',white,2)+
         (emphasis?text(x,y+5,oil?'油':'水',14,white,true):'')
     })
   })
   return {art,stats:[['通过的水团',passed-oilPassed+' / 10'],['通过的油滴',oilPassed+' / 6'],['膜上方与膜中',16-passed+' 份']],
     tip:kind?'膜先被水润湿，在水中表现出超疏油性，水可通过，油被阻隔富集。这里的关键是润湿性差异。':
       '假设孔隙足够大且对水、油没有选择性，两者都能通过。对照教材材料，可看出表面性质对分离的意义。'}
 }
})

add('11P','capsule','微胶囊如何改变产气时机',37,'复合膨松剂 微胶囊 助剂 碳酸氢钠 二氧化碳 反应速率',{
 task:'切换有无包覆的情形，逐步查看储存和需要产气时的状态，解释包覆的作用。',pages:[37],
 question:'理论产气量相同，气体提前逸出会有什么影响？',panel:'观察包覆层的作用',
 controls:[select('i','材料所处阶段',['储存','可能受潮','需要产气'],3),select('protect','比较方式',['不包覆','有微胶囊'])],
 initial:{i:1,protect:1},play:['i',3000],source:'第 37 页微胶囊技术的定性模型。固定理论产气量，比较接触时机。图示不代表配方、实测时间或实际产气量。',
 view:({i,protect})=>{
   const cover=protect&&i<2,contact=i===2||i===1&&!protect,early=!protect&&i>=1
   const x=contact?368:246,d=contact?110:297
   let art=box(13,12,734,299,pale,16)+text(380,47,cover?'包覆层将两部分隔开':contact?'具备接触并反应的条件':'分散的两部分',22,ink,true)
   if(cover)art+=dot(x,175,95,white,blue,8)+text(x,294,'微胶囊壁',19,blue,true)
   art+=dot(x,175,70,mint,teal,2)+text(x,182,'NaHCO₃',22,teal,true)+
     dot(x+d,175,61,cream,ochre,2)+text(x+d,182,'酸性物质',20,ochre,true)
   if(contact){
     for(let k=0;k<4;k++){
       const px=182+30*Math.cos(k*1.6),py=108+42*k
       art+=`<g class="xb-hover">${dot(px,py,21,white,blue,1.7)+text(px,py+6,'CO₂',16,blue,true)}</g>`
     }
     art+=arrow(283,175,227,175,blue,3,true)
   }
   if(!cover)art+=text(380,293,early?'过早反应可能使后续产气减少。':contact?'到需要时再释放并接触。':'储存时若受潮，存在过早反应风险。',19,muted)
   return {art,stats:[['包覆状态',cover?'隔离中':protect?'核心物质释放':'未包覆'],['提前产气',early?'有风险':'图中未发生'],['核心作用','控制接触时机']],
     tip:'微胶囊在储存时隔开反应物，需要时再释放。比较有、无包覆的情形，区别理论气体总量与适时保留的气体量。'}
 }
})

const classifyItems=[
 ['Fe','铁',1,'金属单质','纯铁只含一种元素，属于单质。铁是金属，铁单质可归为金属单质。'],
 ['O₂','氧气',1,'非金属单质','一个氧分子含两个氧原子，但只涉及一种元素。判断单质看元素种类，不看每个分子含几个原子。'],
 ['CO₂','二氧化碳',2,'酸性氧化物','二氧化碳由两种元素组成，其中一种是氧。它可与足量碱反应生成盐和水，属于酸性氧化物。'],
 ['CaO','氧化钙',2,'碱性氧化物','氧化钙可与酸反应生成盐和水，属于碱性氧化物。判别这两类氧化物还需要考虑性质。'],
 ['H₂SO₄','纯硫酸',2,'酸','这里指纯硫酸，含氢、硫、氧三种元素。若讨论稀硫酸，整个溶液应归入混合物。'],
 ['NaOH','氢氧化钠',2,'碱','氢氧化钠是化合物，溶于水后能电离出钠离子和氢氧根离子，属于碱。'],
 ['Na₂CO₃','碳酸钠',2,'盐','碳酸钠是盐，水溶液却显碱性。只根据溶液的酸碱性不能直接判断溶质的类别。'],
 ['盐酸','氯化氢水溶液',0,'溶液','盐酸是氯化氢的水溶液，含多种物质。讨论酸的性质时要区分溶液整体与其中的溶质。']
]
add('121','classify','沿分类图判断物质类别',45,'物质分类 纯净物 混合物 单质 化合物 酸 碱 盐 氧化物',{
 task:'选取盐酸和碳酸钠，按物质种数、元素种类和性质逐层判断所属类别。',pages:[44,45,46,47,50],
 question:'盐酸属于混合物，碳酸钠属于盐，分类依据各是什么？',panel:'按组成逐层判断',
 controls:[select('i','选择样品',classifyItems.map(r=>r[0]),4),select('step','分类层次',['物质种数','元素种类','再细分'],3)],
 initial:{i:6,step:2},play:['step',2400],source:'据图 2-1-2 和第 46—47 页。除盐酸外，选项中的化学式均指相应的纯净物。只展示与所选样品相关的分类。',
 view:({i,step})=>{
   const [s,n,kind,category,tip]=classifyItems[i]
   const pure=kind>0,sub=pure&&step>0,end=step===2
   let art=tag(92,159,s,white,teal,161,63,23)
   art+=arrow(178,158,258,76,!pure?teal:faint,3,!pure)+arrow(178,158,258,230,pure?teal:faint,3,pure)
   art+=tag(328,71,'混合物',!pure?teal:muted,!pure?mint:pale,136,56,21)+tag(328,230,'纯净物',pure?teal:muted,pure?mint:pale,136,56,21)
   if(sub){
     for(const k of [1,2]){
       const y=k===1?142:229,target=kind===k
       art+=arrow(399,230,469,y,target?blue:faint,3,target)+tag(531,y,k===1?'单质':'化合物',target?blue:muted,target?sky:pale,123,49,20)
     }
   }
   if(end){
     const y=!pure?71:kind===1?142:229
     art+=arrow(!pure?401:596,y,621,y,ochre,3,true)+tag(689,y,category,ochre,cream,125,58,19)
   }
   art+=text(380,305,n+'　·　'+(pure?sub?(kind===1?'一种元素组成':'不同元素组成'):'先确认只含一种物质':'含不止一种物质'),21,ink,true)
   return {art,stats:[['样品',n],['物质种数',pure?'一种':'多种'],['所示分类结果',end?category:sub?kind===1?'单质':'化合物':pure?'纯净物':'混合物']],
     tip:step===2?tip:'先按含有的物质种数分类。遇到纯净物，再看组成它的元素是一种还是多种。'}
 }
})

const separationModes=[
 ['过滤','不溶固体与液体','分散颗粒大小','利用孔隙将较大颗粒截留。可溶性杂质通常随滤液通过，不能靠过滤除去。'],
 ['萃取','溶质在两相间分配','溶解能力差异','目标溶质在两种互不相溶的溶剂中溶解能力不同，可转移到其中一相而富集，通常不能一次全部转移。'],
 ['分液','分开两种液相','两相互不相溶','分液的作用是将已经分层的两种液体分开。它和改变溶质在两相中的分配是两个环节。'],
 ['化学转化','改变目标物的形态','化学性质差异','将原有成分转化成更便于分离的物质后，还需依据性质选择合适的分离方法。'],
 ['反萃取','碘转化为水溶性离子','化学转化与分配','按教材第 35 页，碘单质与浓 NaOH 溶液反应后，碘元素重新富集在水相中。图中只跟踪含碘微粒，6 个碘原子分到两类离子中。']
]
add('21P','separate','过滤、萃取、分液与反萃取',35,'分离提纯 过滤 萃取 分液 富集 化学转化 反萃取 碘 四氯化碳',{
 task:'切换方法，跟踪目标物的去向和化学形态。比较萃取和反萃取时碘元素所在的液相。',pages:[34,35],
 question:'看到两层液体，能断定已经把两层分开收集了吗？',panel:'辨认分离依据',
 controls:[select('i','选择任务',separationModes.map(r=>r[0]),3),slide('t','模型进度',0,100,2,v=>v+'%')],
 initial:{i:1,t:66},play:['t',65],source:'据第 34—35 页。色块和标记仅区分液相和追踪对象，不表示实际颜色、比例或反应历程。四氯化碳有毒，仅作原理示意。',
 view:({i,t})=>{
   const [method,action,basis,tip]=separationModes[i],u=t/100
   let art=box(12,8,736,309,pale,14)
   if(i===0){
     art+=box(108,52,304,98,'#e0eef9',3)+box(108,172,304,103,'#e0eef9',3)
     art+=times(12,k=>box(109+26*k,154,17,12,muted,3))
     art+=times(11,k=>dot(130+26*k,91+(k%2)*32+139*u,3.4,blue))
     art+=times(5,k=>dot(142+k*56,74+u*59,15,ochre))
   }else if(i===3){
     art+=box(99,50,322,225,'#e0eef9',12)
     art+=times(12,k=>{
       const x=151+k%4*72,y=88+Math.floor(k/4)*73
       return k<Math.floor(u*12)?box(x-17,y-17,34,34,ochre,4)+text(x,y+7,'B',19,white,true):dot(x,y,17,ochre)+text(x,y+7,'A',19,white,true)
     })
   }else if(i===4){
     const end=t>=50
     art+=text(380,45,'3I₂ + 6OH⁻ → 5I⁻ + IO₃⁻ + 3H₂O',24,ink,true)
     art+=box(42,62,380,106,'#d7e9f9',6)+box(42,168,380,106,'#d8eee7',6)
     art+=text(232,91,'水层',19,blue,true)+text(232,260,'四氯化碳层',19,teal,true)
     art+=end?times(6,k=>text(83+57*k,136,k===5?'IO₃⁻':'I⁻',24,ochre,true)):times(3,k=>text(119+k*113,221,'I₂',26,ochre,true))
     art+=text(232,302,end?'反应后　5 ∶ 1':'反应前　3 个 I₂',18,ink,true)
   }else{
     const dx=i===2?67*u:0,dy=i===2?20*u:0
     art+=box(132-dx,58-dy,227,103,'#d7e9f9',5)+box(132+dx,161+dy,227,103,'#d8eee7',5)
     art+=text(246-dx,46-dy,'水层',19,blue,true)+text(246+dx,290+dy,'四氯化碳层',19,teal,true)
     art+=times(12,k=>{
       const x=159+(k%5)*43,b=82+Math.floor(k/5)*29
       return dot(x+(k<10?dx:-dx),b+(k<10?(i===1?u:1)*103+dy:-dy),8,ochre)
     })
   }
   art+=tag(584,82,method,teal,mint,213,56,23)+text(584,162,action,21,ink,true)+line(466,192,702,192,faint,2)+text(584,237,basis,21,muted,true)
   return {art,stats:[['判断依据',basis],['追踪对象的化学形态',i>=3?'改变':'不变']],tip}
 }
})


// 以同一物质或材料在不同情境中的作用作对照。
add('123','peroxide','过氧化氢分解中的两种角色',71,'过氧化氢 氧化剂 还原剂 化合价 电子转移 歧化反应',{
 task:'分开追踪进入水和氧气的氧原子，核对数目、价态与得失电子总数。',pages:[70,71],
 question:'过氧化氢分解只有一种反应物，电子得失怎样相抵？',panel:'分开核对氧的去向',
 controls:[select('focus','追踪哪一部分氧',['全部','进入水','进入氧气'],3),select('step','选择观察层次',['数原子','看变价','核电子'],3)],
 initial:{step:1},play:['step',2000],source:'据第 70—71 页思考题。只核对总反应中的氧，电子数按化合价变化计，不表示原子的实际反应历程。',
 view:({focus,step})=>{
   let art=box(66,4,628,58,pale,12)+text(380,43,'催化剂作用下　2H₂O₂ → 2H₂O + O₂↑',24,ink,true)
   art+=box(15,90,200,201,pale,14)+text(115,132,'过氧化氢',22,ink,true)+
      times(4,j=>bead(85+60*(j%2),169+46*Math.floor(j/2),'O',j<2?blue:ochre,19))+
      text(115,271,step?'均为 −1 价':'4 个氧原子',19,muted,true)
   art+=times(2,j=>{
     const y=126+j*124,c=j?ochre:blue,on=!focus||focus===j+1
     const phrase=[['2 个氧原子','−1 → −2','共得 2e⁻'],['2 个氧原子','−1 → 0','共失 2e⁻']][j][step]
     return selectable('focus',j+1,j?'进入氧气':'进入水',
       box(229,y-49,201,100,'transparent')+arrow(234,y+6,427,y+6,on?c:faint,3,on)+text(330,y-14,phrase,20,on?c:muted,true)+
       box(449,y-53,295,106,on?j?cream:sky:pale,15)+text(596,y-12,j?'进入 O₂':'进入 2H₂O',21,on?c:muted,true)+
       text(596,y+29,step?j?'被氧化，体现还原性':'被还原，体现氧化性':'分别核对氧原子个数',20,ink,true))
   })
   return {art,stats:[['过氧化氢中氧的化合价','−1'],['氧的去向','水和氧气'],['转移电子数',step===2?'2 个':'待核对']],
     tip:'两个氧原子共失去 2 个电子，另两个共得到 2 个电子。得失电子数相等，只计一边。过氧化氢兼作氧化剂和还原剂。'}
 }
})

const argumentsForClass=[
 ['排放','行驶量下降可能减少机动车氮氧化物排放。','核对行驶总里程、不同车型的单位里程排放。','总里程减少，若排放强度不变，则总排放减少。','若拥堵加剧，单位里程排放会不会升高？','车辆中产生的氮氧化物未必全部排出。需要实际排放测量，不能只看发动机内发生了什么。'],
 ['颗粒物','只看尾气中已有的颗粒物可能低估影响。','查找氮氧化物实际排放和空气中硝酸盐资料。','排出的气态物质还可能转化成颗粒物的成分。','是否另有相同污染来源？天气条件是否可比？','区分一次排放与大气中的二次生成。要判断某地实际贡献，还要结合排放清单和环境监测。'],
 ['出行','限行有可能增加公共交通的高峰压力。','核对高峰客流、线路余量和可替代出行方式。','若转移客流超过可用运力，拥挤程度可能提高。','临时增开班次是否能容纳转移客流？','应把环境收益与社会成本分别论证，再按当地条件权衡。现有资料不足时应说明还缺什么。']
]
add('13P','argument','从限行主张到证据与反驳',129,'科学论证 观点 证据 推理 反驳 汽车限行 二次污染',{
 task:'选一条限行主张，逐行核对所需资料与推理，再提出能检验主张的反驳。',pages:[127,128,129,130,131],
 question:'一条看似合理的限行主张，还需要哪些资料才能成立？',panel:'逐层检查论证',
 controls:[select('angle','选择论证角度',argumentsForClass.map(r=>r[0]),3),select('step','逐项补充',['观点','所需资料','推理','反驳'])],
 initial:{angle:1,step:1},play:['step',3600],change:(s,k)=>{if(k==='angle')s.step=0},
 source:'依第 127—131 页的论证框架改编。内容为课堂论证示例，尚无本地实测数据，不能据此评价某城市的限行效果。',
 view:({angle,step})=>{
   const labels=['观点','所需资料','推理','反驳'],row=argumentsForClass[angle]
   let art=times(4,j=>{
     const y=44+77*j,current=step===j,show=j<=step,c=j===3?ochre:teal
     return selectable('step',j,labels[j],box(11,y-33,738,66,current?(j===3?cream:mint):pale,12)+
       tag(85,y,labels[j],current?white:show?c:muted,current?c:white,118,41,19)+text(162,y+7,show?row[j+1]:'点击这一行继续分析',20,show?ink:muted,show,'start'))
   })
   return {art,stats:[['论证角度',row[0]],['当前环节',labels[step]],['证据状态','待查实']],tip:row[5]}
 }
})

add('222','electrode','正极材料就是得电子的物质吗',56,'锌铜原电池 正极材料 正极反应物 电极反应 稀硫酸 石墨',{
 task:'先追踪电子从负极到正极的去向，再把铜换成石墨，核对实际得电子的微粒。',pages:[55,56],
 question:'把铜换成石墨，正极上得到电子的微粒也会换吗？',panel:'把材料与反应物分开',
 controls:[select('material','正极材料',['铜','石墨']),select('step','观察位置',['负极','外电路','正极'],3)],
 initial:{step:2},play:['step',2350],source:'根据图 2-2-12 将稀硫酸体系理想化。只比较放电时的电极作用，忽略副反应及速率差异。',
 view:({material,step})=>{
   const mat=material?'石墨':'铜'
   let art=times(2,j=>{
     const x=170+j*420,c=j?teal:blue,on=step===j*2
     return selectable('step',j*2,j?'正极':'负极',box(x-151,20,302,201,on?j?mint:sky:pale,14,on?c:faint,1.5)+
       text(x,60,j?'正极　还原':'负极　氧化',23,c,true)+
       tag(x,106,'材料　'+(j?mat:'锌'),ink,white,216,44,21)+
       text(x,166,j?'2H⁺ + 2e⁻ → H₂↑':'Zn → Zn²⁺ + 2e⁻',23,ink,true)+
       text(x,202,j?'H⁺ 得电子':'锌原子失电子',18,muted))
   })
   art+=selectable('step',1,'外电路',box(323,55,114,133,'transparent')+text(380,87,'外电路',20,muted,true)+arrow(330,122,430,122,teal,4,true)+text(380,158,'2e⁻',21,teal,true))
   art+=box(19,245,722,65,pale,12)+text(380,286,['锌既是负极材料，又是负极反应物。','电子经导线从锌流向'+mat+'，溶液中由离子传导电荷。',mat+'提供导电表面，实际得电子的是 H⁺。'][step],21,ink,true)
   return {art,stats:[['电解质溶液','稀硫酸'],['正极材料',mat],['正极得电子的微粒','H⁺']],
     tip:'在这个模型中，铜或石墨提供导电表面，H⁺ 得电子生成氢气。对照锌与硫酸铜构成的原电池，正极上可以是 Cu²⁺ 得电子析出铜。'}
 }
})

const digest=[
 ['淀粉','葡萄糖','重复的糖单元','多糖','淀粉由许多葡萄糖残基连接而成。完全水解后得到葡萄糖。图中只取了一小段，不表示实际聚合度。'],
 ['油脂','甘油和高级脂肪酸','有三个酯基','酯','油脂在酸性条件下完全水解，1 mol 油脂生成 1 mol 甘油和 3 mol 高级脂肪酸。三条脂肪酸链不一定相同。'],
 ['蛋白质','氨基酸','氨基酸残基相连','天然高分子','不同的氨基酸残基可连接成肽链。彻底水解的产物是氨基酸，蛋白质受热变性不等于肽链已水解。']
]
add('233','hydrolysis','三类营养物质的水解产物',116,'油脂 蛋白质 淀粉 高级脂肪酸 甘油 氨基酸 水解',{
 task:'切换淀粉、油脂和蛋白质，先据结构预测，再逐步核对完全水解的产物。',pages:[114,115,116,117],
 question:'淀粉、油脂和蛋白质完全水解，都会得到葡萄糖吗？',panel:'从结构追踪产物',
 controls:[select('i','选择营养物质',digest.map(r=>r[0]),3),select('step','比较反应前后',['结构线索','发生水解','看产物'],3)],
 initial:{i:1},play:['step',2100],source:'根据第 114—117 页。油脂按酸性条件下的完全水解讨论。色块表示组成关系，省略水和中间产物，不表示真实结构。',

 view:({i,step})=>{
   const [name,product,clue,type,tip]=digest[i],split=step===2
   let art=tag(380,32,split?product:clue,teal,mint,351,49,22)
   const link=(x,y,u,v)=>split?'':line(x,y,u,v,step===1?ochre:muted,4,step===1?dash:'')
   if(i===1){
     const x=split?158:246
     art+=box(x-63,74,126,185,sky,15)+text(x,173,split?'甘油':'甘油部分',21,blue,true)
     art+=times(3,k=>{
       const y=104+62*k,a=split?528:460
       return link(x+64,y,a-118,y)+tag(a,y,split?'高级脂肪酸':'脂肪酸部分',ochre,cream,232,46,20)
     })
   }else{
     const w=split?145:121
     art+=times(4,k=>link(380+(k-2)*w,161,380+(k-1)*w,161))
     art+=times(5,k=>{
       const c=i===0?teal:[blue,ochre,plum,teal,blue][k]
       return box(380+(k-2)*w-52,123,104,76,white,split?36:12,c,2)+
         text(380+(k-2)*w,169,split?product:i===0?'糖单元':'残基',21,c,true)
     })
   }
   art+=text(380,305,split?'比较三类产物的差别。':step?'虚线标出示意的连接位置。':'预测水解后有哪些小分子。',21,muted,true)
   return {art,stats:[['起始物质',name],['所属类别',type],['完全水解所得',split?product:'待预测']],tip}
 }
})


// 从教材的观察记录回到可检验的论证。只比较图文证据，不演示实验操作。
const artemisinin=[
 ['1969','寻找线索','古代文献中的线索与不同提取物的效果','不同的提取方法可能影响所得成分。','有效成分的化学式','文献和早期观察可以引出问题。若多个条件同时改变，不能只凭一种提取物的表现确定原因。'],
 ['1972','获得晶体','研究小组分离出具有抗疟作用的晶体','把研究对象缩小到具体化合物。','每个原子的位置','分离晶体有助于研究纯物质。晶体的外观不能代替组成分析和结构测定。'],
 ['1973','确定组成','高分辨率质谱数据与碳氢分析数据','分子式为 C₁₅H₂₂O₅，共有 42 个原子。','原子在空间的排布','分子式记录原子种类和个数。原子数相同的分子可能有不同结构，排列方式需要其他证据。'],
 ['1975','测定结构','波谱与化学证据提供片段，再利用 X 射线衍射','研究人员确定了原子在空间的位置。','所有衍生物的效果','先有关于片段的认识，再利用衍射等证据确定空间排布。结构证据与实际使用效果的证据不同。'],
 ['2001','实际应用','世界卫生组织推荐以青蒿素为基础的联合疗法','从化合物研究走向实际应用。','适用于所有疾病','教材以此说明科研对社会的意义。药物用途需有相应研究支持，不能仅凭结构相似就扩大结论。']
]
add('111','artemisinin','从青蒿素分子式到空间结构',7,'青蒿素 化学方法 屠呦呦 组成 结构 质谱 衍射 科学史',{
 task:'按年份选取研究证据，判断每项能解决什么问题，再查看哪些结论还不能确定。',pages:[5,6,7],
 question:'已知青蒿素分子有 42 个原子，还需要哪些证据确定结构？',panel:'沿研究历程取证',
 controls:[select('i','研究节点',artemisinin.map(d=>d[1]),3),select('stage','证据能说到哪一步',['看材料','看结论','看边界'],3)],
 initial:{i:2,stage:1},play:['i',4600],source:'据第 6—7 页及图 1-1-12 选取五个节点，年份位置不按时间比例。只讨论研究证据。',
 view:({i,stage})=>{
   const [year,node,given,answer,limit,tip]=artemisinin[i]
   let art=line(83,43,677,43,faint,4)+line(83,43,83+i*148.5,43,teal,4)
   art+=times(5,j=>{
     const x=83+148.5*j
     return selectable('i',j,artemisinin[j][1],box(x-70,3,140,85,'transparent')+tag(x,43,artemisinin[j][0],i===j?white:ink,i===j?teal:pale,95,47,23))
   })
   art+=box(13,95,734,214,pale,16)
   art+=times(3,j=>{
     const y=129+68*j,c=[blue,teal,ochre][j],s=[given,answer,limit][j]
     return selectable('stage',j,['看材料','看结论','看边界'][j],tag(95,y,['材料','有据可说','仍未知'][j],j<=stage?white:muted,j<=stage?c:white,130,46,19)+
       text(179,y+7,j<=stage?s:'点选本行查看',21,j<=stage?ink:muted,j<=stage,'start'))
   })
   return {art,stats:[['研究节点',node],['年份',year+' 年'],['当前关注',['研究资料','证据支持','推理边界'][stage]]],tip}
 }
})

const sodiumNotes=[
 ['位置','浮在水面','钠的密度小于水的密度','0.97 g·cm⁻³','比较钠的密度和同温度下水的密度，能解释浮在水面这一现象。不能仅凭漂浮判断钠与水是否反应。'],
 ['外形','呈球状','反应放热，钠的熔点较低','熔点 97.8 ℃','金属钠熔化后，表面张力使液滴接近球形。熔化属于物理变化，可伴随放热的化学反应发生。'],
 ['气泡','有气体产生','气泡本身不足以确定气体种类','产物之一为 H₂','据教材反应式可知气体为氢气。只见气泡，尚不足以独立确定气体的成分。'],
 ['显色','含酚酞的水溶液变红','指示剂的颜色支持溶液显碱性','产物之一为 NaOH','颜色变化支持碱性的判断。要确定具体生成物，还需结合反应物的组成和其他证据。']
]
add('112','sodium','钠与水的观察证据',11,'钠 物理性质 密度 熔点 金属钠 酚酞 观察 推断',{
 task:'点选水面位置、外形、气泡和显色四条记录，把直接观察与性质推断分开。',pages:[11,12,20],
 question:'钠浮在水面并呈球状，这两条观察分别支持什么推断？',panel:'区分观察与解释',
 controls:[select('i','选一条观察记录',sodiumNotes.map(d=>d[0])),select('stage','查看层次',['观察记录','性质解释'])],
 initial:{i:1,stage:1},source:'据图 1-2-3 和第 12、20 页。分项示意，不按实际大小。钠遇水反应剧烈，严禁自行尝试。',
 view:({i,stage})=>{
   const [name,note,why,value,tip]=sodiumNotes[i]
   const fill=i===3?'#f0acc6':'#c9e6f6'
   let art=box(14,19,281,283,pale,18)+box(30,148,249,123,fill,3)+line(30,148,279,148,i===3?'#bc4973':blue,3)
   if(i<2){
     art+=dot(155,172,38,'#abc1cd','#697f89',2)+dot(144,157,11,'#d6e1e7')
     art+=path('M122 148Q154 152 188 148','none',blue,1.6,dash)
     art+=text(154,79,i?'外形近似球状':'水面与钠相交',22,ink,true)+arrow(154,93,154,132,teal,3)
   }else if(i===2){
     art+=times(7,j=>dot(74+23*j,144-(j*31)%90,7+2*(j%3),white,blue,1.6))
   }else art+=text(154,101,'酚酞显色',23,rose,true)
   art+=text(154,234,'水溶液',22,ink,true)
   art+=tag(400,46,'观察到',blue,sky,150,47,21)+text(329,117,note,23,ink,true,'start')+line(328,145,732,145,faint,2)+
     tag(400,193,'可解释',teal,mint,150,47,21)+text(329,264,stage?why:'先依据观察提出解释。',20,ink,true,'start')
   return {art,stats:[['观察角度',name],['教材线索',stage?value:'待核对']],tip}
 }
})

const chlorideRows=[
 ['钠','Na','NaCl',1,'每个 Na 对应一个 Cl。取两个 Na 可与一个 Cl₂ 所含的两个 Cl 配对。'],
 ['铁','Fe','FeCl₃',3,'此例中铁的化合价升至 +3。两个铁原子对应六个氯原子，不能套用铁与稀盐酸反应的结论。'],
 ['铜','Cu','CuCl₂',2,'每个铜原子对应两个氯原子，铜的化合价为 +2。比较钠、铁、铜，氯的化合价均为 −1。'],
 ['氢','H','HCl',1,'氯化氢中氢的化合价为 +1，氯为 −1。这是共价化合物，按化合价计数不表示形成了自由离子。']
]
add('112','chlorides','四种氯化物的组成与价态',17,'氯气 金属 氢气 氯化物 氯化铁 化合价 原子守恒',{
 task:'切换钠、铁、铜和氢，按一个化学式单位数氯原子，反推另一元素的化合价。',pages:[15,16,17,20],
 question:'同为氯化物，NaCl、FeCl₃ 和 CuCl₂ 中的氯原子数为何不同？',panel:'核对元素的个数比',
 controls:[select('i','与氯结合的元素',chlorideRows.map(r=>r[0]),4),select('stage','图中信息',['看组成','标价态','核总和'],3)],
 initial:{i:1,stage:1},play:['stage',1900],source:'按第 17 页列出的生成物计数。图示表示组成比，不代表晶体中的分子或空间结构。氯气有毒，不作实验演示。',
 view:({i,stage})=>{
   const [name,atom,product,n,tip]=chlorideRows[i]
   let art=box(18,12,435,297,pale,16)+text(235,64,product,30,ink,true)+bead(119,171,atom,blue,32)
   art+=times(n,j=>bead(241+67*j,171,'Cl',teal,29))
   art+=text(119,248,stage?'+'+n:'1 个',23,blue,true)+text(241+33.5*(n-1),248,stage?'各 −1':n+' 个',23,teal,true)
   art+=tag(602,62,'化合价代数和',ink,sky,246,51,21)+text(602,147,stage===2?'(+'+n+') + '+n+' × (−1)':'用组成比核算',23,ink,true)+
     text(602,219,stage===2?'= 0':'？',33,teal,true)+text(602,281,'中性化合物',21,muted)
   return {art,stats:[['组成比',atom+' ∶ Cl = 1 ∶ '+n],[name+'的化合价',stage?'+'+n:'待推断'],['氯的化合价',stage?'−1':'待推断']],tip}
 }
})


add('113','stoichiometry','化学计量数与反应后剩余量',30,'物质的量 化学计量数 恰好完全反应 过量 锌 盐酸 定量关系',{
 task:'固定一侧的起始份数，改变另一侧，找到恰好反应的配比，再判断剩余物质。',pages:[29,30],
 question:'锌与盐酸中的 HCl 按 1∶2 反应，若起始量不成比例，怎样算反应量？',panel:'配对化学计量数',
 controls:[slide('zn','起始 Zn',1,6,1,v=>v+' 份'),slide('hcl','起始 HCl',2,12,2,v=>v+' 份'),select('stage','计数层次',['投入','配对','结果'],3)],
 initial:{zn:4,hcl:6,stage:1},play:['stage',2200],source:'由第 30 页的反应关系拓展。每份表示相同的物质的量，仅作理论计数。按足以完全反应的理想情形讨论。',
 view:({zn,hcl,stage})=>{
   const n=Math.min(zn,hcl/2),excess=zn===hcl/2?'都无剩余':zn>n?'Zn 剩 '+(zn-n)+' 份':'HCl 剩 '+(hcl-2*n)+' 份'
   let art=box(18,8,724,56,pale,13)+text(380,45,'Zn + 2HCl → ZnCl₂ + H₂↑',25,ink,true)
   art+=times(6,k=>{
     const x=154+88*k,on=k<n,c=!stage?blue:on?teal:ochre
     let row=stage&&on?box(x-39,80,78,142,mint,10):''
     if(k<zn)row+=box(x-21,88,42,42,c,7)+text(x,116,'1',19,white,true)
     if(k<hcl/2)row+=dot(x-18,184,16,c)+dot(x+18,184,16,c)
     return row
   })
   art+=text(59,117,'Zn',22,ink,true)+text(59,191,'HCl',22,ink,true)+line(32,238,728,238,faint,2)
   art+=text(380,285,!stage?'预测最多能有几组按 1∶2 反应。':stage===1?'绿色为成组配对，橙色为多余部分。':'生成 ZnCl₂ 和 H₂ 各 '+n+' 份，'+excess+'。',21,ink,true)
   return {art,stats:[['可反应的组数',stage?n:'待计算'],['消耗 HCl',stage===2?2*n+' 份':'待核对'],['剩余情况',stage===2?excess:'待核对']],
     tip:'按化学计量数比较 n(Zn) 与 n(HCl)/2，取较小值确定反应量。1∶2 约束的是消耗的物质的量，不要求起始量也满足这一比例。'}
 }
})

// 每个记录分别保留反应物和产物的存在形式。灰色带删除线的项在两侧相同。
const netRows=[
 ['中和','HCl + NaOH → NaCl + H₂O',['H⁺','Cl⁻','Na⁺','OH⁻'],['H₂O','Na⁺','Cl⁻'],['Cl⁻','Na⁺'],'H⁺ + OH⁻ → H₂O','两侧净电荷均为 0','盐酸和氢氧化钠溶液中的强电解质按离子表示。水保留化学式，Na⁺ 和 Cl⁻ 在两侧相同。'],
 ['沉淀','BaCl₂ + Na₂SO₄ → BaSO₄↓ + 2NaCl',['Ba²⁺','2Cl⁻','2Na⁺','SO₄²⁻'],['BaSO₄↓','2Na⁺','2Cl⁻'],['2Cl⁻','2Na⁺'],'Ba²⁺ + SO₄²⁻ → BaSO₄↓','两侧净电荷均为 0','钡离子和硫酸根离子结合为难溶的硫酸钡。两侧钠离子和氯离子的系数也相同，可以同时约去。'],
 ['两类变化','H₂SO₄ + Ba(OH)₂ → BaSO₄↓ + 2H₂O',['2H⁺','SO₄²⁻','Ba²⁺','2OH⁻'],['BaSO₄↓','2H₂O'],[],'2H⁺ + SO₄²⁻ + Ba²⁺ + 2OH⁻ → BaSO₄↓ + 2H₂O','两侧净电荷均为 0','按教材稀溶液模型，既有水生成又有硫酸钡析出。没有可约去的旁观离子，水和沉淀的物质的量之比是 2∶1。'],
 ['难溶物','CaCO₃ + 2HCl → CaCl₂ + H₂O + CO₂↑',['CaCO₃','2H⁺','2Cl⁻'],['Ca²⁺','2Cl⁻','H₂O','CO₂↑'],['2Cl⁻'],'CaCO₃ + 2H⁺ → Ca²⁺ + H₂O + CO₂↑','两侧净电荷均为 +2','碳酸钙是难溶固体，保留化学式。稀盐酸足量时生成二氧化碳和水。离子方程式两侧净电荷相等，未必等于零。']
]
add('122','net','从化学方程式到离子方程式',60,'离子反应 离子方程式 拆写 旁观离子 电荷守恒 硫酸钡 复分解反应',{
 task:'选择一种反应，辨认哪些物质要拆写，约去两侧相同离子，再核对原子数和电荷。',pages:[58,59,60,61],
 question:'每个离子方程式都要删去旁观离子吗？两侧总电荷一定为零吗？',panel:'分步核对书写过程',
 controls:[select('i','比较四个实例',netRows.map(r=>r[0])),select('stage','书写环节',['写式','拆分','约去','核对'],4)],
 initial:{i:3,stage:2},play:['stage',2600],source:'依据第 59—61 页。中间两行的各项按水溶液中主要存在形式列示。灰色划线项表示两侧相同的离子。',
 view:({i,stage})=>{
   const [,raw,left,right,both,net,charge,tip]=netRows[i]
   let art=box(11,4,738,55,pale,12)+text(380,41,raw,23,ink,true)
   art+=times(2,k=>{
     const y=109+76*k,row=k?right:left
     let body=tag(80,y,k?'生成物':'反应物',white,k?teal:blue,121,46,20)
     if(!stage)return body+text(420,y+7,'先写出溶液中的主要微粒。',20,muted)
     return body+times(row.length,j=>{
       const off=both.includes(row[j])&&stage>=2,x=233+j*149
       return tag(x,y,row[j],off?muted:k?teal:blue,off?pale:k?mint:sky,130,49,23)+(off?line(x-47,y+1,x+47,y+1,ink,2.5):'')
     })
   })
   const s=['哪些物质应保留化学式？','比较两侧，哪些离子在反应前后没有改变？',both.length?'将划线的旁观离子同时约去。':'没有相同项，全部保留。',net][stage]
   art+=box(11,238,738,72,stage===3?mint:pale,12)+text(380,283,s,i===2&&stage===3?21:23,ink,true)
   return {art,stats:[['可约去的离子',stage>=2?both.length+' 种':'待判断'],['电荷核对',stage===3?charge:'待核对']],tip}
 }
})

const metalRows=[
 ['热还原','Fe₂O₃','Fe',3,'一氧化碳提供还原能力','一氧化碳中的碳从 +2 升到 +4 价，铁从 +3 价到 0 价。Fe₂O₃ 中有两个铁原子，按一个化学式单位共计得到 6 个电子。'],
 ['金属置换','CuSO₄','Cu',2,'铁失去电子形成 Fe²⁺','在铁置换铜的反应中，铜离子得到电子，铁原子失去电子，两个元素的化合价向相反方向变化。'],
 ['电解','Al₂O₃','Al',3,'电子由外电路送入阴极','按教材模型，铝元素从 +3 价降到 0 价。电解时使用熔融电解质，需外加电源，阴极发生还原。电源提供能量，电荷在整个电路中守恒。']
]
add('123','smelting','金属冶炼的共同转化',71,'氧化还原反应 金属冶炼 热还原法 置换反应 电解法 电子守恒',{
 task:'切换三种冶炼方法，按每个金属原子和每个原料化学式单位分别核算电子数。',pages:[71,72,75],
 question:'从金属化合物得到金属单质，三种方法中金属元素的变化有何共同点？',panel:'核算目标金属得电子数',
 controls:[select('i','冶炼原理',metalRows.map(r=>r[0]),3),select('basis','计数基准',['一个金属原子','一个化学式单位'])],
 initial:{i:0,basis:1},source:'据第 71 页归纳。按金属的化合价变化计电子数，铁按 Fe₂O₃ 到单质的总变化计。省略其他物质和工艺过程。',
 view:({i,basis})=>{
   const [name,raw,metal,val,note,tip]=metalRows[i],count=basis&&i!==1?2:1
   let art=tag(169,40,raw,blue,sky,206,48,23)+tag(596,40,'金属 '+metal,teal,mint,206,48,23)
   art+=times(count,j=>{
     const y=count===2?116+j*86:156
     return tag(169,y,metal+'　+'+val+' 价',ink,pale,208,56,22)+tag(596,y,metal+'　0 价',ink,pale,208,56,22)+
       arrow(283,y,476,y,teal,3,true)+text(380,y-14,'得 '+val+'e⁻',21,teal,true)
   })
   art+=text(380,287,note,22,ink,true)
   return {art,stats:[['原理',name],['核算金属原子数',count+' 个'],['共得到电子',count*val+' 个']],tip}
 }
})

add('131','circuit','电路板上的铜去了哪里',96,'印刷电路板 蚀刻 铁离子 铜 亚铁离子 氧化还原反应 金属回收',{
 task:'对照铜箔覆盖区和裸露区，移动变化进度，核对进入溶液的铜和铁离子得电子数。',pages:[88,96],
 question:'铜箔消失的区域，铜元素去了哪里？铁离子的数目怎样变化？',panel:'追踪铜和铁的形态',
 controls:[select('focus','图示内容',['铜箔区域','离子变化']),slide('t','示意的转化进度',0,6,1,v=>v+' / 6')],
 initial:{t:3},play:['t',880],source:'第 96 页第 12 题情境。左图颜色区分覆盖与裸露区域，无实物操作。每格铜与离子圆点均按相同物质的量计。',
 view:({focus,t})=>{
   let art=box(16,14,335,294,mint,15)+box(361,14,382,294,pale,15)
   const pattern=[1,1,0,1,0,1,0,1,0,1,1,1,0,0,1]
   let n=0
   art+=text(184,53,'铜箔图案',22,ink,true)+times(15,j=>{
     const mask=pattern[j],gone=!mask&&n++<t
     const x=47+j%5*55,y=79+Math.floor(j/5)*52
     return box(x,y,53,50,mask?teal:gone?white:'#da8c42',6)+(mask&&focus===0?text(x+27,y+31,'保',17,white,true):'')
   })
   art+=text(184,280,focus?'白色处的铜进入溶液':'绿色被保护，橙色裸露',19,muted,true)
   art+=text(552,54,'溶液中的离子',22,ink,true)
   art+=times(3,j=>{
     const y=105+54*j,count=[t,12-2*t,2*t][j],c=[ochre,plum,blue][j]
     return text(414,y+7,['Cu²⁺','Fe³⁺','Fe²⁺'][j],20,c,true)+times(count,k=>dot(468+21*k,y,8.4,c))
   })
   art+=text(552,275,'Cu + 2Fe³⁺ → Cu²⁺ + 2Fe²⁺',21,ink,true)
   return {art,stats:[['转入溶液的铜',t+' 份'],['消耗 Fe³⁺',2*t+' 份'],['电子转移量',2*t+' 份']],
     tip:'每个铜原子失去两个电子，两个铁离子各得到一个电子。裸露处的铜以 Cu²⁺ 进入溶液，受保护处的铜仍留在板上。'}
 }
})


const chlorineViews=[
 ['干湿对照','红纸条褪色','水参与变化','干燥红纸条未见褪色，湿润红纸条褪色。干湿对照支持水参与变化。要明确漂白物质的身份，还需其他证据。'],
 ['氯水成分','有分子和离子','氯水是混合物','溶解的 Cl₂ 有一部分与水反应。HCl 主要以 H⁺ 和 Cl⁻ 存在，HClO 是弱酸，少量电离。水也会微弱电离。'],
 ['氯的价态','0 价分向两侧','同种元素有升有降','形成 HCl 时氯从 0 价降至 −1 价，形成 HClO 时氯从 0 价升至 +1 价。每个方向各涉及一个氯原子。'],
 ['光照影响','次氯酸分解','漂白作用减弱','氯水的黄绿色与溶解的 Cl₂ 有关，漂白作用主要来自 HClO。光照下 HClO 易分解，不能单凭颜色推断漂白能力。']
]
add('112','chlorine','氯气与水的反应',18,'氯气与水的反应 氯气与水 氯水成分 液氯 次氯酸 漂白作用 红纸条 光照 化合价',{
 task:'先比较干湿红纸条，再分辨氯水中的分子和离子，追踪氯的价态与漂白作用。',pages:[17,18,19,20,21,55,77,102],
 question:'湿润红纸条褪色，能直接断定是 Cl₂ 使它褪色吗？',panel:'从证据到氯水成分',
 controls:[select('i','观察角度',chlorineViews.map(r=>r[0])),select('stage','图中信息',['先推断','看解释'])],
 initial:{i:1,stage:1},play:['i',4400],source:'据图 1-2-12 和第 55、77、102 页。微粒按电离模型补充，不计数量比例。氯气有毒，严禁自行尝试。',
 view:({i,stage})=>{
   const [name,see,result,tip]=chlorineViews[i]
   let art=''
   if(i===0){
     art=times(2,j=>{
       const x=193+374*j
       return box(x-174,13,348,200,pale,14)+text(x,56,j?'湿润红纸条':'干燥红纸条',23,ink,true)+
         box(x-105,87,210,48,j?white:'#c54f53',6,'#97aebd',1.4)+text(x,183,j?'红色褪去':'红色保持',21,ink,true)
     })+text(380,274,stage?'两份记录的关键差别是有无水参与。':'先指出两份记录中的关键差别。',22,teal,true)
   }else if(i===1){
     art=box(15,10,730,56,pale,14)+text(380,46,'Cl₂ + H₂O ⇌ HCl + HClO',24,ink,true)
     art+=times(2,j=>{
       const y=j?197:115,row=j?['H⁺','Cl⁻','ClO⁻','OH⁻']:['Cl₂','H₂O','HClO'],c=j?teal:blue
       return text(70,y+7,j?'离子':'分子',22,c,true)+times(row.length,k=>tag(205+142*k,y,stage?row[k]:'？',c,j?mint:sky,123,53,23))
     })
     art+=text(380,290,stage?'HClO、ClO⁻ 和 Cl⁻ 是不同的微粒。':'哪些微粒来自电离？哪些仍以分子形式存在？',21,ink,true)
   }else if(i===2){
     art=box(14,74,178,167,pale,15)+text(103,132,'Cl₂',28,ink,true)+text(103,199,'0 价',22,ink,true)
     art+=times(2,j=>{
       const y=86+150*j,col=j?ochre:blue
       return arrow(211,157,431,y,col,3,true)+text(317,j?236:89,stage?j?'失 1e⁻':'得 1e⁻':'？',20,col,true)+
          box(450,y-54,290,108,j?cream:sky,15)+text(595,y-11,j?'HClO':'HCl',25,col,true)+text(595,y+31,stage?j?'氯为 +1 价':'氯为 −1 价':'氯为几价？',21,ink,true)
     })
   }else{
     art=box(15,10,730,61,pale,15)+text(380,50,'光照下　2HClO → 2HCl + O₂↑',25,ink,true)
     art+=times(2,j=>{
       const x=190+380*j,c=j?teal:blue
       return box(x-168,98,336,140,j?mint:sky,13)+text(x,144,j?'主要漂白成分':'黄绿色的来源',22,ink,true)+text(x,204,stage?j?'HClO':'溶解的 Cl₂':'？',25,c,true)
     })
     art+=text(380,294,'颜色能直接衡量漂白能力吗？',21,muted,true)
   }
   return {art,stats:[['观察角度',name],['图示线索',see],['判断',stage?result:'待推断']],tip}
 }
})

const acidRoles=[
 ['吸水性','原有的水分子','水被吸收','水原已存在','浓硫酸可以吸收现成的水分子。气体若本身也能与浓硫酸反应，就不能靠它单纯除去水分。'],
 ['脱水性','有机物中的氢和氧','水的组成比','氢氧原子数比 2∶1','脱水涉及原有物质的化学变化。图中以蔗糖炭化的简化模型计数，不能把脱水理解成移去本来就存在的水分子。'],
 ['氧化性','硫的化合价','部分硫降价','+6 → +4','铜与热的浓硫酸反应时，硫酸一部分转入硫酸盐，一部分被还原成二氧化硫。并非所有硫原子都降价。'],
 ['钝化','铁、铝的表面','表面形成致密膜','后续反应受阻','教材讨论常温、浓硫酸与铁或铝的情形。保护膜的形成涉及化学变化。反应受阻不能解释为金属完全没有反应。']
]
add('132','acidroles','吸水、脱水与氧化的证据',103,'硫酸 浓硫酸 氧化性 脱水性 吸水性 钝化 蔗糖炭化',{
 task:'先判断水是原来就有还是由氢、氧形成，再对照硫的降价与金属表面的变化。',pages:[103],
 question:'吸水与脱水都涉及水，变化前的水以什么形式存在？',panel:'比较四种证据',
 controls:[select('i','课本中的概念',acidRoles.map(r=>r[0])),select('stage','模型信息',['看线索','看变化'])],
 initial:{i:1,stage:1},source:'据第 103 页及图 3-2-11 简化。仅对照组成、价态与表面结构。浓硫酸具有强腐蚀性，严禁自行实验。',
 view:({i,stage})=>{
   const [name,clue,result,delta,tip]=acidRoles[i]
   let art=tag(380,33,clue,ink,pale,384,48,22)
   if(i<2){
     art+=box(19,81,329,153,sky,12)+box(410,81,329,153,mint,12)+arrow(353,159,404,159,teal,3)
     if(i){
       art+=text(183,147,'C₁₂H₂₂O₁₁',28,blue,true)+text(183,196,'蔗糖分子中的原子',19,ink,true)
       if(stage)art+=text(574,144,'12 C + 11 H₂O',25,teal,true)+text(574,195,'只示意组成关系',19,ink,true)
     }else{
       art+=water(107,151)+water(249,153)
       if(stage)art+=text(574,147,'水分减少',23,teal,true)+text(574,193,'原有的水被吸收',19,ink,true)
     }
     if(!stage)art+=text(574,172,'？',32,muted,true)
   }else if(i===2){
     art+=tag(138,162,'H₂SO₄　+6',ink,pale,217,59,23)
     art+=times(2,j=>{
       const y=111+j*105
       return arrow(258,164,427,y,j?blue:teal,3,true)+tag(579,y,stage?j?'SO₂　+4':'硫酸盐　+6':'？',j?blue:teal,j?sky:mint,276,65,22)
     })
   }else{
     art+=box(115,147,530,95,'#cbdbe5',4)+text(380,206,'金属内部',22,ink,true)
     if(stage)art+=box(115,126,530,22,teal,3)+text(380,106,'致密的氧化膜',21,teal,true)
     else art+=text(380,111,'表面出现了什么变化？',20,ink,true)
   }
   art+=text(380,298,stage?result:'寻找能解释该现象的证据。',22,ink,true)
   return {art,stats:[['概念',name],['关键区别',stage?delta:'待推断']],tip}
 }
})

const sulfurCases=[
 ['两种晶体','正交硫','单斜硫','112.8 ℃','119.3 ℃','同素异形体','正交硫和单斜硫由同一种元素组成，具有不同结构和性质。教材列出的熔点不同，图中不讨论升温时可能发生的晶型转变。'],
 ['硫与铁','硫单质','FeS','0 价','−2 价','硫表现氧化性','每个硫原子的化合价从 0 降至 −2，按化合价变化计得到两个电子。铁的化合价升高。'],
 ['硫与氧','硫单质','SO₂','0 价','+4 价','硫表现还原性','每个硫原子的化合价从 0 升至 +4，按化合价变化计失去四个电子。硫单质在不同反应中的作用不同。']
]
add('132','allotropy','同素异形体与硫的两种角色',100,'硫单质 正交硫 单斜硫 同素异形体 硫化亚铁 氧化性 还原性',{
 task:'对照两种硫单质的熔点，再切换到两种含硫产物，判断硫的化合价怎样变。',pages:[99,100],
 question:'教材列举了硫的两种常见晶型。如何区分晶型差别和氧化还原作用的差别？',panel:'从物性转到价态',
 controls:[select('i','比较对象',sulfurCases.map(c=>c[0]),3),select('stage','图示内容',['只看物质','核对依据'])],
 initial:{stage:1},source:'根据第 99—100 页图文。熔点按图 3-2-7 列出，色条仅比较两数。反应只跟踪硫元素，无操作演示。',
 view:({i,stage})=>{
   const [name,a,b,v,w,result,tip]=sulfurCases[i]
   let art=times(2,j=>{
     const x=184+392*j,c=j?teal:blue
     let row=box(x-162,16,324,216,j?mint:sky,14)+text(x,64,j?b:a,25,ink,true)
     if(i===0){
       const n=j?119.3:112.8
       row+=text(x,116,'熔点',18,muted)+box(x-128,136,256,12,white,5)
       if(stage)row+=box(x-128,136,256*n/130,12,c,5)
     }else row+=tag(x,120,'硫的化合价',muted,white,185,43,20)
     return row+text(x,202,stage?j?w:v:'？',24,c,true)
   })
   if(i)art+=arrow(352,122,410,122,teal,3,true)
   art+=text(380,290,stage?result:'说出你打算比较的性质。',23,ink,true)
   return {art,stats:[['对照',name],['比较依据',i?'硫的化合价':'熔点'],['化合价变化',i&&stage?i===1?'降低':'升高':i?'待判断':'均为 0 价']],tip}
 }
})


add('133','nitric','硝酸的氧化性与氮的去向',120,'硝酸 氧化性 硝酸盐 一氧化氮 二氧化氮 氮氧化物 化合价 钝化',{
 task:'分别追踪进入硝酸盐、NO 和 NO₂ 的氮，判断哪些氮原子得到了电子。',pages:[119,120],
 question:'同一反应中进入硝酸盐和氮氧化物的氮，都会降价吗？',panel:'逐一追踪氮原子',
 controls:[select('i','产物中的含氮微粒',['NO₃⁻','NO','NO₂'],3),select('stage','图示线索',['算价态','计电子','看证据'],3)],
 initial:{i:1,stage:1},play:['stage',2200],source:'据第 119—120 页铜与硝酸的教材记录。只对比氮的形式价态。硝酸有强腐蚀性，氮氧化物有毒，严禁自行实验。',
 view:({i,stage})=>{
   const selected=['NO₃⁻','NO','NO₂'][i],out=[5,2,4][i],n=5-out
   let art=tag(145,39,'HNO₃',blue,sky,230,52,23)+tag(615,39,selected,teal,mint,230,52,23)
   art+=times(4,j=>{
     const y=103+j*40,val=5-j
     return line(82,y,684,y,faint,1.5,dash)+text(48,y+7,'+'+val,19,muted,true)
   })
   const ypos=103+40*n
   art+=dot(145,103,13,blue)+arrow(160,103,592,ypos,i?teal:muted,3,true)+dot(615,ypos,13,teal)
   if(stage)art+=tag(304,226,n?'每个 N 得 '+n+'e⁻':'无价态变化',ink,pale,213,46,19)
   art+=text(380,290,stage===2?['硝酸盐中的氮保持 +5 价。','NO 无色，在空气中能进一步变成 NO₂。','NO₂ 呈红棕色，不能只凭颜色判定最初产物。'][i]:'比较起点和终点的化合价。',21,ink,true)
   const tip=['转入硝酸盐的氮保持 +5 价。硝酸与金属反应时，不能把反应式中的每个氮原子都算作得电子的氮。','教材稀硝酸与铜的例子中，主要还原产物为 NO。氮从 +5 降至 +2，每个发生该变化的氮原子按得 3 个电子计。','教材浓硝酸与铜的例子中，主要还原产物为 NO₂。氮从 +5 降至 +4。其他金属或不同条件下不能直接照搬这一结论。'][i]
   return {art,stats:[['追踪微粒',selected],['氮的化合价','+5 → +'+out],['是否被还原',stage?i?'是':'否':'待判断']],tip}
 }
})

const fertilizers=[
 ['尿素','CO(NH₂)₂',2,60,'有机含氮物','尿素不含 NH₄⁺。按整数相对原子质量估算，氮的质量分数约为 46.7%，与教材所列 46.65% 的差别来自取值精度。'],
 ['磷酸二氢铵','NH₄H₂PO₄',1,115,'含氮和磷','由 NH₄⁺ 与 H₂PO₄⁻ 组成，每个化学式单位含一个氮原子。磷也是有用的营养元素，仅比较氮含量不能评价全部肥效。'],
 ['磷酸氢二铵','(NH₄)₂HPO₄',2,132,'含氮和磷','氮原子数与尿素相同，式量更大，氮的质量分数更小。铵态氮的转化与环境有关，过量可增加流失和污染风险。']
]
add('133','fertilizers','氮原子个数与氮肥含氮量',118,'氮肥 铵盐 尿素 复合化肥 磷酸二氢铵 磷酸氢二铵 氮循环 质量分数',{
 task:'选两种含相同氮原子数的物质，比较式量，再用条形图核算氮的质量分数。',pages:[118,120,121],
 question:'尿素和磷酸氢二铵都写了两个氮原子，等质量时含氮量相同吗？',panel:'读化学式算质量分数',
 controls:[select('i','化合物',fertilizers.map(f=>f[0])),select('stage','观察依据',['看组成','算含量'])],
 initial:{stage:1},source:'按第 118 页三种物质的化学式估算。相对原子质量取 H 1、C 12、N 14、O 16、P 31。仅比较纯物质的组成。',
 view:({i,stage})=>{
   const [,formula,n,m,type,tip]=fertilizers[i]
   let art=text(231,31,'物质',19,muted,true)+text(433,31,'氮的质量百分比',19,muted,true)+text(655,31,'核算',19,muted,true)
   art+=times(3,j=>{
     const [name,f,count,total]=fertilizers[j],y=78+78*j,c=i===j?teal:blue,w=count*14/total
     return selectable('i',j,name,box(13,y-32,734,66,i===j?mint:pale,11)+text(93,y+7,name,19,ink,true)+text(230,y+7,f,20,ink,true)+
      box(318,y-12,230,24,white,5)+(stage?box(318,y-12,230*w,24,c,5):'')+text(654,y+7,stage?tenths(100*w)+'%':count+' 个 N',21,c,true))
   })
   art+=text(380,304,stage?'w(N) = '+n+' × 14 / '+m+' × 100% ≈ '+tenths(n*1400/m)+'%':'先按化学式核对每个化学式单位中的氮原子个数。',21,ink,true)
   return {art,stats:[['化学式',formula],['组成线索',type],['式量（近似值）',m]],tip}
 }
})

const airbagReview=[
 ['速率','达到缓冲要求是否及时？','气体产生得快慢','达到相同气量可能用时不同。','快速产气有助于及时形成缓冲。只知道反应结束时气体很多，不能判断碰撞发生时的保护效果。'],
 ['产量','最终能否提供足够的缓冲？','产生气体的总量','快不等于总量充足。','进展很快的反应也可能只生成很少的气体。要把生成气体的总量和达到相应状态所需的时间分开考虑。'],
 ['热量','会不会同时带来热伤害？','反应中的能量变化','关注热量的释放与吸收。','安全条件也包括能量变化。只知道能及时充气，尚不能排除气体或部件温度过高等风险。'],
 ['产物','有哪些物质可能接触人员？','气体与其他生成物','还要核对毒性和腐蚀性。','要看所有生成物的性质和去向。气囊的安全性还取决于材料和控制系统，单一化学指标不足以判定。']
]
add('22P','airbag','安全气囊要核对哪些指标',72,'安全气囊 安全性 反应速率 物质变化 能量变化 汽车安全',{
 task:'选择速率、产量、热量和产物四项标准，判断一条充气记录还缺少哪些安全证据。',pages:[71,72],
 question:'只知道安全气囊能快速展开，足以判断它安全吗？',panel:'分开核对评价指标',
 controls:[select('i','关注的方面',airbagReview.map(row=>row[0])),select('stage','展示线索',['提出问题','分析依据'])],
 initial:{stage:1},source:'依据图 2-4-5 与第 72 页项目评价。图形只区分功能，省略产气材料、配方与工程参数。严禁拆解或试制。',
 view:({i,stage})=>{
   const [name,q,basis,claim,tip]=airbagReview[i],c=i>=2?ochre:teal
   let art=times(4,j=>{
     const x=106+183*j
     return selectable('i',j,airbagReview[j][0],tag(x,39,airbagReview[j][0],i===j?white:muted,i===j?c:pale,165,56,22))
   })
   art+=box(23,94,246,213,pale,14)
   if(!i){
     art+=dot(146,196,72,white,c,5)+line(146,196,146,145,c,6)+line(146,196,186,211,c,6)+dot(146,196,7,c)
     art+=times(12,j=>dot(146+60*Math.cos(j*Math.PI/6),196+60*Math.sin(j*Math.PI/6),3,c))
   }else if(i===1){
     art+=path('M55 214Q51 122 135 123Q228 113 238 182Q249 261 179 271Q69 284 55 214Z',mint,c,3)
     art+=times(12,j=>dot(93+36*(j%4),164+36*Math.floor(j/4),7,c))
   }else if(i===2){
     art+=dot(146,239,28,cream,c,4)+box(132,121,28,118,cream,14,c,4)+dot(146,239,18,c)+box(139,152,14,90,c,6)
   }else{
     art+=times(12,j=>j%3===1?box(67+44*(j%4),139+48*Math.floor(j/4),27,27,c,4):dot(80+44*(j%4),152+48*Math.floor(j/4),14,teal))
   }
   art+=text(500,141,q,22,ink,true)+line(316,168,686,168,faint,2)+text(500,218,stage?basis:'哪些信息可以回答？',22,c,true)+text(500,272,stage?claim:'点选“分析依据”核对。',20,muted)
   return {art,stats:[['正在评价',name],['单项证据',stage?'不能独立证明安全':'待判断']],tip}
 }
})

const organicObservations=[
 ['与水混合','乙醇','汽油','互溶，形成一个液相','分层，出现两个液相','乙醇与水可以任意比互溶，普通汽油中主要的烃难溶于水。汽油是混合物，此例对照的是两种材料。'],
 ['挥发性','乙醇','甘油','易挥发','较难挥发','在相近条件下，乙醇比甘油更容易挥发。两者都含醇羟基，不能仅凭含有相同官能团就推断物理性质相同。'],
 ['水中溶解性','乙酸','四氯化碳','易溶于水','难溶于水','有机化合物通常难溶于水，但也有易溶于水的实例。不能把“通常”扩大为“所有”。']
]
add('231','organicprops','有机物都难溶于水吗',81,'有机化合物 一般性质 溶解性 互溶 挥发性 乙醇 甘油 汽油 乙酸',{
 task:'对照两组水中溶解性，再比较乙醇和甘油的挥发性，找出一般规律的例外。',pages:[80,81,108,111],
 question:'“有机物一般难溶于水”能推出乙醇与水分层吗？',panel:'寻找性质的例外',
 controls:[select('i','比较依据',organicObservations.map(r=>r[0])),select('stage','查看现象',['先预测','核对'])],
 initial:{stage:1},source:'据第 81 页的现象与性质描述。蓝色代表水相，橙色代表另一液相，圆点只示意挥发倾向。仅看资料，不作实物操作。',
 view:({i,stage})=>{
   const [kind,a,b,x,y,tip]=organicObservations[i]
   let art=times(2,j=>{
     const cx=193+374*j
     let part=box(cx-178,12,356,297,pale,14)+text(cx,56,j?b:a,23,ink,true)
     if(stage&&i===1)part+=box(cx-89,187,178,50,'#c5e4df',4)+times(j?2:9,k=>dot(cx-64+(k%4)*41,160-34*Math.floor(k/4),8,teal))
     else if(stage){
       part+=box(cx-98,96,196,139,'#b9dff0',6)
       if(j)part+=box(cx-98,i===0?96:170,196,65,'#f8c086',5)
     }else part+=text(cx,181,'？',38,muted,true)
     part+=text(cx,280,stage?j?y:x:'根据结构先预测',21,ink,true)
     return part
   })
   return {art,stats:[['比较依据',kind],['能否一概而论',stage?'不能':'待判断']],tip}
 }
})


add('232','cracking','十六烷裂化后的两段碳链',96,'石油 裂化 裂解 分馏 十六烷 辛烷 辛烯 辛烷值 碳守恒',{
 task:'对照分馏与裂化，把两个产物的碳、氢数目相加，判断能否都写成辛烷。',pages:[95,96,97],
 question:'一个十六烷分子裂化得到两个八碳分子，为什么不能都是辛烷？',panel:'用原子数检验猜想',
 controls:[select('mode','石油加工方式',['分馏','裂化']),select('stage','比较组成',['看原料','作预测','核对'])],
 initial:{mode:1,stage:1},play:['stage',2400],source:'第 96 页的一种裂化形式，条件为催化剂、加热。方块只数碳原子，省略原子间的键，不展示工艺。实际裂化可有多种产物。',
 view:({mode,stage})=>{
   const split=mode&&stage>0,ok=stage===2
   let art=tag(380,39,'C₁₆H₃₄　十六烷',blue,sky,333,50,24)
   art+=times(16,k=>{
     const x=87.5+39*k+(split?(k<8?-30:30):0),c=split?k<8?teal:ochre:blue
     return box(x-18,90,36,44,c,6)+text(x,119,'C',19,white,true)
   })
   if(split){
     art+=text(194,177,'C₈H₁₈　辛烷',22,teal,true)+text(566,177,ok?'C₈H₁₆　辛烯':'另一个 C₈H₁₈ ？',22,ochre,true)
     art+=text(380,234,ok?'氢原子总数　18 + 16 = 34':'假设都为辛烷　18 + 18 = 36',23,ink,true)
     art+=text(380,290,ok?'碳、氢两种原子的个数都守恒。':'比原料多两个氢原子，猜想不成立。',21,ok?teal:rose,true)
   }else{
     art+=text(380,192,'16 个碳原子　34 个氢原子',23,ink,true)
     art+=text(380,262,!stage?'观察原料分子的组成。':'分馏利用沸点差异，十六烷分子仍为 C₁₆H₃₄。',22,ink,true)
   }
   return {art,stats:[['加工方式',mode?'裂化':'分馏'],['是否改变分子结构',mode?'改变':'不改变'],['所示变化',mode?'化学变化':'物理变化']],
     tip:mode?'只考虑教材这一条路径。相同碳数的链烯烃比烷烃少两个氢原子。汽油标号反映抗爆震性能，不能从辛烷的分子式读出。':'分馏把沸点范围不同的组分分开，不能使长碳链断裂。所得馏分通常仍是混合物，图中只跟踪一个十六烷分子。'}
 }
})

const subNum=n=>String(n).replace(/[0-9]/g,s=>'₀₁₂₃₄₅₆₇₈₉'[+s])
const alkaneName=['','甲烷','乙烷','丙烷','正丁烷','正戊烷','正己烷','正庚烷']
add('231','homologs','从碳的四个价键推出烷烃通式',85,'烷烃 结构式 结构简式 同系物 碳碳单键 甲烷 乙烷 饱和链烃',{
 task:'逐次增加一个碳原子，补齐每个碳的四个价键，比较相邻烷烃相差多少个氢。',pages:[82,83,84,85],
 question:'直链烷烃每多一个碳原子，为什么只多两个氢原子？',panel:'沿碳链逐个数价键',
 controls:[slide('n','碳原子数',1,7,1,n=>n+'　'+alkaneName[n]),select('stage','结构层次',['碳骨架','补上氢','结构简式'],3)],
 initial:{n:4,stage:1},play:['n',1500],source:'依据第 83—85 页。只画无支链烷烃的平面连接关系，不表示真实键角。化学式中的 n 为正整数。',
 view:({n,stage})=>{
   const gap=84,start=380-(n-1)*gap/2,nh=2*n+2
   const formula='C'+(n===1?'':subNum(n))+'H'+subNum(nh)
   let art=tag(380,33,alkaneName[n]+'　'+(stage?formula:'待核对'),teal,mint,327,46,22)
   art+=times(n,k=>{
     const x=start+gap*k,y=168,col=k===n-1?ochre:blue
     let body=k<n-1?line(x+21,y,x+gap-21,y,ink,3):''
     if(stage===2){
       const h=n===1?4:k===0||k===n-1?3:2
       return body+box(x-30,y-22,60,45,white,9)+text(x,y+8,'CH'+subNum(h),21,col,true)
     }
     body+=text(x,y+9,'C',26,col,true)
     for(const [dx,dy] of [[0,-1],[0,1],...(k===0?[[-1,0]]:[]),...(k===n-1?[[1,0]]:[])]){
       body+=line(x+dx*19,y+dy*19,x+dx*48,y+dy*48,stage?col:faint,2.8,stage?'':dash)
       if(stage)body+=text(x+dx*67,y+dy*67+7,'H',21,ink,true)
     }
     return body
   })
   art+=text(380,296,stage?'可接氢的价键数　4 × '+n+' − 2 × '+(n-1)+' = '+nh:'虚线表示还可以连接氢的价键。',22,ink,true)
   return {art,stats:[['碳碳单键',n-1+' 个'],['碳氢键',stage?nh+' 个':'待预测'],['通式',stage?'CₙH₂ₙ₊₂':'待归纳']],
     tip:'每条碳碳单键占用两个碳原子各一个价键。无环烷烃有 n−1 条碳碳键，剩余 2n+2 个价键连接氢。相邻同系物相差一个 CH₂。'}
 }
})

const dryParts=[
 ['锌筒','负极材料','锌','锌也是负极反应物','酸性锌锰干电池放电时，锌筒既是导电的负极材料，也是失去电子的反应物。不能把它只看作容器。'],
 ['碳棒','正极材料','碳','导电与收集电流','碳棒连接外电路，是教材所说的正极材料。进入正极的电子参与二氧化锰的还原，不能把碳棒当作主要得电子物质。'],
 ['二氧化锰','正极反应物','MnO₂','放电时被还原','教材将二氧化锰列为正极反应物。碳棒与二氧化锰位置相邻，却承担不同作用。'],
 ['电解质','离子导体','NH₄Cl、ZnCl₂','离子迁移传导电荷','糊状物中含有氯化铵、氯化锌等电解质。“干电池”不代表其中没有可迁移的离子。电池内部与外电路的载流粒子不同。']
]
add('222','drycell','酸性锌锰干电池剖面',57,'锌锰干电池 原电池 负极材料 正极反应物 二氧化锰 碳棒 离子导体',{
 task:'点选锌筒、碳棒和糊状物中的两种成分，区分电极材料、反应物和离子导体。',pages:[56,57],
 question:'碳棒接在正极，放电时实际得电子的主要物质是哪一种？',panel:'识别电池内部的分工',
 controls:[select('i','选取组成部分',dryParts.map(p=>p[0])),select('stage','右侧显示',['先判断','核对'])],
 initial:{i:1,stage:1},play:['i',3000],source:'依第 57 页图 2-2-15 绘制酸性锌锰干电池剖面。圆点示 MnO₂，短线示电解质，不表示电荷。严禁拆解电池。',
 view:({i,stage})=>{
   const [name,role,substance,clue,tip]=dryParts[i]
   let art=box(22,12,316,299,pale,17)
   art+=selectable('i',0,'锌筒',box(75,61,210,221,i===0?teal:'#9faebc',11))
   art+=selectable('i',3,'电解质',box(95,73,170,187,i===3?mint:'#e8eef3',4)+times(24,k=>{
     const dx=k%4,x=112+25*dx+(dx>1?61:0),y=94+28*Math.floor(k/4)
     return k%3?line(x-5,y,x+5,y,i===3?teal:muted,3):''
   }))
   art+=selectable('i',2,'二氧化锰',times(24,k=>{
     const dx=k%4,x=112+25*dx+(dx>1?61:0),y=94+28*Math.floor(k/4)
     return k%3?'':dot(x,y,10,i===2?ochre:muted)
   }))
   art+=selectable('i',1,'碳棒',box(161,29,38,214,i===1?blue:ink,6))
   art+=box(155,25,50,19,'#92a3b6',6)+text(227,42,'+',24,teal,true)+text(180,305,'−',26,blue,true)
   art+=tag(548,49,name,teal,mint,309,51,22)+text(548,122,substance,25,ink,true)+line(391,154,705,154,faint,2)
   art+=text(548,212,stage?role:'属于哪类组成部分？',23,ink,true)+text(548,271,stage?clue:'先推测放电时的作用。',19,muted,true)
   return {art,stats:[['负极材料',stage?'锌筒':'待核对'],['正极材料',stage?'碳棒':'待核对'],['正极反应物',stage?'MnO₂':'待核对']],tip}
 }
})

add('21P','ocean','海带中的碘与海水中的溴',33,'海带提碘 海水提溴 碘离子 溴离子 氧化 富集 分离提纯 卤族元素',{
 task:'分别选取碘和溴，对照富集前后与形成单质时的微粒，核对化合价及电子变化。',pages:[33,34,35,36],
 question:'海带中富含碘元素，是否说明其中已经有大量碘单质？',panel:'区分富集与变价',
 controls:[select('i','资源中的元素',['海带中的碘','海水中的溴']),select('stage','对照的变化',['原有形态','富集示意','形成单质'],3)],
 initial:{stage:1},play:['stage',2400],source:'据第 33—36 页。只追踪目标元素，省略溶剂和其他离子。面积示意相对体积，箭头仅表示形态变化，不代表提取工艺。',
 view:({i,stage})=>{
   const atom=i?'Br':'I',ion=atom+'⁻',element=atom+'₂',changed=stage===2
   let art=times(2,j=>{
     const x=190+380*j,solid=j&&changed,small=j&&stage===1,w=small?194:298,c=j?teal:blue
     let body=text(x,42,j?['对照','同量溶质富集','化学转化'][stage]:i?'海水中的溴离子':'海带中碘化物的碘',21,ink,true)
     body+=box(x-w/2,72,w,147,j?mint:sky,12)
     body+=times(6,k=>{
       const y=112+66*Math.floor(k/3),cx=x+(k%3-1)*(small?61:85)
       if(!solid)return tag(cx,y,ion,c,white,55,44,19)
       if(k%2)return ''
       const pos=x+(k/2-1)*91
       return tag(pos,144,element,c,white,74,51,22)
     })
     body+=text(x,264,solid?'0 价　3 个分子':'−1 价　6 个离子',21,c,true)
     return body
   })
   art+=arrow(344,144,416,144,teal,3,true)+text(380,311,changed?'2'+ion+' → '+element+' + 2e⁻':stage?'浓度增大，价态保持不变。':'目标元素最初以化合态存在。',21,ink,true)
   return {art,stats:[['起始微粒',ion],['右图微粒',changed?element:ion],['是否发生氧化',changed?'是':'否']],
     tip:'原料中的'+(i?'溴主要以溴离子':'碘主要以碘化物')+'形式存在。只靠物理富集不能产生单质。每两个'+ion+'转化成一个'+element+'时，共失去两个电子，图示三组共失去六个电子。'}
 }
})


const siliconMaterials=[
 ['芯片','高纯硅','Si','0 价','半导体','芯片中常用的半导体基材是高纯硅。硅位于第三周期第 ⅣA 族，最外层有四个电子。仅凭含硅不能判断导电性能。'],
 ['通信光纤','高纯二氧化硅','SiO₂','+4 价','低损耗传光','石英和水晶的主要成分是二氧化硅。高纯二氧化硅可用于制造通信光纤，不应把光纤的主要成分写成硅单质。'],
 ['普通玻璃','硅酸盐材料','含多种成分','一般为 +4 价','透光等性质','普通玻璃属于硅酸盐材料，含有多种成分，不宜只用 SiO₂ 一个化学式表示。玻璃的种类很多，性质并不相同。'],
 ['硅酸盐水泥','硅酸盐等','如 2CaO·SiO₂','+4 价','胶凝性','水泥是多种物质组成的混合物。教材列举硅酸三钙、硅酸二钙和铝酸三钙等。图中选取硅酸二钙说明硅的化合价。']
]
add('213','silicon','芯片、光纤和玻璃中的硅',29,'硅 半导体 二氧化硅 硅酸盐 非金属材料 光导纤维 芯片 水泥',{
 task:'切换芯片、光纤、玻璃和水泥，先按用途预测主要材料，再比较其中硅的价态。',pages:[28,29,30],
 question:'芯片和通信光纤都含硅，能把两种材料都写成 Si 吗？',panel:'从用途反推材料',
 controls:[select('i','用途或制品',siliconMaterials.map(r=>r[0])),select('stage','显示线索',['用途中找','看组成','核性质'],3)],
 initial:{i:1,stage:1},play:['stage',2500],source:'第 28—30 页及图 1-3-6。图形示意制品用途，化学式只对应选定的成分，不能代表整件制品。',
 view:({i,stage})=>{
   const [item,material,composition,val,prop,tip]=siliconMaterials[i]
   let art=box(12,11,311,300,pale,16)
   if(i===0){
     art+=times(8,k=>line(56,84+20*k,274,84+20*k,blue,7)+line(95+20*k,51,95+20*k,262,blue,6))
     art+=box(77,69,176,180,ink,13)+box(97,89,136,140,teal,8)+times(4,k=>line(122,116+27*k,208,116+27*k,mint,4))
   }else if(i===1){
     art+=times(4,k=>{
       const y=95+39*k
       return path('M44 '+y+' Q109 '+(y+44)+' 168 '+y+' T281 '+y,'none',k%2?blue:teal,13)+dot(280,y,9,cream,ochre)
     })
   }else if(i===2){
     art+=times(3,k=>path('M'+(70+38*k)+' 106l116 -41v154l-116 41Z','#7fcbd14d',blue,2.5))
     art+=line(170,135,232,114,white,6)
   }else{
     art+=box(43,181,116,62,'#8ba3ad',4)+box(170,181,116,62,'#a2bac4',4)+box(106,108,116,62,'#7895a3',4)
     art+=times(35,k=>dot(56+(k*27)%217,193+(k*17)%38,2.3,'#cee3ea'))
   }
   art+=tag(533,56,item,teal,mint,292,56,22)+text(533,138,stage?material:'主要材料是什么？',24,ink,true)
   art+=text(533,193,stage?composition:'请先判断物质类别。',22,blue,true)+line(368,224,698,224,faint,2)
   art+=text(533,272,stage===2?'关键性质　'+prop:'性质与用途有什么联系？',20,muted,true)
   return {art,stats:[['共同元素','硅'],['材料线索',stage?material:'待预测'],['所示成分中硅的价态',stage?val:'待计算']],tip}
 }
})

const polymers=[
 ['塑料','线型高分子','可发生相对滑移','教材以聚乙烯等热塑性塑料为例。适宜条件下，线型高分子链之间能相对运动。不同塑料的行为还受链结构和添加剂影响。'],
 ['交联塑料','网状高分子','交联限制滑移','以固化的热固性塑料为例。不同链通过化学键交联，不能像普通热塑性塑料那样反复受热软化成型。'],
 ['橡胶','卷曲的链段','拉伸后可回缩','适度拉伸时，原来卷曲的链段变得伸展。撤去外力，链段可重新卷曲，表现出高弹性。伸展主要源于构象改变。'],
 ['合成纤维','较整齐的链段','链段沿纤维取向','部分合成纤维中的高分子链在纤维方向上有较明显取向。纤维还包括棉花、羊毛等天然纤维，不能从用途直接认定来源。']
]
add('232','materials','高分子链如何滑移与回缩',103,'塑料 高分子材料 橡胶 纤维 交联 热塑性 热固性 高弹性 聚乙烯',{
 task:'对照线型和交联结构的相对滑移，再观察橡胶链段拉伸与回缩，说明性能差别。',pages:[101,102,103,104],
 question:'长链可以滑移、被交联限制或在拉伸后回缩，这些会怎样影响材料性能？',panel:'观察高分子链的运动',
 controls:[select('i','材料示例',polymers.map(p=>p[0])),slide('t','示意进度',0,100,2,v=>v+'%')],
 initial:{i:2,t:40},play:['t',94],source:'据第 101—103 页作定性示意。曲线表示局部链段，未画真实化学键和长度。各图比较不同性质，不代表同一测试。',
 view:({i,t})=>{
   const [,clue,action,tip]=polymers[i],u=t/100,wave=Math.sin(Math.PI*u)
   const colors=[teal,blue,plum,ochre,teal],count=i===3?5:3
   const x0=(j)=>i===2?213-133*wave:i===3?144-49*u:98+(j%2===1?-1:1)*(i===0?78*u:0)
   const x1=(j)=>i===2?547+133*wave:i===3?616+49*u:662+(j%2===1?-1:1)*(i===0?78*u:0)
   const y=(j,v)=>i===3?92+j*31+19*(1-u)*Math.sin(v*6*Math.PI):95+j*71+
      (i===2?27-20*wave:13)*Math.sin(v*(i===2?12:8)*Math.PI+j*.5)
   let art=tag(380,29,clue,ink,pale,340,42,21)+box(11,60,738,210,pale,14)
   if(i===1)art+=times(6,k=>{
     const j=k%2,v=.12+Math.floor(k/2)*.32+j*.11,x=98+564*v
     return line(x,y(j,v),x,y(j+1,v),ochre,4)
   })
   art+=times(count,j=>{
     const d=times(121,k=>(k?'L':'M')+(x0(j)+(x1(j)-x0(j))*k/120)+' '+y(j,k/120))
     return path(d,'none',colors[j],5)
   })
   if(i===2){
     const reverse=t>50
     art+=arrow(reverse?30:69,164,reverse?69:30,164,muted,3,true)+arrow(reverse?730:691,164,reverse?691:730,164,muted,3,true)
   }
   if(i===1)art+=times(2,j=>arrow(j?735:25,166,j?687:73,166,muted,3+3*u,true))
   art+=text(380,306,i===2?t===0?'卷曲状态':t===100?'回到卷曲状态':t<=50?'受力，链段舒展':'撤力，链段回缩':action,20,ink,true)
   return {art,stats:[['材料示例',polymers[i][0]],['重点观察',action]],tip}
 }
})

const foodCarbon=[
 ['淀粉与糖','淀粉中的糖单元','葡萄糖','淀粉完全水解后可得到葡萄糖。','教材从谷物中的淀粉说起。一个糖单元含六个碳原子，完全水解得到的一个葡萄糖分子仍有六个碳原子。'],
 ['糖与乙醇','葡萄糖','乙醇和二氧化碳','只有部分碳进入乙醇。','据教材的简化反应关系，葡萄糖的六个碳中有四个进入乙醇，另外两个进入二氧化碳。只按碳数核对，不能确定单个原子的具体路径。'],
 ['乙醇与乙酸','乙醇','乙酸','乙醇氧化为乙酸时碳数不变。','乙醇与乙酸的分子都含两个碳原子，所含官能团和性质不同。资料中的 pH 降低，不能单独证明一定生成了乙酸。']
]
add('23P','foodcarbon','传统食品资料中的碳去向',123,'米酒 乙醇 乙酸 淀粉 葡萄糖 二氧化碳 碳守恒 化学转化 证据推理',{
 task:'对照教材三组有机物，数清变化前后的碳，说明哪组还有碳进入无机物。',pages:[122,123,124,126],
 question:'教材说糖可以转化为乙醇，糖中的碳是否全部进入了乙醇？',panel:'用碳守恒阅读资料',
 controls:[select('i','选取一组物质',foodCarbon.map(f=>f[0])),select('stage','显示线索',['先计数','看碳去向'])],
 initial:{i:1,stage:1},source:'第 122—124 页。圆点只代表碳原子，省略其他元素及中间产物。仅阅读反应关系，图示不涉及酿制过程或条件。',
 view:({i,stage})=>{
   const [,before,after,point,tip]=foodCarbon[i],total=i===2?2:6
   let art=box(14,18,331,215,sky,13)+box(414,18,331,215,mint,13)
   art+=text(178,63,before,21,ink,true)+text(579,63,stage?after:'碳进入哪些物质？',21,ink,true)
   art+=times(total,k=>bead(178+(k-(total-1)/2)*48,144,'C',blue,20))
   art+=arrow(352,140,405,140,teal,3,true)
   if(stage&&i===1){
     art+=times(2,j=>{
       const x=489+183*j
       return box(x-52,88,104,49,white,9)+bead(x-22,113,'C',teal,18)+bead(x+22,113,'C',teal,18)+
         text(x,161,'乙醇',18,teal,true)+bead(x-26,193,'C',ochre,17)+text(x+22,199,'CO₂',19,ochre,true)
     })
   }else if(stage)art+=times(total,k=>bead(579+(k-(total-1)/2)*48,144,'C',teal,20))
   else art+=text(579,161,'？',41,muted,true)
   art+=text(380,288,stage?point:'按碳原子总数守恒作出预测。',22,ink,true)
   return {art,stats:[['起始碳原子',total+' 个'],['进入有机物',stage?(i===1?'4 个':total+' 个'):'待判断'],['进入无机物',stage?(i===1?'2 个':'0 个'):'待判断']],tip}
 }
})


add('121','electrophoresis','胶体微粒的电泳与聚沉',49,'胶体 氢氧化铁胶体 电泳 聚沉 吸附 带电微粒 电场 分散系',{
 task:'观察微粒在外电场中的迁移，调换两侧电极，再与微粒聚成大团后的沉降比较。',pages:[48,49,52],
 question:'氢氧化铁胶体中的微粒向负极移动，能说整杯胶体都带正电吗？',panel:'观察带电微粒',
 controls:[select('mode','教材中的现象',['电泳','聚沉']),select('field','电场示意',['无外电场','左负右正','左正右负'],3),slide('t','变化进度',0,100,2,v=>v+'%')],
 initial:{field:1,t:54},play:['t',64],disabled:(s,key)=>key==='field'&&s.mode===1,
 source:'据图 2-1-9 和图 2-1-10。棕色表示氢氧化铁胶体微粒，蓝色表示反号离子。位移仅作定性比较，聚沉图省略其余离子。',
 view:({mode,field,t})=>{
   const fraction=t/100,dir=mode||!field?0:field===1?-1:1
   let art=box(23,18,714,229,sky,12)
   if(!mode)art+=times(2,j=>box(43+639*j,36,35,192,field?ink:muted,6)+text(60.5+639*j,138,field?field===j+1?'−':'+':'',24,white,true))
   art+=times(12,k=>{
     const xc=200+k%4*120,yc=66+Math.floor(k/4)*65
     const x=mode?xc+(k%2===0?44:-44)*Math.min(1,fraction*2):xc+dir*fraction*97
     const y=mode?yc+Math.max(0,2*fraction-1)*(146+Math.floor(k/4)*32-yc):yc
     const moved=mode?Math.min(1,2*fraction):0
     const bx=mode?x+36-25*moved:xc+24-dir*fraction*67,by=mode?y+14-14*moved:yc+29
     return dot(x,y,16,'#ad5f33')+text(x,y+6,mode&&fraction>=.5?'':'+',19,white,true)+
        (mode&&fraction>=.5?'':dot(bx,by,11,blue)+text(bx,by+5,'−',17,white,true))
   })
   art+=text(380,296,mode?'静电排斥减弱，微粒可聚集并沉降。':field?'正电微粒与反号离子向相反方向迁移。':'没有外电场时，微粒没有定向迁移。',21,ink,true)
   return {art,stats:[['现象',mode?'聚沉':'电泳'],['胶体微粒的变化',mode?'聚集并沉降':field?'向负极移动':'无定向迁移'],['体系整体','电中性']],
     tip:mode?'中和微粒所带电荷是促使胶体聚沉的一种情况。微粒间斥力减小，可以聚成较大的颗粒，最终发生沉降。':'氢氧化铁胶体微粒因吸附离子而带正电。分散系中还存在反号离子，整个体系保持电中性。电泳体现带电微粒的定向移动。'}
 }
})

add('112','sodiumoxides','氧化钠与过氧化钠的组成',13,'氧化钠 过氧化钠 钠与氧气 氧化物 过氧化物 化合价 氧气',{
 task:'每组都取两个钠原子，比较所配氧原子数，核算氧的化合价并对照原书颜色。',pages:[12,13,20],
 question:'Na₂O 和 Na₂O₂ 都含钠和氧，氧的化合价为什么不同？',panel:'固定钠的原子数',
 controls:[select('stage','观察层次',['颜色','组成','价态'],3),select('focus','追踪元素',['钠','氧'])],
 initial:{stage:2,focus:1},play:['stage',2200],source:'根据第 13 页及图 1-2-4、图 1-2-5。只比较初步氧化的教材记录，色块示意固体颜色，不演示危险操作。',
 view:({stage,focus})=>{
   let art=times(2,j=>{
     const x=193+374*j,n=j+1
     let body=box(x-177,8,354,297,pale,15)+text(x,51,j?'过氧化钠':'氧化钠',23,ink,true)
     if(stage){
       body+=times(2,k=>bead(x-111+60*k,130,'Na',focus?muted:blue,24))
       body+=times(n,k=>bead(x+78+(k-j/2)*60,130,'O',focus?ochre:muted,24))
       body+=text(x,208,j?'Na₂O₂':'Na₂O',25,ink,true)+text(x,267,stage===1?'钠与氧的原子数比　2∶'+n:j?'2 × (+1) + 2 × (−1) = 0':'2 × (+1) + (−2) = 0',20,teal,true)
     }else body+=box(x-84,91,168,108,j?'#f8ea98':white,12,faint)+text(x,259,j?'淡黄色':'白色',22,ink,true)
     return body
   })
   return {art,stats:[['追踪元素',focus?'氧':'钠'],['Na₂O 中',stage===2?focus?'−2 价':'+1 价':'待推断'],['Na₂O₂ 中',stage===2?focus?'−1 价':'+1 价':'待推断']],
     tip:'按钠为 +1 价和化合价代数和为零核对，过氧化钠中氧为 −1 价，组成中有过氧根离子 O₂²⁻。圆点只用于计数，不表示晶体结构。'}
 }
})

const sulfurDioxide=[
 ['氧化性','S','+4 → 0','SO₂ 中的硫降价','硫从 +4 价降到 0 价，二氧化硫在这一转化中是氧化剂。图示只追踪来自二氧化硫的硫原子。'],
 ['还原性','SO₃','+4 → +6','SO₂ 中的硫升价','二氧化硫转化为三氧化硫时，硫的化合价升高。在相同条件下正、逆反应都能发生，单向箭头只追踪所选方向。'],
 ['酸性氧化物','SO₃²⁻','+4 → +4','类别改变，硫不变价','教材举例说明二氧化硫具有酸性氧化物的性质。转化为亚硫酸根离子时，硫的化合价仍为 +4，不需用电子得失解释。'],
 ['漂白性','颜色记录','观察颜色','品红可能重新显色','二氧化硫能使品红褪色，教材记录还显示颜色可以恢复。单凭褪色，不能推出所有漂白物质的作用方式都相同。']
]
add('132','sulfurdioxide','二氧化硫的四类证据',102,'二氧化硫 酸性氧化物 氧化性 还原性 漂白性 品红 可逆反应 亚硫酸盐',{
 task:'按硫的价态比较三条转化，再查看品红颜色记录，判断哪些证据能直接说明变价。',pages:[98,101,102,105,109],
 question:'二氧化硫既能被氧化又能被还原，品红褪色就能证明其中一种吗？',panel:'对照证据的适用范围',
 controls:[select('i','性质角度',sulfurDioxide.map(r=>r[0])),select('stage','查看证据',['起点','变化','解释'],3)],
 initial:{i:3,stage:1},play:['stage',2100],source:'据第 102 页及图 3-2-8、图 3-2-9。图中只列硫元素的去向或教材的颜色记录。二氧化硫有毒，不作实物演示。',
 view:({i,stage})=>{
   const [name,dest,change,note,tip]=sulfurDioxide[i]
   let art=''
   if(i===3){
     art=times(3,j=>{
       const x=134+246*j
       return box(x-105,17,210,201,pale,13)+box(x-68,47,136,90,j>stage?'#dce5ea':j===1?white:'#b24377',10,faint,2)+text(x,190,j>stage?'？':['起初有色','褪色','可以复色'][j],20,ink,true)
     })
   }else{
     art=box(24,25,242,184,sky,14)+text(145,107,'SO₂',28,blue,true)+text(145,163,'硫为 +4 价',22,ink,true)+
       arrow(284,122,475,122,teal,4,true)+text(380,94,stage===2?change:'硫的去向',20,teal,true)+
       box(494,25,242,184,mint,14)+text(615,107,stage?dest:'？',28,teal,true)+text(615,163,stage===2?['硫为 0 价','硫为 +6 价','硫为 +4 价'][i]:'硫为几价？',22,ink,true)
   }
   art+=text(380,283,stage===2?note:i===3?'只根据颜色能确定硫的价态吗？':'比较转化前后的硫元素。',22,ink,true)
   return {art,stats:[['性质',name],['证据类型',i===3?'颜色变化':'化合价核对'],['观察结果',stage===2?i===3?'可能复色':change:'待解释']],tip}
 }
})

const ammoniaSpecies=[
 ['氨分子','NH₃','分子','3 个 H','氨是由分子构成的化合物。不能把氨水看作只含 NH₃ 的纯净物，也不能把氨分子写成带正电的铵根离子。'],
 ['一水合氨','NH₃·H₂O','弱电解质','5 个 H','教材用一水合氨的部分电离解释氨水的弱碱性。表示氨水时要区分整个溶液和其中的含氮微粒。'],
 ['铵根离子','NH₄⁺','阳离子','4 个 H','铵根离子带一个单位正电荷，氮的化合价仍为 −3。氨转化为铵盐时不一定发生氧化还原反应。'],
 ['氢氧根离子','OH⁻','阴离子','1 个 H','氨水中 OH⁻ 浓度大于 H⁺ 浓度，溶液显碱性。教材据此解释酚酞变红。氢氧根离子不含氮。']
]
add('133','ammonia','氨水中的微粒与弱碱性',116,'氨水 氨气 一水合氨 铵根离子 氢氧根离子 弱碱性 弱电解质 电离 铵盐',{
 task:'点选反应关系中的四种微粒，核对它们的电荷与组成，再找出氨水显碱性的依据。',pages:[115,116,117,125],
 question:'氨水中的 NH₃、NH₃·H₂O 和 NH₄⁺ 能互相替写吗？',panel:'按微粒说明性质',
 controls:[select('i','追踪一种微粒',ammoniaSpecies.map(d=>d[1])),select('stage','标签信息',['名称','类别','核氢原子'],3)],
 initial:{i:1,stage:0},source:'依第 116 页的一水合氨电离模型。方框标明微粒种类，不表示相对含量，图中未列出水电离产生的微量 H⁺。',
 view:({i,stage})=>{
   const [name,formula,kind,count,tip]=ammoniaSpecies[i]
   let art=box(12,10,736,301,pale,16)
   const node=(k,x,y,w=160)=>{
     const h=i===k,c=h?teal:muted,row=ammoniaSpecies[k]
     return selectable('i',k,row[0],box(x-w/2,y-46,w,92,h?mint:white,12,h?teal:faint,1.7)+
        text(x,y-7,row[1],23,c,true)+text(x,y+29,[row[0],row[2],row[3]][stage],17,ink,true))
   }
   art+=node(0,128,85)+text(237,94,'+',23,ink,true)+text(283,94,'H₂O',22,ink,true)+text(365,96,'⇌',32,blue,true)+node(1,517,85,196)
   art+=line(517,136,517,160,faint,2,dash)+line(517,160,144,160,faint,2,dash)+line(144,160,144,182,faint,2,dash)
   art+=node(1,144,232,196)+text(281,242,'⇌',32,blue,true)+node(2,411,232)+text(524,242,'+',23,ink,true)+node(3,637,232)
   return {art,stats:[['名称',name],['微粒符号',formula],['氮的化合价',i===3?'不含氮':'−3']],tip}
 }
})


// 正电荷在斥力中心附近的轨迹。参数仅控制示意图的形状，不是金箔实验的测量值。
function scatteringCurve(kind){
 const a=5,b=[-78,13,1.1][kind]
 const result=[]
 for(let n=0;n<=490;n++){
   const t=.0064*Math.exp(n*.021)
   const x=396+(b*b-a*a)*t/(2*a)-a-a/(2*t),y=148+b*(1+t)
   if(x<18||x>740||y<12||y>262){
     if(result.length)break
     continue
   }
   result.push([x,y])
 }
 return result
}
const trajectories=[0,1,2].map(scatteringCurve)
add('211','rutherford','α 粒子散射与核式原子模型',2,'α粒子散射 卢瑟福 原子核 核式原子模型 葡萄干布丁模型 原子结构 实验现象',{
 task:'切换三条代表性路径，比较预测与观察，解释为什么少数大角度偏转也很重要。',pages:[2,3],
 question:'绝大多数 α 粒子近乎直穿金箔，少数明显偏转，说明原子内部怎样分布？',panel:'从路径反推原子结构',
 controls:[select('i','选择代表路径',['近乎直穿','明显偏转','反弹'],3),select('mode','比较依据',['原有预测','核式模型']),slide('t','图示进度',0,100,2,v=>v+'%')],
 initial:{i:1,mode:1,t:100},play:['t',63],source:'依图 1-1-1、图 1-1-2 改绘。只示意代表性轨迹，原子核放大，路径数不代表频率，进度不表示真实时间。',
 view:({i,mode,t})=>{
   const curve=trajectories[i]
   let art=box(12,5,736,260,pale,14)
   if(mode)art+=dot(396,148,5.2,ochre)+line(400,142,430,114,ochre,1.7)+text(511,118,'带正电的核',19,ochre,true)
   else art+=dot(396,148,105,'#faecd7','#f0d4ad',1.5)+times(7,k=>{
     const a=k*2*Math.PI/7
     return text(396+66*Math.cos(a),154+66*Math.sin(a),'+',18,ochre,true)
   })
   const y0=curve[0][1]
   art+=line(24,y0,733,y0,'#abc0d1',1.5,dash)
   const samples=mode?curve:[[26,y0],[737,y0]]
   const distance=[0]
   for(let k=1;k<samples.length;k++)distance[k]=distance[k-1]+Math.hypot(samples[k][0]-samples[k-1][0],samples[k][1]-samples[k-1][1])
   const target=distance[distance.length-1]*t/100
   let stop=Math.max(1,distance.findIndex(d=>d>=target-1e-6))
   const [x,y]=samples[stop-1],[u,v]=samples[stop],q=(target-distance[stop-1])/(distance[stop]-distance[stop-1])
   const point=[x+q*(u-x),y+q*(v-y)]
   art+=path(samples.slice(0,stop).concat([point]).map(([px,py],k)=>(k?'L':'M')+px+' '+py).join(' '),'none',teal,3.8)
   art+=dot(point[0],point[1],4,teal,white,.7)
   art+=text(380,303,!mode?'正电荷弥散分布的模型难以解释大角度偏转。':['绝大多数粒子近乎直穿。','少数粒子出现明显偏转。','极少量粒子可能被反弹。'][i],21,ink,true)
   return {art,stats:[['入射粒子','α 粒子'],['电荷分布',mode?'正电荷集中在核内':'正电荷弥散分布'],['所选路径的出现频度',mode?['绝大多数','少数','极少数'][i]:'预测对照']],
     tip:'α 粒子带正电。原子核很小并集中正电荷，远离核时偏转很小，足够接近时可以出现强烈排斥和大角度偏转。'}
 }
})

const intervalPoints=[[68,254],[187,216],[227,106],[413,36]]
const intervalPaths=['M68 254 Q105 227 152 223 Q177 221 187 216','M187 216 C207 209 205 119 227 106','M227 106 Q283 59 413 36']
add('223','slope','气体体积曲线的增量与斜率',67,'化学反应速率 二氧化碳 体积变化 曲线 斜率 平均速率 反应快慢',{
 task:'逐段点选 OE、EF 和 FG，先比较纵向增量，再结合用时比较单位时间增量。',pages:[61,67],
 question:'曲线上最后一点最高，能据此断定最后一段收集的气体最多吗？',panel:'分段读取体积曲线',
 controls:[select('i','选择区间',['OE','EF','FG'],3),select('mode','比较的量',['区间增量','平均快慢'])],
 initial:{i:2},play:['i',2800],source:'根据第 67 页第 4 题定性重绘。图无数值刻度，只比较区间体积增量与平均增速。假定各段气体体积在相同条件下比较。',
 view:({i,mode})=>{
   const [x,y]=intervalPoints[i],[u,v]=intervalPoints[i+1]
   let art=arrow(68,254,68,13,muted,2)+arrow(68,254,472,254,muted,2)
   art+=text(19,31,'V',20,ink,true)+text(449,282,'t',22,ink,true)+text(249,308,'CO₂ 体积随时间的变化',18,muted,true)
   art+=times(3,j=>{
     const [a,b]=intervalPoints[j+1]
     return selectable('i',j,['OE','EF','FG'][j],path(intervalPaths[j],'none','transparent',38)+
       line(69,b,a,b,faint,1.6,dash)+line(a,b,a,253,faint,1.6,dash)+path(intervalPaths[j],'none',i===j?teal:blue,i===j?5:2.8))
   })
   if(mode)art+=path('M'+x+' '+y+'L'+u+' '+v+'V'+y+'Z','#f9bf6640',ochre,2.5,dash)
   art+=line(u,y,u,v,ochre,4)+times(4,j=>{
     const [a,b]=intervalPoints[j]
     return dot(a,b,5,ink)+text(a+[-17,-7,-14,18][j],b+[20,-18,-15,8][j],'OEFG'[j],20,ink,true)
   })
   art+=box(490,20,260,282,pale,14)+tag(620,63,mode?'看割线斜率':'看高度差',teal,mint,200,49,22)
   art+=text(620,132,mode?'ΔV / Δt':'ΔV',27,ink,true)+text(620,181,mode?'同时看横向用时':'只看纵向变化',19,muted,true)
   art+=text(620,244,i===1?mode?'平均增速最快':'体积增量最大':mode?'没有 EF 段陡':'增量小于 EF 段',19,ink,true)
   return {art,stats:[['区间',['OE','EF','FG'][i]],['当前比较',mode?'体积变化量 / 用时':'体积变化量'],['示意图中最大','EF 段']],
     tip:'曲线高度表示累计体积，纵坐标差表示某段收集的体积。EF 段既有最大的纵向增量，所用时间又最短。其他图中两项未必同时最大。'}
 }
})

const scaleExamples=[
 ['白醋','乙酸','CH₃COOH','含羧基','乙酸具有酸性。教材以碳酸钙模拟水垢，碳酸钙可以和乙酸反应。实际水垢成分可能更复杂。'],
 ['柠檬汁','柠檬酸','3 个 —COOH','含羧基','柠檬酸含三个羧基，还含一个醇羟基。与乙酸对照，关键的共同结构是羧基。不能据此推断所有含羟基的物质均同样显酸性。'],
 ['乙醇','乙醇','CH₃CH₂OH','含醇羟基','乙醇分子中有醇羟基，没有羧基。按教材的比较条件，乙醇没有像两种有机酸一样使碳酸钙明显减少。']
]
add('231','scale','模拟水垢与羧基的作用',87,'模拟除水垢 乙酸 乙醇 柠檬酸 官能团 羧基 碳酸钙 酸性',{
 task:'对照白醋、柠檬汁与乙醇三组原书记录，找出能解释碳酸钙变化的共同结构。',pages:[87,88],
 question:'乙醇也有 —OH，为什么在教材记录中与白醋、柠檬汁的表现不同？',panel:'用三组记录核对',
 controls:[select('i','突出一组记录',scaleExamples.map(r=>r[0]),3),select('stage','观察内容',['变化前','变化后','找结构'],3)],
 initial:{i:2,stage:1},play:['stage',2200],source:'依据第 87—88 页图 3-1-13。以碳酸钙模拟水垢，白色区域只表示固体残留的定性差别，不表示真实用量。',
 view:({i,stage})=>{
   const [,name,formula,group,tip]=scaleExamples[i]
   let art=times(3,j=>{
     const x=133+247*j,on=i===j,react=stage&&j<2
     return selectable('i',j,scaleExamples[j][0],box(x-115,15,230,247,on?mint:pale,14)+
       text(x,55,scaleExamples[j][0],22,on?teal:ink,true)+box(x-69,83,138,117,'#c1e3f1',9)+
       (!react?box(x-61,168,122,24,white,6):'')+
       text(x,239,stage===2?scaleExamples[j][2]:react?'固体明显减少':'有白色固体',19,ink,true))
   })
   art+=text(380,304,stage===2?name+'　'+group:'三组使用的对照物均为碳酸钙。',21,ink,true)
   return {art,stats:[['比较物质',name],['结构依据',stage===2?group:'待比较'],['碳酸钙',stage?i===2?'仍有明显残留':'明显减少':'变化前']],tip}
 }
})

add('233','sensor','呼气酒精检测的两类信号',111,'乙醇的氧化 呼气酒精检测 酒精检测仪 燃料电池 重铬酸钾 氧化还原反应 显色',{
 task:'比较两种检测仪的原理，改变同一份虚拟样品的乙醇水平，观察颜色和电信号的差别。',pages:[109,110,111],
 question:'同样利用乙醇的氧化，一种检测仪看颜色，另一种为什么能读出电信号？',panel:'区分反应与检测信号',
 controls:[select('i','假设乙醇水平',['无','低','较高'],3),select('stage','关注的信号',['两者','显色','电信号'],3)],
 initial:{i:1},source:'依据第 111 页“酒驾”的检验。只比较教材中的信号方向，未给出真实校准数据。颜色与指针均不能用于定量或法律判断。',
 view:({i,stage})=>{
   let art=times(2,j=>{
     const x=191+378*j,current=!stage||j===stage-1
     return box(x-176,15,352,289,current?j?mint:cream:pale,15)+text(x,62,j?'燃料电池型':'传统显色型',22,ink,true)
   })
   const theta=2.94-i*1.34
   art+=box(102,107,178,102,i===2?'#408b58':'#de6c31',10)+(i===1?box(102,107,52,102,'#408b58',8):'')+text(191,263,['橙红色','绿色信号初现','绿色信号增强'][i],21,ink,true)
   art+=path('M467 202 A102 102 0 0 1 671 202','none',muted,5)
   art+=times(7,j=>{
     const a=j*Math.PI/6
     return line(569+90*Math.cos(a),202-90*Math.sin(a),569+102*Math.cos(a),202-102*Math.sin(a),muted,3)
   })
   art+=arrow(569,202,569+81*Math.cos(theta),202-81*Math.sin(theta),teal,5)+dot(569,202,8,teal)
   art+=text(569,263,['接近零点','信号较弱','信号较强'][i],21,ink,true)
   const tip=!i?'样品中无乙醇，未观察到由乙醇氧化引起的显色变化或额外电信号。':['乙醇发生氧化，两种装置把这一变化转为不同的可观察信号。真实仪器需要校准，不能从示意图反推出浓度。','传统检测中，乙醇被氧化，同时含铬物质发生还原，颜色改变。图示为原理对照，不能直接以屏幕色值定量。','燃料电池型利用电化学反应把化学能转化为电能，在相同检测条件下用相应电信号判断乙醇水平。'][stage]
   return {art,stats:[['样品中乙醇',i?'发生氧化':'无'],['传统型','显色信号'],['燃料电池型','电信号']],tip}
 }
})


const solubleSalts=[
 ['NaCl','Na⁺',1,1,'Cl⁻',1,1],
 ['CaCl₂','Ca²⁺',1,2,'Cl⁻',2,1],
 ['Na₂SO₄','Na⁺',2,1,'SO₄²⁻',1,2]
]
add('122','saltions','盐浓度和离子浓度相同吗',56,'物质的量浓度 电离 离子浓度 离子数目 氯化钙 氯化钠 硫酸钠 电荷守恒 电解质',{
 task:'固定盐的浓度，切换三种电解质，先比较离子数之比，再比较正负电荷总量。',pages:[54,55,56],
 question:'氯化钙溶液中氯离子数量比钙离子多，为什么溶液仍呈电中性？',panel:'从电离式计算浓度',
 controls:[select('i','电解质',solubleSalts.map(r=>r[0]),3),slide('amount','盐浓度',1,5,1,v=>v*10+' mmol·L⁻¹'),select('mode','比较方式',['离子数','电荷数'])],
 initial:{i:1,amount:3},source:'据第 55—56 页电离与离子浓度问题改编。假定完全电离，忽略其他离子。离子按等物质的量计数，电荷按等量单位电荷计数。',
 view:({i,amount,mode})=>{
   const [salt,pos,a,p,neg,b,n]=solubleSalts[i]
   let art=box(18,12,724,64,pale,12)+text(380,55,salt+' → '+(a>1?a:'')+pos+' + '+(b>1?b:'')+neg,25,ink,true)
   art+=times(2,j=>{
     const y=133+j*83,q=j?b:a,v=j?n:p,c=j?blue:teal
     return text(77,y+7,j?neg:pos,23,c,true)+times(amount*q*v,k=>{
       const x=136+k*56
       if(!mode&&k%v!==0)return ''
       const w=mode?49:56*v-7
       return box(x,y-25,w,50,c,7)+text(x+w/2,y+7,mode?j?'−':'+':j?neg:pos,19,white,true)
     })
   })
   art+=text(380,300,mode?'按单位电荷拆开计数，两侧电荷总量的绝对值相同。':'一个离子用一个色块表示，宽度反映它的带电量。',20,ink,true)
   return {art,stats:[['c('+pos+')',a*amount*10+' mmol·L⁻¹'],['c('+neg+')',b*amount*10+' mmol·L⁻¹'],['正负离子数之比',a+' ∶ '+b]],
     tip:'同体积溶液中，离子数之比等于相应的物质的量浓度之比。核对电中性时，还要乘以每个离子带的电荷数。'}
 }
})

const ironOxygens=[
 ['FeO','氧化亚铁',1,1,1,'黑色粉末','FeO 中每个氧为 −2 价，铁为 +2 价。它与酸反应可生成亚铁盐。'],
 ['Fe₃O₄','四氧化三铁',3,4,1,'有磁性的黑色固体','在中学形式价模型中，每个 Fe₃O₄ 化学式单位含一个 +2 价铁和两个 +3 价铁。+8/3 是平均值，Fe₃O₄ 是一种化合物。'],
 ['Fe₂O₃','三氧化二铁',2,3,0,'红棕色粉末','Fe₂O₃ 中两铁共为 +6，每个铁为 +3 价。它与酸反应可生成铁盐。赤铁矿的主要成分是 Fe₂O₃。']
]
add('131','magnetite','四氧化三铁中的铁是几价',90,'四氧化三铁 铁的氧化物 氧化亚铁 氧化铁 铁的价态 磁铁矿 平均化合价',{
 task:'比较三种铁的氧化物，先用氧的化合价核对总和，再分辨平均价态与混合价态。',pages:[86,89,90,93],
 question:'Fe₃O₄ 中铁的平均化合价为 +8/3，能把每个铁都写成 +8/3 价吗？',panel:'核算一个化学式单位',
 controls:[select('i','氧化物',ironOxygens.map(r=>r[0]),3),select('stage','观察角度',['看组成','算总和','分价态'],3)],
 initial:{i:1,stage:1},play:['stage',2500],source:'由第 86、90 页的物质组成推算。圆点只按化学式计数，采用中学形式价模型，不表示晶体位置或真实局部电荷。',
 view:({i,stage})=>{
   const [formula,name,iron,oxygen,lower,property,tip]=ironOxygens[i]
   let art=box(14,8,732,64,pale,12)+text(380,50,formula+'　'+name,25,ink,true)
   art+=times(2,k=>{
     const num=k?oxygen:iron,x=k?559:196,c=k?blue:teal
     let s=times(num,j=>{
       const cx=x+71*(j-(num-1)/2)
       return bead(cx,139,k?'O':'Fe',c,25)+text(cx,202,k?'−2':stage===2?j<lower?'+2':'+3':'？',20,c,true)
     })
     return s+tag(x,267,stage?(k?'氧共 −':'铁共 +')+2*oxygen:num+' 个'+(k?'氧':'铁')+'原子',c,k?sky:mint,245,49,22)
   })
   art+=line(380,97,380,294,faint,2)
   return {art,stats:[['常见外观',property],['铁的平均化合价',stage?['+2','+8/3','+3'][i]:'待核算'],['物质类别','金属氧化物']],tip}
 }
})

const energyCases=[
 ['燃烧','燃料和氧气','氧化产物','化学能','热能等','燃料燃烧后，产物的总能量低于反应物，释放的能量可用于加热等。图示只标主要形式，不代表全部都能被利用。'],
 ['电解水','水','氢气和氧气','电能','化学能','电解水需要外界输入能量，部分能量以氢气、氧气相对于水的化学能差储存。能量在转换时也会以热等形式转移。'],
 ['燃料电池','氢气和氧气','水','化学能','电能','氢氧燃料电池放电时将部分化学能转化为电能，同时有热量放出。电解和放电并非可以无损循环的过程。']
]
add('222','energy','电解水与燃料电池的能量方向',53,'化学能 电能 能量转化 电解水 氢能 氢氧燃料电池 燃烧 热能',{
 task:'对照电解水和燃料电池，分别追踪物质变化与主能量方向，再和燃烧作比较。',pages:[50,53,54,57],
 question:'水和氢气、氧气之间可以相互转化，能量往返一次会全部回收吗？',panel:'同时看物质和能量',
 controls:[select('i','变化情境',energyCases.map(r=>r[0]),3),select('stage','图示内容',['物质','主要能量','其他去向'],3)],
 initial:{i:2,stage:1},play:['stage',2500],source:'据第 50、53—54 页归纳。箭头表示转化的方向，不表示能量大小和实际效率。只比较能量与物质的关系。',
 view:({i,stage})=>{
   const [name,start,end,ein,eout,tip]=energyCases[i]
   let art=times(2,j=>{
     const y=69+j*113,c=j?teal:blue,show=!j||stage
     return text(81,y+7,j?'能量':'物质',21,c,true)+tag(261,y,show?j?ein:start:'？',c,j?mint:sky,207,60,21)+
       arrow(383,y,479,y,c,3,true)+tag(607,y,show?j?eout:end:'？',c,j?mint:sky,225,60,21)
   })
   if(stage===2)art+=arrow(431,195,472,268,ochre,3,true)+tag(607,274,i?'还有热量转移':'还可发光等',ochre,cream,226,56,20)
   else art+=text(380,282,'还有哪些能量转移没有在主箭头中标明？',20,muted,true)
   return {art,stats:[['情境',name],['主要输入',stage?ein:'待判断'],['主要输出',stage?eout:'待判断']],tip}
 }
})
