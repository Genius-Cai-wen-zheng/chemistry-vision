import {$,$$,btn,ic,on,seg,ref,range,clamp,modal,sub} from './core'
import {viewer,thumbnail} from './render3d'
import {balance} from './balance'
import molecules from './models.json'
export const routes=[
 ['乙烯水合','C2H4 + H2O = CH3CH2OH','加成','催化剂，适宜温度和压强','碳碳双键转变为单键，两个碳原子分别与 H、OH 相连。',[4,49]],
 ['乙醇消去','CH3CH2OH = C2H4 + H2O','消去','浓硫酸，迅速加热至约 170 ℃','从相邻的两个碳上脱去 H 和 OH，形成碳碳双键。',[4,52]],
 ['乙醇氧化','CH3CH2OH + O2 = CH3CHO + H2O','氧化','铜或银催化，加热','与羟基相连的碳失去一个氢，羟基也失去一个氢，形成醛基。',[1,110]],
 ['乙醛还原','CH3CHO + H2 = CH3CH2OH','加成与还原','催化加氢','羰基的碳、氧原子各连接一个氢。碳氧双键转变为单键。',[4,53]],
 ['乙醛氧化','CH3CHO + O2 = CH3COOH','氧化','催化剂，加热','醛基氧化为羧基，碳骨架保持不变。',[4,53]],
 ['乙酸酯化','CH3COOH + CH3CH2OH ⇌ CH3COOCH2CH3 + H2O','酯化','浓硫酸催化，加热','正向反应中，通常按酸脱羟基、醇脱氢理解。乙酸的两个碳进入酰基，乙醇的两个碳进入乙氧基。',[4,64]],
 ['酯的水解','CH3COOCH2CH3 + H2O ⇌ CH3COOH + CH3CH2OH','水解','稀酸催化，加热','酸性水解是酯化的逆反应。若改用足量强碱，产物为羧酸盐和醇，不能直接套用此式。',[4,92]],
 ['烯烃加氢','C2H4 + H2 = C2H6','加成与还原','镍等催化剂，适宜条件','碳碳双键变成碳碳单键。原先两个双键碳上各增加一个氢。',[4,30]],
 ['氯化氢加成','C2H4 + HCl = C2H5Cl','加成','适宜催化条件','两个双键碳分别连接氢和氯。乙烯的两个碳原子等价。',[4,48]],
 ['甲烷取代','CH4 + Cl2 = CH3Cl + HCl','取代','光照，仅列第一步取代','氯原子取代甲烷中的一个氢。反应还可继续，不应推断产物只有一氯甲烷和氯化氢。',[1,87]],
 ['甲烷燃烧','CH4 + O2 = CO2 + H2O','完全氧化','氧气充足，点燃','碳原子进入二氧化碳，氢原子进入水。区分充分燃烧与不完全燃烧。',[1,94]],
 ['乙醇燃烧','CH3CH2OH + O2 = CO2 + H2O','完全氧化','氧气充足，点燃','比较乙醇的催化氧化。完全燃烧时碳碳键也断裂，产物中不再保留原碳骨架。',[1,110]]
]
export function organic({title,stage,foot,side,part}){
 let at=routes[part]?Number(part):0,cur=[],spin=false,show=false
 function clean(){cur.forEach(v=>v.destroy());cur=[]}
 function draw(){
  clean();$('main').dataset.visual='demos/organic/'+at
  let [name,raw,type,cond,point,cite]=routes[at],r=balance(raw)
  const models=r.all.map(x=>molecules.find(m=>m.id===x.formula))
  title.innerHTML=`<h2>${name}</h2>${btn('orgDetail','Info','读图说明','ghost')}`
  stage.innerHTML=`<div class="orgPath"><div class="orgTitle">${r.result}</div><div class="caption">${type}　·　${cond}</div></div>
  <div class="orgScenes">${[0,r.cut].map((j,i)=>`<div class="orgMain"><div class="viewport" id="org${i}"></div>${btn('go:lab:mol:'+models[j].id,'Box',models[j].name+' · '+sub(models[j].id),'ghost')}</div>`).join('<span class="reactionArr">'+(r.arrow==='⇌'?'⇌':'→')+'</span>')}</div>
  <div class="orgTotals">${models.map((x,i)=>`${i===r.cut?'<strong>'+r.arrow+'</strong>':i?'+':''}<button class="molPart" data-act="go:lab:mol:${x.id}"><img src="${thumbnail(x)}" alt="${x.name}"><b>${r.coeffs[i]} × ${sub(x.id)}</b></button>`).join('')}</div>
  <div class="row center gapSmall wrap orgCheck">${r.rows.map(row=>'<span>'+ic('Check')+' '+row.name+'　'+row.left+' = '+row.right+'</span>').join('')}</div>`
  for(let [i,j] of [0,r.cut].entries())cur.push(viewer($('#org'+i),models[j],{style:'ball',spin,labels:show}))
  side.innerHTML=`<h2>选择转化路线</h2><div class="routeList">${routes.map(([n],i)=>btn('orgAt:'+i,null,n,at===i?'chosen':'')).join('')}</div><div class="notebox"><h3>${ic('Lightbulb')}观察要点</h3><p>${point}</p></div>${ref(...cite)}`
  buttons()
 }
 function buttons(){foot.innerHTML=btn('orgSpin',spin?'Pause':'Play',spin?'暂停':'旋转模型',spin?'chosen':'')+btn('orgLabels','Type','元素符号',show?'chosen':'')+'<span class="flex"></span>'+btn('orgAt:'+((at+routes.length-1)%routes.length),'ChevronLeft','','','上一条转化')+btn('orgAt:'+((at+1)%routes.length),'ChevronRight','下一条','primary')}
 on({orgAt:i=>{at=+i;draw()},orgSpin:()=>{spin=!spin;cur.forEach(v=>v.spin(spin));buttons()},orgLabels:()=>{show=!show;cur.forEach(v=>v.labels(show));buttons()},orgDetail:()=>modal('如何读这张反应图','<div class="prose"><p>上方是已配平的反应总式和主要反应条件。中间放大对比方程式两侧的第一种分子，可单独拖动。下方列出全部反应物与产物，数字表示化学计量数，点击分子即可打开三维模型。</p><p>旋转用来观察构型，两侧分别缩放。结构对比只描述反应前后，不模拟基元反应历程、过渡态或原子运动路径。</p></div>')})
 draw()
 return clean
}
