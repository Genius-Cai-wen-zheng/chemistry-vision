// Textbook history panels use the same inputs as the interactive lesson player
// and the two still-image exporters. Only the current exhibit owns its events.
import './extra45.css'
import './extraHistory.css'
import {esc,ic} from './core'

export const extras=[]
const ink='#18364d',muted='#486478',edge='#c8dbe4',pale='#f1f6f8',white='#fff'
const jade='#086f63',mint='#def4eb',blue='#215e97',ice='#e8f2fb',plum='#704796',lilac='#f1ecfa',amber='#984719',sand='#fff0dd'
const colors=[jade,blue,plum,amber],fills=[mint,ice,lilac,sand]
const each=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('')
const txt=(x,y,s,c=ink,sz=22,wt=580,a='middle')=>`<text x="${x}" y="${y}" dy=".34em" text-anchor="${a}" fill="${c}" font-size="${sz}" font-weight="${wt}">${esc(s)}</text>`
const lines=(x,y,rows,c=ink,sz=22,gap=32,wt=550,a='middle')=>rows.map((s,i)=>txt(x,y+i*gap,s,c,sz,wt,a)).join('')
const rect=(x,y,w,h,f=pale,r=12,s='none',sw=2)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${f}" stroke="${s}" stroke-width="${sw}"/>`
const circle=(x,y,r,f,s='none',sw=2)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${f}" stroke="${s}" stroke-width="${sw}"/>`
const path=(d,s=ink,w=3,f='none',dash='')=>`<path d="${d}" fill="${f}" stroke="${s}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"${dash?` stroke-dasharray="${dash}"`:''}/>`
const line=(x,y,u,v,c=muted,w=3,dash='')=>path(`M${x} ${y} L${u} ${v}`,c,w,'none',dash)
const arrow=(x,y,u,v,c=jade,w=3)=>{
 const a=Math.atan2(v-y,u-x),p=Math.cos(a),q=Math.sin(a),X=u-11*p,Y=v-11*q
 return line(x,y,X,Y,c,w)+path(`M${X-6*q} ${Y+6*p} L${u} ${v} L${X+6*q} ${Y-6*p} Z`,c,2,c)
}
const pill=(x,y,w,label,k=0,sz=21,h=44)=>rect(x-w/2,y-h/2,w,h,fills[k],h/2)+txt(x,y,label,colors[k],sz,650)
const disc=(x,y,r,label,color=jade,sz=21)=>circle(x,y,r,color)+txt(x,y,label,white,sz,670)
const pick=(v,name,body,on)=>`<g role="button" tabindex="0" aria-label="${esc(name)}" aria-pressed="${!!on}" data-choose="${v}">${body}</g>`
// A strip of large targets is usable directly on the board as well as with
// the native buttons. Steps are categorical, never scaled as a time axis.
const strip=(labels,cur,y=280,h=64,sz=21,targets=[])=>{
 const w=780/labels.length
 return each(labels.length,i=>{
  const x=(i+.5)*w,on=i===cur
  return pick(targets[i]??i,labels[i],rect(x-w/2+5,y-h/2,w-10,h,on?jade:pale,11,on?jade:edge,1.5)+txt(x,y,labels[i],on?white:ink,sz,on?680:570),on)
 })
}
const frame=(title,source,art,stats,caption,question,guide,page)=>({title,source,art,stats,caption,question,guide,page})
const group=(name,items,cols=2)=>({name,items,cols})
function mount(root,spec,onPage){
 const {name,groups,scene,order,ref:[book,page]}=spec
 const count=order.length
 root.classList.add('xh-host')
 root.innerHTML=`<div class="x45 xh">
  <div class="x45-body">
   <section class="x45-main">
    <div class="x45-heading"><h2></h2>
     <button class="xh-source" type="button">${ic('BookOpen')}<span></span></button>
    </div>
    <div class="x45-figure"></div>
    <div class="x45-stat" aria-live="polite"></div>
    <div class="x45-caption">${ic('Info')}<div></div></div>
   </section>
   <aside class="x45-side">
    <div class="xh-nav">
     <button type="button" data-step="-1" aria-label="上一步">${ic('ChevronLeft')}<span>上一步</span></button>
     <span></span>
     <button type="button" data-step="1" aria-label="下一步"><span>下一步</span>${ic('ChevronRight')}</button>
    </div>
    <div class="x45-controls">${groups.map(({name,items,cols},g)=>`<div>
     <label>${esc(name)}</label><div class="x45-row${cols===4?' xh-many':''}" style="--xcols:${cols}" role="group" aria-label="${esc(name)}">${items.map((item,i)=>`<button type="button" data-group="${g}" data-option="${i}" aria-pressed="false">${esc(item)}</button>`).join('')}</div>
    </div>`).join('')}</div>
    <div class="x45-q">
     <strong>${ic('Lightbulb')}观察与讨论</strong>
     <p class="xh-question"></p><p class="x45-note" hidden></p>
    </div>
    <div class="x45-bottom">
     <button type="button" class="primary" data-reveal aria-expanded="false">${ic('Eye')}<span>查看点拨</span></button>
     <button type="button" data-reset aria-label="复位">${ic('RotateCcw')}<span>复位</span></button>
    </div>
   </aside>
  </div>
 </div>`
 const box=root.firstElementChild,$=s=>box.querySelector(s)
 const reveal=$('[data-reveal]'),note=$('.x45-note'),figure=$('.x45-figure')
 let current=0
 function explain(show){
  note.hidden=!show
  reveal.setAttribute('aria-expanded',String(show))
  reveal.className=show?'chosen':'primary'
  reveal.innerHTML=ic(show?'EyeOff':'Eye')+'<span>'+(show?'收起点拨':'查看点拨')+'</span>'
 }
 function draw(){
  const state=order[current]
  const f=scene(...state)
  const old=figure.contains(document.activeElement)?document.activeElement.dataset.choose:null
  $('.x45-heading h2').textContent=f.title
  onPage?.(f.page||page)
  $('.xh-source').dataset.act='page:'+book+':'+(f.page||page)
  $('.xh-source span').textContent='第 '+(f.page||page)+' 页 · '+f.source
  figure.innerHTML=`<svg viewBox="0 0 780 320" role="group" aria-label="${esc(name+' · '+f.title)}">${f.art}</svg>`
  if(old!=null)figure.querySelector(`[data-choose="${old}"]`)?.focus({preventScroll:true})
  $('.x45-stat').innerHTML=f.stats.map(([k,v])=>`<div><b>${esc(v)}</b><span>${esc(k)}</span></div>`).join('')
  $('.x45-caption div').textContent=f.caption
  $('.xh-nav>span').textContent=(current+1)+' / '+count
  $('[data-step="-1"]').disabled=current===0
  $('[data-step="1"]').disabled=current===count-1
  for(const b of box.querySelectorAll('[data-option]'))b.setAttribute('aria-pressed',String(+b.dataset.option===state[+b.dataset.group]))
  $('.xh-question').textContent=f.question
  note.textContent=f.guide
 }
 function activate(e){
  const el=e.target.closest('[data-step],[data-choose],[data-option],[data-reset],[data-reveal]')
  if(!el||el.disabled)return
  const {step,choose,group:g,option}=el.dataset
  if(el===reveal){explain(note.hidden);return}
  if(el.hasAttribute('data-reset')){current=0;explain(false)}
  else if(step!==undefined)current=Math.min(count-1,Math.max(0,current+Number(step)))
  else{
   const next=[...order[current]]
   if(choose!==undefined)choose.split(',').forEach((v,i)=>{if(v!=='')next[i]=Number(v)})
   else next[Number(g)]=Number(option)
   current=order.findIndex(v=>v.every((k,i)=>next[i]===k))
  }
  draw()
 }
 box.addEventListener('click',activate)
 box.addEventListener('keydown',e=>{
  if(e.target.matches('g[data-choose]')&&['Enter',' '].includes(e.key)){
   e.preventDefault()
   activate(e)
  }
 })
 draw()
 return ()=>{root.classList.remove('xh-host');box.remove()}
}
function history({slug,lesson,page,name,keywords,tip,groups,scene,also=[],reverse=false},target=extras){
 const b=Number(lesson[0])-1
 const order=[]
 // The order must also match tools/step_paths.txt (a, ab, or ba).
 if(groups.length===1)groups[0].items.forEach((_,i)=>order.push([i]))
 else groups[+reverse].items.forEach((_,i)=>groups[1-Number(reverse)].items.forEach((_,j)=>order.push(reverse?[j,i]:[i,j])))
 const ref=[b,page]
 target.push({
  id:'x'+lesson[0]+'-'+slug,lesson,name,ref,refs:also.map(p=>[b,p]),keywords:keywords.split(' '),tip,
  describe(){const {question,guide}=scene(...order[0]);return {question,guide}},
  render(root,onPage){return mount(root,{name,groups,scene,order,ref},onPage)}
 })
}

// B4 pp. 52, 21, 26, 43 and 49. Examples illustrate distinct uses of
// Pauling's concepts. The methane drawing is an orthographic projection of
// a regular tetrahedron, not the contour of a numerical wavefunction.
function methane(cx,cy,s){
 const a=.32,b=.20
 const pts=[[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]].map(([x,y,z])=>{
  const X=x*Math.cos(a)+z*Math.sin(a),Z=z*Math.cos(a)-x*Math.sin(a)
  return [cx+s*X,cy+s*(y*Math.cos(b)+Z*Math.sin(b))]
 })
 return each(4,i=>each(i,j=>line(...pts[i],...pts[j],'#a5c5d6',2,'6 6')))+
  each(4,i=>line(cx,cy,...pts[i],blue,4))+each(4,i=>disc(...pts[i],18,'H',blue,20))+disc(cx,cy,23,'C',ink,23)
}
const paulingChoices=['研究脉络','共价半径','电负性','轨道杂化']
history({
 slug:'pauling',name:'鲍林与物质结构研究',lesson:'422',page:52,also:[21,26,43,49],
 keywords:'鲍林 化学键 共价半径 电负性标度 金属半径 杂化轨道 共振 量子力学 甲烷 sp³ 价键理论 氯化氢 蛋白质结构',
 tip:'从鲍林的研究脉络切换到三个例子，分别读出核间距、共用电子的偏向和甲烷的成键方向。',
 groups:[group('研究概念',paulingChoices)],
 scene(i){
  let g=each(4,j=>{
   const y=43+78*j,on=i===j
   return pick(j,paulingChoices[j],rect(5,y-33,184,66,on?jade:pale,12,on?jade:edge,1.5)+
    circle(31,y,9,on?white:colors[j])+txt(109,y,paulingChoices[j],on?white:ink,23,650),on)
  })+rect(208,5,567,310,pale,16)
  if(i===0){
   g+=txt(491,39,'化学键的本质与应用',jade,26,680)
   const routes=[['量子力学','分子结构'],['价键理论','金属与金属间化合物'],['生物化学','蛋白质结构']]
   g+=each(3,j=>{
    const y=99+j*77
    return rect(227,y-30,174,60,white,11)+txt(314,y,routes[j][0],ink,23)+arrow(416,y,470,y,colors[j])+
     rect(485,y-30,271,60,fills[j],11)+txt(620,y,routes[j][1],colors[j],22,630)
   })
   return frame('鲍林怎样研究物质结构','资料在线',g,
    [['研究核心','化学键'],['理论工具','量子力学'],['生物化学实例','蛋白质结构']],
    '鲍林把量子力学用于分子结构研究，还提出共价半径、金属半径、电负性标度、轨道杂化、共振等概念。',
    '比较三个例子。哪些概念能描述距离、电子的偏向和成键方向？',
    '共价半径可以由核间距估算。电负性比较成键原子吸引电子的能力。杂化轨道理论可用来解释甲烷的空间结构。')
  }
  if(i===1){
   g+=txt(491,36,'同种原子形成共价单键',ink,24,650)+
    circle(416,174,76,ice,blue)+circle(568,174,76,ice,blue)+
    each(2,j=>{
     const x=416+j*152
     return line(x,80,x,173,muted,2,'5 5')+circle(x,174,6,ink)+txt(x,214,'Cl',blue,23)
    })+line(416,81,568,81,muted,2)+rect(475,64,34,32,pale,4)+txt(492,79,'d',ink,22)+
    line(424,174,490,174,jade,4)+line(494,174,560,174,jade,4)+
    txt(454,152,'r',jade,24,660)+txt(530,152,'r',jade,24,660)+txt(492,282,'Cl—Cl 的核间距  d = 2r',blue,22,650)
   return frame('从核间距估算共价半径','追根寻源',g,
    [['成键原子','Cl 和 Cl'],['两核之间','键长 d'],['共价半径','r = d / 2']],
    '以 Cl₂ 为例，两点表示原子核。圆周只是划分半径的示意线，原子没有清晰的球面边界。',
    '能把 H—Cl 键长的一半也当作氯的共价半径吗？',
    'Cl—Cl 两端的原子相同，核间距可平分。H—Cl 两端原子不同，不能直接平分。两种键的示意见第 43 页。',21)
  }
  if(i===2){
   g+=txt(491,40,'1932 年，鲍林引入电负性概念',ink,23,650)
   g+=each(2,j=>{
    const y=108+66*j,v=[2.1,3.0][j]
    return txt(273,y,['H','Cl'][j],ink,25,650)+rect(318,y-15,320,30,white,6)+
     rect(318,y-15,v*80,30,colors[j],6)+txt(685,y,v.toFixed(1),colors[j],25,680)
   })
   g+=pill(491,252,463,'H δ⁺ — Cl δ⁻　共用电子偏向 Cl',1,22,61)
   return frame('成键时谁更能吸引电子','图 1-3-5',g,
    [['鲍林标度','H 为 2.1'],['鲍林标度','Cl 为 3.0'],['两者相差','0.9']],
    '数值沿用本册图 1-3-5。第 43 页图 2-1-8 中，H 与 Cl 分别带部分正电荷和部分负电荷。',
    'H—Cl 中的 δ⁺ 和 δ⁻ 能直接读成两个离子的电荷吗？',
    '共用电子偏向吸引电子能力较强的 Cl，形成极性共价键。δ⁺ 和 δ⁻ 表示部分电荷，电负性差值也不等于转移的电子数。',26)
  }
  g+=txt(366,42,'碳原子的轨道',ink,23,650)+
   each(4,j=>rect(233+j*67,78,58,50,j?ice:lilac,10)+txt(262+j*67,103,j?'2p':'2s',j?blue:plum,22,640))+
   arrow(365,141,365,179)+txt(416,160,'杂化',jade,20)+
   each(4,j=>rect(233+j*67,193,58,50,mint,10)+txt(262+j*67,218,'sp³',jade,21,650))+
   txt(366,277,'4 个等能轨道',jade,22,650)+line(514,35,514,284,edge,2)+
   methane(640,150,63)+txt(640,278,'正四面体投影',blue,21,630)
  return frame('甲烷的四个键为何等同','图 2-2-2、2-2-3',g,
   [['参与杂化','1 个 2s、3 个 2p'],['杂化轨道','4 个 sp³'],['H—C—H 键角','109°28′']],
   '方框只计轨道数。实线表示 C—H 键，虚线勾勒正四面体的棱。平面投影中的夹角与实际键角不同。',
   '杂化轨道理论能解释甲烷的构型，怎样定性预测未知分子的构型？',
   '四个等能 sp³ 杂化轨道分别与氢的 1s 轨道重叠。第 52 页还介绍了价电子对互斥理论，可用来定性预测分子的空间结构。',49)
 }
})

// B4 p. 65. The columns are aspects for comparison, not matched dates.
// The date of the rare-earth extraction ratio finding is left unspecified.
const chemistryPeople=['唐敖庆','徐光宪']
const chemistryAspects=['研究基础','研究推进','成果与荣誉']
const chemistryRows=[
 [
  ['配位场理论','20 世纪 60 年代起','系统研究配位场理论','理论化学',
   '唐敖庆是我国现代理论化学的开拓者和奠基人。教材从配位场理论谈起，随后介绍他对分子氮配位作用的研究。',
   '配位场理论和分子氮配位研究分别出现在教材的哪个时期？',
   '唐敖庆从 20 世纪 60 年代起系统研究配位场理论。到 70 年代，他又研究了分子氮配位作用中的化学键。'],
  ['分子氮配位','20 世纪 70 年代','用配合化学模拟生物固氮作用','化学键理论',
   '唐敖庆研究了分子氮配位作用中的化学键。他关注配位怎样影响化学键，教材没有在这里给出具体反应机理。',
   '“模拟生物固氮作用”一项中，教材具体提到哪种分子的配位？',
   '研究对象是分子氮 N₂ 的配位作用。这里介绍的是化学键理论研究，不能据此推断已完整揭示生物固氮的全部过程。'],
  ['配位场理论方法','1982 年','获国家自然科学奖一等奖','理论方法',
   '教材把“配位场理论方法”与 1982 年的获奖记录相联系。研究开始的年代和获得奖励的年份要分别阅读。',
   '1982 年获奖的成果对应哪条研究线索？',
   '“配位场理论方法”对应唐敖庆从 20 世纪 60 年代起系统开展的配位场理论研究。1982 年是该成果获奖的年份。']
 ],
 [
  ['稀土化学键','长期研究','从配位化学和物质结构理解稀土萃取','稀土化学',
   '徐光宪的研究涉及化学键理论、配位化学、萃取化学和稀土科学等领域。教材没有为每一项发现都标出具体年份。',
   '哪些基础研究帮助徐光宪认识稀土萃取体系的规律？',
   '对稀土化学键、配位化学和物质结构的认识，使他发现稀土溶剂萃取体系的“恒定混合萃取比”规律。'],
  ['串级萃取','20 世纪 70 年代','建立具有普适性的串级萃取理论','萃取分离',
   '徐光宪发现稀土溶剂萃取体系具有“恒定混合萃取比”的规律。串级萃取理论提高了利用配合物分离稀土元素的效率。',
   '徐光宪和唐敖庆在 20 世纪 70 年代分别研究了什么？',
   '徐光宪建立串级萃取理论，服务于稀土分离。唐敖庆用配合化学模拟生物固氮作用，研究分子氮的配位。'],
  ['最高科技奖','2008 年度','获国家最高科学技术奖','稀土分离',
   '徐光宪的研究提高了利用配合物萃取分离稀土元素的效率，为我国稀土工业的发展作出了贡献。',
   '为什么要把建立理论的年代和获奖年度分开标注？',
   '串级萃取理论建立于 20 世纪 70 年代。2008 年度是徐光宪获国家最高科学技术奖的年度，两者所指不同。']
 ]
]
history({
 slug:'coordinationhistory',name:'唐敖庆与徐光宪的配位化学研究',lesson:'423',page:65,
 keywords:'唐敖庆 徐光宪 配位化学 配位场理论 配合物 分子氮 生物固氮 稀土分离 恒定混合萃取比 串级萃取',
 tip:'在两位科学家的同一列之间来回切换，比较研究基础、20 世纪 70 年代的研究内容和后来的获奖记录。',
 groups:[group('比较角度',chemistryAspects,3),group('研究者',chemistryPeople)],
 scene(a,b){
  const [focus,date,detail,field,caption,question,guide]=chemistryRows[b][a]
  const widths=[143,346,549]
  let g=txt(70,27,'研究者',muted,20,620)+each(3,j=>txt(widths[j]+109,27,chemistryAspects[j],j===a?colors[b]:muted,21,640))
  g+=each(2,r=>{
   const y=91+84*r,c=colors[r],on=b===r
   return pick(','+r,chemistryPeople[r],rect(5,y-35,129,70,on?fills[r]:pale,11)+txt(69,y,chemistryPeople[r],on?c:ink,24,680),on)+
    each(3,j=>{
     const v=chemistryRows[r][j][0],active=on&&a===j
     return pick([j,r],chemistryPeople[r]+' · '+v,
      rect(widths[j],y-35,j===2?226:194,70,active?c:a===j?fills[r]:pale,10)+
      txt(widths[j]+(j===2?113:97),y,v,active?white:ink,22,active?670:560),active)
    })
  })
  g+=rect(5,230,770,84,fills[b],12)+line(230,246,230,298,colors[b],2)+
   txt(117,271,date,colors[b],21,670)+txt(502,271,detail,ink,23,650)
  return frame('同一领域中的两条研究线索','图 2-3-6、2-3-7',g,
   [['研究者',chemistryPeople[b]],['研究方向',field],['教材图号',b?'图 2-3-7':'图 2-3-6']],caption,question,guide)
 }
})

// B4 p. 73. Keep molecule positions fixed. No temperature, attraction
// magnitude, collision behaviour or pressure is inferred from these symbols.
const gasNotes=[
 ['理想气体忽略分子自身的体积和分子间相互作用。理想气体方程的描述有时与实验事实出现偏差。',
  '教材从哪两项理想化假设入手，解释模型与实验的偏差？',
  '范德华考虑了分子本身具有体积、分子间存在引力这两点。可以先分别改变一项假设，再看两项都计入时的模型。'],
 ['这里只改变分子体积这一项。图中圆的大小用于区分假设，不能据此计算容器里分子实际占据的体积。',
  '只给分子加上有限大小，能同时表现分子间引力吗？',
  '考虑体积意味着分子自身占有空间。分子间有无引力是另一项假设，需要另行考虑。'],
 ['箭头只标示一对分子相互吸引的方向，忽略分子体积是为单独讨论引力保留的假设。',
  '两个相对的箭头表示分子的运动方向吗？',
  '箭头表示这一对分子之间的引力方向。分子还在运动，图中没有表示速度，也没有计算一个分子受到的合力。'],
 ['范德华把分子的体积与分子间引力纳入气体模型，得到更符合实际气体行为的气态方程。',
  '为什么教材把分子间作用力的命名与范德华的气态方程联系起来？',
  '教材指出，范德华把分子间作用力的概念引入气态方程。修正后的模型能更好地描述实际气体，适用性仍须由实验检验。']
]
function gasPanel(offset,volume,attraction,label,c){
 let g=rect(offset+4,5,377,222,pale,16)+txt(offset+193,35,label,c,23,660)+
  rect(offset+21,61,343,150,white,10,'#9db9c8',2)
 const pts=[[58,99],[204,85],[326,99],[118,137],[261,137],[65,180],[178,181],[313,176]]
 if(attraction){
  g+=line(offset+118,137,offset+261,137,'#edc198',2,'5 5')+
   arrow(offset+118,137,offset+170,137,amber,4)+arrow(offset+261,137,offset+209,137,amber,4)
 }
 g+=pts.map(([x,y],j)=>{
  const col=attraction&&(j===3||j===4)?amber:c
  return (volume?circle(offset+x,y,16,white,col,3):'')+circle(offset+x,y,5,col)
 }).join('')
 return g
}
history({
 slug:'vanderwaals',name:'范德华怎样修正理想气体模型',lesson:'424',page:73,
 keywords:'范德华力 理想气体 实际气体 分子间引力 真实气体 气态方程 分子体积 分子间作用力 范德华方程',
 tip:'保持同样的分子位置，分别计入分子体积和分子间引力，再把两项修正与左边的理想气体模型对照。',
 groups:[group('分子自身体积',['忽略体积','计入体积']),group('分子间引力',['忽略引力','计入引力'])],reverse:true,
 scene(v,a){
  const i=v+2*a
  const g=gasPanel(0,0,0,'理想气体模型',blue)+gasPanel(395,v,a,['相同的假设','仅考虑体积','仅考虑引力','范德华的两项修正'][i],jade)+
   each(2,j=>{
    const on=[v,a][j],x=5+395*j,label=(on?'计入':'忽略')+(j?'分子间引力':'分子体积')
    return pick(j?','+(1-a):1-v,label,rect(x,244,375,70,on?fills[j?3:0]:pale,11)+
     (j?on?arrow(x+25,279,x+57,279,amber)+arrow(x+99,279,x+67,279,amber):circle(x+32,279,5,muted)+circle(x+92,279,5,muted):
       (on?circle(x+59,279,18,white,jade,3):'')+circle(x+59,279,5,on?jade:muted))+
     txt(x+228,279,label,on?(j?amber:jade):muted,22,640),on)
   })
  return frame('实验偏差促使人们修改假设','拓展视野',g,
   [['右图所用假设',i===0?'理想化':i===3?'两项修正':'单项对照'],['分子体积',v?'计入':'忽略'],['分子间引力',a?'计入':'忽略']],
   gasNotes[i][0]+' 位置固定，图示不按实际比例。',gasNotes[i][1],gasNotes[i][2])
 }
})

// B4 pp. 108–109. Connectivity and side profiles are intentionally separate.
// In each zigzag row adjacent vertices are joined. Half of each row also
// joins the next row, and the other half joins the previous one.
function honeycomb(p,near){
 const atom=(i,j)=>[39+41*i,88+62*j+24*((i+j)%2)]
 const tint=j=>p?(j%2?plum:jade):blue
 let rods='',dots=''
 const center=(i,j)=>i===4&&j===2
 for(let j=0;j<3;j++)for(let i=0;i<9;i++){
  const xy=atom(i,j)
  const link=(u,v)=>{
   const mark=near&&(center(i,j)||center(u,v))
   rods+=line(...xy,...atom(u,v),mark?amber:'#87a8ba',mark?7:3.5)
  }
  if(i<8)link(i+1,j)
  if(j<2&&(i+j)%2)link(i,j+1)
  const selected=near&&(j===2&&(i===3||i===5)||j===1&&i===4)
  dots+=selected?circle(...xy,13,sand,amber,3)+circle(...xy,6,tint(j)):center(i,j)&&near?disc(...xy,17,p?'P':'C',ink,18):circle(...xy,8,tint(j))
 }
 return rods+dots
}
function layerProfile(p,n,between){
 const from=461,to=736
 let g=''
 for(let j=0;j<n;j++){
  const y=173+(j-(n-1)/2)*68
  if(!p)g+=line(from,y,to,y,blue,7)
  else{
   // Two levels within one layer. Sloped lines are folds of the profile.
   const yy=t=>y+(t%2?15:-15)
   for(let k=0;k<7;k++){
    const x=from+42*k
    g+=line(x,yy(k),x+23,yy(k),k%2?plum:jade,7)
    if(k<6)g+=line(x+23,yy(k),x+42,yy(k+1),'#618999',5)
   }
  }
 }
 if(between){
  const y=173-(p?15:0)
  g+=line(746,y-68,764,y-68,amber,2)+line(746,y,764,y,amber,2)+line(755,y-68,755,y,amber,2)
 }
 return g
}
const layers=[
 [
  ['层内每个磷原子都与另外三个磷原子相连。绿、紫表示同一层的两种高度，右图的起伏表示褶皱。','同一层中颜色不同的磷原子，是否属于两层黑磷？','两种颜色区分同一张褶皱网中的高、低位置。邻接关系图为了便于数数把网展开，形状要对照右侧轮廓和教材图 3-2-17。'],
  ['每个碳原子与同层的三个碳原子以共价键结合。本册给出层内 C—C 键长 0.142 nm，键角 120°。','每个原子都有三个近邻，能据此断定两种单层都平坦吗？','邻接关系只给出谁与谁相连。石墨层内为平面六边形网，正交黑磷的单层呈褶皱状。']
 ],
 [
  ['图 3-2-17 标示相邻层对应位置的间距为 0.5 nm。括号跨过两层的对应位置，层与层之间由范德华力结合。','怎样利用侧视图分清单层内部的褶皱与相邻两层的间距？','先沿一条连续的轮廓找出同层的高低位置，再比较相邻两条轮廓的对应位置。不能把图示间距读成 P—P 键长。'],
  ['石墨沿层面方向导电性强。层与层之间由范德华力结合，图 3-2-16 标示层间距为 0.335 nm。','石墨中 0.142 nm 和 0.335 nm 分别描述哪两种距离？','0.142 nm 是层内相邻碳原子之间的共价键键长。0.335 nm 是相邻两个网状平面之间的距离。']
 ],
 [
  ['单层黑磷又称磷烯。第 108 页还记载了 1914 年合成黑磷和 2014 年利用黑磷开展的场效应晶体管应用尝试。','从层状黑磷取出一层，哪些结构特征仍要保留？','一层内每个磷原子仍与另外三个磷原子相连，保留褶皱蜂巢型结构。教材列举了磷烯在气体传感器、太阳能电池等方面的应用前景。'],
  ['取石墨中的一个碳原子层来比较。石墨烯呈平面六边形网状结构，磷烯在层内存在起伏。','石墨烯和磷烯都称为二维材料，是否要求层内每个原子都共面？','磷烯就是有褶皱的二维单层。二维在这里描述材料沿两个方向延展，不能据此把所有原子都画在同一平面内。']
 ]
]
history({
 slug:'phosphorene',name:'正交黑磷、磷烯与石墨',lesson:'432',page:109,also:[108,115],
 keywords:'黑磷 磷烯 石墨 石墨烯 层状结构 褶皱蜂巢 范德华力 正交晶型 半导体 层间距',
 tip:'先在展开图上数出中心原子的三个近邻，再对照侧视轮廓。切换到单层，区分磷烯的褶皱和石墨烯的平面网。',
 groups:[group('观察重点',['层内近邻','层间作用','单层结构'],3),group('对照材料',['正交黑磷','石墨'])],
 scene(a,b){
  const p=b===0,n=a===2?1:3
  const [caption,question,guide]=layers[a][b]
  const g=pick(0,'层内近邻',rect(4,4,398,312,pale,15)+
   txt(203,35,'一层内的连接关系',ink,23,650)+honeycomb(p,a===0)+
   txt(203,283,a===0?'橙圈标出三个近邻':p?'绿、紫表示同层不同高度':'同层碳原子共面',muted,20,580),a===0)+
   pick(a===1?2:1,a===1?'单层结构':'层间作用',rect(416,4,360,312,pale,15)+txt(596,35,(p?'黑磷':'石墨')+'的侧视轮廓',ink,23,650)+layerProfile(p,n,a===1)+
   txt(596,286,a===1?'层间由范德华力结合':p?'一层内有褶皱':'每一层都是平面',p?jade:blue,21,660),a!==0)
  const stats=[
   ['观察对象',a===2?(p?'磷烯':'石墨烯'):(p?'正交黑磷':'石墨')],
   ['层内近邻',p?'3 个 P':'3 个 C'],
   a===1?['图示层间距',p?'0.5 nm':'0.335 nm']:['层内网状结构',p?'褶皱蜂巢型':'平面六边形']
  ]
  return frame('同样有三个近邻，单层形状有何不同',p?'图 3-2-17':a===2?'石墨烯':'图 3-2-16',g,stats,
   caption+' 图示局部连接和轮廓，不按实际比例。',question,guide,p?109:a===2?115:108)
 }
})

// B4 p. 123. The sample subjects are classroom examples, not database hits.
const databaseRows=[
 ['CSD','剑桥结构数据库','有机小分子晶体','青蒿素','青蒿素的分子式能否直接给出所有原子的空间排列？','分子式说明元素组成和原子数。要讨论原子怎样排列，还需要具体的结构证据。本节微项目介绍了晶体 X 射线衍射。'],
 ['ICSD','无机化合物晶体结构数据库','无机化合物晶体','氯化钠','要区分氯化钠晶体中离子的空间排列，需要哪些信息？','NaCl 只给出组成比例。研究晶体还需要晶胞的大小、形状和各离子在其中的位置。教材列出的无机晶体结构数据库简称 ICSD。'],
 ['PDB','生物大分子数据库','生物大分子','蛋白质','要研究蛋白质的空间结构，为什么会关注 PDB？','这类研究关心大分子中各部分的空间排列。教材所列 PDB 属于生物大分子结构数据库，名称中的 P 来自 Protein。']
]
history({
 slug:'structuredb',name:'从晶体衍射到结构数据库',lesson:'43P',page:123,
 keywords:'晶体结构数据库 生物大分子 CSD ICSD PDB 剑桥结构数据库 无机化合物晶体结构数据库 生物大分子数据库 布拉格 X射线衍射 青蒿素 蛋白质 氯化钠',
 tip:'先沿箭头阅读结构测定的过程，再逐个点选 CSD、ICSD 和 PDB，用例子说明各自适合查找的结构资料。',
 groups:[group('结构资料', ['测定与积累','CSD','ICSD','PDB'])],
 scene(i){
  const routes=[['晶体 X 射线衍射','采集衍射数据'],['解析晶体结构','晶胞参数与原子坐标'],['判断空间排列','结合原子间的距离']]
  let g=each(3,j=>{
   const x=5+270*j
   return rect(x,5,230,96,ice,13)+txt(x+115,34,routes[j][0],blue,22,660)+txt(x+115,73,routes[j][1],ink,19,530)+
    (j<2?arrow(x+235,53,x+265,53,blue):'')
  })
  if(!i)g+=rect(6,119,768,102,mint,14)+txt(93,169,'1913 年',jade,25,680)+line(175,138,175,202,'#a4ccbf',2)+
    lines(468,149,['劳伦斯·布拉格用 X 射线衍射法','测定了氯化钠的晶体结构'],ink,23,38,620)
  else{
   const [,full,kind,example]=databaseRows[i-1]
   g+=rect(6,119,768,102,fills[i-1],13)+txt(276,150,full,ink,24,660)+
    txt(276,190,kind,colors[i-1],21,620)+line(538,138,538,202,colors[i-1],2)+
    txt(656,146,'检索举例',muted,19)+txt(656,187,example,ink,24,650)
  }
  g+=strip(['结构测定','CSD','ICSD','PDB'],i,276,72,23)
  if(!i)return frame('测定结果怎样成为结构资料','拓展视野',g,
   [['测定对象','氯化钠晶体'],['实验方法','X 射线衍射'],['资料积累','结构数据库']],
   '衍射数据经过解析才能给出结构信息。随着测定和计算的发展，研究人员得以积累、整理和共享大量晶体结构数据。',
   '衍射图像可以当作原子在晶体中排列的直接照片吗？',
   '衍射数据需要经过数学和物理分析。由晶胞参数和原子坐标推算原子间距离，结合成键情况，才能判断空间结构。')
  const [code,,kind,example,question,guide]=databaseRows[i-1]
  return frame('按研究对象查找结构资料','拓展视野',g,
   [['数据库简称',code],['典型对象',kind],['检索举例',example]],
   '教材列出三种数据库。这里按典型研究对象举例，不列出实际检索结果或完整收录范围。上方只展示晶体衍射这一种测定路径。',
   question,guide)
 }
})

// B5 pp. 2–4. These branches are research questions, not a compulsory
// workflow. The next exhibit follows the earlier historical sequence.
const scopeCases=[
 ['学科发展','有机化学的建立与发展',['17 世纪　萌发','18、19 世纪　创立','20 世纪　广泛发展','21 世纪　进入新阶段'],
  ['有机化合物','天然与人工合成','理论和实验'],'有机化学以有机化合物为研究对象，研究其来源、结构、性质、合成、应用及相关的理论和方法。',
  '一种有机化合物可以从哪些不同角度来研究？',
  '可以追溯来源、分离提纯、测定结构、考察性质，也可以设计合成路线和研究应用。图中各分支可以相互联系。',2,'学科概述'],
 ['来源与提纯','从天然产物中分离',['萃取、层析','结晶、蒸馏','获得所需的天然产物'],
  ['天然产物','原有的组分','分离与提纯'],'图 1-1-2 列举多种分离和提纯方法。实际采用哪一种或哪几种，要依据组分的性质选择。',
  '从天然产物中分离出一种物质，能否说明已经找到了合成它的方法？',
  '分离是把已有组分分开，合成则需要设计通过化学变化得到目标物的路线。两类研究可以针对同一个目标物开展。',3,'图 1-1-2'],
 ['结构与性质','怎样认识分子结构',['红外光谱　IR','核磁共振　NMR','质谱　MS','X 射线衍射　XRD'],
  ['有机化合物','结构与性质','结构测定'],'教材把这四种方法列入结构测定一栏。结构分析为认识物质的性质提供依据，还要结合实验研究具体性质。',
  '结构分析方法的引入，给有机化学研究带来了什么变化？',
  '物理方法的引入提高了有机分析的效率和准确性。不同手段提供的信息各有侧重，需要针对研究问题选择和组合。',3,'图 1-1-2'],
 ['理论与方法','反应为什么会发生',['有机结构理论','有机反应机理','反应实质与条件'],
  ['有机反应','结构与反应','理论研究'],'有机结构理论与反应机理的研究帮助人们认识新的有机反应。研究反应还要考察反应条件。',
  '知道反应的原料和产物后，为什么还要研究反应机理？',
  '原料和产物告诉我们发生了怎样的转化。反应机理研究这种转化怎样发生，有助于理解和调控反应。',3,'图 1-1-2'],
 ['设计与合成','围绕需要设计分子',['功能导向的结构设计','逆合成分析法','选择合成路线'],
  ['目标化合物','所需的功能','结构与路线设计'],'可以合成自然界中已有的有机化合物，也可以设计并合成自然界中原本没有的有机化合物。',
  '需要一种具有特定功能的新材料时，结构设计和路线设计各解决什么问题？',
  '结构设计考虑什么样的分子可能具有所需性能。路线设计考虑怎样获得目标分子，例如由目标物逆推合适的原料。',3,'图 1-1-2'],
 ['实际应用','有机合成材料的用途',['隐形眼镜','人造心脏','材料与生命健康'],
  ['有机合成材料','性能与用途','应用研究'],'图 1-1-1 展示了利用有机合成材料制成的隐形眼镜和人造心脏。第 4 页还列举了能源、材料、生态环境等应用领域。',
  '从这两件制品能直接读出所用材料的分子结构吗？',
  '图片能说明材料的用途。若要判断具体成分和结构，还需查阅材料信息或进行分析，不能只依据制品的外观。',2,'图 1-1-1']
]
history({
 slug:'organicscope',name:'有机化学的发展与研究范围',lesson:'511',page:2,also:[3,4],
 keywords:'有机化学 有机化合物 研究范围 学科发展 天然产物 有机合成 分离与提纯 结构测定 反应机理 逆合成分析法 隐形眼镜 人造心脏',
 tip:'从中心的有机化合物出发，分辨分离、结构测定、理论研究、设计合成和应用分别解决的问题。',
 groups:[group('研究视角',scopeCases.map(d=>d[0]))],
 scene(i){
  const [,title,points,stats,caption,question,guide,page,source]=scopeCases[i]
  const xy=[[204,38],[329,107],[329,213],[204,282],[79,213],[79,107]]
  const color=colors[i%4],fill=fills[i%4]
  let g=xy.map(([x,y],j)=>line(204,160,x,y,j===i?color:edge,j===i?6:3)).join('')+
   circle(204,160,54,ink)+lines(204,142,['有机','化合物'],white,23,36,680)
  g+=xy.map(([x,y],j)=>{
   const t=scopeCases[j][0],on=i===j
   return pick(j,t,rect(x-74,y-30,148,60,on?color:pale,13,on?color:edge)+txt(x,y,t,on?white:ink,21,640),on)
  }).join('')
  g+=rect(422,5,353,310,fill,16)+txt(598,43,title,color,23,680)+
   each(points.length,j=>{
    const y=points.length===4?103+55*j:116+68*j
    return rect(439,y-23,319,46,white,10)+txt(598,y,points[j],ink,21,580)
   })
  return frame('围绕有机化合物的研究',source,g,[['研究对象',stats[0]],['关注内容',stats[1]],['研究方式',stats[2]]],caption,question,guide,page)
 }
})

// B5 pp. 2–3. Use exact names and the edition's date ranges. The two
// arrows meeting at urea denote ways of obtaining a substance, not equations.
const early=[
 ['早期利用','从制造到利用','我国周朝至 17 世纪',['早期实践','酒、醋、染料','性质和用途'],
  '我国周朝就有专门管理生产酒、醋和染料等事务的官职。到 17 世纪，人们已积累了有机化合物的性质、用途和制取方法等知识。',
  '早期制造酒、醋和染料的实践为后来的研究留下了什么？',
  '长期实践积累了物质的性质、用途和制取方法等经验。教材把这些经验看作有机化学创立的基础。'],
 ['天然提取','从天然物质中提取','18 世纪',['18 世纪','舍勒','有机酸'],
  '18 世纪，人们从天然物质中提取出许多有机化合物。图中列出舍勒提取过的五种酸。',
  '逐渐积累的提取经验怎样推动了物质的分类研究？',
  '人们逐渐认识到，从动植物体得到的许多化合物与从矿物中得到的化合物有明显差异，开始考虑采用不同的方法研究。'],
 ['概念提出','以来源命名的早期观念','19 世纪初',['19 世纪初','贝采里乌斯','来源'],
  '贝采里乌斯提出“有机化合物”和“有机化学”两个概念。当时他把有机化合物与动植物来源相联系。',
  '从“可以提取”能推出“只能提取，不能合成”吗？',
  '提取的事实说明天然物质中已有这种成分，却不能排除人工合成的可能。1828 年的尿素合成提供了直接反例。'],
 ['维勒合成','两条途径得到尿素','1828 年',['1828 年','维勒','CO(NH₂)₂'],
  '维勒用无机物在实验室合成了尿素。两条箭头表示获得尿素的途径，图中没有给出反应方程式或实验操作。',
  '为什么合成尿素能够动摇“有机物只能从动植物中提取”的观点？',
  '尿素属于有机化合物。用无机物人工合成尿素这一例，就足以否定有机物一概不能合成的说法。'],
 ['定量分析','从得到物质到分析组成','1830 年',['1830 年','李比希','定量分析'],
  '李比希创立有机化合物的定量分析方法。合成与分析研究的是不同问题，即使对象可以是同一种物质。',
  '维勒合成尿素与李比希创立定量分析方法，分别回答什么问题？',
  '合成研究怎样获得目标化合物，定量分析研究组成中量的关系。知道元素的含量，还不能直接确定原子的空间排列。'],
 ['结构理论','从组成走向结构','1848—1874 年',['1848—1874 年','碳的价键','碳原子空间结构'],
  '关于碳的价键和碳原子空间结构的理论相继提出。此后，研究有机化合物的官能团体系逐步建立。',
  '为什么要把官能团体系的建立放在时间段之外？',
  '本册把 1848—1874 年与碳的价键、空间结构等理论相联系，随后才谈到官能团体系的建立，没有给后者标出确切年份。']
]
history({
 slug:'organicorigins',name:'有机化学的萌发和形成',lesson:'511',page:2,also:[3],
 keywords:'有机化学 萌发 形成阶段 天然提取 舍勒 贝采里乌斯 维勒 合成尿素 李比希 定量分析 结构理论 官能团 1828',
 tip:'沿时间顺序比较利用、提取和人工合成。停在 1828 年，沿两条箭头追踪尿素，再区分定量分析和结构研究。',
 groups:[group('历史线索',early.map(r=>r[0]))],
 scene(i){
  const [,title,when,stats,caption,question,guide]=early[i]
  let g=rect(5,6,770,226,pale,15)+pill(151,44,264,when,0,21,51)+txt(517,44,title,ink,24,680)
  if(i===0)g+=each(2,j=>{
   const y=j?181:108
   return rect(32,y-28,178,56,white,11)+txt(121,y,j?'到 17 世纪':'我国周朝',blue,21,660)+
    arrow(231,y,286,y,blue)+txt(318,y,j?'使用酒、醋、染色植物和草药等':'设官职负责制造酒、醋、染料等',ink,22,580,'start')
  })
  if(i===1)g+=pill(120,146,163,'舍勒',1,24,65)+arrow(222,146,286,146,blue)+
   each(5,j=>{
    const x=j<3?372+140*j:447+(j-3)*140,y=j<3?111:181
    return rect(x-62,y-26,124,52,white,11)+txt(x,y,['酒石酸','柠檬酸','苹果酸','乳酸','草酸'][j],ink,22,590)
   })
  if(i===2)g+=pill(127,114,194,'动植物来源',1,22,56)+arrow(244,114,301,114,blue)+
   txt(522,114,'“有机化合物”与“有机化学”',ink,23,640)+rect(29,159,722,55,sand,11)+
   txt(390,186,'当时的误解　有机化合物只能提取，不能合成',amber,22,660)
  if(i===3)g+=rect(27,88,222,53,ice,12)+rect(27,157,222,53,mint,12)+
   txt(138,115,'天然物质',blue,22,640)+txt(138,184,'无机物',jade,22,640)+
   arrow(263,115,457,139,blue)+arrow(263,184,457,160,jade)+
   txt(355,99,'提取',blue,20,640)+txt(355,199,'实验室合成',jade,20,640)+
   rect(475,88,270,122,white,13)+txt(610,123,'尿素',ink,23,640)+txt(610,172,'CO(NH₂)₂',jade,30,690)
  if(i===4)g+=each(2,j=>{
   const x=22+377*j
   return rect(x,85,358,132,j?mint:white,12)+txt(x+179,125,j?'李比希 · 定量分析':'维勒 · 合成',j?jade:blue,23,650)+
    txt(x+179,175,j?'各成分分别有多少？':'能否人工制得尿素？',ink,22)
  })
  if(i===5)g+=rect(25,89,380,124,white,11)+lines(215,128,['碳的价键理论','碳原子的空间结构理论'],blue,22,45,630)+
   txt(468,124,'之后',muted,20)+arrow(423,157,513,157,muted)+
   rect(533,89,218,124,mint,11)+lines(642,128,['逐步建立','官能团体系'],jade,23,45,630)
  g+=strip(['早期','18 世纪','19 世纪初','1828 年','1830 年','1848 年起'],i,279,68,20)
  const labels=[['历史阶段','实践举例','经验积累'],['历史阶段','化学家','提取对象'],['历史阶段','化学家','早期分类依据'],['时间','化学家','目标物'],['时间','化学家','方法'],['时期','研究内容之一','研究内容之二']][i]
  return frame('有机化学早期的证据与观念','萌发和形成阶段',g,
   stats.map((v,k)=>[labels[k],v]),caption,question,guide,i?3:2)
 }
})

// B5 p. 69. The two examples share a functional group, not an asserted
// reaction pathway or a single common substrate. Bond positions follow
// the printed urushiol diagram, including the long-chain R substituent.
function urushiol(active){
 const c=active?jade:ink
 return rect(5,5,358,310,active?mint:pale,15)+txt(184,34,'生漆中的漆酚',c,23,670)+
  path('M181 114 L233 144 V204 L181 234 L129 204 V144 Z',ink,3.5)+
  path('M140 149 L181 125 M223 149 V199 M140 199 L181 223',ink,3)+
  line(181,114,181,92,c,3)+line(233,144,268,124,c,3)+line(129,204,89,227,ink,3)+
  rect(148,55,66,36,white,10)+rect(269,90,66,38,white,10)+
  txt(181,72,'OH',jade,25,690)+txt(302,109,'OH',jade,25,690)+txt(74,235,'R',ink,26,650)+
  txt(184,282,'R 代表长链烃基',muted,21)
}
function apple(step){
 const cut=step>0,dark=step===3
 const d='M576 85 C522 53 486 110 521 168 C540 200 554 176 576 185 C605 196 626 179 635 148 C652 93 616 61 576 85 Z'
 return path('M576 92 Q576 68 563 59','#754827',6)+
  path('M579 74 Q583 53 615 55 Q604 77 579 74 Z','#3c835e',2,'#71ad75')+
  path(d,'#b24d39',cut?7:3,!cut?'#da624b':dark?'#b37339':'#fff0c9')+
  (!cut?path('M527 123 Q526 100 544 96','#ffc9a1',6):
   path('M570 138 Q548 127 562 149 Q570 150 570 138 M585 138 Q605 128 592 149 Q584 150 585 138','#744227',2,'#744227'))
}
const phenolCases=[
 ['漆酚结构','','',['生漆','漆酚','2 个酚羟基'],
  '生漆来自漆树，主要成分之一是漆酚。图中两个羟基直接连在相邻的苯环碳原子上。右边的苹果是另一个含酚类物质的例子。',
  '漆酚结构式中的哪些连接能说明它属于酚类？',
  '两个 —OH 都直接与苯环上的碳原子相连。R 代表长链烃基。不能从这个例子推出苹果中的酚就是漆酚。'],
 ['果蔬切开','苹果切面接触空气','组织中的酚暴露在空气中',['苹果','组织受损','酚接触空气'],
  '香蕉、苹果、梨、茄子和马铃薯等发生碰伤、被切开或遭遇病害时，组织中的酚容易暴露在空气中。',
  '切开苹果后，果肉中的酚接触到反应需要的哪种物质？',
  '切开的组织接触空气，其中的氧参与酚的氧化。切开是暴露条件，不能把切开本身当成氧化反应。'],
 ['酶促氧化','有氧条件下','多酚氧化酶催化酚的氧化',['果蔬中的酚','氧气参与','酶催化'],
  '在有氧的情况下，多酚氧化酶能催化果蔬中酚的氧化反应。氧气和酶在过程中承担不同作用。',
  '多酚氧化酶和氧气在这一变化中各起什么作用？',
  '氧气参与氧化反应，多酚氧化酶起催化作用。教材说明的是这类酶促褐变，没有把所有果蔬变色都归于同一原因。'],
 ['发生褐变','切面颜色加深','酚经氧化形成深色物质',['果蔬中的酚','酚被氧化','褐色或黑色'],
  '氧化形成的深色物质会影响果蔬的感观质量。颜色只表示变化趋势，不代表实测颜色、反应速率或某一种确定的产物。',
  '能仅凭苹果切面变褐就画出氧化产物的唯一结构吗？',
  '颜色变化是宏观现象。教材只说明果蔬中的酚经氧化形成深色物质，没有给出唯一的底物或产物结构。']
]
history({
 slug:'browning',name:'生漆、果蔬褐变与酚的氧化',lesson:'522',page:69,
 keywords:'生漆 漆酚 果蔬褐变 酚的氧化 苹果 变色 多酚氧化酶 酚羟基 长链烃基',
 tip:'先在漆酚结构式中找两个相邻的酚羟基，再看苹果切面。区分果蔬中的酚、氧气和多酚氧化酶各自的作用。',
 groups:[group('观察顺序',phenolCases.map(d=>d[0]))],
 scene(i){
  const [,stage,detail,stats,caption,question,guide]=phenolCases[i]
  const next=i===3?1:i+1
  const g=pick(0,'漆酚结构',urushiol(!i),!i)+pick(next,phenolCases[next][0],rect(378,5,397,310,i?sand:pale,15)+
   txt(577,34,'果蔬中的酚',i?amber:ink,23,670)+apple(i)+
   txt(577,223,i?stage:'苹果',i?amber:ink,23,650)+
   txt(577,277,i?detail:'另一个含酚类物质的例子',ink,21,570),i>0)
  const labels=[['原料','主要成分之一','结构特征'],['样品','变化','结果'],['反应物之一','反应条件','催化作用'],['研究对象','化学变化','可能的现象']][i]
  return frame(i?'苹果切面为什么会变褐':'生漆和果蔬中的酚类物质','身边的化学',g,stats.map((v,k)=>[labels[k],v]),caption,question,guide)
 }
})

// B5 p. 101. Each square is one percent of the rounded sequencing target.
// No molecular sequence, experimental protocol or structural fit is inferred.
const lifeCases=[
 ['结晶牛胰岛素','1965 年',['1965 年','蛋白质','全人工合成'],
  '汪猷、邢其毅、钮经义等我国科学家首次由氨基酸合成结晶牛胰岛素，获得了具有生物活性的蛋白质。',
  '人工合成结晶牛胰岛素的意义，只在于制得了晶体吗？',
  '教材强调它是第一个全人工合成的、与天然产物性质相同且具有生物活性的蛋白质。结晶照片本身不能证明生物活性。'],
 ['参与基因组计划','20 世纪 90 年代',['20 世纪 90 年代','DNA 序列','承担测序任务'],
  '我国科学家参与人类基因组计划。教材给出计划涉及的总量与我国科学家承担的测序量，两者单位都是碱基对。',
  '约 30 亿和约 3 000 万分别指哪一部分工作？',
  '前者指人类基因组计划所涉及的碱基对总量，后者是我国科学家承担的测序任务。两项都是近似数。'],
 ['测序占比估算','按教材约数估算',['约 30 亿','约 3 000 万','约 1%'],
  '每格代表教材所述总量的 1%。用我国科学家承担的碱基对数除以总碱基对数，估算测序任务的份额。',
  '怎样把“亿”和“万”统一后再比较？这个比例衡量的是什么？',
  '30 亿等于 300 000 万。3 000 万除以 300 000 万约为 1%。这个比例只比较教材给出的测序任务量，不衡量科研贡献的大小。'],
 ['肝脏蛋白质组','2002 年',['2002 年','肝脏蛋白质组','领导研究计划'],
  '教材记载，由我国科学家领导的人类肝脏蛋白质组计划于 2002 年正式启动。此前的人类基因组计划关注 DNA 序列。',
  '两项计划中，我国科学家的角色和研究对象有什么不同？',
  '我国科学家参与了人类基因组计划，承担部分测序任务。人类肝脏蛋白质组计划由我国科学家领导。2002 年标志着后一计划启动。']
]
history({
 slug:'lifescience',name:'我国科学家在生命科学中的贡献',lesson:'524',page:101,
 keywords:'结晶牛胰岛素 人类基因组计划 肝脏蛋白质组 汪猷 邢其毅 钮经义 生命科学 蛋白质 DNA 碱基对 人工合成',
 tip:'按时间先后比较全人工合成、承担测序任务和领导计划三种贡献。把两项碱基对数量换成相同单位，再看百格图。',
 groups:[group('教材事件',lifeCases.map(d=>d[0]))],
 scene(i){
  const [,date,stats,caption,question,guide]=lifeCases[i]
  const row=i===0?0:i===3?2:1
  let g=strip(['1965 年','20 世纪 90 年代','2002 年'],row,41,70,22,[0,1,3])
  if(i===0){
   g+=txt(390,121,'汪猷、邢其毅、钮经义等',ink,25,680)+
    rect(12,172,172,92,ice,13)+txt(98,218,'氨基酸',blue,25,670)+
    arrow(197,219,292,219)+txt(244,191,'合成',jade,20,630)+
    rect(305,172,232,92,mint,13)+txt(421,218,'结晶牛胰岛素',jade,24,680)+
    line(545,218,580,218,muted,2)+rect(589,156,178,124,lilac,13)+
    lines(678,186,['蛋白质','具有','生物活性'],plum,21,32,650)
  }else if(i===1||i===2){
   g+=pick(2,'测序量占比估算',rect(6,95,229,221,pale,13)+
    each(100,j=>rect(24+(j%10)*19.5,109+Math.floor(j/10)*19.5,16.8,16.8,i===2&&j===0?amber:'#accade',3)),i===2)
   g+=txt(510,113,i===1?'人类基因组计划':date,ink,24,670)
   if(i===1)g+=pill(511,175,488,'计划总量　约 30 亿个碱基对',1,22,60)+
    pill(511,259,488,'我国承担　约 3 000 万个碱基对',3,22,60)
   else g+=txt(510,166,'30 亿 = 300 000 万',blue,22,640)+
    txt(510,216,'3 000 万 ÷ 300 000 万 = 1%',ink,23,640)+
    pill(510,276,401,'我国承担约 1 格的测序量',3,22,51)
  }else{
   g+=txt(390,116,'人类肝脏蛋白质组计划正式启动',ink,25,670)
   g+=each(2,j=>{
    const y=179+j*85
    return rect(8,y-34,764,68,j?mint:pale,12)+
     txt(180,y,j?'人类肝脏蛋白质组计划':'人类基因组计划',j?jade:ink,22,620)+
     line(345,y-21,345,y+21,edge,2)+txt(543,y,j?'我国科学家领导':'我国科学家参与',j?jade:ink,23,660)
   })
  }
  const labels=i===2?['总量 / 碱基对','我国任务 / 碱基对','任务占比估算']:['教材时间','研究对象','主要贡献']
  return frame(i===2?'测序工作量占比的估算':'三项研究中的不同贡献','资料在线',g,stats.map((v,k)=>[labels[k],v]),caption,question,guide)
 }
})

// B5 pp. 122–123. All fourteen years are prize years in the textbook's
// selection. Some entries describe only part of a jointly awarded prize.
const awards=[
 [1902,'费歇尔','糖类和嘌呤类化合物的合成','目标化合物','糖类与嘌呤类',
  '教材在这条记录中并列了糖类和嘌呤类化合物。后面 1937 年的记录又一次提到糖类。',
  '1902 年和 1937 年两条记录都涉及糖类，侧重点有什么不同？',
  '费歇尔这一条关注糖类和嘌呤类化合物的合成。哈沃斯这一条还涉及糖类的环状结构与维生素 C 的合成。'],
 [1912,'格林尼亚','发明格林尼亚试剂','反应试剂','有机金属中间体',
  '教材把格林尼亚试剂与有机金属中间体相联系，指出它为从较小的有机分子合成较大分子提供了方法。',
  '这条记录突出的是某个终产物，还是一种可用于合成的试剂？',
  '格林尼亚试剂是一种合成工具。研究者利用有机金属中间体，可以从较小的有机分子构建较大的分子。'],
 [1937,'哈沃斯','糖类环状结构与维生素 C 的合成','结构与合成','糖类环状结构',
  '教材把糖类环状结构的研究与维生素 C 的合成放在同一条记录中，体现了认识结构和合成物质两个方向。',
  '哈沃斯的两项工作分别对应有机化学的哪种研究任务？',
  '认识糖类的环状结构属于结构研究。制得维生素 C 则属于合成研究。识别任务有助于读懂这种并列的记录。'],
 [1950,'狄尔斯、阿尔德','发现双烯合成反应','新反应','双烯合成',
  '双烯合成是一类反应的名称。与 1912 年的记录对照，可以区分发现反应和发明试剂。',
  '把 1912 年和 1950 年的成果分别写成关键词，应保留哪两个名称？',
  '1912 年保留格林尼亚试剂，1950 年保留双烯合成反应。这两类研究都能为合成其他有机物提供方法。'],
 [1963,'齐格勒、纳塔','有机金属催化烯烃定向聚合','催化聚合','烯烃定向聚合',
  '教材列举乙烯的常压聚合和丙烯的定向有规聚合，分别强调聚合条件和高分子链的规整性。',
  '“常压”和“定向有规”在这条记录中分别修饰什么？',
  '常压指乙烯聚合的压力条件。定向有规指丙烯聚合时的排列特征，二者描述的角度不同。'],
 [1965,'伍德沃德','一系列复杂有机分子的合成','复杂分子合成','天然产物',
  '教材列举了胆固醇、可的松、叶绿素、利血平等。维生素 B₁₂ 的合成被写在获奖记录之后。',
  '能把合成维生素 B₁₂ 直接列作 1965 年这次获奖的依据吗？',
  '不能。教材明确把维生素 B₁₂ 放在“之后”叙述。获奖年份也不能当作每一种目标物的合成年份。'],
 [1984,'梅里菲尔德','发明多肽固相合成法','合成方法','多肽固相合成',
  '这个条目指出了研究对象和方法。多肽是合成对象，固相合成是方法名称中的关键信息。',
  '如何从“多肽固相合成法”中分别读出目标和方法？',
  '目标是获得多肽，贡献在于发明了固相合成法。教材在这里介绍方法史，没有列出实验过程。'],
 [1987,'彼德森、克拉姆、莱恩','具有特殊结构与性质的环状化合物','超分子化学','环状化合物',
  '教材把三位科学家的环状化合物研究同超分子化学的创建联系起来，强调从结构研究功能。',
  '教材提到天然蛋白质的功能，是在描述已实现的全部成果吗？',
  '合成具有类似功能的有机化合物是研究目标。教材肯定环状化合物和超分子化学方面的开拓性贡献。'],
 [1990,'科里','提出逆合成分析法','路线设计','由目标逆推',
  '科里从大量天然产物的全合成工作中总结出逆合成分析法。第 118 页示意了从目标分子逆推原料的过程。',
  '逆合成分析中的“逆”指设计思路还是实际反应的方向？',
  '它指从目标化合物逆向寻找合适的中间体和原料。真正实施合成时，仍要验证由原料走向目标物的各步反应。'],
 [2000,'黑格、马克迪尔米德、白川英树','对导电塑料的发现作出贡献','材料性质','导电塑料',
  '这条记录以材料的功能为线索。与 1963 年的聚合研究相比，2000 年的条目强调导电性。',
  '两条与高分子有关的记录，各自最值得圈出哪个关键词？',
  '1963 年是催化烯烃定向聚合，强调聚合过程。2000 年是导电塑料，强调材料表现出的性质。'],
 [2001,'诺尔斯、野依良治、夏普雷斯','不对称合成方面的研究成果','合成方法','不对称合成',
  '教材把不对称合成研究与药物制造相联系，列举了抗生素、消炎药和心脏病药物等应用。',
  '有机合成方法的发展与药物制造怎样联系起来？',
  '教材用一些药物的制造说明新方法的应用。这说明基础研究能够支持生产，不能由此推断所有药物都采用同一路线。'],
 [2005,'肖万、格拉布、施罗克','烯烃复分解反应研究','新方法','烯烃复分解',
  '教材列举了药品和先进塑料等材料的生产，指出这种方法能提高生产效率、减少有害废物。',
  '评价一种合成方法时，除了目标物还可以比较什么？',
  '可以结合教材比较生产效率、产品稳定性和有害废物等。具体过程仍需依据实际原料、反应和操作条件评价。'],
 [2010,'赫克、根岸英一、铃木章','钯催化的交叉偶联方法','碳骨架构建','交叉偶联',
  '教材指出，该方法有助于把碳原子连接起来，构建复杂的碳基分子，同时减少不必要的副产物。',
  '交叉偶联研究与本节的“碳骨架构建”有什么联系？',
  '这类方法可用于生成新的碳碳键，把不同片段连接起来。教材同时关注构建目标结构和减少副产物。'],
 [2016,'索维奇、斯托达特、费林加','设计和合成分子机器','功能设计','分子机器',
  '教材强调，分子机器的行动可控，在获得能量后可以执行任务。合成的目标还包括实现预期功能。',
  '从物质的结构到分子机器的功能，教材增加了什么要求？',
  '除了设计和合成分子，还要使其行动可以控制，在获得能量后能够执行一定任务。']
]
const applications=[
 ['生产应用','教材中的生产应用',['农业','轻工业','重工业','国防工业'],['除草剂、杀菌剂','染料、涂料','工程塑料、合成橡胶','特殊合成材料'],
  '药物、材料、催化剂等有机合成产物可应用于多个领域。图中为本册列举的部分用途，同一类产品可以有不同应用。',
  '从合成一种有用的材料到研究它的性质，有机合成发挥了哪些作用？',
  '有机合成可以提供实际需要的产品，也能制得研究样品，帮助筛选性能、认识性质和检验理论。'],
 ['基础研究','有机合成怎样支持研究',['制得样品','比较性能','系统研究','检验方法'],['开展合成实验','筛选所需物质','认识物理和化学性质','验证理论和新反应'],
  '通过合成制得不同样品，可以研究物质的性质。新反应、新方法和基本理论也要接受实验检验。',
  '获得目标物后，研究还可以怎样继续？',
  '可以比较不同样品的性质，筛选具有所需性能的物质。也可以对照预期和实际结果，检验原有理论或方法。']
]
history({
 slug:'synthesishistory',name:'有机合成的应用与科学史',lesson:'531',page:122,also:[123,118],
 keywords:['有机合成','诺贝尔化学奖','有机合成的应用','科学史','基础研究','逆合成分析法','格林尼亚试剂','双烯合成反应','分子机器',...awards.flatMap(d=>[...d[1].split('、'),d[3],d[4]])].join(' '),
 tip:'先比较有机合成的生产用途和研究用途，再点选教材中的获奖年份。区分目标化合物、新反应、路线设计和材料功能。',
 groups:[group('应用与科学史',['生产应用','基础研究',...awards.map(d=>d[0]+' 获奖')],4)],
 scene(i){
  if(i<2){
   const [category,heading,names,examples,caption,question,guide]=applications[i]
   const g=each(4,j=>{
    const x=5+(j%2)*393,y=6+Math.floor(j/2)*158
    return rect(x,y,376,145,fills[j],14)+disc(x+42,y+42,22,j+1,colors[j],21)+
     txt(x+83,y+42,names[j],colors[j],23,660,'start')+txt(x+188,y+103,examples[j],ink,23,610)
   })
   return frame(heading,'有机合成的应用',g,
    [['用途',category],[i?'研究任务':'产品举例',i?'性能筛选':'药物和材料'],[i?'实验作用':'应用领域举例',i?'检验理论':'工农业生产']],caption,question,guide)
  }
  const [year,people,work,kind,focus,caption,question,guide]=awards[i-2]
  let g=rect(6,5,768,150,pale,15)+rect(19,18,174,124,mint,12)+
   txt(106,58,year,jade,39,730)+txt(106,108,'获奖年份',jade,20,650)+
   txt(482,51,people,ink,24,650)+txt(482,106,work,blue,22,650)
  g+=each(14,j=>{
   const x=60+110*(j%7),y=j<7?202:280,on=i===j+2
   return pick(j+2,awards[j][0]+' 年获奖',rect(x-50,y-33,100,66,on?jade:pale,10,on?jade:edge,1.5)+
    txt(x,y,awards[j][0],on?white:ink,22,640),on)
  })
  return frame('诺贝尔化学奖中的有机合成','资料在线',g,
   [['诺贝尔化学奖获奖年',year+' 年'],['研究方向',kind],['关键词',focus]],caption+' 年份指获奖年，人物与成果按教材节选。',question,guide,i<8?122:123)
 }
})

// Reuse the same accessible, exportable controls in the context exhibits.
export { history as registerPanel, frame, group, txt, lines, rect, circle, path, line, arrow, pill, disc, pick, strip, each,
 ink, muted, edge, pale, white, jade, mint, blue, ice, plum, lilac, amber, sand, colors, fills }
