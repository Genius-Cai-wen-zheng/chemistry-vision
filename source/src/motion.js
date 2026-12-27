import {$,$$,ic,btn,on,seg,ref,range,clamp,go,modal,esc} from './core'
import {viewer} from './render3d'
import paths from './paths.json'
import './motion.css'
const scenarios=['沿键正碰','倾斜碰撞','垂直侧碰','低能正碰','偏心碰撞']
const questions=['起初 H(A) 与 H(B) 成键。跟踪 H(A)，观察它与 H(B)、Cl 的距离何时明显改变，最后与哪个原子成键？','倾斜入射后，体系内部的转动与振动也会分配能量。比较出射方向与正碰的不同。','初始相对平动能与第一组相同。比较两条轨迹，能量足够是否总能实现原子交换？','保持入射方向不变，只降低相对平动能。找出反弹时刻，两颗氢原子是否仍然相邻？','氢分子的入射路径偏离氯原子中心，体系有角动量。散射后观察 H₂ 的转动。']
const inter=(r,i,j)=>Math.hypot(r[2*i]-r[2*j],r[2*i+1]-r[2*j+1])
export function motion({title,stage,foot,side,setTick,part}){
 let scenario=Number.isInteger(+part)&&paths.modes[+part]?+part:0,scene,speed=1,run=false,moment=0,index=0,labels=true
 let mode,frame,last
 function load(){
  run=false;moment=0;index=0
  $('main').dataset.visual='demos/motion'+(scenario?'/'+scenario:'')
  mode=paths.modes[scenario];last=mode.frames.length-1
  scene?.destroy()
  const r=mode.frames[0],offset=[-2.34,scenario===4?1.69:scenario===1?-.28:0],fit=[2.77,scenario===4?1.96:scenario===1?.91:.42]
  const m={name:'Cl + H₂',id:'ClHH',atoms:['Cl','H','H'].map((s,i)=>[s,r[2*i],r[2*i+1],0]),bonds:[],pose:[0,0,0,1],motion:{offset,fit}}
  title.innerHTML=`<div class="row gap wrap"><h2>${mode.react?'H₂ + Cl· → HCl + H·':'H₂ 与 Cl· 的非反应散射'}</h2><small>微观示意 · 经典轨迹计算</small></div>${btn('motionHelp','Info','计算依据','ghost')}`
  stage.innerHTML=`<div class="trajMain flex col">
   <div class="trajectory flex viewport"></div>
   <div class="trajTime row between"><span id="trajState"></span><span id="trajClock"></span></div>
  </div><div class="row gapSmall trajReadouts"><div>H(A) 与 H(B)　<b id="distH"></b></div><div>Cl 与 H(A)　<b id="distCl"></b></div></div>
  <div id="energyPlot"></div>
  <div class="row gapSmall trajSlider">${btn('trajStep:-1','ChevronLeft','','ghost','上一帧')}${range('trajAt',0,0,last,1,'碰撞轨迹进度')}${btn('trajStep:1','ChevronRight','','ghost','下一帧')}</div>`
  scene=viewer($('.trajectory'),m,{style:'ball',labels})
  side.innerHTML=`<h2>改变入射条件</h2><div class="trajChoice">${scenarios.map((t,i)=>btn('trajectory:'+i,'',t,+scenario===i?'chosen':'')).join('')}</div>
  <div class="col gapSmall trajInit">
  <p>初始相对平动能 <b>${mode.kinetic} kJ/mol</b></p><p>初始取向角 <b>${mode.tilt}°</b></p><p>碰撞参数 <b>${Math.round(mode.impact*100)} pm</b></p></div>
  <div class="row gapSmall wrap">
   ${btn('trajLabel','Type','原子标记',labels?'chosen':'')+btn('trajCamera','Focus','视角复位')}</div>
  <div class="row trajButtons wrap" role="group" aria-label="微调视角">
    ${['left','right','up','down','plus','minus'].map((k,i)=>btn('trajView:'+k,['ArrowLeft','ArrowRight','ArrowUp','ArrowDown','Plus','Minus'][i],'','',['向左转15度','向右转15度','向上转15度','向下转15度','放大','缩小'][i])).join('')}
  </div>
  <div class="notebox"><h3>${ic('Lightbulb')}观察要点</h3><p>${questions[scenario]}</p></div>
  ${ref(2,78)}
  <p class="caption">气相经典模型。轨迹及模拟时间由计算给出，未计电子激发和量子隧穿。球径示意，连线辅助辨认反应物或产物，不表示键级。距离按原子核位置计算。</p>`
  graph()
  $('#trajAt').oninput=e=>seek(+e.target.value)
  controls();draw()
 }
 function graph(){
  const W=730,toY=e=>56-e*.88,toX=i=>8+W*i/last
  $('#energyPlot').innerHTML=`<div class="row trajEnergy"><span class="energyUnit">能量 / (kJ·mol⁻¹)</span><span>势能 <b id="potE"></b></span><span>动能 <b id="kinE"></b></span><span>总能量 <b id="allE"></b></span></div>
    <svg class="energySVG" viewBox="0 0 746 62" preserveAspectRatio="none" role="img" aria-label="轨迹势能、动能与总能量曲线">
      <line x1="8" y1="56" x2="738" y2="56" stroke="#c0d1de"/>
      <path d="M8 ${toY(mode.frames[0][6]+mode.frames[0][7])}h730" stroke="#7396b2" stroke-width="1.3" stroke-dasharray="5 5" fill="none"/>
      ${[6,7].map((k,j)=>`<path d="M${mode.frames.map((v,i)=>toX(i).toFixed(2)+' '+toY(v[k]).toFixed(3)).join(' L')}" stroke-width="2.2" stroke="${j?'#d77317':'#078171'}" fill="none"/>`).join('')}
      <path id="trayCursor" stroke="#254966" stroke-width="2.4" d="M8 2v56"/>
    </svg>`
 }
 function controls(){
  foot.innerHTML=btn('trajPlay',run?'Pause':'Play',run?'暂停':index===last?'重播':'播放','primary')+btn('trajReset','RotateCcw','复原')+btn('trajPivot','Focus','碰撞区')+seg([['.25','慢放'],['1','正常']],speed===1?'1':'.25','trajSpeed')
 }
 function draw(){
  frame=mode.frames[index];scene.moveAtoms(frame,run)
  $('#trajAt').value=index
  $('#trajClock').textContent='模拟时间　'+(index*mode.step).toFixed(1)+' / '+(last*mode.step).toFixed(0)+' fs'
  const after=index>mode.pivot+40
  const phase=after?(mode.react?'交换后　HCl + H·':'散射后　H₂ + Cl·'):index<mode.pivot-36?'接近　H₂ + Cl·':'碰撞区'
  $('#trajState').textContent=phase
  $('#distH').textContent=(inter(frame,1,2)*100).toFixed(1)+' pm'
  $('#distCl').textContent=(inter(frame,0,1)*100).toFixed(1)+' pm'
  $('#potE').textContent=frame[6].toFixed(2);$('#kinE').textContent=frame[7].toFixed(2);$('#allE').textContent=(frame[6]+frame[7]).toFixed(2)
  $('#trayCursor').setAttribute('d','M'+(8+730*index/last)+' 2v56')
 }
 function seek(i){run=false;moment=index=clamp(+i,0,last);controls();draw()}
 load()
 setTick(dt=>{
  if(!run)return
  moment=clamp(moment+dt*speed*52,0,last)
  if(index!==Math.round(moment)){index=Math.round(moment);draw()}
  if(moment===last){run=false;controls();draw()}
 })
 on({trajectory:i=>{scenario=+i;load()},trajPlay:()=>{if(index===last)seek(0);run=!run;controls();if(!run)draw()},
 trajView:k=>['plus','minus'].includes(k)?scene.zoom(k==='plus'?1.18:1/1.18):scene.nudge(k),
 trajStep:t=>seek(index+Number(t)),trajPivot:()=>seek(mode.pivot),trajCamera:()=>scene.reset(),trajReset:()=>{scene.reset();seek(0)},trajSpeed:s=>{speed=+s;controls()},
 trajLabel:()=>{labels=!labels;scene.labels(labels);$('[data-act="trajLabel"]').classList.toggle('chosen',labels)},
 motionHelp:()=>modal('氯原子与氢分子碰撞 · 模型说明',`<div class="prose">
  <h3>这条轨迹是怎样得到的？</h3><p>按选必 1 第 78–79 页的基元反应，采用 Allison、Lynch、Truhlar、Gordon 于 1996 年发表的 ClH₂ 基态 G3 势能面（POTLIB clh2g3，J. Phys. Chem. 100, 13575–13587）。在质心参考系中积分牛顿方程，以 0.2 fs 为间隔保存原子坐标，1 fs = 10⁻¹⁵ s。</p>
  <h3>如何比较</h3><p>起始时 H₂ 质心与 Cl 沿入射方向相距 490 pm。两氢处于该势能面平衡键长，初始无振动和转动。取向角是 H—H 轴与入射方向的夹角，碰撞参数是初始相对速度所在直线与靶心的垂直距离。A、B 只用于跟踪两个同种的氢核。</p>
  <p>纵向数值为每摩尔碰撞体系的能量，横向为模拟时间。曲线取零点为远离的氯原子和处于平衡键长的 H₂。开始时相互作用很小，系统总能量与初始相对平动能有微小差别。动能包含平动、转动和振动的动能部分。</p>
  <h3>适用边界</h3><p>这是五条选定初始条件的经典轨迹，不代表所有碰撞的统计分布。忽略零点振动、量子隧穿与电子激发。显示连线只为帮助辨认反应物和产物。碰撞区内不据此指认稳定中间体。碰撞区标记靠近原子交换或反弹的构型。杆随距离显示，不是键级测量。能量随时间变化的轨迹与教材的反应历程示意图含义不同，不能从单次轨迹峰高读出实验活化能。</p>
  <p>对照 ChemPotPy 1.0.7 收录的 G3 实现逐帧检查势能和梯度。各轨迹积分总能量最大绝对漂移小于 0.00001 kJ/mol。显示位数经过舍入。</p>
 </div>`,'bigmodal')})
 return ()=>scene.destroy()
}
