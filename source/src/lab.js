import {containsWord} from './lexicon'
import {$,$$,btn,ic,seg,esc,sub,on,modal,close,go,toast,norm,ref,findLesson} from './core'
import molecules from './models.json'
import {crystals,orbitals,solidModel} from './solid'
import {linkPair,viewer,thumbnail,atoms,dist,angle,rendererMode,setRendererMode} from './render3d'
import {companionPose,cameraClock} from './measureView'
import './lab.css'
const sets={mol:molecules,solid:crystals,cloud:orbitals}
const types={mol:'分子',solid:'晶体与离子',cloud:'原子轨道'}
export function lab(type='mol',key,compare,downloads){
 if(!Object.hasOwn(sets,type))type='mol'
 let list=sets[type],d=list.find(x=>x.id===key)||list[0],second=type==='mol'&&compare&&compare!==d.id&&list.find(x=>x.id===compare)
 const solid=!!d.solid,cloud=!!d.cloud,graphite=d.id==='graphite',layered=graphite||d.layered,ice=d.id==='ice-Ih'
 const pairOnly=type==='mol'&&[d,second].filter(Boolean).every(x=>x.atoms.length===2)
 const mixed=type==='mol'&&second&&!pairOnly&&(d.atoms.length===2||second.atoms.length===2)
 let highlight=['',''],sync=false,adjust=false,siteCount=0
 const mirrored=Boolean(second&&d.id.slice(0,-1)===second.id.slice(0,-1)&&/[RS]$/.test(d.id)&&/[RS]$/.test(second.id))
 if(mirrored)sync=true
 let opts={perspective:!cloud,style:'ball',labels:false,spin:false,axis:true,pairs:false,links:true,repeat:1,cut:false,kind:'all'},measure=false,chosen=[],views=[],focus=false
 const app=$('#app');app.dataset.visual='lab/'+type+'/'+d.id+(second?'/'+second.id:'')
 const filter=x=>x.solid?solidModel(x):x
 if((key&&key!==d.id)||(compare&&!second))toast('没有找到该模型编号。已显示「'+d.name+'」，可从模型库重新选择。')
 // Only draw visible and near-visible previews, including in a standalone HTML file.
 const byID=new Map(list.map(x=>[x.id,x]))
 const thumb=x=>`<canvas aria-hidden="true" width="1" height="1" data-thumb="${esc(x.id)}"></canvas>`
 let stripObserver,dialogObserver
 function observeThumbs(root){
  const active=new Map()
  const show=el=>{
   const x=byID.get(el.dataset.thumb)
   if(!x||!el.isConnected||active.has(el))return
   const draw=thumbnail(el,filter(x))
   const b=el.parentElement
   let frame=0,start=0
   const loop=now=>{
    if(!el.isConnected||!b.matches(':hover,:focus-visible')||now-start>=6600){stop();return}
    draw(Math.PI*2*(now-start)/6600)
    frame=requestAnimationFrame(loop)
   }
   function stop(){
    if(frame){cancelAnimationFrame(frame);frame=0;if(el.isConnected)draw(0)}
   }
   const animate=e=>{
    if(e.pointerType==='touch'||frame||window.matchMedia('(prefers-reduced-motion: reduce)').matches)return
    start=performance.now()
    frame=requestAnimationFrame(loop)
   }
   b.onpointerenter=b.onfocus=animate;b.onpointerleave=b.onblur=stop
   active.set(el,()=>{
    b.onpointerenter=b.onfocus=b.onpointerleave=b.onblur=null
    if(frame)cancelAnimationFrame(frame)
    active.delete(el)
    el.width=1;el.height=1;delete el.dataset.ready
   })
  }
  const cells=$$('canvas[data-thumb]',root)
  let ob
  if('IntersectionObserver' in window){
   ob=new IntersectionObserver(entries=>{
    for(const {target,isIntersecting} of entries){
     if(isIntersecting)show(target)
     else active.get(target)?.()
    }
   },{root,rootMargin:'75px 130px'})
   cells.forEach(cell=>ob.observe(cell))
  }else cells.forEach(show)
  return {disconnect(){ob?.disconnect();for(const dispose of active.values())dispose()}}
 }
 const formula=x=>x.cloud?'氢原子':sub(x.formula)
 function preview(){
  return `<div class="libraryFrame panel"><div class="libraryTitle row between"><b>${types[type]}库<small> ${list.length}</small></b>${btn('lib','LayoutGrid','全部','ghost accent')}</div><div class="thumbRow">${btn('shift:-1','ChevronLeft','','ghost','向前查看')}<div class="thumbScroll">${list.map(x=>`<button data-act="model:${x.id}" class="tile ${x===d?'current':''}" title="${x.name}">${thumb(x)}<span>${x.name}</span></button>`).join('')}</div>${btn('shift:1','ChevronRight','','ghost','向后查看')}</div></div>`
 }
 function lensButton(){
  return cloud?'':btn('mv:projection',opts.perspective?'Box':'Grid2x2',opts.perspective?'透视':'正交','projectionBtn',opts.perspective?'透视投影，点此改为正交投影':'正交投影，点此改为透视投影')
 }
 function mode(){
  if(cloud)return seg([['whole','完整云图'],['cut','半剖面']],opts.cut?'cut':'whole','cut')
  if(d.ion)return ''
 if(d.id==='blackP')return seg([['3','单层'],['1','双层'],['2','三层']],opts.repeat,'repeat')
 if(d.fragment)return seg([['2','中心'],['3','桥氧'],['1','近邻']],opts.repeat,'repeat')
 if(ice)return seg([['1','六元环'],['2','加近邻']],opts.repeat,'repeat')
  if(solid)return seg([['1',graphite?'双层':'单晶胞'],['2',graphite?'三层':'2 × 2 × 2']],opts.repeat,'repeat')
  return seg([['ball','球棍'],['space','比例'],['stick','棍状']],opts.style,'style')
 }
 function tool(key,icon,text,active=false){return btn('mv:'+key,icon,text,active?'chosen':'ghost')}
 function tools(){
 return `${tool('spin',opts.spin?'Pause':'Play',opts.spin?'暂停':'自动旋转',opts.spin)}
 ${tool('fine','Move3d','微调',adjust)}
 ${cloud?tool('axis','Move3d','坐标轴',opts.axis):tool('labels','Type',solid?'粒子符号':'元素符号',opts.labels)}
 ${solid?tool('links','Waypoints',d.linkLabel||(d.id==='C'||graphite?'共价键':'近邻连线'),opts.links):cloud?'':tool('measure','Ruler','测量',measure)}
 ${solid?tool('measure','Ruler','测量',measure):''}
 ${solid&&!layered&&!ice&&!d.fragment?tool('cut','Layers','剖切',opts.cut):!solid&&!cloud?tool('compare','GitCompareArrows',second?'结束对比':'对比',second):''}
 ${tool('reset','RotateCcw','复位')}`
 }
 const names=x=>[...new Set((x.solid?solidModel(x):x).atoms.map(t=>t[0]))]
 const legend=x=>names(x).map(k=>`<span class="atomLabel"><i style="--atom:${atoms[k][1]}"></i>${k} ${atoms[k][0]}</span>`).join('')
 function viewTitle(x){return `<button class="viewTitle ${x.name.length>8?'multiName':''}" data-act="${x===d?'lib':'compareLib'}"><b>${x.name}</b><span>${formula(x)}</span>${ic('ChevronDown')}</button>`}
 function syncLabel(){
 return btn('syncPair',sync?'Link2':'Unlink',mirrored?'镜像联动':'联动旋转',sync?'chosen':'ghost')
 }
 function markRow(x,index){
 if(!x.marks?.length)return ''
 return `<div class="structureMarkers"><div class="caption">点亮结构</div><div class="row wrap">${x.marks.map((a,num)=>btn('markOn:'+index+':'+num,'',a.name,highlight[index]===a.name?'chosen':'' )).join('')}</div></div>`
 }
 function origin(x){
 if(x.reflection)return x.source
 if(x.id==='C60')return '气相衍射数据 · 结构拟合'
 if(x.source==='NIST CCCBDB')return '参考坐标 · NIST CCCBDB'
 if(x.source?.startsWith('PubChem'))return '计算构象 · '+x.source
 if(x.source==='RDKit · MMFF94')return '计算构象 · RDKit MMFF94'
 if(x.source?.startsWith('PySCF'))return '气相计算 · PySCF PBE0/def2-TZVP'
 return esc(x.source||'')
 }
 function methodNote(x){
 if(x.cell){
  const [a,b,c]=x.cell.lengths,[alpha,beta,gamma]=x.cell.angles
  const lengths=a===b?(a===c?'a = b = c = '+a+' Å':'a = b = '+a+' Å，c = '+c+' Å'):'a = '+a+' Å，b = '+b+' Å，c = '+c+' Å'
  const angles=alpha===beta?(beta===gamma?'α = β = γ = '+alpha+'°':'α = β = '+alpha+'°，γ = '+gamma+'°'):'α = '+alpha+'°，β = '+beta+'°，γ = '+gamma+'°'
  const lattice=lengths+'，'+angles
  return '<p>空间群 '+esc(x.group)+'（第 '+x.groupNo+' 号），'+lattice+'。'+esc(x.temperature)+'。'+(x.id==='graphite'||x.angstrom?'导出的直角坐标直接以 Å 为单位。':'导出的直角坐标以 a 为单位统一缩放。')+'</p><p>'+esc(x.note)+'</p>'+(x.citation?'<p><a href="'+esc(x.article)+'" target="_blank" rel="noopener noreferrer">'+esc(x.citation)+' ↗</a></p>':'')
 }
 if(x.solid)return x.id==='graphite'?'<p>教材理想层状结构。模型以 Å 为单位，采用 1.42 Å 的层内近邻距离与 3.35 Å 的层间距。球的半径仅为示意。</p>':'<p>教材理想晶体模型。以晶胞边长 a = 1 作统一缩放，可用于观察相对位置和计数，不能据此读出实测键长。</p>'
 if(x.id==='COCl2')return '<p>按 NIST CCCBDB 实验内坐标重建平面分子。所用 C=O 键长为 117.7 pm，C—Cl 键长为 173.7 pm，Cl—C—Cl 键角为 111.91°。</p>'
 if(x.source?.startsWith('PySCF')){
  const symmetry=x.id==='HgCl2'?'直线形、两条汞氯键等长':'正四面体形、四条键等长'
  return '<p>用 PySCF 在 PBE0/def2-TZVP 水平下计算气相单分子。在'+symmetry+'的约束下优化键长。数值仅为计算结果，不能直接用作实验值或固态结构数据。</p>'
 }
 return ''
 }
 const anglePad=i=>'<div class="anglePad" hidden role="group" aria-label="每次转动十五度">'+
  ['up','left','right','down'].map((k,j)=>btn('rotateStep:'+i+':'+k,['ArrowUp','ArrowLeft','ArrowRight','ArrowDown'][j],'','ghost','向'+['上','左','右','下'][j]+'旋转15度')).join('')+'<small>15°</small></div>'
 const zoomButtons=btn('mv:plus','Plus','','ghost','放大')+btn('mv:minus','Minus','','ghost','缩小')
 function shell(){
 app.innerHTML=`<div class="split labGrid"><section class="col stageCol"><div class="panel stage">
 <div class="row between screenHead">${second?'<div id="syncBtn">'+syncLabel()+'</div><div class="linkedZoom row">'+zoomButtons+'</div>':viewTitle(d)}<div class="row gap" id="mode">${lensButton()}${mode()}</div>${btn('mv:focus','Expand','','focusBtn','专注演示')}</div>
 <div class="screenArea ${second?'double':''}">${[d,second].filter(Boolean).map((x,i)=>`<div class="scene">${second?viewTitle(x):''}<div class="viewport" id="scene${i}"></div>${anglePad(i)}${second?'<small>'+x.shape+'　'+x.tag+'</small>':''}</div>`).join('')}</div>
 ${second?'':'<div class="zoom col">'+zoomButtons+'</div>'}
 <div class="readoutLine"><div id="measured" hidden></div><div id="angleTools" role="group" aria-label="观察所选三点" hidden></div></div><div id="legend" class="legend">${cloud?'<span><i style="--atom:#078981"></i>正相位</span><span><i style="--atom:#e86f38"></i>负相位</span>':legend(d)+(second?names(second).filter(x=>!names(d).includes(x)).map(k=>'<span><i style="--atom:'+atoms[k][1]+'"></i>'+k+' '+atoms[k][0]+'</span>').join(''):'')}</div>
 <div class="hint">${ic('Hand')} 单指旋转　双指缩放</div>
 <div class="row tools" id="tools">${tools()}</div></div>${preview()}</section>
 <aside class="panel labInfo col"><div class="types">${seg([['mol','分子'],['solid','晶体·离子'],['cloud','原子轨道']],type,'domain')}</div>
 <section class="sideBody scroll flex"></section><div id="more" class="col gapSmall"></div></aside></div>`
 details();mount()
 const ts=$('.thumbScroll'),cur=$('.current',ts);ts.scrollLeft=cur.offsetLeft-ts.offsetLeft-ts.clientWidth/2+cur.clientWidth/2
 stripObserver?.disconnect();stripObserver=observeThumbs(ts)
 }
 function details(){
 const refL=d.ref&&findLesson(...d.ref)
 const pairTargets=[d,second].filter(x=>['H2O','NH3'].includes(x?.id))
 $('.sideBody').innerHTML=`<div class="row between gap"><div class="itemHead">${ic(cloud?'Orbit':solid?'Box':'Atom')}${second?'结构对比':cloud?'概率分布':d.ion?'晶体内离子':solid?'晶体结构':'分子档案'}</div>${btn('sources','Info',typeof downloads==='function'?'设置与下载':'三维设置','ghost','三维设置、模型说明和来源')}</div>
 ${pairTargets.length?btn('mv:pairs','CircleDot',(second&&pairTargets.length===1?pairTargets[0].name+'的':'')+'孤电子对方向示意',opts.pairs?'full chosen':'full'):''}
 ${opts.pairs&&pairTargets.length?'<p class="caption">仅示意水或氨的中心原子上的孤电子对。'+([d,second].some(x=>x?.id==='CO2')?'CO₂ 的两个端氧各有两对，未画出。':'其他原子上的孤电子对未画出。')+'</p>':''}
 ${[d,second].filter(Boolean).map((x,index)=>`<div class="detail"><div class="chemTitle">${x.cloud?x.name:formula(x)}<span>${x.name}</span></div>
 <div class="infoRows">${!x.solid&&!x.cloud?`<div><span>原子总数</span><b>${x.atoms.length} 个</b></div><div><span>${['非极性','极性'].includes(x.tag)?'分子极性':'结构特征'}</span><b>${x.tag}</b></div>`:''}
 <div><span>${x.solid?'结构类型':x.cloud?'空间分布':['极性','非极性'].includes(x.tag)?'空间构型':'类别 / 构型'}</span><b>${x.shape}</b></div>
 ${!x.solid&&!x.cloud&&x.condensed&&x.condensed!==x.formula?`<div><span>结构简式</span><b>${sub(x.condensed)}</b></div>`:''}
 </div>
 ${markRow(x,index)}
 ${solid&&!layered&&!ice&&!d.fragment?`<div class="layerChoice"><div class="caption">${x.id==='CO2-dry'||x.molecularCenter?'按分子中心筛选':'按晶胞位置筛选'}</div>${seg([['all','全部'],['corner','顶点'],['edge','棱心'],['face','面心'],['body','内部']].filter(([k])=>k==='all'||solidModel(x).types.includes(k)),opts.kind,'kind')}</div>`:''}
 ${x.count?'<div class="counting"><b>'+(d.ion?'离子组成':ice||d.fragment?'局部片段':layered?'层状片段':'单晶胞均摊')+'</b><p>'+x.count.split('|').join('<br>')+'</p></div>':''}
 <div class="notebox"><h3>${ic('Lightbulb')}观察要点</h3><p>${x.info}</p>${x.cloud?'<p>点密度反映 |ψ|²，颜色表示波函数相位，不代表电荷。各图按画面单独缩放。</p>':''}</div>
 ${x.ref?ref(...x.ref):''}
 ${x.source?'<div class="caption dataLink">'+origin(x)+'</div>':''}
 </div>`).join('')}
 <div class="caption dataLink">${solid?d.cell?d.group+' · 晶格常数 a = '+d.a+' Å':'理想晶格 · 粒子大小为示意':cloud?'氢原子轨道 · 概率密度采样':''}</div>`
 $('#more').innerHTML=window.chemRoute?'':btn('go:graph:'+encodeURIComponentSafe(solid?d.id==='graphite'?'石墨':d.name:cloud?'原子轨道':d.name),'Network','在知识图谱中查看','full primary')+(refL?btn('go:prep:'+refL.id,'Presentation','用本节备课','full'):'')
 }
 function encodeURIComponentSafe(x){return x.replace(/:/g,'')}
 function mount(preserve=false,keepMeasure=false){
 let poses=preserve?views.map(v=>v.pose()):[]
 for(let v of views)v.destroy()
 views=[d,second].filter(Boolean).map((x,index)=>{
  let data=x.solid?solidModel(x,opts):x
  if(index===0)siteCount=data.atoms?.length||0
  const v=viewer($('#scene'+index),data,opts,i=>handlePick(i,index,data))
  if(highlight[index])v.highlight(data.marks.find(k=>k.name===highlight[index]).atoms)
  if(poses[index])v.restore(poses[index])
  return v
 })
 linkPair(views,sync,mirrored)
 if(keepMeasure&&chosen.length)views[pickIndex]?.select(chosen)
 else clearPick()
 }
 let sampled=null
 function clearPick(){
 sampled=null;$('#angleTools').hidden=true;$('#angleTools').replaceChildren()
 chosen=[];views.forEach(v=>v.select([]))
 $('.stage').classList.toggle('measuring',measure)
 const instruction=solid&&siteCount<2?'当前仅有一个粒子 · 选「全部」再测距'
  :solid&&siteCount===2?'当前仅有两个粒子 · 两点测距'
  :pairOnly?'双原子分子 · 选两点测距':mixed?'两点测距 · 同一分子至少有三个原子时可测角':'两点测距，三点测角（第二点为顶点）'
 let m=$('#measured');m.hidden=!measure;m.textContent=measure?instruction+' · # 模型序号':''
 }
 let pickIndex=-1
 function handlePick(i,index,x){
  if(cloud)return
  if(solid&&!measure){
   let type=x.types[i]
   if(d.fragment){toast(type+' · '+x.atoms[i][0]+' · 模型序号 #'+(i+1));return}
   if(d.id==='blackP'){toast('第 '+type.slice(5)+' 层 · 磷原子 · 模型序号 #'+(i+1));return}
   if(ice){
    const group=type==='ring'?'环内':'近邻'
    toast(group+' · 第 '+(1+Math.floor(i/3))+' 个水分子 · '+atoms[x.atoms[i][0]][0]+'原子')
    return
   }
   const m={corner:'顶点 · 计入 ⅛',edge:'棱心 · 计入 ¼',face:'面心 · 计入 ½',body:'内部 · 计入 1'}
   const center=(d.molecularCenter||d.id==='CO2-dry')?'　分子中心在':''
   toast(x.atoms[i][0]+center+'　'+(m[type]||'层内碳原子'));return
  }
  if(!measure){toast(x.name+' · '+atoms[x.atoms[i][0]][0]+'原子 · 模型序号 #'+(i+1));return}
  if(chosen.length>=3||pickIndex!==index){clearPick();pickIndex=index}
  if(chosen.includes(i)){clearPick();return}
  chosen.push(i);views[index].select(chosen)
  const [a,b,c]=chosen.map(k=>x.atoms[k])
  const toPm=solid&&!graphite&&!d.angstrom?100*d.cell.lengths[0]:100
  let result=chosen.map(k=>x.atoms[k][0]+'·#'+(k+1)).join(' — ')
  if(c)result+='　空间角 '+angle(a,b,c).toFixed(1)+'°'
  else if(b){
   const next=x.atoms.length>=3?'再选一点测角':solid?'当前仅测距':'双原子分子仅测距'
   result+='　'+(Math.round(dist(a,b)*toPm*10+1e-8)/10).toFixed(1)+' pm　'+next
  }else result+=solid&&siteCount<2?'　选「全部」再测距':'　再选一点测距'
  $('#measured').innerHTML='<b>'+result+'</b>'+btn('clearPick','X','','ghost','清除测量')
  if(c){
   const framing=views[index].measureViews(chosen)
   if(!framing)return
   sampled={framing,poses:views.map(v=>v.pose()),perspective:opts.perspective}
   const row=$('#angleTools'),line=framing.collinear
   row.innerHTML=btn('angleLook:front','',line?'横看':'正视','',line?'横看三点所在直线':'正视三点所在平面')+
    btn('angleLook:side','',line?'沿轴':'侧视','',line?'沿轴看三点重合':'侧视，沿第一点与第三点的连线看')+
    btn('angleLook:back','','转回','','转回选完三点时的视角')
   row.hidden=false
  }
 }
 function angleLook(which){
  if(!sampled||views.some(v=>v.held()))return
  const back=which==='back',{poses,framing,perspective}=sampled
  if(opts.spin){opts.spin=false;views.forEach(v=>v.spin(false));$('#tools').innerHTML=tools()}
  const desired=back?perspective:false
  if(opts.perspective!==desired){
   opts.perspective=desired;views.forEach(v=>v.projection(desired))
   $('#mode').innerHTML=lensButton()+mode()
  }
  views.forEach(v=>v.stopView())
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
  const clock=cameraClock(reduced?0:550),target=framing[which]
  const from=views[pickIndex].pose()[0]
  const button=$('[data-act="angleLook:'+which+'"]'),caption=$('span',button),text=caption.textContent
  let pending=sync?views.length:1
  button.setAttribute('aria-busy','true')
  if(!reduced)caption.textContent='转动中'
  const done=()=>{
   if(--pending===0){
    caption.textContent=text
    button.removeAttribute('aria-busy')
   }
  }
  views.forEach((v,i)=>{
   if(i!==pickIndex&&!sync)return
   if(back)v.orient(poses[i],clock,done)
   else if(i===pickIndex)v.orient([target,1],clock,done)
   else v.orient([companionPose(from,target,v.pose()[0],mirrored),1],clock,done)
  })
  if(which==='front'&&framing.count<3)toast('有选中的粒子被遮挡。可拖动查看，空间角保持不变。')
 }
 function markOn(index,num){
  const x=[d,second][index],m=x.marks[num],chosen=m.name!==highlight[index]
  highlight[index]=chosen?m.name:''
  views[index].highlight(chosen?m.atoms:[])
  for(let b of $$('[data-act^="markOn:'+index+':"]'))b.classList.toggle('chosen',chosen&&b.dataset.act.endsWith(':'+num))
 }
 function syncPair(){
  sync=!sync;$('#syncBtn').innerHTML=syncLabel();linkPair(views,sync,mirrored)
  if(sync&&mirrored){views.forEach(v=>v.reset());clearPick()}
 }
 function library(other=false){
  const filters=[['全部','全部'],['无机','无机'],['烃','烃'],['衍生物','烃的衍生物'],['立体','手性'],['生物','生命物质'],['应用','材料与应用']]
  if(other&&list.some(x=>x!==d&&x.formula===d.formula))filters.push(['同分','同分子式'])
  let group='全部'
  modal(other?'与'+d.name+'对比':types[type]+'库',`<div class="libhead col gapSmall"><input id="modelSearch" type="search" class="full" placeholder="搜索名称、化学式或结构特征" aria-label="搜索模型"><div id="libFilter"></div></div><div class="libgrid"></div>`,'bigmodal modelList')
  function update(){
   let q=$('#modelSearch').value
   if(type==='mol')$('#libFilter').innerHTML=seg(filters,group,'libraryTab')
   $('.libgrid').innerHTML=list.filter(x=>(!other||x!==d)&&(group==='全部'||x.group===group||group==='同分'&&x.formula===d.formula)&&containsWord([x.condensed,x.name,x.shape,x.formula,x.tag,...(x.keys||[]),...(x.marks||[]).map(m=>m.name)].join('|'),q)).sort((a,b)=>q?Number(b.name===q||b.formula===q)-Number(a.name===q||a.formula===q):other?Number(b.formula===d.formula)-Number(a.formula===d.formula):0).map(x=>`<button data-act="${other?'other':'model'}:${x.id}" class="libitem ${x===d?'chosen':''}">${thumb(x)}<strong>${x.name}</strong><small>${formula(x)}</small></button>`).join('')||'<p>没有匹配的模型。</p>'
   dialogObserver?.disconnect();dialogObserver=observeThumbs($('.modelList .modalBody'))
  }
  on({libraryTab:t=>{group=t;update()}});update();$('#modelSearch').oninput=update
 }
 on({markOn,syncPair,angleLook,lib:()=>library(),compareLib:()=>library(true),other:id=>go('lab','mol',d.id,id),domain:k=>go('lab',k),model:id=>{if(second&&id!==second.id)go('lab',type,id,second.id);else go('lab',type,id)},shift:n=>$('.thumbScroll').scrollBy({left:Number(n)*$('.thumbScroll').clientWidth*.78,behavior:'smooth'}),clearPick,
 style:k=>{opts.style=k;if(k==='space')opts.pairs=false;mount(true);$('#mode').innerHTML=lensButton()+mode();details()},
 cut:k=>{opts.cut=k==='cut';mount(true);$('#mode').innerHTML=lensButton()+mode()},repeat:k=>{opts.repeat=Number(k);mount();$('#mode').innerHTML=lensButton()+mode()},kind:k=>{opts.kind=k;mount(true);details()},
 rotateStep:(i,key)=>{
  opts.spin=false;views.forEach(v=>v.spin(false))
  views[+i]?.nudge(key);$('#tools').innerHTML=tools()
 },
 mv:key=>{
 if(key==='projection'){
  opts.perspective=!opts.perspective
  views.forEach(v=>v.projection(opts.perspective));$('#mode').innerHTML=lensButton()+mode()
  return
 }
 if(key==='fine'||key==='reset'||key==='measure'){
  adjust=key==='fine'&&!adjust;$('.stage').classList.toggle('adjusting',adjust);$$('.anglePad').forEach(x=>x.hidden=!adjust)
  if(adjust){opts.spin=false;if(measure){measure=false;clearPick()};views.forEach(v=>v.spin(false))}
 }
 if(key==='focus'){focus=!focus;document.body.classList.toggle('focusMode',focus);$('.focusBtn').innerHTML=ic(focus?'Shrink':'Expand');return}
 if(key==='compare')return second?go('lab','mol',d.id):library(true)
 if(key==='reset'){
  const rebuild=opts.style!=='ball'||opts.cut||opts.repeat!==1||!opts.links||opts.kind!=='all'||opts.pairs
  measure=false;highlight=['','']
  Object.assign(opts,{perspective:!cloud,style:'ball',labels:false,spin:false,axis:true,pairs:false,links:true,repeat:1,cut:false,kind:'all'})
  if(rebuild){mount();details()}
  views.forEach(v=>{v.axis(true);v.labels(false)})
  views.forEach(v=>v.projection(opts.perspective));$('#mode').innerHTML=lensButton()+mode()
  for(let v of views){v.reset();v.highlight([])}highlight=['',''];$$('.structureMarkers .chosen').forEach(b=>b.classList.remove('chosen'));clearPick();opts.spin=false;views.forEach(v=>v.spin(false))}
 if(key==='plus'||key==='minus')return views.forEach(v=>v.zoom(key==='plus'?1.18:1/1.18))
 if(['spin','labels','axis'].includes(key)){opts[key]=!opts[key];views.forEach(v=>v[key](opts[key]))}
 if(['links','pairs','cut'].includes(key)){opts[key]=!opts[key];if(opts.pairs&&opts.style==='space'){opts.style='ball';$('#mode').innerHTML=lensButton()+mode()}mount(key!=='pairs');details()}
 if(key==='measure'){measure=!measure;opts.spin=false;views.forEach(v=>v.spin(false));clearPick()}
 $('#tools').innerHTML=tools()
 },
 choose3d:mode=>{
  const saved=setRendererMode(mode)
  mount(true,true);close()
  const state=$$('#app .viewport').every(el=>el.dataset.engine==='WebGL')?'WebGL 2 三维网格':mode==='gpu'?'WebGL 2 不可用，已切换为软件三维渲染':'软件三维渲染'
  toast(state+(saved?'':' · 本次打开有效'))
 },
 sources:()=>modal('三维设置与模型来源',`<div class="prose">
 <div class="row between wrap gap">
  <b>渲染方式</b>${seg([['auto','自动'],['gpu','优先 WebGL 2'],['software','软件三维']],rendererMode(),'choose3d')}
 </div>
 <p class="caption">自动模式优先使用硬件加速。无加速或识别到软件模拟时，改用三维光线求交。如果转动卡顿，可手动切换。两种方式都实时绘制三维结构，保留姿态和测量结果。</p>
 <p class="caption">当前使用　${$('#scene0').dataset.engine==='WebGL'?'WebGL 2 · 三维网格':cloud?'软件渲染 · 三维点云':'软件渲染 · 三维光线求交'}</p>
 ${typeof downloads==='function'?downloads(type,[d,second].filter(Boolean)):''}
 ${cloud?'<p>用氢原子定态波函数的径向分布 r²|R|² 与角分布 |Y|² 采样，截断极远的尾部。a₀ 表示玻尔半径。半剖面保留 x ≤ 0 的部分。点云不代表电子的运动轨迹。3d 图形为课外拓展。</p>':d.fragment?'<p>这是晶体结构截取的局部，可测量原子间距和夹角。单击两点测距，选择三点时以第二点为顶点。标尺为 1 Å = 100 pm，球半径仅作示意。'+d.linkMeaning+'。</p>':ice?'<p>实线为分子内的共价键。青色虚线为氢键，点击「氢键」可单独隐藏虚线。两种视图都保留完整的水分子。点击原子可识别它所属的分子。</p>':d.id==='blackP'?'<p>切换单层、双层或三层视图。层数按皱褶层计算。边界处的磷原子只显示片段内的邻居。</p>':graphite?'<p>显示 AB 堆叠的两层或三层局部片段，边缘处的连接未画全。可沿层面观察相邻层的错位。</p>':solid?'<p>按教材结构类型或所列晶体学数据建立晶格或局部片段。球半径只作示意。离子晶体中的连线只表示近邻关系，不能把相邻离子看作独立分子。剖切保留一半空间和截面，均摊始终按完整常规晶胞计算。扩展时共用的位置只绘制一次。</p>':'<p>NIST CCCBDB 模型通常采用实验数据页的 Cartesians 坐标，按内坐标重建的模型另有标注。部分几何参数是拟合或假定值，测量值按所列坐标计算，可能与同页内坐标表有小差异。计算构象来自 PubChem 3D、RDKit 的 ETKDGv3 与 MMFF94 优化，或 PySCF 气相计算。每个模型只显示一种构象，教学用颜色与连杆均为示意。双键与三键用固定的平行杆表示，沿某些方向观察会重叠，请转动模型查看。数值可能因实验方法、物态或取整与教材略有差异。模型中 1 Å = 100 pm。</p><p>球棍和棍状模型突出成键关系。比例模型以常用范德华半径近似原子占据空间，模型自动适配画面，对比时独立缩放。测量模式中的 # 是模型内的原子序号，与有机物命名的位次无关。测量值来自原子核坐标，非成键原子间距不等于键长。孤电子对仅示意空间朝向。苯环内圆表示离域。稠合芳环和芳香杂环采用一种凯库勒式，实际存在电子离域。点亮结构会淡化其他原子，遇到遮挡可旋转观察。</p>'}
 ${[d,second].filter(Boolean).map(x=>`<h3>${x.name}</h3><p>${x.info}</p>${methodNote(x)}${x.id==='C60'?'<p>按 Hedberg 等报道的两种热平均键长 145.8 pm 和 140.1 pm 构建二十面体对称模型。理想静态几何直径为 712.4 pm，文献报告的热平均直径为 711.3 pm。杆表示连接。</p>':''} ${x.reflection?'<p>采用同一构象的镜像。<a href="'+x.reflection.url+'" rel="noopener" target="_blank">原构象 · '+x.reflection.from+' ↗</a>　<a href="'+x.url+'" rel="noopener" target="_blank">构型核对 · '+x.reflection.identity+' ↗</a></p>':x.url?'<p><a href="'+x.url+'" rel="noopener" target="_blank">'+x.source+' ↗</a></p>':''}${x.ref?ref(...x.ref):''}`).join('')}
 ${mirrored?'<p>镜像联动只改变观察方向。为了比较同一构象，R 体坐标由 S 体整体镜像生成，并从坐标重新核对构型。</p>':''}
 ${cloud?'':'<p>透视投影近大远小，正交投影便于比较平行关系。投影不会改变三维坐标。画面上的角度和距离受观察方向影响。'+(solid&&siteCount<3?'按晶胞位置筛选或剖切后，可选择的粒子不足三个。点「全部」恢复各位置的粒子，必要时再关闭剖切。':pairOnly?'双原子分子有两个原子核，选择两点可读出核间距。':'选完三点，点「正视」看三点所在平面，点「侧视」沿第一点与第三点的连线看。三点共线时可「横看」或「沿轴」观察。这两种观察都用正交投影，点「转回」可恢复选完三点时的视角、缩放和投影。')+(mixed?'双原子分子只能测距。':'')+(solid?'用测量工具选择两个粒子，读取三维中心间距。若还有第三个粒子，可以第二个为顶点测角。按当前结构的单位换算，1 Å = 100 pm。两点间的距离本身不能证明成键。':'请用测量工具读取分子数据。')+'</p>'}
 </div>`)
 })
 function keystroke(e){if(e.key==='Escape'&&focus&&!$('#modal').open){focus=false;document.body.classList.remove('focusMode');$('.focusBtn').innerHTML=ic('Expand')}}
 window.addEventListener('keydown',keystroke)
 shell()
 const readout=$('.readoutLine'),panel=readout.parentElement
 const observer=new ResizeObserver(()=>{
  const h=readout.offsetHeight
  panel.style.setProperty('--reading-height',h+'px')
 })
 observer.observe(readout)
 return ()=>{observer.disconnect();stripObserver?.disconnect();dialogObserver?.disconnect();views.forEach(v=>v.destroy());window.removeEventListener('keydown',keystroke)}
}
