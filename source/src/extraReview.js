// Selective Compulsory 2, 教师讲评. Page numbers are printed pages.
// Every view has the same standalone SVG, classroom controls and exported state.
// The exercise number points back to the book. Diagrams and reasoning are ours.
import './extra45.css'
import './extraReview.css'
import {esc,ic,sup} from './core'
export const extras=[]
const ink='#17364f',gray='#51697d',edge='#ccdbe4',paper='#f1f6f9',white='#fff',
 teal='#076f62',mint='#ddf3ea',blue='#215c9d',sky='#e3f0fc',plum='#734695',lilac='#f1eafb',
 copper='#9b491d',sand='#ffefdc',red='#ae3450',pink='#ffe7ed'
const colors=[teal,blue,plum,copper],pales=[mint,sky,lilac,sand]
const each=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('')
const text=(x,y,t,c=ink,s=22,w=570,a='middle')=>'<text x="'+x+'" y="'+y+'" dy=".34em" fill="'+c+'" font-size="'+s+'" font-weight="'+w+'" text-anchor="'+a+'">'+esc(t)+'</text>'
const lines=(x,y,list,c=ink,s=22,gap=35,w=570)=>list.map((v,i)=>text(x,y+i*gap,v,c,s,w)).join('')
const rect=(x,y,w,h,f=paper,r=12,c='none',sw=2)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+f+'" stroke="'+c+'" stroke-width="'+sw+'"/>'
const dot=(x,y,r,f,c='none',w=2)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+f+'" stroke="'+c+'" stroke-width="'+w+'"/>'
const path=(d,c=ink,w=3,f='none',dash='')=>'<path d="'+d+'" stroke="'+c+'" stroke-width="'+w+'" stroke-linecap="round" stroke-linejoin="round" fill="'+f+'"'+(dash?' stroke-dasharray="'+dash+'"':'')+'/>'
const seg=(x,y,u,v,c=gray,w=3,dash='')=>path('M'+x+' '+y+' L'+u+' '+v,c,w,'none',dash)
function arrow(x,y,u,v,c=teal,w=3,head=11){
 const a=Math.atan2(v-y,u-x),dx=head*Math.cos(a),dy=head*Math.sin(a),b=u-dx,d=v-dy
 return seg(x,y,b,d,c,w)+path('M'+(b-dy*.52)+' '+(d+dx*.52)+' L'+u+' '+v+' '+(b+dy*.52)+' '+(d-dx*.52)+'Z',c,1.5,c)
}
const disk=(x,y,r,label,c=teal,s=23)=>dot(x,y,r,c)+text(x,y,label,white,s,670)
const badge=(x,y,w,label,c=teal,bg=mint,s=21,h=44)=>rect(x-w/2,y-h/2,w,h,bg,11)+text(x,y,label,c,s,660)
const hit=(g,k,label,on,art)=>'<g data-choose="'+g+'" data-value="'+k+'" role="button" tabindex="0" aria-label="'+esc(label)+'" aria-pressed="'+on+'">'+art+'</g>'
const group=(label,values,cols=values.length)=>({label,values,cols})
const frame=(title,page,exercise,art,stats,caption,question,note,basis)=>({title,page,exercise,art,stats,caption,question,note,basis})
function mount(root,{groups,scene,name,lesson},onPage){
 const book=Number(lesson[0])-1
 // Keep the native controls mounted between steps so keyboard and touch focus survive.
 const row=({label,values,cols},g)=>'<div><label>'+esc(label)+'</label><div class="x45-row" role="group" aria-label="'+esc(label)+'" style="--xcols:'+cols+'">'+values.map((v,k)=>'<button type="button" data-choose="'+g+'" data-value="'+k+'" aria-pressed="false">'+esc(v)+'</button>').join('')+'</div></div>'
 root.innerHTML='<div class="x45 xr"><div class="x45-body">'+
 '<section class="x45-main"><div class="x45-heading"><h2></h2><button type="button" class="xr-source">'+ic('BookOpen')+'<span></span></button></div>'+
 '<div class="x45-figure"></div><div class="x45-stat" aria-live="polite"></div>'+
 '<div class="x45-caption">'+ic('Info')+'<div></div><button type="button" hidden class="ref"></button></div></section>'+
 '<aside class="x45-side"><div class="xr-nav"><button type="button" data-move="-1">'+ic('ChevronLeft')+'上一步</button><output></output><button type="button" data-move="1">下一步'+ic('ChevronRight')+'</button></div>'+
 '<div class="x45-controls">'+groups.map(row).join('')+'</div>'+
 '<div class="x45-q"><strong>'+ic('Lightbulb')+'讲评提示</strong><p></p><p class="x45-note" hidden></p></div>'+
 '<div class="x45-bottom"><button type="button" data-reveal class="primary" aria-expanded="false">'+ic('Eye')+'展开解析</button><button type="button" data-reset>'+ic('RotateCcw')+'复位</button></div></aside></div></div>'
 const box=root.firstElementChild,$=sel=>box.querySelector(sel),figure=$('.x45-figure'),note=$('.x45-note'),reveal=$('[data-reveal]')
 const states=groups.reduce((prev,g)=>prev.flatMap(s=>g.values.map((_,j)=>[...s,j])),[[]])
 let index=0
 function show(on){
  note.hidden=!on
  reveal.setAttribute('aria-expanded',String(on))
  reveal.className=on?'chosen':'primary'
  reveal.innerHTML=ic(on?'EyeOff':'Eye')+(on?'收起解析':'展开解析')
 }
 function draw(){
  const state=states[index],f=scene(...state)
  const focus=figure.contains(document.activeElement)?document.activeElement.dataset:null
  $('.x45-heading h2').textContent=f.title
  onPage?.(f.page)
  $('.xr-source').dataset.act='page:'+book+':'+f.page
  $('.xr-source span').textContent='原题 '+f.page+' 页 · '+f.exercise+'　教学图解'
  figure.innerHTML='<svg viewBox="0 0 800 340" role="group" aria-label="'+esc(name+' · '+f.title)+'">'+f.art+'</svg>'
  if(focus)figure.querySelector('[data-choose="'+focus.choose+'"][data-value="'+focus.value+'"]')?.focus({preventScroll:true})
  $('.x45-stat').innerHTML=f.stats.map(([label,value])=>'<div><b>'+esc(value)+'</b><span>'+esc(label)+'</span></div>').join('')
  $('.x45-caption div').textContent=f.caption
  const link=$('.x45-caption button')
  link.hidden=!f.basis
  link.textContent=f.basis?'参看 '+f.basis+' 页':''
  link.dataset.act='page:'+book+':'+(f.basis||f.page)
  $('.xr-nav output').textContent=(index+1)+' / '+states.length
  $('[data-move="-1"]').disabled=index===0
  $('[data-move="1"]').disabled=index===states.length-1
  for(const b of box.querySelectorAll('.x45-controls button')) b.setAttribute('aria-pressed',String(state[+b.dataset.choose]===+b.dataset.value))
  $('.x45-q p').textContent=f.question
  note.textContent=f.note
 }
 function act(e){
  const b=e.target.closest('[data-choose],[data-move],[data-reset],[data-reveal]')
  if(!b||b.disabled)return
  if(b===reveal){show(note.hidden);return}
  if(b.hasAttribute('data-reset')){show(false);index=0}
  else if(b.dataset.move)index=Math.max(0,Math.min(states.length-1,index+Number(b.dataset.move)))
  else{
   const next=states[index].slice()
   next[+b.dataset.choose]=+b.dataset.value
   index=states.findIndex(s=>s.every((v,i)=>v===next[i]))
  }
  draw()
 }
 box.addEventListener('click',act)
 box.addEventListener('keydown',e=>{
  if(e.target.matches('g[data-choose]')&&['Enter',' '].includes(e.key)){e.preventDefault();act(e)}
 })
 draw()
 return ()=>box.remove()
}
function review(spec,dest=extras){
 const {lesson,name,page,also,keywords,tip,question,guide}=spec
 const book=Number(lesson[0])-1
 // Some exercises start on one printed page and the selected question
 // occurs on a later page. Cite that question while retaining both pages.
 const first=spec.scene(...spec.groups.map(()=>0)).page
 const related=[...new Set([page,...also])].filter(p=>p!==first)
 dest.push({id:'x'+lesson[0]+'-walk'+lesson,lesson,name,ref:[book,first],refs:related.map(p=>[book,p]),keywords:[...keywords.split(' '),'练习与活动','讲评'],tip,
  describe(){return {question,guide}},render(root,onPage){return mount(root,spec,onPage)}})
}

// Shared by the walkthroughs for the other four books. Keep their registry
// independent so that importing the drawing helpers cannot duplicate a scene.
export {review,frame,group,hit,each,text,lines,rect,dot,path,seg,arrow,disk,badge,
 ink,gray,edge,paper,white,teal,mint,blue,sky,plum,lilac,copper,sand,red,pink,colors,pales}

// P9 #2, P10 #4–5. Keeping the principal shell and the counting unit
// independent makes the distinction between an absent and an empty orbital visible.
const shells=['第二层','第三层','第四层']
const shellViews=['能级符号','轨道数','电子上限']
review({
 lesson:'411',page:9,also:[10,5,6],name:'讲评 · 从能级符号数到电子上限',
 keywords:'能级符号 电子层 原子轨道 电子容量 2d 3d 4d 4f',
 tip:'点亮第二、三层，查看 d 能级从哪一层开始出现。再切到轨道数和电子上限，逐列比较。',
 question:'2d 和 3d 的区别在哪里？为什么第四层的轨道数与最多容纳的电子数不同？',
 guide:'第 n 层含 n 个能级，依次从 s 排起。每个 s、p、d、f 能级含 1、3、5、7 个轨道。第 n 层共 n² 个轨道，最多容纳 2n² 个电子。',
 groups:[group('电子层',shells),group('逐层核算',shellViews)],
 scene(layer,view){
  const n=layer+2,letters='spdf',counts=[1,3,5,7]
  const x=[148,246,388,574]
  let art=text(58,24,'层',gray,20)+text(738,24,['能级数','轨道数','最多电子数'][view],gray,20)
  art+=each(4,j=>text(x[j],24,letters[j],colors[j],26,700))
  art+=each(3,i=>{
   const m=i+2,on=i===layer,y=78+89*i
   let row=rect(6,y-38,788,78,on?mint:paper,12,on?teal:edge,on?2.5:1.2)
   row+=text(58,y,'n = '+m,on?teal:gray,22,680)
   for(let j=0;j<4;j++){
    if(j>=m){
     if(j===2)row+=text(x[j],y,'无 2d',red,22,650)
     else row+=text(x[j],y,'—',gray,22)
     continue
    }
    const cnt=counts[j],col=colors[j]
    row+=text(x[j],y-(view?15:0),m+letters[j]+(view?'  '+cnt*(view===2?2:1)+(view===1?' 格':' e⁻'):''),col,view?20:26,660)
    if(view)row+=each(cnt,k=>{
     const u=x[j]+(k-(cnt-1)/2)*25
     return rect(u-11,y+4,22,23,white,3,col,1.8)+(view===2?dot(u-4.6,y+15,3.5,col)+dot(u+4.6,y+15,3.5,col):'')
    })
   }
   row+=seg(676,y-26,676,y+26,edge,2)+text(738,y,[m,m*m,2*m*m][view],on?teal:ink,29,700)
   return hit(0,i,shells[i],on,row)
  })
  const sum=counts.slice(0,n).map(v=>view===2?v*2:v).join(' + ')
  art+=text(400,321,view===0?'“—” 表示这一层没有该能级':view===1?'每格代表一个轨道　　'+sum+' = '+n*n:'每格最多两个电子　　'+sum+' = '+2*n*n,ink,20,610)
  const q=[
   ['第二层只列得出哪两个能级？','3d 的数字和字母分别确定什么？','第四层能列出几个能级？'][layer],
   '在 2s、2p、4d、4f 中，哪一个能级含有 5 个轨道？',
   '图中一个方框内的两个点代表什么？为什么数方框时不能乘 2？'
  ][view]
  const cap=[
   ['n = 2 只能列出 2s、2p。“2d”不符合能级的命名规则。','n = 3 可列 3s、3p、3d。3d 是第三层的一个能级。','n = 4 可列 4s、4p、4d、4f。d 从第三层开始，f 从第四层开始。'][layer],
   '框表示可以使用的轨道。s、p、d、f 各含 1、3、5、7 个轨道，4d 有 5 个。',
   '按每个轨道最多容纳两个自旋相反的电子计算。实心点表示容量，实际占据情况要看具体原子。'
  ][view]
  return frame(['先看电子层允许哪些能级','一格代表一个原子轨道','每个轨道最多容纳两个电子'][view],view?10:9,['第 2 题','第 4 题','第 5 题'][view],
   art,[['当前电子层','n = '+n],['所含能级',letters.slice(0,n).split('').map(t=>n+t).join('、')],[['能级总数','轨道总数','电子数上限'][view],['n = '+n,'n² = '+n*n,'2n² = '+2*n*n][view]]],
   cap,q,['先写出这一层的全部能级再核对题中的符号。2d 在第二层不存在，空轨道则是允许存在、暂时没有电子的轨道。',
   '3d 和 4d 的层数不同，但同属 d 能级，各有 5 个轨道。每个 s 能级都只有 1 个轨道。',
   '第 '+n+' 层有 '+n*n+' 个轨道，最多容纳 '+(2*n*n)+' 个电子。题中 2n² 给出的是电子数上限。'][view],6)
 }
})

// P19 #2. Each array stores the arrows as drawn, including the two impossible
// same-spin pairs. No invalid pattern is passed off as an atomic state.
const cases=[
 {level:'2p',before:['+','+','++'],after:['+','+','+-'],mark:[2],rule:'泡利不相容原理',where:'第 3 格',why:'同一轨道画了两支同向箭头。',how:'把第三格中的一支箭头反向。另两格仍各有一个自旋平行的电子。'},
 {level:'2p',before:['+','+-','-'],after:['+','+-','+'],mark:[0,2],rule:'洪特规则',where:'第 1、3 格',why:'两个单占轨道的箭头反向。',how:'保留中间的电子对，把第三格的箭头改为与第一格平行。'},
 {level:'3d',before:['+-','','+','+','+'],after:['+','+','+','+','+'],mark:[0,1],rule:'洪特规则',where:'第 1、2 格',why:'还有空轨道，却提前配对。',how:'把第一格中的一个电子改画到第二格，使五个轨道各有一个自旋平行的电子。'},
 {level:'3d',before:['+-','+-','--','+-','+-'],after:['+-','+-','+-','+-','+-'],mark:[2],rule:'泡利不相容原理',where:'第 3 格',why:'第三格的两个电子自旋相同。',how:'第三格改为自旋相反的一对。十个电子占五个轨道，每格都应有一对反向箭头。'}
]
const spinCases=['（1）2p','（2）2p','（3）3d','（4）3d']
const spinSteps=['读原图','查冲突','改画法']
function orbitalBoxes(x,y,arr,mark,c,f){
 const w=76
 return each(arr.length,j=>{
  const p=x+(j-(arr.length-1)/2)*w,lit=mark.includes(j),col=lit?c:ink
  return rect(p-35,y-34,70,68,lit?f:white,6,lit?c:'#9fb5c4',lit?3:2)+each(arr[j].length,k=>{
   const z=p+26*(k-(arr[j].length-1)/2),dy=arr[j][k]==='+'?22:-22
   return arrow(z,y+dy,z,y-dy,col,4,12)
  })
 })
}
review({
 lesson:'412',page:19,also:[12,13],name:'讲评 · 轨道图错在同格还是不同格',
 keywords:'轨道表示式 泡利不相容原理 洪特规则 自旋 未成对电子 2p 3d 基态',
 tip:'逐一查看题中四幅待辨图。先查同一格内箭头能否成对，再查等能轨道的单占与自旋方向。',
 question:'同一轨道画出两个同向箭头，与两个单占轨道箭头反向，分别违反什么规则？',
 guide:'同一轨道的两个电子必须自旋相反。基态等能轨道先分占、使单占电子自旋平行。题图（1）（4）违反泡利不相容原理，图（2）（3）违反洪特规则。',
 groups:[group('第 2 题的四幅图',spinCases,2),group('讲评步骤',spinSteps)],
 scene(i,k){
  const a=cases[i],count=a.before.join('').length,pauli=i===0||i===3
  let art=rect(5,6,790,145,paper)+text(117,47,'原图重绘',gray,21)+badge(117,102,171,'待辨画法',red,pink)
  art+=orbitalBoxes(470,82,a.before,k?a.mark:[],red,pink)
  art+=text(734,80,a.level+sup(count),ink,27,670)
  if(k===2){
   art+=arrow(470,126,470,193,teal,4)
   art+=rect(5,200,790,133,mint)+text(117,239,'基态画法',teal,21)+text(117,286,'一种示例',gray,20)
   art+=orbitalBoxes(470,266,a.after,a.mark,teal,mint)+text(734,266,a.level+sup(count),teal,27,670)
   art+=text(238,175,'保持电子总数不变',ink,21,600)
  }else{
   art+=rect(5,169,790,164,k?sand:sky)
   art+=text(400,209,k?a.where+'　'+a.why:'一格表示一个轨道，一支箭头表示一个电子',k?copper:blue,24,650)
   art+=seg(42,241,758,241,k?'#e6ceaa':'#bfd7ed',1.7)
   art+=text(400,282,k?(pauli?'同一轨道　最多两个电子，自旋相反':'等能轨道　基态先分占，单占电子自旋平行'):'先看同一格的两支箭头，再比较各格的占据情况',ink,22)
  }
  art=hit(1,(k+1)%3,spinSteps[(k+1)%3],false,art)
  return frame(['按题图核对轨道和电子','找出排布冲突','保留电子数，改画轨道图'][k],19,'第 2 题（'+(i+1)+'）',art,
   [['考查能级',a.level],['图示电子数',count+' 个'],[k?'涉及的规则':'等能轨道数',k?a.rule:a.before.length+' 个']],
   ['上图保留题中的待辨画法。箭头方向代表电子的两种自旋状态。',a.why+'该画法违反'+a.rule+'。',a.how][k],
   ['先不改图。每个轨道里各有几个电子？','应优先检查同一格，还是比较不同的等能轨道？','如果将所有箭头同时反向，修订后的画法还成立吗？'][k],
   [a.where+'值得留意。'+a.why,a.rule+'要求'+(pauli?'同一轨道内的一对电子自旋相反。':'基态时等能轨道尽可能先单占，且单占电子自旋平行。'),
   '成立。整体反向仍保持同一格内的相反关系和单占电子间的平行关系。等能轨道的排列次序也可调整。'][k],pauli?12:13)
 }
})

// P46–47 #1. The structural formula is intentionally kept separate from
// the bond inventory. The two strokes in C=C do not locate the σ and π density.
const bonds=[
 {formula:'C₂H₄',name:'乙烯',atoms:[['C',167,165],['C',311,165],['H',110,66],['H',110,264],['H',368,66],['H',368,264]],
  edges:[[0,1,2],[0,2,1],[0,3,1],[1,4,1],[1,5,1]],trace:'4 个 C—H，加 1 对相连的 C',extra:'C=C 贡献 1 个 π 键',rule:'碳碳双键有一个 σ 键和一个 π 键，四个碳氢键都是 σ 键。两类键在同一个乙烯分子中共存。'},
 {formula:'H₂',name:'氢气',atoms:[['H',141,165],['H',337,165]],edges:[[0,1,1]],
  trace:'1 对相连的 H',extra:'单键没有 π 键',rule:'两个氢原子的 1s 轨道沿核间轴重叠，形成一个 σ 键，没有 π 键。'},
 {formula:'N₂',name:'氮气',atoms:[['N',141,165],['N',337,165]],edges:[[0,1,3]],
  trace:'1 对相连的 N',extra:'N≡N 贡献 2 个 π 键',rule:'氮氮三键含一个 σ 键和两个 π 键。两个 π 键由两组相互垂直的 p 轨道分别侧向重叠形成。'}
]
const bondSteps=['读结构式','数 σ 键','补 π 键']
review({
 lesson:'421',page:46,also:[47,41],name:'讲评 · 从原子连接数出 σ 键和 π 键',
 keywords:'乙烯 氢气 氮气 σ键 π键 共价键 双键 三键 成键电子对',
 tip:'保留左侧结构式，先数直接连接的原子对，再从双键或三键中补计 π 键。对照氢气和氮气。',
 question:'乙烯中只有一对碳原子，为什么一共能数到五个 σ 键？',
 guide:'按局域共价键模型，每对直接相连的原子贡献一个 σ 键。再按双键、三键分别补一个、两个 π 键。乙烯中是 5σ、1π，氢气中是 1σ，氮气中是 1σ、2π。',
 groups:[group('分子',bonds.map(b=>b.formula)),group('计数步骤',bondSteps)],
 scene(i,k){
  const b=bonds[i],ns=b.edges.length,np=b.edges.reduce((n,v)=>n+v[2]-1,0),p=i||k===2?47:46
  let art=rect(5,5,465,330,paper)+text(237,29,b.name+'分子的结构式',gray,20)
  for(const [a,z,m]of b.edges){
   const [,x,y]=b.atoms[a],[,u,v]=b.atoms[z]
   art+=each(m,h=>seg(x,y+11*(h-(m-1)/2),u,v+11*(h-(m-1)/2),m>1?ink:k?teal:ink,4))
  }
  for(const [symbol,x,y]of b.atoms)art+=disk(x,y,symbol==='H'?22:27,symbol,symbol==='C'?ink:symbol==='H'?blue:teal,25)
  art+=text(237,310,k===2?b.extra:b.trace,k===2?plum:ink,21,650)
  art+=text(639,30,'成键电子对的分类',ink,22,630)
  art+=each(2,j=>{
   const n=j?np:ns,c=j?plum:teal,shown=k>j,y=64+j*115
   let g=rect(483,y,311,103,shown?(j?lilac:mint):paper,13)
   g+=text(546,y+28,j?'π 键':'σ 键',shown?c:gray,23,650)
   g+=text(706,y+28,shown?n+' 个':'待分解',shown?c:gray,22,650)
   if(shown&&n)g+=each(n,r=>{
    const x=639+53*(r-(n-1)/2)
    return rect(x-21,y+52,42,34,white,10)+dot(x-7,y+69,5,c)+dot(x+7,y+69,5,c)
   })
   else g+=text(639,y+70,shown?'无额外成键电子对':j?'双键加一，三键加二':'每对相连原子计一个',gray,20)
   return hit(1,j+1,bondSteps[j+1],shown,g)
  })
  art+=text(639,311,'每组两点表示一对电子',gray,19)
  return frame(b.formula+' 中的 σ 键和 π 键',p,'第 1 题',art,
   [['直接相连的原子对',ns+' 对'],['σ 键',k?ns+' 个':'待计数'],['π 键',k===2?np+' 个':'待计数']],
   ['只数成键电子对。结构式里的平行线表示多重键，不能把其中一条的位置当作 π 电子云的位置。',
    b.trace+'，共 '+ns+' 对直接相连的原子。每对只贡献一个 σ 键。',b.rule][k],
   ['逐一指出直接相连的原子。多重键连接了几对原子？','相同的两个原子之间能否把多条线全部记作 σ 键？',
    '回看题中的说法。哪一个分子足以说明 σ 键和 π 键可以共存？'][k],
   [b.rule,'这三个分子都按局域共价键模型计数。沿核间轴重叠形成一个 σ 键，再看有几组侧向重叠。','乙烯和氮气都可以作为反例。区分 σ 键和 π 键要看轨道重叠方式。'][k],41)
 }
})

// P59 #2. Orthographic views of one fixed geometry. NH3 uses a 107°
// H–N–H angle, H2O uses 104.5°, and the four C–Cl vectors sum exactly to zero.
const rad=a=>Math.PI*a/180
const nh=Math.sqrt((1+2*Math.cos(rad(107)))/3),nw=Math.sqrt(1-nh*nh)
const geometry=[
 {formula:'NH₃',center:'N',end:'H',shape:'三角锥形',polar:true,
  pos:[0,1,2].map(i=>[nw*Math.sin(rad(120*i+22)),nw*Math.cos(rad(120*i+22)),-nh]),
  problem:'N 在三个 H 所成平面内吗？',fact:'N 在三个 H 所成平面之外',why:'沿三重轴看，N 的投影恰好在三角形中心。换向后能看出 N 与三个 H 不共面。三个 N—H 键的极性不能完全抵消。'},
 {formula:'CCl₄',center:'C',end:'Cl',shape:'正四面体形',polar:false,
  pos:[[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]].map(v=>v.map(a=>a/Math.sqrt(3))),
  problem:'能从正方形的投影断定四个 Cl 共面吗？',fact:'四个 Cl 占据正四面体顶点',why:'沿正四面体一对对边中点的连线看，四个 Cl 的投影组成正方形。实际四个 Cl 不共面，四个等价的 C—Cl 键对称分布。'},
 {formula:'H₂O',center:'O',end:'H',shape:'V 形',polar:true,
  pos:[-1,1].map(v=>[v*Math.sin(rad(52.25)),0,-Math.cos(rad(52.25))]),
  problem:'O 的投影与线段中点重合，O 本身也在中点吗？',fact:'O 偏离两个 H 的连线',why:'沿 H—O—H 角平分线看，三个原子的投影可共线。垂直分子平面观察，H—O—H 约为 104.5°，两条键的极性不能完全抵消。'},
 {formula:'CO₂',center:'C',end:'O',shape:'直线形',polar:false,
  pos:[[-1,0,0],[1,0,0]],problem:'从侧面斜看，C 还在两个 O 的中点吗？',fact:'C 位于两个 O 的连线中点',why:'两个 C=O 键等长、方向相反，O—C—O 为 180°。斜看投影长度会缩短，C 仍在中点。'}
]
function molecularProjection(i,k){
 const m=geometry[i],pitch=k?[77,68,90,0][i]:0,angle=k?[0,84,0,38][i]:0,scale=[135,155,151,161][i]
 function project([x,y,z]){
  const a=rad(pitch),b=rad(angle),X=x*Math.cos(b)+z*Math.sin(b),Z=-x*Math.sin(b)+z*Math.cos(b)
  return [232+X*scale,165-(k?[35,0,45,0][i]:0)+(y*Math.cos(a)-Z*Math.sin(a))*scale,y*Math.sin(a)+Z*Math.cos(a)]
 }
 const vertices=m.pos.map(project),center=project([0,0,0])
 let g=rect(4,5,456,330,paper)
 if(i===0||i===1)g+=each(vertices.length,a=>each(a,b=>seg(...vertices[a].slice(0,2),...vertices[b].slice(0,2),'#8da5b9',2,'6 6')))
 if(i===2&&k)g+=seg(...vertices[0].slice(0,2),...vertices[1].slice(0,2),'#8da5b9',2,'6 6')
 if(i===0&&k){
  const [x,y]=project([0,0,-nh])
  g+=seg(center[0],center[1],x,y,copper,3,'4 5')+dot(x,y,5,copper)
 }
 for(const [x,y,z] of vertices){
  const dy=i===3?5:0
  g+=seg(center[0],center[1]-dy,x,y-dy,ink,4)
  if(dy)g+=seg(center[0],center[1]+dy,x,y+dy,ink,4)
 }
 for(const [x,y,z]of vertices)g+=disk(x,y,23,m.end,blue,21)
 g+=disk(center[0],center[1],25,m.center,teal,24)
 return hit(1,k?0:1,k?'还原投影':'改变视角',!!k,g)
}
review({
 lesson:'422',page:59,also:[53,54,58],name:'讲评 · 一张平面投影能判断分子极性吗',
 keywords:'分子极性 空间结构 三角锥形 正四面体形 V形 直线形 NH3 CCl4 水 二氧化碳',
 tip:'点按左图切换观察方向。先比较中心原子和端原子的真实位置，再结合空间对称性判断极性。',
 question:'CCl₄ 的四个 Cl 能投影成正方形，为什么仍说它们占据正四面体的四个顶点？',
 guide:'同一空间结构在不同方向上的投影可不同。实际的 NH₃ 和 H₂O 为极性分子，CCl₄ 和 CO₂ 的等价键对称分布，分子不显极性。',
 groups:[group('原题中的分子',geometry.map(v=>v.formula),2),group('观察方向',['初始投影','换向核对'])],
 scene(i,k){
  const m=geometry[i],polar=m.polar
  const initial=['N 投影在三角形中心','四个 Cl 投影成正方形','三个原子的投影共线','三个原子的投影共线'][i]
  let art=molecularProjection(i,k)
  art+=badge(635,39,300,k?'换个方向看同一结构':'从一个方向看',blue,sky,21)
  art+=text(635,108,k?m.fact:initial,ink,21,620)
  art+=arrow(635,143,635,183,k?teal:copper,3.5)
  art+=rect(473,203,322,127,k?mint:sand,14)
  art+=lines(634,240,k?[m.shape,polar?'键的极性不能完全抵消':'键的极性相互抵消']:['投影隐藏了深度','还需核对三维位置'],k?teal:copper,22,49,650)
  return frame(m.formula+' 的投影与实际构型',59,'第 2 题',art,
   [['中心原子',m.center],['空间结构',k?m.shape:'待核对'],['分子极性',k?(polar?'极性':'非极性'):'待核对']],
   (k?m.fact+'。':'投影只保留两个方向的位置信息。')+'球的大小用于区分原子，不表示实际半径。'+(i<2||i===2&&k?'虚线为几何辅助线。':''),
   k?'结合三维构型，等价键的极性能完全抵消吗？':m.problem,m.why,58)
 }
})

// P70 #4 and P71 #7. Arrows point from electron-pair donor to acceptor.
// A coordinate bond is counted once in the product. [B(OH)4]− is a
// tetrahedral ion, not a list of three removable protons.
const donation=['中性配体','阴离子配体','金属离子','氨和 BF₃','硼酸和碱','对照产物']
const pairs=(x,y,n,ang=0,r=39)=>each(n,i=>{
 const a=rad(i*90+ang),u=Math.cos(a),v=Math.sin(a)
 return dot(x+r*u+6*v,y+r*v-6*u,4,teal)+dot(x+r*u-6*v,y+r*v+6*u,4,teal)
})
function donorDiagrams(k){
 let g=''
 const pairGroup=[[0,1],[2,3]]
 const symbols=['H₂O','NH₃','F⁻','CN⁻']
 const own=['O 有 2 对','N 有 1 对','F 有 4 对','C、N 各有 1 对']
 if(k<2){
  g+=each(2,j=>{
   const idx=pairGroup[k][j],x=199+402*j,y=146
   let s=rect(x-192,6,384,327,paper,14)+text(x,39,symbols[idx],ink,26,670)
   if(idx===0){
    s+=seg(x,y,x-82,y+66,ink,4)+seg(x,y,x+82,y+66,ink,4)
    s+=disk(x,y,27,'O',blue)+disk(x-82,y+66,21,'H',gray,20)+disk(x+82,y+66,21,'H',gray,20)
    s+=pairs(x,y,2,225,45)
   }else if(idx===1){
    for(const [dx,dy]of [[-99,0],[0,77],[99,0]])s+=seg(x,y,x+dx,y+dy,ink,4)+disk(x+dx,y+dy,21,'H',gray,20)
    s+=disk(x,y,27,'N',blue)+pairs(x,y,1,-90,43)
   }else{
    const w=j?125:75
    s+=path('M'+(x-w+14)+' 85 h-14 v122 h14',ink,3)+path('M'+(x+w-14)+' 85 h14 v122 h-14',ink,3)+text(x+w+17,77,'−',ink,26)
    if(j===0)s+=disk(x,y,27,'F',blue)+pairs(x,y,4,0,42)
    else s+=each(3,i=>seg(x-56,y+(i-1)*10,x+56,y+(i-1)*10,ink,3))+disk(x-56,y,27,'C',blue)+disk(x+56,y,27,'N',blue)+pairs(x-56,y,1,180,43)+pairs(x+56,y,1,0,43)
   }
   return s+badge(x,293,315,'孤电子对　'+own[idx],teal,mint)
  })
 }else{
  const atoms=['Fe²⁺','Cu²⁺','Zn²⁺','Ag⁺']
  g+=rect(5,6,790,327,paper)+text(400,38,'按本题的常见配位角色归类',ink,23,660)
  g+=text(156,92,'可提供电子对',teal,22,640)+text(644,92,'可接受电子对',blue,22,640)
  g+=each(4,j=>{
   const x=87+138*(j%2),y=151+82*Math.floor(j/2)
   return hit(0,j<2?0:1,symbols[j]+'的孤电子对',false,badge(x,y,124,symbols[j],teal,mint,25,66))+badge(488+x,y,124,atoms[j],blue,sky,25,66)
  })
  g+=arrow(313,193,487,193,copper,5,15)+text(400,154,'配位方向',copper,20)
  g+=text(400,303,'两栏分别列举角色，未逐行配对',gray,20)
 }
 return g
}
function donorBoron(k){
 if(k===5){
  let g=text(162,29,'配体提供电子对',teal,21,650)+text(408,29,'成键后',ink,21,650)+text(663,29,'总电荷',blue,21,650)
  g+=each(2,i=>{
   const y=102+i*111
   return hit(0,i+3,donation[i+3],false,rect(5,y-45,790,90,i?sky:mint,13)+text(162,y,i?'OH⁻ 的 O':'NH₃ 的 N',ink,24,640)+arrow(265,y,307,y,teal)+
    text(423,y,i?'[B(OH)₄]⁻':'H₃N→BF₃',ink,27,680)+text(663,y,i?'−1 → −1':'0 → 0',blue,24,650))
  })
  return g+badge(400,305,778,'B 周围都由 3 对成键电子变为 4 对，成键方向近似四面体',plum,lilac,22,54)
 }
 const acid=k===4
 let g=text(400,30,acid?'B(OH)₃ + OH⁻ → [B(OH)₄]⁻':'NH₃ + BF₃ → NH₃·BF₃',ink,28,660)
 g+=rect(5,64,260,193,mint)+rect(535,64,260,193,sky)
 g+=text(135,99,'提供孤电子对',teal,22,650)+text(665,99,'接受孤电子对',blue,22,650)
 if(acid){
  g+=text(113,174,'H—O',ink,31,670)+pairs(163,174,1,0,11)
  g+=path('M58 143 h-9 v62 h9 M186 143 h9 v62 h-9',ink,2.5)+text(210,135,'−',ink,26)
 }else g+=text(120,174,'H₃N',ink,34,670)+pairs(162,174,1,0,11)
 g+=text(665,174,acid?'B(OH)₃':'BF₃',ink,34,670)
 g+=arrow(209,174,acid?585:615,174,copper,5,16)
 g+=text(400,130,acid?'O → B':'N → B',copper,25,670)
 g+=text(400,224,'电子对来源示意',gray,19)
 g+=badge(400,303,776,acid?'1 mol B(OH)₃ 结合 1 mol OH⁻，形成 1 mol [B(OH)₄]⁻':'新形成 1 个 N—B 键，分子总电荷仍为 0',teal,mint,22,56)
 return g
}
review({
 lesson:'423',page:70,also:[71,64],name:'讲评 · 从孤电子对追到硼的配位数',
 keywords:'配位键 孤电子对 配体 中心离子 硼酸 一元酸 氨 三氟化硼',
 tip:'先从第 4 题各微粒中找电子对提供者和接受者。再看第 7 题，追踪氨和氢氧根提供的电子对指向哪个原子。',
 question:'硼酸的化学式里有三个 H，为什么按题设只消耗一份 OH⁻？',
 guide:'题中四种金属离子可接受孤电子对。另一题的 BF₃ 和 B(OH)₃ 中，B 均可接受一对电子。B(OH)₃ 结合 OH⁻ 生成 [B(OH)₄]⁻，按此反应为一元酸。',
 groups:[group('供体、受体与配位产物',donation,2)],
 scene(k){
  const titles=['找出中性分子的孤电子对','查看阴离子中的孤电子对','按配位角色归类','氨中的氮提供孤电子对','硼酸为什么是一元酸','两个产物中的硼各连几个原子']
  const notes=[
   '氧有两对孤电子对，氮有一对。配位时，水或氨可用其中一对与受体形成一根配位键。',
   '在常见的氰配合物中，CN⁻ 多以 C 端配位。图中列出两端的孤电子对，不表示两端必须同时参与配位。',
   '按这些粒子在常见配合物中的角色判断。Fe²⁺、Cu²⁺、Zn²⁺、Ag⁺ 可接受配体提供的孤电子对。',
   'BF₃ 中，B 周围原有三对成键电子。N 的一对孤电子参与形成 N—B 键。箭头只标明电子对的来源。',
   '在题给反应中，B(OH)₃ 接受 OH⁻ 上 O 提供的一对电子，形成四羟基合硼酸根。1 mol 硼酸消耗 1 mol OH⁻。',
   '两例中 B 最初都连三个原子，成键后都连四个。总电荷由反应物的总电荷决定。'
  ]
  const qs=['不带电的分子也能提供电子对吗？','负电荷能否直接告诉我们哪一端参与配位？','箭头从提供者出发，指向哪一类微粒？','H₃N→BF₃ 中箭头表示电荷转移吗？','怎样从反应计量关系确定酸的元数？','为什么两个产物中 B 都连四个原子，总电荷却不同？']
  const cap=['点表示孤电子，线表示共价键。图示只表达连接关系，不表示分子空间构型。',
   '方括号外标整个阴离子的电荷。图中孤电子对按路易斯结构标出。',
   '是否能形成某个具体配合物还取决于配体、金属离子和介质等条件。',
   '第 7 题的 NH₃·BF₃ 用配位箭头标出电子对来源。点只标参与成键的那一对电子。',
   'H₃BO₃ 写成 B(OH)₃，突出三个羟基。点只标出 OH⁻ 中参与成键的一对电子。',
   '按反应前后连接关系核对，配位键只计一次。'][k]
  const stats=[
   [['供体','H₂O、NH₃'],['提供电子对的原子','O、N'],['粒子总电荷','均为 0']],
   [['可作配体','F⁻、CN⁻'],['F⁻ 的孤电子对','4 对'],['CN⁻ 的孤电子对','2 对']],
   [['可作供体','4 种'],['可作受体','4 种'],['配位箭头','供体 → 受体']],
   [['提供原子','N'],['接受原子','B'],['新键','N—B']],
   [['接受原子','B'],['配位数变化','3 → 4'],['硼酸与 OH⁻','1 ∶ 1']],
   [['配位前','B 连 3 个原子'],['配位后','B 连 4 个原子'],['新键','N—B 或 O—B']]
  ][k]
  return frame(titles[k],k<3?70:71,k<3?'第 4 题':k===5?'第 7 题':'第 7 题（'+(k-2)+'）',k<3?donorDiagrams(k):donorBoron(k),stats,cap,qs[k],notes[k],64)
 }
})

// P77 #1, P78 #7 and P79 #9. Ordinal boiling trends from the textbook
// figure are deliberately not converted to spurious exact boiling points.
const heatSteps=['作用位置','断键能量','沸点次序','冰的升华','分摊能量','对照正文']
const hx=['HF','HCl','HBr','HI'],bondEnergy=[565,431,363,297]
function heatDiagram(k){
 if(k===0){
  let g=rect(5,4,790,332,paper)+text(400,37,'以相邻的两个 HF 分子为例',ink,23,640)
  g+=seg(117,153,274,153,teal,7)+seg(526,153,683,153,teal,7)+seg(274,153,526,153,copper,5,'8 10')
  g+=each(4,j=>disk([117,274,526,683][j],153,j%2?35:28,j%2?'F':'H',j%2?blue:gray,26))
  g+=text(194,92,'共价键',teal,22,650)+text(400,92,'氢键',copper,22,650)
  g+=hit(0,1,heatSteps[1],false,badge(201,268,345,'分子内　H—F',teal,mint,23,70))
  g+=hit(0,2,heatSteps[2],false,badge(599,268,345,'分子间　F···H',copper,sand,23,70))
  return g
 }
 if(k===1){
  let g=text(400,28,'H—X 键能 / (kJ·mol⁻¹)　　教材第 132 页',ink,22,620)
  g+=each(4,i=>{
   const y=83+55*i,w=bondEnergy[i]*.95
   return text(74,y,hx[i],ink,25,660)+rect(138,y-17,w,34,colors[i],6)+text(177+w,y,bondEnergy[i],colors[i],23,660)
  })
  return g+seg(138,55,138,276,ink,2)+text(400,314,'气态 HX 分子断开 H—X 键所需能量依次减小',teal,21,610)
 }
 if(k===2){
  let g=text(400,27,'左低右高　·　只比较顺序，间距不表示差值',gray,20)
  const order=[[3,2,1,0],[1,2,3,0]]
  g+=each(2,r=>{
   const y=100+r*112
   return text(78,y,r?'沸点':'键能',ink,24,660)+each(4,j=>{
    const i=order[r][j],x=215+165*j
    return badge(x,y,126,hx[i],colors[i],pales[i],24,65)+(j<3?text(x+82.5,y,'<',gray,26):'')
   })
  })
  return g+badge(400,306,776,'HCl → HBr → HI　　键能降低，沸点升高',copper,sand,23,55)
 }
 if(k===5){
  let g=text(400,27,'氢键作用能 / (kJ·mol⁻¹)　·　两组数据应分别使用',ink,21,640)
  const data=[['第 79 页 · 第 9 题','按升华热估算','(51 − 11) ÷ 2','≈ 20'],['第 77 页 · 正文','正文给出的数值','用于说明冰熔化','18.8']]
  g+=each(2,j=>{
   const x=202+396*j
   return rect(x-191,61,382,209,pales[j],13)+text(x,91,data[j][0],colors[j],22,650)+text(x,137,data[j][1],ink,21)+text(x,177,data[j][2],gray,20)+text(x,228,data[j][3],colors[j],31,710)
  })
  return g+text(400,307,'题中升华热与正文熔化热对应不同的物态变化',ink,21)
 }
 let g=text(400,27,'第 9 题　·　取 1 mol 理想冰晶体',ink,23,640)
 const unit=720/51,v=11*unit,h=20*unit
 g+=rect(40,66,720,59,sky,9)+text(400,95,'升华吸热 51 kJ',blue,25,660)+arrow(400,135,400,168,gray,3)
 g+=rect(40,178,v,62,sand,8)+text(40+v/2,209,'11 kJ',copper,23,660)
 g+=each(k===3?1:2,i=>rect(40+v+i*h,178,k===3?h*2:h,62,mint,8,teal,1.5)+text(40+v+(k===3?1:i+.5)*h,209,k===3?'51 − 11 = 40 kJ':'20 kJ',teal,24,670))
 g+=text(40+v/2,270,'范德华力',copper,20,630)+text(40+v+h,270,k===3?'按题设归于氢键的部分':'分给 2 mol 氢键',teal,20,640)
 g+=text(400,318,k===3?'图中条长按题设能量比例绘制':'每个水分子参与 4 条氢键，每条由 2 个分子共享',ink,20)
 return g
}
review({
 lesson:'424',page:77,also:[78,79,132],name:'讲评 · 断键、沸腾和升华分别要看什么',
 keywords:'卤化氢 热稳定性 分子间作用力 键能 沸点 氢键 升华热 范德华力 冰',
 tip:'比较 HCl、HBr、HI 的键能和沸点顺序，再用冰升华的能量条核对每摩尔氢键的估算过程。',
 question:'从 HCl 到 HI，分子热稳定性逐渐降低，为什么沸点反而逐渐升高？',
 guide:'分子热稳定性的比较要考虑分子内 H—X 键。沸腾和升华主要克服分子间作用。第 79 页题设估得氢键作用能约 20 kJ·mol⁻¹，正文另给 18.8 kJ·mol⁻¹。',
 groups:[group('按过程选择证据',heatSteps,2)],
 scene(k){
  const title=['同一张图里的两类作用','热稳定性与 H—X 键能','比较键能和沸点的次序','冰升华时怎样分配能量','由每摩尔冰换到每摩尔氢键','辨别题设估算与正文数据'][k]
  const stats=[
   [['实线','共价键'],['虚线','分子间氢键'],['另有作用','范德华力']],
   [['键能最大','H—F'],['键能最小','H—I'],['分子热稳定性','HF 最强']],
   [['沸点最低','HCl'],['沸点最高','HF'],['HF 分子间','有氢键']],
   [['升华吸热','51 kJ'],['范德华力部分','11 kJ'],['氢键部分','40 kJ']],
   [['1 mol 冰含有','2 mol 氢键'],['分摊','40 kJ ÷ 2 mol'],['估算作用能','20 kJ·mol⁻¹']],
   [['原题估算','约 20 kJ·mol⁻¹'],['正文列值','18.8 kJ·mol⁻¹']]
  ][k]
  const cap=[
   '按本册分类，分子间作用力包括范德华力和分子间氢键等。这里只画出一条分子间氢键。',
   '第 1 题第（3）项讨论卤化氢分子的热稳定性。条长按附录中的键能数值绘制。',
   '沸点次序取自第 78 页第 7 题图。HCl、HBr、HI 分子间的色散力依次增强，HF 分子间还存在较强的氢键。',
   '按题目给出的近似分项，升华时克服分子间作用。水分子中的 O—H 共价键保留。',
   '对理想冰晶体忽略表面与缺陷。每摩尔水分子对应 2 mol 氢键，因此要把 40 kJ 除以 2 mol。',
   '第 9 题由题设作近似估算。正文另用 18.8 kJ·mol⁻¹ 讨论熔化时氢键的变化，不能混用这两组数据。'
  ][k]
  const qs=['HF 沸腾和一个 HF 分子解离，分别涉及图中的哪种作用？','为什么不能把热稳定性降低归因于分子间作用减弱？','把 HCl、HBr、HI 的顺序并排看，哪一行反过来了？','第 9 题给出的 11 kJ 应从哪一项里扣除？','每个分子周围有四个相邻分子，为什么最后除以二？','第 77 页的正文讨论熔化，第 79 页原题讨论什么过程？']
  const note=[
   '通常沸腾主要克服分子间作用。若气态 HF 解离为两个原子，就要断开 H—F 共价键。',
   '这四种卤化氢中，H—X 键能依次减小，分子热稳定性减弱。比较同类分子时，先指出变化中涉及的作用位置。',
   'HCl 到 HI 的键能减小，沸点却升高。HF 偏高还需考虑分子间氢键。两种趋势反映的作用不同。',
   '1 mol 冰升华吸收 51 kJ。按题设，其中 11 kJ 对应范德华力，剩下的 40 kJ 才用来估算氢键作用能。',
   '从水分子两端各数一次会重复。1 mol 冰中氢键为 1 mol × 4 ÷ 2 = 2 mol，故估值得 40 kJ ÷ 2 mol。',
   '第 9 题用冰到水蒸气的升华热。正文讨论冰到液态水的熔化，液态水仍有氢键。题设的能量分项是简化模型。'
  ][k]
  return frame(title,k<2?77:k===2?78:79,['第 1 题（1）','第 1 题（3）','第 7 题','第 9 题（2）','第 9 题','第 9 题（2）'][k],
   heatDiagram(k),stats,cap,qs[k],note,[undefined,132,132,77,77,77][k])
 }
})

// P97 #5. Cube projection for sharing, then a true square section through
// the five centres, with r = a / (2√2). Contact is along AC, not AB.
const cuSteps=['顶点均摊','面心均摊','取一个面','沿 AC 数半径','求 AB','核验单位']
function copperCube(k){
 const xy=([x,y,z])=>[51+x*194+z*113,103+y*194-z*60]
 const v=Array.from({length:8},(_,j)=>[j&1,(j>>1)&1,(j>>2)&1])
 const face=[[.5,.5,0],[.5,.5,1],[.5,0,.5],[.5,1,.5],[0,.5,.5],[1,.5,.5]]
 let g=rect(5,4,404,332,paper)
 v.forEach((p,i)=>{
  for(const d of [1,2,4])if(!(i&d)){
   const hidden=i===6||i+d===6
   g+=seg(...xy(p),...xy(v[i+d]),hidden?'#8199ac':gray,2.6,hidden?'7 6':'')
  }
 })
 for(const [j,points] of [v,face].entries()){
  const on=j===k
  g+=hit(0,j,cuSteps[j],on,points.map(p=>dot(...xy(p),on?15:11,on?colors[j]:white,colors[j],2.6)).join(''))
 }
 return g
}
function copperFace(k){
 const a=174,r=a/(2*Math.SQRT2),x=119,y=83,u=x+a,v=y+a
 let g=rect(5,4,404,332,paper)
 for(const [X,Y]of [[x,y],[u,y],[x,v],[u,v]])g+=dot(X,Y,r,mint,teal,2.2)
 g+=dot(x+a/2,y+a/2,r,sky,blue,2.2)+rect(x,y,a,a,'none',0,gray,2.4)
 g+=seg(x,y,u,y,k>=4?plum:gray,4)
 for(const [X,Y,z]of [[x-16,y-16,'A'],[u+16,y-16,'B'],[u+16,v+16,'C']])g+=text(X,Y,z,ink,23,700)
 if(k>=3){
  g+=seg(x,y,u,v,copper,4)
  for(let j=0;j<=4;j++){
   const d=a*j/4
   g+=dot(x+d,y+d,4.3,j%2?white:copper,copper,2)
   if(j<4)g+=text(x+d+a/8+11,y+d+a/8-10,'r',copper,20,680)
  }
 }
 if(k>=4)g+=text(206,56,'a',plum,23,680)+path('M'+(u-15)+' '+y+' v15 h15',plum,2.5)
 return hit(0,k===2?3:4,k===2?'显示面上相切方向':'由对角线推算棱长',k===4,g)
}
review({
 lesson:'431',page:97,also:[96],name:'讲评 · 从铜原子半径推出晶胞棱长',
 keywords:'铜晶胞 面心立方 原子半径 均摊法 晶胞棱长 面对角线 紧密堆积',
 tip:'先核对顶点与面心的共享数。再取正面，沿 AC 标出四段半径，由直角三角形求 AB。',
 question:'为什么不能把铜晶胞棱长 AB 直接写成铜原子直径？',
 guide:'铜的面心立方常规晶胞含 8 × 1/8 + 6 × 1/2 = 4 个铜原子。面上沿 AC 相切，√2 a = 4r。代入 r = 1.29 × 10⁻¹⁰ m，得 a ≈ 3.65 × 10⁻¹⁰ m。',
 groups:[group('由位置到长度',cuSteps,2)],
 scene(k){
  const title=['八个顶点怎样分摊','补上六个面心','正对图（b）中的一个面','标出 AC 上相切的三个球','用直角三角形求棱长','用数量级和单位核验'][k]
  const explain=[
   ['顶点由 8 个晶胞共享','8 × 1/8 = 1','面心留到下一步'],
   ['面心由 2 个晶胞共享','6 × 1/2 = 3','全晶胞共 1 + 3 = 4 个'],
   ['AB 是晶胞的棱','相邻顶点球有空隙','面心球与四个顶点球相切'],
   ['沿 AC 经过三个球心','r + 2r + r = 4r','相切点用空心圆标出'],
   ['AB = BC = a','AC = √2 a = 4r','a = 2√2 r'],
   ['r = 1.29 × 10⁻¹⁰ m','a ≈ 3.65 × 10⁻¹⁰ m','即 0.365 nm，约 365 pm']
  ][k]
  let art=k<2?copperCube(k):copperFace(k)
  art+=badge(610,39,350,k<2?'图（a）　晶胞位置示意':'图（b）　球心所在截面',blue,sky,21)
  art+=text(610,108,explain[0],ink,23,630)+badge(610,175,361,explain[1],teal,mint,24,65)+text(610,249,explain[2],ink,22,620)
  art+=text(610,307,k<2?'小球只标位置，未按半径绘制':'按等径硬球相切模型绘制',gray,19)
  const stats=[
   [['顶点位置','8 个'],['每处贡献','1/8 个'],['顶点合计','1 个 Cu']],
   [['顶点贡献','1 个 Cu'],['面心贡献','3 个 Cu'],['每个晶胞','4 个 Cu']],
   [['棱','AB'],['面对角线','AC'],['相切方向','沿 AC']],
   [['顶点球各贡献','r'],['面心球贡献','2r'],['面对角线','4r']],
   [['两条直角边','a、a'],['斜边','√2 a'],['棱长','2√2 r']],
   [['半径','129 pm'],['面对角线','516 pm'],['棱长','约 365 pm']]
  ][k]
  const cap=['图中实心点标出 8 个顶点。立方体三个方向各有两个相邻晶胞共享同一顶点。',
   '实心点改为面心。一个面只由两侧的两个晶胞共享，六个面合计贡献三个铜原子。',
   '图（b）截取一个正方形面。顶点球相邻但不相切，面对角线穿过面心球的球心。',
   'A、C 都是顶点球的球心。每端只取一个半径，经过面心球的部分取一个直径。',
   '三角形 ABC 在 B 处为直角。用 AC² = AB² + BC² 连接相切距离与晶胞棱长。',
   '题给半径保留三位有效数字。棱长大于原子直径 258 pm，小于面对角线 516 pm，符合图中的几何关系。'][k]
  const q=['顶点处画了八个球，为什么不能按八个原子计？','顶点和面心共享的晶胞数一样吗？','AB 和 AC 的方向，哪一条能直接用相切条件？','为什么三个球排在一起只算四段半径？','如何把线段 AC 转换为线段 AB？','若把 AB 算成 258 pm，哪一步出了问题？'][k]
  const note=['将同一顶点周围的空间沿三个互相垂直的平面划分，可分给 2 × 2 × 2 个晶胞。',
   '顶点分给八个晶胞，一个面心分给两个晶胞。两部分相加得到四个铜原子。',
   '沿 AC，顶点球与面心球相切。沿 AB，两个顶点球之间有间隙。',
   '两端各取一个半径，中间取一个直径。AC 从第一个球的中心量到第三个球的中心。',
   '正方形的对角线是边长的 √2 倍。因此 a = 4r ÷ √2 = 2√2 r。',
   '258 pm 是相切两球的球心距，在题图中为 AC 的一半。AB 约为该距离的 √2 倍。'][k]
  return frame(title,97,'第 5 题（'+(k<2?1:2)+'）',art,stats,cap,q,note,k<2?96:undefined)
 }
})

// P110 #4 and P71 #6. This diagram depicts drift in the interior of a
// sample, not an electrolytic cell or a time-resolved molecular trajectory.
const conductors=['固态 NaCl','熔融 NaCl','NaCl 溶液','铜导线']
const fields=['向右','向左']
function carriers(i,k){
 const direction=k?-1:1,solid=i===0,metal=i===3
 let g=hit(1,1-k,'反转外电场方向',!!k,rect(6,5,788,54,sky,10)+text(120,32,k?'低电势':'高电势',blue,21,660)+text(680,32,k?'高电势':'低电势',blue,21,660)+
   text(279,32,'电场',blue,21,650)+arrow(439-105*direction,32,439+105*direction,32,blue,4,15))
 g+=rect(6,72,499,263,i===2?'#eaf6fb':paper,14)
 const offsets=[[-12,-4],[8,5],[10,-12],[-13,7],[17,6],[-7,-15],[-5,13],[8,-5],[-13,4],[13,-3],[0,-7],[-6,8]]
 const liquids=[1,0,1,0,0,1,1,0,1,0,0,1]
 g+=each(12,j=>{
  const u=j%4,v=Math.floor(j/4),x=79+118*u,y=124+v*78
  if(metal){
   const z=x+(j%2?12:-12)
   return disk(x,y-13,19,'+',copper,21)+disk(z,y+20,12,'−',blue,18)+arrow(z-direction*16,y+20,z-direction*48,y+20,blue,3,9)
  }
  const plus=solid?(u+v)%2===0:liquids[j],c=plus?teal:plum,dir=(plus?1:-1)*direction
  const [dx,dy]=solid?[0,0]:offsets[j],X=x+dx*.45,Y=y+dy*.7
  return (i===2?dot(X,Y,29,white,'#8abae2',2):'')+disk(X,Y,25,plus?'Na⁺':'Cl⁻',c,19)+(solid?'':arrow(X+dir*31,Y,X+dir*50,Y,c,3.3,9))
 })
 g+=rect(519,72,275,263,paper,14)+text(656,106,metal?'金属中的载流子':'离子在电场中的行为',ink,21,660)
 const move=d=>d>0?'向右':'向左'
 const labels=metal?['金属正离子实','自由电子']:['Na⁺','Cl⁻']
 const shifts=solid?['位置受束缚','位置受束缚']:metal?['位置受束缚',move(-direction)+'漂移']:[move(direction)+'迁移',move(-direction)+'迁移']
 g+=each(2,r=>{
  const c=metal?[copper,blue][r]:[teal,plum][r]
  return text(656,155+101*r,labels[r],c,22,660)+badge(656,194+101*r,224,shifts[r],ink,white,21)
 })
 return g
}
review({
 lesson:'432',page:110,also:[111,71],name:'讲评 · 固体、熔体与溶液中谁在导电',
 keywords:'离子晶体 氯化钠 熔融 水溶液 导电 自由电子 金属晶体 碱金属 卤素',
 tip:'以 NaCl 为例比较固态、熔融态与水溶液。点电场箭头反转方向，追踪离子与铜中电子的漂移。',
 question:'NaCl 固体中已有带电粒子，为什么熔化后才容易导电？',
 guide:'晶格中的离子在通常条件下难以作长程定向迁移。熔体与溶液中的阴阳离子均能迁移并贡献电流。铜主要由自由电子导电。',
 groups:[group('比较材料与状态',conductors,2),group('外电场方向',fields)],
 scene(i,k){
  const right=k?'向左':'向右',left=k?'向右':'向左'
  const title=['离子存在，但位置受束缚','熔化后两种离子均可迁移','水合离子在溶液中迁移','对照铜中的电子漂移'][i]
  const cap=[
   '以常温、普通 NaCl 晶体为例。图为晶格局部，略去热振动与晶体缺陷。通常导电性很差。',
   '以熔融 NaCl 为例。箭头表示离子在电场中的平均迁移方向，未按实际速率绘制。',
   '以 NaCl 水溶液为例。浅蓝圈示意水合，略去水分子及电极过程。箭头表示平均迁移方向。',
   '用简化的自由电子模型对照。固定位置的正号表示金属正离子实，负号表示自由电子，箭头标平均漂移方向。'
  ][i]
  const q=['固体中有没有 Na⁺ 和 Cl⁻？哪一个条件尚未具备？','两种离子运动方向相反，电流会相互抵消吗？','水中和熔体中都能迁移的主要载流子是什么？','金属里的电子怎样移动？与约定电流方向相同吗？'][i]
  const note=['晶体中离子主要在平衡位置附近振动，通常难以自由迁移。这里讨论常温情形，实际晶体仍可能有微弱的缺陷导电。',
   'Na⁺ '+right+'迁移，Cl⁻ '+left+'迁移。负电荷运动贡献的电流与其运动方向相反，所以两者都贡献'+right+'的电流。',
   '两者中都有可迁移的 Na⁺ 和 Cl⁻。溶液中的离子有水合作用，不能据此判断溶液和熔体的电导率相同。',
   '电子带负电，平均漂移方向与电场相反。此时自由电子'+left+'漂移，约定电流'+right+'。'][i]
  return frame(title,i===3?71:110,i===3?'第 6 题':'第 4 题',carriers(i,k),
   [['比较对象',conductors[i]],['主要载流子',i===0?'离子难迁移':i===3?'自由电子':'Na⁺、Cl⁻'],['约定电流方向',i===0?'忽略微弱电流':right]],cap,q,note,i===3?110:71)
 }
})

// P120 #3. Match each row in the textbook's comparison table with a
// reason for its use. Sketches illustrate only the feature under discussion.
const families=['液晶','纳米材料','超分子']
const examples=['液晶显示器','胶体金标记','冠醚与钾离子']
function familySketch(i,k){
 let g=rect(222,6,571,328,paper,13)
 if(i===0){
  g+=text(508,31,k?'外电场改变分子取向':'局部放大的分子长轴取向',blue,22,670)
  g+=each(24,j=>{
   const r=Math.floor(j/8),a=rad(k?(-4+2*(j%5)):(22+7*Math.sin(j*1.7)))
   const x=283+j%8*63+9*Math.cos(j*4.5),y=85+55*r+6*Math.sin(j*5)
   const dx=16*Math.sin(a),dy=16*Math.cos(a)
   return seg(x-dx,y-dy,x+dx,y+dy,j%5?teal:blue,11)
  })
  if(k)g+=arrow(749,61,749,221,plum,4,13)+text(749,248,'E',plum,20,680)
  g+=text(502,280,k?'选用能随电场改变取向的液晶':'分子长轴有择优取向，位置可以改变',ink,22,620)
  g+=text(502,313,k?'借助偏振片控制显示单元明暗':'能流动，光学性质可有各向异性',teal,21,620)
 }else if(i===1){
  g+=text(508,31,k?'以表面结合蛋白质的胶体金为例':'颗粒尺寸与表面原子占比',blue,22,670)
  if(k){
   g+=each(3,j=>{
    const x=335+174*j,y=154
    return dot(x,y,42,'#f5cf65',copper,2.5)+text(x,y,'Au',copper,24,680)+each(5,t=>{
     const a=2*t*Math.PI/5-1.56,u=Math.cos(a),v=Math.sin(a),X=x+u*65,Y=y+v*65
     return seg(x+42*u,y+42*v,X,Y,plum,6)+seg(X,Y,X+u*14+v*12,Y+v*14-u*12,plum,6)+seg(X,Y,X+u*14-v*12,Y+v*14+u*12,plum,6)
    })
   })
  }else{
   g+=each(2,j=>{
    const n=j?3:7,x=j?624:373
    return each(n*n,u=>{
     const a=u%n,b=Math.floor(u/n)
     return dot(x+(a-n/2+.5)*24,151+(b-n/2+.5)*24,10.5,a*b===0||a===n-1||b===n-1?copper:'#c6d4dc')
    })
   })+arrow(488,151,546,151,gray)
  }
  g+=text(507,278,k?'胶体金能与特定蛋白质结合':'橙色表示边界位置，二维示意',ink,22,610)+text(507,313,k?'用作快速免疫检测中的标记物':'同类同形颗粒越小，表面原子占比越高',teal,21,610)
 }else{
  g+=text(508,31,k?'结合 K⁺ 后有助于离子进入有机相':'冠醚的含氧空腔可识别离子',blue,22,665)
  const cx=k?425:502,cy=151
  const coords=Array.from({length:6},(_,j)=>[cx+90*Math.sin(j*Math.PI/3),cy-90*Math.cos(j*Math.PI/3)])
  g+=dot(cx,cy,90,'none',plum,6)
  g+=coords.map(([x,y])=>seg(x,y,cx,cy,gray,2,'5 5')+disk(x,y,16,'O',plum,18)).join('')
  g+=disk(cx,cy,38,'K⁺',teal,27)
  if(k)g+=arrow(568,151,660,151,blue,4)+text(613,114,'相转移',blue,19,650)+badge(719,151,103,'有机相',blue,sky,21,62)
  g+=text(507,278,k?'冠醚结合 K⁺，MnO₄⁻ 随之转移':'环只标出六个氧，虚线示意相互作用',ink,22,610)+text(507,313,k?'有助于两相中的反应物接触':'空腔大小与结合位点影响选择性',teal,21,610)
 }
 return g
}
review({
 lesson:'433',page:120,also:[114,115,116,117,118],name:'讲评 · 从微观特征推到材料用途',
 keywords:'液晶 纳米材料 超分子 各向异性 胶体金 冠醚 分子识别 相转移催化',
 tip:'按原题表格依次选择液晶、纳米材料、超分子。先讲微观特征，再把每项用途指回相应结构。',
 question:'三个例子中，哪些性质分别与分子取向、颗粒尺寸和主客体识别有关？',
 guide:'液晶的取向可响应电场，胶体金可借表面结合蛋白质作为标记，冠醚可选择性结合阳离子。根据每个实例的结构和使用条件作解释。',
 groups:[group('原表的三行',families),group('讲评顺序',['微观特征','联系用途'])],
 scene(i,k){
  let g=each(3,j=>{
   const y=59+j*111,on=j===i
   return hit(0,j,families[j],on,rect(5,y-50,204,99,on?colors[j]:paper,11,on?colors[j]:edge,1.8)+text(107,y-16,families[j],on?white:ink,22,670)+text(107,y+19,k?examples[j]:['看取向','看尺寸','看识别'][j],on?white:gray,19))
  })
  g+=familySketch(i,k)
  const cap=[
   ['以棒状分子形成的向列相为例。图中线段表示分子长轴，局部存在取向有序性。','以教材介绍的扭转型液晶显示器为例。箭头 E 标电场方向，只示意液晶层内部。'],
   ['用同样大小的点比较两种方形截面。二维边界点只作类比，不给出真实三维颗粒的表面原子数。','黄色圆表示金颗粒，紫色 Y 表示表面结合的抗体，颜色为图例。识别目标的选择性来自抗体。'],
   ['以冠醚和 K⁺ 形成的聚集体为例。环只表示空腔和含氧位点，选择性还受溶剂等条件影响。','按第 118 页示例，冠醚主要结合 K⁺，与之配对的 MnO₄⁻ 也能进入有机相。']
  ][i][k]
  const qs=[['为什么说液晶既有流动性又能表现各向异性？','电场怎样把分子排列的变化转化为画面的明暗？'],
   ['小方块中有几个点位于边界？与大方块相比，占比怎样变化？','检测时负责识别目标的是金颗粒还是表面的抗体？'],
   ['离子与空腔大小相近，为什么还要看氧原子的位置？','原题表格的用途栏，可以怎样把离子识别和催化联系起来？']][i][k]
  const notes=[
   ['向列相的分子长轴有择优取向，分子位置仍能改变，因此可流动，折射率又可能随方向而变。','在教材所举显示方式中，外电场改变液晶的取向分布，使偏振光通过后方偏振片的强度发生变化。'],
   ['小图边界点为 8/9，大图为 24/49。可用来解释尺寸减小后表面效应更显著的趋势。','抗体识别相应抗原。金颗粒作为显色标记，便于观察结合后的信号。具体检测须结合相应的对照。'],
   ['空腔和多个氧原子的空间分布影响冠醚与阳离子的相互作用。尺寸匹配只是影响结合的一个因素。','在高锰酸钾参与的两相反应中，冠醚可借助对 K⁺ 的结合促进相转移，使反应物更容易接触。']
  ][i][k]
  return frame(families[i]+'的'+(k?'应用实例':'微观特征'),120,'第 3 题',g,
   [['原表分类',families[i]],['观察依据',['分子取向','颗粒表面','空腔与位点'][i]],[k?'应用实例':'性质',k?examples[i]:['各向异性','表面效应','选择性结合'][i]]],
   cap,qs,notes,[114,k?116:115,118][i])
 }
})
