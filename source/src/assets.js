import {companions,companionNote,checkCompanions} from './companions'
import {transferQuery,transferScore} from './reactionSearch'
import mapping from './coverage.json'
import curation from './lesson_media.json'
import {containsWord,keyFor} from './lexicon'
import {norm,findLesson,books,lessons} from './core'
import molecules from './models.json'
import {crystals,orbitals} from './solid'
import routes from './organic-data.json'
import {samples,balance} from './balance'
import {extras} from './extras'
import {pairs} from './pairs'

export const assetKinds={'mol':['分子','Box'],'compare':['对照','GitCompareArrows'],'solid':['晶体','Shapes'],'cloud':['轨道','Orbit'],'demo':['动态演示','FlaskConical'],'extra':['教材探究','Microscope'],'board':['智能黑板','NotebookPen'],'table':['周期表','TableProperties']}
export const assets=[]
function add(id,name,kind,ref,keywords,tip,related=[],origin=''){
 const [b,p]=ref,lesson=findLesson(b,p)?.id
 assets.push({id,name,kind,ref,source:'B'+(b+1)+'-P'+p,keywords:[...new Set(keywords.filter(Boolean))],tip,lessons:[...new Set([lesson,...related].filter(Boolean))],origin})
}
for(const [kind,set] of [['mol',molecules],['solid',crystals],['cloud',orbitals]]){
 for(const d of set)add('lab/'+kind+'/'+d.id,d.name+(kind==='mol'?' · '+d.formula:kind==='cloud'?' 原子轨道':''),kind,d.ref,[d.name,d.id,d.formula,d.shape,d.tag,d.condensed,...(d.keys||[]),...(d.marks||[]).map(w=>w.name),kind==='solid'?'晶胞':kind==='cloud'?'电子云':'空间结构',kind==='mol'?'分子模型':null,...(kind==='cloud'?['原子轨道','形状','概率密度','核外电子','空间取向']:[])],d.info,[],d.source|| (kind==='cloud'?'氢原子波函数概率采样':'理想晶体结构示意'))
}
for(const [a,b,name,keys,ref,tip] of [...pairs,
 ['H2O','NH3','水和氨','孤电子对 键角 VSEPR 价层电子对互斥理论',[3,44],'绕轴旋转模型，比较中心原子周围的成键方向、键角以及孤电子对数。'],
 ['CH4','NH3','甲烷和氨','孤电子对 键角 正四面体形 三角锥形',[3,51],'比较四个成键方向和三个成键方向，说明分子形状与价层电子对的空间分布有何区别。'],
 ['H2O','CO2','水和二氧化碳','键角 极性 非极性 偶极矩 直线形 V形',[3,58],'比较键的方向，判断两个键的偶极矩能否相互抵消。'],
 ['CH3CH2OH','CH3OCH3','乙醇和二甲醚 · 同分异构体','官能团 同分异构 醚 羟基',[4,157],'两种分子的组成相同，氧原子的连接方式有何差别？'],
 ['C2H4','C2H2','乙烯和乙炔','烷烃 烯烃 炔烃 双键 三键 杂化轨道',[3,50],'比较碳原子周围的键角、基团取向及原子共面情况。'],
 ['C2H6','C2H4','乙烷和乙烯','单键 双键 杂化轨道',[1,97],'从碳原子成键方向比较两种分子的空间构型。'],
 ['CH3CH2OH','C6H5OH','乙醇和苯酚','官能团 羟基 醇和酚',[4,66],'羟基直接相连的碳各有什么特点？'],
 ['CH3CHO','CH3COCH3','乙醛和丙酮','醛和酮 羰基 加成反应',[4,7],'观察羰基两边的基团，找出醛与酮的结构差别。'],
 ['CH3COOH','CH3COOCH2CH3','乙酸和乙酸乙酯','酯化反应 羧酸 羧基 酯基',[1,113],'比较与羰基碳相连的基团，追踪酯化前后的结构变化。']
])add('lab/mol/'+a+'/'+b,name,'compare',ref,[a,b,...keys.split(' '),...name.split(' · ')[0].split('和')],tip)
for(const [id,name,ref,keys,tip,related] of [
 ['balance','合成氨的动态平衡',[2,84],'化学平衡 平衡移动 合成氨 气体 压强 温度 速率 催化剂 可逆反应 NH3','调整温度和压强，比较有无催化剂时达到平衡的快慢与平衡组成。',['223','322','323','133']],
 ['motion','氯原子与氢分子碰撞',[2,78],'活化能 基元反应 分子碰撞 有效碰撞 过渡态 速率 H2 HCl 氢分子 氯原子 势能面 能量守恒 反应历程','跟踪氢核，比较不同入射条件下的交换和反弹。观察势能、动能和总能量的变化。',['223']],
 ['motion/1','倾斜碰撞与原子交换',[2,78],'分子碰撞 有效碰撞 活化能 反应取向 基元反应 Cl H2 HCl 斜碰','对照沿键正碰，比较偏转和 HCl 的形成。',['323']],
 ['motion/2','垂直侧碰与散射',[2,78],'分子碰撞 无效碰撞 反应取向 Cl H2 氯原子 侧碰','比较相同入射能下的取向。此例氢分子发生散射，未形成 HCl。',['323']],
 ['motion/3','低能正碰与散射',[2,78],'分子碰撞 无效碰撞 活化能 Cl H2 氯原子 散射','保持沿键入射，将初始相对平动能降到 20 kJ/mol。观察接近后返回的氢分子。',['323']],
 ['motion/4','偏心碰撞与散射',[2,78],'分子碰撞 无效碰撞 偏心 碰撞参数 散射 氯原子 氢分子','改变碰撞参数，观察散射后两氢核的相对运动。',['323']],
 ['ph','强酸强碱滴定',[2,135],'酸碱中和 pH 滴定曲线 等量点 滴定终点 指示剂 突跃','逐滴加入 NaOH，比较等量点前后各 0.01 mL 的 pH 变化。',['331','122']],
 ['cell','双液铜锌原电池',[2,14],'原电池 盐桥 铜锌电池 氧化还原反应 化学电源 电化学 电流 电子迁移','切换外电路与盐桥，观察电子和离子的运动方向。',['123','222','314']],
 ['cell/electrolysis','电解熔融氯化钠',[2,24],'电解池 氯化钠 熔融 电化学 阴极 阳极 钠 氯气','区分导线和熔融电解质中的载流粒子，观察阴极和阳极产物。',['122','123','112']],
 ['ions','氯化银沉淀',[0,61],'银离子 氯离子 Ag+ Cl- 氯化银 离子反应 沉淀反应 离子方程式 旁观离子 硝酸银 AgCl','改变混合比例，隐藏旁观离子，核对净离子反应中的配比。',['333','334']]
]) add('demos/'+id,name,'demo',ref,keys.split(' '),tip,related)
for(const [i,[name,,type,cond,point,ref,d]] of routes.entries()){
 const words=[name,type,'有机转化',d.section,...d.keywords,...d.species.flatMap(z=>[z.name,z.id,z.formula,z.label,z.mark])]
 add('demos/organic/'+i,name,'demo',ref,words,d.equation+'　'+cond+'。'+point,d.related,d.scope)
 const parts=d.species.map(({name,label,coeff,formula,id,phase})=>({name,label,coefficient:String(coeff),formula,symbol:phase,model:id?'lab/mol/'+id:undefined}))
 assets.at(-1).reaction={group:d.section,type,conditions:cond,equation:d.equation,
  reactants:parts.slice(0,d.cut),products:parts.slice(d.cut),
  sources:d.refs.map(([b,p])=>'B'+(b+1)+'-P'+p)}
}
for(const [i,[name,raw,condition,ox,red,note,ref]] of samples.entries())add('board/'+i,name+' · 配平','board',ref,[name,'方程式','守恒','配平',(ox||red)?'氧化还原反应':'',...balance(raw).all.map(z=>z.formula)],balance(raw).result+'　'+condition+'。'+note,(ox||red)?['123']:[])
add('table','元素周期表','table',[3,16],['元素周期表','电负性','元素周期律','原子半径','电离能','主族','周期','原子序数','电子排布'],'切换着色依据，选中两种元素比较价层排布和元素性质。',['211','212','213','413'])
checkCompanions(extras)
for(const x of extras)add('explore/'+x.id,x.name,'extra',x.ref,x.keywords,x.tip||'结合'+x.keywords.slice(0,3).join('、')+'进行演示，回到教材原页核对证据。',[x.lesson])
const assetMap=new Map(assets.map(a=>[a.id,a]))
export const assetById=id=>assetMap.get(id)
for(const a of assets.filter(a=>a.kind==='extra')){
 const models=companions(a.id.slice(8))
 for(const id of models){
  if(!['mol','solid','cloud'].includes(assetById(id)?.kind))throw Error('关联模型不存在 '+a.id+' '+id)
 }
 if(models.length){a.linkedModels=models;a.modelNote=companionNote(a.id.slice(8))}
}
for(const [id,items]of Object.entries(curation)){
 for(let {visual} of items){
  const a=assetById(visual)
  if(!a||a.kind==='extra'&&a.lessons[0]!==id&&!mapping[id].some(t=>t.visuals.includes(a.id)))throw Error('课目与教学演示不匹配 '+id+' '+visual)
  if(!a.lessons.includes(id))a.lessons.push(id)
 }
}
export function teachingInfo(a){
 if(a.id.startsWith('demos/organic/')){
  const d=routes[Number(a.id.split('/')[2])][6]
  return {question:d.prompt,guide:d.limit}
 }
 if(a.kind!=='extra')return {}
 const x=extras.find(z=>'explore/'+z.id===a.id)
 return x.describe?x.describe():{question:x.question,guide:x.guide}
}
for(const [id,topics]of Object.entries(mapping)){
 for(const t of topics)for(const name of t.visuals){
  let a=assetById(name)
  if(!a)throw Error('主题中的素材不存在 '+id+' '+name)
  if(!a.lessons.includes(id))a.lessons.push(id)
 }
}
export const assetIcon=a=>assetKinds[a.kind][1]
export const assetName=a=>assetKinds[a.kind][0]
export function linkedAssets(lesson,query=''){
 const k=keyFor(query),pair=transferQuery(query)
 return assets.map(a=>{
  const exact=a.lessons.includes(lesson)
  const score=200*transferScore(a.reaction,pair)+(exact?(a.kind==='extra'?50:20):0)+(k?([a.name,...a.keywords].some(w=>keyFor(w)===k)?100:containsWord([a.name,...a.keywords].join("|"),query)?55:0):0)
  return [score,a]
 }).filter(([s])=>s>0).sort((a,b)=>b[0]-a[0]).map(x=>x[1])
}

// Secondary image references are embedded only for the activities used in a lecture.
const relatedTerms={
 'lab/mol/CH4':['sp³','sp3杂化','正四面体','甲烷分子'],
 'lab/mol/NH3':['氨分子','孤电子对','键角','三角锥形'],
 'lab/mol/H2O':['水分子','孤电子对','键角','角形'],
 'lab/mol/CO2':['二氧化碳分子','直线形','极性键'],
 'lab/mol/H2O/NH3':['氨分子','水分子','价电子对互斥理论','氨的键角','水的键角'],
 'lab/mol/H2O/CO2':['水分子','分子的极性','二氧化碳分子'],
 'lab/mol/CH3CH2OH/C6H5OH':['醇与酚','羟基活性'],
 'lab/mol/CH3CH2OH/CH3OCH3':['同分异构体','构造异构','官能团异构'],
 'lab/mol/C2H4':['sp²','sp2杂化','双键','平面形'],
 'lab/mol/C2H2':['sp杂化','三键','直线形'],
 'lab/solid/NaCl':['离子键','氯化钠晶胞','配位数','Na+','Cl-'],
 'demos/balance':['勒夏特列原理','勒沙特列原理','平衡移动原理','平衡常数'],
 'demos/organic/5':['乙酸乙酯','制取乙酸乙酯','酯化反应'],
 'explore/x1-inquiry':['氯水','氯气的性质'],
}
for(const a of assets){
 a.keywords=[...new Set([...a.keywords,...(relatedTerms[a.id]||[])])]
 const pages=[]
 if(a.kind==='extra')pages.push(...(extras.find(t=>'explore/'+t.id===a.id)?.refs||[]))
 if(a.id==='lab/mol/H2O/NH3'||a.id==='lab/mol/H2O/CO2')pages.push([3,44])
 if(a.id==='lab/mol/CH3CH2OH/CH3OCH3')pages.push([4,63],[2,94])
 if(a.kind==='compare'){
  const specs=a.id.split('/').slice(2).map(k=>molecules.find(m=>m.id===k))
  for(const spec of specs)pages.push(spec.ref)
  a.keywords=[...new Set([...a.keywords,...specs.flatMap(s=>[s.name,s.formula])])]
  a.origin=[...new Set(specs.map(s=>s.source))].join(' / ')
 }
 if(a.id==='lab/mol/CCl4'||a.kind==='compare'&&a.id.split('/').includes('CCl4'))pages.push([3,53])
 if(a.id==='explore/x5-dimer')pages.push([3,107])
 if(a.id==='explore/x5-forecast')pages.push([4,55])
 if(a.id==='board/4'||a.id==='demos/balance')pages.push([2,87],[2,88])
 if(a.id==='lab/solid/ice-Ih')pages.push([3,76],[3,79])
 if(a.id==='table'){for(const p of [18,21,23,26])pages.push([3,p]);pages.push([1,14])}
 if(a.id==='demos/balance')pages.push([2,85])
 if(a.id.startsWith('demos/motion')){pages.push([2,79]);a.origin='微观示意 · 经典力学计算轨迹，G3 势能面（Allison 等，1996）。时间为模拟时间。'}
 if(a.id.startsWith('demos/cell')){pages.push([2,14],[2,24],[2,25]);a.origin='微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。'}
 if(a.id==='demos/ions'){pages.push([0,58],[2,120]);a.origin='微观示意 · 演示计量关系与晶格，运动路径及时间仅供讲解。'}
 if(a.id==='lab/mol/H2O'||a.id==='lab/mol/NH3'||a.kind==='compare'&&/H2O|NH3/.test(a.id))pages.push([3,44],[3,53],[3,54])
 if(a.id.startsWith('demos/organic/')){
  const d=routes[Number(a.id.split('/')[2])][6]
  pages.push(...d.refs)
  for(const z of d.species)if(z.id)pages.push(molecules.find(m=>m.id===z.id).ref)
 }
 a.additional=[...new Set(pages.map(([b,p])=>'B'+(b+1)+'-P'+p).filter(k=>k!==a.source))]
}
export function mediaPages(id){
 const a=assetById(id)
 return a?[a.source,...a.additional]:[]
}
