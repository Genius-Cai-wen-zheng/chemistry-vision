import {$, $$, btn, ic, esc, norm, on, ref, modal} from './core'
import {viewer} from './render3d'
import molecules from './models.json'
import compiled from './organic-data.json'
import './organic.css'

// Keep the original six fields and the first twelve positions stable for
// existing lessons. The seventh field has reviewed stoichiometry and species.
export const routes=compiled
const model=new Map(molecules.map(m=>[m.id,m]))
const steps=['预测产物','比较结构','核对守恒']
const topics=['烷烃与燃料','烯烃与炔烃','芳香烃','卤代烃','醇与酚','醛与酮','羧酸与衍生物','糖与氨基酸','有机合成','高分子']
const types=['加成','取代','消去','氧化','还原','水解','酯化','酯交换','缩合','聚合','酸碱']
const kinds={'聚合':/加聚|缩聚|共聚/,'酸碱':/酸碱|电离|中和/}
const source=([b,p])=>(b===1?'必修二':'选必三')+' · '+p+' 页'
const searchKey=text=>norm(text).replace(/[—‐‑-]/g,'')
const records=routes.map(([name,raw,type,cond,point,ref,d],i)=>({i,name,type,section:d.section,
 key:searchKey([name,type,d.section,raw,cond,point,d.equation,...d.keywords,
  ...d.species.flatMap(z=>[z.label,z.formula,z.name,z.mark,...(model.get(z.id)?.keys||[])]),
  ...d.refs.flatMap(([b,p])=>['B'+(b+1)+'-P'+p,p+'页',source([b,p])])].filter(Boolean).join(' '))}))
const options=(label,items)=>'<option value="">'+label+'</option>'+items.map(txt=>'<option>'+esc(txt)+'</option>').join('')
const pressed=(action,icon,label,on,title='')=>btn(action,icon,label,on?'chosen':'',title).replace('<button','<button aria-pressed="'+on+'"')
function mathSide(items){
 return items.map(z=>'<span class="orgTerm">'+(z.coeff==='1'?'':'<b>'+z.coeff+'</b>')+esc(z.label)+(z.phase||'')+'</span>').join('<span class="orgPlus"> + </span><wbr>')
}
function formula(label){
 // Teach finite chains without inventing a conformation or an ion pair.
 return esc(label).replaceAll('—','—<wbr>').replaceAll(')(',')<wbr>(')
}
export function organic({title,stage,foot,side,part}){
 let at=/^\d+$/.test(part)&&routes[+part]?+part:0
 let step=2,spin=false,labels=false,views=[],picks=[],matches=records
 const clear=()=>{views.forEach(v=>v?.destroy());views=[]}
 const main=$('main')
 stage.classList.add('orgStage');foot.classList.add('orgFoot')
 title.classList.add('orgHeading');side.classList.add('orgSide')
 side.innerHTML=`<div class="orgListTitle row between"><h2>转化路线</h2><span class="caption" id="orgCount"></span></div>
 <div class="orgFilters">
  <select aria-label="有机物或合成主题" id="orgGroup">${options('全部主题',topics)}</select>
  <select aria-label="反应类型" id="orgType">${options('全部反应',types)}</select>
 </div>
 <div class="orgFinder">${ic('Search')}<input id="orgSearch" aria-label="搜索转化路线" type="search" placeholder="搜物质、反应或页码" autocomplete="off">
 ${btn('orgClear','X','','ghost','清除筛选')}</div>
 <div class="routeList scroll" aria-label="转化路线列表"></div>
 <section class="orgNotes"></section>`
 const group=$('#orgGroup',side),kind=$('#orgType',side),q=$('#orgSearch',side)
 const list=$('.routeList',side),notes=$('.orgNotes',side)
 function reveal(){
  const item=$('.chosen',list)
  if(!item)return
  const y=item.offsetTop
  if(y<list.scrollTop+2||y+item.offsetHeight>list.scrollTop+list.clientHeight-2)
   list.scrollTop=y-Math.floor((list.clientHeight-item.offsetHeight)/2/item.offsetHeight)*(item.offsetHeight+parseFloat(getComputedStyle(list).rowGap))-2
 }
 function filter(){
  const words=q.value.trim().split(/\s+/).map(searchKey).filter(Boolean)
  matches=records.filter(z=>(!group.value||z.section===group.value)&&
   (!kind.value||(kinds[kind.value]?.test(z.type)??z.type.includes(kind.value)))&&
   words.every(k=>z.key.includes(k)))
  $('#orgCount',side).textContent=matches.length===records.length?'共 '+records.length+' 条':matches.length+' / '+records.length+' 条'
  $('[data-act="orgClear"]',side).hidden=!group.value&&!kind.value&&!q.value
  list.innerHTML=matches.length?matches.map(({name,i})=>btn('orgAt:'+i,null,name,i===at?'chosen':'')).join(''):
   '<div class="orgEmpty"><p>没有匹配的路线</p>'+btn('orgClear','RefreshCcw','查看全部')+'</div>'
  list.scrollTop=0;reveal();controls()
 }
 function clearFilter(){q.value=kind.value=group.value='';filter()}
 group.onchange=kind.onchange=q.oninput=filter
 q.onkeydown=e=>{if(e.key==='Enter'&&matches.length)choose(matches[0].i)}
 function controls(){
  const noViews=!views.some(Boolean),off=noViews?' hidden':''
  const locked=!matches.length||(matches.length===1&&matches[0].i===at)
  const move=(dir,icon,txt,help)=>btn('orgMove:'+dir,icon,txt,'',help).replace('<button','<button'+(locked?' disabled':''))
  foot.innerHTML=`<div class="orgSteps" role="group" aria-label="观察步骤">${steps.map((name,i)=>pressed('orgStep:'+i,null,name,step===i)).join('')}</div>
   <div class="orgModelTools"${off}>${pressed('orgSpin',spin?'Pause':'Play',spin?'暂停':'旋转',spin,spin?'暂停旋转':'旋转模型')}${pressed('orgLabels','Type','元素符号',labels,'显示元素符号')}${btn('orgZoom:minus','Minus','','','缩小模型')}${btn('orgZoom:plus','Plus','','','放大模型')}${btn('orgHome','Focus','','','复位模型')}</div>
   <div class="orgNext">${move(-1,'ChevronLeft','','上一条转化')}${move(1,'ChevronRight','下一条','下一条转化')}</div>`
 }
 function scene(z,i){
  const selected=step===1&&z.mark
  const display=z.id?`<div class="viewport" id="org${i}" role="img" aria-label="${esc(z.name)}的分子模型，可拖动旋转"></div>`:
   `<div class="orgSheet"><strong class="orgNotation">${formula(z.label)}</strong></div>`
  const label=z.id?btn('go:lab:mol:'+z.id,'Box',z.name,'ghost','打开'+z.name+'的三维模型'):`<b class="orgCaption">${esc(z.name)}</b>`
  return `<section class="orgMain" data-key="${esc(z.key)}"><div class="orgSpot">${i?'产物':'反应物'}<span>${esc(selected||z.kind)}</span></div>${display}${label}</section>`
 }
 function totals(d){
  // A species card changes only its own side. It never changes the equation.
  const terms=d.species.map((z,j)=>{
   const active=picks.includes(j),sign=j===d.cut?d.arrow:j?'+':''
   const prefix=sign?'<span class="orgOperator">'+sign+'</span>':''
   return prefix+`<button class="molPart${active?' chosen':''}" type="button" aria-pressed="${active}" data-act="orgPick:${j}" title="比较${esc(z.name)}"><b>${z.coeff} ×</b><span>${esc(z.name)}</span></button>`
  }).join('')
  return `<div class="orgTotals" aria-label="选择要放大比较的物种">${terms}</div>
   <div class="orgCheck">${d.rows.map(([el,n])=>`<span>${ic('Check')}<b>${el}</b> ${n} = ${n}</span>`).join('')}</div>`
 }
 function note([name,raw,type,cond,point,cite,d]){
  const text=step===0?('从'+d.species[0].name+'的'+(d.species[0].mark||'组成')+'出发，结合反应条件，判断哪些原子或基团会保留。'):step===1?d.limit:point
  notes.innerHTML=`<h3 class="itemHead">${ic(step===0?'CircleHelp':'Lightbulb')}${['先想一想','适用范围','观察要点'][step]}</h3>
   <p>${esc(text)}</p>${step===2?'<p class="orgLimit">'+esc(d.limit)+'</p>':''}
   <div class="orgRefs">${(d.refs.length>4?d.refs.slice(0,3):d.refs).map(p=>ref(...p,source(p))).join('')+(d.refs.length>4?btn('orgRefs','BookOpen','全部 '+d.refs.length+' 页','ref'):'')}</div>`
 }
 function render(keep=false){
  const r=routes[at],[name,raw,type,cond,point,cite,d]=r,all=d.species
  const left=all.slice(0,d.cut),right=all.slice(d.cut)
  const saved=keep?views.map((v,i)=>v&&[$$('.orgMain',stage)[i]?.dataset.key,v.pose()]):[]
  clear();main.dataset.visual='demos/organic/'+at
  stage.dataset.step=String(step)
  title.innerHTML='<h2>'+esc(step?name:d.section+' · 预测产物')+'</h2>'+btn('orgDetail','Info','读图说明','ghost')
  const equation=mathSide(left)+'<span class="orgPlus orgArrow"> '+d.arrow+' </span><wbr>'+(step?mathSide(right):'<span class="orgQuestionMark">？</span>')
  const guess=`<section class="orgGuess"><span>${ic('CircleHelp')} 预测产物</span><p>${esc(d.prompt)}</p></section>`
  stage.innerHTML=`<div class="orgPath">
    <div class="orgTitle${d.equation.length>50&&step?' orgWide':''}">${equation}</div>
    <div class="orgConditions"><b>${esc(type)}</b><span>${esc(cond)}</span></div>
   </div>
   <div class="orgScenes">${scene(all[picks[0]],0)}<span class="reactionArr">${d.arrow}</span>${step?scene(all[picks[1]],1):guess}</div>
   ${step===2?totals(d):'<p class="orgReading">'+esc(step?point:'反应物　'+left.map(z=>z.name).join('、'))+'</p>'}
   <div class="orgScope"><b>微观示意 · 分步表征</b><span>${esc(d.scope.slice(d.scope.indexOf('，')+1))}</span></div>`
  for(const i of step?[0,1]:[0]){
   const z=all[picks[i]]
   if(!z.id)continue
   const v=viewer($('#org'+i,stage),model.get(z.id),{style:'ball',spin,labels})
   views[i]=v
   if(saved[i]?.[0]===z.key)v.restore(saved[i][1])
   if(step===1&&z.focus)v.highlight(z.focus)
  }
  note(r);controls()
 }
 function choose(i){
  if(!routes[i])return
  at=+i;picks=[0,routes[at][6].cut];render()
  for(const b of $$('button[data-act^="orgAt:"]',list))b.classList.toggle('chosen',b.dataset.act==='orgAt:'+at)
  reveal()
  if(!window.chemRoute&&/^#demos\/organic(?:\/\d+)?$/.test(location.hash))
   history.replaceState(history.state,'','#demos/organic/'+at)
 }
 function shift(by){
  if(!matches.length)return
  const i=matches.findIndex(z=>z.i===at)
  choose(matches[(i<0?(by>0?0:matches.length-1):(i+by+matches.length)%matches.length)].i)
 }
 function read(){
  const [name,raw,type,cond,point,cite,d]=routes[at]
  modal('读图说明',`<div class="prose">
  <h3>课堂步骤</h3>
  <p>先看反应物和条件，预测产物。切换到“比较结构”后，未强调的原子颜色会变浅。再用“核对守恒”比较同一元素在两侧的原子数。</p>
  <h3>结构与数量</h3>
  <p>拖动模型可以转动，双指捏合可单独缩放，也可按下方的加号、减号同时缩放两侧模型。点按分子名称可打开三维实验室。核对守恒时，点按下方物种可更换同侧展示对象，数字表示化学计量数。n 表示重复单元数。</p>
  <p>两侧独立缩放，比较反应前后稳定物种的结构。旋转只改变观察方向，不模拟反应历程或原子的运动轨迹。盐、离子和高分子等按标注的式子表示。</p>
  ${step?'<h3>'+esc(name)+'</h3><p>'+esc(point)+'</p><p>'+esc(d.limit)+'</p>':''}
  <p>${esc(d.scope)}</p><h3>教材依据</h3><div class="row wrap gapSmall">${d.refs.map(p=>ref(...p)).join('')}</div></div>`)
 }
 on({
  orgAt:i=>choose(+i),orgMove:dir=>shift(+dir),orgClear:clearFilter,
  orgStep:i=>{if(!steps[i])return;step=+i;picks=[0,routes[at][6].cut];render(true)},
  orgPick:i=>{const d=routes[at][6];if(step!==2||!d.species[i])return;picks[+i<d.cut?0:1]=+i;render(true)},
  orgSpin:()=>{spin=!spin;views.forEach(v=>v?.spin(spin));controls()},
  orgLabels:()=>{labels=!labels;views.forEach(v=>v?.labels(labels));controls()},
  orgZoom:k=>views.forEach(v=>v?.zoom(k==='plus'?1.18:1/1.18)),
  orgHome:()=>{spin=false;views.forEach(v=>{v?.spin(false);v?.reset()});controls()},
  orgRefs:()=>modal('教材依据','<div class="row wrap gapSmall">'+routes[at][6].refs.map(p=>ref(...p)).join('')+'</div>'),
  orgDetail:read
 })
 filter();choose(at)
 return clear
}
