import {ic, esc, modal, ref, sup, clamp,scenePaused} from './core'
import './extra3.css'

// 选必 1。课堂用理想模型与教材数据的边界，逐项写在模型说明中。
export const extras=[]

const TEAL='#08796d',INK='#21415b',GREY='#597187',GRID='#cbdbe5',BLUE='#2c66a7',AMBER='#ae531d',RED='#b74432',VIOLET='#7158a5'
const list=(n,draw)=>Array.from({length:n},(_,i)=>draw(i)).join('')
const signed=(value,n=1)=>Math.abs(value)<1e-8?'0':(value>0?'+':'−')+Math.abs(value).toFixed(n)
function sci(x,n=2){
 if(!x)return '0'
 const [v,e]=x.toExponential(n-1).split('e')
 return +e===0?v:v+'×10'+sup(Number(e))
}
const num=(x,n=1)=>x.toFixed(n).replace('-','−')
const word=(x,y,t,c=INK,sz=20,anchor='middle',weight=550)=>`<text x="${x}" y="${y}" font-size="${sz}" fill="${c}" font-weight="${weight}" text-anchor="${anchor}">${esc(t)}</text>`
const line=(x,y,u,v,color=GRID,w=2,extra='')=>`<line x1="${x}" y1="${y}" x2="${u}" y2="${v}" stroke="${color}" stroke-width="${w}" ${extra}/>`
const rect=(x,y,w,h,c,r=8,stroke='none',sw=1.5,extra='')=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" rx="${r}" stroke="${stroke}" stroke-width="${sw}" ${extra}/>`
const circle=(x,y,r,c,stroke='none',sw=1.8,extra='')=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="${stroke}" stroke-width="${sw}" ${extra}/>`
const path=(d,color,w=2,fill='none',extra='')=>`<path d="${d}" fill="${fill}" stroke="${color}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" ${extra}/>`
const dash='stroke-dasharray="6 5"'
const grad=id=>`url(#%rx%${id})`
const palette=[TEAL,INK,GREY,BLUE,AMBER,RED,VIOLET]
const defs=`<defs>${palette.map((c,i)=>`<marker id="%rx%a${i}" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0 0L10 5L0 10L2 5Z" fill="${c}"/></marker>`).join('')}
 ${[['metal','#778fa1','#e4edf0','#8399aa'],['cu','#ad572a','#f3b080','#ab572b'],['glass','#d6edf5','#f5fbff','#cbdfeb'],['blue','#a9d8f2','#daeffc','#9eceeb'],['zn','#9ab4cf','#ebf2fe','#89aace'],['water','#bde5ed','#e1f6fa','#b4deeb']].map(([id,a,b,c])=>`<linearGradient id="%rx%${id}"><stop stop-color="${a}"/><stop offset=".4" stop-color="${b}"/><stop offset="1" stop-color="${c}"/></linearGradient>`).join('')}</defs>`
function arrow(d,c=TEAL,moving=true,w=3.5){
 const mark=`marker-end="${grad('a'+palette.indexOf(c))}"`
 return path(d,c,w,'none',mark)+(moving?path(d,'#fff',w*.64,'none','class="rx3-stream" stroke-dasharray="7 41"'):'')
}
const pill=(x,y,w,h,t,c=TEAL,bg='#e5f5ee',size=19)=>rect(x-w/2,y-h/2,w,h,bg,9)+word(x,y+.34*size,t,c,size)
const curve=(f,n=100)=>'M'+Array.from({length:n+1},(_,i)=>f(i/n).join(',')).join('L')
const dot=(x,y,c=TEAL)=>circle(x,y,8,c,'white',2.5)
const option=(key,title,labels,cols=labels.length)=>({key,title,labels,cols})
const slider=(key,title,min,max,step=1,format=x=>x)=>({key,title,min,max,step,format})
const timeline=(title,duration,steps=0)=>({title,duration,steps})
const stopMotion=()=>window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
let serial=0

const teachingTips={
 "heat": "用同一次温升分别求溶液和量热计的吸热量，估算忽略仪器吸热会少算多少热量。",
 "hess": "先选目标反应，再决定哪条已知方程式要逆写。核对物质抵消和焓变符号。",
 "fuel": "切换离子导体，比较穿过电解质的离子和两极水的收支，核算净产水量。",
 "copper": "从铁钉镀铜切换到精炼铜，追踪锌提供的电子怎样影响溶液中铜离子的数量。",
 "rust": "给两种镀层同时加一道划痕，比较有无含氧水膜时哪个部位先失去电子。",
 "orbit": "改变产物水的电解比例，追踪甲烷带走的氢，估算下一轮需要补充多少氢气。",
 "gibbs": "先将熵变和焓变换成一致的能量单位，再调节温度，找出反应自发方向改变的位置。",
 "no2": "分别观察条件刚改变和重新平衡时的颜色、浓度商与平衡常数，区分两次变化。",
 "collision": "固定碰撞能量，改变接近的一端。暂停在过渡态附近，判断哪些键正在变化。",
 "rates": "选一组只改变一种反应物浓度的实验，用实测数据检验一次方和二次方两种预测。",
 "surface": "逐步追踪氮气解离、逐次加氢和氨脱附，核对每一步的氮、氢原子总数。",
 "methanol": "对照同一组实验中选择性和时空收率的排序，讨论不同生产目标下怎样选择催化剂。",
 "water": "比较不同温度下中性水和 pH 为 7 的溶液，依据两种离子浓度判断酸碱性。",
 "acetate": "同时看电离度和氢离子浓度随稀释变化的曲线，解释两条曲线方向不同的原因。",
 "hydrolysis": "分别替换盐中的阳离子和阴离子，判断哪一种离子能改变水的电离平衡。",
 "floc": "对照同一时间内两杯水的悬浮颗粒分布，找出加快沉降的关键变化。",
 "ksp": "在相同金属总浓度下改变 pH，对比铜、镁形成氢氧化物沉淀的临界条件。",
 "hardness": "对照二氧化碳进入和受热逸出两种情形，核对固相与水相中的钙元素守恒。",
 "soda": "沿母液支路追踪氯化铵和钠离子的去向，解释两种制碱工艺的食盐利用率差异。",
 "combustion": "切换等质量和等物质的量两种比较方式，再考虑水的物态怎样影响放热量。",
 "membrane": "分别跟踪钠离子、氯离子和氢氧根，说明阳离子交换膜把哪些物质隔开。",
 "vanadium": "切换充放电方向，辨认两种含氧钒离子的价态，核对质子迁移和电子转移方向。",
 "conversion": "改变氢气投料，用两种反应物各自的初始量作分母，比较平衡转化率。",
 "ozone": "沿两步催化途径找到中间产物和再生的催化剂，从每一步起点量取相应能垒。",
 "conduct": "比较同浓度溶液的灯泡亮度，再展开微粒示意，解释强弱电解质的区别。",
 "buffer": "对两种溶液计入相同量的酸或碱，寻找缓冲体系抵抗 pH 变化的有效范围。",
 "sulfide": "逐份核对硫化锌转化为硫化铜时，固相颜色与水中两种阳离子数量怎样对应。",
 "seawater": "逐室判断电极反应和离子迁移的作用，解释海水中碳酸氢根为何能转化为二氧化碳。",
 "common": "先计算受扰动瞬间的浓度商，再观察新平衡下两种离子浓度能否都回到原值。",
 "protection": "追踪钢管获得电子的路径，比较牺牲阳极、外加电流和断路三种状态。",
 "faraday": "由同样的电子量分别计算铜和银的析出质量，再把恒定电流与通电时间换算成电量。",
 "endpoint": "选定一个变色区间，再改变假定终点的 pH，估算它对测得酸浓度的影响。",
 "polyacid": "移动 pH 标线，找出磷酸或碳酸相邻两种形态浓度相等时对应的电离常数。",
 "iodine": "用五组实验数据核算平衡常数，比较逆写或加倍方程式前后的结果。",
 "arrhenius": "让三个反应升高相同温度，比较各自速率常数相对初始值的变化倍数。",
 "burette": "先估读两次凹液面，再比较气泡消失、标准液稀释和锥形瓶残留水造成的偏差。",
 "lead": "分别观察两块极板的硫酸铅比例与溶液中硫酸的变化，解释充放电如何互为逆过程。",
 "entropy": "改变粒子数和左右分配，比较粒子全部在一侧与左右各半分别有多少种分布方式。",
 "recycle": "固定单程转化率，改变未反应原料的回收比例，逐轮比较氮气的累计利用情况。",
 "crystals": "用两个温度的溶解度差估算晶体质量，再判断相同计算能否直接用于制碱母液。",
 "scn": "独立改变两种游离离子的浓度，先比较 Q 和 K，再核对红色配离子的变化趋势。",
 "usehydrolysis": "比较升温、稀释及增加产物离子对水解的影响，再联系制备胶体与油污水解。"
}

// Controls use a private event root so two lessons can mount without sharing state.
function register(id,name,lesson,pages,keywords,spec){
 const refs=pages.slice(1).map(p=>[2,p]).concat(spec.related||[])
 extras.push({id:'x3-'+id,name,lesson,keywords,tip:teachingTips[id]||spec.tip,guide:spec.help?.[0],ref:[2,pages[0]],refs,render(root){
  const uid='rx3-'+(++serial)+'-'
  let state={...spec.start},auto=false,frame=0,last=0,position=0,flowing=!stopMotion(),closed=false
  const time=spec.time,controls=spec.controls||[],choices=controls.filter(c=>c.labels),sliders=controls.filter(c=>!c.labels)
  const q=s=>box.querySelector(s)
  const dense=controls.reduce((n,c)=>n+(c.labels?Math.ceil(c.labels.length/c.cols):1),spec.flow?1:0)>3
  const stepCount=()=>typeof time?.steps==='function'?time.steps(state):time?.steps
  const button=(action,icon='',label='',more='')=>`<button type="button" data-rx3="${action}" ${more}>${icon?ic(icon):''}${esc(label)}</button>`
  const control=c=>{
   const key=c.key,k=uid+key
   if(c.labels)return `<div class="rx3-option" role="group" aria-label="${esc(c.title)}"><strong>${esc(c.title)}</strong><div class="rx3-picks" style="--count:${c.cols}">${c.labels.map((label,i)=>button('pick '+key+' '+i,'',label)).join('')}</div></div>`
   return `<div class="rx3-option"><label for="${k}">${esc(c.title)}<output for="${k}"></output></label><div class="rx3-rangeline">
   ${button('decrease '+key,'Minus','','aria-label="减小'+esc(c.title)+'"')}
   <input id="${k}" data-rx3-slider="${key}" type="range" aria-label="${esc(c.title)}" min="${c.min}" max="${c.max}" step="${c.step}">
   ${button('increase '+key,'Plus','','aria-label="增大'+esc(c.title)+'"')}</div></div>`
  }
  const box=document.createElement('section')
  box.className='rx3'
  box.setAttribute('aria-label',name)
  box.innerHTML=`<div class="rx3-grid">
   <div class="rx3-stage">
    <div class="rx3-equ"><strong></strong><span></span></div>
    <div class="rx3-drawing"><svg viewBox="0 0 760 320" role="img"></svg></div>
    <div class="rx3-numbers"></div>
    ${time?`<div class="rx3-player">
    ${button('play','Play','播放','class="primary"')}${time.steps?button('step','ArrowRight','下一步'):''}
    <input type="range" aria-label="${esc(time.title)}" min="0" max="1000" step="1" value="0"><output></output></div>`:''}
   </div>
   <div class="rx3-tools${dense?' rx3-dense':''}">${controls.map(control).join('')}
    ${spec.flow?button('flow'):''}
    <div class="rx3-hint"><strong></strong><p></p></div>
    <div class="rx3-actions">${button('reset','RotateCcw','复原')}${button('help','Info','模型说明')}</div>
   </div>
  </div>`
  root.replaceChildren(box)
  function updateControls(){
   for(const c of choices)c.labels.forEach((_,i)=>q(`[data-rx3="pick ${c.key} ${i}"]`).setAttribute('aria-pressed',state[c.key]===i))
   for(const c of sliders){
    const input=q('#'+uid+c.key)
    if(c.stepFor)input.step=c.stepFor(state)
    if(c.when)input.closest('.rx3-option').hidden=!c.when(state)
    input.value=state[c.key]
    const value=state[c.key]=Number(input.value)
    input.setAttribute('aria-valuetext',c.format(value,state))
    q(`output[for="${input.id}"]`).textContent=c.format(value,state)
    q(`[data-rx3="decrease ${c.key}"]`).disabled=value<=c.min
    q(`[data-rx3="increase ${c.key}"]`).disabled=value>=c.max
   }
   if(time){
    q('[data-rx3="play"]').innerHTML=ic(auto?'Pause':'Play')+(auto?'暂停':position>=1?'重播':'播放')
    if(time.steps)q('[data-rx3="step"]').disabled=position>=1
   }
   if(spec.flow){
    box.classList.toggle('rx3-stop',!flowing)
    const button=q('[data-rx3="flow"]'),enabled=typeof spec.flow!=='function'||spec.flow(state)
    button.disabled=!enabled
    button.innerHTML=enabled?ic(flowing?'Pause':'Play')+(flowing?'暂停流向动画':'播放流向动画'):'断路时无保护电流'
   }
  }
  let prev={}
  function draw(){
   const view=spec.scene(state,position)
   if(view.eq!==prev.eq)q('.rx3-equ strong').innerHTML=esc(view.eq).replace(/C(溶液|量热计)/g,'C<sub>$1</sub>').replace('^1.5','<sup>1.5</sup>')
   if(view.sub!==prev.sub)q('.rx3-equ span').innerHTML=esc(view.sub).replaceAll('Kw','K<sub>w</sub>')
   if(view.image!==prev.image)q('.rx3-drawing svg').innerHTML=(defs+view.image).replaceAll('%rx%',uid)
   if(view.title!==prev.title||view.eq!==prev.eq){
    q('.rx3-hint strong').innerHTML=ic('Lightbulb')+esc(view.title)
    q('.rx3-drawing svg').setAttribute('aria-label',view.eq+'。'+view.title)
   }
   if(view.note!==prev.note)q('.rx3-hint p').textContent=view.note
   const values=view.metrics.map(([k,v])=>`<div><span>${esc(k)}</span><strong>${esc(v)}</strong></div>`).join('')
   if(values!==prev.values)q('.rx3-numbers').innerHTML=values
   if(time){
    const input=q('.rx3-player input'),label=view.phase||Math.round(position*100)+'%'
    input.value=Math.round(position*1000)
    input.setAttribute('aria-valuetext',label)
    q('.rx3-player output').textContent=label
    if(time.steps)q('[data-rx3="step"]').disabled=position>=1
   }
   prev={...view,values}
  }
  function stop(){
   auto=false
   cancelAnimationFrame(frame)
   frame=0
  }
  function tick(now){
   if(closed||!auto)return
   if(scenePaused()){last=now;frame=requestAnimationFrame(tick);return}
   if(last)position=Math.min(1,position+Math.min(now-last,85)/(1000*time.duration))
   last=now
   draw()
   if(position>=1){stop();updateControls()}
   else frame=requestAnimationFrame(tick)
  }
  function set(key,val){
   if(state[key]===val)return
   state[key]=val
   if(time){stop();position=0}
   updateControls()
   draw()
  }
  box.addEventListener('input',e=>{
   const key=e.target.dataset.rx3Slider
   if(key)set(key,Number(e.target.value))
   else if(e.target.matches('.rx3-player input')){
    stop();position=Number(e.target.value)/1000;updateControls();draw()
   }
  })
  box.addEventListener('click',e=>{
   const el=e.target.closest('[data-rx3]')
   if(!el||el.disabled||closed)return
   const [action,key,v]=el.dataset.rx3.split(' ')
   if(action==='pick')return set(key,+v)
   if(action==='increase'||action==='decrease'){
    const input=q('#'+uid+key)
    action==='increase'?input.stepUp():input.stepDown()
    return set(key,+input.value)
   }
   switch(action){
    case 'help':
     stop();updateControls()
     modal(name+' · 模型说明',`<div class="prose">${spec.help.map(p=>'<p>'+esc(p).replaceAll('Kw','K<sub>w</sub>')+'</p>').join('')}<h3>核对教材</h3><div class="row wrap gapSmall">${pages.map(p=>ref(2,p,'第 '+p+' 页')).join('')}${(spec.related||[]).map(([book,p])=>ref(book,p)).join('')}</div></div>`)
     return
    case 'play':
     if(auto)stop()
     else{
      if(position>=1)position=0
      auto=true;last=0;frame=requestAnimationFrame(tick)
     }
     break
    case 'flow':flowing=!flowing;break
    case 'step':stop();position=Math.min(1,(Math.floor((position+.0005)*stepCount())+1)/stepCount());break
    case 'reset':stop();position=0;state={...spec.start};flowing=!stopMotion();break
   }
   updateControls();draw()
  })
  updateControls();draw()
  return ()=>{closed=true;stop();box.remove()}
 }})
}

register('heat','量热计中的能量去向','311',[3,4,6],['量热计','反应热','热容','中和反应','能量守恒'],{
 start:{rise:6.4,cup:50,salt:0},
 controls:[
  option('salt','等量强酸与强碱',['盐酸\nNaOH','盐酸\nKOH','硝酸\nNaOH']),
  slider('rise','观测温升 ΔT',4,8,.1,x=>x.toFixed(1)+' K'),
  slider('cup','量热计热容',0,200,10,x=>x+' J·K⁻¹')
 ],
 help:[
  '第 3 页给出总热容法和常温下水的比热容。沿用教材的用量，每份溶液 100 mL、1.0 mol·L⁻¹。模型近似取密度 1.0 g·mL⁻¹、比热容 4.18 J·g⁻¹·K⁻¹，混合液热容约为 836 J·K⁻¹。',
  '把初温设为 298 K。温升和仪器热容是供推理的假设读数。这里根据给出的温升反算热量，未模拟热量散失、稀释热或真实温升曲线。实际放热相同时，量热计热容越大，温升越小。',
  '本次反应生成 0.10 mol 水。图中 Q 是本次反应热，单位为 kJ。要折算到生成 1 mol 水，需再除以相应物质的量。'
 ],
 scene({rise,cup,salt}){
  const solution=836*rise/1000,instrument=cup*rise/1000,total=solution+instrument
  const y=202-rise*20
  const row=(j,k,v,c)=>word(345,66+j*82,k,GREY,19,'start')+word(737,66+j*82,v.toFixed(4)+' kJ',c,21,'end',650)
    +rect(345,80+j*82,390,14,'#e9eff3',7)+rect(345,80+j*82,v*46,14,c,7)
  return{
   eq:'Q ＝ −(C溶液 ＋ C量热计) ΔT',
   sub:['HCl ＋ NaOH','HCl ＋ KOH','HNO₃ ＋ NaOH'][salt]+'　·　净反应 H⁺ ＋ OH⁻ → H₂O',
   image:rect(24,95,270,181,grad('metal'),18,'#7893a3',2)+rect(36,100,246,162,'#fcf7e8',12)
    +rect(48,95,222,154,'#fff',8,'#98b3c0',3)
    +rect(51,148,216,98,grad('water'),6)+line(51,148,267,148,'#65adbd',2)
    +rect(20,83,278,20,'#acc4cc',5,'#819aa6')+rect(29,88,260,6,'#d7e7eb',3)
    +path('M101 34V206H81Q70 206 70 215T82 224H128Q139 224 139 215T127 206H101',GREY,4)
    +word(100,23,'搅拌器',GREY,17)
    +rect(181,19,19,201,'#fff',9,'#9eacb9',2)+circle(190.5,221,13,'white','#9eacb9',2)
    +rect(186.5,y,8,222-y,RED,4)+circle(190.5,221,9,RED)
     +rect(220,27,43,187,'#ffffffc7',7)
    +list(5,i=>line(204,202-i*40,218,202-i*40,GREY,1.8)+word(225,208-i*40,298+i*2,GREY,16,'start'))
    +word(247,22,'T / K',GREY,17)+line(174,y,206,y,RED,2)
    +word(160,308,'初温 298 K　·　内筒剖面',GREY,18)
    +row(0,'溶液吸热',solution,BLUE)+row(1,'量热计吸热',instrument,AMBER)+row(2,'反应放热总量',total,TEAL)
    +word(539,304,'两项吸热量之和等于放热量（保留计算位）',INK,18),
   metrics:[['反应热 Q','−'+total.toFixed(4)+' kJ'],['总热容',836+cup+' J·K⁻¹'],['末温 T₂',(298+rise).toFixed(1)+' K']],
   title:'忽略量热计会怎样？',
   note:cup?`仅按溶液计算，放热量会少算 ${instrument.toFixed(4)} kJ。保持假设温升不变，调大量热计热容，比较三条色带。`:'此时把仪器吸热近似为零。三种组合中酸碱的物质的量相同，理想模型下中和同样多的 H⁺，放热量相同。'
  }
 }
})

register('hess','盖斯定律与焓变叠加','311',[9,8],['盖斯定律','热化学方程式','反应焓变','石墨','一氧化碳'],{
 start:{reverse:0,twice:0,show:0},
 controls:[
  option('reverse','目标反应',['生成 CO','分解 CO']),
  option('twice','所有计量数',['原系数','加倍']),
  option('show','推导进度',['已知','逆写','相加'])
 ],
 help:[
  '已知数据来自第 9 页，温度 298 K，按第 8 页的约定取压强 101 kPa。图中上层、中层、下层含有相同种类和数量的原子。中层保留了尚未消耗的氧气。',
  '目标反应为生成 CO 时，石墨完全燃烧的焓变减去 CO 完全燃烧的焓变。逆向求解时交换始态与终态。箭头表示各状态的焓差，图示不描述反应历程或活化能。'
 ],
 scene({reverse,twice,show}){
  const m=twice+1,n=twice?'2':'',half=twice?'':'½',k=reverse?-m:m
  const target=[n+'C(s，石墨) ＋ '+half+'O₂(g)',n+'CO(g)']
  const a=-393.5*(show?k:m),b=283*(show?k:-m),result=-110.5*k
  const directed=(x,y1,y2,flip,c)=>arrow(`M${x} ${flip?y2:y1}V${flip?y1:y2}`,c,false,4)
  const state=(y,label)=>line(209,y,554,y,GRID,4)+word(382,y-11,label,INK,21)
  return{
   eq:(reverse?target.reverse():target).join(' → '),
   sub:'298 K　·　101 kPa　·　各箭头的焓变单位为 kJ·mol⁻¹',
   image:state(45,n+'C(s，石墨) ＋ '+n+'O₂(g)')+state(112,n+'CO(g) ＋ '+half+'O₂(g)')+state(284,n+'CO₂(g)')
    +path('M209 45H91M209 284H91M554 284H669M554 112H669',GREY,1.6,'none',dash)
    +directed(96,46,283,show&&reverse,BLUE)+directed(664,113,283,show&&!reverse,AMBER)
    +pill(96,167,164,44,'Ⅰ  '+signed(a),BLUE,'#e8f1fb',21)+pill(664,200,164,44,'Ⅱ  '+signed(b),AMBER,'#fff0de',21)
    +directed(509,47,111,reverse,TEAL)+word(534,84,show===2?signed(result):'ΔH ＝ ？',TEAL,21,'start',700)
    +word(382,170,show===0?'两步都生成 CO₂':show===1?(reverse?'逆写 Ⅰ，保留 Ⅱ':'保留 Ⅰ，逆写 Ⅱ'):'抵消等量的 CO₂',GREY,19)
    +word(382,211,show===2?signed(a)+' '+(b>0?'＋ ':'− ')+Math.abs(b).toFixed(1)+' ＝ '+signed(result):show?'Ⅰ ＋ Ⅱ':'Ⅰ　　　Ⅱ',TEAL,23,'middle',700),
   metrics:[['目标 ΔH',show===2?signed(result):'待求'],['反应 Ⅰ',signed(a)],['反应 Ⅱ',signed(b)]],
   title:['哪条方程式要逆写？','逆写时焓变要变号','焓变随方程式同步变化'][show],
   note:[
    '深蓝和橙色箭头代表已知的两条反应。为使 CO₂ 在相加时抵消，需要让它在一条反应里生成，在另一条里消耗。',
    '沿蓝色与橙色箭头走一遍，核对起点和终点是否与绿色箭头一致。把两步焓变按各自的符号相加。',
    '目标反应逆写时，始态和终态互换，ΔH 改变符号。把所有计量数加倍，再看三条箭头对应的数值。'
   ][show]
  }
 }
})

register('fuel','氢氧燃料电池的离子迁移','312',[19,18,20,43,44],['燃料电池','质子交换膜','电极反应','氢氧燃料电池','离子导体'],{
 start:{base:1,electrons:4},flow:true,
 controls:[
  option('base','离子导体',['质子交换膜','碱性电解液']),
  slider('electrons','累计转移电子',2,12,2,v=>v+' mol')
 ],
 help:[
  '第 19—20 页给出碱性和酸性条件下的氢氧电池反应。第 43—44 页讨论不同离子导体和水的回收位置。示意图只表示电荷迁移及电极界面的物质变化。',
  '电池供料充足，按电流效率 100% 统计。质子交换膜中的主要传导粒子是 H⁺。碱性电解液中画出参与两极反应的 OH⁻ 的净迁移方向，省略阳离子迁移和水的输运细节。',
  '碱性负极生成水，同时正极反应消耗水。净生成量需将两极的反应相加求得。'
 ],
 scene({base,electrons:n}){
  const water=n/2
  const an=base?'2H₂ ＋ 4OH⁻ → 4H₂O ＋ 4e⁻':'2H₂ → 4H⁺ ＋ 4e⁻'
  const ca=base?'O₂ ＋ 2H₂O ＋ 4e⁻ → 4OH⁻':'O₂ ＋ 4H⁺ ＋ 4e⁻ → 2H₂O'
  return{
   eq:'2H₂ ＋ O₂ → 2H₂O',
   sub:'负极氧化氢气，正极还原氧气　·　电子始终经外电路从左向右',
   image:arrow('M225 89V31H325',TEAL,true,5)+arrow('M433 31H535V89',TEAL,true,5)
    +pill(380,31,110,42,'用电器',INK,'#e6eff4')+word(267,23,'e⁻',TEAL,19)+word(486,23,'e⁻',TEAL,19)
    +rect(155,86,450,150,'#f1f6fa',11,'#9ab3c5',2)
    +rect(241,87,278,148,base?grad('water'):'#f0eaf9',0)
    +rect(209,78,32,166,grad('metal'),5)+rect(519,78,32,166,grad('metal'),5)
    +word(153,69,'负极  −',AMBER,21)+word(607,69,'正极  ＋',TEAL,21)
    +word(380,118,base?'碱性电解液':'质子交换膜',GREY,18)
    +arrow(base?'M491 161H269':'M269 161H491',base?BLUE:VIOLET,true,5)
    +pill(380,161,82,44,base?'OH⁻':'H⁺',base?BLUE:VIOLET,'white',23)
    +word(380,216,base?'OH⁻ 向负极迁移':'H⁺ 向正极迁移',INK,19)
    +arrow('M26 129H195',AMBER,true,4)+word(93,114,water+' mol H₂',AMBER,21)
    +arrow('M734 129H565',TEAL,true,4)+word(666,114,(n/4)+' mol O₂',TEAL,21)
    +(base?arrow('M193 203H26',BLUE,true,4)+word(93,188,n+' mol H₂O',BLUE,20)
       +arrow('M734 203H565',BLUE,true,4)+word(666,188,water+' mol H₂O',BLUE,20)
     :arrow('M565 203H734',BLUE,true,4)+word(666,188,water+' mol H₂O',BLUE,20))
    +line(380,268,380,311)+word(188,293,an,AMBER,20)+word(572,293,ca,TEAL,20),
   metrics:[['净生成 H₂O',water+' mol'],['回收水的一侧',base?'负极 · 氢气侧':'正极 · 氧气侧'],['转移电子',n+' mol']],
   title:'两极生成的水怎样计量？',
   note:base?`负极生成 ${n} mol 水，正极同时消耗 ${water} mol 水。将下方两个半反应按转移的电子数同比例换算，再相减求净产量。`:`H⁺ 穿过膜，在正极与 O₂、电子反应生成 ${water} mol 水。换用碱性电解液后，比较电子流向和水的回收位置。`
  }
 }
})

function dcWire(){
 return arrow('M160 94V31H310',TEAL,true,5)+arrow('M450 31H600V94',TEAL,true,5)
   +rect(311,9,138,44,INK,9)+word(380,38,'＋   直流   −','#fff',20)
   +word(233,23,'e⁻',TEAL,19)+word(527,23,'e⁻',TEAL,19)
}
function bath(x,y,w,h,fill=grad('water')){
 return rect(x+2,y,w-4,h-2,fill,3)+path(`M${x} ${y-35}v${h+25}q0 10 10 10h${w-20}q10 0 10 -10v${-h-25}`,'#7e9daf',3.5)+line(x+2,y,x+w-2,y,'#75adc8',2)
}
register('copper','铁钉镀铜与铜的电解精炼','313',[29,28,30],['电解精炼','铁钉镀铜','电镀','电解池','阴极','阳极泥'],{
 start:{refine:0,n:10},flow:true,
 controls:[
  option('refine','用电解实现不同目的',['铁钉镀铜','精炼铜']),
  slider('n','累计转移电子',0,20,1,v=>v+' mmol')
 ],
 help:[
  '第 28 页介绍铜的电解精炼，第 29—30 页为铁钉镀铜的实验设计及电极反应。图为通电状态下的原理模型，颜色、厚度和颗粒大小不按实际比例绘制。转移量是对一段电解过程的累计计量。',
  '镀铜模型用铜作阳极，铁钉作阴极，忽略置换和其他副反应。精炼模型假设阳极总电荷的 90% 来自 Cu、10% 来自 Zn，均氧化到＋2 价，银进入阳极泥。这个比例为对比而设，与实际粗铜组成无关。',
  '假设 Cu²⁺ 充足，阴极电流效率为 100%。转移 2 mmol 电子时，阴极析出 1 mmol 铜。溶液中 Cu²⁺ 的净变化量等于阳极生成量减去阴极消耗量。'
 ],
 scene({refine,n}){
  const f=n/20,u=55-21*f,amount=n/2,supply=refine?.90*amount:amount,diff=supply-amount
  const nail=path('M570 82H630V100H611V222L600 246L589 222V100H570Z','#6b8192',2,grad('metal'))
     +(f?path('M589 137V222L600 246L611 222V137','#c06a3c',f*15):'')
  return{
   eq:'阴极　Cu²⁺ ＋ 2e⁻ → Cu',
   sub:refine?'粗铜阳极溶解，精铜阴极增厚　·　假定 Zn 提供阳极电荷的 10%':'阳极 Cu → Cu²⁺ ＋ 2e⁻　·　待镀的铁钉接电源负极',
   image:dcWire()+bath(34,137,692,148,grad('blue'))
    +word(82,73,'阳极 ＋',AMBER,21)+word(681,73,'阴极 −',TEAL,21)
    +rect(160-u/2,84,u,158,grad('cu'),3,'#9e592e')
    +(refine?rect(578,84,44,158,grad('cu'),3,'#9e592e')
      +rect(578-f*12,137,44+f*24,105,'#edab73',3,'#aa5e30')
     :nail)
    +word(198,119,refine?'粗铜':'铜片',AMBER,20,'start')+word(557,119,refine?'精铜':'铁钉',TEAL,20,'end')
    +word(380,178,'Cu²⁺',BLUE,22)+arrow('M198 171H331',BLUE,true,4)+arrow('M430 171H562',BLUE,true,4)
    +word(380,257,refine?'酸化的 CuSO₄ 溶液':'CuSO₄ 溶液',INK,20)
    +(refine?arrow('M202 212H263',VIOLET,true,3.5)+word(301,219,'Zn²⁺',VIOLET)
     +list(Math.round(f*24),i=>circle(118+12*(i%8),277-8*Math.floor(i/8),4.7,'#657382','#e1e8eb',1))
     +word(163,310,'阳极泥含 Ag',GREY,18):'')
    +word(605,310,'阴极析出铜',TEAL,19),
   metrics:[['阴极析出 Cu',amount.toFixed(2)+' mmol'],['阳极生成 Cu²⁺',supply.toFixed(2)+' mmol'],['溶液 Cu²⁺ 净变化',signed(diff,2)+' mmol']],
   title:refine?'两极的铜为什么不等量？':'铜离子会一直减少吗？',
   note:refine?`此时有 ${(amount*.1).toFixed(2)} mmol 锌氧化成 Zn²⁺ 留在溶液中。它也提供电子，因而阳极补充的 Cu²⁺ 少于阴极消耗量。`:'每转移 2 mmol 电子，阳极补充 1 mmol Cu²⁺，恰好抵消阴极的消耗。图中铜层只覆盖浸入溶液的铁钉表面。'
  }
 }
})

register('rust','划痕处的钢铁腐蚀','314',[37,35,36],['金属的腐蚀与防护','牺牲阳极保护法','吸氧腐蚀','镀锌','镀锡','金属腐蚀'],{
 start:{cut:1,wet:1,labels:1},
 controls:[
  option('cut','金属镀层',['完好','有划痕']),
  option('wet','表面环境',['干燥','含氧水膜']),
  option('labels','电极过程',['先预测','看电子流向'])
 ],
 help:[
  '第 37 页比较完好和破损镀层的保护原理。这里取常温中性、溶有氧气的电解质水膜，锌、铁、锡均按常见金属活动性顺序分析，忽略钝化、氧气浓差和水膜成分变化。',
  '两种金属必须导电接触，并且破损处有电解质使其构成回路。图中只描述由镀层与铁形成的原电池，干燥或完好时不推断其他腐蚀速率。锌未耗尽时可作牺牲阳极。',
  '第 35 页说明这种吸氧腐蚀中铁先氧化为 Fe²⁺，再经过一系列反应形成铁锈。若水膜酸度较高，正极反应还可能以析氢为主。'
 ],
 scene({cut,wet,labels}){
  const active=cut&&wet,show=active&&labels
  function half(offset,zinc){
   const c=zinc?'zn':'metal',symbol=zinc?'Zn':'Sn'
   const film=path('M19 177Q38 74 177 74T339 177Z','#87bfdb',2,grad('water'))
   return `<g transform="translate(${offset} 0)">`
    +pill(179,26,194,39,zinc?'镀锌铁板':'镀锡铁板',zinc?TEAL:AMBER,zinc?'#e4f6ef':'#fff0e3',21)
    +rect(12,197,334,76,'#c1ced8',3,'#7991a4')
    +(wet?film+word(179,100,'含氧水膜',BLUE,18):word(179,113,'无电解质水膜',GREY,18))
    +(cut?rect(129,173,80,25,wet?'#c2e7f1':'#fff',0)
      +rect(12,168,120,30,grad(c),2,'#7391a5')+rect(211,168,135,30,grad(c),2,'#7391a5')
      :rect(12,168,334,30,grad(c),2,'#7391a5'))
    +word(72,190,symbol,INK,19)+word(281,190,symbol,INK,19)
    +word(179,262,'Fe',INK,22)
    +(show?arrow(zinc?'M72 198V228H170V202':'M170 202V228H72V198',TEAL,false,3.5)+word(121,220,'e⁻',TEAL,19)
     +arrow(zinc?'M281 198V228H185V202':'M185 202V228H281V198',TEAL,false,3.5)+word(239,220,'e⁻',TEAL,19)
     +word(73,152,zinc?'Zn²⁺':'OH⁻',zinc?AMBER:BLUE,20)
     +word(171,152,zinc?'OH⁻':'Fe²⁺',zinc?BLUE:AMBER,20)
     +word(275,152,zinc?'Zn²⁺':'OH⁻',zinc?AMBER:BLUE,20)
     +arrow(zinc?'M171 111V126':'M275 109V126',BLUE,false,2.6)
     +word(zinc?196:300,125,'O₂',BLUE,16):'')
    +word(179,305,show?(zinc?'Zn → Zn²⁺ ＋ 2e⁻':'Fe → Fe²⁺ ＋ 2e⁻'):active?'哪种金属作负极？':cut?'水膜缺失':'铁与外界隔离',show?AMBER:GREY,20)
    +'</g>'
  }
  return{
   eq:active?'吸氧腐蚀　O₂ ＋ 2H₂O ＋ 4e⁻ → 4OH⁻':'镀层、铁与电解质能否形成回路？',
   sub:'只比较镀层金属与铁组成的微电池　·　观察裸露处和相邻镀层',
   image:half(8,true)+line(380,34,380,287)+half(394,false),
   metrics:[['左图的铁',show?'作正极':active?'待判断':'未构成回路'],['右图的铁',show?'作负极':active?'待判断':'未构成回路'],['金属活动性','Zn ＞ Fe ＞ Sn']],
   title:!cut?'镀层隔绝了什么？':!wet?'电子能持续转移吗？':labels?'谁在为铁提供电子？':'先比较金属活动性',
   note:!cut?'两块板的铁都没有直接接触水膜。给镀层加一道划痕，再看两种金属是否都能保护铁。':!wet?'破损使铁暴露，但干燥时缺少电解质水膜。这里讨论的双金属微电池无法持续工作。':labels?'锌先被氧化，保护划痕处的铁。锡比铁不活泼，破损处的铁失电子生成 Fe²⁺，局部腐蚀会加剧。':'两种金属相互接触，且共同接触含氧水膜。请先判断各自的负极，再显示电子流向。'
  }
 }
})

register('orbit','航天器的氧气再生','31P',[46,45],['氧气再生','萨巴蒂尔反应','二氧化碳','甲烷','电解水','氢元素'],{
 start:{co2:1,reuse:100},flow:true,
 controls:[
  slider('co2','转化 CO₂',1,5,1,v=>v+' mol'),
  slider('reuse','产物水的电解比例',0,100,25,v=>v+'%')
 ],
 help:[
  '第 45—46 页给出二氧化碳经萨巴蒂尔反应、电解水实现氧气再生的流程。根据给定热化学方程式，在 298 K、产物为水蒸气时，反应焓变为 −164.9 kJ·mol⁻¹。运行过程中还需控制温度、输入电能。',
  '按恰好转化的 CO₂ 计，先消耗 4 倍物质的量的 H₂，再将生成的水部分或全部电解。假定已电解的水完全转化，所得氢气全部回收，甲烷离开该循环，未电解的水留存。',
  '按每一轮相同处理量，稳态补氢量为反应器需氢量减去可回收量。仅追踪二氧化碳的去向，不代表人体代谢、空间站实际工况或能量效率。'
 ],
 scene({co2:n,reuse}){
  const r=reuse/100,o=n*r,recovered=o*2,added=4*n-recovered
  const node=(x,y,w,t,sub,c=INK,bg='#eaf1f6')=>rect(x,y,w,73,bg,15)+word(x+w/2,y+29,t,c,21)+word(x+w/2,y+56,sub,c,18)
  return{
   eq:'CO₂ ＋ 4H₂ → CH₄ ＋ 2H₂O',
   sub:'萨巴蒂尔反应器生成水　·　再用电能驱动 2H₂O → 2H₂ ＋ O₂',
   image:node(12,98,132,'舱内气体','分离 CO₂',INK)+node(264,98,209,'萨巴蒂尔反应器','放热',AMBER,'#fff1e6')
    +node(604,98,142,'电解水','输入电能',BLUE,'#e7f2fb')
    +arrow('M146 135H261',INK,true,4)+word(203,120,n+' mol',INK,20)
    +arrow('M474 135H601',BLUE,true,4)+word(537,99,'H₂O',BLUE,19)+word(537,123,2*n+' mol',BLUE,18)
    +arrow('M675 95V36H77V94',o?TEAL:GREY,!!o,4)
    +pill(377,36,223,42,'再生 O₂　'+o+' mol',TEAL,'#e3f5ec',20)
    +arrow('M309 173V222H111',GREY,true,4)+word(202,207,'CH₄　'+n+' mol',INK,19)
    +word(60,229,'移出',GREY,19)
    +arrow('M676 174V280H428V174',r?VIOLET:GREY,!!r,4)
    +word(552,304,'回收 H₂　'+recovered+' mol',VIOLET,20)
    +arrow('M130 279H371V174',VIOLET,true,4)
    +word(243,303,'补充 H₂　'+added+' mol',VIOLET,20)
    +word(559,210,'水未电解',GREY,18)+word(559,236,(2*n-recovered)+' mol',INK,19),
   metrics:[['可再生 O₂',o+' mol'],['反应器需 H₂',4*n+' mol'],['氢元素回收率',reuse/2+'%']],
   title:'为什么还要补充氢气？',
   note:`每轮有 ${2*n} mol H₂ 所含的氢进入甲烷。${r===1?'即使水全部电解，也只能回收一半的氢元素。':`还有 ${2*n-recovered} mol 水未电解，下一轮需再补 ${added} mol H₂。`}`
  }
 }
})

// ΔG(T) is the textbook comparison at fixed reference compositions.
// These are deliberately separate from the equilibrium solver below.
const thermo=[
 ['CaCO₃(s) → CaO(s) ＋ CO₂(g)',178.2,169.6,'吸热且熵增，升温使 −TΔS 更负，能抵消正的焓变。'],
 ['4Fe(OH)₂(s) ＋ 2H₂O(l) ＋ O₂(g) → 4Fe(OH)₃(s)',-444.3,-280.1,'放热但熵减。降温使正的 −TΔS 项减小，有利于正向自发。'],
 ['2KClO₃(s) → 2KCl(s) ＋ 3O₂(g)',-78.03,494.4,'放热且熵增，两项都为负。即使判据为负，反应也可能因活化能较高而很慢。'],
 ['CO(g) → C(s，石墨) ＋ ½O₂(g)',110.5,-89.4,'吸热且熵减，两项都为正。在这个模型中，单靠调温无法使判据为负。']
]
register('gibbs','温度怎样影响自发方向','321',[55,54,56],['吉布斯自由能','熵变','焓变','反应方向','自发反应','吸热反应','放热反应'],{
 start:{which:0,t:298},
 controls:[
  option('which','表 2-1-1 中的反应',['碳酸钙分解','氢氧化亚铁氧化','氯酸钾分解','一氧化碳分解'],2),
  slider('t','温度 T',200,1800,1,x=>x+' K')
 ],
 help:[
  '只在等温、等压且不做非体积功的条件下使用 ΔG＝ΔH−TΔS。曲线上不同点代表在不同给定温度下分别判断同一反应方向。ΔG＝0 表示相应条件下达到平衡。',
  '热化学数据来自表 2-1-1。沿用教材近似，在整个温区内固定物态和组成条件，假设 ΔH、ΔS 不随温度变化。将 J 换成 kJ 后再相减。图上临界温度按 ΔH/ΔS 估算。',
  '图线只说明符号和温度项的影响。忽略物态变化及实际气体组成、分压的影响，不能据此确定实际反应温度或测算速率。'
 ],
 scene({which,t}){
  const [eq,h,s,explain]=thermo[which],ds=s/1000
  const g=T=>h-ds*T,a=g(200),b=g(1800),v=g(t),zero=h/ds
  const step=Math.ceil((Math.max(0,a,b)-Math.min(0,a,b))/145)*25
  const lo=Math.floor(Math.min(0,a,b)/step)*step-step,hi=Math.ceil(Math.max(0,a,b)/step)*step+step
  const X=x=>75+(x-200)*.405,Y=y=>265-214*(y-lo)/(hi-lo)
  const data=[200,...(zero>200&&zero<1800?[zero]:[]),1800]
  const tick=(hi-lo)/step
  const decision=Math.abs(v)<1e-8?'达到平衡':v<0?'正向能自发':'正向不能自发'
  return{
   eq,sub:`ΔH ＝ ${signed(h,which===2?2:1)} kJ·mol⁻¹　　ΔS ＝ ${signed(s)} J·mol⁻¹·K⁻¹`,
   image:word(75,25,'ΔG / (kJ·mol⁻¹)',INK,18,'start')
    +rect(75,Y(0),648,Y(lo)-Y(0),'#edf9f4',0)+rect(75,Y(hi),648,Y(0)-Y(hi),'#fff7ee',0)
    +list(tick+1,i=>line(75,Y(lo+step*i),723,Y(lo+step*i),lo+step*i===0?GREY:'#dfe8ea',lo+step*i===0?2:1)
     +word(54,Y(lo+step*i)+6,String(lo+step*i).replace('-','−'),GREY,16,'end'))
    +list(5,i=>word(X(200+400*i),287,200+400*i,GREY,17))
    +word(400,312,'T / K',GREY,18)+line(75,51,75,265,GREY,1.8)
    +data.slice(1).map((x,i)=>line(X(data[i]),Y(g(data[i])),X(x),Y(g(x)),g((x+data[i])/2)<0?TEAL:AMBER,4)).join('')
    +(zero>0?circle(X(zero),Y(0),6,'white',INK,2)+word(723,25,'临界温度约 '+zero.toFixed(1)+' K',INK,18,'end'):'')
    +line(X(t),Y(v),X(t),265,GREY,1.6,dash)+dot(X(t),Y(v),v<0?TEAL:AMBER)
    +pill(clamp(X(t),166,631),Y(v)<165?Y(v)+35:Y(v)-35,185,36,t+' K　'+signed(v,2),v<0?TEAL:AMBER,'#ffffffeb',18),
   metrics:[['ΔG / (kJ·mol⁻¹)',signed(v,2)],['−TΔS / (kJ·mol⁻¹)',signed(-ds*t,2)],['给定条件下',decision]],
   title:'ΔG ＝ ΔH − TΔS',
   note:explain+' 这里按教材近似固定焓变、熵变和物态，只比较等温等压、仅有体积功时的趋势。'
  }
 }
})

const no2Changes=[
 ['恒温压缩',298,.5,6.80,'体积减半，两种气体的浓度瞬间加倍，Q 变为原来的一半。平衡右移后，NO₂ 浓度仍可能高于压缩前。'],
 ['恒温膨胀',298,2,6.80,'体积加倍，两种浓度减半，Q 变为原来的两倍。随后 N₂O₄ 分解，NO₂ 浓度从刚膨胀时的低值回升。'],
 ['恒容升温',333,1,.601,'刚升温时各浓度不变，Q 不变。放热反应的 K 随升温减小，平衡向吸热的逆反应方向移动，颜色加深。'],
 ['恒容充入氩气',298,1,6.80,'温度和体积不变，加入氩气使总压升高，但两种反应气体的浓度不变。Q 仍等于 K，平衡不移动。']
]
register('no2','二氧化氮的平衡移动','322',[66,64,65,67],['化学平衡','浓度商','平衡常数','勒·夏特列原理','二氧化氮','四氧化二氮','压强'],{
 start:{change:0},
 controls:[option('change','改变一项条件',no2Changes.map(d=>d[0]),2)],
 time:timeline('条件改变后的进程',7,2),
 help:[
  '表 2-2-4 列出 K(298 K)＝6.80 L·mol⁻¹，K(333 K)＝0.601 L·mol⁻¹。按教材表值演算 Q＝c(N₂O₄)/c²(NO₂)，用于比较 Q 与 K。与标准气相热力学数据换算所得的浓度常数有差异。',
  '初始 298 K、1 L，取 c(NO₂)＝0.0100 mol·L⁻¹，依平衡关系得到 c(N₂O₄)＝0.000680 mol·L⁻¹。初始组成和体积是为演示设置的假设值。根据 NO₂ 和 N₂O₄ 中氮原子的总物质的量守恒、体积及新的 K 求新平衡。',
  '每一列的浓度单位均为 mol·L⁻¹。颜色仅随 NO₂ 浓度示意变化，假定观察光程相同。中间一栏为当前状态，右侧固定显示计算得到的终态。前半段表示改变条件，混合物暂未反应。后半段按反应进度插值，严格满足计量关系，播放时间与真实反应时间无关。'
 ],
 scene({change},t){
  const [what,temperature,vol,K,note]=no2Changes[change]
  const x0=.01,y0=.00068,xt=x0/vol,yt=y0/vol,C=xt+2*yt,x1=2*C/(1+Math.sqrt(1+8*K*C)),y1=(C-x1)/2
  const f=clamp(t*2-1,0,1),v=1+Math.min(1,t*2)*(vol-1)
  const x=x0/v+f*(x1-xt),y=y0/v+f*(y1-yt),q=y/(x*x),k=t<.5?6.80:K
  const direction=Math.abs(q-k)<1e-7?'Q ＝ K':q>k?'Q ＞ K':'Q ＜ K'
  const state=t===0?'初始平衡':t<.5?'改变条件':t===.5?'刚改变':t===1?'新平衡':'调整组成'
  function tube(cx,title,amount,volume,temp,ratio,emphasis){
   const h=67*volume,top=206-h,c=emphasis?TEAL:INK
   return word(cx,28,title,c,21)
    +rect(cx-75,62,150,147,grad('glass'),8,'#7394ac',2)
    +rect(cx-73,top,146,h,'#8f3914',3,'none',0,`opacity="${.12+amount*34}"`)
    +rect(cx-8,42,16,top-47,grad('metal'),2)+rect(cx-73,top-9,146,12,grad('metal'),2,'#7995a6')
    +word(cx,235,temp+' K  ·  '+Number(volume.toFixed(2))+' L',GREY,17)
    +word(cx,266,'c(NO₂)  '+amount.toFixed(5),c,19)
    +word(cx,295,'Q  '+num(ratio,3),c,20)
  }
  return{
   eq:'2NO₂(g) ⇌ N₂O₄(g)　　ΔH ＜ 0',
   sub:'按教材表值演算　·　浓度单位为 mol·L⁻¹　·　等光程颜色示意',
   image:tube(121,'初始平衡',x0,1,298,6.80,false)+tube(380,'当前 · '+state,x,v,t<.5?298:temperature,q,true)
    +tube(639,'预期终态',x1,vol,temperature,K,false)
    +arrow('M210 147H291',GREY,false,3)+arrow('M470 147H550',GREY,false,3),
   metrics:[['当前 Q / (L·mol⁻¹)',q.toFixed(3)],['K / (L·mol⁻¹)',k.toFixed(3)],['当前状态',direction]],
   phase:state,title:what,note:`刚改变时 Q ＝ ${(yt/(xt*xt)).toFixed(3)} L·mol⁻¹。`+note
  }
 }
})

// A single encounter follows the qualitative AB + C model on textbook page 79.
const ease=u=>.5-.5*Math.cos(Math.PI*clamp(u,0,1))
const blend=(a,b,t)=>a+(b-a)*t
const atom=(x,y,r,label,c)=>circle(x,y,r,c,'#ffffff',2.5)+circle(x-r*.32,y-r*.37,r*.21,'#ffffff38')+word(x,y+r*.28,label,'white',r*.86,'middle',700)
register('collision','从碰撞到过渡态','323',[79,78],['有效碰撞','活化能','过渡态','碰撞理论','基元反应','反应历程'],{
 start:{enough:1,aligned:1},
 controls:[
  option('enough','这一次碰撞的能量',['不足','充足']),
  option('aligned','C 接近 AB 的哪一端？',['靠近 A 端','靠近 B 端'])
 ],
 time:timeline('碰撞进程',5,2),
 help:[
  '取第 79 页的抽象反应 AB ＋ C → A ＋ BC，假设只有 C 靠近 B 端的取向符合本例要求。一次相遇要同时满足能量和取向条件，才按有效碰撞展示。',
  '上半图保留三个符号的身份，实线代表完整的键，虚线代表变化中的相互作用。下半图表示反应路径上的相对能量，曲线的高度和反应热为定性示意。橙线为反应物的平均能量。',
  '将滑条拖到中间，观察有效碰撞的过渡态。无效碰撞只演示散开，不在反应路径上标出对应位置。距离、速率与能量均未按比例，不能用于预测具体碰撞结果。'
 ],
 scene({enough,aligned},t){
  const success=enough&&aligned,forward=t<=.5||success?t:1-t,first=forward<.5
  const f=ease(first?forward*2:forward*2-1)
  const start=[193,268,679],mid=success?[277,380,483]:[305,380,455],end=[81,492,567]
  const [a,b,c]=start.map((value,i)=>first?blend(value,mid[i],f):blend(mid[i],end[i],f))
  const phase=t<.42?'相互接近':t<.58?success?'过渡态':'碰撞':success?'产物分离':'反弹分离'
  const ab=aligned?'A':'B',ba=aligned?'B':'A',c1=aligned?BLUE:TEAL,c2=aligned?TEAL:BLUE
  const coord=u=>[95+619*u,265-84*Math.sin(u*Math.PI)**4+19*ease((u-.5)*2)]
  const [px,py]=coord(t)
  return{
   eq:'AB ＋ C → A ＋ BC',
   sub:'单次相遇的简化模型　·　只有 B 端朝向 C 才满足本例的取向要求',
   image:
    (forward<.58?line(a,75,b,75,GREY,6,success&&forward>.42?dash:''):'')
    +(success&&forward>.42?line(b,75,c,75,GREY,6,forward<.58?dash:''):'')
    +atom(a,75,31,ab,c1)+atom(b,75,31,ba,c2)+atom(c,75,31,'C',AMBER)
    +(t<.34?arrow(`M${b+40} 75h50`,TEAL,false,3)+arrow(`M${c-40} 75h-50`,AMBER,false,3):'')
    +word(380,140,phase+'　·　'+(t<.42?'AB ＋ C':success?t<.58?'A ⋯ B ⋯ C':'A ＋ BC':'AB ＋ C'),INK,20)
    +arrow('M80 299V161',GREY,false,2)+arrow('M80 299H738',GREY,false,2)
    +word(19,181,'能量',GREY,17,'start')+word(718,313,'反应进程',GREY,16,'end')
    +line(86,265,463,265,AMBER,1.8,dash)
    +path(curve(coord),success?TEAL:'#a8bac7',3.5)
    +arrow('M404.5 265V181',BLUE,false,2.6)+word(386,230,'Eₐ',BLUE,18)
    +word(404.5,167,'过渡态',GREY,17)
    +word(121,250,'反应物',GREY,17)+word(684,262,'产物',GREY,17)
    +(success?dot(px,py,TEAL):word(595,204,'未越过能垒',AMBER,19)),
   metrics:[['碰撞结果',success?'有效碰撞':'无效碰撞'],['能量条件',enough?'满足':'不足'],['取向条件',aligned?'满足':'不满足']],
   phase,title:success?'旧键与新键怎样变化？':'为什么碰撞后仍是原反应物？',
   note:success?'拖到中点，A—B 键尚未完全断裂，B—C 键尚未完全形成。越过过渡态后，A 与 BC 分离。':!enough?'能量不足，无法到达需要的过渡态。即使 B 端朝向 C，这一次相遇也难以使旧键断裂。':'能量足够，但这次 C 接触了 A 端，无法沿图示路径形成 B—C 键。改变取向后再播放一次。'
  }
 }
})

const rateData=[[.0076,.0153,.0227],[.0076,.0151,.0228]]
register('rates','从实验数据找出速率方程','323',[76,75],['浓度','反应速率','反应速率常数','过氧化氢','速率方程'],{
 start:{variable:0,multiple:0,model:0},
 controls:[
  option('variable','只改变一种物质的浓度',['HI','H₂O₂']),
  option('multiple','与实验 1 对照',['浓度加倍','浓度变为三倍']),
  option('model','与速率预测比较',['按一次方','按二次方'])
 ],
 help:[
  '全部实测值取自表 2-3-2。实验 1 是共同基准，实验 2、3 只增大 HI 的浓度，实验 4、5 只增大 H₂O₂ 的浓度。除图中变量外，另一反应物的浓度为 0.100 mol·L⁻¹。',
  '蓝色柱为实测速率，橙色柱为用实验 1 的速率乘以所选浓度倍数的一次方或二次方算得的预测值。两者置于同一零起点，按当前最大值确定纵向比例。',
  '按表列数值，两项指数均近似为 1。总反应计量数与浓度指数的关系不能由这个例子推广到其他反应。'
 ],
 scene({variable,multiple,model}){
  const data=rateData[variable],names=variable?['H₂O₂','HI']:['HI','H₂O₂']
  const factor=multiple+2,observed=data[factor-1],predicted=data[0]*factor**(model+1),ratio=observed/data[0]
  const max=model ? .075 : .025
  const y=v=>262-190*v/max
  const bars=list(3,j=>{
   const x=173+j*219,calc=data[0]*(j+1)**(model+1),selected=j===factor-1
   return (selected?rect(x-94,45,190,252,'#e9f3fa',10):'')
    +rect(x-66,y(data[j]),58,262-y(data[j]),BLUE,6)
    +rect(x+8,y(calc),58,262-y(calc),AMBER,6)
    +word(x-38,y(data[j])-9,data[j].toFixed(4),BLUE,18)
    +word(x+38,y(calc)-9,calc.toFixed(4),AMBER,18)
    +word(x,287,'实验 '+(j===0?1:j+1+2*variable),selected?INK:GREY,19)
    +word(x,311,((j+1)*.1).toFixed(3)+' mol·L⁻¹',GREY,17)
  })
  return{
   eq:'H₂O₂ ＋ 2HI → 2H₂O ＋ I₂',
   sub:`298 K　·　保持 c(${names[1]}) ＝ 0.100 mol·L⁻¹　·　比较 c(${names[0]}) 的影响`,
   image:word(51,26,'速率 / (mol·L⁻¹·s⁻¹)',GREY,19,'start')+rect(418,11,17,17,BLUE,4)+word(447,26,'实测',BLUE,18,'start')
    +rect(543,11,17,17,AMBER,4)+word(572,26,'按'+(model?'二次方':'一次方')+'预测',AMBER,18,'start')
    +bars+line(51,262,734,262,GREY,2),
   metrics:[['实测速率倍数',ratio.toFixed(2)+' 倍'],['预测倍数',(predicted/data[0]).toFixed(0)+' 倍'],['浓度倍数',factor+' 倍']],
   title:model?'计量数能当指数吗？':'哪条规律更吻合？',
   note:model?'二次方模型明显高估了速率。即使 HI 在总反应中的系数是 2，它在本例速率方程中的指数也需要根据实验确定。':`只把 ${names[0]} 浓度变为 ${factor} 倍，实测速率约为原来的 ${ratio.toFixed(2)} 倍。再切换变量，可归纳出 v＝kc(H₂O₂)c(HI)。`
  }
 }
})

// The same eight atoms remain visible in all stages of the surface route.
register('surface','合成氨的催化剂表面','324',[86,88],['工业合成氨','吸附','脱附','催化历程','活性中心','催化剂'],{
 start:{bonds:1},
 controls:[option('bonds','成键标记',['仅看原子','显示化学键'])],
 time:timeline('表面反应进程',12,6),
 help:[
  '据第 86 页图 2-4-3 改绘。示意反应物扩散、吸附与解离、逐步加氢、脱附及产物离开表面。氮、氢的原子数在每一帧中保持不变。虚线表示粒子与催化剂表面的相互作用。',
  '图中用同一排位点代表催化剂表面，位置及吸附方式只为展示反应次序。未按真实晶面、键长、分子构型、吸附占位或时间尺度绘图。逐步加氢为教学简化。',
  '教材指出，所述催化历程中氮的吸附分解要求的活化能最高。催化剂改变达到平衡的快慢，不改变给定温度下的平衡常数。'
 ],
 scene({bonds},t){
  // The two N atoms and the three H₂ pairs are reflected about the centre.
  const q=Math.min(5,Math.floor(t*6)),u=ease(t*6-q)
  const frames=[
   [[349,49],[57,82],[106,82],[357,134]],
   [[349,137],[57,142],[106,142],[357,201]],
   [[235,189],[65,189],[149,189],[314,189]],
   [[235,182],[65,189],[187,157],[314,189]],
   [[235,182],[100,189],[235,128],[283,157]],
   [[235,153],[187,179],[235,99],[283,179]],
   [[200,95],[152,121],[200,41],[248,121]]
  ]
  const coords=frames[q].map(([x,y],i)=>[blend(x,frames[q+1][i][0],u),blend(y,frames[q+1][i][1],u)])
  const k=t*6,stage=Math.min(6,Math.floor(k+.000001))
  const labels=['扩散接近','表面吸附','解离吸附','形成 NH','形成 NH₂','形成 NH₃','脱附离开']
  const summary=['N₂ ＋ 3H₂','N₂ ＋ 3H₂','2N* ＋ 6H*','2NH* ＋ 4H*','2NH₂* ＋ 2H*','2NH₃*','2NH₃']
  let image=rect(24,226,712,63,'#e5edf3',14)+list(13,i=>circle(62+i*53,242,22,grad('metal'),'#869cac',1))+word(380,310,'铁催化剂表面　·　位点示意',GREY,18)
  for(const r of [0,1]){
   const points=coords.map(([x,y])=>[r?760-x:x,y])
   const connect=(a,b,extra='')=>line(...a,...b,INK,4,extra)
   if(bonds){
    if(k<1.58){
     if(!r){
      for(const dy of [-6,0,6])image+=line(points[0][0],points[0][1]+dy,760-points[0][0],points[0][1]+dy,INK,2.6)
      image+=connect(points[3],[760-points[3][0],points[3][1]])
     }
     image+=connect(points[1],points[2])
    }
    if(k>=1&&k<5.35){
     for(const [i,[x,y]] of points.entries()){
      if(i===0||(i===1&&k<4.25)||(i===2&&k<2.5)||(i===3&&k<3.5))image+=line(x,y,x,221,GREY,2.4,dash)
     }
    }
    for(const [index,limit] of [[2,2.55],[3,3.55],[1,4.55]]){
     if(k>=limit)image+=connect(points[0],points[index])
    }
   }
   for(const [i,p] of points.entries())image+=atom(...p,i?18:26,i?'H':'N',i?TEAL:BLUE)
  }
  return{
   eq:'N₂ ＋ 3H₂ ⇌ 2NH₃',
   sub:'逐步追踪 2 个氮原子与 6 个氢原子　·　* 表示吸附态',
   image,phase:labels[stage],
   metrics:[['最近完成的一步',labels[stage]],['该步粒子',summary[stage]]],
   title:stage<3?'哪一步影响总速率？':stage<6?'表面反应怎样进行？':'为什么要及时移出氨？',
   note:stage<3?'教材所述历程中，氮气吸附分解的活化能最高。先观察氮分子如何接近催化剂，再看氮原子怎样分散到表面。':stage<6?'吸附的氮原子与氢原子逐步结合。按“下一步”核对已形成的 N—H 键，看看还剩多少未结合的氢原子。':'生成的氨从表面脱附，活性中心重新可用。分离氨既能帮助表面腾出位点，也有利于平衡向合成氨的方向移动。'
  }
 }
})

const catalystData=[
 ['CuO / ZnO / Al₂O₃',78,40],['CuO / ZnO / ZrO₂',96,88],
 ['CuO / ZnO / ZrO₂ / MnO',88,100],['CuO / ZnO / ZrO₂ / MnO',138,91]
]
const feedData=[['2∶1',11.63,3.04],['3∶1',13.68,4.12],['5∶1',15.93,5.26],['7∶1',18.71,6.93]]
register('methanol','甲醇产率与催化剂选择','32P',[93,92,91],['二氧化碳','甲醇','催化剂','选择性','时空收率','副反应'],{
 start:{table:0,index:2},
 controls:[
  option('table','比较同一组实验',['催化剂组成','氢碳投料比']),
  option('index','选中一行数据',['第 1 行','第 2 行','第 3 行','第 4 行'],2)
 ],
 help:[
  '两组数据有不同实验条件。催化剂组来自表 2-5-3，投料比 n(H₂)∶n(CO₂) 为 3∶1。投料比组来自表 2-5-2，使用 CuO-ZnO-Al₂O₃ 催化剂。为便于切换，投料比组由教材的列改排为行。',
  '催化剂组中，时空收率以每千克催化剂每小时的甲醇克数表示。选择性表示反应掉的二氧化碳中用于生成甲醇的比例。氧化物组成的百分数为质量分数。',
  '投料比组给的是转化率与产率的百分数。条形从零起，两个指标各有自己的标尺，按列内数值比较。不同组的数据不能直接排序。'
 ],
 scene({table,index}){
  const data=table?feedData:catalystData,[label,v,w]=data[index]
  const names=table?['H₂∶CO₂','CO₂ 转化率 / %','甲醇产率 / %']:['催化剂','时空收率 / (g·kg⁻¹·h⁻¹)','选择性 / %']
  const max=table?[20,8]:[150,100]
  const notes=['CuO 65.8%　ZnO 26.3%　Al₂O₃ 7.9%','CuO 62.4%　ZnO 25.0%　ZrO₂ 12.6%','CuO 65.8%　ZnO 26.6%　ZrO₂ 3.6%　MnO 4%','CuO 65.8%　ZnO 26.6%　ZrO₂ 5.6%　MnO 2%']
  const bar=(x,y,value,hi,c)=>rect(x,y-9,192,18,'#e4ebf0',8)+rect(x,y-9,192*value/hi,18,c,8)+word(x+204,y+6,value,c,19,'start',650)
  return{
   eq:'CO₂ ＋ 3H₂ ⇌ CH₃OH ＋ H₂O',
   sub:table?'表 2-5-2　·　553 K，2 MPa，CuO-ZnO-Al₂O₃ 催化剂':'表 2-5-3　·　553 K，4 MPa，n(H₂)∶n(CO₂) ＝ 3∶1',
   image:word(73,29,names[0],INK,19)+word(286,29,names[1],BLUE,18)+word(581,29,names[2],TEAL,19)
    +list(4,i=>{
     const [title,a,b]=data[i],y=72+i*50
     return (i===index?rect(5,y-24,750,48,'#e9f7f3',9,'#95cebf'):line(11,y+24,749,y+24,'#e7eef1',1.5))
      +word(73,y+6,table?title:'第 '+(i+1)+' 组',i===index?TEAL:INK,20)+bar(165,y,a,max[0],BLUE)+bar(462,y,b,max[1],TEAL)
    })
    +word(380,277,table?'另一种可能的碳去向':label,INK,19)
    +word(380,306,table?'CO₂ ＋ H₂ ⇌ CO ＋ H₂O':notes[index],GREY,18),
   metrics:table?[['CO₂ 转化率',v+'%'],['甲醇产率',w+'%'],['投料比',label]]:[['时空收率',v+' g·kg⁻¹·h⁻¹'],['选择性',w+'%'],['当前组别','第 '+(index+1)+' 组']],
   title:table?'转化的碳都变成了甲醇吗？':'哪一组更合适？',
   note:table?'反应掉的 CO₂ 还可能生成 CO。在同一表列条件下，增大 H₂ 与 CO₂ 的投料比，两个指标都升高。不能由此断言投氢越多越经济。':'第 3 组选择性最高，第 4 组时空收率最大。比较两组最后两种氧化物的质量分数，再讨论优先减少副产物或提高产出时如何选择。'
  }
 }
})

const waterTable=[[25,1e-14],[55,7.3e-14],[80,2.5e-13],[100,5.5e-13]]
register('water','中性水的 pH 会变吗','331',[101,100,104],['水的电离','水的离子积','pH','中性','温度','酸碱性'],{
 start:{temp:2,solution:0},
 controls:[
  option('temp','水的温度',['25 ℃','55 ℃','80 ℃','100 ℃'],2),
  option('solution','比较对象',['纯水','pH ＝ 7','pH ＝ 6.5'])
 ],
 help:[
  '取表 3-1-1 的四个温度及相应水的离子积。按教材稀水溶液近似，Kw＝c(H⁺)c(OH⁻)。用 mol·L⁻¹ 表示浓度并取以 10 为底的负对数。',
  '纯水中 c(H⁺)＝c(OH⁻)，故中性时 pH＝−½ lg Kw。选定固定 pH 时，比较的是各温度下恰好具有这一 pH 的不同溶液，并不假定同一杯溶液升温后 pH 不变。',
  '图中两种离子采用同一对数浓度轴。未绘制为维持电中性而存在的其他离子。'
 ],
 scene({temp,solution}){
  const [T,K]=waterTable[temp],neutral=-Math.log10(K)/2
  const ph=[neutral,7,6.5][solution],h=10**-ph,oh=K/h
  const nature=Math.abs(neutral-ph)<1e-8?'中性':ph<neutral?'酸性':'碱性'
  const X=p=>100+(p-5.5)*279
  const Y=c=>129-42*(Math.log10(c)+6)
  function column(x,c,label,color){
   return word(x,30,label,color,21)+line(x,45,x,217,GRID,5)
    +line(x,Y(c),x,217,color,6)+dot(x,Y(c),color)
    +word(x+18,Y(c)+5,sci(c,3),color,19,'start')
  }
  const center=100+(neutral-5.5)*279
  return{
   eq:'H₂O ⇌ H⁺ ＋ OH⁻',
   sub:`${T} ℃　·　水的离子积 Kw ＝ ${sci(K)} mol²·L⁻²`,
   image:word(13,30,'c / (mol·L⁻¹)',GREY,17,'start')
    +list(5,i=>line(100,45+42*i,731,45+42*i,GRID,1.3)+word(89,51+42*i,'10'+sup(-4-i),GREY,17,'end'))
    +column(244,h,'H⁺',AMBER)+column(524,oh,'OH⁻',BLUE)
    +rect(100,249,center-100,12,'#eabaa0',4)+rect(center,249,720-center,12,'#91badf',4)
    +word(38,260,'pH',INK,19)
    +line(center,237,center,270,TEAL,3)+word(center,234,'中性 '+neutral.toFixed(2),TEAL,18)
    +path(`M${X(ph)} 254l-9 17h18Z`,INK,1,INK)
    +word(X(ph),293,'当前 '+ph.toFixed(2),INK,19)
    +word(100,294,'偏酸',AMBER,17,'start')+word(720,294,'偏碱',BLUE,17,'end'),
   metrics:[['溶液 pH',ph.toFixed(2)],['中性时的 pH',neutral.toFixed(2)],['酸碱性',nature]],
   title:solution?'同一个 pH 代表同一酸碱性吗？':'离子变多为什么仍是中性？',
   note:solution?'这里分别取各温度下具有所选 pH 的溶液。对照两种离子的浓度，判断一个数值能否适用于不同温度下的中性溶液。':'纯水中每电离出一个 H⁺，就同时产生一个 OH⁻。升温时水的离子积增大，二者浓度一同升高，仍保持相等。'
  }
 }
})

// Charge balance, using textbook concentrations and ideal activities.
// cNa and cCl stand for fixed concentrations of spectator ions.
const ka=1.7e-5,kb=1.774e-5,kw=1e-14
function acidState(totalAcetate,totalAmmonia,cNa,cCl){
 const charge=h=>h+cNa+totalAmmonia*h/(h+kw/kb)-cCl-kw/h-totalAcetate*ka/(h+ka)
 let a=-14,b=0
 for(let i=0;i<64;i++){
  const mid=(a+b)/2
  if(charge(10**mid)>0)b=mid
  else a=mid
 }
 const h=10**((a+b)/2)
 return{h,oh:kw/h,ph:-Math.log10(h)}
}
function dilution(logVolume,ratio){
 const a=.1/10**logVolume,salt=a*ratio
 const eq=acidState(a+salt,0,salt,0)
 return {...eq,a,salt,degree:100*(eq.h-eq.oh)/a}
}
register('acetate','稀释与醋酸电离平衡','332',[109,110,107],['醋酸','电离平衡','电离度','电离常数','同离子效应','醋酸钠'],{
 start:{logVolume:1,salt:0},
 controls:[
  slider('logVolume','稀释倍数',0,3,.05,v=>num(10**v,1)+' 倍'),
  option('salt','起始加入的醋酸钠',['不加','0.010 mol','0.10 mol'])
 ],
 help:[
  '初始有 1.0 L、0.10 mol·L⁻¹ 醋酸，按选择加入不同量的醋酸钠，忽略固体对体积的影响。此后两种溶质随加水同时被稀释。横坐标用对数刻度表示稀释倍数。每幅曲线的纵轴各自从零起。',
  '按 25 ℃ 的教材数据，醋酸 Kₐ 取 1.7×10⁻⁵ mol·L⁻¹，水的离子积取 1.0×10⁻¹⁴ mol²·L⁻²。联立水的离子积、醋酸电离平衡、物料守恒、电荷守恒求出 H⁺ 浓度。忽略活度效应。',
  '加入醋酸钠时，净电离百分数按平衡时额外形成的醋酸根占起始醋酸的比例计算，即 [c(H⁺)−c(OH⁻)] 除以稀释后的醋酸投料浓度。它不包含醋酸钠直接提供的醋酸根。'
 ],
 scene({logVolume:l,salt}){
  const r=[0,.1,1][salt],now=dilution(l,r)
  function plot(offset,key,title,format,c){
   const max=(key==='degree'?dilution(3,r):dilution(0,r))[key]*1.15
   const X=x=>offset+46+x*94,Y=y=>243-176*y/max
   return word(offset+180,29,title,c,20)
    +list(4,i=>line(X(i),61,X(i),243,GRID,1.5)+word(X(i),270,10**i,GREY,17))
    +line(X(0),243,X(3),243,GREY,1.6)+word(X(0)-10,249,'0',GREY,17,'end')
    +path(curve(x=>[X(3*x),Y(dilution(3*x,r)[key])]),c,3.5)
    +line(X(l),Y(now[key]),X(l),243,c,1.8,dash)+dot(X(l),Y(now[key]),c)
    +'<g stroke="white" stroke-width="5" paint-order="stroke">'+word(clamp(X(l),offset+92,offset+291),Y(now[key])-18,format(now[key]),c,20)+'</g>'
    +word(offset+187,304,'稀释倍数（对数刻度）',GREY,17)
  }
  return{
   eq:'CH₃COOH ⇌ H⁺ ＋ CH₃COO⁻',
   sub:`25 ℃　·　Kₐ ＝ 1.7×10⁻⁵ mol·L⁻¹　·　醋酸投料浓度 ${sci(now.a,3)} mol·L⁻¹`,
   image:plot(14,'degree',salt?'醋酸净电离百分数':'电离度 α',x=>x.toFixed(3)+'%',TEAL)
    +line(380,18,380,305,GRID,1.4)+plot(395,'h','c(H⁺) / (mol·L⁻¹)',x=>sci(x,3),BLUE),
   metrics:[['H⁺ 浓度 / (mol·L⁻¹)',sci(now.h,3)],[salt?'净电离百分数':'电离度 α',now.degree.toFixed(3)+'%'],['溶液 pH',now.ph.toFixed(2)]],
   title:salt?'同一种离子怎样影响平衡？':'电离更多，H⁺ 就更浓吗？',
   note:salt?'保持稀释倍数不变，比较加入醋酸钠前后。醋酸钠提供 CH₃COO⁻，使醋酸电离平衡向左移动，H⁺ 浓度下降。':'稀释时电离平衡向右移动，已电离的醋酸占比增大。与此同时，体积增大的倍数更大，所以 H⁺ 的浓度仍下降。'
  }
 }
})

register('hydrolysis','盐类水解与酸碱性','332',[112,107,109,113,115],['盐类的水解','水解平衡','醋酸钠','氯化铵','电荷守恒','弱电解质','酸碱性'],{
 start:{cation:0,anion:1,amount:0},
 controls:[
  option('cation','盐的阳离子',['Na⁺','NH₄⁺']),
  option('anion','盐的阴离子',['Cl⁻','CH₃COO⁻']),
  option('amount','盐的浓度 / (mol·L⁻¹)',['0.10','0.010','0.001'])
 ],
 help:[
  '用第 112 页的两类水解及第 115 页的醋酸铵作比较。假设可溶性盐完全电离，Na⁺ 和 Cl⁻ 在本模型中不发生水解。图中箭头突出与水电离产生的离子结合的过程，各步都可逆。',
  '25 ℃ 时采用第 107 页醋酸 Kₐ＝1.7×10⁻⁵ mol·L⁻¹、第 109 页表 3-2-2 中一水合氨的电离常数 1.774×10⁻⁵ mol·L⁻¹。水的离子积取 1.0×10⁻¹⁴ mol²·L⁻²。联立电荷、物料守恒及平衡关系求解，忽略活度效应。',
  '两种弱电解质的电离常数十分接近。采用这组数值，醋酸铵的 pH 略大于 7，接近中性。换用精度不同的常数，结果会略有差异。'
 ],
 scene({cation:a,anion:b,amount}){
  const acidIon=a?'NH₄⁺':'Na⁺',baseIon=b?'CH₃COO⁻':'Cl⁻',formula=b?(a?'CH₃COONH₄':'CH₃COONa'):(a?'NH₄Cl':'NaCl')
  const C=[.1,.01,.001][amount],data=acidState(b*C,a*C,(1-a)*C,(1-b)*C)
  const nature=a&&b?'接近中性':a?'酸性':b?'碱性':'中性'
  const note=a&&b?'两种离子都能水解。要比较酸碱性的强弱才可下结论。本例两种电离常数接近，按所选常数估算 pH 略大于 7。':a?'NH₄⁺ 结合水电离产生的 OH⁻ 形成一水合氨，H⁺ 浓度大于 OH⁻ 浓度。改变盐浓度，观察 pH 如何接近 7。':b?'CH₃COO⁻ 结合水电离产生的 H⁺ 形成醋酸，OH⁻ 浓度大于 H⁺ 浓度。再换成氯化铵作比较。':'在这个稀溶液模型里，Na⁺ 和 Cl⁻ 都不发生水解，水电离出的 H⁺ 与 OH⁻ 的浓度相等。'
  const arm=(x,ion,partner,product,on,color)=>{
   return pill(x,100,152,46,ion,color,color===BLUE?'#e8f2fc':'#fff1e6',22)
    +word(x,151,on?'＋':'',GREY,21)
    +pill(x,183,102,43,partner,color,'#f3f6f8',21)
    +(on?word(x,245,'⇅',color,32)+word(x,286,product,color,23):word(x,259,ion+' 不发生水解',GREY,18))
  }
  return{
   eq:`${formula} → ${acidIon} ＋ ${baseIon}`,
   sub:'25 ℃　·　跟踪盐电离出的离子怎样影响水的电离平衡',
   image:word(380,34,'H₂O ⇌ OH⁻ ＋ H⁺',INK,22)
    +arm(134,acidIon,'OH⁻','NH₃·H₂O',!!a,BLUE)
    +arm(626,baseIon,'H⁺','CH₃COOH',!!b,AMBER)
    +path('M313 51V183H194',BLUE,2.3,'none',dash)+path('M447 51V183H566',AMBER,2.3,'none',dash)
    +pill(380,183,113,57,'水电离',INK,'#f0f5f9',19)
    +word(380,255,a&&b?'两边都水解':a?'H⁺ 较多':b?'OH⁻ 较多':'两者相等',INK,20),
   metrics:[['pH 估算值',data.ph.toFixed(2)],['c(H⁺) / (mol·L⁻¹)',sci(data.h,3)],['c(OH⁻) / (mol·L⁻¹)',sci(data.oh,3)]],
   title:formula+' 溶液呈'+nature,note
  }
 }
})

register('floc','水解、胶体与悬浮物沉降','332',[116,115,113],['盐类水解','氢氧化铝','胶体','净水','吸附','沉降','水解平衡'],{
 start:{shown:1},
 controls:[option('shown','微观标记',['只看水样','显示图例'])],
 time:timeline('从水解到沉降',11,3),
 help:[
  '以第 115—116 页净水情境为例。铝离子与天然水中的碳酸氢根相互促进水解，使氢氧化铝胶体更易生成。胶体吸附悬浮物，较大的絮体加速沉降。',
  '两杯初始悬浮物按相同位置示意。只画被追踪的悬浮颗粒和铝盐组形成的胶体，省略水分子、离子以及生成的二氧化碳。未按实际粒径、沉降时间或去除比例绘制。',
  '澄清只表示部分悬浮物被移除，不能据此判断水中可溶性污染物和微生物的含量或饮用安全性。'
 ],
 scene({shown},t){
  const phase=Math.max(0,Math.ceil(t*3-1e-8)),bind=ease(3*t-1),settle=ease(3*t-2),form=ease(3*t)
  const labels=['初始水样','水解形成胶体','吸附与聚集','较快沉降']
  function sample(offset,treated){
   let clouds='',dirt=''
   for(let j=0;j<6;j++){
    const tx0=79+101*(j%3)+8*(j>2),ty=104+68*(j>2)
    const tx=blend(tx0,61+97*(j%3)+46*(j>2)+4*Math.sin(j*3.5),settle)
    const fy=blend(ty,185+35*(j>2)+2*Math.cos(j*4.7),settle)
    if(treated){
     clouds+='<g opacity="'+form+'">'+list(6,k=>{
      const angle=k*Math.PI/3
      return circle(tx+14*Math.cos(angle),fy+8*Math.sin(angle),13+3*bind,'#ffffffc4','#81b6c6',1.1)
     })+'</g>'
    }
    for(let k=0;k<5;k++){
     const index=j*5+k
     const x=clamp(tx0-35+(k*17+5*j)%78+7*Math.sin(index*43.7),35,323),y=ty-21+(k*23+17*j)%48+6*Math.cos(61.9*index)+11*t
     const angle=k*2*Math.PI/5
     const px=treated?blend(x,tx+15*Math.cos(angle),bind):x
     const py=treated?blend(y,fy+9*Math.sin(angle),bind):y
     dirt+=circle(px,py,4+index%3,'#996234','#6b4d31',.7)
    }
   }
   return `<g transform="translate(${offset} 0)">`+word(180,29,treated?'有铝盐':'对照 · 无铝盐',treated?TEAL:GREY,21)
    +bath(24,72,312,174)+clouds+dirt+'</g>'
  }
  return{
   eq:'Al³⁺ ＋ 3HCO₃⁻ → Al(OH)₃↓ ＋ 3CO₂↑',
   sub:'含有 HCO₃⁻ 的浑浊水样　·　对照相同时间内的悬浮物分布',
   image:sample(11,false)+sample(391,true)
    +(shown?circle(210,288,6,'#996234')+word(227,295,'悬浮颗粒',INK,18,'start')
      +circle(413,288,13,'#e3f5fa','#81b6c6')+word(435,295,'氢氧化铝胶体',INK,18,'start'):''),
   metrics:[['对照组','缓慢沉降'],['铝盐组',labels[phase]]],
   phase:labels[phase],title:['为何要设置对照？','天然水中的 HCO₃⁻ 有什么作用？','絮体为什么变大？','澄清就能直接饮用吗？'][phase],
   note:['两杯初始水样相同。观察右杯中胶体出现后悬浮颗粒的位置，把自然沉降与絮凝作用区分开。','Al³⁺ 水解产生 H⁺，HCO₃⁻ 能与 H⁺ 反应。铝离子的水解受到促进，形成氢氧化铝胶体。','氢氧化铝胶体吸附悬浮颗粒，颗粒聚集成较大的絮体。对比同样时间里两杯水的上层。','上层水变清说明部分悬浮物已沉降。仅凭透明度无法判断微生物或可溶性污染物是否达标。'][phase]
  }
 }
})

register('ksp','pH 与氢氧化物的沉淀','333',[120,121,125],['沉淀溶解平衡','溶度积','氢氧化镁','氢氧化铜','浓度商','离子积','pH'],{
 start:{copper:0,ph:10,amt:1},
 controls:[
  option('copper','观察的难溶物',['Mg(OH)₂','Cu(OH)₂']),
  option('amt','金属总浓度 / (mol·L⁻¹)',['0.001','0.010','0.100']),
  slider('ph','恒定的 pH',4,12,.05,x=>x.toFixed(2))
 ],
 help:[
  '采用教材表 3-3-1 中 18—25 ℃ 的溶度积数据，在 25 ℃ 取水的离子积为 1.0×10⁻¹⁴ mol²·L⁻²。令 M 表示 Mg 或 Cu，Kₛₚ＝c(M²⁺)c²(OH⁻)。',
  '每次取同样的体系体积，外界维持所选 pH 不变。只考虑游离的金属离子与氢氧化物沉淀，忽略络合、活度和其他固相。总浓度是含沉淀在内的金属总物质的量除以水溶液体积。',
  '假设金属全部溶解，计算 Q₀。若 Q₀ 超过 Kₛₚ，平衡时 c(M²⁺) 降为 Kₛₚ/c²(OH⁻)，多余部分形成沉淀。反之全部金属保持溶解。图中沉淀高度按金属的析出百分数示意，不代表沉淀实际体积。溶液蓝色深浅仅示意 Cu²⁺ 浓度变化。'
 ],
 scene({copper,ph,amt}){
  const m=copper?'Cu':'Mg',C=[.001,.01,.1][amt],K=copper?2.2e-20:5.6e-12
  const critical=14+.5*Math.log10(K/C),ratio=10**(2*(ph-critical)),init=C*10**(2*(ph-14))
  const fraction=x=>Math.max(0,1-10**(2*(critical-x))),solid=fraction(ph),dissolved=Math.min(C,K*10**(2*(14-ph)))
  const color=copper?BLUE:TEAL
  const X=x=>325+(x-4)*50,Y=f=>249-f*187
  const proportion=solid>.99995?'＞99.99%':(solid*100).toFixed(2)+'%'
  return{
   eq:`${m}(OH)₂(s) ⇌ ${m}²⁺(aq) ＋ 2OH⁻(aq)`,
   sub:`Kₛₚ ＝ ${sci(K)} mol³·L⁻³　·　25 ℃，保持 pH 不变，忽略络合`,
   image:word(123,34,'平衡后',INK,20)+bath(32,96,185,154,copper?'#edf8fb':grad('water'))
    +(copper?rect(35,97,179,150,'#248ed4',3,'none',0,`opacity="${Math.min(.7,Math.sqrt(dissolved)*3.2)}"`):'')
    +rect(36,249-81*solid,177,81*solid,copper?'#348bd4':'#fff',4,copper?'#2d76ab':'#a8c6cf',solid?1:0)
    +word(124,135,m+'²⁺',INK,22)+word(124,282,solid?m+'(OH)₂ 沉淀':'无固相',color,19)
    +word(325,34,'析出百分数 / %',GREY,18,'start')+word(725,34,'临界 pH ≈ '+critical.toFixed(3),INK,18,'end')
    +list(5,i=>line(325,Y(i/4),725,Y(i/4),GRID,1.3)+word(314,Y(i/4)+6,25*i,GREY,17,'end'))
    +list(5,i=>word(X(4+i*2),277,4+i*2,GREY,18))+word(532,307,'pH',GREY,18)
    +line(X(critical),55,X(critical),249,AMBER,2,dash)
    +path(curve(u=>[X(4+u*8),Y(fraction(4+u*8))],280),color,3.5)
    +line(X(ph),Y(solid),X(ph),249,INK,1.5,dash)+dot(X(ph),Y(solid),color),
   metrics:[['析出百分数',proportion],[`平衡 c(${m}²⁺) / (mol·L⁻¹)`,sci(dissolved,3)],['全溶时 Q₀ / Kₛₚ',sci(ratio,3)]],
   title:'全溶时 Q₀ '+(init>K?'＞':init<K?'＜':'＝')+' Kₛₚ',
   note:init>K?'假设金属全溶会使离子积超过溶度积，故有沉淀析出，直到 Q＝Kₛₚ。向左调低 pH，观察沉淀逐渐溶解。':'即使金属全溶，离子积也没有超过溶度积。调高 pH，OH⁻ 浓度增大，在临界点右侧就会出现沉淀。'
  }
 }
})

register('hardness','暂时硬水的形成与软化','334',[137,125],['离子反应','暂时硬水','碳酸氢盐','碳酸钙','水垢','二氧化碳'],{
 start:{heat:0},
 controls:[option('heat','改变环境',['水中有 CO₂','受热软化'])],
 time:timeline('粒子去向',9,3),
 help:[
  '按第 137 页的钙盐反应示意两种条件下的粒子去向。每一列代表同样物质的量的钙，在固体与溶液之间转化。每转化 1 份 CaCO₃，同时有 1 份 CO₂、1 份 H₂O 参与，溶液中对应 1 份 Ca²⁺ 和 2 份 HCO₃⁻。',
  '水分子省略，CO₂ 气泡只用于指示输入或逸出。晶块代表固体份额。画面按理想计量展示选取的三份物料，省略残留平衡、实际溶解度和其他离子。',
  '含钙、镁的水可有不同硬度来源。图中只说明碳酸氢钙对应的暂时硬度，不能据此断言加热能除去所有硬度。镁盐进一步转化的说明见第 125 页。'
 ],
 scene({heat},t){
  const f=heat?1-t:t
  let material='',count=0
  const ion=(x,y,label,c,bg)=>pill(x,y,91,39,label,c,bg,19)
  for(let i=0;i<3;i++){
   const j=heat?2-i:i,x=142+238*j
   const a=clamp(3*f-j,0,1)
   if(a<.5){
    const y=36+123*ease(a*2)
    material+=rect(x-64,220,128,49,'white',8,'#91afbb',2)
     +word(x,251,'CaCO₃(s)',INK,20)
     +circle(x,y,30,'#ffffffd9','#91bace',2)+word(x,y+6,'CO₂',GREY,19)
   }else{
    count++
    const m=ease(2*a-1)
    material+=ion(x,132-19*m,'Ca²⁺',BLUE,'#e5edff')
     +ion(x-53,213-16*m,'HCO₃⁻',TEAL,'#e0f6ee')
     +ion(x+53,213-16*m,'HCO₃⁻',TEAL,'#e0f6ee')
   }
  }
  return{
   eq:heat?'Ca²⁺ ＋ 2HCO₃⁻ → CaCO₃↓ ＋ CO₂↑ ＋ H₂O':'CaCO₃ ＋ CO₂ ＋ H₂O → Ca²⁺ ＋ 2HCO₃⁻',
   sub:'每列追踪一份钙　·　省略水分子　·　只展示钙盐引起的暂时硬度',
   image:bath(25,78,710,194)+material+word(380,307,heat?'受热后 CO₂ 逸出，固体增加':'水吸收 CO₂，碳酸钙逐渐溶解',heat?AMBER:TEAL,19),
   metrics:[['水中 Ca²⁺',count+' 份'],['水中 HCO₃⁻',count*2+' 份'],['固体 CaCO₃',(3-count)+' 份']],
   phase:heat?'析出 '+(3-count)+' 份':'溶解 '+count+' 份',
   title:heat?'水垢的钙来自哪里？':'水中的钙离子从何而来？',
   note:heat?'受热时 HCO₃⁻ 发生转化，Ca²⁺ 进入碳酸钙固体。水中的 Ca²⁺ 减少，暂时硬度降低。硫酸盐等造成的硬度仍可能存在。':'一份 CaCO₃ 与一份 CO₂、一份水反应，生成一份 Ca²⁺ 和两份 HCO₃⁻。正电荷与负电荷等量增加，水仍保持电中性。'
  }
 }
})

register('soda','索尔维法与侯氏制碱法','33P',[145,141,142,143,144],['纯碱','索尔维制碱法','侯氏制碱法','冷析','盐析','氯化铵','母液循环'],{
 start:{hou:1,focus:2},flow:true,
 controls:[
  option('hou','制碱路线',['索尔维法','侯氏制碱法']),
  option('focus','追踪流程',['碳酸化','煅烧','母液'])
 ],
 help:[
  '流程据第 142 页图 3-5-4、第 143 页图 3-5-7 简化，省略部分原料净化和母液处理细节。两种路线都需要额外补充 CO₂，图中仅画循环部分。绿色表示当前追踪的主要物料，灰线表示其他流向。箭头密度和速度不表示流量。',
  '第 141 页表中 20 ℃ 时，NaHCO₃ 在 100 g 水中的溶解度为 9.6 g。氨盐水吸收 CO₂ 使 HCO₃⁻ 逐渐增多，达到一定浓度后与 Na⁺ 形成固体，过滤、煅烧后得到纯碱。',
  '索尔维法用石灰乳处理母液回收氨气。侯氏制碱法利用氯化铵溶解度随温度变化较大的特点冷析，再借助补加食盐使更多 NH₄Cl 析出。第 143、145 页中的食盐利用率用于教材案例比较，并非所有工厂的实时数据。'
 ],
 scene({hou,focus:k}){
  const channel=(d,i)=>arrow(d,k===i?TEAL:GREY,k===i,k===i?4.5:2.7)
  const block=(x,y,w,label,i)=>pill(x,y,w,48,label,k===i?TEAL:INK,k===i?'#d8f4eb':'#e9f0f5',19)
  const eq=[
   'Na⁺ ＋ HCO₃⁻ → NaHCO₃↓',
   '2NaHCO₃ → Na₂CO₃ ＋ CO₂↑ ＋ H₂O',
   hou?'NH₄⁺ ＋ Cl⁻ → NH₄Cl(s)':'NH₄⁺ ＋ OH⁻ → NH₃↑ ＋ H₂O'
  ]
  const title=['为什么先得到碳酸氢钠？','哪一股气体能循环？',hou?'食盐怎样帮助分离氯化铵？':'灰蒸回收了哪种物质？']
  const notes=[
   '氨盐水吸收 CO₂，随着 HCO₃⁻ 浓度升高，溶解度较小的 NaHCO₃ 先析出。过滤将它与含 NH₄⁺、Cl⁻ 等离子的母液分开。',
   '煅烧滤得的碳酸氢钠，生成的碳酸钠就是纯碱。每生成 1 mol 纯碱可释放 1 mol CO₂，把它送回碳酸化环节。',
   hou?'降温冷析后补加 NaCl。Cl⁻ 浓度增大有助于更多 NH₄Cl 析出，补充的 Na⁺ 随母液返回生产流程，减少了食盐损失。':'用石灰乳处理母液，生成的 NH₃ 可返回吸氨环节。但尚未利用的 Na⁺ 随废液排出，食盐利用率受到限制。'
  ]
  return{
   eq:eq[k],sub:'绿色箭头标出所选物料的去向　·　顺着支路找回收位置',
   image:block(70,108,130,'精制盐水',0)+channel('M136 108H169',0)+block(219,108,96,'吸氨',0)
    +channel('M269 108H302',0)+block(362,108,116,'碳酸化',0)
    +channel('M422 108H455',0)+block(504,108,94,'过滤',0)
    +channel('M553 108H644',1)+word(599,94,'滤饼',GREY,17)
    +block(701,108,108,'煅烧',1)
    +word(599,135,'NaHCO₃',INK,18)
    +channel('M701 82V29H362V82',1)+pill(533,29,146,39,'回收 CO₂',k===1?TEAL:GREY,k===1?'#e0f5ed':'#f3f6f9')
    +channel('M701 134V199',1)+block(701,226,114,'Na₂CO₃',1)+word(701,277,'纯碱',INK,20)
    +channel('M504 134V199',2)+block(504,226,108,'母液',2)
    +channel('M449 226H424',2)+block(343,226,158,hou?'冷析、盐析':'灰蒸',2)
    +word(343,186,hou?'降温，再加盐':'加入石灰乳',GREY,18)
    +channel('M264 226H219V134',2)+word(199,192,hou?'母液循环':'回收 NH₃',k===2?TEAL:GREY,18,'end')
    +channel('M343 252V290H169',2)+block(88,290,158,hou?'联产 NH₄Cl':'排出废液',2)
    +word(219,66,hou?'补充 NH₃':'吸收 NH₃',GREY,17),
   metrics:[['食盐利用率',hou?'可达 98%':'72%～74%'],['滤饼','NaHCO₃'],['母液处理',hou?'分离氯化铵':'回收氨气']],
   title:title[k],note:notes[k]
  }
 }
})

// Corresponding reference combustion states in table 1-1-1, with a separate gas case.
const fuels=[
 ['石墨','C(s)',12.01,393.5,0,1],
 ['氢气','H₂(g)',2.016,285.8,1,0],
 ['一氧化碳','CO(g)',28.01,283.0,0,1],
 ['甲烷','CH₄(g)',16.042,890.3,2,1]
]
register('combustion','等质量燃料与等物质的量燃料','311',[10,11,8],['摩尔燃烧焓','燃料选择','物态','热化学方程式','甲烷','氢气'],{
 start:{unit:0,gas:0,which:3},
 controls:[
  option('unit','比较基准',['每 1 mol','每 1 g']),
  option('gas','指定生成水的物态',['液态水','水蒸气']),
  option('which','查看一种燃料',fuels.map(row=>row[0]),2)
 ],
 help:[
  '表 1-1-1 在 298 K、101 kPa 下指定 H₂O(l) 和 CO₂(g) 为完全燃烧产物。表中为负的摩尔燃烧焓，下图横向条形画的是正的放热量。按所给温度、压强及物态比较，不涉及点燃操作。',
  '教材第 10 页给出 H₂O(l) 变成 H₂O(g) 的焓变为每摩尔吸收 44.0 kJ。切换到水蒸气时，每生成 1 mol 气态水，放热量减少 44.0 kJ，此时不再使用教材的摩尔燃烧焓定义。',
  '摩尔质量按 C 12.01、H 1.008、O 16.00 计算。等热量下的 CO₂ 只计燃料完全燃烧产生的直接排放，未计原料制取、运输、储存和热损耗。'
 ],
 scene({unit,gas,which}){
  const values=fuels.map(([name,formula,M,heat,water,carbon])=>{
   const H=heat-44*water*gas
   return {name,formula,M,H,water,carbon,display:H/(unit?M:1)}
  })
  const f=values[which],best=values.reduce((a,b)=>a.display>b.display?a:b)
  const diff=44*f.water/(unit?f.M:1)
  return{
   eq:gas?'指定 H₂O(g) 为产物　·　比较放热量':'指定 H₂O(l) 为产物　·　比较放热量',
   sub:'298 K，101 kPa　·　完全燃烧　·　焓变为负，放热量取正值',
   image:word(157,26,(unit?'1 g':'1 mol')+' 燃料完全燃烧的放热量 / kJ',GREY,19,'start')
    +list(4,i=>{
     const {name,formula,display}=values[i],y=67+i*57,selected=i===which
     return (selected?rect(10,y-26,740,51,'#e8f6f0',10):'')+word(17,y+6,name,selected?TEAL:INK,19,'start')
       +word(134,y+6,formula,GREY,17)+rect(175,y-10,446,20,'#e8edf1',7)
       +rect(175,y-10,446*display/(unit?150:900),20,selected?TEAL:BLUE,7)
       +word(732,y+7,display.toFixed(unit?2:1),selected?TEAL:BLUE,21,'end')
    })
    +word(380,302,'切换水的物态，'+f.name+'的放热量相差 '+diff.toFixed(unit?2:1)+' kJ',INK,19),
   metrics:[['放热最多',best.name],['所选 ΔH / (kJ·mol⁻¹)','−'+f.H.toFixed(1)],['每放热 1 MJ 生成 CO₂',f.carbon?(44010/f.H).toFixed(1)+' g':'0 g']],
   title:'换一个比较基准会怎样？',
   note:unit?'用摩尔放热量除以摩尔质量。按相同质量比较，氢气放热最多。':'按等物质的量比较，生成液态水或水蒸气时都以甲烷放热最多。'
  }
 }
})

register('membrane','离子膜法制烧碱','313',[27,26,25],['电解食盐水','阳离子交换膜','氯碱工业','离子放电','烧碱','电解池'],{
 start:{track:0,pair:1},flow:true,
 controls:[
  option('track','追踪一种离子',['Na⁺','Cl⁻','OH⁻']),
  option('pair','突出显示',['迁移方向','电极反应'])
 ],
 help:[
  '第 26—27 页给出食盐水电解的电极反应及阳离子交换膜原理。这里突出教材模型中的主要粒子，膜对阳离子有选择透过性，忽略水的迁移、离子泄漏和副反应。',
  '外电路电子从阳极流向电源正极，从电源负极流向阴极。Na⁺ 进入阴极区后仍在水溶液中。以水作阴极反应物得到氢气和 OH⁻，与教材从水的电离解释的结果一致。',
  '产物按每转移 2 mol 电子的理想计量列出。图中只表达工业过程的原理。氯气有毒，氢气易燃，图示不用于实际操作。'
 ],
 scene({track,pair}){
  const routes=[
   arrow('M254 234H514',TEAL,true,5)+pill(282,234,75,36,'Na⁺',TEAL,'#eefbf5',20),
   arrow('M307 186H180',BLUE,true,5)+pill(264,185,64,36,'Cl⁻',BLUE,'#eef6fd',20),
   arrow('M562 186H399',AMBER,true,5)+pill(496,185,72,36,'OH⁻',AMBER,'#fff5e8',20)
    +path('M394 176l16 20M394 196l16 -20',RED,3)
  ]
  const notes=[
   'Na⁺ 通过阳离子交换膜向阴极区迁移，补偿新生成的 OH⁻ 的负电荷。在食盐水中，阴极产物是氢气，Na⁺ 仍留在溶液里。',
   'Cl⁻ 在阳极失电子形成氯气，膜阻挡 Cl⁻ 进入阴极区。每转移 2 mol 电子，阳极消耗 2 mol Cl⁻。',
   '阴极区生成的 OH⁻ 向阳极方向迁移时受膜阻挡，因而与 Na⁺ 一起在阴极区富集。'
  ]
  return{
   eq:'2NaCl ＋ 2H₂O → 2NaOH ＋ H₂↑ ＋ Cl₂↑',
   sub:'工业电解原理示意　·　只跟踪所选离子的主要去向',
   image:dcWire()+bath(37,134,686,135)
    +rect(142,85,36,151,grad('metal'),4)+rect(582,85,36,151,grad('metal'),4)
    +rect(369,104,22,165,'#c1aadd',4,'#8d72b4')
    +word(380,89,'阳离子交换膜',VIOLET,18)+word(91,115,'阳极 ＋',AMBER,19)+word(668,115,'阴极 −',TEAL,19)
    +arrow('M203 208V85',GREY,true,3.6)+word(235,80,'Cl₂',INK,20)
    +arrow('M555 208V85',GREY,true,3.6)+word(527,80,'H₂',INK,20)
    +word(104,256,'食盐水',GREY,17)+word(653,256,'烧碱溶液',GREY,17)
    +routes[track]
    +word(190,307,pair?'2Cl⁻ → Cl₂↑ ＋ 2e⁻':'Cl⁻ 在阳极放电',AMBER,19)
    +word(570,307,pair?'2H₂O ＋ 2e⁻ → H₂↑ ＋ 2OH⁻':'Na⁺ 和 OH⁻ 在阴极区富集',TEAL,19),
   metrics:[['每转移 2 mol 电子','生成 2 mol NaOH'],['阳极气体','1 mol Cl₂'],['阴极气体','1 mol H₂']],
   title:['Na⁺ 在阴极得电子吗？','为什么 Cl⁻ 留在阳极一侧？','膜阻挡了谁？'][track],note:notes[track]
  }
 }
})

register('vanadium','全钒液流电池的充放电','313',[31,30],['钒液流电池','质子交换膜','电化学储能','二次电池','氧化还原反应'],{
 start:{charge:1,amount:40},flow:true,
 controls:[
  option('charge','能量转化方向',['放电','充电']),
  slider('amount','本轮已转化的钒',10,90,10,v=>v+'%')
 ],
 help:[
  '以第 30—31 页及图 1-3-6 的全钒液流电池为例。两侧分别含 VO²⁺ 与 VO₂⁺、V³⁺ 与 V²⁺。VO²⁺ 含一个氧原子，钒为＋4 价。VO₂⁺ 含两个氧原子，钒为＋5 价。',
  '充电时，左极反应为 VO²⁺＋H₂O → VO₂⁺＋2H⁺＋e⁻，右极反应为 V³⁺＋e⁻ → V²⁺。放电时两式反向。理想质子交换膜中每转移 1 mol 电子对应有 1 mol H⁺ 穿膜。',
  '假设两侧总钒物质的量相同，充电以完全放电状态为起点，放电反之。色条表示高能状态对应的钒离子比例，颜色不代表实物。箭头仅示意电荷方向，省略泵和流量控制。'
 ],
 scene({charge,amount}){
  const soc=charge?amount:100-amount
  const wire=charge?arrow('M240 103V33H308',TEAL,true,4.5)+arrow('M452 33H520V103',TEAL,true,4.5)
    :arrow('M520 103V33H452',TEAL,true,4.5)+arrow('M308 33H240V103',TEAL,true,4.5)
  const tank=(x,y,label,ion,c)=>rect(x,y,157,130,'#f6f9fb',13,'#9bb3c7',2)
   +word(x+78,y+29,label,INK,17)+word(x+78,y+66,ion,c,21)
   +rect(x+14,y+89,129,15,'#e2e9ee',6)+rect(x+14,y+89,1.29*soc,15,c,6)
  return{
   eq:charge?'充电　VO²⁺ ＋ H₂O → VO₂⁺ ＋ 2H⁺ ＋ e⁻':'放电　VO₂⁺ ＋ 2H⁺ ＋ e⁻ → VO²⁺ ＋ H₂O',
   sub:'左侧钒在 ＋4 和 ＋5 价间转化，右侧在 ＋3 和 ＋2 价间转化',
   image:wire+pill(380,33,144,43,charge?'＋  电源  −':'用电器',INK,'#edf4f7',21)
    +word(213,49,'e⁻',TEAL,20)+word(547,49,'e⁻',TEAL,20)
    +word(290,86,charge?'阳极 ＋':'正极 ＋',AMBER,19)+word(470,86,charge?'阴极 −':'负极 −',BLUE,19)
    +path('M169 127H213M169 222H213M546 127H589M546 222H589',GREY,7)
    +tank(11,103,'左罐 · 储液',`VO₂⁺  ${soc}%`,AMBER)+tank(592,103,'右罐 · 储液',`V²⁺  ${soc}%`,BLUE)
    +rect(206,99,348,152,'#eaf4fa',13,'#7e9daf',2)
    +rect(223,99,34,143,grad('metal'),3)+rect(503,99,34,143,grad('metal'),3)
    +rect(370,100,20,150,'#ae9acb',2)+arrow(charge?'M286 172H474':'M474 172H286',VIOLET,true,5)
    +pill(380,172,65,40,'H⁺',VIOLET,'#f7f2fe',22)
    +pill(380,222,144,32,'质子交换膜',VIOLET,'#f7f2fe',18)
    +word(190,297,charge?'VO²⁺ 被氧化为 VO₂⁺':'VO₂⁺ 被还原为 VO²⁺',AMBER,20)
    +word(567,297,charge?'V³⁺ ＋ e⁻ → V²⁺':'V²⁺ → V³⁺ ＋ e⁻',BLUE,20),
   metrics:[['荷电状态估算',soc+'%'],['左罐 VO²⁺ 占比',100-soc+'%'],['右罐 V³⁺ 占比',100-soc+'%']],
   title:charge?'为什么两边的价态一升一降？':'电子与 H⁺ 去向相同吗？',
   note:charge?'电源从左侧取走电子，同时向右侧提供电子。左侧生成 H⁺，其中一部分穿膜进入右侧，补偿 V³⁺ 被还原后减少的正电荷。':'电子从负极经外电路到正极，H⁺ 在质子交换膜内从右向左移动。两罐电解液中的钒离子在各自一侧循环使用。'
  }
 }
})

const conversionRows=[['A',10,60,60],['B',12,54,65],['C',8,66,53]]
function coFraction(h,c=10){
 // K = x² / [(h−x)(c−x)], with x restricted to the attainable interval.
 let lo=0,hi=Math.min(h,c)
 for(let i=0;i<55;i++){
  const x=(lo+hi)/2
  if(x*x>2.25*(h-x)*(c-x))hi=x
  else lo=x
 }
 return (lo+hi)/2
}
register('conversion','投料与平衡转化率','322',[64,63,61],['平衡转化率','平衡常数','浓度商','二氧化碳','氢气'],{
 start:{h:12,compare:0},
 controls:[
  slider('h','初始 H₂ / (mmol·L⁻¹)',5,15,.25,v=>v.toFixed(2)),
  option('compare','左图纵坐标',['平衡转化率','平衡浓度'])
 ],
 help:[
  '采用第 63 页算例，1 200 ℃ 时 K＝2.25。固定体积，初始 CO₂ 浓度为 0.0100 mol·L⁻¹，初始产物的浓度均为零。为便于读图，所有浓度统一换为 mmol·L⁻¹，反应前后气体的计量数之和相等，K 数值不变。',
  '令 x 为反应消耗的 H₂ 浓度。由 K＝x²/[(c₀(H₂)−x)(10−x)] 求出可行范围内的实根。两种反应物的消耗浓度都是 x，平衡转化率分别用 x 除以各自起始浓度。',
  '右表列出教材表 2-2-2 的原始百分数。左图按 K 计算，末位差别来自教材对计算结果取整。图中曲线连接不同投料条件下的平衡结果，横坐标不表示时间。'
 ],
 scene({h,compare}){
  const x=coFraction(h),X=v=>58+34*(v-5),Y=r=>246-173*r
  const hu=a=>compare?(a-coFraction(a))/10:coFraction(a)/a,cu=a=>compare?(10-coFraction(a))/10:coFraction(a)/10
  const row=conversionRows.find(r=>r[1]===h)
  return{
   eq:'H₂(g) ＋ CO₂(g) ⇌ H₂O(g) ＋ CO(g)',
   sub:'1 200 ℃　·　K ＝ 2.25　·　初始 CO₂ 浓度固定为 10.00 mmol·L⁻¹',
   image:word(60,28,compare?'平衡浓度 / (mmol·L⁻¹)':'平衡转化率 / %',GREY,18,'start')
    +word(317,28,'H₂',BLUE,20)+word(379,28,'CO₂',AMBER,20)
    +list(6,i=>line(58,Y(i/5),398,Y(i/5),GRID,1.5)+word(48,Y(i/5)+6,i*(compare?2:20),GREY,16,'end'))
    +list(6,i=>word(X(5+2*i),268,5+2*i,GREY,17))
    +word(229,304,'初始 c(H₂) / (mmol·L⁻¹)',GREY,18)
    +path(curve(t=>[X(5+10*t),Y(hu(5+10*t))]),BLUE,3.4)
    +path(curve(t=>[X(5+10*t),Y(cu(5+10*t))]),AMBER,3.4)
    +line(X(h),59,X(h),246,GREY,1.8,dash)+dot(X(h),Y(hu(h)),BLUE)+dot(X(h),Y(cu(h)),AMBER)
    +line(428,23,428,309,GRID,1.5)
    +word(591,30,'教材表 2-2-2',INK,20)
    +word(523,73,'初始 H₂',GREY,17)+word(623,73,'α(H₂)',BLUE,18)+word(710,73,'α(CO₂)',AMBER,18)
    +conversionRows.map(([id,q,a,b],i)=>{
     const y=112+i*54
     return (h===q?rect(436,y-23,315,46,'#e6f5ef',9):'')+word(455,y+6,id,INK)+word(523,y+6,q.toFixed(2),INK)
       +word(623,y+6,a+'%',BLUE)+word(710,y+6,b+'%',AMBER)
    }).join('')
    +word(592,285,'初始浓度单位为 mmol·L⁻¹',GREY,17),
   metrics:[['共同消耗量 / (mmol·L⁻¹)',x.toFixed(3)],['H₂ 平衡转化率',(100*x/h).toFixed(1)+'%'],['CO₂ 平衡转化率',(10*x).toFixed(1)+'%']],
   title:row?'与教材 '+row[0]+' 行比较':'相同的消耗量，不同的转化率',
   note:'两种反应物各消耗相同的物质的量，分母却是各自的初始量。增加氢气投料，CO₂ 的平衡转化率提高，H₂ 自身的转化率下降。'
  }
 }
})

register('ozone','催化途径与活化能','323',[80,79],['催化剂','臭氧','氯自由基','活化能','反应历程','中间产物'],{
 start:{both:1},
 controls:[
  option('both','能量曲线',['只看催化途径','对照两条途径'])
 ],
 time:timeline('催化途径的反应进程',8,2),
 help:[
  '按第 80 页图 2-3-7 简化。总反应 O₃ ＋ O· → 2O₂。第一步 Cl· 与臭氧反应生成 ClO· 和 O₂，第二步 ClO· 与氧原子反应，生成 O₂ 并再生 Cl·。',
  '蓝线表示无催化剂时的路径，橙线表示有氯自由基催化的两步路径。各步活化能从相应起始状态向上量取。两条路径的始态与终态相同，能量差不变。',
  '各曲线为定性示意。圆点位置代表反应进程，不表示时间或真实的势能数值。催化剂改变达到平衡的速率，不改变平衡常数。'
 ],
 scene({both},t){
  const position=[0,.23,.5,.72,1],levels=[162,104,185,138,256]
  function y(u){
   const i=position.findIndex((x,j)=>j>0&&x>=u)
   return blend(levels[i-1],levels[i],ease((u-position[i-1])/(position[i]-position[i-1])))
  }
  const X=u=>76+632*u
  const phase=t<.01?'起点':t<.46?'第一步':t<.54?'中间态':t<1?'第二步':'终点'
  const barrier=(u,base,c,name)=>arrow(`M${X(u)} ${base}V${y(u)}`,c,false,2.4)+word(X(u)+12,(y(u)+base)/2+6,name,c,18,'start')
  const reaction=t<.46?'O₃ ＋ Cl· → O₂ ＋ ClO·':t<.54?'O₂、ClO·、O·':t<1?'ClO· ＋ O· → Cl· ＋ O₂':'2O₂ ＋ Cl·'
  return{
   eq:'总反应　O₃ ＋ O· → 2O₂',
   sub:phase+'　·　'+reaction,
   image:arrow('M53 286V33',GREY,false,2)+arrow('M53 286H737',GREY,false,2)
    +word(7,27,'能量',INK,18,'start')+word(732,313,'反应进程',INK,18,'end')
    +line(75,162,431,162,GREY,1.5,dash)+line(X(.5),185,X(.72),185,GREY,1.5,dash)
    +(both?path(curve(u=>[X(u),u<.5?blend(162,37,ease(u*2)):blend(37,256,ease(u*2-1))]),BLUE,3.4)
      +arrow(`M${X(.5)} 162V37`,BLUE,false,2.4)+word(X(.5)+10,91,'Eₐ',BLUE,18,'start')
      +line(532,25,569,25,BLUE,4)+word(581,31,'无催化剂',BLUE,18,'start'):'')
    +line(532,56,569,56,AMBER,4)+word(581,62,'Cl· 催化',AMBER,18,'start')
    +path(curve(u=>[X(u),y(u)],200),AMBER,3.8)
    +barrier(.23,162,AMBER,'Eₐ₁')+barrier(.72,185,AMBER,'Eₐ₂')
    +word(129,195,'O₃ ＋ O·',INK,19)+word(690,236,'2O₂',INK,19)
    +word(392,217,'形成 ClO·',AMBER,18)
    +dot(X(t),y(t),AMBER),
   metrics:[['催化剂','Cl·'],['中间产物','ClO·'],['同温平衡常数','保持不变']],
   phase,title:t<.46?'两座峰表示什么？':t<.54?'哪种粒子先形成再消耗？':'如何找出催化剂？',
   note:t<.46?'催化途径分为两步。从每一步的起始能量分别量到峰顶，两个能垒都低于无催化剂时的能垒。':t<.54?'第一步产生的 ClO· 出现在低谷附近，它会参与第二步。低谷对应中间产物，峰顶对应过渡态。':'两步反应相加，Cl· 先参与反应，后重新生成。ClO· 则先生成再消耗，两者都从总反应式中消去。'
  }
 }
})

register('conduct','溶液导电与电离程度','331',[101,102,103],['强电解质','弱电解质','电离平衡','导电实验','醋酸','氨水'],{
 start:{strong:0,weak:0,reveal:1},
 controls:[
  option('strong','左侧溶液',['盐酸','氯化钠溶液']),
  option('weak','右侧溶液',['醋酸溶液','氨水']),
  option('reveal','粒子解释',['先观察','展开解释'])
 ],
 help:[
  '依照第 101 页图 3-1-1 选取四种溶液，均为 0.5 mol·L⁻¹，装置与外部条件相同。灯泡仅定性区分较亮和较暗，不比较两种强电解质之间或两种弱电解质之间的亮度。',
  '在教材模型中，稀盐酸中的 HCl 及溶液中的 NaCl 完全电离，CH₃COOH 和 NH₃·H₂O 只部分电离。图内符号表示主要溶质种类和少量离子，未按粒子比例绘制。',
  '溶液导电性还取决于离子电荷、浓度、迁移速率等。浓度不同的两杯溶液不能单靠灯泡亮度判断电解质强弱。'
 ],
 scene({strong,weak,reveal}){
  const left=strong?'氯化钠溶液':'盐酸',right=weak?'氨水':'醋酸溶液'
  const pairs=[[strong?'Na⁺':'H⁺','Cl⁻'],weak?['NH₄⁺','OH⁻']:['H⁺','CH₃COO⁻']]
  function lamp(offset,i){
   const [positive,negative]=pairs[i],molecule=weak?'NH₃·H₂O':'CH₃COOH'
   const particles=i?word(183,180,molecule,INK,19)+word(183,213,molecule,INK,19)
    +word(121,254,positive,BLUE,17)+word(220,254,negative,AMBER,17)
    :list(3,j=>word(136,180+38*j,positive,BLUE,20)+word(235,180+38*j,negative,AMBER,20))
   return `<g transform="translate(${offset} 0)">`+bath(24,135,313,140)
    +path('M67 160V51H146M214 51H291V160',GREY,4)
    +rect(55,108,24,115,grad('metal'),3)+rect(279,108,24,115,grad('metal'),3)
    +rect(83,34,52,31,INK,7)+word(109,56,'电源','white',15)
    +circle(180,51,48,i?'#fff9ec':'#fff0bb')+circle(180,51,33,i?'#fff7d8':'#ffe071',i?'#bea86b':'#de9e2f',2.2)
    +path('M151 51H163L171 42L180 60L189 42L197 51H209',i?'#8d795c':'#a55e11',3)
    +word(179,125,i?right:left,INK,19)
    +(reveal?particles:word(179,201,'主要粒子？',GREY,19))
    +word(179,307,i?'灯泡较暗':'灯泡较亮',i?GREY:AMBER,20)+'</g>'
  }
  return{
   eq:reveal?(strong?'NaCl → Na⁺ ＋ Cl⁻':'HCl → H⁺ ＋ Cl⁻')+'　　'+(weak?'NH₃·H₂O ⇌ NH₄⁺ ＋ OH⁻':'CH₃COOH ⇌ H⁺ ＋ CH₃COO⁻'):'等体积、等浓度，为什么亮度不同？',
   sub:'两杯溶液均为 0.5 mol·L⁻¹　·　粒子种类与亮度均为示意',
   image:lamp(10,0)+line(380,20,380,302,GRID,1.5)+lamp(390,1),
   metrics:[[left,reveal?'完全电离':'待解释'],[right,reveal?'部分电离':'待解释']],
   title:'浓度相同，离子浓度相同吗？',
   note:reveal?'左杯的溶质在水中完全电离，右杯的溶质只部分电离。能自由移动的离子浓度差异很大，在相同装置下亮度就会不同。':'左右各选一杯溶液，先观察两侧灯泡。结合溶质在水中的主要存在形态作出解释，再展开粒子图。'
  }
 }
})

const bufferCurves=new Map()
function pHAfter(total,v){
 // v is the net amount of strong base in mmol in a fixed one-litre reference volume.
 return acidState(2*total/1000,0,(total+Math.max(0,v))/1000,Math.max(0,-v)/1000).ph
}
register('buffer','缓冲溶液抵抗 pH 变化','332',[117,107,110],['缓冲溶液','醋酸','醋酸钠','电离平衡','酸碱性','pH'],{
 start:{load:0,v:1},
 controls:[
  option('load','醋酸、醋酸钠的起始量',['各 10 mmol','各 3 mmol']),
  slider('v','外加酸或碱',-15,15,.1,v=>v===0?'未加':(v>0?'OH⁻ ':'H⁺ ')+Math.abs(v).toFixed(1)+' mmol')
 ],
 help:[
  '第 117 页列出多种缓冲体系。这里用醋酸与醋酸钠的混合溶液说明原理，水作为对照。缓冲液和水各 1 L，初始浓度和增量为教学模型设定，不代表血液成分。',
  '外加 H⁺ 或 OH⁻ 分别按 HCl 或 NaOH 完全电离计，体积近似不变。25 ℃ 取 Kₐ＝1.7×10⁻⁵ mol·L⁻¹，水的离子积取 1.0×10⁻¹⁴ mol²·L⁻²，忽略活度效应。',
  '在每个加入量下，联立电离平衡、醋酸及醋酸根的总量守恒和电荷守恒，分别求出混合液与水的 pH。缓冲能力有限，图形用于说明少量酸碱和超过缓冲容量时的差别。'
 ],
 scene({load,v}){
  const total=load?3:10,mix=pHAfter(total,v),water=pHAfter(0,v)
  const X=x=>388+22*x,Y=y=>253-15.6*y
  const trace=(n,color)=>{
   if(bufferCurves.has(n))return bufferCurves.get(n)
   const pts=[]
   for(let i=-330;i<=330;i++){
    const x=15*(i/330)**3
    pts.push([X(x),Y(pHAfter(n,x))])
   }
   const linePath=path('M'+pts.map(p=>p.join(',')).join('L'),color,3.4)
   bufferCurves.set(n,linePath)
   return linePath
  }
  const type=v===0?'起始状态':v<0?'外加酸':'外加碱'
  return{
   eq:v<0?'CH₃COO⁻ ＋ H⁺ → CH₃COOH':v===0?'CH₃COOH ⇌ CH₃COO⁻ ＋ H⁺':'CH₃COOH ＋ OH⁻ → CH₃COO⁻ ＋ H₂O',
   sub:'25 ℃　·　两种溶液分别从 1 L 开始　·　负值表示加酸，正值表示加碱',
   image:word(26,27,'pH',INK,18)+line(156,19,192,19,TEAL,4)+word(205,25,'醋酸与醋酸钠混合液',TEAL,18,'start')
    +line(485,19,521,19,BLUE,4)+word(532,25,'水作对照',BLUE,18,'start')
    +list(7,i=>line(58,Y(1+2*i),718,Y(1+2*i),GRID,1.2)+word(45,Y(1+2*i)+5,1+2*i,GREY,17,'end'))
    +list(7,i=>word(X(-15+5*i),271,String(-15+5*i).replace('-','−'),GREY,17))
    +line(388,52,388,246,GREY,1,dash)+line(58,246,718,246,GREY,1.5)
    +trace(0,BLUE)+trace(total,TEAL)
    +line(X(v),51,X(v),247,AMBER,2.3,dash)+dot(X(v),Y(water),BLUE)+dot(X(v),Y(mix),TEAL)
    +word(177,305,'← 加酸 / mmol',GREY,18)+word(598,305,'加碱 / mmol →',GREY,18),
   metrics:[['混合液 pH',mix.toFixed(2)],['混合液 ΔpH',signed(mix-pHAfter(total,0),2)],['对照组 pH',water.toFixed(2)]],
   title:type+'时比较两条曲线',
   note:Math.abs(v)>=total?'外加量已达到或超过对应缓冲组分的起始量，混合液抵抗 pH 变化的能力显著减弱。切换起始量，比较平缓区间。':'少量酸主要与醋酸根作用，少量碱主要与醋酸作用。在零点附近移动滑条，比较相同外加量引起的 pH 变化。'
  }
 }
})

register('sulfide','白色沉淀向黑色沉淀转化','333',[124,123,120],['沉淀的转化','硫化锌','硫化铜','溶度积','沉淀溶解平衡'],{
 start:{n:2},
 controls:[
  option('n','可参与反应的 Cu²⁺',['1 份','2 份','3 份','4 份'],2)
 ],
 time:timeline('转化进程',8,s=>s.n+1),
 help:[
  '对应第 123—124 页 ZnS 向 CuS 的转化。模型设有 4 份 ZnS，每份计量相同。简图以色块代表相应固体的物质的量，不表示彼此分离的分子或真实沉淀颗粒。',
  'ZnS 溶解使水相中存在微量 S²⁻。当 Cu²⁺ 与 S²⁻ 析出 CuS 时，c(S²⁻) 降低，促进 ZnS 继续溶解。每转化 1 份 ZnS，消耗 1 份 Cu²⁺，并释放 1 份 Zn²⁺。',
  '在只考虑两种沉淀平衡的近似模型中，转化反应平衡常数为两者溶度积之比，约 1.2×10¹²。图中忽略微量残留、络合与副反应，按计量近似显示，不代表实测浓度或实验操作步骤。'
 ],
 scene({n},t){
  const available=n+1,reacted=Math.min(available,Math.floor(available*t+.40+1e-8))
  let particles=''
  for(let i=0;i<4;i++){
   const x=118+i*175,converted=i<reacted
   particles+=rect(x-63,222,126,52,converted?'#263542':'#fff',7,'#788c9b',1.5)
    +word(x,254,converted?'CuS':'ZnS',converted?'white':INK,22)
   if(i<available){
    const f=available*t-i,y=converted?blend(194,137,ease((f-.60)/.40)):blend(143,194,ease(f/.60))
    particles+=(y<167?arrow(converted?`M${x} 213V${y+30}`:`M${x} ${y+30}V214`,converted?GREY:BLUE,false,3.1):'')
      +pill(x,y,105,48,converted?'Zn²⁺':'Cu²⁺',converted?GREY:BLUE,converted?'#f5fafc':'#c5defe',22)
   }
  }
  return{
   eq:'ZnS(s) ＋ Cu²⁺(aq) → CuS(s) ＋ Zn²⁺(aq)',
   sub:'每个色块代表 1 份固体　·　投料按物质的量比较，省略旁观离子',
   image:word(191,30,'ZnS　Kₛₚ ＝ 1.6×10⁻²⁴',INK,19)+word(574,30,'CuS　Kₛₚ ＝ 1.3×10⁻³⁶',INK,19)
    +bath(27,83,706,195,'#eef8fe')+rect(30,85,700,186,BLUE,2,'none',0,`opacity="${.06*(available-reacted)}"`)
    +particles+word(380,308,'溶度积单位均为 mol²·L⁻²　·　两种固体的阴阳离子个数比均为 1∶1',GREY,17),
   metrics:[['黑色 CuS',reacted+' 份'],['白色 ZnS',4-reacted+' 份'],['溶液 Cu²⁺',available-reacted+' 份']],
   phase:reacted===available?'转化完成':'已转化 '+reacted+' 份',
   title:'共同离子 S²⁻ 起什么作用？',
   note:reacted<available?'溶液中少量 S²⁻ 与 Cu²⁺ 形成更难溶的 CuS，促使 ZnS 继续溶解。观察转化时水中哪种离子的份数增加。':available<4?'按计量近似，Cu²⁺ 先用完，仍有白色 ZnS 未转化。增大 Cu²⁺ 的份数，再比较两种沉淀的量。':'按投料近似，四份 ZnS 都转变为 CuS，水中相应多出四份 Zn²⁺。实际平衡浓度不会严格降到零。'
  }
 }
})

register('seawater','海水中的二氧化碳从哪来','334',[136,130,127],['离子反应','阳离子交换膜','碳酸氢根','海水','电极反应','氧化还原反应'],{
 start:{zone:1},flow:true,
 controls:[
  option('zone','追踪一个区域',['a 室','b 室','c 室'])
 ],
 help:[
  '据第 136 页图 3-4-9 改绘。a 室阳极发生水的氧化反应，产生 H⁺ 和 O₂。H⁺ 穿过第一道阳离子交换膜进入 b 室，使 HCO₃⁻ 转化为 CO₂ 和水。',
  '图中以 Na⁺ 代表由海水迁往阴极室的阳离子。c 室水在阴极被还原，生成 H₂ 和 OH⁻。膜选择的是离子的电荷类型，不能由此断言阳离子中只有某一种必能通过。',
  '未计气体溶解、海水其他离子和副反应，图中箭头表示教材理想模型的主要物质去向。分离出的二氧化碳仍需继续处理或利用。实际排放合规性不能仅按 pH 判断。'
 ],
 scene({zone:z}){
  const colors=[AMBER,TEAL,BLUE],titles=['a 室 · 阳极','b 室 · 海水','c 室 · 阴极']
  const half=['2H₂O → O₂↑ ＋ 4H⁺ ＋ 4e⁻','HCO₃⁻ ＋ H⁺ → CO₂↑ ＋ H₂O','2H₂O ＋ 2e⁻ → H₂↑ ＋ 2OH⁻']
  const notes=['水在阳极失去电子，产生氧气和 H⁺。H⁺ 沿图中箭头进入中间的海水室，为释放 CO₂ 提供条件。','海水中的 HCO₃⁻ 与 H⁺ 结合生成 CO₂ 和水，碳的化合价保持＋4。这一过程不发生氧化还原。','水在阴极得到电子，形成 H₂ 和 OH⁻。产生的碱可用于调节中间室排出海水的酸碱性。']
  return{
   eq:half[z],sub:'两道紫色隔膜均是阳离子交换膜　·　以 Na⁺ 代表迁往 c 室的阳离子',
   image:dcWire()+bath(30,143,700,116)
    +rect(32+z*232,145,230,110,colors[z],3,'none',0,'opacity=".085"')
    +rect(144,83,32,127,grad('metal'),3)+rect(584,83,32,127,grad('metal'),3)
    +rect(255,122,17,137,'#b7a1d0',3)+rect(487,122,17,137,'#b7a1d0',3)
    +list(3,i=>word(147+232*i,302,titles[i],i===z?colors[i]:GREY,21))
    +arrow('M187 201H326',AMBER,true,4)+pill(259,201,66,36,'H⁺',AMBER,'#fff0df')
    +arrow('M428 201H574',BLUE,true,4)+pill(496,201,78,36,'Na⁺',BLUE,'#e3efff')
    +word(379,208,'HCO₃⁻',INK,20)+word(672,208,'OH⁻',BLUE,20)
    +arrow('M90 174V88',AMBER,true,3.5)+word(90,76,'O₂',AMBER,21)
    +arrow('M380 172V97',TEAL,true,3.5)+word(380,85,'CO₂',TEAL,22)
    +arrow('M670 174V88',BLUE,true,3.5)+word(670,76,'H₂',BLUE,21),
   metrics:[['当前区域',titles[z]],['反应类型',['氧化反应','非氧化还原','还原反应'][z]],['生成的气体',['氧气','二氧化碳','氢气'][z]]],
   title:['H⁺ 从哪里来？','碳的化合价有变化吗？','哪一侧可以提供碱？'][z],note:notes[z]
  }
 }
})

// Concentrations in this calculation are in mmol L⁻¹. Convert Ksp accordingly.
function commonIon(ion,added){
 const K=7.1,baseline=Math.cbrt(K/4)
 const lead=ion?added:0,iodide=ion?0:added
 let lo=0,hi=baseline
 for(let i=0;i<56;i++){
  const s=(lo+hi)/2
  if((s+lead)*(2*s+iodide)**2>K)hi=s
  else lo=s
 }
 return {K,baseline,lead,iodide,solid:added?baseline-(lo+hi)/2:0}
}
register('common','共离子怎样改变饱和溶液','333',[120,119,121,147],['溶度积','沉淀溶解平衡','浓度商','同离子效应','共离子','碘化铅','难溶电解质'],{
 start:{ion:0,added:3},
 controls:[
  option('ion','增大一种离子的浓度',['I⁻','Pb²⁺']),
  slider('added','浓度增量',0,8,.5,v=>v.toFixed(1)+' mmol·L⁻¹')
 ],
 time:timeline('比较原平衡、扰动和新平衡',9,2),
 help:[
  '第 119—120 页用碘化铅说明难溶电解质仍能溶解。这里比较额外的 I⁻ 或 Pb²⁺ 带来的变化，第二种情形为拓展。模型只用于推理。铅盐有毒，不作实际演示。',
  '假定恒温、恒容，省略旁观离子，不考虑络合、水解及活度效应。以 mmol·L⁻¹ 为浓度单位，教材给出的 Kₛₚ 换算为 7.1 (mmol·L⁻¹)³。纯水中饱和时 c(Pb²⁺)＝s₀，c(I⁻)＝2s₀，故 4s₀³＝7.1。',
  '第一段先按尚未析出新沉淀的假想状态计算浓度商。第二段按 1∶2 同时扣去两种离子，直至浓度商重新等于溶度积。新平衡满足 (s₀＋Δc(Pb²⁺)−x)·(2s₀＋Δc(I⁻)−2x)²＝7.1，x 为每升新增沉淀的毫摩尔数。',
  '时间轴只表示计算步骤。图中黄色层表示新增沉淀，厚度按其相对数量示意。第 147 页第 6 题可用于迁移，注意碳酸钙中阳离子与阴离子的计量比为 1∶1。'
 ],
 scene({ion,added},t){
  const {K,baseline,lead,iodide,solid}=commonIon(ion,added)
  const add=ease(2*t),progress=ease(2*t-1),x=solid*progress
  const pb=baseline+lead*add-x,id=2*baseline+iodide*add-2*x
  const ratio=pb*id**2/K,shifted=added&&t>0&&t<1
  const label=!added?'无扰动':!t?'原平衡':t<.5?'形式浓度':t===.5?'比较 Q':t<1?'析出中':'新平衡'
  const chart=(v,b,y,c,label)=>word(338,y+6,label,c,20,'start')
    +rect(418,y-11,260,22,'#e6eef3',6)+rect(418,y-11,v*24,22,c,6)
    +line(418+b*24,y-23,418+b*24,y+23,INK,2.5,dash)
    +word(748,y+6,v.toFixed(3),c,18,'end')
  const height=64*x/baseline
  return{
   eq:'PbI₂(s) ⇌ Pb²⁺(aq) ＋ 2I⁻(aq)',
   sub:'恒温恒容　·　Kₛₚ ＝ 7.1×10⁻⁹ mol³·L⁻³　·　只演示计算过程',
   image:word(165,30,'饱和溶液受扰动',INK,20)
    +bath(34,97,259,158)+rect(37,252-height,253,height,'#f5ce4c',3)
    +word(164,140,'Pb²⁺  ＋  2I⁻',INK,22)+word(164,174,shifted?'↓':'⇅',shifted?AMBER:GREY,23)+word(164,208,'PbI₂(s)',INK,20)
    +word(164,296,x>0?'黄色层为新增 PbI₂':'尚无新增沉淀',x>0?AMBER:GREY,18)
    +word(338,30,'离子浓度 / (mmol·L⁻¹)',INK,19,'start')
    +line(610,12,610,36,INK,2.5,dash)+word(627,30,'原平衡值',GREY,17,'start')
    +chart(pb,baseline,91,BLUE,'Pb²⁺')+chart(id,2*baseline,157,TEAL,'I⁻')
    +word(542,221,'Q ＝ c(Pb²⁺) c²(I⁻)',INK,21)
    +pill(542,273,370,52,shifted?'Q ＞ Kₛₚ　有析出趋势':'Q ＝ Kₛₚ　沉淀溶解平衡',shifted?AMBER:TEAL,shifted?'#fff2dc':'#e6f7f1',20),
   metrics:[['Q / Kₛₚ',shifted&&ratio<1.005?'略大于 1':ratio.toFixed(2)],['新增沉淀 / (mmol·L⁻¹)',x.toFixed(3)],['恒温下 Kₛₚ','保持不变']],
   phase:label,
   title:!added?'两种离子以什么比例存在？':!t?'先预判哪种离子将变少':t<=.5?'浓度商怎样变化？':t<1?'析出时离子以什么比例减少？':'两条柱形都回到虚线了吗？',
   note:!added?'碘化铅在纯水中溶解时，每产生 1 份 Pb²⁺ 就产生 2 份 I⁻。引入共同离子后，这一浓度比可以改变。':!t?'点击下一步，先按尚未析出沉淀计算浓度商。两条虚线标明原饱和溶液中的离子浓度。':t<=.5?`额外的 ${ion?'Pb²⁺':'I⁻'} 使 Q 超过 Kₛₚ。I⁻ 的浓度在表达式中要平方。再点击下一步观察平衡回移。`:t<1?'每形成 1 mmol PbI₂，水中就减少 1 mmol Pb²⁺ 和 2 mmol I⁻。比较两条色柱的缩短量。':`新平衡中 ${ion?'I⁻':'Pb²⁺'} 浓度低于原值，${ion?'Pb²⁺':'I⁻'} 浓度高于原值。Q 回到 Kₛₚ，两种离子浓度都发生了改变。`
  }
 }
})

register('protection','钢管怎样得到阴极保护','314',[37,35,36],['阴极电保护法','牺牲阳极保护法','外加电流阴极保护法','吸氧腐蚀','金属的腐蚀与防护','电化学腐蚀'],{
 start:{dc:1,closed:1},flow:s=>!!s.closed,
 controls:[
  option('dc','保护方式',['牺牲阳极','外加电流']),
  option('closed','外电路',['断开','接通'])
 ],
 help:[
  '按第 37 页图 1-4-4 和图 1-4-5 的思路改绘。两块金属接触同一中性含氧电解质，电解质内部靠离子导电，图上的 e⁻ 箭头只表示外电路中的电子流向。',
  '锌比铁活泼，可在原电池中充当负极而被氧化。外加电流保护则以废铁作辅助阳极，电源负极向受保护的管道供应电子。两例中的钢管均作阴极，表面以氧的还原为主。',
  '图中假设供电或锌块足以使管道受到有效保护，未模拟腐蚀速率、材料消耗、极化或析氢。断开连接后，管壁仍可能形成局部微电池。教材另述特定条件下使阳极钝化的原理，与这里的阴极保护条件不同。'
 ],
 scene({dc,closed}){
  const block=dc?'废铁':'锌块',metal=dc?'Fe':'Zn',c=closed?TEAL:GREY
  const wire=closed?dc?arrow('M150 135V39H306',TEAL,true,5)+arrow('M454 39H577V157',TEAL,true,5)
    :arrow('M150 135V39H316',TEAL,true,5)+arrow('M314 39H577V157',TEAL,true,5)
    :path(`M150 135V39${dc?'H320M452 39':''}H497L554 10M577 39V157`,GREY,4)
     +circle(497,39,5,'#fff',GREY,2)+circle(577,39,5,'#fff',GREY,2)
  const rust=closed?'':list(17,i=>circle(473+(i*17)%51,216+7*Math.sin(i*7.2),4+i%4,i%2?'#a65e36':'#d28950'))
  const flow=closed?arrow(`M182 185H246`,AMBER,true,3.6)+word(282,192,metal+'²⁺',AMBER,21)
    +arrow('M463 180H399',BLUE,true,3.6)+word(354,187,'OH⁻',BLUE,20)
    +arrow('M642 122V158',BLUE,true,3)+word(676,136,'O₂',BLUE,20)
    :word(299,181,'局部微电池仍可能工作',GREY,18)+arrow('M510 224H396',AMBER,false,3)+word(359,231,'Fe²⁺',AMBER,20)
  return{
   eq:closed?'阴极　O₂ ＋ 2H₂O ＋ 4e⁻ → 4OH⁻':'局部阳极可能发生　Fe → Fe²⁺ ＋ 2e⁻',
   sub:'中性含氧电解质　·　比较同一根钢管在不同外电路中的作用',
   image:bath(36,107,688,150)+wire
    +(dc?pill(380,39,148,46,'＋ 直流电源 −','#fff',INK,19):'')
    +(closed?word(229,29,'e⁻',TEAL,19)+word(517,29,'e⁻',TEAL,19):word(651,45,'断开',GREY,18))
    +word(213,88,closed?(dc?'阳极':'负极'):'未接通',closed?AMBER:GREY,18)
    +word(508,88,closed?(dc?'阴极':'正极'):'失去保护',c,18)
    +rect(118,129,64,100,grad(dc?'metal':'zn'),5,'#7a92aa',2)
    +word(150,185,block,INK,19)
    +rect(471,151,193,69,grad('metal'),13,'#738da2',2)
    +`<ellipse cx="661" cy="185.5" rx="22" ry="34.5" fill="#9eb3c4" stroke="#718b9e" stroke-width="2"/><ellipse cx="661" cy="185.5" rx="16" ry="26" fill="#476177"/>`
    +word(558,192,'钢管 Fe',INK,21)+rust+flow
    +word(185,298,closed?`${metal} → ${metal}²⁺ ＋ 2e⁻`:'无保护电流',closed?AMBER:GREY,20)
    +word(558,298,closed?'抑制铁失去电子':'铁可能失去电子',closed?TEAL:AMBER,20),
   metrics:[['钢管状态',closed?'受阴极保护':'保护回路断开'],['外电路电子来源',closed?(dc?'电源负极':'锌块'):'无持续供给'],['保护用阳极',closed?block:'未工作']],
   title:closed?(dc?'钢管该接电源的哪一极？':'锌块为何会逐渐变小？'):'外电路断开，腐蚀就停止了吗？',
   note:!closed?'外电路断开后失去保护电流。钢管表面的铁和杂质仍可构成局部微电池，促使部分铁溶解。':dc?'电源负极向钢管供电子，抑制 Fe 被氧化。废铁作辅助阳极，失去的电子沿导线流向电源正极。':'锌在负极被氧化，电子流向钢管，使钢管成为发生还原反应的正极。两种方法都让钢管作阴极。'
  }
 }
})

const faraday=6.02214076e23*1.602176634e-19
register('faraday','转移电子与阴极增重','313',[32,28,29,30],['电镀','电解精炼','电极反应','电子守恒','电解池','法拉第常数','法拉第电解定律'],{
 start:{metal:0,input:0,current:2,seconds:965},
 controls:[
  option('metal','阴极析出物',['铜','银']),
  option('input','计量起点',['教材电子量','电流与时间']),
  {...slider('current','恒定电流',.5,5,.5,v=>v.toFixed(1)+' A'),when:s=>!!s.input},
  {...slider('seconds','通电时间',0,2000,5,v=>v+' s'),when:s=>!!s.input}
 ],
 help:[
  '第 32 页第 4 题给出 0.02 mol 电子，问铜的电解精炼中阴极的增重。第 3 题为镀银情境。比较两种金属时沿用同样的电子量。按本册卷末元素周期表取铜、银的摩尔质量分别为 63.55、107.9 g·mol⁻¹。',
  '电流与时间为拓展计算。恒定电流下，电量 Q＝It，电子的物质的量 n(e⁻)＝Q/F。法拉第常数 F＝Nₐe≈96 485.33 C·mol⁻¹。按国际计量局《国际单位制手册》第 9 版第 2.2 节，Nₐ＝6.02214076×10²³ mol⁻¹，e＝1.602176634×10⁻¹⁹ C。',
  '假设金属离子充足、阴极电流效率为 100%，无其他阴极反应。每析出 1 mol 金属需 z mol 电子，阴极增重 m＝n(e⁻)M/z。图中采用计算值，实际精度取决于所给数据和仪器。'
 ],
 scene({metal,input,current,seconds}){
  const charge=input?current*seconds:.02*faraday,electrons=charge/faraday
  const masses=[63.55/2*electrons,107.9*electrons],z=metal?1:2
  const formula=metal?'Ag⁺ ＋ e⁻ → Ag':'Cu²⁺ ＋ 2e⁻ → Cu'
  const amount=v=>(v>0&&v<.0001?sci(v,3):v.toFixed(input?5:3))+' mol'
  const step=(x,tag,value,c)=>rect(x-102,20,204,101,c===TEAL?'#e8f6f1':'#eff5fa',13)
    +word(x,53,tag,GREY,18)+word(x,95,value,c,23)
  const largest=Math.max(2.25,masses[1]*1.06)
  return{
   eq:`阴极　${formula}`,
   sub:input?'法拉第计量拓展　·　Q ＝ It　·　n(e⁻) ＝ Q / F':metal?'第 32 页第 3 题镀银情境　·　沿用第 4 题的 0.02 mol 电子':'教材第 32 页第 4 题　·　转移 0.02 mol 电子　·　假定无副反应',
   image:step(114,'转移电子',amount(electrons),BLUE)
    +arrow('M224 69H267',GREY,false,3.6)+word(246,55,'÷ '+z,GREY,17)
    +step(380,'析出'+(metal?'银':'铜'),amount(electrons/z),TEAL)
    +arrow('M489 69H534',GREY,false,3.6)+word(512,55,'× M',GREY,17)
    +step(646,'阴极增重',masses[metal].toFixed(4)+' g',TEAL)
    +word(18,170,'同样的电量下，比较析出金属的质量 / g',INK,19,'start')
    +list(2,i=>{
     const y=214+63*i,c=i===metal?TEAL:GREY
     return word(16,y+7,(i?'Ag　z ＝ 1':'Cu　z ＝ 2'),c,20,'start')
      +rect(156,y-14,462,28,'#e9eff3',6)
      +rect(156,y-14,462*masses[i]/largest,28,i===metal?TEAL:'#92aabd',6)
      +word(736,y+7,masses[i].toFixed(4),c,21,'end')
    }),
   metrics:[['阴极增重',masses[metal].toFixed(4)+' g'],['转移电量 Q',charge.toFixed(1)+' C'],['M / (g·mol⁻¹)',metal?'107.9':'63.55']],
   title:input?'电量如何换成电子量？':'相同电子量会析出等质量吗？',
   note:input?'先用电量除以法拉第常数，再按电子转移数换算阴极增重。':'每摩尔铜需要 2 mol 电子，每摩尔银只需 1 mol。相同电量下，析出质量与 M/z 成正比。'
  }
 }
})

// Invert electroneutrality instead of interpolating through the titration jump.
const indicatorPh=(indicator,f)=>indicator?8.2+1.8*f/100:3.1+1.3*f/100
function endpointVolume(weak,pH){
 const h=10**(-pH),d=kw/h-h,alpha=weak?ka/(ka+h):1
 return (2.35*alpha+25*d)/(.1000-d)
}
function titrationPh(weak,v){
 const C=2.35/(25+v)
 return acidState(weak?C:0,0,.1*v/(25+v),weak?0:C).ph
}
register('endpoint','指示剂终点和化学计量点','334',[135,132,134,107],['酸碱中和滴定','酸碱指示剂','甲基橙','酚酞','化学计量点','滴定终点','滴定曲线','醋酸'],{
 start:{acid:1,indicator:0,shade:50},
 controls:[
  option('acid','同浓度、同体积的酸',['盐酸','醋酸']),
  option('indicator','选择指示剂',['甲基橙','酚酞']),
  slider('shade','假定终点的 pH',0,100,1,(v,s)=>indicatorPh(s.indicator,v).toFixed(3))
 ],
 help:[
  '以第 135 页的数据为基准。取 25.00 mL、0.0940 mol·L⁻¹ 的盐酸，用 0.1000 mol·L⁻¹ NaOH 滴定。化学计量点体积为 23.50 mL。依第 134 页讨论题，另取同浓度、同体积的醋酸比较。第 134 页曲线的示例体积另有设定。',
  '条带表示指示剂的近似变色区间。第 132 页列出甲基橙为 pH 3.1—4.4，酚酞在这里用约 pH 8.2—10.0 作补充模型。第 135 页以酚酞显红且半分钟内不褪色作终点判断。滑块只用于考察把变色区间内某一 pH 当作终点会造成多大偏差。',
  '以 25 ℃、理想稀溶液近似，采用教材第 107 页的醋酸电离常数和 Kw＝1.0×10⁻¹⁴ mol²·L⁻²。按物料守恒、电荷守恒及电离平衡计算各点体积。忽略体积非加和性、指示剂耗碱和空气中 CO₂ 的影响。',
  '以计量点体积为基准，若按假定终点体积计算一元酸浓度，相对偏差为 (V终点/23.50 mL−1)×100%。多列小数位仅用于分辨理论差异。实际滴定管读数估读至 0.01 mL，终点有主观判断误差。'
 ],
 scene({acid,indicator,shade}){
  const ph=indicatorPh(indicator,shade),min=indicatorPh(indicator,0),max=indicatorPh(indicator,100)
  const ve=23.50,pe=titrationPh(acid,ve),v=endpointVolume(acid,ph),relative=(v/ve-1)*100
  const X=v=>51+v*14.5,Y=p=>259-16*p
  const p0=titrationPh(acid,0),p1=titrationPh(acid,28)
  const points=curve(f=>{const p=p0+(p1-p0)*f;return [X(endpointVolume(acid,p)),Y(p)]},240)
  const ink=indicator?'#a82464':AMBER,fill=indicator?'#f8dfec':'#ffebca'
  const dev=Math.abs(relative)<.0005?'约 0':signed(relative,Math.abs(relative)<.1?3:2)
  const delta=v-ve
  return{
   eq:acid?'CH₃COOH ＋ OH⁻ → CH₃COO⁻ ＋ H₂O':'H⁺ ＋ OH⁻ → H₂O',
   sub:'25.00 mL 酸　·　0.0940 mol·L⁻¹　·　以 0.1000 mol·L⁻¹ NaOH 滴定',
   image:word(24,22,'pH',INK,18)
    +list(8,i=>line(X(0),Y(i*2),X(28),Y(i*2),GRID,1.2)+word(36,Y(2*i)+6,2*i,GREY,16,'end'))
    +rect(X(0),Y(max),X(28)-X(0),Y(min)-Y(max),fill,2)
    +line(X(0),Y(0),X(28),Y(0),GREY,1.8)
    +list(5,i=>word(X(i*7),281,i*7,GREY,17))
    +word(253,310,'V(NaOH) / mL',INK,18)
    +line(X(ve),Y(0),X(ve),Y(14),TEAL,2,dash)
    +path(points,BLUE,3.5)+circle(X(ve),Y(pe),10,'white',TEAL,3)
    +line(X(0),Y(ph),X(v),Y(ph),ink,2,dash)+dot(X(v),Y(ph),ink)
    +line(484,22,484,292,GRID,1.6)
    +pill(621,37,246,44,'变色范围  '+min.toFixed(1)+'—'+max.toFixed(1),ink,fill,18)
    +circle(524,94,9,'white',TEAL,3)+word(545,101,'化学计量点',TEAL,20,'start')
    +word(621,138,'pH '+pe.toFixed(2)+'　23.50 mL',INK,18)
    +dot(524,184,ink)+word(545,191,'假定滴定终点',ink,20,'start')
    +word(621,228,'pH '+ph.toFixed(3)+'　'+v.toFixed(4)+' mL',INK,18)
    +word(621,283,Math.abs(delta)<.005?'相差小于 0.005 mL':(delta<0?'提前 ':'超过 ')+Math.abs(delta).toFixed(3)+' mL',ink,19),
   metrics:[['浓度相对偏差',dev+'%'],['理论终点体积',v.toFixed(4)+' mL'],['按终点计算 / (mol·L⁻¹)',(.1*v/25).toFixed(5)]],
   title:acid&&!indicator?'甲基橙适合滴定醋酸吗？':'变色区间落在突跃内吗？',
   note:acid&&!indicator?'醋酸滴定的计量点在碱性区。甲基橙很早就会变色，按此终点计算的浓度偏低。切换酚酞比较。':acid?'计量点的醋酸根发生水解，溶液偏碱性。酚酞变色区间靠近曲线的陡升段，改变判断位置再估算偏差。':'计量点 pH 为 7，附近少量碱就能使 pH 突变。用滑块比较两种指示剂在不同变色位置的偏差。'
  }
 }
})

const polyacid=[
 {names:['H₃PO₄','H₂PO₄⁻','HPO₄²⁻','PO₄³⁻'],constants:[7.1e-3,6.2e-8,4.5e-13]},
 {names:['H₂CO₃','HCO₃⁻','CO₃²⁻'],constants:[4.2e-7,5.6e-11]}
]
function speciesFractions(acid,pH){
 const h=10**(-pH),a=[1]
 for(const k of polyacid[acid].constants)a.push(a.at(-1)*k/h)
 const sum=a.reduce((x,y)=>x+y)
 return a.map(v=>v/sum)
}
register('polyacid','分步电离与微粒分布','332',[108,113,150],['磷酸','碳酸','多元弱酸','分步电离','分步水解','电离常数','碳酸氢根','优势微粒'],{
 start:{acid:0,ph:7.2},
 controls:[
  option('acid','多元弱酸体系',['磷酸','碳酸']),
  slider('ph','给定溶液的 pH',0,14,.01,v=>v.toFixed(2))
 ],
 help:[
  '依据第 108 页和第 150 页附录。磷酸各级电离常数依次为 7.1×10⁻³、6.2×10⁻⁸、4.5×10⁻¹³，碳酸为 4.2×10⁻⁷、5.6×10⁻¹¹，浓度单位均为 mol·L⁻¹。',
  '在给定 pH 下，后一级微粒与前一级微粒的浓度比为相应电离常数除以 c(H⁺)。先求各微粒之比，再除以各项之和，得到它们在所选体系中的百分比。相邻曲线在 pH＝−lg Kₐ 的位置相交。',
  '按教材浓度形式的理想模型计算，碳酸体系沿用教材对 H₂CO₃ 的表示。忽略活度、气体逸出、络合和沉淀。pH 由外部条件给定，不表示单独把该酸溶于水后可任意指定 pH。极端 pH 只作趋势示意。'
 ],
 scene({acid,ph}){
  const {names,constants}=polyacid[acid],f=speciesFractions(acid,ph),colors=[AMBER,TEAL,BLUE,VIOLET]
  const pk=constants.map(x=>-Math.log10(x)),near=pk.reduce((j,v,i)=>Math.abs(v-ph)<Math.abs(pk[j]-ph)?i:j,0)
  const ratio=constants[near]*10**ph,major=f.indexOf(Math.max(...f))
  const X=p=>50+31*p,Y=a=>259-201*a
  const display=v=>v<.00005?'＜0.005%':v>.99995?'＞99.995%':(v*100).toFixed(2)+'%'
  return{
   eq:names[near]+' ⇌ H⁺ ＋ '+names[near+1],
   sub:`最靠近当前 pH 的交点　·　第 ${near+1} 级电离　·　Kₐ ＝ ${sci(constants[near])} mol·L⁻¹`,
   image:word(50,27,'各形态所占百分比',INK,19,'start')
    +list(5,j=>line(50,Y(j/4),484,Y(j/4),GRID,1.2)+word(40,Y(j/4)+6,j*25,GREY,16,'end'))
    +list(8,j=>word(X(j*2),282,j*2,GREY,17))
    +word(271,309,'pH',GREY,18)
    +list(names.length,j=>path(curve(u=>[X(14*u),Y(speciesFractions(acid,14*u)[j])],175),colors[j],j===major?4:2.8))
    +line(X(ph),44,X(ph),259,INK,2,dash)
    +list(names.length,j=>dot(X(ph),Y(f[j]),colors[j]))
    +line(505,16,505,297,GRID,1.5)+word(632,29,'当前形态分布',INK,19)
    +list(names.length,j=>{
     const y=70+j*44
     return circle(526,y-6,7,colors[j])+word(540,y,names[j],colors[j],19,'start')+word(752,y,display(f[j]),colors[j],18,'end')
    })
    +pill(633,263,230,44,'交点 pH ≈ '+pk[near].toFixed(2),TEAL,'#e6f6f1',19),
   metrics:[['占比最大的微粒',names[major]],['第 '+(near+1)+' 级相邻浓度比',ratio>.01&&ratio<100?ratio.toFixed(3):sci(ratio,3)],['主要形态占比',display(f[major])]],
   title:'相邻两条曲线何时相交？',
   note:`${names[near+1]} 与 ${names[near]} 的浓度比为 Kₐ/c(H⁺)。当 c(H⁺) 等于该级电离常数时，两者浓度相等。`
  }
 }
})

// The textbook's measured concentration values are retained, including rounding.
const hydrogenIodide=[
 [.01067,.01196,0,.00183,.00313,.01767],
 [.01135,.00904,0,.00356,.00125,.01559],
 [.01134,.00751,0,.00457,.00074,.01354],
 [0,0,.00449,.00048,.00048,.00353],
 [0,0,.01069,.00114,.00114,.00841]
]
register('iodine','平衡常数怎样从数据得到','322',[59,58,60],['化学平衡常数','氢气','碘蒸气','碘化氢','平衡浓度','化学方程式','平衡常数表达式'],{
 start:{row:0,equation:0},
 controls:[
  option('row','选中一组实验',['1','2','3','4','5']),
  option('equation','改变方程式的写法',['原式','逆反应','系数加倍'])
 ],
 help:[
  '取第 58—59 页 698.6 K 下五组浓度数据。前三组从 H₂、I₂ 开始，后两组从 HI 开始。初始和平衡浓度均按教材原表显示。用表中保留的数字计算，各行结果会略有差异。',
  '在一个确定温度下，给定方程式的平衡常数与初始浓度无关。按教材浓度表示法，原式的 K＝c²(HI)/[c(H₂)c(I₂)]，这里的浓度都取平衡值。',
  '第 60 页用合成氨说明平衡常数受方程式写法影响。迁移到上述反应，逆写时 K′＝1/K，所有系数加倍时 K′＝K²。反应前后气体计量数之和相等，所以本例的浓度单位相互抵消。'
 ],
 scene({row,equation}){
  const transform=([a,b,c,x,y,z])=>(z*z/(x*y))**[1,-1,2][equation]
  const calc=hydrogenIodide.map(transform),formula=['c²(HI) / [c(H₂)c(I₂)]','c(H₂)c(I₂) / c²(HI)','c⁴(HI) / [c²(H₂)c²(I₂)]'][equation]
  const label=['K','K′＝1/K','K′＝K²'][equation],show=v=>v.toFixed([2,5,1][equation])
  return{
   eq:['H₂(g) ＋ I₂(g) ⇌ 2HI(g)','2HI(g) ⇌ H₂(g) ＋ I₂(g)','2H₂(g) ＋ 2I₂(g) ⇌ 4HI(g)'][equation],
   sub:`698.6 K　·　平衡浓度代入 ${formula}　·　表中浓度单位为 mol·L⁻¹`,
   image:word(180,27,'初始浓度',GREY,19)+word(474,27,'平衡浓度',BLUE,19)
    +word(681,27,label,TEAL,20)
    +list(6,j=>word(82+j*98,62,['H₂','I₂','HI'][j%3],j<3?GREY:BLUE,19))
    +word(681,62,'计算值',TEAL,18)
    +list(5,i=>{
     const y=95+48*i
     return (i===row?rect(4,y-21,752,43,'#e2f6ef',9):line(9,y-23,749,y-23,GRID,1))
      +word(18,y+6,i+1,i===row?TEAL:GREY,17)
      +list(6,j=>word(82+j*98,y+6,hydrogenIodide[i][j]?hydrogenIodide[i][j].toFixed(5):'0',j<3?GREY:BLUE,18))
      +word(681,y+6,show(calc[i]),TEAL,19)
    })
    +line(327,6,327,310,GRID,1.4)+line(621,6,621,310,GRID,1.4),
   metrics:[['所选行的计算值',show(calc[row])],['初始投料',row<3?'H₂ 与 I₂':'HI'],['五组算术平均',show(calc.reduce((x,y)=>x+y)/5)]],
   title:equation?'改写方程式，K 应怎样变化？':'正、逆两侧起始都可以吗？',
   note:['五组投料不同，按同一表达式代入平衡浓度却得到很接近的数值。表中读数精度有限，不能要求末位完全相同。','逆写后，原表达式的分子和分母对调。比较同一行，逆反应的平衡常数与原来的互为倒数。','系数全部加倍后，各浓度的指数也加倍。相应的平衡常数为原值的平方。'][equation]
  }
 }
})

const arrheniusData=[
 ['2NO ＋ Cl₂ → 2NOCl',15.5,BLUE],
 ['NH₄CNO → CO(NH₂)₂',97.1,TEAL],
 ['CH₃N₂CH₃ → N₂ ＋ C₂H₆',219.7,AMBER]
]
function arrhenius(ea,T){
 return Math.exp(1000*ea/8.314*(1/298-1/T))
}
register('arrhenius','同样升温，速率常数变几倍','323',[79,77,78],['阿伦尼乌斯公式','反应速率常数','活化能','温度','速率方程','范托夫'],{
 start:{T:308,sel:1},
 controls:[
  slider('T','目标温度',298,328,1,v=>v+' K'),
  option('sel','选中 Eₐ / (kJ·mol⁻¹)',['15.5','97.1','219.7'])
 ],
 help:[
  '按第 78 页表 2-3-5 选取三个反应的活化能，结合第 79 页阿伦尼乌斯公式。假定各自的指前因子 A 和活化能在所选温区保持不变，R 近似取 8.314 J·mol⁻¹·K⁻¹。仅为理论估算。',
  '同一反应在 T 和 298 K 的速率常数之比为 exp[(Eₐ/R)(1/298−1/T)]，其中 Eₐ 以 J·mol⁻¹ 代入。纵轴为以 10 为底的对数刻度。从 1 到 10 与从 10 到 100 的高度相同。',
  '每一种反应只与它在 298 K 时的自身数值作比较。不同反应的 A 和速率方程可不同，不能据此比较绝对速率。第 77 页表 2-3-4 给出的 NH₄CNO 反应实测比值为 3.58，可把温度设在 308 K 对照。'
 ],
 scene({T,sel}){
  const [formula,E]=arrheniusData[sel],X=t=>65+(t-298)*14.1,Y=k=>254-48*Math.log10(k)
  const factor=e=>arrhenius(e,T)
  return{
   eq:formula,
   sub:'k(T) / k(298 K) ＝ exp[(Eₐ / R)(1/298 − 1/T)]　·　T 取开尔文数值',
   image:word(65,24,'速率常数之比（对数刻度）',INK,18,'start')
    +list(5,i=>line(X(298),Y(10**i),X(328),Y(10**i),GRID,1.5)+word(56,Y(10**i)+6,10**i,GREY,16,'end'))
    +list(4,i=>word(X(298+10*i),279,298+10*i,GREY,17))
    +word(277,308,'温度 T / K',GREY,18)
    +line(X(T),45,X(T),254,INK,1.8,dash)
    +list(3,i=>{
     const [,e,c]=arrheniusData[i]
     return path(curve(u=>[X(298+30*u),Y(arrhenius(e,298+30*u))]),c,i===sel?4.6:2.5)
      +dot(X(T),Y(factor(e)),c)
    })
    +line(520,10,520,307,GRID,1.5)
    +word(640,34,'当前温度下的倍数',INK,18)
    +list(3,j=>{
     const i=2-j,[,e,c]=arrheniusData[i],y=91+74*j
     return (i===sel?rect(535,y-29,215,58,'#edf5f9',9):'')
      +circle(552,y,6,c)+word(566,y+6,e,c,17,'start')
      +word(740,y+7,factor(e).toFixed(2)+' 倍',c,19,'end')
    })
    +word(643,307,'Eₐ 单位为 kJ·mol⁻¹',GREY,17),
   metrics:[['所选反应 k 的倍数',factor(E).toFixed(2)+' 倍'],['升温幅度',T-298+' K'],['所选 Eₐ',E+' kJ·mol⁻¹']],
   title:'每升高 10 K 都变成 2 到 4 倍吗？',
   note:T===298?'三条曲线的起点都是 1，因为每个反应都和自己在 298 K 的速率常数相比。调高温度后比较斜率。':'升温幅度相同时，活化能越大的反应，速率常数的倍数越大。只看倍数无法判断三个反应谁更快。'
  }
 }
})

register('burette','滴定管估读与误差分析','334',[134,133,135,139],['滴定管','中和滴定','酸碱滴定','凹液面','体积读数','实验误差','润洗'],{
 start:{read:1,error:0,initial:32},
 controls:[
  option('error','分别考察一种情形',['理想读数','尖嘴气泡消失','标准液被稀释','瓶内有蒸馏水'],2),
  slider('initial','移动起始液面',0,100,1,(x,s)=>s.read?(x/100).toFixed(2)+' mL':'先估读'),
  option('read','读数提示',['先估读','核对读数'])
 ],
 help:[
  '放大滴定管的两个刻度片段。刻度向下增大，每小格为 0.1 mL，视线应与无色溶液凹液面最低处保持水平。根据第 134 页，估读至 0.01 mL，滴定体积等于末读数减去初读数。',
  '沿用第 135 页盐酸算例并假定终点恰为计量点。盐酸 25.00 mL、0.0940 mol·L⁻¹，NaOH 标准液标称浓度 0.1000 mol·L⁻¹。改变起始液面不会改变达到终点所需碱的物质的量。',
  '为演示偏差方向，假定初始气泡占 0.10 mL 且结束时消失，或碱液实际浓度因稀释降低 1%。误差大小均为教学假设，各情形互相独立。标准液受稀释时，刻度差按 0.01 mL 显示。另可结合第 139 页第 4 题讨论滴定剂换为盐酸后的误差。',
  '模型只考察一次测量。实际实验还要重复滴定并比较数据，注意锥形瓶中残余蒸馏水会改变溶液浓度，但不改变已量取的待测溶质的物质的量。'
 ],
 scene({initial,error,read}){
  const v1=initial/100,delta=[23.5,23.6,23.74,23.5][error],v2=v1+delta
  const notes=['两次都读至小数点后第二位。移动起始液面，先观察两管中液面的位置，再检查它们的刻度差。','部分碱液填充了原有气泡的空间，没有进入锥形瓶。刻度差比实际入瓶体积大，测得盐酸浓度偏高。','碱液浓度偏低，达到终点需更多碱液。若仍用标称浓度乘以刻度差，测得盐酸浓度偏高。','锥形瓶内的蒸馏水改变了酸的浓度，已量取盐酸中的 HCl 物质的量不变，故终点所需碱量不变。']
  function tube(x,value,start,label){
   const y=65+(value-start)*134
   return word(x,27,label,INK,20)
    +rect(x-56,42,112,241,grad('glass'),4,'#7c9db5',2)
    +path(`M${x-54} ${y-17}Q${x} ${y+17} ${x+54} ${y-17}V281H${x-54}Z`,'none',0,grad('water'))
    +path(`M${x-54} ${y-17}Q${x} ${y+17} ${x+54} ${y-17}`,BLUE,2.5)
    +list(16,i=>{
     const at=65+13.4*i,multiple=i%5===0
     return line(x-56,at,x-(multiple?17:30),at,INK,multiple?2:1.6)
      +(multiple?word(x-65,at+6,(start+i*.1).toFixed(1),GREY,17,'end'):'')
    })
    +(read?line(x-57,y,x+85,y,TEAL,2,dash)+arrow(`M${x+85} ${y}h-36`,TEAL,false,3):'')
    +word(x,308,read?value.toFixed(2)+' mL':'读至 0.01 mL',read?TEAL:GREY,19)
  }
  return{
   eq:'V(碱) ＝ V₂ − V₁　　c(酸) ＝ c(碱) V(碱) / V(酸)',
   sub:'滴定管刻度向下增大　·　25.00 mL 盐酸　·　碱液标称浓度 0.1000 mol·L⁻¹',
   image:tube(130,v1,0,'初读数 V₁')+tube(396,v2,23.5,'末读数 V₂')
    +line(504,22,504,297,GRID,1.5)+word(636,48,'以理想值作比较',INK,19)
    +word(636,89,'23.50 mL',TEAL,25)
    +word(636,144,'本次刻度差',GREY,19)
    +word(636,186,read?delta.toFixed(2)+' mL':'V₂ − V₁ ＝ ？',BLUE,24)
    +pill(634,251,220,52,read?(error===1||error===2?'测定值偏高':'测定值无偏差'):'请判断偏差方向',read&&error>0&&error<3?AMBER:TEAL,read&&error>0&&error<3?'#fff1e5':'#e8f7f0',18),
   metrics:[['记录的 V(碱)',read?delta.toFixed(2)+' mL':'待估读'],['浓度测定值 / (mol·L⁻¹)',read?(.1*delta/25).toFixed(4):'待计算'],['浓度真值 / (mol·L⁻¹)','0.0940']],
   title:read?['初读数必须为零吗？','填充气泡的碱液去了哪里？','为什么耗碱体积增大？','瓶中有水会改变耗碱量吗？'][error]:'凹液面的最低处在哪里？',
   note:read?notes[error]:'先依次读出左右两管的数值，再相减。想一想，本次刻度差与理想情况下的耗碱体积是否相同。'
  }
 }
})

register('lead','铅蓄电池中两块极板的变化','312',[17,18,30],['铅蓄电池','二次电池','硫酸铅','电极反应','充电','放电','氧化还原反应'],{
 start:{charge:0,side:1,n:1},flow:true,
 controls:[
  option('charge','能量转化方向',['放电','充电']),
  option('side','查看半反应',['左侧极板','右侧极板']),
  slider('n','本轮已转移电子',.2,1.8,.2,v=>v.toFixed(1)+' mol')
 ],
 help:[
  '第 17—18 页介绍铅蓄电池，第 30 页讨论二次电池充电。放电时左侧 Pb 失电子，右侧 PbO₂ 得电子，两侧都生成 PbSO₄。充电时，外加直流电源使电极反应反向进行。',
  '按两块极板各有含 1 mol 铅的活性物质来比较。放电从 Pb、PbO₂ 开始，充电从两板均为 PbSO₄ 开始。假定硫酸和水均足量，无副反应。极板图中色块高度表示含铅活性物质的摩尔比例，与实际厚度和物相分布无关。',
  '每转移 2 mol 电子，放电净消耗 2 mol H₂SO₄，生成 2 mol 水，硫酸质量分数减小。充电时方向相反。图中只讲电极反应和物料变化，含铅器件须由专业机构回收。'
 ],
 scene({charge,side,n}){
  const sulfate=charge?1-n/2:n/2
  const eq=[['Pb ＋ SO₄²⁻ → PbSO₄ ＋ 2e⁻','PbO₂ ＋ 4H⁺ ＋ SO₄²⁻ ＋ 2e⁻ → PbSO₄ ＋ 2H₂O'],
    ['PbSO₄ ＋ 2e⁻ → Pb ＋ SO₄²⁻','PbSO₄ ＋ 2H₂O → PbO₂ ＋ 4H⁺ ＋ SO₄²⁻ ＋ 2e⁻']][charge][side]
  const plate=(x,metal,index,c)=>{
   const h=sulfate*134
   return rect(x-61,103,122,134,c,4)
    +rect(x-61,237-h,122,h,'#f9fafb',2)
    +rect(x-61,103,122,134,'none',4,side===index?TEAL:'#698598',side===index?4:2)
    +word(x+(index?64:-64),92,metal,INK,19)
    +word(x,270,['Pb','PbO₂'][index]+'　'+Math.round(100-100*sulfate)+'%',INK,19)
    +word(x,304,'PbSO₄　'+Math.round(100*sulfate)+'%',TEAL,19)
  }
  const wire=charge?arrow('M587 100V31H454',TEAL,true,4.6)+arrow('M306 31H173V100',TEAL,true,4.6)
   :arrow('M173 100V31H306',TEAL,true,4.6)+arrow('M454 31H587V100',TEAL,true,4.6)
  return{
   eq,sub:'Pb ＋ PbO₂ ＋ 2H₂SO₄ ⇌ 2PbSO₄ ＋ 2H₂O　·　向右放电，向左充电',
   image:wire+pill(380,31,147,44,charge?'−  电源  ＋':'用电器',INK,'#e9f3f6',20)
    +word(233,23,'e⁻',TEAL,18)+word(527,23,'e⁻',TEAL,18)
    +bath(39,116,682,127)+plate(173,charge?'阴极 −':'负极 −',0,'#8596a3')+plate(587,charge?'阳极 ＋':'正极 ＋',1,'#956148')
    +word(380,88,'白色表示 PbSO₄',GREY,18)
    +word(380,159,'H₂SO₄ 溶液',INK,21)
    +word(380,201,charge?'硫酸质量分数升高':'硫酸质量分数降低',TEAL,18),
   metrics:[['两板 PbSO₄ 净变化',signed((charge?-1:1)*n)+' mol'],['H₂SO₄ 净变化',signed((charge?1:-1)*n)+' mol'],['水的净变化',signed((charge?-1:1)*n)+' mol']],
   title:charge?'充电时怎样恢复两块极板？':'两块极板的产物为何相同？',
   note:charge?'左侧 PbSO₄ 得电子变成铅，右侧 PbSO₄ 被氧化为二氧化铅。硫酸根重新回到溶液中。':'铅由 0 价升到＋2 价，二氧化铅中的铅由＋4 价降到＋2 价。两极都消耗硫酸根形成硫酸铅。'
  }
 }
})

// Count the two-side assignments of distinguishable tracks in the diffusion model.
function multiplicity(n,k){
 let v=1
 for(let j=1;j<=k;j++)v*=((n-j+1)/j)
 return Math.round(v)
}
register('entropy','扩散与微粒的分布方式','321',[53,54],['熵','反应熵变','气体的扩散','无序程度','自发过程','微观状态'],{
 start:{count:1,left:50,show:1},
 controls:[
  option('count','跟踪粒子数',['4 个','8 个','16 个']),
  {...slider('left','左半区粒子数',0,100,6.25,(v,s)=>Math.round(v*[4,8,16][s.count]/100)+' 个'),stepFor:s=>100/[4,8,16][s.count]},
  option('show','标出粒子身份',['只看分布','显示编号'])
 ],
 help:[
  '第 53 页举出气体扩散的例子。这里增加一个简化计数模型，假设理想气体均匀分布在两个等体积区域，每个可追踪粒子位于左区或右区的机会各为一半，且彼此独立。中间虚线是统计边界。',
  'n 个粒子的左右归属共有 2ⁿ 种等可能方式。恰有 k 个在左边时，从 n 个粒子中选出 k 个，共有 C(n,k) 种方式。图上编号只帮助跟踪各粒子，给定布局是一种示例。柱高表示左边有指定粒子数的方式数占全部方式数的比例。',
  '这一模型只比较位置分布，展示分布趋于均匀的统计原因。粒子数较少时，两边数量仍会明显涨落。微观状态还包括更多位置、速度等自由度，图中方式数不能直接当作热力学熵。'
 ],
 scene({count,left,show}){
  const n=[4,8,16][count],k=Math.round(n*left/100),ways=multiplicity(n,k),total=2**n
  const probability=m=>multiplicity(n,m)/total,highest=probability(n/2)
  const X=m=>375+(m+.5)*376/(n+1),Y=p=>254-p*181/highest
  const particles=list(n,i=>{
   const isLeft=i<k,j=isLeft?i:i-k,c=isLeft?TEAL:BLUE
   const slot=(isLeft?[1,14,8,7,4,11,2,13,9,6,0,15,12,3,10,5]:[10,4,3,13,1,15,6,8,5,12,2,14,7,0,9,11])[j]
   const x=44+(isLeft?0:156)+(slot%4)*34+3*Math.sin(j*7.5),y=93+Math.floor(slot/4)*40+5*Math.cos(j*1.1)
   return circle(x,y,13,c)+(show?word(x,y+5,i+1,'white',14,'middle',700):'')
  })
  return{
   eq:`左侧 ${k} 个　＋　右侧 ${n-k} 个　＝　共 ${n} 个粒子`,
   sub:'扩散后的理想模型　·　每个粒子落在等体积的左区或右区的机会相同',
   image:word(172,31,'一种可能的分布',INK,20)
    +rect(18,62,309,183,'#f5f9fb',12,'#96b5c9',2)+line(172.5,63,172.5,243,GREY,2,dash)
    +particles+word(95,280,'左区',TEAL,19)+word(250,280,'右区',BLUE,19)
    +line(352,23,352,292,GRID,1.4)
    +word(382,31,'各分布的概率',INK,19,'start')
    +word(745,31,'最高 '+(highest*100).toFixed(2)+'%',GREY,17,'end')
    +line(375,254,750,254,GREY,1.5)+line(375,73,750,73,GRID,1.7,dash)
    +list(n+1,i=>{
     const y=Y(probability(i)),w=250/(n+1)
     return rect(X(i)-w/2,y,w,254-y,i===k?TEAL:'#b5cada',4)
       +(i===k?dot(X(i),y,TEAL):'')
       +(!(i%(n/4))?word(X(i),278,i,GREY,16):'')
    })
    +word(562,307,'左区粒子数',GREY,17),
   metrics:[['当前分布的概率',(probability(k)*100).toFixed(probability(k)<.001?4:2)+'%'],['当前分布方式数',ways+' 种'],['全部归属方式',total+' 种']],
   title:'为何很少看到粒子全挤在一侧？',
   note:`所有粒子都在左区只有 1 种归属方式，而左右各半有 ${multiplicity(n,n/2)} 种。改变粒子总数，比较全在一侧的概率。`
  }
 }
})

function ammoniaBalance(pass,conversion,recycle){
 const remainder=(1-conversion)*recycle
 const stock=remainder**pass
 const throughput=(1-stock)/(1-remainder)
 return {stock,converted:conversion*throughput,lost:(1-conversion)*(1-recycle)*throughput,feed:remainder**(pass-1)}
}
register('recycle','循环原料与合成氨的总转化率','324',[88,87,85],['合成氨','原料循环','氨分离器','合成氨塔','转化率','合成气','工业生产流程'],{
 start:{a:20,r:100,pass:3},
 controls:[
  slider('a','假定单程转化率',10,30,5,v=>v+'%'),
  slider('r','剩余气体回收率',0,100,25,v=>v+'%'),
  slider('pass','跟踪到第几轮',1,10,1,v=>'第 '+v+' 轮')
 ],
 help:[
  '据第 87—88 页循环利用未转化合成气的思路，跟踪一批初始含 1 mol N₂ 和 3 mol H₂ 的气体。每轮分出全部 NH₃，只将未反应的 N₂、H₂ 按同一比例送回，不加新料。为简化物料核算，初始比取计量比。',
  '设每轮的单程转化率均为 a，分离后剩余原料的回收率为 r。若本轮有 n mol 氮气进入反应器，本轮消耗 an mol N₂，分出 2an mol NH₃，下一轮可用的 N₂ 为 n(1−a)r mol。',
  '所有参数是教学假设。第 88 页给出的 13%—14% 是中压工艺出口气中氨的含量，不能直接当作单程转化率。实际工厂会补进新原料并排出部分惰性气体，还要考虑反应热与压缩能耗。'
 ],
 scene({a,r,pass}){
  const balance=p=>ammoniaBalance(p,a/100,r/100),last=balance(pass)
  const format=v=>v>0&&v<.0005?'＜0.001':v.toFixed(3)
  const node=(x,tag,content,c)=>rect(x-93,17,186,75,'#edf5f8',10)
    +word(x,45,tag,c,18)+word(x,76,content,c,21)
  const Y=f=>277-105*f
  return{
   eq:'N₂ ＋ 3H₂ ⇌ 2NH₃',
   sub:'初始 1 mol N₂ 和 3 mol H₂　·　逐轮完全分离氨，不补充新原料',
   image:node(116,'本轮送入 N₂',format(last.feed)+' mol',INK)
    +arrow('M217 55H281',GREY,false,3.5)+node(380,'合成氨塔','耗氮 '+format(last.feed*a/100)+' mol',TEAL)
    +arrow('M479 55H543',GREY,false,3.5)+node(644,'本轮分出 NH₃',format(2*last.feed*a/100)+' mol',BLUE)
    +arrow('M380 96V126H116V96',r?VIOLET:GREY,false,3)
    +word(403,132,'下一轮回收 N₂　'+format(last.stock)+' mol',r?VIOLET:GREY,18,'start')
    +word(23,176,'100%',GREY,16,'start')+word(68,282,'0%',GREY,16,'end')
    +line(80,172,505,172,GRID,1.6,dash)+line(80,277,505,277,GREY,2)
    +list(10,j=>{
     const f=balance(j+1),x=90+j*42,mark=j===pass-1
     return rect(x,Y(f.converted),26,105*f.converted,TEAL,0)
      +rect(x,Y(f.converted+f.stock),26,105*f.stock,VIOLET,0)
      +rect(x,Y(1),26,105*f.lost,'#c6d3dd',0)
      +(mark?rect(x-4,168,34,113,'none',5,INK,2):'')
      +word(x+13,305,j+1,mark?INK:GREY,17)
    })
    +word(631,176,'第 '+pass+' 轮后氮的去向',INK,18)
    +list(3,j=>rect(532,197+37*j,15,15,[TEAL,VIOLET,'#c6d3dd'][j],3)
      +word(557,211+37*j,['已转化','待循环','未回收'][j],INK,18,'start')
      +word(746,211+37*j,([last.converted,last.stock,last.lost][j]*100).toFixed(2)+'%',INK,18,'end')),
   metrics:[['氮气总转化率',(last.converted*100).toFixed(2)+'%'],['累计分出 NH₃',format(2*last.converted)+' mol'],['假定单程转化率',a+'%']],
   title:r?'单程转化率和总转化率一样吗？':'不回收时还有后续原料吗？',
   note:r?'分离氨后，未转化的氮气、氢气可以继续反应。固定单程转化率，对比不同回收率下的氮气总转化率。':'未反应原料全部离开循环，本批气体只能参与第一轮反应。此时总转化率等于单程转化率。'
  }
 }
})

const nh4cl=[29.4,33.2,37.2,41.4,45.8]
register('crystals','降温时能析出多少氯化铵','33P',[144,145,141],['氯化铵','溶解度','冷析','盐析','侯氏制碱法','母液','结晶'],{
 start:{temperature:10,mode:0},
 controls:[
  slider('temperature','冷却后的温度',0,40,10,v=>v+' ℃'),
  option('mode','考察的溶液',['氯化铵水溶液','制碱母液'])
 ],
 help:[
  '第 144 页表 3-5-2 列出各温度下每 100 g 水所能溶解的氯化铵质量。这里只用 0—40 ℃ 的五个数据点，连线用于引导读图。单一溶质的情形从 40 ℃、100 g 水的饱和溶液开始，假定无水分损失。',
  '以溶解度差做减法，可估算达到新平衡后析出的 NH₄Cl 晶体质量。若溶液起初并未饱和，则不能直接用这个差量。',
  '真实制碱母液中还有 Na⁺、HCO₃⁻、Cl⁻ 等离子。降温后再补入食盐，Cl⁻ 浓度的增加有助于析出更多 NH₄Cl。实际析出量还受溶液组成、离子相互作用等影响，不能用纯水溶解度差定量预测。'
 ],
 scene({temperature:T,mode}){
  const s=nh4cl[T/10],mass=nh4cl[4]-s,X=j=>72+88*j,Y=v=>259-9*(v-26)
  const image=word(55,29,'每 100 g 水的溶解度 / g',INK,18,'start')
   +list(5,j=>line(67,Y(30+4*j),427,Y(30+4*j),GRID,1.5)+word(45,Y(30+4*j)+6,30+4*j,GREY,16,'end'))
   +line(67,259,427,259,GREY,2)
   +list(4,j=>line(X(j),Y(nh4cl[j]),X(j+1),Y(nh4cl[j+1]),BLUE,3.5))
   +list(5,j=>word(X(j),282,j*10,GREY,17)
    +dot(X(j),Y(nh4cl[j]),T===j*10?TEAL:BLUE)
    +word(X(j),Y(nh4cl[j])-15,nh4cl[j].toFixed(1),T===j*10?TEAL:BLUE,17))
   +word(242,310,'温度 / ℃',GREY,17)
   +line(463,17,463,301,GRID,1.4)
  const solid=mass/16.4
  return{
   eq:mode?'NH₄⁺ ＋ Cl⁻ ⇌ NH₄Cl(s)':'析出质量 ＝ 原溶质质量 − 冷却后仍溶解的质量',
   sub:'表 3-5-2　·　从 40 ℃ 开始比较　·　左图为氯化铵在水中的溶解度',
   image:image+word(612,31,mode?'制碱母液的组成更复杂':'100 g 水与 45.8 g NH₄Cl',INK,18)
    +bath(494,92,233,157)
    +(mode?word(611,137,'Na⁺　NH₄⁺',BLUE,21)+word(611,179,'Cl⁻　HCO₃⁻',TEAL,21)
      +word(611,227,'晶体质量待测',GREY,17)
      :word(611,137,s.toFixed(1)+' g 留在溶液内',INK,18)
       +list(Math.round(solid*44),j=>rect(503+(j%13)*17,229-Math.floor(j/13)*14,12,12,'white',2,'#8daabd',1.3,`transform="rotate(${j*17%62-31} ${509+(j%13)*17} ${235-Math.floor(j/13)*14})"`)))
    +word(611,290,mode?'需更多平衡数据':mass.toFixed(1)+' g 晶体',TEAL,20),
   metrics:mode?[['定量结果','数据不足'],['冷析','降低温度'],['盐析','补加食盐']]:[['析出 NH₄Cl',mass.toFixed(1)+' g'],['起始溶质','45.8 g'],['仍溶解的 NH₄Cl',s.toFixed(1)+' g']],
   title:mode?'纯水数据能直接用于母液吗？':'为什么可以用溶解度相减？',
   note:mode?'母液中多种离子相互影响。补充 NaCl 使 Cl⁻ 浓度增大，可使更多 NH₄Cl 析出，实际产量须另行测定。':'起始溶液饱和，水的质量一直是 100 g。比较两个温度下的溶解度，差值就是预计析出的氯化铵质量。'
  }
 }
})

register('scn','配合物的颜色与平衡移动','322',[65,64,66,67],['化学平衡移动','反应条件对化学平衡的影响','浓度商','硫氰酸钾','铁离子','配合物','硫氰酸根'],{
 start:{iron:2,ligand:1,answer:1},related:[[3,67]],
 controls:[
  option('iron','游离 Fe³⁺ 浓度变为原来的',['½ 倍','1 倍','2 倍']),
  option('ligand','游离 SCN⁻ 浓度变为原来的',['½ 倍','1 倍','2 倍']),
  option('answer','显色判断',['先预测','核对结果'])
 ],
 help:[
  '第 64—66 页用温度和浓度变化讨论平衡移动。这里单独研究铁离子、硫氰酸根的浓度变化。选择性必修 2 第 67 页介绍了多种配比。本例取 1∶1 配离子作为简化模型，省略水配体。',
  '假定温度、体积和观察光程不变，改变两种游离离子的浓度，暂时不改变有色配离子的浓度。两种游离离子浓度分别乘以 a、b 倍后，刚改变时浓度商 Q 与原平衡常数 K 的比值为 1/(ab)。',
  '比较新平衡与原平衡的红色深浅。这里忽略铁离子水解、不同配比的配离子和其他离子干扰，颜色只表示变化方向。控制项是计算假设，不等同于加入溶液时的体积比。'
 ],
 scene({iron,ligand,answer}){
  const a=2**(iron-1),b=2**(ligand-1),q=1/(a*b),change=Math.sign(1-q)
  const direction=change>0?'向右移动':change<0?'向左移动':'不移动',color=change>0?'加深':change<0?'变浅':'不变'
  const tube=(x,tag,tone,label)=>{
   const color=tone===null?'#e7edf3':['#f3c6bc','#d87f70','#ac3734'][1+tone]
   return word(x,30,tag,INK,19)+rect(x-55,62,110,174,grad('glass'),26,'#7499b5',2)
    +path(`M${x-52} 115H${x+52}V209Q${x+52} 233 ${x+28} 233H${x-28}Q${x-52} 233 ${x-52} 209Z`,'none',0,color)
    +rect(x-40,85,7,124,'#ffffff87',4)
    +(tone===null?word(x,181,'？',GREY,25):'')
    +word(x,274,label,tone===null?GREY:RED,19)
  }
  return{
   eq:'Fe³⁺ ＋ SCN⁻ ⇌ [Fe(SCN)]²⁺',
   sub:'恒温恒容　·　只考虑一种红色配离子　·　颜色深浅为定性示意',
   image:tube(84,'原平衡',0,'原有红色')
    +tube(676,'新平衡',answer?change:null,answer?'红色'+color:'预测颜色')
    +word(380,39,'刚改变浓度时',INK,20)
    +word(380,90,'c([Fe(SCN)]²⁺)',RED,22)
    +line(234,105,526,105,INK,1.8)
    +word(380,139,'c(Fe³⁺) × c(SCN⁻)',INK,21)
    +word(209,112,'Q ＝',INK,19)
    +pill(380,194,341,48,`Q / K ＝ 1 / (${a} × ${b})`,INK,'#edf4f8',21)
    +arrow('M177 261H580',GREY,false,3.5)
    +pill(380,261,217,49,answer?direction:'平衡怎样移动？',TEAL,'#e4f6ee',19),
   metrics:[['刚改变时 Q / K',answer?q.toFixed(2):'待判断'],['平衡移动',answer?direction:'待判断'],['同温下的 K','不变']],
   title:'只增大一种浓度会怎样？',
   note:!answer?'浓度商的分子暂时不变，分母变为原来的几倍？先判断 Q 与 K 的大小，再比较新旧平衡的红色深浅。':!change?'两种游离离子浓度的乘积未变，Q 仍等于 K。尝试把一种离子的浓度加倍，同时把另一种减半。':change>0?'分母增大，Q 小于 K。正向反应占优势，红色配离子增多。平衡恢复时 Q 再次等于 K。':'分母减小，Q 大于 K。逆向反应占优势，红色配离子减少。平衡恢复时 Q 再次等于 K。'
  }
 }
})

register('usehydrolysis','从盐的水解到胶体和除油','332',[116,115,114,113],['盐类的水解','水解平衡的移动','氢氧化铁胶体','除污','油脂水解','碳酸钠','丁达尔现象'],{
 start:{salt:0,change:0,show:1},related:[[0,48],[4,93]],
 controls:[
  option('salt','观察一类盐的水解',['氯化铁','碳酸钠']),
  option('change','改变条件',['升温','稀释','增大\n产物浓度'],3),
  option('show','平衡移动方向',['先预测','核对结论'])
 ],
 help:[
  '第 115—116 页探究利用盐类水解制备胶体、净水和除污。本图比较制备氢氧化铁胶体与利用碳酸钠水溶液除油。铝盐净水另见悬浮物沉降演示。',
  '沿用第 113—114 页的教学模型。铁离子水解过程复杂，以总式表示。碳酸根分步水解，这里只突出第一步。稀释促进水解指水解的比例增大，产物离子的浓度还受体积影响。',
  '增大产物离子浓度是指在其余浓度暂时不变时，提高铁盐体系中 H⁺ 或碳酸钠体系中 OH⁻ 的浓度。图中每次只讨论一种改变带来的水解趋势，忽略其他反应。',
  '必修第一册第 48 页说明胶体的光散射。选择性必修 3 第 93 页说明油脂在碱性条件下水解得到甘油和高级脂肪酸盐。灰色说明框列出原理的应用，不能据单一条件预言胶体的稳定性或实际清洗效果。'
 ],
 scene({salt,change,show}){
  const reactant=salt?'CO₃²⁻':'Fe³⁺',product=salt?'OH⁻':'H⁺',compound=salt?'HCO₃⁻':'Fe(OH)₃'
  const promote=change<2,direction=promote?'向右移动':'向左移动'
  const stimulus=change===0?'升高温度':change===1?'加水稀释':'增大 c('+product+')'
  const tip=change===0?(salt?'温度升高有利于碳酸根水解。碱性环境还能促进油脂水解，生成高级脂肪酸盐和甘油。':'按教材模型，升温能促进 Fe³⁺ 水解。适宜条件下可形成氢氧化铁胶体，分散质微粒能使可见光散射。')
   :change===1?'稀释后盐的浓度降低，水解程度增大。已水解的比例增大，不能据此认定产物离子浓度也会增大。':`增加产物 ${product}，Q 增大，平衡向左移动。此时 ${reactant} 自身的水解程度减小。`
  const panel=salt?
   word(380,225,'碳酸根水解产生 OH⁻，使水溶液显碱性',INK,19)
    +pill(132,274,164,43,'油脂',AMBER,'#fff1e3',20)
    +arrow('M222 274H388',TEAL,false,3.7)+word(303,265,'碱性水解',TEAL,17)
    +pill(563,274,314,43,'高级脂肪酸盐 ＋ 甘油',TEAL,'#e4f7f0',19)
   :word(380,225,'适宜条件下生成的氢氧化铁形成胶体',INK,19)
    +pill(138,274,194,43,'可见光通过',BLUE,'#e7f2ff',19)
    +arrow('M245 274H389',TEAL,false,3.7)+word(315,265,'光散射',TEAL,17)
    +pill(564,274,311,43,'侧面可观察到光亮通路',TEAL,'#e4f7f0',19)
  return{
   eq:salt?'CO₃²⁻ ＋ H₂O ⇌ HCO₃⁻ ＋ OH⁻':'Fe³⁺ ＋ 3H₂O ⇌ Fe(OH)₃ ＋ 3H⁺',
   sub:salt?'以第一步水解为例　·　只判断水解平衡趋势':'用总式表示铁离子水解　·　只判断水解平衡趋势',
   image:word(380,28,stimulus,INK,20)
    +pill(125,100,221,65,reactant+' ＋ '+(salt?'':'3')+'H₂O',BLUE,'#e5f1fd',21)
    +pill(618,100,232,65,compound+' ＋ '+(salt?'':'3')+product,AMBER,'#fff0e4',21)
    +arrow('M251 84H473',show&&promote?TEAL:GREY,false,show&&promote?6:2.2)
    +arrow('M473 115H251',show&&!promote?TEAL:GREY,false,show&&!promote?6:2.2)
    +word(362,161,show?direction:'哪一方向占优势？',show?TEAL:GREY,19)
    +rect(12,183,736,129,'#f4f7fa',12)
    +panel,
   metrics:[['水解程度',show?(promote?'增大':'减小'):'待判断'],['水解生成的离子',product],['应用',salt?'除油':'制备胶体']],
   title:show?['升温怎样影响水解？','水解程度等于浓度吗？','多了产物会怎样？'][change]:'先依据平衡写出预测',
   note:show?tip:`找出方程式中的产物 ${product}。结合第 114 页条件变化的讨论，预测水解程度将增大还是减小。`
  }
 }
})

// 从课内问题进入模型。带数值的推导均保留适用条件与计量基准。
register('piston','活塞内外的热、功与焓变','311',[5,4,6,2],['体系与环境','内能','反应热','焓变','体积功','能量守恒'],{
 tip:'以活塞中的物质为体系。让气体膨胀或收缩，再检验吸热时内能能否下降。',
 start:{q:200,v:3},time:timeline('体积与能量变化进度',5,4),
 controls:[slider('q','全程热量 Q',-500,500,50,v=>signed(v,0)+' J'),slider('v','全程体积变化',-4,4,1,v=>signed(v,0)+' L')],
 help:['假设活塞无摩擦，外压和体系压强均为 100 kPa，全程仅做体积功。热量和体积变化供计算练习，按相同进度插值。未指定具体反应，活塞位移只示意方向。','以体系为参照，吸热和环境做功取正。1 kPa·L 等于 1 J，恒压下 W＝−pΔV，ΔU＝Q＋W，ΔH＝ΔU＋pΔV。若还有电功等其他功，就不能由此推出 ΔH＝Qₚ。'],
 scene({q,v},t){
  t=Math.round(t*1000)/1000
  const energy=x=>signed(x,2).replace(/\.?0+$/,"")||"0"
  const y=130-v*t*19,w=-v*100,u=q+w
  const box=(i,k,n,c)=>word(391,55+i*78,k,c,20,'start')+line(602,24+i*78,602,59+i*78,GREY,1.8)
    +rect(602+Math.min(0,n*.155),40+i*78,Math.abs(n*.155),16,c,5)+word(602,76+i*78,energy(n)+' J',c,17)
  return {eq:'ΔU ＝ Q ＋ W　　 ΔH ＝ ΔU ＋ pΔV',sub:'等压 100 kPa　·　只有体积功　·　以活塞内物质为体系',
   image:rect(70,y,229,278-y,grad('water'),1)+path('M69 35V279H300V35',GREY,4)+rect(175,8,19,y-8,grad('metal'),1)+rect(67,y-15,235,16,grad('metal'),3,GREY)
   +line(53,130,314,130,GREY,1.8,dash)+word(10,117,'初位',GREY,17,'start')
   +word(185,264,'体系',TEAL,21)+word(258,26,'环境',GREY,18)
   +(q?arrow(q>0?'M10 233H141':'M141 233H10',AMBER,false,5)+word(26,215,'Q',AMBER):'')
   +(v?arrow(v>0?'M338 185V44':'M338 44V185',BLUE,false,5)+word(338,216,v>0?'膨胀':'收缩',BLUE,18):word(338,191,'定容',GREY,18))
   +box(0,'Q',q*t,AMBER)+box(1,'W',w*t,BLUE)+box(2,'ΔU',u*t,TEAL)
   +pill(550,287,384,44,'ΔH ＝ ΔU ＋ pΔV ＝ '+energy(q*t)+' J',TEAL,'#e5f5ee',20),
   metrics:[['累计吸放热 Q',energy(q*t)+' J'],['累计体积功 W',energy(w*t)+' J'],['内能变化 ΔU',energy(u*t)+' J']],
   phase:Math.round(100*t)+'%',title:v>0?'体系做功，W 取负值':v?'环境做功，W 取正值':'无体积变化，W 为零',
   note:'播放或拖动进度。全程 ΔU ＝ '+signed(q,0)+' ＋（'+signed(w,0)+'）＝ '+signed(u,0)+' J。'+(q>0&&u<0?'对外做功超过吸热量，体系的内能下降。':'两条色带方向相反时热与功部分或全部抵消。')}
 }
})

register('stoichheat','方程式系数与一次反应的热量','311',[7,6,8,10],['热化学方程式','每摩尔反应','反应焓变','物态','计量数'],{
 tip:'保持反应实际消耗的氢气量不变，先将方程式加倍，再改变水的物态，比较两次操作的影响。',
 start:{twice:0,gas:0,n:2},
 controls:[option('twice','方程式中的氢气系数',['1','2']),option('gas','水的最终状态',['液态','气态']),slider('n','实际消耗氢气',.5,4,.5,v=>v.toFixed(1)+' mol')],
 help:['使用第 6—8 页的氢气燃烧数据。等压、只做体积功，初终温度均为 298 K，氧气足量。实际反应热 Qₚ 用 kJ 表示。','图中反应进度 ξ 等于消耗氢气的物质的量除以方程式中氢气的计量数。用同一反应进度定义反应焓变，单位 kJ·mol⁻¹。水蒸气与液态水的摩尔焓差为 44.0 kJ·mol⁻¹。'],
 scene({twice,gas,n}){
  const k=twice+1,h=gas?241.8:285.8,r=n/k
  const tile=(x,label,value,c,bg)=>rect(x-105,30,210,83,bg)+word(x,58,label,GREY,18)+word(x,94,value,c,23)
  const row=(i,v,c)=>word(21,184+i*60,'生成'+(i?'水蒸气':'液态水'),i===gas?c:GREY,18,'start')+rect(150,165+i*60,v*n*.4,25,i===gas?c:'#cadae4',4)+word(737,185+i*60,(v*n).toFixed(1)+' kJ',i===gas?c:GREY,22,'end')
  return {eq:(twice?'2H₂(g) ＋ O₂(g) → 2':'H₂(g) ＋ ½O₂(g) → ')+'H₂O('+(gas?'g':'l')+')',sub:'298 K　·　101 kPa　·　ΔH ＝ −'+(k*h).toFixed(1)+' kJ·mol⁻¹',
   image:tile(118,'消耗的 H₂',n.toFixed(1)+' mol',BLUE,'#e8f1fb')+word(248,79,'÷',INK,27)+tile(380,'H₂ 的计量数',k,INK,'#edf3f6')+word(511,79,'＝',INK,25)+tile(642,'反应进度 ξ',r.toFixed(2)+' mol',TEAL,'#e5f5ee')
    +word(378,147,'消耗相同量 H₂ 时的放热量',INK,19)+row(0,285.8,TEAL)+row(1,241.8,AMBER)+word(380,300,'两种终态相差 '+(44*n).toFixed(1)+' kJ',INK,21),
   metrics:[['本次 Qₚ','−'+(n*h).toFixed(1)+' kJ'],['消耗氧气',(n/2).toFixed(2)+' mol'],['生成水',n.toFixed(1)+' mol']],
   title:'方程式加倍会多放热吗？',note:'系数加倍后，ΔH 的绝对值加倍，反应进度减半，Qₚ＝ξΔH 不变。若水蒸气凝结成液体，还会释放热量。'}
 }
})

register('interface','金属与溶液界面怎样产生电势差','312',[15,16,14,13],['铜锌原电池','半反应','溶解与沉积','电极电势','盐桥','电极反应'],{
 tip:'先比较两块金属与溶液接触时的动态平衡，再接通内外电路，观察电子移入和移出的影响。',
 start:{connected:0,focus:0},
 controls:[option('connected','界面状态',['分别平衡','接通回路']),option('focus','放大观察',['锌电极','铜电极'])],
 help:['参照第 15、16 页模型。金属表面的溶解和沉积同时存在，相反过程速率相等时没有净变化。感应电荷符号只表示教材所示相对分布，不用于确定实际电势的正负或数值。','接通时假设盐桥畅通，两半电池处于教材条件。电子经金属导线移动，溶液靠离子迁移导电。界面箭头粗细仅比较同一界面的两种变化趋势，省略配位、水合层与旁观离子。'],
 scene({connected,focus}){
  const m=focus?'Cu':'Zn',ion=m+'²⁺',c=focus?AMBER:BLUE,k=connected?(focus?-1:1):0
  const half=(i,x)=>pill(x,44,144,50,i?'铜极':'锌极',i?AMBER:BLUE,focus===i?'#dcebf5':'#f1f5f8')
  const net=k===0?'没有净变化':k>0?'锌净溶解':'铜净沉积'
  return {eq:m+' ⇌ '+ion+' ＋ 2e⁻',sub:'界面放大示意　·　两种相反变化同时发生　·　粗箭头代表相对较快',
   image:half(0,113)+half(1,647)+(connected?arrow('M185 44H574',TEAL,false,4)+word(380,29,'电子经导线由锌极移向铜极',TEAL,18):line(185,44,314,44,GREY,3)+line(446,44,575,44,GREY,3)+word(380,50,'断开',GREY,19))
    +rect(24,89,344,170,grad(focus?'cu':'zn'))+rect(368,89,366,170,grad(focus?'blue':'water'))
    +word(94,121,m+' 片',INK,20)+word(642,121,m+'SO₄ 溶液',INK,20)
    +list(focus?2:3,i=>{const y=(focus?[111,242]:[111,186,242])[i];return circle(344,y,14,'#f7fbff')+word(344,y+6,'−',INK,22)+circle(396,y,14,'#f7fbff')+word(396,y+6,'＋',INK,17)})
    +word(191,162,m,c,24)+word(560,162,ion,c,24)+word(188,222,'溶解',BLUE,18)+word(569,222,'沉积',AMBER,18)
    +arrow('M240 156H520',BLUE,false,5+k*3)+arrow('M520 216H240',AMBER,false,5-k*3)
    +word(376,302,connected?(focus?'Cu²⁺ ＋ 2e⁻ → Cu':'Zn → Zn²⁺ ＋ 2e⁻'):'溶解速率 ＝ 沉积速率',TEAL,23),
   metrics:[['界面净变化',net],['外电路电子',!connected?'无持续流动':focus?'移入铜片':'移出锌片'],['回路',connected?'导线和盐桥畅通':'外电路断开']],
   title:connected?'平衡为什么被打破？':'平衡时还有粒子交换吗？',note:connected?(focus?'电子由导线移入铜极，铜离子得到电子，铜的沉积占优势。':'锌极失去的电子沿导线移走，锌的溶解占优势。锌离子进入溶液，盐桥中的阴离子向锌极一侧迁移。'):'两种相反过程等速进行。教材用锌原子较易失电子说明两种金属与各自溶液间电势差不同。'}
 }
})


register('drycell','锌锰干电池的两种结构','312',[16,17],['锌锰干电池','化学电源','一次电池','二氧化锰','电极材料'],{
 tip:'先从剖面找出锌和二氧化锰，再分别标明导电材料、离子导体和发生氧化的部位。',
 start:{alkali:0,part:0},controls:[option('alkali','电解质环境',['酸性','碱性']),option('part','剖面定位',['负极','正极区','电解质'])],
 help:['剖面只画出主要部件，同心圆从电池横截面观察。酸性电池的锌筒在外层，中心为石墨棒。碱性电池的锌粉位于中心区，二氧化锰与石墨在外侧。','酸性电池采用第 17 页的一种正极反应解释。该页指出关于正极反应仍有争议。电解质指固定化的溶液，简图省略集电部件、密封材料和电解质在多孔物质中的分布。'],
 scene({alkali:a,part:p}){
  const labels=a?['锌粉','二氧化锰与石墨','KOH 溶液']:['锌筒','二氧化锰与炭黑','NH₄Cl、ZnCl₂ 溶液']
  const notes=a?['锌粉提供电子。与酸性电池相比，负极从外侧移到内部，生成的含锌物质变为 ZnO。','二氧化锰得到电子后形成 MnOOH。石墨有助于传导电子，锰元素由＋4 价变为＋3 价。','KOH 溶液提供离子导电通道。两极反应相加后，OH⁻ 可完全抵消。']:['锌筒既是容器又会参与反应，放电时锌失去电子进入电解质。','中心石墨棒起导电作用。第 17 页列出一种解释，正极反应的具体表示仍有不同观点。','淀粉糊使电解质溶液固定，电池内部仍有水和可移动的离子。']
  const eq=a?['Zn ＋ 2OH⁻ → ZnO ＋ H₂O ＋ 2e⁻','2MnO₂ ＋ 2H₂O ＋ 2e⁻ → 2MnOOH ＋ 2OH⁻','Zn ＋ 2MnO₂ ＋ H₂O → ZnO ＋ 2MnOOH']:['Zn → Zn²⁺ ＋ 2e⁻','2MnO₂ ＋ 2NH₄⁺ ＋ 2e⁻ → Mn₂O₃ ＋ 2NH₃ ＋ H₂O','电解质　NH₄Cl 与 ZnCl₂ 的混合溶液']
  const colors=[BLUE,INK,TEAL],r=a?[56,109,32]:[121,63,91],vert=[-38,0,22],y=[58,152,246]
  const leadx=156+Math.sqrt(r[p]**2-vert[p]**2),leady=151+vert[p]
  return {eq:eq[p],sub:(!a&&p===1?'正极反应的一种解释':p===2?(a?'两极反应相加':'电解质固定在糊状物中'):p?'正极反应':'负极反应')+'　·　横截面示意',
   image:circle(156,151,132,grad('metal'),GREY)+circle(156,151,a?125:105,a?INK:'#bce7e0')+circle(156,151,a?86:76,a?'#f8f7de':INK)+circle(156,151,a?80:21,a?'#bce7e0':'#647080')
    +(a?list(25,i=>{const a=i*2.4,r=Math.sqrt(i)*14;return circle(156+Math.cos(a)*r,151+Math.sin(a)*r,7,'#91aabf','#617993')}):word(156,159,'C','#fff',21))
    +word(156,309,a?'锌粉在内侧':'锌筒在外侧',INK,19)
    +path('M'+leadx+' '+leady+'H302L350 '+y[p]+'H381',colors[p],3)+dot(leadx,leady,colors[p])
    +list(3,i=>rect(381,y[i]-36,357,75,i===p?'#e2f3ef':'#f0f4f7',11,i===p?colors[i]:'none',2.5)+word(404,y[i]-8,['负极反应物','正极区混合物','电解质'][i],GREY,17,'start')+word(404,y[i]+22,labels[i],colors[i],21,'start')),
   metrics:[['负极',a?'锌粉':'锌筒'],['正极反应物之一','MnO₂'],['电池类别','一次电池']],
   title:['锌在哪里失去电子？','谁得到电子？','干电池里有没有水？'][p],note:notes[p]}
 }
})

const dischargeRows=[
 ['熔融 NaCl','石墨','铁','Cl⁻','Na⁺','2Cl⁻ → Cl₂ ＋ 2e⁻','2Na⁺ ＋ 2e⁻ → 2Na','Cl₂','Na','熔盐里没有水，阴极得到钠。换成水溶液后，Na⁺ 仍会向阴极迁移，再判断它会不会放电。'],
 ['饱和食盐水','石墨','石墨','Cl⁻、OH⁻','Na⁺、H⁺','2Cl⁻ → Cl₂ ＋ 2e⁻','2H₂O ＋ 2e⁻ → H₂ ＋ 2OH⁻','Cl₂','H₂','浓食盐水和石墨阳极条件下主要析出氯气。阴极区发生还原，生成氢气并使局部碱性增强。'],
 ['CuSO₄ 溶液','石墨','石墨','SO₄²⁻、OH⁻','Cu²⁺、H⁺','2H₂O → O₂ ＋ 4H⁺ ＋ 4e⁻','Cu²⁺ ＋ 2e⁻ → Cu','O₂','Cu','铜离子充足时阴极析出铜。惰性阳极上水被氧化，硫酸根一般不放电。两式相加前须将阴极反应加倍。'],
 ['CuSO₄ 溶液','铜','石墨','金属 Cu 参与','Cu²⁺、H⁺','Cu → Cu²⁺ ＋ 2e⁻','Cu²⁺ ＋ 2e⁻ → Cu','Cu²⁺','Cu','换成铜阳极，铜自身优先失去电子。阳极溶解的铜和阴极析出的铜物质的量相等。']
]
register('discharge','离子迁移与电极放电','313',[26,23,24,25,27,29,30],['离子放电顺序','阳极','阴极','电解','饱和食盐水','熔融氯化钠','电极材料'],{
 tip:'对比熔盐和水溶液，再只替换硫酸铜溶液中的阳极。分清迁移到电极附近与发生电极反应的区别。',
 start:{salt:1,answer:0},flow:true,controls:[option('salt','电解质与阳极',['熔盐 · 石墨','浓盐水 · 石墨','铜盐 · 石墨','铜盐 · 铜'],2),option('answer','推理进度',['看候选物','核对产物'])],
 help:['按教材的通电初期主产物作定性比较。实际产物受电极材料、过电位、浓度等影响，模型不定量计算这些因素。水溶液中 H⁺、OH⁻ 的得失电子可结合水的电离写成水参与的净电极反应。','电极附近的离子迁移方向不等于放电顺序。图中列出主要竞争物种，未画出隔膜及产物处理装置。教材第 26 页给出一般顺序，具体反应还与浓度和电极材料有关。','熔盐和浓盐水见第 23—27 页。铜阳极见第 29—30 页，改用石墨作阳极是用于比较的推演。图示只作原理分析。'],
 scene({salt:s,answer:a}){
  const [name,an,ca,ions1,ions2,re1,re2,p1,p2,note]=dischargeRows[s]
  const electrode=(x,m)=>rect(x-24,84,48,130,m==='铜'?grad('cu'):m==='铁'?grad('metal'):'#425667',5)+word(x+(x<380?48:-48),72,m,INK,19)
  return {eq:name+'　·　阳极用'+an+'，阴极用'+ca,sub:'通电初期　·　先判断电子得失，再结合电极材料、溶液组成分析主反应',
    image:dcWire()+bath(23,126,714,120,s>=2?grad('blue'):s?grad('water'):'#fbe7be')+electrode(160,an)+electrode(600,ca)
    +word(68,102,'阳极 ＋',AMBER,19)+word(691,102,'阴极 −',TEAL,19)
    +word(280,165,ions1,AMBER,20)+word(480,165,ions2,TEAL,20)
    +(s===3?arrow('M187 194H323',AMBER):arrow('M323 194H187',AMBER))+arrow('M437 194H573',TEAL)
    +word(81,177,a?p1:'？',AMBER,23)+word(679,177,a?p2:'？',TEAL,23)
    +word(190,291,a?re1:'谁先失去电子？',AMBER,19)+line(380,257,380,312)+word(570,291,a?re2:'谁先得到电子？',TEAL,19),
    metrics:[['阳极主要产物',a?p1:'待判断'],['阴极主要产物',a?p2:'待判断'],[s===3?'能量作用':'能量转化',s===3?'电能驱动铜迁移':'电能 → 化学能']],
    title:a?'迁移的离子都放电吗？':'谁会参加电极反应？',note:a?note:'先判断是否有水参与竞争，再检查阳极自身能否失电子。选择“核对产物”，对照两个电极反应。'}
 }
})

register('film','铁铆钉和铁碳微电池的腐蚀','314',[35,34,36,39],['吸氧腐蚀','析氢腐蚀','电化学腐蚀','微电解','金属腐蚀','工业废水'],{
 tip:'改变水膜的酸度，在铁铆钉、钢铁和铁碳微电解中找出相同的负极过程与不同的正极反应物。',
 start:{pair:0,acid:0},flow:true,controls:[option('pair','金属接触情境',['铁铆钉','钢铁','微电解']),option('acid','水膜或水溶液',['含氧近中性','酸度较高'])],
 help:['第 35 页铜板上的铁铆钉、第 36 页钢铁中的铁与碳、第 39 页处理废水的铁屑与碳，都可以形成微小电池。图中分开表示两个接触区域。','对比两种主导正极过程，假设酸度较高时以析氢为主。实际还与氧气含量和表面条件有关。图中示意电子方向和物质变化，未给出真实速率或污染物去除率。'],
 scene({pair:p,acid:a}){
  const n=p===0?'铜板':p===1?'钢铁中的碳':'铁屑中的碳'
  return {eq:a?'Fe ＋ 2H⁺ → Fe²⁺ ＋ H₂↑':'2Fe ＋ O₂ ＋ 2H₂O → 2Fe(OH)₂',sub:['铜板上的铁铆钉','钢铁表面的微小原电池','铁碳微电池处理工业废水'][p]+'　·　按主要电极反应分析',
   image:bath(34,45,692,146,a?'#f9e8da':grad('water'))
    +rect(34,183,346,62,grad('metal'),5,GREY)+rect(380,183,346,62,p?'#354d61':grad('cu'),5,GREY)
    +word(152,221,p?'铁':'铁铆钉',INK,22)+word(585,221,n,p?'white':INK,22)
    +arrow('M237 215H498',TEAL,true,5)+pill(367,214,61,36,'e⁻',TEAL,'white')
    +word(379,30,p===2?'废水充当离子导体':'水膜充当离子导体',GREY,18)
    +arrow('M172 180V103',AMBER,true,4)+word(172,89,'Fe²⁺',AMBER,24)
    +arrow('M464 98V178',BLUE,true,4)+word(464,84,a?'H⁺':'O₂ ＋ H₂O',BLUE,21)
    +arrow('M606 179V101',TEAL,true,4)+word(606,87,a?'H₂':'OH⁻',TEAL,22)
    +(a?list(4,i=>circle(641+12*(i%2),164-i*26,5+i,'#ffffffda',BLUE)):'')
    +word(196,292,'负极　Fe → Fe²⁺ ＋ 2e⁻',AMBER,20)+word(560,292,'正极　'+(a?'2H⁺ ＋ 2e⁻ → H₂↑':'O₂ ＋ 2H₂O ＋ 4e⁻ → 4OH⁻'),TEAL,19),
   metrics:[['主导过程',a?'析氢腐蚀':'吸氧腐蚀'],['电子接受者',a?'H⁺':'O₂'],['铁先转化为','Fe²⁺']],
   title:p===2?'为什么能处理部分污染物？':a?'气泡主要在哪一侧？':'铁锈会直接生成吗？',
   note:p===2?'铁和碳分别作为负极材料和正极材料。新生成的电极反应产物可与某些污染物发生氧化还原反应。':a?'铁失去电子，正极区的 H⁺ 得到电子，形成氢气。H⁺ 浓度和溶解氧含量会影响实际主导过程。':'铁先失去电子生成 Fe²⁺，再与 OH⁻ 结合。生成的 Fe(OH)₂ 还可被氧化，随后逐步形成铁锈。'}
 }
})


function padModel(t,rate,loss){
 const duration=rate?1/rate:0,active=Math.min(t,duration)
 return {energy:rate*active,temp:rate/loss*(1-Math.exp(-loss*active))*Math.exp(-loss*(t-active)),duration}
}
register('warmer','保暖贴的透氧速率与散热','314',[38,35,36],['保暖贴','吸氧腐蚀','反应速率','微小电池','微孔透气膜','铁粉'],{
 tip:'固定铁粉总量，只改变透氧速率或散热快慢，比较温升峰值、发热时长和累计放热量。',
 start:{speed:1,loss:0},time:timeline('相对时间',10,5),
 controls:[option('speed','包装与供氧',['隔绝氧气','缓慢透氧','较快透氧']),option('loss','散热条件',['保温较好','散热较快'])],
 help:['第 38 页说明透气膜调节供氧速率，蛭石起保温作用。铁粉、活性炭和盐溶液可组成微小电池，铁氧化时放热。','假设只受供氧速率限制，铁足量时单位时间的放热量恒定，铁耗尽后停止。散热功率与温升成正比。把铁完全反应的总放热量与绝热温升分别定为 1，曲线只反映模型趋势。','横轴是相对时间，不能换算成使用小时数。教材所列温度属于具体产品，图中的归一化温升不能转换成皮肤接触温度。'],
 scene({speed:s,loss:l},u){
  const rate=[0,.25,.65][s],loss=l?.95:.35,t=u*5,{duration:d,temp,energy}=padModel(t,rate,loss)
  const X=t=>60+87*t,Y=v=>260-v*224
  const plot=(r,c,w,extra)=>path(curve(a=>[X(a*5),Y(padModel(a*5,r,loss).temp)]),c,w,'none',extra)
  return {eq:'升温时，单位时间放热量大于散热量',sub:'相同铁粉总量　·　相对单位的热量收支模型　·　灰虚线对照另一透氧速率',
   image:list(5,i=>line(60,Y(i/4),495,Y(i/4))+word(48,Y(i/4)+6,(i/4).toFixed(2),GREY,16,'end'))
   +list(6,i=>word(X(i),283,i,GREY,16))+word(60,24,'相对温升',INK,18,'start')+word(278,311,'相对时间',INK,18)
   +plot(s===1?.65:.25,'#8ba2af',3,dash)+plot(rate,TEAL,4,'')+line(X(t),Y(temp),X(t),260,TEAL,2,dash)+dot(X(t),Y(temp))
   +line(526,19,526,299)+word(645,35,'反应物和供氧',INK,19)+rect(549,99,190,102,'#f7e7d1',10,AMBER)
   +list(15,i=>circle(571+i%5*36,119+Math.floor(i/5)*30,10,(i+.5)/15<energy?'#a44b2b':'#788b9f'))
   +list(s?5:1,i=>line(545+(s?40*i:0),95,545+(s?40*i:0)+(s===1?36:s===2?27:200),95,GREY,6))
   +(s?list(s,i=>arrow('M'+(s===1?623:578+80*i)+' 51V83',BLUE,false,4))+word(698,72,'O₂',BLUE,18):word(645,73,'无氧进入',GREY,18))
   +word(645,235,'已反应铁粉的比例',GREY,17)+rect(555,257,180,16,'#e8eef1')+rect(555,257,energy*180,16,AMBER),
   metrics:[['累计放热比例',Math.round(100*energy)+'%'],['相对温升',temp.toFixed(3)],['相对发热时长',s?d.toFixed(2):'未启动']],
   phase:s?t<d?'氧化放热':'余热散失':'未反应',title:s?'加快供氧能多放热吗？':'为什么需要密封外包装？',
   note:s?'铁总量相同，完全反应时的累计放热量相同。供氧更快会缩短发热时间。固定供氧再改变保温条件，观察峰值。':'缺少氧气，模型中的吸氧腐蚀停止。包装内的微孔膜负责控制氧气进入，保温材料则会减慢散热。'}
 }
})

register('power','航天器燃料电池的水与电解质','31P',[43,41,42,44,19],['电池设计','培根型','质子交换膜','燃料电池','电解质循环','冷凝'],{
 tip:'选一种离子导体，把气体出口、水回收位置和电极材料配对，再判断还需处理哪些电解质问题。',
 start:{mem:0,outlet:1,cycle:0},controls:[option('mem','离子导体',['KOH 溶液','质子交换膜']),option('outlet','选择回收产物水的位置',['氢气侧','氧气侧']),option('cycle','液态电解质循环设备',['未配备','配备'])],
 help:['第 42—44 页介绍教材中的培根型电池和质子交换膜电池。碱性体系在负极生成水，正极消耗部分水。质子交换膜电池在正极生成水。','本图只追踪净生成水的回收路径，忽略湿度、混合气和双向水迁移。固体膜没有需浓缩的游离电解质溶液，实际电池仍需水管理和热管理。长期供电还需补充燃料。'],
 scene({mem:m,outlet:o,cycle:c}){
  const ok=m===o,good=m||c,x=o?622:138
  return {eq:'2H₂ ＋ O₂ → 2H₂O　　化学能转化为电能',sub:m?'质子交换膜氢氧燃料电池　·　酸性环境':'培根型碱性氢氧燃料电池　·　教材所示工作温度 200 ℃',
   image:pill(380,30,216,45,'向用电设备供电',INK,'#e8f1f9')+path('M248 96V30H272M512 96V30H488',GREY,3)
    +rect(242,78,276,117,m?'#eee9f9':grad('water'),7)+rect(213,72,47,129,grad('metal'))+rect(500,72,47,129,grad('metal'))
    +word(237,141,'−',INK,27)+word(524,141,'＋',INK,24)
    +word(380,112,m?'固体膜':'KOH 溶液',INK,20)+arrow(m?'M285 139H475':'M475 139H285',m?VIOLET:BLUE,false,4)
    +word(380,177,m?'H⁺ 向右':'OH⁻ 向左',INK,20)
    +arrow('M32 99H212',AMBER,false,4)+word(124,82,'H₂',AMBER,23)+arrow('M728 99H548',TEAL,false,4)+word(636,82,'O₂',TEAL,23)
    +arrow(m?'M548 160H622V203':'M212 160H138V203',BLUE,false,4)
    +word(m?659:99,166,'水',BLUE,20)
    +pill(x,234,212,53,m?'排水回收':'冷凝回收',ok?TEAL:AMBER,ok?'#e1f4ed':'#fff0dc')
    +(!m&&c?path('M296 196V246H462V196',TEAL,3)+arrow('M462 245V198',TEAL,false,3)+pill(379,245,138,41,'浓缩循环'):word(380,251,m?'无液态电解质':'未设循环泵',GREY,18))
    +word(380,303,ok?'回收位置与产水侧一致':'回收位置与产水侧不符',ok?TEAL:AMBER,21),
   metrics:[['产水位置',m?'正极 · 氧气侧':'负极 · 氢气侧'],['教材电极示例',m?'碳载铂':'镍电极'],['溶液稀释问题',good?m?'无此溶液':'可循环处理':'需解决']],
   title:!ok?'水从哪一侧流出？':m?'该循环设备还有何用？':'如何避免电解液被稀释？',
   note:!ok?'先从电极反应中找水的生成位置。切换回收装置一侧，使箭头与装置对应。':m?'膜传导 H⁺，在正极生成水并排出。此处无需 KOH 浓缩循环装置，若选配也不接入电池。':'氢气侧出口可冷凝回收水。碱性电解液还可能被稀释或因吸收 CO₂ 而变质，循环系统有利于浓缩和更换。'}
 }
})

register('orbitcell','飞船进出阴影区时的供电','31P',[44,41,30],['神舟','镍镉蓄电池','太阳能电池','充放电','氧化还原反应','电化学储能'],{
 tip:'先根据光照判断能量流向，再从镉、镍的价态变化核对充放电反应，看哪一极反应属于还原。',
 start:{dark:0,pole:1},controls:[option('dark','飞船所在区域',['光照区','阴影区']),option('pole','观察极板',['镉极','镍极'])],flow:true,
 help:['按第 44 页介绍的“神舟”轨道舱与推进舱供电方案演示，返回舱的银锌蓄电池另计。图中箭头表示能量供给关系，不表示外电路中电子的移动方向。','正、负极沿用放电时的命名。充电时镉极接电源负极，发生还原反应。NiOOH 中镍为＋3 价，Ni(OH)₂ 中镍为＋2 价。此图只作工作原理分析。'],
 scene({dark:d,pole:p}){
  const red=d===p,a=p?'2Ni(OH)₂ ＋ 2OH⁻':'Cd(OH)₂ ＋ 2e⁻',b=p?'2NiOOH ＋ 2H₂O ＋ 2e⁻':'Cd ＋ 2OH⁻'
  const from=p?2:0,to=p?3:2,ox=(p?d:!d)?[to,from]:[from,to]
  return {eq:d?b+' → '+a:a+' → '+b,sub:'教材中的“神舟”轨道舱与推进舱　·　箭头表示能量传递',
   image:rect(12,10,736,180,d?'#e1e9f2':'#fff5db',16)+circle(66,58,28,d?'#87a1b4':'#efb844')
    +list(12,i=>rect(115+39*(i%4),39+28*Math.floor(i/4),37,26,d?'#91a7b7':'#376695',3))
    +word(193,158,'太阳能电池阵',INK,19)+rect(317,86,147,76,INK,9)+rect(464,109,9,30,GREY)
    +word(390,117,'镍镉电池','#fff',19)+word(390,146,d?'放电':'充电','#fff',19)
    +rect(558,48,144,90,'#fff',10,GREY)+word(630,99,'用电设备',INK,21)
    +(d?arrow('M474 123H556',TEAL,true,5):arrow('M269 62H556',TEAL,true,5)+arrow('M269 98H315',TEAL,true,5))
    +pill(163,253,225,62,(p?'Ni':'Cd')+'　'+signed(ox[0],0)+' 价',BLUE,'#e7f0f9',22)
    +pill(597,253,225,62,(p?'Ni':'Cd')+'　'+signed(ox[1],0)+' 价',TEAL,'#e1f4ed',22)
    +arrow('M276 255H483',INK,false,4)+word(380,236,red?'得到电子':'失去电子',INK,19),
   metrics:[['电池状态',d?'放电':'充电'],['观察对象',p?'镍极 · 正极':'镉极 · 负极'],['反应类型',red?'还原反应':'氧化反应']],
   title:d?'阴影区的电从哪里来？':'光照时怎样储存能量？',
   note:d?'镍镉电池向用电设备供电。镉极发生氧化，镍极发生还原。对照进入光照区时的反应，看电子移到等号的哪一边。':'太阳能电池阵向设备供电，同时给镍镉电池充电。镉极发生还原，镍极发生氧化，电能转化为化学能。'}
 }
})

register('sabatier','萨巴蒂尔反应的焓变推导','31P',[45,46,8,9],['萨巴蒂尔反应','氧气再生','盖斯定律','甲烷','焓变计算','水蒸气'],{
 tip:'通过调整氢气燃烧反应的倍数和甲烷燃烧反应的方向，使氧气全部抵消，核对水的物态。',
 start:{amount:2,reverse:0},controls:[option('amount','氢气燃烧方程式倍数',['1 倍','2 倍','4 倍']),option('reverse','甲烷燃烧方程式',['正向','逆向'])],
 help:['采用第 45 页给出生成气态水的两条反应焓变，沿用第 8 页未特别注明的 298 K 和 101 kPa。不能直接当作实际反应器温度下的焓变数据。','每次都按当前选定方程式相加，得到的数值属于当前总反应。只有反应物、产物、聚集状态和计量数都与目标相符，才能据此得到目标焓变。'],
 scene({amount:a,reverse:r}){
  const k=2**a,j=r?-1:1,A=-241.8*k,B=-802.3*j,ok=k===4&&r
  const counts=[-k,-k/2-2*j,-j,j,k+2*j],mol=['H₂','O₂','CH₄','CO₂','H₂O']
  const side=sign=>counts.map((n,i)=>sign*n>0?(Math.abs(n)===1?'':Math.abs(n)===.5?'½':Math.abs(n))+mol[i]:'').filter(Boolean).join(' ＋ ')
  const row=(i,label,h,c,bg)=>rect(15,22+82*i,730,65,bg,10)+word(36,62+82*i,label,c,21,'start')+word(720,62+82*i,signed(h),c,22,'end')
  return {eq:'目标　CO₂(g) ＋ 4H₂(g) → CH₄(g) ＋ 2H₂O(g)',sub:'各物质均为气态　·　ΔH 的单位为 kJ·mol⁻¹　·　按教材给定数据推算',
   image:row(0,(k===1?'':k)+'H₂ ＋ '+(k===1?'½':k===2?'':'2')+'O₂ → '+(k===1?'':k)+'H₂O',A,BLUE,'#e8f1fb')
    +row(1,r?'CO₂ ＋ 2H₂O → CH₄ ＋ 2O₂':'CH₄ ＋ 2O₂ → CO₂ ＋ 2H₂O',B,AMBER,'#fff0de')
    +line(28,187,730,187,GREY,2)+word(37,222,'合并同类物质后',GREY,18,'start')
    +rect(15,237,730,65,ok?'#dff5ed':'#edf3f7')+word(36,276,side(-1)+' → '+side(1),ok?TEAL:INK,21,'start')+word(720,276,signed(A+B),ok?TEAL:INK,22,'end'),
   metrics:[['当前总反应 ΔH',signed(A+B)],['氧气净变化',signed(counts[1])+' mol'],['与目标比较',ok?'完全一致':'仍需调整']],
   title:ok?'为什么要核对水的物态？':r?'怎样使氧气抵消？':'甲烷在哪一侧？',
   note:ok?'氢气燃烧生成 4 mol 气态水，另一步消耗 2 mol。总反应净生成 2 mol 水蒸气，放热 164.9 kJ。':r?'逆写的反应提供 2 mol 氧气。应调整氢气燃烧的倍数使氧气恰好抵消。':'目标是生成甲烷。试着逆写甲烷的燃烧反应，使甲烷成为产物并将对应焓变改号。'}
 }
})


register('dissolve','溶解吸热也能自发进行吗','321',[53,52,54,56],['溶解','热效应','自发过程','熵','反应方向','无序程度'],{
 tip:'让相同数量的示意微粒从晶体分散到水中，分别比较吸热、放热和热效应很小的溶解过程。',
 start:{solute:0},time:timeline('溶解进度',6,4),
 controls:[option('solute','固体溶质',['硝酸铵','氢氧化钠','氯化钠','蔗糖'],2)],
 help:['第 53 页用四种固体的溶解比较热效应。假定水足量、混合后不饱和。图示不代表实际溶解速率或特定浓度下的溶解热。','离子化合物用两种颜色表示阴、阳离子。蔗糖作为分子分散。仅讨论溶质微粒分布的变化，未画出水合与水分子重排，不能由图中粒子分布直接计算整个体系的熵变。'],
 scene({solute:s},t){
  const labels=[['NH₄⁺','NO₃⁻'],['Na⁺','OH⁻'],['Na⁺','Cl⁻'],['蔗糖']][s],salt=s!==3
  const heat=['吸热','放热','热效应很小','热效应很小'][s],n=salt?24:12
  return {eq:['NH₄NO₃(s) → NH₄⁺(aq) ＋ NO₃⁻(aq)','NaOH(s) → Na⁺(aq) ＋ OH⁻(aq)','NaCl(s) → Na⁺(aq) ＋ Cl⁻(aq)','C₁₂H₂₂O₁₁(s) → C₁₂H₂₂O₁₁(aq)'][s],
   sub:'足量水中　·　只画溶质微粒　·　不按真实时间和粒径绘制',
   image:bath(18,53,448,221)+list(n,i=>{
    const j=i,x=i%(salt?6:4),y=Math.floor(i/(salt?6:4)),a=ease(t)
    return circle(blend(239+(x-(salt?2.5:1.5))*(salt?30:42),(salt?54:84)+x*(salt?72:102)+9*Math.sin(5*i),a),blend((salt?157:166)+y*(salt?30:42),salt?89+Math.floor(j/6)*49+9*Math.cos(i):91+y*68+8*Math.cos(i),a),salt?14:20,salt?(x+y)%2?AMBER:BLUE:VIOLET,'#fff',2)
   })+labels.map((name,i)=>circle(141+i*159+(salt?0:62),302,10,salt?i?AMBER:BLUE:VIOLET)+word(159+i*159+(salt?0:62),309,name,INK,18,'start')).join('')
   +word(614,43,'溶解的热效应',INK,20)+pill(614,101,230,61,'环境',GREY,'#edf2f7',19)
   +(s<2?arrow(s?'M613 208V134':'M613 134V208',AMBER,false,5)+word(644,174,'热',AMBER,19):word(614,175,'热效应很小',GREY,20))
   +pill(614,241,230,61,'溶解体系',TEAL,'#e1f4ef',19),
   metrics:[['溶质分散形式',salt?'阴、阳离子':'分子'],['热效应',heat],['给定条件下','可自发溶解']],
   phase:t===1?'分散':t?'溶解中':'固体',title:'能靠焓变单独判断吗？',note:'四种固体在足量水中均可自发溶解，热效应却有差异。还需考虑熵变和温度，溶质微粒分散只是其中一方面。'}
 }
})

register('exhaust','汽车尾气净化的方向与快慢','321',[56,52,55,71,79,80],['尾气净化','反应方向','催化剂','活化能','反应速率','自由能'],{
 tip:'先在教材给定条件下计算自由能变化，再加入催化剂，看哪一张图的读数发生改变。',
 start:{cat:0,answer:0},controls:[option('cat','反应途径',['无催化剂','有催化剂']),option('answer','判断进度',['先计算','核对 ΔG'])],
 help:['给定 298 K、100 kPa。沿用第 56 页例题的状态，等温等压且只有体积功时，按 ΔG＝ΔH−TΔS 判断。按给定数据计算得到约 −687.9 kJ·mol⁻¹。','右图仅示意不同反应途径的能垒改变。实际催化途径可能有多步，峰高无数值意义。两图纵轴不同，不能把左图的 ΔG 数值当成右图的活化能。'],
 scene({cat:c,answer:a}){
  const row=(i,key,val,color)=>word(35,78+i*76,key,color,19,'start')+word(325,78+i*76,val,color,21,'end')+line(34,99+i*76,325,99+i*76)
  return {eq:'2NO(g) ＋ 2CO(g) → N₂(g) ＋ 2CO₂(g)',sub:'298 K　·　100 kPa　·　ΔS ＝ −197.5 J·mol⁻¹·K⁻¹',
   image:word(180,25,'方向判据 / (kJ·mol⁻¹)',INK,20)+row(0,'ΔH','−746.8',INK)+row(1,'−TΔS',a?'+58.9':'？',AMBER)+row(2,'ΔG',a?'−687.9':'？',TEAL)
    +line(363,16,363,301)+word(572,25,'能量与反应途径示意',INK,20)
    +path('M396 52V269H742',GREY,2)+word(564,302,'反应过程',GREY,18)
    +path('M398 181C474 181 483 61 547 61S641 235 735 235',c?'#abbfcd':BLUE,4,'none',c?dash:'')
    +(c?path('M398 181C474 181 483 125 547 125S641 235 735 235',TEAL,4):'')
    +line(399,181,547,181,GREY,1.8,dash)+arrow('M547 181V'+(c?126:62),AMBER,false,3)+word(568,c?169:135,'Eₐ',AMBER,21,'start')
    +word(448,211,'反应物',INK,18)+word(696,260,'产物',INK,18),
   metrics:[['正向趋势',a?'可自发':'待计算'],['活化能',c?'降低':'较高'],['相对反应速率',c?'较快':'较慢']],
   title:'方向判据能预测净化效率吗？',note:a?'ΔG 为负只能判断正向自发趋势。催化剂可降低活化能，提高反应速率，在相同条件下不改变 ΔG。':'先把 ΔS 的单位由 J 换成 kJ，再代入 ΔG＝ΔH−TΔS。改变催化条件，比较左侧的量是否改变。'}
 }
})

const equilibriumTerms=[
 [['N₂(g)','H₂(g)','NH₃(g)'],[-1,-3,2],['c(N₂)','c(H₂)','c(NH₃)']],
 [['FeO(s)','CO(g)','Fe(s)','CO₂(g)'],[-1,-1,1,1],['','c(CO)','','c(CO₂)']],
 [['AgCl(s)','Ag⁺(aq)','Cl⁻(aq)'],[-1,1,1],['','c(Ag⁺)','c(Cl⁻)']],
 [['NH₃·H₂O(aq)','NH₄⁺(aq)','OH⁻(aq)'],[-1,1,1],['c(NH₃·H₂O)','c(NH₄⁺)','c(OH⁻)']],
 [['H₂O(l)','H⁺(aq)','OH⁻(aq)'],[-1,1,1],['','c(H⁺)','c(OH⁻)']]
]
register('kterms','哪些物质写进平衡常数','322',[60,59,100,107,119],['化学平衡常数','平衡浓度','平衡常数表达式','纯固体','纯液体','计量数'],{
 tip:'按物态筛选进入表达式的物质，再把反应逆写或整体加倍，核对指数、单位和 K 的变化。',
 start:{which:1,mode:0,solve:0},controls:[option('which','反应体系',['合成氨','FeO 与 CO','AgCl 溶解','一水合氨','水的电离'],3),option('mode','方程式写法',['原式','逆写','加倍']),option('solve','推理进度',['筛选物质','核对 K'])],
 help:['采用本册平衡浓度和单位的写法，c 表示平衡浓度，单位 mol·L⁻¹。第 59 页指出纯固体和纯液体不列入表达式。水的电离按第 100 页以水的离子积表示。','未列入表达式的纯固相仍须存在，才能按相应的多相平衡列式。设同一温度下原式的常数为 K，逆写得 1/K，全部计量数加倍得 K²。图中 K′ 表示当前写法对应的常数。'],
 scene({which:i,mode:m,solve:a}){
  const [labels,factors,terms]=equilibriumTerms[i],v=factors.map(x=>x*[1,-1,2][m]),width=724/v.length
  const side=(sign,math)=>v.map((n,j)=>n*sign<=0?'':math?terms[j]&&(terms[j]+(Math.abs(n)>1?sup(Math.abs(n)):'')):(Math.abs(n)>1?Math.abs(n):'')+labels[j]).filter(Boolean).join(math?' · ':' ＋ ')||'1'
  const power=v.reduce((s,n,j)=>s+(terms[j]?n:0),0),unit=power?'(mol·L⁻¹)'+(power===1?'':sup(power)):'无量纲'
  return {eq:side(-1,false)+' ⇌ '+side(1,false),sub:'按教材的平衡浓度写法　·　K 代表原方程式的常数，K′ 对应当前写法',
   image:labels.map((label,j)=>{const x=18+j*width+width/2
    return pill(x,55,width-12,74,label,terms[j]?TEAL:GREY,terms[j]?'#e2f4ee':'#edf2f5',21)+word(x,128,terms[j]?(v[j]>0?'分子':'分母')+'　'+Math.abs(v[j])+' 次方':'纯相省略',terms[j]?TEAL:GREY,18)}).join('')
    +word(124,232,'K′ ＝',INK,27)+line(184,222,662,222,INK,2)
    +word(422,198,a?side(1,true):'产物的浓度项',INK,24)+word(422,268,a?side(-1,true):'反应物的浓度项',INK,24),
   metrics:[['K′ 与 K',a?['K','1 / K','K²'][m]:'待核对'],['浓度总指数之差',a?signed(power,0):'待核对'],['K′ 的单位',a?unit:'待核对']],
   title:'单位也会随方程式变化吗？',note:'纯固体、纯液体省略。将计量数写成浓度指数，用分子指数之和减去分母指数之和求单位的幂。'}
 }
})

function so2Terms(z){
 const a=.05-z,b=.03-z/2
 return {a,b,q:z*z/(a*a*b)}
}
register('so2','从三氧化硫的量求平衡组成','322',[62,61,60],['化学平衡','转化率','二氧化硫氧化','浓度商','化学计量数','三段式'],{
 tip:'先按已知的三氧化硫平衡量补齐浓度表，再把生成量调低或调高，比较各组状态的 Q 和 K。',
 start:{z:44,solve:1},controls:[slider('z','假定生成 SO₃',0,48,1,v=>(v/1000).toFixed(3)+' mol'),option('solve','推理进度',['先填变化量','核对浓度'])],
 help:['第 62 页例 1 采用 1.0 L 恒容容器。SO₂、O₂ 初始量为 0.050 mol、0.030 mol，SO₃ 平衡量为 0.044 mol。表中用带符号的浓度变化，生成取正，消耗取负。','只有教材标出的状态是该温度下的平衡。滑块指定满足同一物料守恒的假想组成，不代表反应自发越过平衡。K 按原始数值算得约 6.72×10³ L·mol⁻¹，教材按两位有效数字写成 6.7×10³。'],
 scene({z,solve:s}){
  const c=z/1000,{a,b,q}=so2Terms(c),K=so2Terms(.044).q,eq=z===44
  const labels=['SO₂','O₂','SO₃'],before=[.05,.03,0],delta=[-c,-c/2,c],now=[a,b,c]
  const row=(y,k,values,color)=>word(31,y,k,color,19,'start')+values.map((v,i)=>word(291+172*i,y,v,color,21)).join('')
  return {eq:'2SO₂(g) ＋ O₂(g) ⇌ 2SO₃(g)',sub:'恒温，容积 1.0 L　·　浓度均用 mol·L⁻¹　·　教材平衡时 n(SO₃)＝0.044 mol',
   image:row(36,'物质',labels,INK)+line(26,55,731,55)
    +row(91,'初始浓度',before.map(n=>n.toFixed(4)),GREY)
    +rect(16,112,724,51,'#e5f1fa')+row(145,'变化量',delta.map((n,i)=>s||i===2?signed(n,4):'？'),BLUE)
    +row(204,eq?'平衡浓度':'假定浓度',now.map(n=>s?n.toFixed(4):'？'),TEAL)
    +line(26,226,731,226)+word(380,265,'Q ＝ c²(SO₃) / [c²(SO₂) · c(O₂)]',INK,21)
    +word(380,302,s?'Q / K ＝ '+(q/K).toFixed(4)+'　'+(eq?'达到平衡':z<44?'向右反应':'向左反应'):'按计量关系补齐各空格',TEAL,20),
   metrics:[['Q / (L·mol⁻¹)',s?sci(q,3):'待求'],['SO₂ 转化率',s?(100*c/.05).toFixed(1)+'%':'待求'],['O₂ 转化率',s?(50*c/.03).toFixed(1)+'%':'待求']],
   title:'反应物的转化率相同吗？',note:eq?'SO₂ 的消耗量是 O₂ 的 2 倍，各自的初始量之比为 5∶3。分别除以自己的初始量，得 88% 和约 73%。':'这里改变的是假定组成，温度和 K 不变。把滑块移到 0.044 mol，再用平衡浓度代入表达式求 K。'}
 }
})


register('binding','两种气体的结合平衡如何联动','322',[68,67,61],['血红蛋白','化学平衡移动','浓度商','勒·夏特列原理','竞争平衡'],{
 tip:'只改变一种游离气体的浓度，先判断两个 Q 在瞬间的变化，再沿共用的游离 Hb 解释另一平衡的移动。',
 start:{which:0,solve:0},controls:[option('which','假定浓度改变',['O₂ 增加','CO 减少']),option('solve','分析时点',['刚改变','趋向新平衡'])],
 help:['沿用第 67—68 页的简化式，Hb 代表可结合的游离状态。两种气体分别与它形成结合物。图中固定温度，改变一种游离气体浓度并保持另一种不变。','只定性比较原平衡和新平衡。未描述真实血红蛋白多位点、协同效应或气体交换的动态过程。本图只用于学习耦合平衡。'],
 scene({which:w,solve:a}){
  const box=(x,key,value,c,bg)=>rect(x-104,110,208,91,bg)+word(x,145,key,c,23)+word(x,181,value,c,18)
  return {eq:'Hb ＋ O₂ ⇌ Hb(O₂)　　 Hb ＋ CO ⇌ Hb(CO)',sub:'下方 Q 与 K 均按各自的结合方向比较　·　假设温度不变',
   image:word(184,31,'Hb ＋ O₂ ⇌ Hb(O₂)',TEAL,22)+word(574,31,'Hb ＋ CO ⇌ Hb(CO)',BLUE,22)
    +word(184,72,a?'新平衡时 Q ＝ K':w?'瞬间 Q ＝ K':'瞬间 Q ＜ K',TEAL,19)
    +word(574,72,a?'新平衡时 Q ＝ K':w?'瞬间 Q ＞ K':'瞬间 Q ＝ K',BLUE,19)
    +box(119,'Hb(O₂)',a?'增多':'尚未改变',TEAL,'#e1f5ec')+box(380,'游离 Hb',a?w?'增多':'减少':'尚未改变',INK,'#eef3f8')
    +box(641,'Hb(CO)',a?'减少':'尚未改变',BLUE,'#e8f1fb')
    +(a||!w?arrow('M274 155H225',TEAL,false,4):line(274,155,225,155))
    +(a||w?arrow('M535 155H486',BLUE,false,4):line(535,155,486,155))
    +word(380,245,a?'箭头表示从原平衡到新平衡的净变化':'箭头表示浓度刚改变时的净反应方向',GREY,18)
    +word(380,292,'Q ＝ c(结合物) / [c(Hb) · c(游离气体)]',INK,21),
   metrics:[['直接改变',w?'游离 CO 减少':'游离 O₂ 增加'],['共用微粒','游离 Hb'],['平衡常数','均保持不变']],
   title:'两个平衡如何互相影响？',note:w?'游离 CO 减少，Hb(CO) 解离的趋势增大。释放的 Hb 可进一步与氧气结合，氧合形式增多。':'游离 O₂ 增加，生成 Hb(O₂) 的趋势增大，游离 Hb 减少，从而促进 Hb(CO) 解离。'}
 }
})

register('rateunit','同一反应为什么有几个速率','323',[74,73,81],['化学反应速率','镁与盐酸','计量数','平均速率','浓度变化'],{
 tip:'从同一次镁条消失的计时记录，分别求盐酸消耗速率与氯化镁生成速率，再用系数统一表示。',
 start:{time:2,mass:2,normalized:0},
 controls:[slider('mass','假定消耗 Mg',1,4,1,x=>x+' mmol'),slider('time','假定反应时间',1,5,1,x=>x+' min'),option('normalized','对照方式',['按各物质','除以计量数'])],
 help:['第 73—74 页的实验表格留给学生实测。这里假设过量盐酸体积为 100 mL 且不变，反应完全，镁的消耗量和时间是可调计算练习参数。不能由此反推真实浓度或速率方程。','镁和氢气用总量随时间的变化表示。图中浓度速率只比较同一体积溶液中的 HCl 与 MgCl₂。按课本将浓度改变量取绝对值，再除以时间和相应计量数。第 81 页第 1 题可用于迁移。'],
 scene({time:t,mass:n,normalized:a}){
  const base=n/.1/t
  const row=(i,key,c,k)=>{const rate=base*(a?1:k),y=124+i*96
   return word(23,y,key,c,20,'start')+word(193,y,(i?'＋':'−')+(n*k*10),c,20)+word(340,y,'÷ '+t+(a?' ÷ '+k:''),INK,19)+rect(416,y-17,222,19,'#e5edf3')+rect(416,y-17,222*rate/80,19,c)+word(736,y,rate.toFixed(2),c,21,'end')}
  return {eq:'Mg ＋ 2HCl → MgCl₂ ＋ H₂↑',sub:'过量盐酸，溶液体积按 0.100 L 计　·　假定记录，仅用于计算平均速率',
   image:word(24,55,'物质',GREY,18,'start')+word(192,55,'Δc / (mmol·L⁻¹)',GREY,18)+word(341,55,'取绝对值后',GREY,18)
    +word(580,55,'速率 / (mmol·L⁻¹·min⁻¹)',GREY,18)+line(18,78,739,78)+row(0,'HCl',AMBER,2)+row(1,'MgCl₂',BLUE,1)
    +pill(380,280,670,50,a?'v ＝ ½ v(HCl) ＝ v(MgCl₂)':'v(HCl) ＝ 2 v(MgCl₂)',TEAL,'#e1f4ef',23),
   metrics:[['v / (mmol·L⁻¹·min⁻¹)',base.toFixed(2)],['消耗 HCl',2*n+' mmol'],['生成 H₂',n+' mmol']],
   title:'为什么要除以系数？',note:'每消耗 1 mmol 镁，同时消耗 2 mmol 盐酸，生成 1 mmol 氯化镁。用各物质表示的浓度速率之比为 2∶1，除以相应计量数后相同。'}
 }
})

register('signal','从测量信号读出反应快慢','323',[75,74],['量气法','比色法','电导法','速率测定','吸光度','浓度变化'],{
 tip:'把同样宽度的时间窗口从前段移到后段，比较信号改变量的大小，再讨论如何标定为反应速率。',
 start:{method:0,t:2},controls:[option('method','观察信号',['量气法','比色法','电导法']),slider('t','时间窗口起点',0,8,1,v=>v+' 格')],
 help:['三种示例来自第 75 页。量气法假设温度、压强稳定，氧气体积与其物质的量成正比。比色法假设特定波长吸光度与 Br₂ 浓度成正比。电导法需要根据离子组成标定。','曲线为假设信号，统一取指数变化来练习读图，纵轴以各自起始值和终值归一化。纵轴零点不代表实际电导为零。没有真实标定和时间数据，不能据此比较三种反应的实际速率。'],
 scene({method:i,t}){
  const eq=['2H₂O₂ → 2H₂O ＋ O₂↑','CH₃COCH₃ ＋ Br₂ → CH₃COCH₂Br ＋ HBr','CH₃COOC₂H₅ ＋ OH⁻ → CH₃COO⁻ ＋ C₂H₅OH'][i]
  const title=['O₂ 体积','450 nm 吸光度','电导率'][i],signal=x=>i?Math.exp(-x/3):1-Math.exp(-x/3)
  const X=x=>58+x*44,Y=y=>257-205*y,d=signal(t+2)-signal(t)
  return {eq,sub:'假设信号随时间变化　·　两端差值取绝对值并除以间隔，比较平均变化快慢',
   image:word(58,24,'归一化'+title,INK,19,'start')+list(5,j=>line(58,Y(j/4),498,Y(j/4))+word(47,Y(j/4)+6,(j/4).toFixed(2),GREY,16,'end'))
    +list(6,j=>word(X(2*j),280,j*2,GREY,17))+word(278,310,'相对时间 / 格',INK,18)
    +rect(X(t),51,88,207,'#c8f0e56e',0)+path(curve(u=>[X(10*u),Y(signal(10*u))]),BLUE,4)
    +line(X(t),Y(signal(t)),X(t+2),Y(signal(t+2)),AMBER,3.5)+dot(X(t),Y(signal(t)),AMBER)+dot(X(t+2),Y(signal(t+2)),AMBER)
    +line(525,20,525,298)+word(638,55,'信号来源',INK,19)+pill(638,101,187,54,['氧气增多','溴的浓度降低','OH⁻ 被消耗'][i])
    +word(638,166,'窗口两端读数',GREY,18)+word(638,205,signal(t).toFixed(3)+' → '+signal(t+2).toFixed(3),INK,21)
    +word(638,267,'Δ ＝ '+signed(d,3),AMBER,22),
   metrics:[['平均变化幅度',(Math.abs(d)/2).toFixed(3)+' / 格'],['信号趋势',i?'下降':'上升'],['时间区间',t+' 至 '+(t+2)+' 格']],
   title:'信号和浓度怎样对应？',note:['在温度和压强一定时，收集的氧气越多，气体体积越大。由体积和物质的量的关系可进一步求速率。','有色反应物 Br₂ 被消耗，对 450 nm 光的吸收减弱。根据吸光度与浓度的标定关系可求浓度变化。','OH⁻ 逐渐被 CH₃COO⁻ 替代。前者导电能力更强，所以电导信号下降，需通过标定求浓度。'][i]}
 }
})

register('nh3rate','合成氨的速率方程与投料选择','324',[85,86,87,88],['合成氨','速率方程','分离氨','催化剂','适宜条件','反应物浓度'],{
 tip:'先只改变一种物质的浓度，计算相对速率。再同时改变三种浓度，说明压缩和移走氨的效果为什么不同。',
 start:{n:1,h:1,a:1},controls:['n','h','a'].map((key,i)=>slider(key,['N₂','H₂','NH₃'][i]+' 浓度倍数',.5,2,.1,v=>v.toFixed(1)+' 倍')),
 help:['使用第 85 页特定条件下的经验关系。温度、催化剂等保持不变，各气体以本身的正浓度为基准。滑块比较改变浓度后瞬间的速率，不推演全程或平衡组成。','本式在氨浓度为零时不适用，也不能用于计算最优进料比。第 86—88 页在讨论氮的吸附分解后给出约 1∶2.8 的投料比示例。氮气与氢气 1∶3 对应另一个平衡组成问题。'],
 scene({n,h,a}){
  const f=[n,h**1.5,1/a],r=f[0]*f[1]*f[2]
  return {eq:'v ＝ k · c(N₂) · c^1.5(H₂) / c(NH₃)',sub:'教材给定条件下的经验式　·　各气体初始浓度均非零　·　保持 k 不变',
   image:list(3,i=>pill(126+i*253,63,211,91,'',INK,'#eef4f8')+word(126+i*253,50,['N₂ 一次方','H₂ 的 1.5 次方','NH₃ 取倒数'][i],GREY,18)+word(126+i*253,86,f[i].toFixed(3),[BLUE,TEAL,AMBER][i],23))
    +word(252,72,'×',INK,23)+word(505,72,'×',INK,23)
    +word(380,156,'相对速率  v / v₀ ＝ '+r.toFixed(3),TEAL,24)
    +rect(51,207,660,25,'#e5edf3',8)+rect(51,207,55*r,25,TEAL,8)
    +line(106,188,106,241,INK,2,dash)+word(106,176,'原速率',INK,17)
    +list(7,i=>word(51+110*i,260,2*i,GREY,17))+word(380,302,'相对速率 / 倍',INK,18),
   metrics:[['瞬间速率变化',signed((r-1)*100)+'%'],['平衡组成讨论','N₂∶H₂ ＝ 1∶3'],['教材投料示例','1∶2.8']],
   title:'能用这个式子选投料比吗？',note:'在公式适用范围内，移走部分氨可以提高速率。工业投料还要考虑氮在铁催化剂表面吸附分解的难易及平衡组成。'}
 }
})


register('femto','飞秒探测能分辨哪些变化','323',[73,71,72,78],['飞秒化学','过渡态','基元反应','反应历程','化学键'],{
 tip:'用同一段假想成键过程比较不同采样间隔，寻找在大间隔下丢失的中间信息。',
 start:{interval:1},controls:[option('interval','相邻采样的时间间隔',['1 ps','50 fs','10 fs'])],time:timeline('示意反应进度',7,4),
 help:['1 ps＝10⁻¹² s＝1000 fs，1 fs＝10⁻¹⁵ s。第 73 页以超短脉冲激光介绍跟踪化学反应的技术。图中假设变化恰好发生在 100 fs 内，用等间隔瞬时采样帮助理解时间分辨率。','横轴表示假想反应的时间，纵轴是两种化学键的相对距离示意。点表示给定采样间隔可能取得的信息。实际光谱测量依靠多次实验和数据解释，并非直接照相。'],
 scene({interval:i},u){
  const dt=[1000,50,10][i],fs=Math.round(1000*u)/10,last=dt*Math.floor(fs/dt+1e-6)
  u=fs/100
  const X=t=>39+4.22*t,Y=(t,j)=>{const z=t/100,d=ease(z);return 246-163*(j?1-d:d)}
  const c=[BLUE,AMBER]
  return {eq:'A—B ＋ C → A ＋ B—C',sub:'假设成键变化用时 100 fs　·　1 ps ＝ 1000 fs　·　点代表采样结果',
   image:word(39,35,'相对键长',INK,19,'start')+word(267,35,'A 与 B',BLUE,18)+word(397,35,'B 与 C',AMBER,18)
    +path('M39 63V266H461',GREY,2)+list(5,j=>word(X(j*25),289,j*25,GREY,16))+word(251,313,'时间 / fs',GREY,17)
    +list(2,j=>path(curve(v=>[X(v*100),Y(v*100,j)]),c[j],2.5,'none',dash)
     +list(1+Math.floor(last/dt),k=>dot(X(k*dt),Y(k*dt,j),c[j])))
    +line(X(100*u),60,X(100*u),264,TEAL,2)
    +line(491,26,491,302)+word(626,52,'连续过程示意',INK,20)
    +line(578-50*ease(u),148,629,148,BLUE,1+6*(1-ease(u)))+line(629,148,731-50*ease(u),148,AMBER,1+6*ease(u))
    +atom(578-50*ease(u),148,23,'A',BLUE)+atom(629,148,23,'B',TEAL)+atom(731-50*ease(u),148,23,'C',AMBER)
    +word(625,224,'上次采样时间',GREY,18)+word(625,264,last+' fs',INK,23),
   metrics:[['已采样次数',1+Math.floor(last/dt)],['当前时刻',fs.toFixed(1)+' fs'],['采样间隔',dt+' fs']],
   phase:u<.4?'靠近':u>.6?'分离':'成键变化',title:'怎样分辨短暂变化？',note:i?'减小相邻采样的间隔后，可以获得更多过程信息。虚线只是连续变化的示意，并非实测轨迹。':'一次 1 ps 的采样间隔已超过整段假想过程。起始时采样后，即使反应结束也还没到下一次采样。'}
 }
})

register('catalyst','选择性与催化剂中毒','323',[81,86,88],['催化剂','活性中心','选择性','催化剂中毒','环氧乙烷','合成氨'],{
 tip:'先观察同一反应物的两条途径，再模拟部分活性中心被占用，区分选择性、催化活性和反应限度。',
 start:{mode:0,block:1},controls:[option('mode','催化情境',['乙烯氧化','合成氨']),slider('block','假设失活的中心数',0,8,1,v=>v+' 个')],
 help:['第 81 页以乙烯氧化举例说明银催化剂优先加快生成环氧乙烷的途径。第 88 页说明合成氨需净化原料以防催化剂中毒。','图中八个相同位点用来示意一种失活机制。阻塞比例只反映能参与催化的位点数，不能换算成实际产率、速率或选择性。位点全部被占也不意味着非催化反应停止。'],
 scene({mode:m,block:b}){
  const left=8-b
  return {eq:m?'N₂ ＋ 3H₂ ⇌ 2NH₃':'乙烯与氧气的两个反应方向',sub:'位点数是示意值　·　不改变温度和其他反应条件',
   image:word(380,30,m?'原料气经过净化，降低失活风险':'同一催化剂对不同途径的影响可能不同',INK,20)
    +(m?pill(125,96,224,55,'原料气中的 N₂、H₂',BLUE,'#e8f1fb',19)+arrow('M237 96H302',INK,false)+pill(378,96,152,55,'铁催化剂')+arrow('M454 96H519',INK,false)+pill(633,96,228,55,'氨及未反应原料气',BLUE,'#e8f1fb',19)
     :word(190,82,'C₂H₄ ＋ ½O₂ → C₂H₄O',TEAL,20)+word(570,82,'C₂H₄ ＋ 3O₂ → 2CO₂ ＋ 2H₂O',INK,20)
     +word(190,121,'银优先促进生成环氧乙烷',TEAL,18)+word(570,121,'对完全氧化影响较小',GREY,18))
    +rect(47,210,666,59,grad('metal'),10)+list(8,i=>{const x=93+i*82
     return circle(x,211,29,i<b?'#8395a3':TEAL,'white',2)+word(x,217,i<b?'失活':'可用','#fff',16)
     +(i<b?circle(x,170,17,AMBER)+word(x,176,'×','#fff',21):'')})
    +word(380,306,b?'棕色标出干扰催化的占位物种':'全部示意位点可用',GREY,18),
   metrics:[['可用活性中心',left+' / 8'],['相对可用比例',(100*left/8)+'%'],['同温下的平衡常数','不变']],
   title:m?'为何要先净化原料？':'活性降低会改变 K 吗？',note:m?'杂质可能占用活性中心，妨碍氮的吸附分解。净化能保护催化剂。此模型只演示位点减少，不能直接求产率。':'银催化剂对两条途径的加速作用不同。活性中心受阻可削弱催化作用，同温下各反应的平衡常数仍各自不变。'}
 }
})

register('plant','原料气从造气到氨分离','324',[88,86,87],['工业合成氨','造气','变换','净化','氨分离器','换热','循环利用'],{
 tip:'逐站追踪碳、氮的去向，核对换热器里的两股气体是否混合，再判断跳过净化会造成什么后果。',
 start:{clean:1},time:timeline('合成氨工艺顺序',11,s=>s.clean?5:2),controls:[option('clean','净化工序',['假设省略','正常净化'])],
 help:['按第 88 页图 2-4-4 简化。以天然气为例，省略各塔内部结构和部分气路。N₂ 的来源为空气，H₂ 的来源为天然气转化和后续变换。','各步只表示工艺先后关系。换热器经壁面传热，原料与反应后混合气不直接混合。省略净化时，停在催化剂风险点讨论，未判断实际产率。'],
 scene({clean:c},u){
  const idx=Math.min(c?5:2,Math.floor(u*(c?5:2)+.0001)),titles=['造气','变换','净化','合成','换热','冷凝分离']
  const eq=['CH₄ ＋ H₂O ⇌ CO ＋ 3H₂','CO ＋ H₂O ⇌ CO₂ ＋ H₂','分离杂质，保留 N₂ 与 H₂','N₂ ＋ 3H₂ ⇌ 2NH₃','反应后的热气体预热原料气','冷凝氨，回收未反应的氮气和氢气']
  const notes=['天然气与水蒸气反应，生成一氧化碳和氢气。氮气来自空气。','一氧化碳与水蒸气反应，增加氢气的量。碳元素转入二氧化碳。','净化可以除去原料中的杂质，保护后续铁催化剂。','合成气经压缩、预热进入合成塔。反应放热，一部分原料仍留在出口混合气中。','热混合气隔着换热壁加热冷原料。传递的是热量，两股物流互不混合。','经冷却分出液氨。将剩余原料送回参与下一轮反应，可提高总利用率。']
  const risk=!c&&idx>=2
  const station=(i,x,y,desc)=>{const active=i===idx,shade=active?risk?AMBER:TEAL:i<idx?BLUE:GREY
   return rect(x-94,y-40,188,80,active?risk?'#fff0dd':'#e3f5ed':'#eef3f7',9,active?shade:'none',2)+word(x,y-4,i===2&&!c?'未净化':titles[i],shade,20)+word(x,y+25,desc,INK,16)}
  return {eq:risk?'杂质进入合成气，可能使催化剂中毒':eq[idx],sub:'天然气原料路线　·　流程顺序示意　·　紫色箭头指热量回收',
   image:station(0,120,64,'CO、H₂')+station(1,380,64,'CO₂、H₂')+station(2,640,64,c?'N₂、H₂':'杂质随原料进入')
    +station(3,640,212,'铁催化剂')+station(4,380,212,'混合气降温')+station(5,120,212,'分出液氨')
    +arrow('M214 64H285',INK,false)+arrow('M474 64H545',INK,false)+arrow('M640 104V171',INK,false)+arrow('M545 212H475',INK,false)+arrow('M285 212H215',INK,false)
    +word(483,34,'空气供 N₂',BLUE,16)+word(690,125,'压缩',INK,17)
    +arrow('M380 171V139H638',VIOLET,false)+word(500,126,'预热原料气',VIOLET,17)
    +arrow('M120 252V296H748V136H653',BLUE,false,3)
    +pill(380,295,270,39,'未反应的 N₂、H₂ 再循环',BLUE,'#e8f1fb',18),
   metrics:[['当前步骤',risk?'讨论净化风险':titles[idx]],['氢源','天然气、水'],['氮源','空气']],
   phase:risk?'杂质风险':titles[idx],title:risk?'杂质可能影响哪一步？':titles[idx]+'时发生什么变化？',
   note:risk?'杂质可能占用催化剂活性中心。图中标出风险点，不能据此推断实际装置会完全停止。改选正常净化后继续追踪。':notes[idx]}
 }
})

const feedThermo=[
 ['CO₂(g) ＋ 3H₂(g) → CH₃OH(g) ＋ H₂O(g)',-48.97,-177.16],
 ['CO₂(g) ＋ 2H₂O(g) → CH₃OH(g) ＋ 3/2 O₂(g)',676.48,-43.87],
 ['CO₂(g) ＋ H₂(g) → CO(g) ＋ H₂O(g)',41.17,42.08]
]
register('feedstock','甲醇合成选氢气还是水','32P',[91,90,92,94,56],['二氧化碳','合成甲醇','氢源选择','吉布斯自由能','反应方向','副反应'],{
 tip:'比较各分压相同时两种氢源的判据，再核算副反应。解释为什么不能把图上的转折点直接当成工业温度。',
 start:{path:0,t:298},controls:[option('path','反应路线',['氢气制甲醇','水制甲醇','生成 CO']),slider('t','给定温度',200,1100,1,v=>v+' K')],
 help:['取自第 91 页表 2-5-1 和副反应数据，各气体分压均为 100 kPa。假定 ΔH、ΔS 随温度不变。每一温度对应等温、等压且不做非体积功的判断。','为展示符号变化，沿用教材气态模型作数学外推，未计入冷凝、非理想气体行为和组成变化。判据反映给定条件下的趋势，不能直接据此确定工业温度。实际混合物的分压往往与表中条件不同。'],
 scene({path:i,t}){
  const [eq,h,s]=feedThermo[i],G=T=>h-s*T/1000,z=h/s*1000,zero=z>200&&z<1100,g=G(t)
  const lo=[-50,0,-10][i],hi=[150,800,40][i],X=x=>65+(x-200)*.47,Y=x=>261-207*(x-lo)/(hi-lo)
  return {eq,sub:'假设各气体分压均为 100 kPa　·　不考虑物态和 ΔH、ΔS 的变化',
   image:word(66,24,'ΔG / (kJ·mol⁻¹)',INK,18,'start')+list(5,j=>{const n=lo+(hi-lo)*j/4;return line(65,Y(n),488,Y(n))+word(56,Y(n)+6,Number(n.toFixed(2)),GREY,16,'end')})
    +line(65,Y(0),488,Y(0),GREY,2.5)+line(65,54,65,261,GREY,2)
    +list(4,j=>word(X(200+300*j),288,200+300*j,GREY,16))+word(277,312,'T / K',INK,17)
    +line(65,Y(G(200)),488,Y(G(1100)),BLUE,4)+line(X(t),Y(g),X(t),261,GREY,1.6,dash)
    +(zero?circle(X(z),Y(0),7,'white',INK,2):'')+dot(X(t),Y(g),g>0?AMBER:TEAL)
    +line(517,17,517,293)+word(638,39,'ΔH / (kJ·mol⁻¹)',GREY,17)+word(638,74,signed(h,2),INK,23)
    +word(638,127,'ΔS / (J·mol⁻¹·K⁻¹)',GREY,17)+word(638,162,signed(s,2),INK,23)
    +pill(638,232,215,54,g<0?'可正向自发':'正向不自发',g<0?TEAL:AMBER,g<0?'#e1f4ef':'#fff0df',20),
   metrics:[['ΔG / (kJ·mol⁻¹)',signed(g,2)],['临界温度',zero?'约 '+z.toFixed(1)+' K':'无正温度解'],['参考分压','各 100 kPa']],
   title:['低温为什么有利？','升温能否改变判据符号？','高温对副反应有什么影响？'][i],
   note:['焓变与熵变均为负。规定分压下低温有利，实际生产中还需考虑分压、速率、催化剂与副反应。','以水蒸气为氢源的反应吸热且熵减。在该近似下，只改变温度无法使正反应自发。','生成 CO 的反应吸热且熵增。升高温度使这一反应的判据变小，须考虑它对甲醇选择性的影响。'][i]}
 }
})

// 第 93 页图 2-5-1 和图 2-5-2，对照 PDF 坐标轴估读。只绘离散点。
const methanolPlots=[[[2,6.1],[2.5,7.8],[3,10.2],[3.5,12],[4,13.6],[4.5,15.6],[5,17.9]],[[483,11.4],[503,15.6],[523,17.8],[543,14.3]]]
register('yieldplot','甲醇产率图的变量与峰值','32P',[93,92,94],['甲醇产率','总压','反应温度','控制变量','副反应','催化剂'],{
 tip:'保持横轴以外的条件相同，选两个相邻测量点比较增量，判断哪些结论有实验数据支持。',
 start:{graph:1,percent:4,show:0},controls:[option('graph','选择实验',['改变总压','改变温度']),{...slider('percent','选中测量点',0,6,1,(x,s)=>'第 '+(1+x/(s.graph?2:1))+' 点'),stepFor:s=>s.graph?2:1},option('show','估读进度',['先估读','核对坐标'])],
 help:['选用第 93 页的两个散点图，n(H₂)∶n(CO₂)＝3∶1，催化剂为 Cu/Zn/Al/Zr 纳米纤维。横坐标按原图估读，纵坐标约读至 0.1 个百分点，均为近似值。','原图未列出精确数值。两图在 523 K 和 5 MPa 附近的读数可能略有出入。图中的最高点只是已给测量点的最大值，不据此推断精确最优条件。'],
 scene({graph:g,percent:u,show:s}){
  const data=methanolPlots[g],k=Math.round(u*(data.length-1)/6),[x,y]=data[k],unit=g?' K':' MPa',delta=k?y-data[k-1][1]:null
  const X=v=>61+435*(g?(v-480)/80:(v-1.5)/4),Y=v=>254-207*(g?(v-10)/9:(v-5)/14)
  return {eq:g?'固定总压 5 MPa，改变温度':'固定温度 523 K，改变总压',sub:'n(H₂)∶n(CO₂) ＝ 3∶1　·　同种催化剂　·　按教材图中散点估读',
   image:word(61,22,'甲醇产率 / %',INK,18,'start')+list(g?10:8,i=>{const t=g?10+i:5+2*i;return line(61,Y(t),496,Y(t),'#dbe6ed',1.5)+word(48,Y(t)+5,t,GREY,16,'end')})
    +list(g?5:9,i=>{const t=g?480+20*i:1.5+i/2;return word(X(t),280,t,GREY,16)})+word(276,310,g?'T / K':'p / MPa',INK,18)
    +line(61,46,61,254,GREY,2)+line(61,254,496,254,GREY,2)
    +(s?line(61,Y(y),X(x),Y(y),TEAL,2,dash)+line(X(x),Y(y),X(x),254,TEAL,2,dash):'')
    +data.map(([a,b],j)=>j===k?circle(X(a),Y(b),13,'#cdf1e4',TEAL,2.5)+dot(X(a),Y(b)):dot(X(a),Y(b),BLUE)).join('')
    +line(527,21,527,297)+word(641,58,g?'温度约为':'总压约为',GREY,18)+word(641,95,s?x+unit:'？',INK,23)
    +word(641,150,'产率约为',GREY,18)+word(641,187,s?y.toFixed(1)+'%':'？',TEAL,24)+pill(641,253,210,49,g?'先上升后下降':'测量范围内上升',TEAL,'#e1f4ef',18),
   metrics:[['选中点',k+1+' / '+data.length],['较前一点变化',!k?'首个点':s?signed(delta)+' 个百分点':'待估读'],['固定变量',g?'总压':'温度']],
   title:g?'最高点是否就是最优温度？':'能推断一直增压都有利吗？',note:g?'图中 523 K 附近的测量点最高。升温会影响平衡、速率和催化剂活性，还要比较副反应。':'从约 2 到 5 MPa，产率随总压提高而上升。原图不能用来推断实验范围外的产率，还需评估设备条件。'}
 }
})


register('hydration','水分子怎样围绕离子排列','331',[102,101],['溶剂化作用','水合离子','水合分子','电解质','氯化钠'],{
 tip:'先看中心离子的电荷，再选水分子靠近离子的那一端。核对局部电荷，解释两种排列的差别。',
 start:{anion:0,flip:0,show:0},controls:[option('anion','水中的离子',['Na⁺','Cl⁻']),option('flip','水分子朝向',['氧端向内','氢端向内']),option('show','观察分子',['只标原子','标局部电荷'])],
 help:['第 102 页介绍离子或分子与溶剂分子之间的相互吸引。以极性水分子为例，O 端带部分负电荷，H 端带部分正电荷。局部电荷不等于离子电荷。','平面图只画出几种典型取向，水分子数目不代表真实水合数。液态水中的分子不断运动、交换，取向也会变化。模型不用于确定位点、键长、角度或结合能。'],
 scene({anion:a,flip:f,show:s}){
  const ok=a===f,ion=a?'Cl⁻':'Na⁺'
  return {eq:'NaCl(s) → Na⁺(aq) ＋ Cl⁻(aq)',sub:'水合离子的局部取向示意　·　未按实际水合数绘制',
   image:circle(218,160,146,'#eff8fc')+circle(218,160,44,a?AMBER:BLUE)+word(218,169,ion,'white',25)
    +list(6,i=>{const r=i*Math.PI/3,x=218+Math.cos(r)*(f?121:94),y=160+Math.sin(r)*(f?121:94),angle=r+(f?Math.PI:0)
     return line(218+50*Math.cos(r),160+50*Math.sin(r),x,y,ok?TEAL:GREY,1.8,dash)
      +[-.915,.915].map(q=>{const h=x+36*Math.cos(q+angle),k=y+36*Math.sin(q+angle)
       return line(x,y,h,k,GREY,3)+circle(h,k,15,'white',BLUE)+word(h,k+5,s?'δ⁺':'H',BLUE,15)}).join('')
      +circle(x,y,19,RED,'white',2)+word(x,y+6,s?'δ⁻':'O','white',17)
    })+line(405,20,405,300)+word(573,56,'靠近中心离子的一端',INK,20)+pill(576,111,254,52,f?'氢端　δ⁺':'氧端　δ⁻',f?BLUE:RED,f?'#e8f1fb':'#fff0de',21)
    +word(576,177,'中心离子　'+ion,a?AMBER:BLUE,23)+pill(576,249,302,60,ok?'异号相吸，取向合理':'试着调转水分子',ok?TEAL:AMBER,ok?'#e1f4ed':'#fff0de',21),
   metrics:[['中心离子',ion],['较有利的取向',a?'氢端向内':'氧端向内'],['作用类型','溶剂化作用']],
   title:'为什么不能把水合离子画成裸离子？',note:'水分子两端电荷分布不均匀。带部分负电荷的氧端倾向靠近阳离子，带部分正电荷的氢端倾向靠近阴离子。'}
 }
})

register('phscale','从浓度到 pH 和 pOH','331',[105,103,104,106,100],['pH','pOH','氢离子浓度','强酸','强碱','水的电离','酸度计'],{
 tip:'从教材的氢氧化钠溶液出发逐级稀释，观察极稀时 pH 怎样接近 7，核对直接取负对数的适用条件。',
 start:{base:1,power:3,simple:0},controls:[option('base','溶液',['盐酸','NaOH 溶液']),slider('power','溶质浓度 / (mol·L⁻¹)',1,10,1,x=>'10'+sup(-x)),option('simple','计算模型',['计入水电离','忽略水电离'])],
 help:['按室温稀溶液近似，取 Kw＝1.0×10⁻¹⁴ mol²·L⁻²，强酸强碱完全电离，忽略活度和空气中二氧化碳影响。pH＝−lg c(H⁺)，pOH＝−lg c(OH⁻)。','由电荷守恒和水的离子积可知，较多离子的浓度为 [C＋√(C²＋4Kw)]/2，较少离子由 Kw 求得。C 为强酸或强碱的分析浓度。虚线忽略水电离对较多离子浓度的贡献，极稀时会得到错误判断。','第 105 页用 pH 试纸或指示剂估测酸碱度，较精确测量可用酸度计。曲线为计算示意，不表示仪器精度。'],
 scene({base:b,power:p,simple:s}){
  const calc=(t,approx)=>{const c=10**(-t),large=approx?c:(c+Math.sqrt(c*c+4*kw))/2;return b?14+Math.log10(large):-Math.log10(large)}
  const X=x=>51+48*(x-1),Y=y=>261-y*15,ph=calc(p,false),value=calc(p,s)
  return {eq:'25 ℃　　pH ＋ pOH ＝ 14.00',sub:'实线计入水的电离　·　虚线表示忽略其贡献的近似结果　·　按理想稀溶液计算',
   image:word(51,29,'pH',INK,18,'start')+list(5,i=>line(51,Y(3.5*i),483,Y(3.5*i),i===2?GREY:GRID)+word(41,Y(3.5*i)+5,3.5*i,GREY,16,'end'))
    +list(10,i=>word(X(i+1),285,i+1,GREY,17))+word(266,311,'−lg C　（C 用 mol·L⁻¹）',INK,17)
    +path(curve(t=>[X(1+9*t),Y(calc(1+9*t,false))]),TEAL,4)+path(curve(t=>[X(1+9*t),Y(calc(1+9*t,true))]),AMBER,2.5,'none',dash)
    +line(X(p),Y(value),X(p),261,GREY,2,dash)+dot(X(p),Y(value),s?AMBER:TEAL)
    +line(509,21,509,296)+word(628,52,'计入水电离时',INK,19)+word(628,94,'c(H⁺) / (mol·L⁻¹)',GREY,17)+word(628,128,sci(10**(-ph),3),INK,22)
    +word(628,179,'c(OH⁻) / (mol·L⁻¹)',GREY,17)+word(628,212,sci(10**(ph-14),3),INK,22)
    +pill(628,269,207,45,s&&p>=7?'近似已失效':b?'溶液呈碱性':'溶液呈酸性',s&&p>=7?AMBER:TEAL,s&&p>=7?'#fff0de':'#e1f4ef',18),
   metrics:[['当前模型 pH',value.toFixed(4)],['当前模型 pOH',(14-value).toFixed(4)],['计入水电离的 pH',ph.toFixed(4)]],
   title:p>=7?'越稀会变成相反的酸碱性吗？':'先求哪一种离子的浓度？',
   note:p>=7?'极稀时不能再忽略水的电离。稀释只会使 pH 趋近 7。这里的酸碱性由计入水电离的模型判断。':b?'NaOH 完全电离，浓度不太小时可近似令 c(OH⁻)＝C，再由 pH＝14−pOH 换算。':'盐酸中的 HCl 完全电离，浓度不太小时可近似令 c(H⁺)＝C。逐级稀释观察两条曲线何时分离。'}
 }
})

const ammoniaKb=[1.374,1.479,1.570,1.625,1.710,1.774]
register('kb','温度、浓度与一水合氨的电离','332',[109,108,107],['一水合氨','电离常数','电离度','弱碱','温度'],{
 tip:'先固定分析浓度比较六个温度下的结果，再保持温度不变进行稀释，分清电离度和电离常数。',
 start:{temp:5,c:0},controls:[slider('temp','温度',0,5,1,x=>x*5+' ℃'),option('c','分析浓度 / (mol·L⁻¹)',['0.10','0.010','0.001'])],
 help:['横坐标只选取表 3-2-2 中六个实测温度。各温度用相应的电离常数。温度变化不大时，本例的 Kᵦ 也随温度而变。','设起始浓度为 C，平衡时 c(NH₄⁺)≈c(OH⁻)＝x，忽略水电离和活度效应。按 Kᵦ＝x²/(C−x) 解正根，电离度为 x/C。这里只求 OH⁻ 浓度，未在不同温度统一使用 25 ℃ 的水离子积。'],
 scene({temp:t,c}){
  const C=10**(-1-c),K=ammoniaKb[t]*1e-5,x=(Math.sqrt(K*K+4*K*C)-K)/2
  const X=i=>88+76*i,Y=n=>258-412*(n-1.3)
  return {eq:'NH₃·H₂O ⇌ NH₄⁺ ＋ OH⁻',sub:'浓度 c(OH⁻) 约为 x　·　Kᵦ ＝ x² / (C − x)　·　图中各点取自表 3-2-2',
   image:word(70,24,'Kᵦ / (10⁻⁵ mol·L⁻¹)',INK,19,'start')+list(6,i=>line(71,Y(1.3+.1*i),483,Y(1.3+.1*i))+word(57,Y(1.3+.1*i)+6,(1.3+.1*i).toFixed(1),GREY,16,'end'))
    +ammoniaKb.map((v,i)=>dot(X(i),Y(v),t===i?TEAL:BLUE)+word(X(i),280,i*5,GREY,17)).join('')
    +line(X(t),Y(ammoniaKb[t]),X(t),258,TEAL,1.8,dash)+circle(X(t),Y(ammoniaKb[t]),12,'none',TEAL,2)
    +word(280,310,'温度 / ℃',INK,18)+line(507,20,507,294)+word(631,57,'起始浓度 C',GREY,18)+word(631,94,C+' mol·L⁻¹',INK,21)
    +word(631,150,'平衡浓度 x',GREY,18)+word(631,190,sci(x,3)+' mol·L⁻¹',INK,20)+pill(631,256,217,54,'α ＝ '+(x/C*100).toFixed(2)+'%',TEAL,'#e1f4ef',21),
   metrics:[['Kᵦ / (mol·L⁻¹)',ammoniaKb[t].toFixed(3)+'×10⁻⁵'],['电离度 α',(x/C*100).toFixed(2)+'%'],['未电离比例',(100*(1-x/C)).toFixed(2)+'%']],
   title:'哪个量不随稀释而变？',note:'固定温度，稀释使电离度增大，OH⁻ 浓度反而降低，Kᵦ 不变。固定起始浓度，表中温度升高时 Kᵦ 增大。'}
 }
})

const hydroSteps=[
 ['CH₃COO⁻','CH₃COOH',1.7e-5,'Kₐ'],
 ['CO₃²⁻','HCO₃⁻',5.6e-11,'Kₐ₂'],
 ['HCO₃⁻','H₂CO₃',4.2e-7,'Kₐ₁']
]
register('kh','水解常数怎样由电离常数求得','332',[113,107,108,150,100],['水解平衡常数','分步水解','电离常数','离子积','碳酸根','醋酸根'],{
 tip:'分别为醋酸根和碳酸根找出要逆写的电离式，比较碳酸根的第一步水解和碳酸的哪一步电离对应。',
 start:{which:0,solve:0},controls:[option('which','发生水解的离子',['CH₃COO⁻','CO₃²⁻','HCO₃⁻']),option('solve','推导进度',['原式','逆写','相加'])],
 help:['采用第 113 页的推导与附录数值。取室温 Kw＝1.0×10⁻¹⁴ mol²·L⁻²。平衡方程式逆写，常数取倒数。方程式相加，常数相乘。','碳酸根第一步水解生成 HCO₃⁻，对应 HCO₃⁻ 的电离。第二步水解生成 H₂CO₃，对应 H₂CO₃ 的第一级电离。单独考察 HCO₃⁻ 的水解时不同时求其电离平衡或最终 pH。'],
 scene({which:i,solve:a}){
  const [base,acid,k,sym]=hydroSteps[i],terms=[acid,base+' ＋ H⁺']
  const row=(j,k,eq,expr,c,bg)=>rect(16,20+j*98,728,79,bg,10)+word(36,49+j*98,k,GREY,17,'start')+word(36,82+j*98,eq,c,21,'start')+word(717,79+j*98,expr,c,21,'end')
  return {eq:base+' ＋ H₂O ⇌ '+acid+' ＋ OH⁻',sub:'室温　·　水的离子积 Kw ＝ 1.0×10⁻¹⁴ mol²·L⁻²',
   image:row(0,'水的电离','H₂O ⇌ H⁺ ＋ OH⁻','Kw',BLUE,'#e8f1fb')
    +row(1,a?'逆写电离反应':'相应弱酸的电离',(a?terms.reverse():terms).join(' ⇌ '),a?'1 / '+sym:sym,AMBER,'#fff0de')
    +row(2,'所求水解反应',a===2?base+' ＋ H₂O ⇌ '+acid+' ＋ OH⁻':'使 H⁺ 在两式相加时抵消',a===2?'Kₕ ＝ Kw / '+sym:'Kₕ ＝ ？',TEAL,'#e1f4ef'),
   metrics:[['对应的电离常数',sym],['电离常数 / (mol·L⁻¹)',sci(k)],['Kₕ / (mol·L⁻¹)',a===2?sci(kw/k):'待求']],
   title:i?'第一步水解对应哪级电离？':'为什么要逆写电离式？',
   note:i?'CO₃²⁻ 第一步结合 H⁺ 生成 HCO₃⁻，对应 Kₐ₂。第二步水解才对应 Kₐ₁。逐个比较两步水解常数。':'逆写醋酸的电离式，消去水电离产生的 H⁺。方程式相加时常数相乘，因此 Kₕ＝Kw / Kₐ。'}
 }
})

register('foam','两种离子怎样相互促进水解','332',[114,115,116],['相互促进水解','泡沫灭火器','氢氧化铝','碳酸氢根','水解平衡'],{
 tip:'分别写出两种离子的水解方向，核对氢离子和氢氧根的数目，再合并成总离子方程式。',
 start:{amount:0,solve:0},controls:[option('amount','配平时 HCO₃⁻ 的系数',['1','2','3']),option('solve','观察阶段',['分开水解','抵消中间项'])],
 help:['根据第 114—115 页思考题，沿用教材总式简化铝离子的多步水解。独立水解时通常程度很小，不能直接把平衡式写成完全反应。','合并后 3H⁺ 与 3OH⁻ 结合，3H₂CO₃ 可转化为 3CO₂ 与 3H₂O。二氧化碳逸出且氢氧化铝析出时，反应进行较充分。系数只用于纸面配平。'],
 scene({amount:i,solve:a}){
  const m=i+1,k=m===1?'':m,ok=m===3&&a
  const row=(y,key,eq,c,bg)=>rect(16,y-44,728,75,bg,12)+word(36,y,key,c,18,'start')+word(718,y,eq,c,21,'end')
  return {eq:ok?'Al³⁺ ＋ 3HCO₃⁻ → Al(OH)₃↓ ＋ 3CO₂↑':'铝离子与碳酸氢根的水解',sub:'只作方程式配平　·　观察酸性和碱性产物怎样相互消耗',
   image:row(60,'铝离子水解','Al³⁺ ＋ 3H₂O ⇌ Al(OH)₃ ＋ 3H⁺',BLUE,'#e8f1fb')
    +row(151,'碳酸氢根水解',k+'HCO₃⁻ ＋ '+k+'H₂O ⇌ '+k+'H₂CO₃ ＋ '+k+'OH⁻',TEAL,'#e1f4ef')
    +list(3,j=>{const x=154+224*j
     return j<m&&a?pill(x,245,169,53,'H₂O',INK,'#e9f2fa',21):pill(x-45,245,79,53,'H⁺',BLUE,'#e8f1fb')+(j<m?pill(x+45,245,79,53,'OH⁻'):pill(x+45,245,79,53,'？',GREY,'#edf2f5'))})
    +word(380,306,ok?'反应生成气体和沉淀，有利于水解进一步进行':'每个 H⁺ 需要配对一个 OH⁻',INK,19),
   metrics:[['H⁺ 系数','3'],['OH⁻ 系数',m],['尚未配对的 H⁺',3-m]],
   title:ok?'气体和沉淀分别是什么？':'中间项能否完全消去？',note:ok?'碳酸可分解成水和 CO₂，铝离子水解形成 Al(OH)₃ 沉淀。消去中间项，核对电荷和原子守恒。':'先观察两式中 H⁺ 和 OH⁻ 左右的系数，使二者恰好配对，再切换到“抵消中间项”核对。'}
 }
})


register('barium','酸为什么改变两种钡盐的溶解趋势','333',[121,122,120,151],['碳酸钡','硫酸钡','沉淀溶解平衡','共同离子','钡离子','溶度积'],{
 tip:'先比较两种盐在水中的溶解，再判断酸消耗哪一种阴离子。最后改变平衡时的硫酸根浓度，反算游离钡离子浓度。',
 start:{mode:1,so4:35},controls:[option('mode','比较条件',['水中','酸性影响','硫酸根过量']),{...slider('so4','平衡 SO₄²⁻ 浓度',1,50,1,x=>(x/100).toFixed(2)+' mol·L⁻¹'),when:s=>s.mode===2}],
 help:['第 121 页给出 BaCO₃ 和 BaSO₄ 的溶度积。图中水中状态只比较难溶盐的溶度积，不把碳酸根水解忽略后所得数值当作实测溶解度。','沿用教材简化，酸可显著消耗碳酸根并生成气体。硫酸根没有相应的气体逸出，酸对其影响小得多。忽略 HSO₄⁻ 等物种分布。','在 BaSO₄ 固体存在、平衡硫酸根浓度已知时，可由 Kₛₚ 算得 c(Ba²⁺)。按教材浓度近似，忽略活度和离子缔合。仅用于化学计算。'],
 scene({mode:m,so4:s}){
  const c=s/100,x=1.1e-10/c
  const card=(i,ox,k,color,bg)=>{const cx=i?569:191
   return rect(cx-173,12,346,290,bg,13)+word(cx,60,'Ba'+ox+' ⇌ Ba²⁺ ＋ '+ox+'²⁻',color,21)
    +word(cx,105,'Kₛₚ ＝ '+k,INK,20)
    +line(cx-140,130,cx+140,130,color,1.6,dash)
    +word(cx,175,m?i?'不产生同类气体':'CO₃²⁻ 与 H⁺ 反应':'沉淀与离子处于平衡',color,19)
    +word(cx,220,m?i?'酸的影响相对较小':'CO₂ 逸出，Q 降低':'Q ＝ Kₛₚ',INK,19)
    +word(cx,272,m?i?'仍然难溶':'促进固体溶解':'固体存在',color,21)}
  const X=v=>66+770*v,Y=v=>252-90*(Math.log10(v)+10)
  return {eq:m===2?'c(Ba²⁺) ＝ Kₛₚ / c(SO₄²⁻)':'BaCO₃ 与 BaSO₄ 的沉淀溶解平衡',sub:'室温浓度模型　·　Kₛₚ 单位均为 mol²·L⁻²　·　化学原理示意',
   image:m!==2?card(0,'CO₃','5.1×10⁻⁹',AMBER,'#fff0de')+card(1,'SO₄','1.1×10⁻¹⁰',TEAL,'#e1f4ef'):
    word(68,25,'c(Ba²⁺) / (mol·L⁻¹)　对数刻度',INK,18,'start')+list(3,i=>line(66,252-90*i,453,252-90*i)+word(54,257-90*i,'10'+sup(i-10),GREY,16,'end'))
    +list(6,i=>word(X(i*.1),278,(i*.1).toFixed(1),GREY,16))+word(261,309,'c(SO₄²⁻) / (mol·L⁻¹)',INK,18)
    +path(curve(t=>[X(.01+.49*t),Y(1.1e-10/(.01+.49*t))]),TEAL,4)+line(X(c),Y(x),X(c),252,GREY,2,dash)+dot(X(c),Y(x))
    +word(611,67,'c(Ba²⁺) 约为',GREY,18)+word(611,118,'1.1×10⁻¹⁰',INK,22)+line(518,136,704,136,INK)+word(611,172,c.toFixed(2),INK,21)+pill(611,239,256,53,sci(x)+' mol·L⁻¹',TEAL,'#e1f4ef',21),
   metrics:m===2?[['钡离子 / (mol·L⁻¹)',sci(x)],['硫酸根 / (mol·L⁻¹)',c.toFixed(2)],['Q / Kₛₚ','1']]:[['更小的 Kₛₚ','BaSO₄'],['反应消耗 CO₃²⁻',m?'显著':'未加酸'],['比较对象','同为 1∶1 型']],
   title:m===2?'为什么要用平衡浓度？':'酸会消耗哪个平衡中的阴离子？',note:m===2?'有 BaSO₄ 固体共存时，硫酸根平衡浓度越大，游离钡离子浓度越小。调到 0.35 mol·L⁻¹，核对第 122 页。':'酸性条件下碳酸根浓度降低，碳酸钡的 Q 变小，固体继续溶解。难溶于水的盐在不同介质中可能表现不同。'}
 }
})

register('cave','二氧化碳与碳酸钙的去向','333',[122,123,137],['溶洞','钟乳石','碳酸钙','珊瑚','沉淀溶解平衡','二氧化碳'],{
 tip:'比较含二氧化碳的水经过石灰岩和水滴进入溶洞的过程，再把相同的平衡分析迁移到海水情境。',
 start:{sea:0,co2:1},controls:[option('sea','观察环境',['溶洞','海水']),option('co2','溶解的 CO₂',['增加','减少'])],time:timeline('固相与溶液之间的转移',7,4),
 help:['第 122—123 页把石灰岩和珊瑚中的过程概括为同一个反应。温度和其他条件相近时，二氧化碳逸出或被消耗有利于碳酸钙析出，溶解的二氧化碳增多则不利于析出。','图中每个圆点表示一个钙元素计量单位，蓝色为溶液中的钙，浅色为固体中的钙。图示假设扰动足以改变沉积量。真实沉积还受酸碱度、过饱和度、成核和生物过程影响。未按时间和比例绘制。'],
 scene({sea:s,co2:c},t){
  const u=c?1-t:t
  const rock=(x,y,k)=>circle(x,y,13,k?'#fefbf1':BLUE,k?'#a6916c':'white',2)
  return {eq:'Ca²⁺ ＋ 2HCO₃⁻ ⇌ CaCO₃(s) ＋ CO₂ ＋ H₂O',sub:'圆点只追踪钙元素　·　浅色属于固相，蓝色属于水相　·　按整体趋势示意',
   image:rect(16,87,429,183,grad('water'),12)+path('M16 266L127 258L234 264L370 257L445 261V292H16Z','#b8a17a',2,'#e6d8b8')
    +list(4,i=>rock(72+i*104,277,true))+list(12,i=>{
     const j=i%4,k=Math.floor(i/4),f=ease(u),x=76+j*99,y=112+k*46
     return rock(blend(x, x+Math.sin(7*i)*20,f),blend(188+k*28,y+Math.cos(i)*7,f),f<.3)})
    +arrow(c?'M221 132V24':'M221 24V132',AMBER,false,4)+word(248,49,c?s?'CO₂ 被消耗':'CO₂ 逸出':'CO₂ 溶入水中',AMBER,18,'start')
    +word(227,312,s?'海水中的钙质沉积':'石灰岩与含 CO₂ 的水',INK,18)
    +word(605,61,c?'溶解的 CO₂ 减少':'溶解的 CO₂ 增加',INK,20)+arrow('M603 82V124',GREY,false,3)
    +pill(605,159,250,56,c?'反应向右移动':'反应向左移动')+arrow('M603 197V238',GREY,false,3)
    +word(605,275,c?'更有利于 CaCO₃ 析出':'更有利于 CaCO₃ 溶解',TEAL,19),
   metrics:[['钙的转移趋势',c?'溶液 → 固体':'固体 → 溶液'],['扰动因素','溶解的 CO₂'],['温度假定','不变']],
   phase:t===1?'变化后':t?'转移中':'变化前',title:s?'藻类为什么影响碳酸钙沉积？':'钟乳石为何逐渐生长？',note:s?'光合作用消耗二氧化碳，在其他条件相近时有利于碳酸钙析出。图中只考察化学平衡，不能预测珊瑚的实际生长。':'含 CO₂ 的水能溶解部分石灰岩。水滴进入洞内，溶解的 CO₂ 减少时有利于 CaCO₃ 析出。反复沉积可形成钟乳石。'}
 }
})

register('scale','水垢中的镁为什么转为氢氧化物','333',[125,120,128,151],['水垢','碳酸镁','氢氧化镁','沉淀转化','水解','醋酸'],{
 tip:'改变 OH⁻ 浓度，把碳酸镁和氢氧化镁各自能维持的 Mg²⁺ 饱和浓度画在同一坐标系中。',
 start:{oh:4.0,co:1},controls:[slider('oh','−lg c(OH⁻)',3,6,.01,v=>v.toFixed(2)),option('co','c(CO₃²⁻) / (mol·L⁻¹)',['0.001','0.010','0.10'])],
 help:['第 125 页说明碳酸根水解使 OH⁻ 浓度增大，MgCO₃ 可逐渐转化为 Mg(OH)₂。第 151 页给出 18—25 ℃ 的溶度积数据。这里仅用室温常数演示判断，不能直接用来计算热水中的实际沉积。','把两种阴离子游离浓度作为已给条件。分别除以 c(CO₃²⁻) 或 c²(OH⁻) 求两个饱和阈值，取同一 Mg²⁺ 浓度与之比较。各浓度均用 mol·L⁻¹。','假设初始溶液与 MgCO₃(s) 平衡，比较此时 Mg(OH)₂ 的 Q 与 Kₛₚ。忽略水解程度的定量反馈、络合和活度，未模拟转化速率。加入酸会消耗 OH⁻ 和 CO₃²⁻，促进水垢溶解。'],
 scene({oh:p,co:i}){
  const c=10**(i-3),x=10**(-p),a=6.8e-6/c,b=5.6e-12/(x*x),r=a/b
  const X=v=>59+(v-3)*135,Y=v=>257-(Math.log10(v)+6)*29
  return {eq:'MgCO₃(s) ＋ 2OH⁻ ⇌ Mg(OH)₂(s) ＋ CO₃²⁻',sub:'室温模型　·　起始与 MgCO₃ 固体平衡　·　浓度均用 mol·L⁻¹',
   image:word(64,27,'Mg²⁺ 饱和浓度　对数刻度',INK,19,'start')
    +list(8,j=>line(59,257-j*29,464,257-j*29)+word(49,263-j*29,'10'+sup(j-6),GREY,16,'end'))
    +list(7,j=>word(X(3+j*.5),282,3+j*.5,GREY,16))+word(261,311,'−lg c(OH⁻)',INK,18)
    +line(59,Y(a),464,Y(a),BLUE,4)+line(59,Y(5.6e-6),464,Y(5.6),TEAL,4)
    +line(X(p),50,X(p),257,GREY,2,dash)+dot(X(p),Y(a),BLUE)+dot(X(p),Y(b))
    +line(490,24,490,296)+word(620,48,'MgCO₃ 的阈值',BLUE,19)+word(620,84,sci(a),BLUE,23)
    +word(620,141,'Mg(OH)₂ 的阈值',TEAL,19)+word(620,177,sci(b),TEAL,23)
    +pill(620,242,240,51,r>1?'氢氧化镁可析出':'氢氧化镁未饱和',r>1?TEAL:AMBER,r>1?'#e1f4ef':'#fff0de',19),
   metrics:[['Mg(OH)₂ 的 Q / Kₛₚ',sci(r,3)],['c(OH⁻)',sci(x,3)],['c(CO₃²⁻)',sci(c)]],
   title:'不同类型的 Kₛₚ 能直接比较吗？',note:'应比较同一离子的饱和浓度。横轴向左，OH⁻ 浓度增大，生成 Mg(OH)₂ 所需的 Mg²⁺ 浓度下降。蓝线高于绿线时可析出。'}
 }
})


const ionicCases=[
 ['Na₂SO₄ ＋ BaCl₂','Ba²⁺ ＋ SO₄²⁻','BaSO₄↓','2Na⁺ ＋ 2Cl⁻','生成沉淀','硫酸根和钡离子结合形成白色沉淀。只消去两边都存在且数量相等的可溶性离子。'],
 ['CH₃COONa ＋ HCl','H⁺ ＋ CH₃COO⁻','CH₃COOH','Na⁺ ＋ Cl⁻','生成弱酸','醋酸钠易溶且完全电离，醋酸只部分电离。写离子方程式时醋酸用化学式表示。'],
 ['Na₂CO₃ ＋ 2HCl','2H⁺ ＋ CO₃²⁻','H₂O ＋ CO₂↑','2Na⁺ ＋ 2Cl⁻','放出气体','足量酸能使碳酸根转化为二氧化碳和水。若酸的量不同，应考虑碳酸氢根能否继续转化。'],
 ['2KI ＋ Br₂','2I⁻ ＋ Br₂','I₂ ＋ 2Br⁻','2K⁺','氧化还原','碘离子失去电子，溴分子得到电子。反应物中的溴单质保留分子形式，溶液中的钾离子可以消去。']
]
register('ioncase','哪些微粒能够从等式两侧消去','334',[127,128,129,130],['离子反应','离子方程式','沉淀','弱电解质','气体','氧化还原反应'],{
 tip:'先按溶液组成写出等式两边的主要微粒，再消去数量相等的旁观离子。比较四类反应中哪些离子的浓度降低。',
 start:{example:0,cancel:0},controls:[option('example','反应物组合',['两种盐','醋酸盐与酸','碳酸盐与酸','碘盐与溴'],2),option('cancel','书写离子方程式',['展开','标旁观离子','消去'])],
 help:['选自第 127 页的四组反应物，按常用离子方程式规则书写。各组按图中计量数考虑，反应物浓度足以观察相应现象。','只显示参与计量的微粒，忽略少量水解等过程。净离子方程式应同时满足原子守恒和电荷守恒。'],
 scene({example:i,cancel:s}){
  const [raw,left,right,same,type,note]=ionicCases[i]
  const row=(y,str,c,bg)=>rect(25,y-43,710,70,bg,11)+word(s===2?380:222,y,str,c,24)
   +(s<2?word(408,y,'＋',GREY,22)+word(562,y,same,s?AMBER:c,24)+(s?line(446,y-8,678,y-8,RED,3):''):'')
  return {eq:'反应物　'+raw,sub:'按式中计量比讨论　·　只显示需要书写的微粒',
   image:row(70,left,BLUE,'#e7f1fd')+arrow('M380 113V158',GREY,false,3)+row(214,right,TEAL,'#def3ed')
    +word(380,294,s===2?left+' → '+right:s?'消去种类、数量都未变的离子':'比较反应前、后的微粒组成',s===2?TEAL:INK,22),
   metrics:[['反应特点',type],['左侧净电荷',s===2&&i===3?'−2':'0'],['右侧净电荷',s===2&&i===3?'−2':'0']],
   title:s===2?'还要检查哪些守恒关系？':'哪些离子在两边都存在？',note}
 }
})

const ionTests=[
 ['Ag⁺','Cl⁻','白色沉淀','Ag⁺ ＋ Cl⁻ → AgCl↓','#fdfdfd','AgCl','在教材条件下沉淀不溶于稀硝酸。含有能与银离子生成相似沉淀的其他离子时，需要排除干扰。'],
 ['Ba²⁺','SO₄²⁻','白色沉淀','Ba²⁺ ＋ SO₄²⁻ → BaSO₄↓','#fdfdfd','BaSO₄','同样是白色沉淀，硫酸钡的组成与氯化银不同。根据反应离子和在稀盐酸中的溶解情况补充证据。'],
 ['Ag⁺','I⁻','黄色沉淀','Ag⁺ ＋ I⁻ → AgI↓','#f4d650','AgI','同一个银离子分别与氯离子和碘离子形成不同颜色的沉淀。条件不明确时还需排除其他可能。'],
 ['SCN⁻','Fe³⁺','溶液呈血红色','Fe³⁺ ＋ SCN⁻ ⇌ [Fe(SCN)]²⁺','#a0221e','配离子','血红色来自溶液中的配离子，观察时要区分溶液变色和有色沉淀析出。']
]
register('iontest','从特征现象判断离子','334',[131,65,151],['离子检验','氯化银','硫酸钡','碘化银','硫氰酸根','铁离子','配离子'],{
 tip:'先根据反应离子和现象推断另一种离子，再核对方程式。比较两份白色沉淀为什么可能来自不同的反应。',
 start:{test:0,reveal:0},controls:[option('test','现象记录',['甲','乙','丙','丁']),option('reveal','推断依据',['只看现象','查看反应'])],
 help:['限定待检离子为 Cl⁻、SO₄²⁻、I⁻、Fe³⁺ 中的一种，假定试剂离子与待检离子刚混合时浓度各为 0.010 mol/L。25 ℃ 下按浓度估算，若甲中待检离子为 SO₄²⁻，Ag₂SO₄ 的浓度商为 1.0×10⁻⁶，低于附录第 151 页的溶度积 1.2×10⁻⁵，无法解释白色沉淀。已排除其他干扰。图中颜色、颗粒和沉淀量仅作示意。','第 131 页的现象并不意味着在任意未知混合物中可以直接得出唯一结论。Fe³⁺ 与 SCN⁻ 的显色按第 65 页简化为 1∶1 配离子。'],
 scene({test:i,reveal:s}){
  const [react,target,seen,eq,c,out,note]=ionTests[i]
  const vessel='M48 36V209Q48 288 128 288Q208 288 208 209V36'
  return {eq:s?eq:'反应离子为 '+react+'，另一种离子是什么？',sub:'Cl⁻、SO₄²⁻、I⁻、Fe³⁺ 四选一　·　混合时两者初浓度各 0.010 mol/L',
   image:path(vessel,'#7494ad',3,grad('glass'))+path('M53 102V210Q53 283 128 283Q203 283 203 210V102Z','none',0,i===3?c:grad('water'))
    +line(43,35,213,35,GREY,3)+(i<3?list(61,j=>{const y=116+147*((11*j)%61)/61,x=128+55*Math.sin(j*12.74)
     return circle(x,y,5+(j%4),c,'#b9b293',.85)}):'')
    +word(482,51,'记录中已知的反应离子',GREY,19)+word(482,94,react,BLUE,27)+pill(482,148,409,51,seen,INK,'#edf2f8',22)
    +arrow('M482 185V217',GREY,false,3)+word(482,263,s?'待检离子为 '+target:'据此推断待检离子',TEAL,24),
   metrics:[['现象记录','甲乙丙丁'[i]],['待检离子',s?target:'待推断'],['主要产物',s?out:'待推断']],
   title:s?'现象能单独作为依据吗？':'沉淀还是溶液本身变色？',note:s?note:'先观察液体中有无固体，再比较颜色。切换甲和乙，找出相同现象背后不同的反应条件。'}
 }
})

register('ionk','离子结合与沉淀溶解的方向','334',[131,130,120,100],['平衡常数判据','离子反应','浓度商','溶度积','水的离子积','反应方向'],{
 tip:'变换方程式书写方向，核对浓度商和平衡常数怎样改变。调节两种离子的浓度，检查同一条件下的实际变化趋势是否一致。',
 start:{pair:0,reverse:0,a:4,b:5},controls:[option('pair','离子对',['Ba²⁺、SO₄²⁻','H⁺、OH⁻']),option('reverse','方程式方向',['离子结合','逆过程']),slider('a','第一种离子浓度',2,9,.1,v=>sci(10**(-v),3)),slider('b','第二种离子浓度',2,9,.1,v=>sci(10**(-v),3))],
 help:['按第 131 页省略平衡常数单位，所有离子浓度均用 mol·L⁻¹ 表示。取 25 ℃ 理想稀溶液，Kₛₚ(BaSO₄)＝1.1×10⁻¹⁰，Kw＝1.0×10⁻¹⁴。','滑动得到的是假设的初始浓度，其他离子维持电中性。若离子尚未平衡，反应可能极快。硫酸钡按有少量固体存在讨论，不计反应完成后的具体组成。','按离子结合书写，Q 为两浓度乘积的倒数。逆写时 Q 和 K 同时取倒数。Q 和 K 的大小关系随书写方向改变，但化学变化的实际趋势不变。'],
 scene({pair:i,reverse:s,a,b}){
  const k=i?1e-14:1.1e-10,p=10**(-a-b),Q=s?p:1/p,K=s?k:1/k,d=Math.abs(p/k-1)<1e-10?0:p>k?1:-1
  const str=i?'H⁺ ＋ OH⁻':'Ba²⁺ ＋ SO₄²⁻',undissoc=i?'H₂O':'BaSO₄(s)',dir=d===0?'平衡':d===(s?-1:1)?'正向':'逆向'
  const Kstr=i?'Kw':'Kₛₚ',desc=d===0?'处于平衡':d===1?i?'H⁺ 与 OH⁻ 结合':'硫酸钡析出':i?'水进一步电离':'硫酸钡溶解'
  const X=v=>380+Math.log10(v)*18
  return {eq:s?undissoc+' ⇌ '+str:str+' ⇌ '+undissoc,sub:'25 ℃　·　浓度单位为 mol·L⁻¹　·　硫酸钡按有固体共存判断',
   image:pill(184,38,334,51,s?'Q ＝ 两浓度之积':'Q ＝ 两浓度之积的倒数',BLUE,'#e5effa',19)
    +pill(576,38,334,51,s?'K ＝ '+Kstr:'K ＝ 1 / '+Kstr,TEAL,'#e3f3ee',21)
    +word(380,105,'Q / K　对数刻度',INK,19)+line(92,150,668,150,GREY,3)
    +list(9,j=>{const x=92+72*j
     return line(x,143,x,158,GREY)+word(x,184,j===4?'1':'10'+sup((j-4)*4),GREY,17)})
    +line(380,122,380,163,INK,3)+dot(X(Q/K),150,BLUE)
    +word(205,226,'Q ＜ K，正向',BLUE,19)+word(554,226,'Q ＞ K，逆向',TEAL,19)
    +pill(380,280,330,51,desc,TEAL,'#e4f4ed',21),
   metrics:[['浓度商 Q',sci(Q,3)],['平衡常数 K',sci(K,3)],['按上式判断',dir]],
   title:'逆写会改变实际趋势吗？',note:'逆写时 Q 和 K 都取倒数，实际变化趋势不变。'}
 }
})


const coexistSets=[
 [['K⁺','NH₄⁺','HCO₃⁻','OH⁻'],[1,2,3],'NH₄⁺ ＋ OH⁻ → NH₃·H₂O','HCO₃⁻ ＋ OH⁻ → CO₃²⁻ ＋ H₂O','强碱能使铵根转化为弱碱，也能消耗碳酸氢根。碱性条件下要逐项核对。'],
 [['Fe³⁺','Zn²⁺','SO₄²⁻','I⁻'],[0,3],'2Fe³⁺ ＋ 2I⁻ → 2Fe²⁺ ＋ I₂','电子从 I⁻ 转移给 Fe³⁺','铁离子有氧化性，碘离子有还原性。两者会发生氧化还原反应，不能只检查是否会产生沉淀。'],
 [['H⁺','K⁺','NO₃⁻','HSO₃⁻'],[0,3],'H⁺ ＋ HSO₃⁻ → H₂O ＋ SO₂↑','另需考虑酸性硝酸根的氧化性','酸性条件下，亚硫酸氢根能与氢离子结合，还可能被氧化。这里只列出排除大量共存的一条依据。'],
 [['Ca²⁺','Na⁺','SO₄²⁻','CO₃²⁻'],[0,3],'Ca²⁺ ＋ CO₃²⁻ → CaCO₃↓','同样要留意微溶的硫酸钙','碳酸钙难溶，钙离子、碳酸根都大量存在时易形成沉淀。硫酸钙能否析出也取决于浓度。'],
 [['K⁺','Na⁺','Cl⁻','NO₃⁻'],[],'无明显离子反应','均为易溶强电解质的常见离子','在常温稀水溶液中，没有足以显著降低这些离子浓度的反应。大量共存还应满足电荷守恒。']
]
register('ionsort','哪些离子可以大量共存','334',[138,127,128,129,130],['离子共存','氧化还原反应','离子反应','离子方程式','铵根','亚硫酸氢根'],{
 tip:'先按沉淀、酸碱、气体和氧化还原反应逐一检查。选择能否大量共存，核对足以排除共存的离子对。',
 start:{set:0,guess:0},controls:[option('set','离子组',['①','②','③','④','对照']),option('guess','能否大量共存',['待判断','能','不能'])],
 help:['①—④ 为第 138 页第 1 题，对照组为补充练习。假定常温水溶液，不另加其他试剂，待比较的离子拟达到较大浓度。','着色表示足以判断的一组反应物，不是列举所有反应。大量共存与平衡时仍有微量离子存在并不矛盾。'],
 scene({set:i,guess:g}){
  const [ions,active,eq,hint,note]=coexistSets[i],no=active.length>0,ok=g===1+Number(no)
  return {eq:'常温水溶液中的离子共存',sub:i===4?'补充练习　·　对照组':'教材第 138 页第 1 题　·　第 '+(i+1)+' 组',
   image:word(380,42,g&&no?'着色的反应物提供一条判断依据':'检查每种离子与其他离子之间的关系',INK,20)
    +list(4,j=>{const marked=g&&active.includes(j)
     return pill(111+179*j,109,161,77,ions[j],marked?AMBER:BLUE,marked?'#ffedd9':'#e9f2fb',24)})
    +word(380,211,g?eq:'有沉淀、弱电解质或气体生成吗？',TEAL,23)
    +word(380,276,g?hint:'会发生氧化还原反应吗？',INK,20),
   metrics:[['离子种类','4 种'],['你的判断',['待判断','能','不能'][g]],['核对结果',g?ok?'正确':'再想一想':'待选择']],
   title:g?no?'哪一对离子会发生反应？':'对照组有什么共同点？':'先找哪类离子？',note:g?note:'标出明显的酸性或碱性离子，再看有没有能生成难溶物的离子对，最后检查氧化性和还原性。'}
 }
})

const equationReview=[
 ['NaOH 溶液和盐酸','OH⁻ ＋ H⁺ → H₂O','OH⁻ ＋ H⁺ → H₂O','正确','强酸和强碱中的氢离子、氢氧根按等物质的量结合成水，两侧原子数相同、电荷相等。'],
 ['硫酸铜溶液和过量氢氧化钡','Ba²⁺ ＋ SO₄²⁻ → BaSO₄↓','Cu²⁺ ＋ 2OH⁻ ＋ Ba²⁺ ＋ SO₄²⁻ → Cu(OH)₂↓ ＋ BaSO₄↓','漏写反应','铜离子也与氢氧根生成沉淀。钡离子和氢氧根的用量要符合氢氧化钡的组成比。'],
 ['铜和硝酸银溶液','Cu ＋ Ag⁺ → Cu²⁺ ＋ Ag','Cu ＋ 2Ag⁺ → Cu²⁺ ＋ 2Ag','电荷不守恒','一个铜原子失去两个电子，两个银离子各得到一个电子。只配平原子没有保证电荷也守恒。'],
 ['氯化铝溶液和过量氢氧化钠','Al³⁺ ＋ 3OH⁻ → Al(OH)₃↓','Al³⁺ ＋ 4OH⁻ → [Al(OH)₄]⁻','忽略过量','生成的氢氧化铝还会与过量的强碱反应，按水溶液中形成四羟基合铝酸根表示。'],
 ['碳酸钙和过量盐酸','CO₃²⁻ ＋ H⁺ → H₂O ＋ CO₂↑','CaCO₃ ＋ 2H⁺ → Ca²⁺ ＋ H₂O ＋ CO₂↑','拆写与配平','难溶的碳酸钙应保留化学式。足量酸使每个碳酸根消耗两个氢离子，注意产物中还有钙离子。']
]
register('eqfix','逐项核对离子方程式','334',[138,127,128,129,130],['离子方程式','离子反应','电荷守恒','原子守恒','过量'],{
 tip:'先检查原子和电荷，再结合试剂用量判断是否漏写反应。比较表面配平与化学事实相符的区别。',
 related:[[1,24]],start:{q:1,pick:0},controls:[option('q','第 138 页第 2 题',['①','②','③','④','⑤']),option('pick','判断上式',['未答','正确','有误'])],
 help:['五个待判断的式子来自第 138 页第 2 题。只讨论通常的水溶液，不计微量副反应。所列订正采用水合配离子 [Al(OH)₄]⁻ 表示强碱性水溶液中的铝。','第②题显示离子反应必须完整。第③题检查电荷守恒。第④题考虑过量试剂，参见必修第二册第 24 页。第⑤题还要考虑微溶、难溶物的拆写。'],
 scene({q:i,pick:p}){
  const [condition,before,after,error,why]=equationReview[i]
  return {eq:condition,sub:'第 138 页第 2 题　·　上方是待判断的式子',
   image:rect(15,15,730,120,'#fff0e2',12)+word(36,51,'待判断',AMBER,17,'start')+word(380,101,before,INK,23)
    +arrow('M380 145V180',GREY,false,3)+rect(15,190,730,118,'#e4f5ed',12)+word(36,226,p?'核对':'检查顺序',TEAL,17,'start')
    +word(380,275,p?after:'拆写　→　守恒　→　反应是否完整　→　用量',TEAL,i===1?19:22),
   metrics:[['题号',i+1],['方程式判断',p?error:'待答'],['作答情况',p?p===1+Number(i!==0)?'正确':'再想一想':'待选择']],
   title:p?'为什么这样写？':'只检查电荷守恒够吗？',note:p?why:'先圈出反应物的状态和用量，再看哪些微粒实际参与了反应。判断后可查看订正及理由。'}
 }
})

register('burettetype','滴定管结构与使用前的检查','334',[133,134,135],['酸式滴定管','碱式滴定管','聚四氟乙烯','滴定管','气泡','读数'],{
 tip:'分别为盐酸和氢氧化钠溶液选择滴定管，观察控制液流的部件，再判断尖嘴中的气泡会带来什么影响。',
 start:{fluid:0,kind:0,air:0},controls:[option('fluid','待盛溶液',['盐酸','氢氧化钠溶液']),option('kind','滴定管',['酸式','碱式','通用型']),option('air','读初值时的尖嘴',['充满溶液','有气泡'])],
 help:['第 133—134 页介绍传统玻璃旋塞酸式滴定管、带橡胶管和玻璃珠的碱式滴定管，以及聚四氟乙烯活塞的通用滴定管。图中局部放大，液体用蓝色示意。','湿润后的滴定管应以待盛溶液润洗，读初值前排除尖嘴气泡。读数记录到 0.01 mL，流出体积为终读数减初读数。','模型讨论的读数偏差仅指起初有气泡而终读数时气泡消失的情形。三次重复测量取可靠结果的平均值，重复本身无法消除系统误差。'],
 scene({fluid:f,kind:i,air:a}){
  const fit=i===2||i===f,control=['玻璃旋塞','玻璃珠与橡胶管','聚四氟乙烯活塞'][i],color=i===1?'#d4b686':'#8cabbf'
  return {eq:['酸式滴定管','碱式滴定管','酸碱通用滴定管'][i]+'　·　'+(f?'NaOH 溶液':'盐酸'),sub:'局部放大示意　·　蓝色代表待盛溶液',
   image:path('M100 17V112L119 137V250L124 295H136L141 250V137L160 112V17','#7494ad',3,grad('glass'))
    +path('M107 17V109L125 134V248L128 292H132L135 248V134L153 109V17','none',0,grad('blue'))
    +list(9,j=>line(100,21+j*10,100+(j%5?15:27),21+j*10,GREY,2))
    +(i===1?rect(111,144,38,84,color,9,AMBER)+circle(130,186,16,grad('glass'),GREY,2):
      rect(66,169,146,34,i===2?'#f3f7fa':grad('glass'),13,color,2)+rect(59,149,21,74,color,6)+circle(130,186,23,i===2?'#fff':grad('glass'),GREY,2)+line(130,170,130,202,BLUE,5))
    +(a?circle(130,239,8,'white',BLUE,1.5):'')
    +line(i===1?153:214,186,293,186,GREY,1.5,dash)+word(306,193,control,INK,20,'start')
    +line(145,242,293,242,a?AMBER:TEAL,1.5,dash)+word(306,249,a?'初读数时有气泡':'尖嘴内已充满溶液',a?AMBER:TEAL,20,'start')
    +pill(492,54,420,52,fit?'适合所选溶液':'应更换滴定管',fit?TEAL:AMBER,fit?'#e4f5ed':'#fff0dd',22)
    +word(492,123,i===2?'可盛放这两种溶液':i===1?'常用于碱性溶液':'常用于酸性溶液',INK,20),
   metrics:[['所选器材',fit?'适合':'不适合'],['尖嘴状态',a?'应排气':'无气泡'],['读数精度','0.01 mL']],
   title:a?'若气泡在滴定中消失呢？':'为什么要先润洗？',note:a?'读数差包含填补气泡体积的液体，实际进入锥形瓶的体积较小。若按读数差计算，标准液用量会偏大。':'待盛溶液润洗可减少残留水造成的稀释。使用前先检查是否漏液，再洗涤、润洗、装液和排气。'}
 }
})


const roughSalt=[
 ['Mg²⁺','2OH⁻','Mg(OH)₂↓','Mg²⁺ ＋ 2OH⁻ → Mg(OH)₂↓','OH⁻','OH⁻ 可与 H⁺ 结合成水。注意只讨论固体已分离的溶液，否则氢氧化镁也会与酸反应。'],
 ['Ca²⁺','CO₃²⁻','CaCO₃↓','Ca²⁺ ＋ CO₃²⁻ → CaCO₃↓','CO₃²⁻','过量的碳酸根可结合氢离子，形成水和二氧化碳。碳酸钙固体存在时也会与酸反应。'],
 ['SO₄²⁻','Ba²⁺','BaSO₄↓','SO₄²⁻ ＋ Ba²⁺ → BaSO₄↓','Ba²⁺','虽然硫酸根可转入硫酸钡沉淀，但新增的钡离子也必须考虑。碳酸根可将其转移到固相。']
]
register('rawsalt','粗盐除杂时怎样追踪新增的离子','334',[135,128,121,151],['物质纯化','粗盐','除杂','沉淀','钡离子','碳酸根'],{
 tip:'逐个追踪粗盐中三种杂质离子的去向，再切换到过量情形，检查溶液中是否还存在新引入的杂质。',
 start:{ion:2,excess:0},controls:[option('ion','粗盐中的杂质离子',['Mg²⁺','Ca²⁺','SO₄²⁻']),option('excess','用于沉淀的离子',['只看主反应','考虑过量'])],
 help:['按第 135 页提出的粗盐纯化情境作离子收支练习。每种杂质单独讨论，浓度足以形成难溶物。第 121 页和附录可核对难溶物的溶度积。','忽略微量溶解及共沉淀，不与其他反应竞争。图中 Na⁺、Cl⁻ 仅代表希望保留的离子，数量不表示浓度。所示为一种可行的离子转化关系，不是实际操作方案。'],
 scene({ion:i,excess:e}){
  const [ion,agent,solid,eq,remain,note]=roughSalt[i],result=['OH⁻ ＋ H⁺ → H₂O','CO₃²⁻ ＋ 2H⁺ → H₂O ＋ CO₂↑','Ba²⁺ ＋ CO₃²⁻ → BaCO₃↓'][i]
  return {eq,sub:'单项分析　·　只显示这一种杂质和相应离子的主要反应',
   image:word(160,44,'原溶液',INK,20)+word(603,44,'反应结果',INK,20)
    +rect(19,62,284,157,'#e7f2fa',14)+rect(458,62,284,157,'#e7f2fa',14)
    +list(2,j=>pill(97+438*j,107,106,47,'Na⁺',BLUE,'white',21)+pill(221+438*j,107,106,47,'Cl⁻',BLUE,'white',21))
    +pill(159,168,148,48,ion,AMBER,'#ffecd5',21)+word(380,103,agent,TEAL,20)+arrow('M316 130H444',TEAL,false,3)
    +word(599,169,e?'溶液中还含有 '+remain:'忽略微量溶解',e?AMBER:GREY,19)
    +rect(458,184,284,35,'#e2dec9',8)+word(599,209,solid,INK,19)
    +pill(380,273,634,54,e?'另需考虑　'+result:'分离时应区分原有杂质和新引入的杂质',TEAL,'#e5f4ee',20),
   metrics:[['原杂质离子',ion],['转入固相',solid],['新引入的杂质',e?remain:'暂不考虑']],
   title:e?'过量会引入什么杂质？':'生成沉淀就能完成纯化吗？',note:e?note:'形成难溶物只是第一步，还要考虑固液分离、部分溶解以及过量试剂带来的新杂质。'}
 }
})

const atTwenty=[['NaCl',35.9],['NH₄HCO₃',21.7],['NaHCO₃',9.6],['NH₄Cl',37.2],['Na₂CO₃',21.5],['(NH₄)₂CO₃',100]]
register('salts','相同水量下六种盐的溶解限度','33P',[141,142,144],['表3-5-1','溶解度','碳酸氢钠','氯化铵','饱和溶液','制碱'],{
 tip:'把六种盐分别放在相同质量的水中比较。调整盐的总质量，找出只有碳酸氢钠超过溶解限度的区间。',
 start:{salt:2,mass:15},controls:[option('salt','观察哪一种盐',atTwenty.map(x=>x[0]),2),slider('mass','各自的盐质量',0,110,.1,v=>v.toFixed(1)+' g')],
 help:['按第 141 页表 3-5-1，20 ℃ 时每种盐分别在 100 g 水中达到溶解平衡。蓝灰色条为各自溶解度，绿色条标出所选盐，虚线表示假设投入的质量。','固体剩余量等于投入量减去溶解量。只讨论单盐在水中的溶解，按表值简化，不另计分解、水合或水解对组成的影响。','实际制碱体系有多种离子共存，温度和离子浓度都会影响析晶。单盐溶解度不足以定量预测碳酸氢钠的产量。'],
 scene({salt:i,mass:m}){
  const [title,S]=atTwenty[i],d=Math.min(m,S),x=v=>159+4.75*v
  return {eq:title+'　在 100 g 水中的溶解',sub:'20 ℃　·　六种盐分别与纯水接触　·　虚线标出每份盐的质量',
   image:list(6,j=>{const [salt,s]=atTwenty[j],y=36+41*j,c=j===i?TEAL:GREY
     return word(144,y+7,salt,c,19,'end')+rect(159,y-13,4.75*s,26,j===i?TEAL:'#b0c7dc',5)
      +word(716,y+7,s.toFixed(1),c,18,'end')})
    +line(x(m),9,x(m),264,AMBER,3,dash)+line(159,264,681,264,GREY)
    +list(6,j=>word(x(20*j),286,20*j,GREY,15))+word(410,312,'每 100 g 水中的盐质量 / g',INK,18),
   metrics:[['溶解度',S.toFixed(1)+' g'],['已溶解',d.toFixed(1)+' g'],['剩余固体',(m-d).toFixed(1)+' g']],
   title:m>S?'超出溶解度的部分在哪？':'还能继续溶解吗？',note:(m>S?'溶液已饱和，超出溶解度的部分以固体形式存在。':m===S?'恰好达到饱和。':'在这一温度下，还能再溶解 '+(S-m).toFixed(1)+' g。')+'实际母液含有多种离子，不能直接套用单盐数据。'}
 }
})

register('carbonation','氨盐水褪色与结晶的先后','33P',[142,141,140,145],['索尔维法','氨盐水','二氧化碳','碳酸氢钠','碳酸化','酚酞'],{
 tip:'暂停在酚酞完全褪色时，找出溶液中的主要含碳离子。继续播放，解释颜色消失和碳酸氢钠析出为何先后发生。',
 start:{lens:0,phen:0},controls:[option('lens','观察重点',['碳的去向','酸碱性']),option('phen','酚酞指示剂',['有','无'])],time:timeline('氨盐水的变化',12,4),
 help:['第 141 页图 3-5-2 显示现象次序，教材强调酚酞完全褪色之后才逐渐出现沉淀。此处仅按先后关系示意，不把动画时间对应到实验分钟数。','按第 142 页的总反应式解释微粒变化，未展开氨基甲酸铵等中间过程。不同反应阶段可重叠，pH、颜色与晶体数量没有定量对应关系。','是否出现可见固体还与温度、过饱和度及成核等有关。主产物为碳酸氢钠，后续才转化为纯碱。'],
 scene({lens:l,phen:p},t){
  const a=Math.min(Math.floor(t*4),4),color=p?0:Math.max(0,1-2*t)
  const stage=['氨盐水','形成 CO₃²⁻','HCO₃⁻ 增多','晶体出现','晶体增多']
  const eq=['NaCl → Na⁺ ＋ Cl⁻','2NH₃·H₂O ＋ CO₂ → CO₃²⁻ ＋ 2NH₄⁺ ＋ H₂O','CO₃²⁻ ＋ CO₂ ＋ H₂O → 2HCO₃⁻','Na⁺ ＋ HCO₃⁻ → NaHCO₃↓','Na⁺ ＋ HCO₃⁻ → NaHCO₃↓'][a]
  const colorState=p?'未加指示剂':color===0?'已褪色':t===0?'红色':'颜色变浅'
  const crystal=t<.75?0:1+Math.round((t-.75)*188)
  const messages=l?['氨盐水显碱性','氨水被消耗，pH 降低','酚酞的变色与 pH 有关','颜色变化先于可见结晶','褪色不能证明溶液呈中性']:['Na⁺、Cl⁻ 已存在','先主要生成 CO₃²⁻','HCO₃⁻ 浓度继续升高','达到析出条件','固相以 NaHCO₃ 为主']
  return {eq,sub:'以总式表示这一阶段的主要变化　·　只表示先后顺序',
   image:path('M36 38V224Q36 278 89 278H243Q296 278 296 224V38','#7699ac',3,grad('glass'))
    +path('M42 119V224Q42 272 89 272H243Q290 272 290 224V119Z','none',0,grad('water'))
    +'<g opacity="'+color+'">'+path('M42 119V224Q42 272 89 272H243Q290 272 290 224V119Z','none',0,'#e26499')+'</g>'
    +list(crystal,j=>{const x=88+157*((47*j)%49)/49,y=252-((13*j)%79)
     return rect(x-5,y-6,12,12,'#fff',2,'#b0bdc6',1.5,'transform="rotate('+(j*32%90)+' '+x+' '+y+')"')})
    +arrow('M164 38V85',GREY,false,3)+word(164,26,'CO₂',GREY,18)
    +word(165,310,colorState,INK,18)
    +list(3,i=>{const ji=[1,2,3][i],active=a>=ji,y=45+81*i
     return pill(528,y,344,51,['CO₃²⁻','HCO₃⁻','NaHCO₃ 晶体'][i],active?TEAL:GREY,active?'#e0f4ee':'#edf3f6',21)+(i<2?arrow('M528 '+(y+30)+'v21',GREY,false,2.5):'')})
    +word(528,283,messages[a],INK,19),
   metrics:[['酚酞',colorState],['可见晶体',crystal?'有':'无'],['含碳固体',crystal?'NaHCO₃':'尚未观察到']],
   phase:stage[a],title:l?'褪色能否说明 pH ＝ 7？':'为什么先褪色，后结晶？',note:l?'酚酞在一定范围内变色，褪色后溶液仍可能呈弱碱性。指示剂只能反映酸碱性所处的大致范围。':'酚酞褪色取决于 pH。继续吸收 CO₂，HCO₃⁻ 浓度升高，达到析出条件后才出现可见的碳酸氢钠晶体。'}
 }
})


register('passive','受保护的金属一定要作阴极吗','314',[37,36],['钝化','金属腐蚀的防护','阳极','阴极电保护法','外加电流'],{
 tip:'切换被保护金属与电源的连接，再改变能否形成稳定致密膜的条件，解释何时能减缓金属溶解。',
 start:{method:1,film:1},controls:[option('method','被保护金属与电源相连',['接负极','接正极']),option('film','阳极条件',['活化溶解区','钝化区'])],
 help:['第 37 页描述两种外加电源保护原理。作为阴极时，假设电流满足保护要求。作为阳极时，假设所选金属在相应环境中有稳定的钝化区。','把复杂的电势影响简化成活化溶解区与稳定钝化区，仅比较溶解趋势。不同金属和介质差异很大，不是所有金属都适宜作阳极保护。图中不设实际电势值。'],
 scene({method:m,film:f}){
  const protectedByFilm=m&&f,attack=m&&!f,c=attack?AMBER:TEAL
  return {eq:m?'金属作阳极　·　检查表面状态':'金属作阴极　·　外电源供给电子',sub:'只显示被保护金属一侧　·　假设金属在该介质中可以钝化',
   image:rect(18,108,404,145,grad('water'),10)+rect(18,248,404,56,grad('metal'),6,GREY)
    +word(221,284,'金属',INK,21)+path('M33 279H9V36H114',INK,3)+pill(199,36,171,47,m?'电源正极 ＋':'电源负极 −',m?AMBER:TEAL,'#eaf2fb',20)
    +arrow(m?'M9 96V36H97':'M97 36H9V96',m?AMBER:TEAL,false,4)+word(51,83,'e⁻',m?AMBER:TEAL,20)
    +(protectedByFilm?rect(20,237,400,15,TEAL,3)+word(218,222,'致密的钝化膜',TEAL,20):'')
    +(attack?list(3,i=>{const x=106+114*i
     return arrow('M'+x+' 246v-67',AMBER,false)+word(x,161,'Mⁿ⁺',AMBER,23)}):word(218,163,protectedByFilm?'阻碍进一步反应':'抑制金属失电子',TEAL,20))
    +line(443,30,443,297)+word(598,70,m?'阳极条件起作用':'阴极得到电子',INK,21)
    +word(598,119,m?f?'表面形成致密膜':'金属发生氧化':'阳极选项不影响此图',GREY,19)
    +arrow('M597 141V184',GREY,false,3)+pill(598,228,259,58,attack?'仍会溶解':'溶解受抑制',c,attack?'#fff0de':'#e1f4ef',21),
   metrics:[['金属所接电极',m?'电源正极':'电源负极'],['电极角色',m?'阳极':'阴极'],['依据',m?f?'阳极钝化':'活化溶解':'阴极保护']],
   title:m?'接正极就一定能保护吗？':'何时不需要靠钝化膜？',note:m?'能钝化的金属还要处于适宜的电势范围内，表面才可维持保护膜。活化溶解区内作阳极会发生氧化。':'在合适的条件下，受保护金属接电源负极成为阴极，金属自身氧化受到抑制。右侧阳极选项仅在接正极时生效。'}
 }
})

register('tank','液流电池的储液罐与放电时长','313',[30,31,32],['储能容量','液流电池','储液罐','电化学储能','转移电子'],{
 tip:'固定放电电流，只放大一个储液罐，再把两个同时放大。根据两极的电子收支判断哪一罐限制放电时间。',
 start:{left:2,right:2,load:1},controls:[slider('left','左罐活性物质',1,5,1,x=>x+' 份'),slider('right','右罐活性物质',1,5,1,x=>x+' 份'),option('load','放电电流',['较小','基准','较大'])],time:timeline('相对放电时间',8,4),
 help:['按图 1-3-6 简化两个储液罐和中间电池，均从充满电状态开始，泵使两侧电解液各自循环。色条代表储罐中尚可放电的物质的量，不代表液面下降。','固定钒的总浓度，增大储液体积相当于增大钒的物质的量。每个 VO₂⁺ 或 V²⁺ 转化时得失一个电子，能转移的电子份数取两侧初始份数的较小值。','理想恒流模型以 1 份电子按基准电流转移所需时间为 1。较小、较大电流分别是基准的 0.5、2 倍。忽略极化、压降、传质及泵耗，动画展示 4 个相对时间单位，若不足以放完则延长到放电结束。'],
 scene({left:a,right:b,load:l},u){
  const current=[.5,1,2][l],q=Math.min(a,b),t=Math.max(4,q/current)*u,z=Math.min(q,t*current),stop=z>=q
  const tank=(x,r,ion,c)=>rect(x,63,192,205,grad('glass'),13,'#8aaaba',2)+word(x+96,101,ion,c,22)
   +list(5,j=>rect(x+18,219-24*j,156,17,'#f4f8fb',4)+rect(x+18,219-24*j,156*clamp(r-z-j,0,1),17,c,4))
   +word(x+96,301,'剩余 '+num(r-z,2)+' 份',INK,18)
  return {eq:'VO₂⁺ 与 V²⁺　·　两侧各转化 1 份，外电路转移 1 份电子',sub:'色条表示尚能放电的离子量　·　时间和电流均用相对值',
   image:tank(18,a,'VO₂⁺',AMBER)+tank(550,b,'V²⁺',BLUE)
    +rect(292,83,176,171,'#e7f2fa',10,GRID)+rect(377,83,7,171,VIOLET,3)
    +word(334,171,'正极',AMBER,19)+word(426,171,'负极',BLUE,19)
    +arrow('M209 119H288',AMBER,false,4)+arrow('M291 220H212',AMBER,false,4)
    +arrow('M549 119H472',BLUE,false,4)+arrow('M470 220H547',BLUE,false,4)
    +word(250,175,'泵',INK,19)+word(507,175,'泵',INK,19)
    +(stop?line(340,28,420,28,GREY,3):arrow('M424 80V33H331V80',TEAL,false,4))
    +word(380,23,stop?'无电流':'e⁻',stop?GREY:TEAL,18)+word(380,300,'电流 × '+current,INK,18),
   metrics:[['总放电容量',q+' 份电子'],['已转移',num(z,2)+' 份电子'],['最长相对时间',num(q/current,1)]],
   phase:'时间 '+num(t,1),title:'只放大一只储罐能储更多电吗？',note:'放电容量由两侧可转移电子量较少的一侧决定。同样的容量下，电流增大，放电时间缩短。'}
 }
})

const gasOrders=[
 ['H₂ ＋ Cl₂ → 2HCl','H₂','Cl₂',1,.5,'v ＝ k c(H₂) √c(Cl₂)'],
 ['H₂ ＋ I₂ → 2HI','H₂','I₂',1,1,'v ＝ k c(H₂) c(I₂)'],
 ['CO ＋ NO₂ → CO₂ ＋ NO','CO','NO₂',0,2,'v ＝ k c²(NO₂)']
]
function gasRate(which,mode,k){
 const [, , ,a,b]=gasOrders[which],x=mode===1||mode===3?1:k,y=mode===1||mode===2?1:k
 return {x,y,v:x**a*y**b}
}
register('gasrate','气体总压强增大，反应一定加快吗','323',[77,75,76,67],['气体压强','速率方程','惰性气体','浓度','反应级数'],{
 tip:'比较压缩体积与恒容充入惰性气体，再只改变一种反应物的浓度。核对几种经验速率方程给出的预测。',
 start:{gas:1,mode:0,factor:2},controls:[option('gas','反应物组合',['H₂、Cl₂','H₂、I₂','CO、NO₂']),option('mode','改变初始状态',['等温压缩','加惰性气体','只增第一种','只增第二种'],2),slider('factor','改变倍数',1,3,.1,v=>v.toFixed(1)+' 倍')],
 help:['采用第 77 页表 2-3-3 的经验方程，只比较适用条件下的初始速率。所有物质按气体处理，温度固定，不涉及反应物的实际操作。','等温压缩时，改变倍数表示初体积与末体积之比。恒容加入惰性气体时表示总压强的倍数。只增加一种反应物时表示其浓度倍数，另一种浓度固定。','用初始速率之比消去速率常数。第三个反应在教材给出的条件下不显含 c(CO)，不能据此推出任何浓度下都与 CO 无关。'],
 scene({gas:i,mode:m,factor:k}){
  const [eq,a,b,,,law]=gasOrders[i],{x,y,v}=gasRate(i,m,k),X=r=>58+200*(r-1),Y=z=>248-z*21
  return {eq,sub:law+'　·　温度不变　·　相对速率以最初状态为 1',
   image:word(58,26,'相对初始速率',INK,18,'start')+list(6,j=>line(58,Y(j*2),458,Y(j*2))+word(43,Y(j*2)+5,2*j,GREY,16,'end'))
    +list(5,j=>word(X(1+j*.5),273,1+j*.5,GREY,17))+word(261,309,['体积压缩倍数','总压强倍数',a+' 浓度倍数',b+' 浓度倍数'][m],INK,18)
    +path(curve(u=>[X(1+2*u),Y(gasRate(i,m,1+2*u).v)]),TEAL,4)+line(X(k),Y(v),X(k),248,GREY,2,dash)+dot(X(k),Y(v))
    +line(487,26,487,303)+word(616,57,'浓度变化',INK,20)+word(616,117,a+'　× '+num(x),BLUE,23)+word(616,170,b+'　× '+num(y),AMBER,23)
    +pill(616,244,226,57,'速率 × '+num(v,2),TEAL,'#e1f4ef',21),
   metrics:[['第一种反应物',a],['第二种反应物',b],['相对初始速率',num(v,3)]],
   title:m===1?'总压强能代表反应物浓度吗？':'速率为何不一定加倍？',note:m===1?'恒温恒容时，惰性气体使总压强增大，两种反应物的浓度都没有改变。按所列方程，初始速率不变。':'每种反应物浓度的影响要看经验方程中的指数。将所选浓度的变化倍数分别乘方，再相乘。'}
 }
})

const paperColors=['#b72c31','#dc4335','#ef6936','#ff983c','#f3bb49','#efd550','#bcce47','#69b15b','#339c83','#237d9c','#365fa5','#5247a2','#694390','#724179','#802f63']
register('phread','同一份溶液能读出几位 pH','331',[105,104,132,135],['pH 试纸','指示剂','酸度计','甲基橙','酚酞','酸碱性'],{
 tip:'把 pH 调到甲基橙变色范围内，再比较酚酞、广泛 pH 试纸和酸度计各自能分辨的信息。',
 start:{ph:3.6,tool:0},controls:[slider('ph','假设溶液 pH',1,13,.05,x=>x.toFixed(2)),option('tool','观测方式',['甲基橙','酚酞','广泛试纸','酸度计'],2)],
 help:['第 105 页列出指示剂、pH 试纸及酸度计，第 132 页给出甲基橙变色区间。酚酞按约 pH 8.2—10.0 的补充近似。颜色仅作课堂示意，会受浓度、环境和显示设备影响。','试纸色阶采用简化的整数色卡，只表达估测和精细读数的差异，不能作为真实比色标准。仪器显示值假设校准良好、无误差，显示位数不等于实际准确度。','图中取 25 ℃ 理想稀溶液。酸碱性依据已设定的 pH 判断，不能由指示剂的一种颜色直接确定所有溶液的酸碱性。'],
 scene({ph:p,tool:j}){
  const i=Math.round(p),color=j===0?p<3.1?'#cd3536':p>4.4?'#f3d84e':'#fc8a28':p<8.2?grad('glass'):p>=10?'#e15891':'#f7bbd3'
  const show=j===3?p.toFixed(2):j===2?'约 '+i:j===1?p<8.2?'无色':p>=10?'红色':'逐渐变红':p<3.1?'红色':p>4.4?'黄色':'橙色'
  const hint=j===3?'模拟示值':j===2?'与整数色阶比较':j===1?p<8.2?'低于约 8.2':p>=10?'约 10.0 或更高':'约 8.2—10.0':p<3.1?'低于 3.1':p>4.4?'高于 4.4':'3.1—4.4'
  const X=t=>51+47*t
  const image=j===3?rect(72,65,238,117,'#dae8f1',14,GREY)+rect(90,85,202,78,'#c2ddd4',8,TEAL)+word(191,136,'pH　'+show,INK,26):
   j===2?rect(66,97,249,47,'#f4efde',4,GRID)+rect(75,99,74,43,paperColors[i],3)+word(190,182,'与下方色卡比对',GREY,18):
   path('M75 37L92 172Q94 185 109 185H260Q275 185 277 172L294 37','#8aaaba',3,grad('glass'))+path('M86 89L97 172Q99 180 109 180H260Q269 180 272 172L283 89Z','none',0,color)
  return {eq:['甲基橙','酚酞','广泛 pH 试纸','酸度计'][j]+'　·　'+show,sub:'25 ℃　·　假定溶液本身无色　·　色卡和显示读数均为示意',
   image:image+word(535,83,'能推断的 pH',INK,19)+pill(535,137,285,54,j===3?show:hint,TEAL,'#e2f5ef',21)
    +list(15,k=>rect(X(k)-21,237,43,30,j===2?paperColors[k]:k===7?'#b3d8c2':k<7?'#f1d0b5':'#b5d0e8',3)+word(X(k),295,k,GREY,16))
    +path('M'+X(p)+' 234l-8 -15h16Z',INK,2,INK),
   metrics:[['实际设定 pH',p.toFixed(2)],['所见结果',show],['溶液性质',p===7?'中性':p<7?'酸性':'碱性']],
   title:j===1?'无色就一定呈酸性吗？':'观察结果能精确到哪一步？',note:['呈现同样的黄色，溶液也可能是弱酸性、中性或碱性。把 pH 从 5 调到 9，比对甲基橙颜色。','pH 略高于 7 时酚酞仍可无色。只有跨过变色区间，才能看到明显变化。','广泛试纸通常只适合估测。这里把最接近的整数作为比色结果，不代表仪器读数。','理想仪器能分辨更小的 pH 变化。真实测量还要考虑校准、温度和测量误差。'][j]}
 }
})


register('carbonbuffer','碳酸与碳酸氢根怎样缓冲酸碱变化','332',[117,108,113],['缓冲溶液','缓冲作用','碳酸氢根','人体内的酸碱平衡','电离平衡'],{
 tip:'分别设想有少量酸或碱进入缓冲体系，从哪种微粒先被消耗开始，推断碳酸电离平衡的移动方向。',
 start:{add:0,part:0},controls:[option('add','外来扰动',['少量酸','少量碱']),option('part','分析阶段',['结合','平衡移动','后续调节'])],
 help:['按第 117 页把人体内复杂的缓冲系统简化为 H₂CO₃ 与 HCO₃⁻，只讨论少量酸碱引起的化学变化。忽略其他缓冲组分、传质和各平衡相互影响。','碳酸和碳酸氢根有一定的缓冲能力，消耗过多后仍会产生较大 pH 变化。此图只表示反应方向，不模拟人体的实际 pH 变化或临床处置。'],
 scene({add:b,part:k}){
  const capture=b?'H⁺ ＋ OH⁻ → H₂O':'H⁺ ＋ HCO₃⁻ → H₂CO₃'
  const effect=b?'H⁺ 被 OH⁻ 消耗':'H⁺ 与 HCO₃⁻ 结合'
  const buffer=b?'H₂CO₃ 电离补充 H⁺':'HCO₃⁻ 接受外来 H⁺'
  const after=b?'HCO₃⁻ 的量可通过肾脏调节':'CO₂ 可从肺部呼出'
  const captions=[effect,buffer,after]
  return {eq:'H₂CO₃ ⇌ H⁺ ＋ HCO₃⁻',sub:'简化的碳酸缓冲体系　·　只讨论少量酸、碱的影响',
   image:pill(147,66,234,72,'H₂CO₃',b?GREY:TEAL,b?'#edf2f7':'#ddf2eb',24)
    +pill(613,66,241,72,'H⁺ ＋ HCO₃⁻',b?TEAL:GREY,b?'#ddf2eb':'#edf2f7',24)
    +arrow('M285 51H470',b?TEAL:GREY,false,b?5:2)+arrow('M470 77H285',b?GREY:TEAL,false,b?2:5)
    +word(380,134,b?'正向移动':'逆向移动',TEAL,21)+line(35,156,725,156,GRID)
    +pill(380,211,639,53,[capture,b?'H₂CO₃ ＋ OH⁻ → HCO₃⁻ ＋ H₂O':'HCO₃⁻ ＋ H⁺ → H₂CO₃',b?'HCO₃⁻ 增多':'H₂CO₃ → CO₂ ＋ H₂O'][k],INK,'#e9f1fa',22)
    +word(380,285,captions[k],INK,21),
   metrics:[['外来微粒',b?'OH⁻':'H⁺'],['主要缓冲组分',b?'H₂CO₃':'HCO₃⁻'],['pH 的变化',b?'升高受抑制':'降低受抑制']],
   title:'缓冲能使 pH 完全不变吗？',note:'缓冲体系能减小少量外来酸、碱造成的 pH 变化。可参与反应的组分数量有限，超过其能力时 pH 仍会明显改变。'}
 }
})

function acetateMixture(kind,n){
 const acid=.1,f=n/1000,vol=kind===0?1+n/10:1
 const salt=kind===1?f:0,Na=kind===1||kind===3?f:0,Cl=kind===2?f:0
 const total=(acid+salt)/vol,cNa=Na/vol,cCl=Cl/vol
 const {h,oh,ph}=acidState(total,0,cNa,cCl)
 return {h,oh,ph,a:total*ka/(ka+h),ha:total*h/(ka+h),na:cNa,cl:cCl}
}
register('ionmap','从混合物组成到平衡时的离子浓度','332',[116,117,107,110],['溶液组成','电离平衡','醋酸','醋酸钠','离子浓度','电荷守恒','同离子效应'],{
 tip:'观察稀释或引入不同微粒后，醋酸的电离程度与氢离子浓度是否同向变化。利用两侧电荷总量核对计算。',
 start:{kind:1,n:10},controls:[option('kind','改变溶液组成',['加水','加醋酸钠','引入强酸','引入强碱'],2),slider('n','改变的量',0,30,1,(v,s)=>s.kind?v+' mmol':num(v/10)+' L')],
 help:['第 116—117 页分析溶液组成、微粒相互作用及宏观结果。模型以 1 L、0.10 mol·L⁻¹ 醋酸为起点，强酸按 HCl、强碱按 NaOH 计。除加水外，忽略溶液体积变化。','按 25 ℃ 理想稀溶液，Kₐ＝1.7×10⁻⁵ mol·L⁻¹，Kw＝1.0×10⁻¹⁴ mol²·L⁻²。总乙酸基浓度等于 c(CH₃COOH)＋c(CH₃COO⁻)，由电离平衡和电荷守恒联立求解。','柱长为所列粒子浓度，标值按有效数字显示。正负电荷浓度分别为 c(H⁺)＋c(Na⁺) 和 c(OH⁻)＋c(CH₃COO⁻)＋c(Cl⁻)。电离平衡移动的方向按改变条件后的即时状态判断。'],
 scene({kind:i,n}){
  const s=acetateMixture(i,n),labels=['CH₃COOH','CH₃COO⁻','H⁺','Na⁺','Cl⁻','OH⁻']
  const c=[s.ha,s.a,s.h,s.na,s.cl,s.oh],direction=n?['正向','逆向','逆向','正向'][i]:'未扰动'
  return {eq:'CH₃COOH ⇌ H⁺ ＋ CH₃COO⁻',sub:'初始 1 L、0.10 mol·L⁻¹ 醋酸　·　25 ℃　·　浓度均用 mol·L⁻¹',
   image:list(6,j=>{const y=42+46*j,color=[VIOLET,BLUE,AMBER,AMBER,BLUE,BLUE][j]
     return word(143,y+6,labels[j],INK,19,'end')+rect(160,y-12,400,24,'#edf2f7',4)+rect(160,y-12,Math.min(400,c[j]*4000),24,color,4)+word(725,y+7,c[j]?sci(c[j],3):'0',color,18,'end')})
    +word(380,314,'紫色为分子，橙色为阳离子，蓝色为阴离子',GREY,16),
   metrics:[['平衡移动',direction],['平衡 pH',s.ph.toFixed(3)],['正负电荷浓度差','0']],
   title:'由哪些关系确定平衡组成？',note:['加水使更多醋酸分子电离，但溶液体积也增大。比对读数，判断氢离子浓度是否增大。','醋酸钠引入醋酸根，使醋酸的电离受到抑制。醋酸根浓度仍可能高于初始值。','强酸直接增加氢离子，平衡逆向移动。比较氢离子和醋酸根的变化。','强碱消耗氢离子，使电离平衡正向移动。醋酸根增加，醋酸分子减少。'][i]}
 }
})

const insolubleSulfides=[['Fe',6.3e-18],['Mn',2.5e-13],['Cu',1.3e-36],['Hg',6.4e-53],['Pb',3.4e-28]]
register('waste','用溶度积分析金属硫化物的转化','333',[124,123,151],['工业废水','重金属离子','溶度积','硫化物','沉淀的转化','平衡常数'],{
 tip:'为两种 1∶1 型硫化物写出溶解平衡，逆写第二个反应相加，从溶度积之比判断转化趋势。',
 start:{from:0,to:0,reverse:0},controls:[option('from','原难溶物',['FeS','MnS']),option('to','比较的金属离子',['Cu²⁺','Hg²⁺','Pb²⁺']),option('reverse','方程式方向',['沉淀转化','逆向比较'])],
 help:['依据第 124 页的迁移应用，数值取自第 151 页附录。所有硫化物均为 1∶1 型。这里只讨论两个固相共存时的理想热力学平衡，不涉及处理工艺。','把第一种硫化物的溶解反应与第二种硫化物的溶解反应逆式相加，中间的 S²⁻ 消去，总平衡常数等于两溶度积之比。','令初始两种游离金属离子的浓度相等，则 Q＝1。图中忽略活度、络合、水解及副反应。大平衡常数不保证达到实际排放标准。'],
 scene({from:i,to:j,reverse:r}){
  const A=insolubleSulfides[i],B=insolubleSulfides[j+2],[[a,k],[b,K]]=r?[B,A]:[A,B],q=k/K
  const row=(y,eq,c,bg,value)=>rect(18,y-43,724,72,bg,10)+word(37,y,eq,c,20,'start')+word(718,y,value,c,20,'end')
  return {eq:a+'S(s) ＋ '+b+'²⁺ ⇌ '+b+'S(s) ＋ '+a+'²⁺',sub:'18—25 ℃ 的溶度积　·　假设两固相共存，两种金属离子初始浓度相等',
   image:row(59,a+'S ⇌ '+a+'²⁺ ＋ S²⁻',BLUE,'#e7f1fb','K₁ ＝ '+sci(k))
    +row(145,b+'²⁺ ＋ S²⁻ ⇌ '+b+'S',AMBER,'#fff0de','K₂ ＝ 1 / ('+sci(K)+')')
    +arrow('M377 184V217',GREY,false,3)+row(270,'K ＝ K₁ × K₂',TEAL,'#e1f4ef',sci(q,3)),
   metrics:[['初始浓度商 Q','1'],['按上式判断',q>1?'正向':'逆向'],['更难溶的固体',B[0]+'S']],
   title:'为什么能用两个溶度积相除？',note:'第二个反应按生成沉淀的方向书写，其平衡常数取溶度积的倒数。两式相加，S²⁻ 抵消，常数相乘。'}
 }
})

const dissolveInAcid=[
 ['Al(OH)₃',3,'Al³⁺','Al(OH)₃ ＋ 3H⁺ → Al³⁺ ＋ 3H₂O','氢氧化铝含三个氢氧根，对应三个氢离子。难溶固体在离子方程式中用化学式表示。'],
 ['Mg(OH)₂',2,'Mg²⁺','Mg(OH)₂ ＋ 2H⁺ → Mg²⁺ ＋ 2H₂O','水垢中的氢氧化镁与酸反应后，镁离子进入溶液。酸消耗氢氧根，促进固体继续溶解。'],
 ['CaCO₃',2,'Ca²⁺','CaCO₃ ＋ 2H⁺ → Ca²⁺ ＋ H₂O ＋ CO₂↑','碳酸钙与足量酸反应放出二氧化碳。每份碳酸根最终消耗两份氢离子，生成一份气体。']
]
register('acidbase','难溶物与酸反应消耗多少氢离子','334',[136,137,125,138],['氢氧化铝','离子反应','水垢','氢氧化镁','碳酸钙','酸碱中和'],{
 tip:'按相同物质的量比较三种固体与足量酸的反应，核对氢离子、水和气体各自的化学计量数。',
 start:{solid:0,n:2},controls:[option('solid','难溶固体',['Al(OH)₃','Mg(OH)₂','CaCO₃']),slider('n','固体的相对物质的量',1,4,1,v=>v+' 份')],
 help:['应用第 136 页和第 125 页的离子反应，统一用足量强酸表达反应的化学计量关系。每一份代表相同的物质的量，仅用于纸面配平。','第 125 页原例使用食醋。若写食醋参与的离子方程式，弱酸 CH₃COOH 需保留分子式。此处只比较固体完全转化时所需的酸当量。','忽略副反应和产物的进一步水解。图示与具体药品用量、人体内实际过程无关。'],
 scene({solid:i,n}){
  const [substance,z,ion,eq,explain]=dissolveInAcid[i],gas=i===2
  return {eq,sub:'足量强酸　·　每一份代表相同物质的量　·　只比较化学计量关系',
   image:word(102,37,'难溶固体',INK,19)+word(320,37,'消耗的 H⁺',AMBER,19)+word(609,37,'进入溶液的离子',TEAL,19)
    +list(n,j=>{const y=86+62*j
     return pill(102,y,165,46,substance,BLUE,'#e7f1fb',19)+word(207,y+6,'＋',INK,19)
      +list(z,k=>pill(320+(k-(z-1)*.5)*63,y,54,42,'H⁺',AMBER,'#fff0de',20))
      +arrow('M434 '+y+'h78',GREY,false,3)+pill(609,y,161,46,ion,TEAL,'#e1f4ef',20)}),
   metrics:[['消耗 H⁺',z*n+' 份'],['生成 H₂O',(gas?1:z)*n+' 份'],['放出 CO₂',(gas?n:0)+' 份']],
   title:'为何相同份数消耗的酸不同？',note:explain}
 }
})


const halideK=[1.8e-10,5.0e-13,8.3e-17],halideName=['Cl','Br','I']
function halideBalance(reverse,n){
 const volume=1+n,C=.1/volume
 const input=halideK.map((_,i)=>(reverse?2-i:i)<n?C:0)
 const solid=(x,j)=>Math.max(0,input[j]-halideK[j]/x)
 let lo=0,hi=C
 for(let i=0;i<100;i++){
  const a=(lo+hi)/2,sum=input.reduce((s,_,j)=>s+solid(a,j),a)
  if(sum>C)hi=a
  else lo=a
 }
 const ag=(lo+hi)/2,parts=input.map((x,j)=>solid(ag,j)*volume)
 return {ag,volume,input,parts}
}
register('halide','卤化银沉淀会依次转化吗','333',[126,132,120,151],['溶度积','沉淀转化','氯化银','溴化银','碘化银'],{
 tip:'按原题顺序观察主要固相的颜色，再改变次序。相同的最终组成能否经历不同的颜色变化？',
 start:{reverse:0,stage:1},controls:[option('reverse','卤离子出现次序',['Cl⁻ → Br⁻ → I⁻','I⁻ → Br⁻ → Cl⁻']),option('stage','已引入的卤离子种数',['0','1','2','3'])],
 help:['第 126 页第 4 题以 0.100 mmol 银离子为起点，每一步另引入 0.100 mmol 一种卤离子，总体积相应增加 1 mL。图中每一步均独立求平衡，图色参考第 132 页。','根据第 151 页的溶度积，有固体时游离卤离子浓度为 Kₛₚ / c(Ag⁺)，无固体时即该元素的总浓度。由银的总量守恒求 c(Ag⁺)，再反算每种固相的量。','假定各固相纯净且可完全达到平衡，忽略光解、混晶、络合与活度。同一时刻可能有多种固相，主要沉淀的颜色不等于精确混合色。'],
 scene({reverse:r,stage:n}){
  const {ag,volume,parts}=halideBalance(r,n),major=parts.indexOf(Math.max(...parts))
  const color=['#fff','#fae9ab','#f1cb48'],seen=['白色','淡黄色','黄色']
  return {eq:n?'主要固相　Ag'+halideName[major]+'　·　'+seen[major]:'初始溶液中的银离子',sub:'每份卤离子的量相同　·　初始有 0.100 mmol 银　·　均按平衡组成计算',
   image:rect(19,37,207,227,grad('glass'),12,'#89aabb',2)+rect(25,214-36*n,195,44+36*n,grad('water'),9)
    +(n?list(48,j=>circle(40+15*(j%12),247-15*Math.floor(j/12)+3*Math.sin(j),8,color[major],'#b5ae90',.9)):'')
    +word(122,295,n?'主要沉淀示意':'尚未形成沉淀',INK,18)
    +word(279,40,'银在三种沉淀中的分配',INK,19,'start')
    +list(3,j=>{const y=99+70*j
     return word(340,y+6,'Ag'+halideName[j],INK,19,'end')+rect(357,y-14,247,26,'#e9eff4',4)
      +(parts[j]?rect(357,y-14,2470*parts[j],26,color[j],3,'#b3a678',1):'')
      +word(742,y+7,(parts[j]*1000).toFixed(3)+'%',INK,18,'end')})
    +word(516,301,'余量为水中游离的 Ag⁺',GREY,17),
   metrics:[['溶液体积',volume+' mL'],['游离 Ag⁺ / (mol·L⁻¹)',sci(ag,3)],['主要固体',n?'Ag'+halideName[major]:'无']],
   title:n===3?'为何最终组成相同？':'新形成的沉淀会取代原沉淀吗？',note:n===3?'两种顺序下最终各元素总量相同。各固相都能达到平衡时，主要固体均为 AgI，中间现象可以不同。':'同为 1∶1 型，三种盐的溶度积依次减小。在原题的浓度条件下，银主要转入更难溶的固相。'}
 }
})

register('gravimetric','由沉淀质量反推硫酸根浓度','334',[132,131,128,126],['含量测定','硫酸根','称量','物质的量浓度','沉淀','测量误差'],{
 tip:'从沉淀质量反算水样中硫酸根的物质的量。比较固体损失和残留水分对测得浓度的影响。',
 start:{mass:233,volume:1,err:0},controls:[slider('mass','理论纯沉淀质量',116.5,466,11.65,x=>x.toFixed(2)+' mg'),option('volume','样品体积 / mL',['25','50','100']),option('err','称量情形',['理想','损失 5%','增重 5%'])],
 help:['按第 132 页的测定原理自拟数值。设硫酸根完全转入硫酸钡沉淀，无其他可沉淀杂质。用教学近似原子量 Ba 137、S 32、O 16，M(BaSO₄)＝233 g·mol⁻¹。','以质量毫克数除以摩尔质量的数值得到毫摩尔数，再除以样品的毫升数得到 mol·L⁻¹。样品体积用于反算原溶液的浓度。','两种误差均按理论纯沉淀质量的 5% 假设。损失使质量减少，残留水分使称得的质量增加。图示不提供实验操作。'],
 scene({mass:m,volume:j,err:i}){
  const V=[25,50,100][j],factor=[1,.95,1.05][i],obs=m*factor,x=obs/233,c=x/V
  const row=(y,title,value,color)=>rect(35,y-40,690,65,'#ebf3f8',11)+word(57,y,title,INK,19,'start')+word(706,y,value,color,21,'end')
  return {eq:'Ba²⁺ ＋ SO₄²⁻ → BaSO₄↓',sub:'自拟测量情境　·　假设完全沉淀　·　M(BaSO₄) 取 233 g·mol⁻¹',
   image:row(52,'称得沉淀质量',obs.toFixed(2)+' mg',BLUE)+arrow('M380 85V112',GREY,false,3)
    +row(162,'推算 n(SO₄²⁻)',obs.toFixed(2)+' ÷ 233 ≈ '+x.toFixed(4)+' mmol',TEAL)
    +arrow('M380 195V221',GREY,false,3)+row(269,'推算 c(SO₄²⁻)',x.toFixed(4)+' ÷ '+V+' ≈ '+c.toFixed(5)+' mol·L⁻¹',TEAL),
   metrics:[['样品浓度 / (mol·L⁻¹)',(m/233/V).toFixed(5)],['测得值 / (mol·L⁻¹)',c.toFixed(5)],['相对偏差',signed((factor-1)*100)+'%']],
   title:'为什么相对偏差与称量相同？',note:'样品体积固定，硫酸根与硫酸钡的物质的量之比为 1∶1。反算的浓度和称得的质量成正比。'}
 }
})

function speciesAtTitration(weak,v){
 const total=v+25,h=10**(-titrationPh(weak,v)),oh=kw/h,x=2.35*(weak?ka/(ka+h):1)
 return [h*total,oh*total,v*.1,x,2.35-x]
}
register('titrands','滴定过程中各微粒的量怎样变化','334',[134,135,107,112],['滴定曲线','醋酸','盐酸','化学计量点','微粒数量','电荷守恒'],{
 tip:'对照相同物质的量的两种酸，暂停在半计量点和化学计量点，比较剩余酸分子、酸根离子和 pH。',
 start:{acid:1,v:11.75},controls:[option('acid','待测酸',['盐酸','醋酸']),slider('v','加入 NaOH 的体积',0,35.25,.25,v=>v.toFixed(2)+' mL')],
 help:['第 134 页讨论把盐酸换为醋酸时的微粒变化。这里统一取第 135 页算例的 25.00 mL、0.0940 mol·L⁻¹ 一元酸，NaOH 浓度 0.1000 mol·L⁻¹。第 134 页原曲线的示例体积另有设定。','联立酸的物料守恒、电荷守恒、电离平衡和水的离子积，取 25 ℃、Kₐ＝1.7×10⁻⁵ mol·L⁻¹。用各体积下的平衡浓度乘以混合总体积，得到对应的物质的量。','横条按线性比例表示物质的量，微量粒子可能看不到色条。强酸按完全电离处理，忽略指示剂、二氧化碳和非理想效应。'],
 scene({acid:i,v}){
  const labels=['H⁺','OH⁻','Na⁺',i?'CH₃COO⁻':'Cl⁻',i?'CH₃COOH':'HCl'],c=speciesAtTitration(i,v),ph=titrationPh(i,v)
  return {eq:i?'CH₃COOH ＋ OH⁻ → CH₃COO⁻ ＋ H₂O':'H⁺ ＋ OH⁻ → H₂O',sub:'25 ℃　·　初始酸的总量为 2.35 mmol　·　化学计量点为 23.50 mL',
   image:word(154,27,'各微粒的物质的量 / mmol',INK,19,'start')+list(5,j=>{const y=75+j*50,color=[AMBER,BLUE,AMBER,BLUE,VIOLET][j]
     return word(138,y+7,labels[j],INK,19,'end')+rect(154,y-14,412,28,'#eaf2f7',5)+rect(154,y-14,c[j]*115,28,color,4)
      +word(731,y+7,c[j]&&c[j]<.001?sci(c[j],3):c[j].toFixed(4),color,19,'end')})
    +line(154+2.35*115,50,154+2.35*115,296,GREY,2,dash),
   metrics:[['pH',ph.toFixed(3)],['初始酸的总量','2.35 mmol'],['所加碱的量',(v*.1).toFixed(3)+' mmol']],
   title:v===23.5?'计量点的 pH 都等于 7 吗？':'酸根离子会随滴定增多吗？',
   note:v===23.5?i?'醋酸钠中的醋酸根水解，计量点溶液显碱性。少量醋酸分子由水解形成。':'理想条件下强酸和强碱恰好中和，盐不发生明显水解。25 ℃ 时 pH 约为 7。':i?'醋酸部分电离。加入碱后，更多醋酸转化为醋酸根。虚线表示醋酸与醋酸根合计的量。':'盐酸按完全电离处理。氯离子的量不变，但混合后总体积增大，氯离子浓度降低。'}
 }
})

