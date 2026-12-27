// 选择性必修 3. All references are printed pages. Each illustration has its own
// boundary note and a textbook link. Controls also drive the vector exporter.
import {registerPanel,frame,group,txt,lines,rect,circle,path,line,arrow,pill,disc,strip,each,
 ink,muted,edge,pale,white,jade,mint,blue,ice,plum,lilac,amber,sand,colors,fills} from './extraHistory'
import {three} from './teacherPanels'
export const extras=[]

// Keep the index beside the printed page, so the isolated metadata builder
// can check each source pair against the appropriate topic in cards.json.
function topic(slug,lesson,index,page,name,keywords,tip,steps,paint){
 const labels=steps.map(s=>s[0]),also=[...new Set(steps.map(s=>s[5]||page))].filter(p=>p!==page)
 registerPanel({slug,name,lesson,page,also,keywords,tip,
  groups:[group('结构与证据',labels,[3,5,6].includes(labels.length)?3:2)],
  scene(i){
   const [,title,caption,question,note,ref=page,source='教学图解']=steps[i]
   const [art,stats]=paint(i)
   return frame(title,source,art+strip(labels,i,283,62,labels.length>5?19:21),stats,caption,question,note,ref)
  }
 },extras)
}
function bond(p,q,n=1,c=ink,from=0,to=0,sw=3,space=8){
 const [x,y]=p,[u,v]=q,d=Math.hypot(u-x,v-y),dx=(u-x)/d,dy=(v-y)/d
 return each(n,i=>{
  const offset=(i-(n-1)/2)*space
  return line(x+dx*from-dy*offset,y+dy*from+dx*offset,u-dx*to-dy*offset,v-dy*to+dx*offset,c,sw)
 })
}
function cycle(x,y,r,turn=0,n=6,aromatic=true,c=ink,sw=3.3){
 const pt=(j,f=1)=>[x+f*r*Math.cos(turn+j*2*Math.PI/n),y+f*r*Math.sin(turn+j*2*Math.PI/n)]
 const art=each(n,j=>line(...pt(j),...pt(j+1),c,sw)+
  (aromatic&&j%2===0?line(...pt(j,.78),...pt(j+1,.78),c,sw*.81):''))
 return {pt,art}
}
const bar=(t,i=0,y=213,s=22)=>rect(10,y-25,760,50,fills[i],12)+txt(390,y,t,colors[i],s,650)
const atom=(x,y,t,c=ink,s=24)=>txt(x,y,t,c,s,650)
const numbered='①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯'

// Textbook p5, in the same four-by-four order as the discovery exercise.
// The two branched chains and the rings are deliberately drawn in line notation.
function sample(x,y,j,c){
 const labels=['CH₄','','CH₂=CH₂','','HC≡CH','CH₃C≡CH','CH₃Cl','CH₃CH₂Br','CH₃OH','CH₃CH₂OH','CH₃COOH','CH₃COOC₂H₅']
 if(j===1||j===3){
  const a=[x-40,y+14],b=[x-13,y-2],d=[x+14,y+14],e=[x+41,y-2]
  return bond(a,b,1,c)+bond(b,d,j===3?2:1,c,0,0,2.8,6.4)+bond(d,e,1,c)+line(...b,x-13,y-19,c)
 }
 if(j<12)return txt(x,y,labels[j],c,j===11?20:22,640)
 const r=cycle(x-(j===13?12:0),y,20,j===14?-Math.PI/2:0,j===14?5:6,j<14,c,2.45)
 return r.art+(j===13?line(...r.pt(0),x+35,y,c,2.7):'')
}
topic('sixteen','511',5,5,'同一组分子的三种分类',
 '有机化合物 分类 元素组成 碳骨架 官能团 烃 烃的衍生物 链烃 环烃 脂环烃 芳香烃',
 '用下方按钮切换分类角度。16 个编号固定不动，追踪同一种物质如何在不同判断依据下归入不同类别。',
 [
  ['组成','先找碳和氢以外的元素','按原页编号重画。②④及末行用键线式，线端和折点是碳，省去碳上的氢。图中颜色对应上方类别。','甲苯有一个支链，为什么仍和甲烷同属烃？','看组成，①至⑥、⑬至⑯都只有 C 和 H。⑦至⑫还含有 Cl、Br 或 O，在本组中均为烃的衍生物。',5,'交流研讨 · 改绘'],
  ['骨架','换成碳骨架来分组','有无碳环是这里的分类标准。甲烷只有一个碳，和其他无环分子同列。','异戊烷的支链能否算一个环？','不能。②有支链，没有闭合的碳环。末行各有一个碳环，即使⑭还连着甲基，也归入环状。'],
  ['链烃','只看六种链烃','灰色编号留作对照。烷烃、烯烃和炔烃的分类在此限定为只含 C、H 的无环分子。','④ 中两个相邻的碳只连了一次，还是共用两对电子？','两条平行线表示一个碳碳双键，④与③都是烯烃。⑤⑥各有一个三键，属于炔烃。①②是烷烃。',6,'图 1-1-5 · 分类'],
  ['环烃','有环还要看有没有苯环','本组以有无苯环区分芳香烃和脂环烃。环内交替单双键是苯环的一种表示方法。','⑬、⑯都是六元环，能按边数区分吗？','⑬是苯，⑯是环己烷。后者环上均为单键。⑭含苯环，而⑮和⑯都属于脂环烃。',6,'图 1-1-5 · 分类'],
  ['衍生物','再按官能团区分衍生物','突出⑦至⑫。羧基和酯基分别整体辨认，不能看到氧就归入醇。','⑩、⑪都能看见 OH，为什么要分开？','⑩的羟基直接连在饱和碳上。⑪中的 OH 属于羧基。⑫的 —C(=O)—O— 连着两个碳基团，是酯基。',6,'图 1-1-5 · 分类']
 ],i=>{
  const [names,idx]=[
   [['烃','烃的衍生物'],'0000001111110000'],
   [['无环','有碳环'],'0000000000001111'],
   [['烷烃','烯烃','炔烃'],'001122----------'],
   [['芳香烃','脂环烃'],'------------0011'],
   [['卤代烃','醇','羧酸','酯'],'------001123----']
  ][i]
  let art=names.map((name,n)=>{
   const x=780*(n+.5)/names.length
   return rect(x-83,2,166,34,colors[n],8)+txt(x,19,name,white,20,640)
  }).join('')
  art+=each(16,j=>{
   const n=idx[j],active=n!=='-',c=active?colors[n]:'#718599',x=5+195*(j%4),y=65+52*Math.floor(j/4)
   return rect(x,y-24,185,48,active?fills[n]:pale,9)+txt(x+22,y,numbered[j],c,21,650)+sample(x+110,y,j,c)
  })
  return [art,names.map((s,k)=>[s,idx.split(String(k)).length-1+' 种'])]
 })

topic('pentanenames','511',14,10,'同是戊烷，名称怎样对应',
 '系统命名法 习惯命名法 IUPAC CCS 正戊烷 异戊烷 新戊烷 甲基丁烷 二甲基丙烷',
 '看 1892 年命名规则的由来，再比较三种 C₅H₁₂。蓝色是选定的最长碳链，橙色是甲基支链。',
 [
  ['命名由来','为什么需要统一命名','教材资料在线梳理国际命名法和我国系统命名法的关系。图中三条碳骨架都含五个碳。','单看 C₅H₁₂，能知道分子有没有支链吗？','不能。1892 年日内瓦会议制定国际命名法，后来经国际纯粹与应用化学联合会修订。中国化学会结合汉字特点制定了相应规则。',10,'资料在线 · 归纳'],
  ['正戊烷','五个碳在同一条主链上','圆内为碳原子或带氢的碳基团，圆外数字标出所选主链的编号。','名称中“正”说明什么？','正戊烷是这里的习惯名称，其五个碳可连续排成一条链，没有甲基支链，系统名称为戊烷。'],
  ['异戊烷','四碳主链上有一个甲基','从离支链较近的一端开始编号，选择一条等价的最长链示意。','为什么不叫 3-甲基丁烷？','反向编号会把支链位置从 2 改为 3。本例取较小的位次 2，系统名称为 2-甲基丁烷。'],
  ['新戊烷','两条甲基支链连在同一碳上','绿色习惯名对应蓝色主链上的两个橙色甲基。交叉处的碳是与四个甲基相连的一个碳原子。','中心碳还能连接氢吗？','中心碳已有四个碳碳单键，不再连氢。任取两个甲基经中心碳可成三碳主链，其余为两个 2 位甲基。']
 ],k=>{
  const names=['正戊烷','异戊烷','新戊烷'],sys=['戊烷','2-甲基丁烷','2,2-二甲基丙烷']
  let a=''
  if(!k){
   const names2=['1892 年 · 日内瓦','IUPAC','中国化学会 · CCS']
   a+=each(3,i=>{
    const x=130+i*260
    return pill(x,28,238,names2[i],i,20)+txt(x,79,['国际命名法','修订与规范','结合汉字特点'][i],ink,21)+(i<2?arrow(x+117,74,x+139,74,muted,2.5):'')
   })
   a+=line(32,112,748,112,edge,2)
   a+=each(3,i=>{
    const n=5-i,x=j=>130+260*i+43*(j-(n-1)/2),y=j=>169+(i===2?0:j%2?-12:12)
    return each(n-1,j=>line(x(j),y(j),x(j+1),y(j+1),blue,4))+
     each(i,j=>line(x(1),y(1),x(1),j?201:i===1?127:135,amber,4))+txt(130+i*260,226,names[i],jade,21)
   })
  }else{
   const n=6-k,x=j=>255+(j-(n-1)/2)*96,y=k===2?143:118
   a+=each(n-1,j=>line(x(j),y,x(j+1),y,blue,4))
   a+=each(k-1,j=>{
    const v=y+(j?88:-88)
    return line(x(1),y,x(1),v,amber,4)+disc(x(1),v,29,'CH₃',amber,21)
   })
   a+=each(n,j=>{
    const val=k>1&&j===1?(k===2?'CH':'C'):j===0||j===n-1?'CH₃':'CH₂'
    return disc(x(j),y,30,val,blue,21)+txt(x(j)+(k===3&&j===1?35:0),y+50,j+1,blue,21)
   })
   a+=line(507,17,507,224,edge,2)+txt(646,27,'习惯名',muted,20)+pill(646,79,221,names[k-1],0,24,54)+txt(646,141,'系统名',muted,20)+txt(646,195,sys[k-1],blue,25,650)
  }
  return [a,three('分子式 主链碳数 支链数',['C₅H₁₂',k?6-k+' 个':'5、4、3',k?k-1+' 个':'0、1、2'])]
 })

// p22. For the polymer, the two continuing methylene groups define the
// local cis/trans comparison. In the acid examples the two H serve this role.
function elastomer(trans){
 let a=bond([205,116],[343,116],2,ink,19,19,3.8,11)+atom(205,116,'C')+atom(343,116,'C')
 const c=trans?blue:jade
 a+=each(2,i=>{
  const x=i?343:205,u=i?441:107,t=i&&trans?1:-1
  const branch=(v,s,color)=>bond([x,116],[u,v],1,color,19,s==='H'?16:31,3.2)+atom(u,v,s,color)
  return branch(116+64*t,i?'H':'CH₃',muted)+branch(116-64*t,'CH₂',c)+line(u+(i?30:-30),116-64*t,i?528:20,116-64*t,c,4)
 })
 a+=path('M80 18 H58 V217 H80 M468 18 H490 V217 H468',ink,2.5)+txt(511,222,'n',ink,22)
 a+=line(155,116,40,116,edge,2,'6 7')+line(391,116,506,116,edge,2,'6 7')
 return a+line(540,18,540,225,edge,2)+pill(658,48,211,trans?'反-1,4-结构':'顺-1,4-结构',trans?1:0,22,55)+
  lines(658,119,['两个主链 CH₂',trans?'在双键异侧':'在双键同侧'],c,22,44,650)
}
function acidShape(trans){
 // HOOC-(CH2)7-CH=CH-(CH2)7-CH3. Eight carbons on each side of C9=C10.
 const c=trans?blue:jade,y=trans?121:159
 let a=line(297,y,489,y,edge,2,'6 7')+bond([363,y],[417,y],2,c,0,0,3.6,9)
 a+=each(2,i=>{
  const dir=i?1:-1,sign=i&&trans?1:-1,start=[i?417:363,y],end=[start[0]+30*dir,y-sign*50]
  let p=start,f=bond(start,end,1,muted,0,15,2.5)+atom(...end,'H',muted,21)
  for(let j=1;j<=8;j++){
   const q=[p[0]+dir*(j===1?24:35),p[1]+sign*(j===1?40:j%2?-9:22)]
   f+=bond(p,q,1,c,0,j===8?22:0,3.1)
   f+=j===8?atom(q[0]+dir*17,q[1],i?'CH₃':'HOOC',c,22):circle(...q,4,c)
   p=q
  }
  return f+circle(...start,7,c)
 })
 return a+pill(trans?530:390,26,337,trans?'双键氢异侧 · 反式':'双键氢同侧 · 顺式',trans?1:0,22,45)
}
topic('chainshape','512',12,22,'同侧与异侧怎样改变链形',
 '聚异戊二烯 天然橡胶 固塔波胶 顺式 反式 脂肪酸 油酸 反油酸 顺反异构',
 '先比聚异戊二烯两端的主链 CH₂，再看脂肪酸的双键氢。留意两次选用的参照基团不同。',
 [
  ['天然橡胶','顺式聚异戊二烯','只画一个链节。绿色键延续到方括号之外，代表与相邻链节相接。虚线是双键所在直线的延长线。','双键左端没有氢，可以用“两氢同侧”来判断吗？','不能。这里比较延伸主链的两个 CH₂。它们位于双键同侧。天然橡胶的主要成分是顺-1,4-聚异戊二烯。',22,'身边的化学 · 改绘'],
  ['固塔波胶','反式聚异戊二烯','对照上一步，双键右端的 CH₂ 与 H 换了位置。切换画面表示比较构型，不是让双键自由旋转。','两者连接顺序相同，为什么材料性能会有差异？','反式构型下延伸主链的两个 CH₂ 在双键异侧，会影响链形与堆积。固塔波胶通常较硬，天然橡胶的弹性更明显。',22,'身边的化学 · 改绘'],
  ['顺式脂肪酸','以油酸的碳链为例','按图 1-2-11 的比较方法，以 18 个碳、9 位双键的油酸为例。只标出双键氢和两端基团，线条示意一种构象。','从羧基碳编号，如何找到第 9、10 号碳？','羧基碳为 1 号，再数七个亚甲基即到双键左端。两个双键氢同侧，双键附近的碳链有明显弯折。',22,'图 1-2-11 · 举例'],
  ['反式脂肪酸','以反油酸的碳链为例','与油酸的分子式和双键位置相同。双键限制旋转，周围单键仍有构象自由度。图中链形不是唯一的空间形状。','整体更舒展能否说明这条碳链完全是一条直线？','不能。双键氢位于异侧，局部两段链趋向相反方向。饱和碳周围仍有键角，单键的转动还可改变链的整体姿态。',22,'图 1-2-11 · 举例']
 ],i=>[i<2?elastomer(i):acidShape(i===3),three('比较对象 参照基团 双键构型',[i<2?'聚异戊二烯':'C₁₈H₃₄O₂',i<2?'主链的两个 CH₂':'两个 H',i%2?'反式':'顺式'])])

// Hydrocarbon occurrence and properties. A dot on the zigzag below marks
// one carbon, not the position of an atom in a measured conformation.
const alkaneSamples=[
 [4,'正丁烷','C₄H₁₀','短链对照','气体'],
 [11,'十一烷','C₁₁H₂₄','蚂蚁信息素','液体'],
 [13,'十三烷','C₁₃H₂₈','蚂蚁信息素','液体'],
 [27,'二十七烷','C₂₇H₅₆','苹果表面蜡层','固体'],
 [29,'二十九烷','C₂₉H₆₀','圆白菜叶蜡层','固体']
]
function hydrostrip(x,y,n,dx,dy,c,r=5,marked=true){
 const p=j=>[x+j*dx,y+(j%2?-1:1)*dy]
 return each(n-1,j=>line(...p(j),...p(j+1),c,2.9))+(marked?each(n,j=>circle(...p(j),r,c)):'')
}
topic('waxchains','513',0,25,'从短链烷烃到果皮蜡层',
 '烷烃 存在 物理性质 正丁烷 十一烷 十三烷 二十七烷 二十九烷 蜡层 熔点 沸点 密度 溶解性',
 '每个点代表一个碳。先按照相同的间距比较链长，再对照常温常压下的物态和烷烃与水的分层。',
 [
  ['来自哪里','苹果、圆白菜与蚂蚁信息素','原文的四种正构烷烃按碳数排列。每条链只画碳骨架，一点表示一个碳，不表示样品中只含这一种物质。','果皮和菜叶蜡层里的两种长链烷烃相差多少个碳？','苹果表面蜡状物含二十七烷，圆白菜叶表层含二十九烷。二者碳数相差 2，分子组成相差两个 CH₂。',25,'图 1-3-3 · 归纳'],
  ['比较物态','常温下的气、液、固三态','取 25 ℃、常压，加入正丁烷作短链教学对照。每一行按纯正构烷烃比较，不从碳数直接推断所有异构体的物态。','同是饱和链烃，链长不同时常温物态相同吗？','由正丁烷、十一烷到二十七烷，示例依次为气、液、固。碳数增多时，同系列沸点通常升高，熔点总体升高但还受晶体堆积影响。'],
  ['解释沸点','分子间作用与汽化','两列都是完整分子。虚线只标相邻链可能相互作用的区域，虚线根数不代表作用力大小。','汽化时需要切断长链中的碳碳单键吗？','汽化主要克服分子间作用。正构烷烃链增长时，电子云更易极化，色散作用一般增强，沸点通常升高。'],
  ['液层位置','十一烷与水的分层','示意常温下静置后形成两层的情形。图中分子和液层未按实际大小或比例绘制。','难溶于水与浮在水面，是由同一种性质决定的吗？','难溶性决定能否明显分层。分层后相对位置取决于密度。十一烷密度小于水，富含十一烷的液层在上。']
 ],i=>{
  let a=''
  if(i<2){
   const data=alkaneSamples.slice(i?0:1)
   a+=data.map(([n,name,f,source,state],j)=>{
    const y=i?28+j*47:33+j*58,k=i?['气体','液体','固体'].indexOf(state):j<2?1:0
    return txt(82,y,i?name:source,ink,20)+txt(215,y,f,colors[k],21,660)+hydrostrip(288,y,n,13.6,6,colors[k],4)+
     txt(726,y,i?state:n+' C',colors[k],20,650)
   }).join('')
  }else if(i===2){
   a+=each(2,j=>{
    const n=j?11:4,x=j?586:194,u=x-15*(n-1),c=colors[j]
    return txt(x,22,j?'十一烷':'正丁烷',c,22,650)+hydrostrip(u,78,n,30,9,c)+hydrostrip(u,155,n,30,9,c)+
     each(n,t=>line(u+t*30,99,u+t*30,134,muted,2,'4 8'))
   })+bar('正构烷烃的碳链增长，沸点通常升高')
  }else{
   a+=rect(68,43,328,76,sand,0)+rect(68,119,328,111,ice,0)+path('M68 16 V230 H396 V16',ink,3.6)
   a+=hydrostrip(111,80,11,24,8,amber)+each(6,j=>{
    const x=137+(j%3)*95,y=146+51*Math.floor(j/3)
    return circle(x,y,11,blue)+circle(x-14,y+10,6,white,blue,1.6)+circle(x+14,y+10,6,white,blue,1.6)
   })
   a+=line(395,80,459,80,amber)+line(395,179,459,179,blue)+lines(607,60,['十一烷层','密度比水小'],amber,22,40)+lines(607,157,['水层','与十一烷分层'],blue,22,40)
  }
  return [a,three(['信息素中的例子 苹果表面 圆白菜叶','气态示例 液态示例 固态示例','主链 比较范围 沸点','上层 下层 分层依据'][i],[
   ['C₁₁、C₁₃','C₂₇H₅₆','C₂₉H₆₀'],['正丁烷','十一烷','二十七烷'],['完整保留','正构烷烃','通常升高'],['十一烷层','水层','难溶于水']
  ][i])]
 })

function appendRing(r,v,d=1.9,s='CH₃',c=jade,size=23){
 const q=r.pt(v,d)
 const len=s.length<=1?15:s.length===2?21:s.length===3?28:39
 return bond(r.pt(v),q,1,c,0,len,3.4)+atom(...q,s,c,size)
}
function layers(x,y,k,split=true){
 const a=split?rect(x-87,y-62,174,61,sand,0)+rect(x-87,y-1,174,66,ice,0):rect(x-87,y-62,174,127,mint,0)
 return a+path('M'+(x-87)+' '+(y-80)+'v145h174v-145',muted,3.5)+
  (split?txt(x,y-32,k,amber,21,650)+txt(x,y+32,'水层',blue,21,650):txt(x,y,k,jade,21,650))
}
topic('arenephases','513',14,33,'苯的物态、密度与溶解性',
 '苯 甲苯 乙苯 对二甲苯 溶解性 沸点 熔点 密度 有机溶剂 PX',
 '先在同一温度轴上找出苯的熔点和沸点。再对照分层图与同系物，区分物态、密度和溶解性。',
 [
  ['物态','常压下的苯处于哪一相','温度轴按线性比例绘制，纯苯的熔点和沸点采用教材约值。相变点上两相可以共存。','25 ℃ 对应哪段？在这个温度下苯会不会挥发？','25 ℃ 位于 5.5 ℃ 和 80 ℃ 之间，纯苯在常压下为液体。液态苯仍能挥发，苯和蒸气都有毒，切勿直接闻气味。'],
  ['水中分层','苯层为何在水层上方','示意室温下足量苯与水静置后的分层。两种液体本身均无色，图中色块只用于区分相。','从一个分层图中可以分别读出哪两条性质？','明显分层说明苯很难溶于水。苯层在上说明其密度小于水。密度差不能单独用来确定两种液体会不会分层。'],
  ['换侧链','甲苯和乙苯的溶解性','把苯环上的一个氢换成甲基或乙基。比较的是这几种烃在水中的溶解性，不据此推算同系物的熔点。','增加一个碳，能否让分子像乙醇一样与水任意比混溶？','甲苯和乙苯都仍以非极性结构为主，没有引入亲水的羟基。与苯相似，它们都很难溶于水。不能据此认为这些溶剂安全。'],
  ['换溶剂','对二甲苯换到有机溶剂中','对照本页 PX 案例。容器内用色块表示相数，示意常温下与乙醚混溶。只作纸面比较。','难溶于水是否意味着也难溶于其他溶剂？','溶解性要指明溶剂。对二甲苯难溶于水，可与乙醚等有机溶剂混溶。苯也能溶解多种物质。',33,'拓展视野 · 举例']
 ],i=>{
  let a=''
  if(!i){
   const x=t=>42+5.8*(t+20),t=[-20,5.5,80,100]
   a+=each(3,j=>rect(x(t[j]),99,x(t[j+1])-x(t[j]),54,[ice,mint,sand][j],0)+txt((x(t[j])+x(t[j+1]))/2,126,['固','液','气'][j],colors[[1,0,3][j]],24,650))
   a+=each(4,j=>line(x(t[j]),90,x(t[j]),163,muted,2.5)+txt(x(t[j]),186,String(t[j]).replace('-','−')+' ℃',ink,20,640))
   a+=txt(x(5.5),64,'熔点',blue,21)+txt(x(80),64,'沸点',amber,21)+arrow(x(25),46,x(25),96,jade,3)+txt(x(25),23,'25 ℃',jade,22,650)+txt(390,229,'常压下纯苯的相变温度',muted,20)
  }else if(i===1){
   a+=cycle(111,108,59).art+txt(111,197,'苯',ink,22,650)+layers(342,120,'苯层')
   a+=line(430,88,497,88,amber)+line(430,152,497,152,blue)+txt(626,88,'密度比水小',amber,21)+txt(626,152,'苯在水中难溶',blue,21)
  }else if(i===2){
   a+=each(2,j=>{
    const x=136+379*j,r=cycle(x,103,53)
    return r.art+appendRing(r,0,j?2.7:2.2,j?'C₂H₅':'CH₃',colors[j])+pill(x+48,211,323,j?'乙苯 · 难溶于水':'甲苯 · 难溶于水',j,22)
   })+line(390,23,390,234,edge,2)
  }else{
   const r=cycle(170,108,49)
   a+=r.art+appendRing(r,0,2.42)+appendRing(r,3,2.42,'H₃C')+txt(170,211,'对二甲苯 · PX',ink,22)
   a+=layers(432,109,'PX 层')+layers(665,109,'一层溶液',false)+txt(432,211,'与水',blue,22)+txt(665,211,'与乙醚',jade,22)
  }
  return [a,three(['常压熔点 常压沸点 25℃','外观 与水相比 安全','比较对象 共同骨架 溶解性','组成 与水 与乙醚'][i],
   [['5.5 ℃','约 80 ℃','无色液体'],['无色','密度较小','苯有毒'],['甲苯、乙苯','含苯环','难溶于水'],['C₈H₁₀','难溶','可混溶']][i])]
 })

function twoArrows(x,y,u,c=jade){
 return arrow(x,y-6,u,y-6,c,2.8)+arrow(u,y+6,x,y+6,c,2.8)
}
topic('ringhydrogen','513',17,34,'苯环上的氢被谁取代',
 '苯 甲苯 苯环 取代反应 溴苯 硝基苯 苯磺酸 溴代 硝化 磺化 邻位 对位',
 '从左侧标出的环氢追踪到右侧新基团。读箭头上的催化剂和温度，最后比较甲基对苯环的影响。',
 [
  ['溴代','苯环上的 H 换成 Br','原页回顾苯与卤素单质的取代。这里用液溴和 FeBr₃ 为例。颜色表示总反应的形式对应，不表示具体机理。','溴分子中的两个溴原子都进入了苯环吗？','一个溴原子取代苯环上的氢，另一个进入 HBr。苯环仍保留。不能把它当成烯烃与溴水的加成。',34,'取代反应 · 补图'],
  ['硝化','由环氢的位置找到硝基','按教材表示为 HO—NO₂。浓硫酸参与形成活性硝化试剂，温度参看下一页。总反应图不描述反应历程。','进入苯环的基团通过哪一种原子与环碳相连？','苯环碳与硝基中的 N 相连，所得硝基苯写作 C₆H₅NO₂，另生成水。'],
  ['磺化','可逆反应生成苯磺酸','图示苯和浓硫酸加热时的可逆磺化反应，结构简写 HO—SO₃H 强调形式上的基团替换。','苯磺酸的磺酸基和环之间是什么键？','—SO₃H 中的 S 直接与环碳成键。该反应可逆，两个反向箭头表示存在逆反应，不代表两个方向速率总相等。',35,'苯的磺化 · 改绘'],
  ['比较甲苯','甲基会影响邻位和对位','比较教材所列的一硝化情形。图中画出邻、对两种主要产物，不是产物比例或唯一产物清单。','和苯相比，甲苯的苯环在题述条件下反应难易怎样变化？','本页比较苯与甲苯的硝化，甲苯在较低温度下即可反应。甲基影响苯环，使邻、对位的氢较易被取代。',35,'取代位置 · 改绘']
 ],i=>{
  let a=''
  if(i<3){
   const [agent,cond,temp,group,side,eq]=[
    ['Br₂','FeBr₃','液溴','Br','HBr','C₆H₆ + Br₂ → C₆H₅Br + HBr'],
    ['HO—NO₂','浓硫酸','50～60 ℃','NO₂','H₂O','C₆H₆ + HNO₃ → C₆H₅NO₂ + H₂O'],
    ['HO—SO₃H','浓硫酸','加热','SO₃H','H₂O','C₆H₆ + H₂SO₄ ⇌ C₆H₅SO₃H + H₂O']
   ][i]
   const l=cycle(66,97,43),r=cycle(499,97,43)
   a+=l.art+appendRing(l,0,2.1,'H',amber,24)+atom(192,97,'+')+atom(265,97,agent,ink,21)
   a+=i===2?twoArrows(337,97,440):arrow(337,97,440,97)
   a+=txt(389,49,cond,jade,21)+txt(389,148,temp,jade,20)
   a+=r.art+appendRing(r,0,2.65,group,jade,22)+atom(678,97,'+')+atom(732,97,side,ink,23)
   a+=bar(eq)
  }else{
   a+=each(2,j=>{
    const r=cycle(194+390*j,109,47,-Math.PI/2)
    return r.art+appendRing(r,0,1.92,'CH₃',blue,22)+appendRing(r,j?3:1,j?1.92:2.4,'NO₂',jade,22)+txt(194+390*j,229,j?'对硝基甲苯':'邻硝基甲苯',ink,21,650)
   })+line(390,15,390,228,edge,2)
  }
  return [a,i===3?three('参照取代基 邻位 对位',['甲基','1,2-关系','1,4-关系']):three('变化部位 新基团 小分子产物',['苯环上的氢',['—Br','—NO₂','—SO₃H'][i],i?'H₂O':'HBr'])]
 })

// The same 2-butanol backbone is kept at fixed coordinates in each view.
function butanolMap(i){
 const x=[67,164,261,358],gaps=[29,23,29,29],labels=['CH₃','CH','CH₂','CH₃']
 let a=each(3,j=>bond([x[j],131],[x[j+1],131],1,ink,gaps[j],gaps[j+1],3.5))
 a+=each(4,j=>atom(x[j],131,labels[j],i===3&&j===1?amber:ink,24)+
  (i===2?txt(x[j],185,j+1,blue,22,650):''))
 a+=line(164,71,164,111,jade,3.7)+pill(164,44,85,'OH',0,23,49)
 a+=line(426,21,426,232,edge,2)
 return a
}
topic('butanolmap','51P',7,43,'四种证据指向同一个分子',
 '项目成果 模型 符号 试剂X 2-丁醇 红外光谱 核磁共振氢谱 空间排布 羟基 反应',
 '沿第 43 页的四条途径回看 X。左侧结构位置固定，先看谱图和命名依据，再看反应预测及空间排布的证据边界。',
 [
  ['模型符号','把试剂 X 写成结构简式','以项目中推出的试剂 X 为例，按成果图整理。左图只表达原子连接关系，右图用键线式表示相同分子。','从左到右数，右边的折线怎样对应四个碳？','左右端点和两个折点依次代表四个碳，羟基连在第二个碳上。仅凭分子式 C₄H₁₀O 不能确定这种连接。',43,'项目成果 · 举例'],
  ['仪器图谱','红外看羟基，氢谱看积分','原图在 3363 cm⁻¹ 有强宽吸收。右图按第 41 页简化分组画积分，用条高表示各组氢数，不画实际峰形或位移。','红外已经提示羟基，氢谱的积分又提供了什么信息？','教材将五组氢按 1∶1∶2∶3∶3 处理，支持两个 CH₃、一个 CH₂、一个 CH 和一个 OH。实际谱中 OH 可交换，手性中心旁的 CH₂ 氢也可能不等效。',41,'图 1-4-4、5 · 归纳'],
  ['类别命名','从羟基位置读出名称','按最长含羟基的碳链编号。比较从两端开始时羟基所在碳的位次。','从右侧开始编号，会让羟基位次变成几？','从右起为 3，从左起是 2，取较小的 2。因此类别为醇，名称是 2-丁醇。',43,'项目成果 · 举例'],
  ['性质反应','醇羟基周围的结构能预测什么','将第 43 页的性质和反应联系到后续醇的催化氧化。图中列出一种可预测的产物，并非项目实测结果。','羟基所连的碳上还有氢吗？在适宜条件下氧化可得什么？','羟基碳还连着一个氢。按仲醇催化氧化的规律可转化为丁酮。产物中的 C=O 对应原来 C—OH 的位置。',43,'项目成果 · 推演'],
  ['空间界限','普通谱图能否区分两种镜像','两幅楔线式仅示相同连接的一对镜像。实楔指向观察者，虚楔远离观察者。可结合两种 2-丁醇三维模型。','普通非手性环境中，能靠题给两张谱图判断是哪一个对映体吗？','不能。2 号碳接 H、OH、CH₃、C₂H₅ 四个不同基团。两种镜像在普通非手性环境下的红外光谱和氢谱相同。',42,'证据边界 · 示意']
 ],i=>{
  let a=i<4?butanolMap(i):''
  if(!i)a+=path('M471 163L551 115 631 163 711 115',ink,4)+line(551,115,551,63,jade,4)+atom(551,40,'OH',jade)+txt(601,215,'同一连接的键线式',muted,21)
  if(i===1){
   a+=pill(598,36,296,'O—H　3363 cm⁻¹',0,20,48)
   a+=[1,1,2,3,3].map((h,j)=>rect(472+55*j,197-h*31,39,h*31,blue,4)+txt(491+55*j,178-h*31,h,blue,20,640)).join('')
   a+=txt(600,225,'氢谱积分比 · 简化分组',muted,19)
  }
  if(i===2)a+=pill(601,57,270,'饱和一元醇',0,22)+txt(600,130,'2-丁醇',blue,31,660)+txt(601,193,'取较小的位次 2',muted,21)
  if(i===3)a+=atom(515,132,'CH₃',ink)+line(546,132,577,132,ink)+atom(593,132,'C',amber)+bond([593,132],[593,55],2,amber,16,16)+atom(593,55,'O',amber)+line(608,132,661,132,ink)+atom(703,132,'C₂H₅',ink)+txt(607,211,'催化氧化 · 生成丁酮',muted,21)
  if(i===4){
   a+=line(390,8,390,235,edge,2,'7 7')
   a+=each(2,j=>{
    const x=198+j*384,d=j?-1:1
    return atom(x,104,'C',ink,25)+line(x,85,x,44,jade)+atom(x,24,'OH',jade)+
     bond([x,104],[x-125*d,132],1,ink,18,43)+atom(x-125*d,132,'CH₃')+
     path('M'+(x+16*d)+' 103 l'+(72*d)+' -24 v22 Z',blue,1.5,blue)+atom(x+137*d,84,'C₂H₅',blue,23)+
     each(7,h=>line(x+(11+h*5-(h+1)*1.35)*d,125+h*10,x+(11+h*5+(h+1)*1.35)*d,125+h*10,plum,2.8))+
     atom(x+43*d,210,'H',plum)
   })
  }
  return [a,three('项目样品 分子式 本步依据',['2-丁醇','C₄H₁₀O',['连接次序','吸收与积分','羟基位次','羟基碳的氢','镜像关系'][i]])]
 })

// P48. These are the five equations above fig 2-1-1. An amount on the
// arrow denotes a consumed reagent. Conditions appear below the arrow.
const framework=[
 ['乙烯','Br₂','原式未列','1,2-二溴乙烷','加成','CH₂=CH₂ + Br₂ → BrCH₂CH₂Br'],
 ['乙烯','HCl','催化剂','氯乙烷','加成','CH₂=CH₂ + HCl → CH₃CH₂Cl'],
 ['甲烷','Cl₂','光照','一氯甲烷、HCl','取代','CH₄ + Cl₂ → CH₃Cl + HCl'],
 ['苯','HNO₃','浓硫酸、加热','硝基苯、水','取代','C₆H₆ + HNO₃ → C₆H₅NO₂ + H₂O'],
 ['乙醇','O₂','催化剂、加热','乙醛、水','氧化','2CH₃CH₂OH + O₂ → 2CH₃CHO + 2H₂O']
]
topic('fourparts','521',0,48,'读懂反应箭头的四个位置',
 '有机化学反应 分析框架 试剂 条件 反应物 产物 有机反应类型 加成 取代 氧化',
 '用教材开头的五个反应依次读图。上方是试剂，下方是反应条件，横向比较有机分子中改变的键。下栏核对配平式。',
 [
  ['加溴','溴原子加到双键的两端','上图突出连接方式，试剂写在箭头上方。下方横式只核对计量关系，反应条件见箭头旁。','只看乙烯的结构，能知道新增的是哪两根键吗？','还要看试剂。乙烯与 Br₂ 加成，C=C 变成 C—C，两个碳各形成一根 C—Br 键。',48,'图 2-1-1 · 套用'],
  ['加氯化氢','同一反应物换一种试剂','沿用教材的催化剂标注。HCl 提供 H 和 Cl，催化剂不列入净反应的反应物。','乙烯没有换，为什么产物中只有一个 Cl？','一分子 HCl 提供一个 H、一个 Cl。比较前一步，反应类型没变，进入有机产物的原子变了。'],
  ['甲烷氯代','光照写在哪里','只画第一步氯代。后续仍可能发生取代，不能据此认为能直接得到纯一氯甲烷。','反应物中有两个 Cl，另一个 Cl 到了哪里？','一个 Cl 取代甲烷中的一个 H，另一个 Cl 和这个 H 构成 HCl。光照是反应条件。'],
  ['苯的硝化','硝基中的氮从哪里来','按本页的简写标出硝化条件。图中显出被取代的环氢，硝基中的 N 与环碳相连。','浓硫酸与硝酸都在场，在净反应中怎样区分？','硝酸提供硝基，浓硫酸参与形成活性物种。净反应中生成硝基苯和水，浓硫酸标作条件。'],
  ['乙醇氧化','看有机分子减少了几个氢','上图只放大一个有机分子的变化，下栏列出配平式。乙醇转为乙醛时，每个有机分子少两个氢。','为什么不能只数有机物中的氧来判断氧化？','乙醇和乙醛各含一个 O，脱去两个 H 也属于氧化。按下式，2 个乙醇分子对应 1 个氧分子。']
 ],i=>{
  const [substrate,reagent,cond,products,kind,eq]=framework[i]
  let a=pill(128,27,185,'反应物',1,20,38)+pill(624,27,185,'产物',0,20,38)
   +atom(362,46,'试剂   '+reagent,blue,22)+arrow(259,101,464,101,jade,4)+
   txt(362,151,'条件   '+cond,muted,20,610)
  if(i<2){
   a+=atom(76,101,'CH₂')+bond([103,101],[153,101],2,blue)+atom(182,101,'CH₂')
    +atom(540,101,'CH₂')+line(569,101,671,101,ink)+atom(700,101,'CH₂')
    +each(2,j=>line(540+160*j,122,540+160*j,146,jade)+atom(540+160*j,166,i?(j?'Cl':'H'):'Br',jade))
  }else if(i===2){
   a+=atom(78,101,'H₃C')+line(108,101,163,101,amber)+atom(183,101,'H',amber)
    +atom(534,101,'H₃C')+line(562,101,600,101,jade)+atom(624,101,'Cl',jade)
    +atom(670,101,'+')+atom(722,101,'HCl',blue)
  }else if(i===3){
   const r=cycle(86,110,51),s=cycle(524,110,47)
   a+=r.art+appendRing(r,0,2.12,'H',amber)+s.art+appendRing(s,0,2.22,'NO₂')
    +atom(674,110,'+')+atom(730,110,'H₂O',blue)
  }else{
   a+=atom(48,101,'CH₃')+line(76,101,102,101,ink)+atom(130,101,'CH₂',blue)
    +line(158,101,188,101,blue)+atom(212,101,'OH',blue)
    +atom(508,101,'CH₃')+line(536,101,573,101,ink)+atom(590,101,'C',jade)
    +bond([590,121],[590,147],2,jade)+atom(590,167,'O',jade)+line(605,101,622,101,ink)
    +atom(640,101,'H')+atom(679,101,'+')+atom(732,101,'H₂O',blue)
  }
  return [a+bar(eq,0,216,23),three('反应物 生成物 反应类型',[substrate,products,kind])]
 })

// P53. A structure is a reason to propose a route, not proof that it works.
// A pair of substrates shows that the same site can suggest multiple routes.
function propylSite(removeH=false){
 return atom(51,91,'CH₃')+line(79,91,120,91,ink)+atom(143,91,'CH',removeH?amber:ink)
  +line(166,91,214,91,ink)+atom(242,91,'CH₂',blue)+line(270,91,315,91,blue,4)
  +atom(340,91,'Br',blue)+line(143,113,143,142,removeH?amber:ink,removeH?4:3)
  +atom(143,162,'H',removeH?amber:ink)
}
function aldehydeSite(k){
 return atom(71,119,'CH₃')+line(98,119,176,119,ink)+atom(195,119,'C',blue)
  +bond([195,59],[195,96],2,k===3?ink:blue)+atom(195,38,'O',k===3?ink:blue)
  +line(215,119,284,119,k===3?amber:ink,k===3?4:3)+atom(305,119,'H',k===3?amber:ink)
}
topic('forecast','521',8,53,'从结构线索提出反应预测',
 '结构分析 预测反应类型 试剂选择 实验验证 1-溴丙烷 乙醛 取代 消去 加成 氧化 还原',
 '先在左图指出关键部位，再顺着箭头看反应类型和试剂。两组对照分别用同一种起始物比较不同走向。',
 [
  ['取代','从有极性的碳溴键出发','C—Br 的电子偏向 Br，δ 标出部分电荷。先按结构预测，再用第 55 页的实验检验。','为什么标了 δ⁺ 和 δ⁻，却不能直接把 Br 当成溴离子？','Br 仍以共价键与碳相连。水溶液中 OH⁻ 可取代 Br。检验反应后产生的 Br⁻ 时，要排除碱等的干扰。',53,'图 2-1-4 · 应用'],
  ['消去','还要找相邻碳上的氢','α 碳连 Br，β 碳与 α 碳直接相连。按教材的主要反应比较水溶液和乙醇溶液，不排除竞争。','为什么把第二个碳上的 H 也画出来？','消去时，Br 与 β-H 从相邻碳上脱去，两碳间形成双键。碱参与反应，净反应还生成 NaBr 和水。',56,'案例 · 结构分析'],
  ['加成','换成乙醛，找不饱和键','乙醛中的 C=O 可与 H₂ 催化加成。把双键的两个端点分别和乙醇中的碳、氧对齐。','哪两个原子各得到一个氢？','羰基碳和氧各得到一个 H，C=O 变为 C—O。看键级变化，这是加成反应。'],
  ['氧化','从醛基预测增氧','仍从乙醛出发，改用氧化反应。每个乙醛分子变成乙酸，分子中多一个氧。','为什么需要同时看醛基和所用试剂？','这里用 O₂ 催化氧化醛基，生成羧基。前一步对羰基加氢，得到的却是醇。'],
  ['还原','同一反应也可归为还原','回到乙醛加氢。结构、反应类型、试剂是预测的三个环节，实际反应还需合适条件和实验证据。','第三步是加成，这一步又说还原，是否矛盾？','不矛盾。按不饱和键变化看是加成，按有机物含氢量增加看是还原。两个描述采用不同依据。',53,'图 2-1-4 · 归纳']
 ],i=>{
  const [site,type,agent,eq]=[
   ['C—Br','取代','NaOH 水溶液、加热','CH₃CH₂CH₂Br + NaOH → CH₃CH₂CH₂OH + NaBr'],
   ['C—Br 与 β-H','消去','NaOH 乙醇溶液、加热','CH₃CH₂CH₂Br + NaOH → CH₃CH=CH₂ + NaBr + H₂O'],
   ['C=O','加成','H₂、催化剂','CH₃CHO + H₂ → CH₃CH₂OH'],
   ['—CHO','氧化','O₂、催化剂、加热','2CH₃CHO + O₂ → 2CH₃COOH'],
   ['加氢','还原','H₂、催化剂','CH₃CHO + H₂ → CH₃CH₂OH']
  ][i]
  let a=rect(4,5,373,171,pale)+rect(448,5,320,76,ice)+rect(448,102,320,74,mint)
   +arrow(386,92,434,92,blue)+arrow(608,80,608,101)+txt(608,28,'预测类型',muted,19)
   +atom(608,59,type,blue,24)+txt(608,124,'试剂与条件',muted,19)+atom(608,155,agent,jade,21)
  if(i<2){
   a+=propylSite(i===1)
   a+=i===0?atom(244,41,'δ⁺',blue)+atom(340,41,'δ⁻',blue):atom(143,42,'β',amber)+atom(242,42,'α',blue)
  }else{
   a+=aldehydeSite(i)
   if(i!==3)a+=atom(256,43,'+ H',jade,21)+atom(195,158,'+ H',jade,21)
  }
  return [a+bar(eq,0,217,21),three('结构线索 反应物 预测产物',[site,i<2?'1-溴丙烷':'乙醛',['1-丙醇','丙烯','乙醇','乙酸','乙醇'][i]])]
 })

// P53–57. Use the same three carbon positions to see what each route
// actually targets. This does not imply a quantitative product ratio.
function propane(x,y,key,mark=jade,gap=76){
 const m=key==='middle',en=key==='ene',sat=key==='ane'
 const X=x+gap,Y=x+2*gap
 let a=atom(x,y,'CH₃')+line(x+26,y,X-26,y,ink)+atom(X,y,m||en?'CH':'CH₂')
  +bond([X+26,y],[Y-26,y],en?2:1,en?mark:ink)+atom(Y,y,m||sat?'CH₃':'CH₂')
 if(m)a+=line(X,y+18,X,y+42,mark)+atom(X,y+60,'Br',mark)
 else if(!en&&!sat)a+=line(Y+26,y,Y+gap-24,y,mark)+atom(Y+gap,y,key,mark)
 return a
}
topic('makepropyl','521',9,53,'哪条路线能把溴接在链端',
 '卤代烃 1-溴丙烷 2-溴丙烷 取代 加成 合成制备 选择性 物理性质 分类',
 '先看 1-溴丙烷的结构、物态及分类，再为第 56 页的空表提出三种候选原料。结合第 57 页的归纳比较各条路线。',
 [
  ['认识目标','为什么选 1-溴丙烷作例子','第 53 页图 2-1-4 给出预测程序，第 54 页以 1-溴丙烷为例介绍卤代烃。把丙烷的一个氢换成溴，只表示结构关系。','按卤素种类、个数和烃基分别怎样分类？','它是溴代烃，只含一个 Br，碳碳键均为单键，属于饱和一卤代烃。这个定义没有指定实际制法。',54,'案例导入 · 图解'],
  ['物性','与水分层时它在哪一层','第 54 页给出常压沸点约 71 ℃。分层图适用于室温下足量的 1-溴丙烷和水，颜色仅作分层标记。','能否据此断定所有卤代烃都沉在水下？','不能。本例难溶于水、密度比水大，处在下层。换一种卤代烃，要重新查密度和溶解性。',54,'案例 · 改绘'],
  ['从烷烃','丙烷溴代会在哪个碳上发生','只列一溴代物的两种构造，线条和图形大小不表示产率。光照下还可能继续取代。','若只想得到 1-溴丙烷，丙烷直接溴代有什么困难？','链端和中间的氢不等效。两种一溴代物都可能出现，通常以 2-溴丙烷为主，还要考虑分离。',56,'交流研讨 · 推演'],
  ['从烯烃','丙烯加 HBr 的位置选择','比较通常的离子型加成与过氧化物引发的自由基加成。后者为补充知识，只讨论 HBr 的情形。','能否把通常的 HBr 加成直接写成只得 1-溴丙烷？','不能。通常主要得到 2-溴丙烷。合适的自由基条件可让 Br 主要接到链端，不能简单推广到 HCl 或 HI。',56,'交流研讨 · 拓展'],
  ['从醇','让羟基的位置确定溴的位置','第 57 页列出的路线用 1-丙醇与氢溴酸加热。按净反应表示羟基换成溴，另生成水。','为什么这条路线更容易指向链端？','原料中的羟基已在 1 号碳上。按这一步取代，同一个位置换成 Br，三碳骨架保持不变。',57,'制备实例 · 改绘']
 ],i=>{
  let a=''
  if(!i){
   a+=propane(54,87,'ane',jade,82)+arrow(283,87,429,87,blue)
    +txt(356,45,'结构比较',blue,20,610)+propane(476,87,'Br',jade,83)
    +txt(136,147,'丙烷',ink,22,630)+txt(605,147,'1-溴丙烷',jade,22,650)
    +each(3,j=>pill(131+259*j,209,238,['溴代烃','一卤代烃','饱和卤代烃'][j],j))
  }else if(i===1){
   a+=propane(55,74,'Br',jade,91)+pill(194,156,289,'常压沸点约 71 ℃',0)
    +txt(195,216,'无色液体，易溶于有机溶剂',muted,21)
    +rect(445,42,228,81,ice,0)+rect(445,123,228,103,sand,0)
    +path('M445 12 V226 H673 V12',ink,3.6)+atom(559,81,'水',blue)+atom(559,173,'1-溴丙烷',amber)
    +arrow(712,66,712,191,muted)+txt(749,128,'ρ',muted,24)
  }else if(i===2){
   a+=propane(44,106,'ane',jade,72)+atom(119,167,'丙烷',muted,21)
    +arrow(249,106,423,39,blue)+arrow(249,106,423,148,amber)
    +atom(306,36,'Br₂、光照',blue,20)+txt(323,184,'两种位置',muted,21)
    +propane(463,39,'Br')+propane(463,148,'middle',amber)
    +atom(699,94,'链端',jade,20)+atom(699,208,'中间',amber,20)
  }else if(i===3){
   a+=propane(48,97,'ene',blue)+atom(124,170,'丙烯',muted,21)
    +arrow(246,97,436,43,blue)+arrow(246,97,436,155,amber)
    +atom(341,25,'过氧化物引发',blue,20)+atom(266,56,'HBr',blue,21)
    +atom(317,186,'通常条件',amber,20)+atom(265,142,'HBr',amber,21)
    +propane(473,43,'Br')+propane(473,155,'middle',amber)
    +atom(703,92,'主要',jade,20)+atom(703,215,'主要',amber,20)
  }else{
   a+=propane(48,92,'OH',blue)+arrow(321,92,438,92)+atom(379,44,'HBr',jade)
    +atom(379,138,'加热',muted,20)+propane(489,92,'Br')
    +bar('CH₃CH₂CH₂OH + HBr → CH₃CH₂CH₂Br + H₂O')
  }
  return [a,three(['卤素种类 卤素个数 骨架特征','上层 下层 分层原因','反应类型 一溴代物 选择性','通常主产物 自由基途径 反应类型','原料 反应类型 主产物'][i],[
   ['Br','1','饱和'],['水','1-溴丙烷','难溶于水'],['取代','两种','偏向中间碳'],['2-溴丙烷','偏向链端','加成'],['1-丙醇','取代','1-溴丙烷']
  ][i])]
 })

// P56. Blue atoms belonged to the same three-carbon skeleton. A cage of
// numbers below the chain makes the difference between C–O and C–C clear.
topic('bridgecarbon','521',13,56,'三碳中间体能通向哪些结构',
 '卤代烃 1-溴丙烷 有机合成 桥梁 取代 消去 碳骨架 引入官能团 醚 腈',
 '追踪来自 1-溴丙烷的三个碳。每换一条路线，沿新键检查碳链有没有延长。只讲结构转化，省略无机产物。',
 [
  ['换羟基','原来连溴的碳改连羟基','蓝色编号标记原骨架。这里以 1-溴丙烷为中间体，比较不同转化可能引入的官能团。','如果只改变和 1 号碳相连的基团，能不能保留原来三个碳？','可用 NaOH 水溶液加热，Br 被 OH 取代生成 1-丙醇。产物碳链与原来一样长。',55,'取代实例 · 对照'],
  ['连乙氧基','多两个碳，碳链却没接长','按第 56 页乙醇钠取代的思路推演。画出醚的一个生成方向。使用碱性试剂也可能发生消去。','产物一共五个碳，能否找到一条连续的五碳链？','不能。乙氧基通过氧接入，新的连接是 C—O。两个烃基之间隔着氧，五个碳没有直接连成一条链。',56,'思考 · 推演'],
  ['碳链增长','把新碳直接接入碳链','只讨论教材提出的碳端取代。含氰试剂有剧毒，此图仅用于纸面分析，不给出操作方案。','产物 —C≡N 中的碳，要不要算入碳链？','要。腈基的碳与 1 号碳之间形成 C—C 键，连续碳链由三个碳变成四个碳。原编号仅用于追踪。',56,'拓展视野 · 推演'],
  ['形成双键','原有的两个碳之间改变键级','在 NaOH 乙醇溶液中加热，按教材的消去方向表示。另生成 NaBr 和 H₂O。','为什么从卤代烃到烯烃也能保留原碳数？','相邻的两个碳各失去一个原子，两个碳之间形成双键。碳数未变，后续可以利用双键发生加成。'],
  ['路线取舍','引入再脱去卤素值得吗','以乙烯制乙醇为例比较两条理想路线，只画有机物和主要试剂。不能仅凭箭头多少确定工业优劣。','经过溴乙烷的路线多用哪些原料，还引入了什么副产物？','加 HBr 再水解要用 HBr 和 NaOH，还生成 NaBr。直接水合少一步，实际选择还要比较催化、能耗、安全和收率。',56,'环境讨论 · 补例']
 ],i=>{
  let a=''
  if(i<4){
   const key=['OH','O','C',''][i]
   a+=pill(174,29,312,'起点  CH₃CH₂CH₂Br',1,21,44)
    +arrow(350,29,431,29)+txt(600,29,['NaOH 水溶液、加热','乙醇钠取代','引入腈基','NaOH 乙醇溶液、加热'][i],jade,21,630)
   const xx=[137,263,389]
   a+=each(3,j=>{
    const x=xx[j],t=j===0?'CH₃':i===3&&j===1?'CH':'CH₂'
    return atom(x,124,t,blue,27)+disc(x,206,20,3-j,blue,20)
     +line(x,149,x,178,edge,2,'3 6')+(j?bond([x-96,124],[x-30,124],j===2&&i===3?2:1,j===2&&i===3?jade:ink):'')
   })
   if(i<3)a+=line(420,124,482,124,jade,5)+atom(504,124,key,jade,27)
   if(i===1)a+=line(526,124,575,124,jade)+atom(607,124,'CH₂',jade,26)
    +line(638,124,686,124,jade)+atom(717,124,'CH₃',jade,26)+pill(649,206,209,'乙基隔着 O',0,20)
   if(i===2)a+=bond([526,124],[615,124],3,jade)+atom(638,124,'N',jade,27)+pill(570,206,248,'新增 1 个碳',0,20)
   if(i===3)a+=pill(607,124,240,'C—C 变成 C=C',0,21)
   if(!i)a+=pill(608,206,240,'碳链长度不变',0,20)
   return [a,three('有机产物 碳原子总数 最长连续碳链',[
    ['1-丙醇','3','3'],['乙丙醚','5','3'],['丁腈','4','4'],['丙烯','3','3']
   ][i])]
  }
  a+=pill(103,83,184,'CH₂=CH₂',1,24,60)+pill(677,83,182,'CH₃CH₂OH',0,23,60)
   +arrow(205,83,575,83)+atom(390,44,'H₂O、催化剂',jade,22)
   +arrow(130,121,291,194,amber)+arrow(491,194,650,121,amber)
   +pill(390,194,177,'CH₃CH₂Br',3,23,60)+atom(161,190,'HBr',amber,21)
   +atom(630,207,'NaOH 水溶液、加热',amber,20)
  return [a,three('直接水合 经过溴乙烷 额外副产物',['一步','两步','NaBr'])]
 })

// Fig 2-1-6 has two oppositely directed pairs and a branch to carbonyls.
// Edges stay in place when the teacher walks a new branch.
const haloEdges=[
 [0,1,214,36,264,36], [4,1,354,109,354,69], [4,3,265,144,214,144],
 [1,2,479,23,557,23], [1,4,390,69,390,109], [2,1,557,47,479,47],
 [2,4,609,68,494,128], [4,2,463,117,563,64], [2,5,665,69,665,109]
]
topic('halomap','521',14,57,'把转化图接成六个分子',
 '图2-1-6 卤代烃的制备与性质 烷烃 烯烃 醇 醛 溴乙烷 乙烯 乙醇 取代 加成 消去',
 '用一组二碳化合物把教材的类别图具体化。蓝框表示起点，绿框表示本步产物。相反方向各有一个箭头，条件要分别读。',
 [
  ['烷烃取代','从乙烷到溴乙烷','将图 2-1-6 中的烷烃具体化为乙烷。只画一溴代方向，省去 HBr 等小分子，后续仍可能发生取代。','乙烷的两个碳等效，是否说明溴代反应只会有一种产物？','等效只说明一溴代物的构造只有一种。继续取代会生成更多产物。',57,'图 2-1-6 · 举例'],
  ['烯烃加成','乙烯的两种加成产物','一条路加 HBr，另一条路加 Br₂。乙烯左右两个碳等效，两条路却得到不同类别的溴代物。','为什么图左下的产物比正上方的多一个 Br？','Br₂ 提供两个 Br，生成 1,2-二溴乙烷。HBr 提供 H 和 Br，生成溴乙烷。'],
  ['卤代烃转化','同一底物遇到两种碱液','以教材主要方向比较取代和消去。两种路线都需要加热，溶剂的选择有助于改变主要产物。','为什么向下的箭头能回到乙烯？','溴乙烷有 β-H，按消去方向形成双键。若在 NaOH 水溶液中加热，主要看 Br 被 OH 取代。'],
  ['从醇出发','乙醇也能回到两种起点','图中向左的水平箭头与向左下的斜箭头表示两种反应。条件不同，不能将一对箭头读作同一条件下的平衡。','两条路线都可生成水，有什么证据能区分反应类型？','用 HBr 让羟基换成溴，是取代。用浓硫酸在约 170 ℃ 下脱水，形成 C=C，是消去。'],
  ['接到醛','经乙醇把烯烃连到醛','这一支连读两步。原图末端概括为醛或酮，这里用乙醇作例子，按受控的催化氧化写到乙醛。','换成 2-丙醇，催化氧化到相应羰基化合物还能得到醛吗？','2-丙醇中连羟基的碳连着两个碳基团，相应产物是丙酮。乙醇的同一位置连着一个碳基团，得到乙醛。']
 ],i=>{
  const on=[[0],[1,2],[3,4],[5,6],[7,8]][i]
  const src=[0,4,1,2,4][i],dest=on.map(j=>haloEdges[j][1])
  let a=haloEdges.map(([,,x,y,u,v],j)=>arrow(x,y,u,v,on.includes(j)?jade:edge,on.includes(j)?4.5:2)).join('')
  a+=['CH₃CH₃','CH₃CH₂Br','CH₃CH₂OH','BrCH₂CH₂Br','CH₂=CH₂','CH₃CHO'].map((t,j)=>{
   const x=[109,372,665][j%3],y=j<3?35:144,w=j%3===0?194:188,s=j===src,d=dest.includes(j)
   return rect(x-w/2,y-27,w,54,s?ice:d?mint:pale,12,s?blue:d?jade:edge,s||d?2.6:1.4)
    +atom(x,y,t,s?blue:d?jade:muted,j===3?22:23)
  }).join('')
  const t=['Br₂、光照，乙烷发生一溴取代','上行加 HBr（催化剂）　左行加 Br₂','NaOH、加热　水溶液取代，乙醇溶液消去','HBr、加热取代　浓硫酸、约 170 ℃ 脱水','先催化水合，再用 O₂ 催化氧化、加热'][i]
  return [a+bar(t,0,213,22),three('从哪里出发 转化类型 产物类别',[
   ['乙烷','取代','一卤代烃'],['乙烯','加成','一卤或二卤代烃'],['溴乙烷','取代或消去','醇或烯烃'],
   ['乙醇','取代或消去','卤代烃或烯烃'],['乙烯','加成后氧化','醛']
  ][i])]
 })

function alcoholIllustration(i){
 if(i===1)return path('M537 187 V50 Q537 37 550 37 H621 Q634 37 634 50 V187 Z',blue,4,ice)
  +rect(553,52,65,43,white,5,blue,3)+path('M634 113 C684 113 645 178 687 178 Q711 178 711 152 V74 L679 42',blue,4)
  +line(711,77,690,98,blue,5)+line(513,187,658,187,blue,5)+atom(586,140,'CH₃OH',blue,20)
 if(i===2)return each(6,j=>{
  const pt=(q,r)=>[618+r*Math.cos(q*Math.PI/3),107+r*Math.sin(q*Math.PI/3)]
  const p=pt(j,51)
  return line(618,107,...pt(j,81),blue,4)+each(2,d=>{
   const [dx,dy]=pt(j+(d?.77:-.77),28)
   return line(...p,p[0]+dx-618,p[1]+dy-107,blue,4)
  })
 })+circle(618,107,15,white,blue,4)
 return rect(564,70,123,118,lilac,18,plum,3)+rect(597,41,57,29,lilac,4,plum,3)
  +path('M626 39 V21 H695 V31',plum,6)+path('M626 95 C616 114 602 128 602 141 A24 24 0 0 0 650 141 C650 128 636 114 626 95 Z',plum,2,white)
}
topic('alcoholfamily','522',1,59,'先找羟基的邻居，再数羟基',
 '醇 酚 苯甲醇 苯酚 乙醇 甲醇 乙二醇 丙三醇 甘油 一元醇 多元醇 用途',
 '辨认羟基直接连着的原子，再按每个分子所含醇羟基的数目归类。最后用乙醇复核，防止把碳原子数当成羟基数。',
 [
  ['醇与酚','一个碳的位置差别','按第 59 页定义，对照苯甲醇和苯酚。两者都有苯环和一个羟基，观察羟基与苯环之间的连接。','苯甲醇也有苯环，为什么不归为酚？','苯甲醇的 OH 连在侧链 CH₂ 上，属于醇。苯酚的 OH 直接连在苯环碳上，属于酚。',59,'定义 · 改绘'],
  ['一元醇','一个羟基，最简单的醇','甲醇可作燃料和化工原料，具有毒性，误饮会严重损害健康。不能根据外观来区分甲醇和乙醇。','甲醇分子有四个氢，如何确定羟基只有一个？','只有一个氢与氧相连，另外三个都与碳相连。CH₃OH 是一元醇。',60,'图 2-2-2 · 图解'],
  ['二元醇','两个羟基，连在相邻的碳上','乙二醇可用作汽车发动机防冻液的主要成分。与水混合可降低水的凝固点，实际效果取决于配比。','两个 OH 是连在同一个碳上吗？','两个相邻的 CH₂ 各连一个 OH，构成二元醇。还可用作合成涤纶的原料。乙二醇有毒。',60,'醇概述 · 图解'],
  ['三元醇','三个羟基对应三个位置','丙三醇又叫甘油，吸湿性强，可用于日用化妆品。图中只数羟基，未画出与水分子之间的氢键。','甘油的中间碳和两头的碳分别带几个氢？','各有一个羟基。中间的碳还连着两个碳原子，只带一个氢。两端的碳各带两个氢。',60,'醇概述 · 图解'],
  ['同碳数','两个碳能对应几种羟基数','固定二碳骨架，比较乙醇与乙二醇。乙醇可用作燃料和溶剂，乙二醇可用于防冻液。','分子里有两个碳，就一定是二元醇吗？','醇的元数由每个分子中醇羟基的个数决定。乙醇只有一个 OH，乙二醇有两个 OH。',60,'分类依据 · 对照']
 ],i=>{
  let a=line(i>0&&i<4?466:390,12,i>0&&i<4?466:390,230,edge,2)
  if(!i){
   const r=cycle(87,91,62),s=cycle(515,91,62)
   a+=r.art+line(149,91,191,91,blue)+atom(219,91,'CH₂',blue)+line(247,91,305,91,jade)
    +atom(331,91,'OH',jade)+s.art+appendRing(s,0,2.42,'OH',jade)
    +pill(195,200,336,'苯甲醇　侧链上的羟基',1)
    +pill(585,200,336,'苯酚　直接连苯环',0)
   return [a,three('官能团 苯甲醇 苯酚',['都有羟基','醇','酚'])]
  }
  const alcohol=(x,n,oh)=>{
   const dx=132
   return each(n,j=>{
    const u=x+dx*(j-(n-1)/2),hydroxyl=j>=n-oh
    return atom(u,65,!hydroxyl||n===1?'CH₃':j===1&&n===3?'CH':'CH₂',ink,27)
     +(j?line(u-dx+31,65,u-31,65,ink):'')+(hydroxyl?line(u,87,u,118,jade,4)+pill(u,146,76,'OH',0,24,48):'')
   })
  }
  if(i===4){
   a+=alcohol(195,2,1)+alcohol(585,2,2)+atom(195,212,'乙醇　1 个羟基',blue,23)+atom(585,212,'乙二醇　2 个羟基',jade,23)
   return [a,three('碳原子数 乙醇 乙二醇',['均为 2','一元醇','二元醇'])]
  }
  const name=['','甲醇','乙二醇','丙三醇'][i],role=['','燃料','防冻液组分','化妆品原料'][i]
  a+=alcohol(232,i,i)+alcoholIllustration(i)+atom(232,215,name,ink,23)+atom(620,215,role,muted,22)
  return [a,three('分子式 羟基数 类别',[
   [],['CH₄O','1','一元醇'],['C₂H₆O₂','2','二元醇'],['C₃H₈O₃','3','三元醇']
  ][i])]
 })

// One atom map is shared by the design brief (p108) and synthesis (p117).
// All carbons in a line drawing are explicit except those of a labelled
// alkyl residue or a plain zigzag. Text colours track fragments, not charges.
const normalTail=(x,y,n,k=jade,dx=42,dy=23)=>each(n,j=>{
 const p=[x+j*dx,y-(j%2)*dy],q=[x+(j+1)*dx,y-((j+1)%2)*dy]
 return bond(p,q,1,k,j?0:17)
})
function cyanoCore({X=218,Y=91,start='alkene',end='butyl',middle=ink,acyl=ink,ox=ink,nitrile=jade,outer=jade}={}){
 const c=X+106,o=X+194
 let a=atom(X,Y,['nitrile','added'].includes(start)?(start==='nitrile'?'CH₂':'CH'):'C',middle)
  +line(X+(start==='added'?23:start==='nitrile'?27:15),Y,c-16,Y,acyl)
  +atom(c,Y,'C',acyl)+bond([c,Y-18],[c,Y-48],2,acyl)+atom(c,Y-67,'O',acyl)
  +line(c+16,Y,o-16,Y,acyl)+atom(o,Y,'O',ox)
  +line(X,Y+20,X,Y+51,nitrile)+atom(X,Y+70,'C',nitrile)
  +bond([X,Y+87],[X,Y+116],3,nitrile,0,0,2.8,6.7)+atom(X,Y+135,'N',nitrile)
 if(start==='alkene')a+=atom(X-121,Y,'CH₂',outer)+bond([X-93,Y],[X-16,Y],2,outer)
 if(start==='added')a+=atom(X-120,Y,'HOCH₂',outer)+line(X-76,Y,X-25,Y,outer,4)
 if(start==='diene')a+=atom(X-79,Y,'CH',outer,22)+bond([X-56,Y],[X-15,Y],2,outer)
  +atom(X-148,Y,'CH',outer,22)+line(X-127,Y,X-101,Y,outer)
  +atom(X-219,Y,'CH',outer,22)+bond([X-198,Y],[X-169,Y],2,outer)
  +atom(X-293,Y,'CH₃',outer,22)+line(X-266,Y,X-242,Y,outer)
 if(end==='butyl')a+=normalTail(o,Y,4,ox,51,31)
 if(end==='ethyl')a+=normalTail(o,Y,2,ox,58,36)
 if(end==='R')a+=line(o+17,Y,o+54,Y,ox)+atom(o+75,Y,'R',ox)
 if(end==='A')a+=line(o+17,Y,o+45,Y,ox)+atom(o+72,Y,'CH₂',ox,23)+line(o+100,Y,o+121,Y,ox)
  +atom(o+148,Y,'CH₂',ox,23)+line(o+175,Y,o+208,Y,ox)
  +atom(o+224,Y,'O',plum)+line(o+240,Y,o+278,Y,plum)+atom(o+306,Y,'CH₃',plum,23)
 if(end==='B'){
  const p=o+72,q=o+151
  a+=line(o+17,Y,p-23,Y,ox)+atom(p,Y,'CH',ox,22)+line(p,Y-19,p,Y-44,ox)
   +atom(p,Y-63,'CH₃',ox,23)+line(p+24,Y,q-15,Y,plum)+atom(q,Y,'C',plum,23)
   +bond([q,Y+20],[q,Y+50],2,plum)+atom(q,Y+69,'O',plum,23)
   +line(q+16,Y,q+51,Y,plum)+atom(q+68,Y,'O',plum,23)
   +line(q+86,Y,q+119,Y,ox)+atom(q+154,Y,'C₄H₉',ox,23)
 }
 return a
}
topic('gluebrief','52P',7,108,'医用胶的改性要验证什么',
 '项目成果 结构改造 医用胶 504 508 酯交换 降解 改性 交联 聚合 调控',
 '先看原单体的反应部位，再选一个改性目标。比较改造部位、实现改造的反应和需要实测的性能。',
 [
  ['性能需求','需要快速固化，先看反应部位','以 504 的单体为例。正丁基用四个碳的折线表示。图中的性能要求是设计目标，不能据结构图作医疗安全判断。','哪些结构与快速固化有关，哪些还可用来调节材料性能？','C=C 是加聚部位。相邻氰基和酯基的吸电子作用使双键易受亲核进攻。酯基的醇残基可改变。',108,'项目成果 · 举例'],
  ['调控反应','有水分时，双键能参与加聚','示意微量水分等可引发的聚合。只画一段重复单元，未画引发和终止过程，也不表示医用操作。','两条伸出括号的键接向哪里？哪两个基团仍留在链上？','两条键分别连接相邻重复单元。原 C=C 的两个碳进入主链，氰基和酯基保留。固化时间和放热都需要测定。',106,'图 2-5-2 · 补图'],
  ['改链长','想增加柔韧性，先比较烷基','将酯中与氧相连的直链烷基从正丁基换成正辛基。X 表示 CH₂=C(CN)—，两行的 X 相同。','为什么比较聚合放热时，还必须说明取样量？','按资料，延长碳链有助于提高柔韧性、降低聚合热。等质量样品中双键物质的量不同，放热和温升需在可比条件下测定。',107,'资料 1 · 推演'],
  ['引入醚键','用酯交换引入含醚键的侧链','从甲酯出发，与 HOCH₂CH₂OCH₃ 在催化剂作用下做酯交换，可构思图 A 的结构。另生成甲醇，需控制竞争聚合。','新出现的氧原子是否都在容易水解的酯基中？','图 A 的侧链多了醚键。含氧数增加不能直接说明更容易水解。还要比较吸水、降解和降解产物。',107,'图 2-5-3 A · 推演'],
  ['增加酯基','想改变降解速度，找新增酯基','按图 B 标出侧链上的第二个酯基。结构上增加了可水解的部位，实际降解速率还取决于环境和聚合物形态。','即使材料降解加快，能否直接判定更适合作医用胶？','还要检测黏合强度能否维持足够时间，以及降解产物有无危害。每项改性都需回到性能需求。',107,'图 2-5-3 B · 推演'],
  ['评估交联','双键较多，能否形成网络','按图 C 展示连接次序，不指定双键构型。两个共轭双键提供不同反应可能，不能由双键数直接断言已交联。','若希望提高耐水性，除了画出新的双键还要验证什么？','要验证是否形成交联网络、耐水性是否提高，还要检验柔韧性、放热和生物相容性。仅凭结构不能给出临床结论。',107,'图 2-5-3 C · 推演']
 ],i=>{
  let a=''
  if(!i)a+=cyanoCore({X:182,outer:blue,middle:blue,acyl:jade,ox:jade})+pill(569,173,322,'吸电子基团活化双键',0)+pill(569,224,322,'双键参与加聚',1)
  if(i===1){
   // Two backbone bonds leave opposite sides of a single repeat unit.
   a+=polyCyano()+pill(640,66,243,'水分等引发',1)
    +pill(640,126,243,'成链、固化',0)+pill(640,186,243,'还要测放热',3)
  }
  if(i===2){
   a+=each(2,j=>{
    const y=66+110*j
    return pill(79,y-10,126,j?'508':'504',j)+atom(231,y,'X—C(=O)—O',ink,23)
     +normalTail(283,y,j?8:4,colors[j],48,30)
     +atom(713,y-8,j?'8 个碳':'4 个碳',colors[j],21)
   })+txt(389,225,'只数醇残基上的碳，酰基保持不变',muted,21)
  }
  if(i===3||i===4)a+=cyanoCore({X:190,end:i===3?'A':'B',outer:blue,ox:jade})
   +pill(515,219,433,i===3?'图 A　新增醚键，仍是一个酯基':'图 B　侧链上再多一个酯基',2,21)
  if(i===5)a+=cyanoCore({X:373,start:'diene',end:'R',outer:plum})
   +pill(159,189,286,'两个共轭的 C=C',2)+pill(601,189,280,'交联程度要实测',3)
  return [a,three('设计着眼点 结构依据 验证项目',[
   ['快速固化','活化的双键','固化时间'],['聚合反应','双键参与加聚','反应放热'],['柔韧性','烷基长度','弯曲性能'],
   ['侧链极性','新增醚键','吸水与降解'],['降解行为','新增酯基','降解产物'],['耐水性','两个 C=C','交联程度']
  ][i])]
 })
function polyCyano(){
 return atom(124,126,'CH₂',blue)+atom(272,126,'C',blue)
  +line(20,126,96,126,blue,4)+line(152,126,256,126,blue,4)+line(288,126,463,126,blue,4)
  +line(272,107,272,73,jade)+atom(272,54,'C',jade)
  +bond([288,54],[341,54],3,jade,0,0,3,7)+atom(357,54,'N',jade)
  +line(272,146,272,184,jade)+atom(272,203,'C',jade)
  +bond([255,203],[200,203],2,jade)+atom(181,203,'O',jade)
  +line(289,203,328,203,jade)+atom(345,203,'O',jade)
  +line(362,203,381,203,jade)+atom(397,203,'R',jade)
  +path('M80 15 H60 V235 H80 M410 15 H430 V235 H410',ink,3)
  +atom(449,228,'n',ink,22)+txt(123,53,'R 为正丁基',muted,20)
}

// Vertex numbering follows the neutral artemisinin model in models.json.
// The carbon at vertex 6 is the lactone carbonyl before reduction. The
// companion drawing is a connectivity graph, deliberately without wedges.
const arteAtoms=[[48,8],[48,40],[91,62],[91,105],[48,127],[48,167],[6,187],[6,229],
 [-36,167],[-36,127],[6,105],[6,62],[-20,30],[-72,30],[-102,63],[-87,108],
 [-51,61],[-24,89],[-145,58],[90,188],[-46,229]]
const arteLinks=[[0,1],[1,2],[1,11],[2,3],[3,4],[4,5],[4,10],[5,6],[5,19],[6,7],[6,8],[8,9],
 [9,10],[9,15],[10,11],[10,17],[11,12],[12,13],[13,14],[14,15],[14,16],[14,18],[16,17]]
function arte(x,methyl){
 const pt=i=>[x+arteAtoms[i][0],arteAtoms[i][1]],isO=j=>[7,8,15,16,17].includes(j)
 return arteLinks.map(([j,k])=>bond(pt(j),pt(k),k===7&&!methyl?2:1,k===7?jade:j===16?plum:ink,
  isO(j)?12:0,isO(k)?12:0,2.8,7)).join('')
  +[7,8,15,16,17].map(j=>atom(...pt(j),'O',j===7?jade:j>15?plum:ink,20)).join('')
  +(methyl?bond(pt(7),pt(20),1,jade,13,0):'')
}
topic('targets','531',0,114,'合成目标从哪里来',
 '有机合成的任务 目标 天然产物 尿素 青蒿素 蒿甲醚 新分子设计 结构测定 性能验证',
 '从合成已有天然物质、改造天然分子、按功能设计分子三个角度讲目标。末步回到路线设计和产物检验。',
 [
  ['已有物质','天然已有的分子也能人工合成','第 114 页提及维勒在 1828 年合成尿素。补画氰酸铵转化为尿素的组成和连接方式，不描述反应机理。','元素和原子数相同，能否说明已经得到了尿素？','氰酸铵可写作 NH₄⁺ 和 OCN⁻，尿素为 O=C(NH₂)₂。原子总数相同，成键方式不同，需要验证产物结构。',114,'引言 · 补图'],
  ['改造天然物','从青蒿素到蒿甲醚','两图只表示原子连接，线端和折点省略碳氢。紫色为保留的过氧桥，绿色为改造部位。蒿甲醚的立体构型见教材图 3-1-1。','绿线处连着的氧，在两种分子里分别怎样成键？','青蒿素的内酯羰基 C=O 经还原、醚化等转变，蒿甲醚相应位置变为 CH—OCH₃。两图作结构对照，不代表一步反应。',114,'图 3-1-1 · 对照'],
  ['从需求出发','从快速固化需求反推结构','用前一章的医用胶作设计实例。先提出需要的性能，再提出分子应有的结构特征。候选结构仍需合成和验证。','只要有 C=C，就一定能满足常温快速固化的要求吗？','仅有双键不够。邻近的氰基和酯基会影响双键的活性，侧链也会影响材料性能。还要分别检验反应和材料。',106,'图 2-5-2 · 应用'],
  ['检验目标','得到样品以后还要检验','正式放大要经过进一步工艺、安全等评估。此处强调教材中结构测定、性能检验与改进路线之间的关系。','若得到预定分子，性能却未达要求，首先要重新检查什么？','核实样品纯度和测试条件，必要时调整目标结构。若结构本身不符合预期，则需检查路线、反应和分离过程。',115,'图 3-1-3 · 归纳']
 ],i=>{
  let a=''
  if(!i)a+=pill(146,32,256,'氰酸铵',1)+pill(594,32,275,'尿素',0)
   +atom(67,129,'NH₄⁺',blue,26)+atom(194,129,'OCN⁻',blue,26)+arrow(296,129,444,129)
   +atom(501,129,'H₂N',ink,24)+line(531,129,578,129,jade)+atom(594,129,'C',jade)
   +line(611,129,661,129,jade)+atom(693,129,'NH₂',ink,24)
   +bond([594,110],[594,92],2,jade)+atom(594,75,'O',jade)
   +bar('两侧都含 1 个 C、4 个 H、2 个 N 和 1 个 O',1)
  if(i===1)a+=arte(172,false)+arte(667,true)+txt(372,40,'左　青蒿素',ink,22,640)
   +txt(372,79,'C₁₅H₂₂O₅',muted,21)+line(279,100,465,100,edge,2)
   +txt(372,129,'右　蒿甲醚',jade,22,640)+txt(372,166,'C₁₆H₂₆O₅',muted,21)
   +txt(372,219,'保留 O—O 桥',plum,20,640)
  if(i===2)a+=cyanoCore({X:163,end:'R',outer:blue,acyl:jade,ox:jade})
   +pill(621,45,264,'常温快速固化',1)+arrow(621,73,621,112,blue)
   +pill(621,142,264,'易聚合的双键',0)+txt(621,210,'还要考虑安全性',muted,21)
  if(i===3){
   const parts=['定目标','设计路线','合成与纯化','检验']
   a+=parts.map((t,j)=>{
    const x=86+190*j
    return pill(x,98,153,t,j,22,60)+(j?arrow(x-108,98,x-83,98,muted):'')
   }).join('')+path('M656 64 V22 H276 V36',amber,3)+arrow(276,36,276,63,amber)
   +rect(384,5,171,37,white)+txt(469,24,'修正路线',amber,20,630)
   +arrow(656,135,656,172,jade)+pill(656,206,185,'达标再放大',0)
   +txt(260,181,'结构是否符合预期？',ink,21)+txt(260,222,'性质是否满足需求？',ink,21)
  }
  return [a,three('出发点 关键任务 本例依据',[
   ['已知分子','核对连接方式','尿素'],['天然产物','改变局部结构','蒿甲醚'],['性能需求','拟定候选结构','医用胶'],['已有样品','结构和性能','检验结果']
  ][i])]
 })

// The transformation chart on p117 gives a proposed synthesis, not an
// experimental recipe. Count carbons by their source, including the nitrile.
topic('gluepath','531',6,117,'乙烯的两个碳在医用胶哪里',
 '合成路线 乙烯 氯乙酸 酯化 取代 氰基 甲醛 加成 脱水 医用胶 504 碳骨架',
 '逐步追踪原式的 2 个碳、醇带来的 4 个碳、腈基的 1 个碳和甲醛的 1 个碳。颜色追踪碳的来源。',
 [
  ['从乙烯出发','同一对碳，从烯烃到羧酸','第 117 页为学生提出的合成路线。图中只追踪主要有机物，省略小分子产物。蓝色为来自乙烯的两个碳。','哪一步增加了有机分子中的氧原子数，哪一步只减少了氢？','水合引入一个氧。乙醇氧化为乙醛时少两个氢，氧数不变。乙醛氧化为乙酸又增加一个氧。',117,'交流研讨 · 改绘'],
  ['羧基旁取代','为何要在羧基旁边引入氯','羧基相邻碳的一个 H 被 Cl 取代，得到氯乙酸。这里只追踪连接次序，未给出实际氯化工艺。','为什么不能把氯写到原来羟基所在的位置？','后续需要在邻近羰基的碳上引入氰基。若换掉羧基中的 OH，得到的是酰氯，氯的位置不符合原路线。'],
  ['接入正丁基','酯化让分子增加四个碳','与 1-丁醇进行酯化。绿色折线的三个转折点和一个线端共表示四个碳。氯仍在原来的位置。','得到六个碳的分子，能否说已形成连续的六碳链？','不能。正丁基通过酯基中的氧连接，四个碳和原来的两个碳之间隔着一个氧。'],
  ['引入氰基','氯被碳端取代，生成新的碳碳键','按原图以 NaCN 提供腈基的碳，画出取代产物。含氰试剂剧毒，此图仅用于分析教材中的结构变化。','氰基的碳是否属于目标分子的一部分？','是。原来连 Cl 的碳现在连着 —C≡N 的碳。这个新碳一直保留到目标分子中。'],
  ['引入羟甲基','第八个碳来自甲醛','依教材简化路线画出加成后的羟基中间体。甲醛的羰基碳与原来连着氰基的碳相连。','甲醛的氧是否成为最终酯基的一部分？','按这一路线，甲醛的羰基变成羟甲基。该羟基在下一步净脱水中失去，酯基早已存在。'],
  ['脱水成键','最后形成的是一个新双键','末步从相邻的两个碳上净脱去一分子水。上图是理想化的结构变化，未展开聚合等副反应或实际工艺。','末端 CH₂ 来自原料乙烯吗？','它来自甲醛。双键的另一个碳和酯羰基碳才来自乙烯。另有正丁基的四个碳和腈基的一个碳，共八个碳。']
 ],i=>{
  let a=''
  if(!i){
   const formulas=['CH₂=CH₂','CH₃CH₂OH','CH₃CHO','CH₃COOH']
   a+=formulas.map((s,j)=>pill([115,650,650,115][j],j<2?41:201,207,s,1,25,64)).join('')
    +arrow(233,42,533,42)+txt(382,80,'H₂O、H⁺',jade,21)
    +arrow(650,83,650,160)+txt(478,122,'O₂、催化剂、加热',jade,21)
    +arrow(533,201,233,201)+txt(382,233,'进一步氧化',jade,21)+disc(70,122,22,'2',blue,23)
    +txt(206,121,'两个碳都保留',blue,21,620)
  }else if(i<3){
   a+=atom(92,92,'Cl',amber)+line(115,92,201,92,amber,4)+atom(231,92,'CH₂',blue)
    +line(258,92,334,92,blue)+atom(351,92,'C',blue)+bond([351,72],[351,44],2,ink)
    +atom(351,24,'O',ink)+line(368,92,428,92,ink)+atom(452,92,i===1?'OH':'O',ink)
   if(i===1)a+=pill(607,92,213,'保留羧基',1)+txt(390,151,'转化示意，省略其他物质',muted,21,600)
    +bar('CH₃COOH　→　ClCH₂COOH',3,209,24)
   else a+=normalTail(452,92,4,jade,63,35)+bar('1-丁醇  CH₃(CH₂)₂CH₂OH　提供正丁基',0)
  }else{
   a+=cyanoCore({X:231,start:['nitrile','added','alkene'][i-3],acyl:blue,middle:blue,ox:jade,nitrile:plum,outer:amber})
    +pill(548,159,386,['紫色　腈基含 1 个新碳','橙色　甲醛引入 1 个新碳','橙色　甲醛的碳成为 CH₂'][i-3],i===3?2:3,21,43)
    +txt(548,220,['2 + 4 + 1 = 7','2 + 4 + 1 + 1 = 8','C₈H₁₁NO₂'][i-3],ink,24,660)
  }
  return [a,three('本步转化 累计碳数 本步产物',[
   ['水合、氧化','2','乙酸'],['取代','2','氯乙酸'],['酯化','6','氯乙酸正丁酯'],
   ['取代','7','氰乙酸正丁酯'],['加成','8','羟基中间体'],['消去','8','504 单体']
  ][i])]
 })

// P124, no.5. The carbon at the original aromatic aldehyde (blue) becomes
// position 4 of the lactone. Acetaldehyde donates positions 3 and 2 (green).
function hydroxyAldol(i){
 const r=cycle(103,122,65,-Math.PI/6),y=155
 let a=r.art+appendRing(r,0,2.06,'OH',plum)+line(...r.pt(1),239,y,ink)
 if(!i)return a+atom(258,y,'C',blue)+bond([258,y-19],[258,100],2,blue)+atom(258,79,'O',blue)
   +line(274,y,317,y,ink)+atom(337,y,'H')
   +atom(404,y,'+')+atom(507,y,'CH₃',jade)+line(535,y,604,y,jade)
   +atom(621,y,'C',jade)+bond([621,y-19],[621,100],2,jade)+atom(621,79,'O',jade)
   +line(638,y,688,y,ink)+atom(708,y,'H')+pill(557,30,381,'乙醇经氧化提供乙醛',0,21,42)
   +txt(199,220,'邻羟基苯甲醛 · 7 个碳',blue,21,620)
   +txt(604,220,'乙醛 · 2 个碳',jade,21,620)
 a+=atom(262,y,'CH',blue)+bond([287,y],[370,y],i===1?1:2,i===1?amber:jade,0,0,i===1?5:3)
  +atom(397,y,i===1?'CH₂':'CH',jade)+line(424,y,509,y,jade)+atom(526,y,'C',jade)
  +bond([526,y-19],[526,100],2,jade)+atom(526,79,'O',jade)+line(542,y,615,y,jade)
  +atom(641,y,i===1?'H':'OH',i===1?ink:amber)
 if(i===1)a+=line(262,136,262,106,blue)+atom(262,86,'OH',blue)
  +pill(579,30,314,'新键连接两个片段',3,21)
  +txt(518,219,'β-羟基醛　碳原子总数 9',muted,22)
 else a+=pill(563,30,382,'醛基选择性氧化成羧基',3,21)
  +txt(538,220,'先形成 —CH=CH—CHO，再氧化',muted,21)
 return a
}
function lactone(){
 const r=cycle(153,123,74,-Math.PI/6),a=r.pt(0),b=r.pt(1)
 const [x,y]=a,u=x+64,v=x+128
 return r.art+bond(a,[u,y-37],1,plum,0,18)+atom(u,y-37,'O',plum)
  +bond([u,y-37],[v,y],1,plum,18,0,4.2)+line(v,y,v,y+74,jade)
  +bond([v,y],[v+50,y-29],2,jade)+atom(v+67,y-39,'O',jade)
  +line(...b,u,y+111,blue)+line(u,y+111,v,y+74,ink)
  +line(u+2,y+97,v-11,y+67,ink,2.8)
  +circle(u,y+111,6,blue)+circle(v,y+74,6,jade)+circle(v,y,6,jade)
  +line(451,17,451,232,edge,2)
  +pill(621,39,262,'酚羟基与羧基',2)
  +arrow(621,68,621,111,plum)+atom(621,141,'分子内成酯',plum,22)
  +txt(621,202,'C₉H₆O₂ + H₂O',ink,23,650)
}
function oxide(x,y,c=jade){
 return atom(x-55,y,'CH₂',c,22)+atom(x+55,y,'CH₂',c,22)+line(x-29,y,x+29,y,c)
  +bond([x-53,y],[x,y+63],1,c,20,17)+bond([x+53,y],[x,y+63],1,c,20,17)+atom(x,y+63,'O',c)
}
topic('coumarinroute','531',14,124,'追踪新碳键与原子去向',
 '第5题 第6题 香豆素 羟醛缩合 邻羟基苯甲醛 乙醇 乙醛 环氧乙烷 原子利用率 绿色合成',
 '前四步按颜色追索香豆素的新碳键，后两步切换到环氧乙烷，对齐两条路线的目标产物。下方数据只按题给净反应计算。',
 [
  ['两段原料','第 5 题 · 七个碳怎样接上两个碳','把乙醇先氧化成乙醛。苯环上两个基团在邻位。蓝色标出芳香醛的羰基碳，绿色标出乙醛的两个碳。','哪个原料有能参与教材第 116 页反应的 α-H？','乙醛中甲基与醛基直接相邻，有 α-H。邻羟基苯甲醛的醛基直接连芳环，邻接的那个环碳没有氢。',124,'第 5 题 · 解析'],
  ['接长碳链','第 5 题 · 标出新形成的碳碳键','按题设路线画出羟醛加成产物，忽略乙醛自缩合等竞争过程。橙色标出新形成的碳碳单键。','哪个醛基转成了醇羟基，哪个醛基还保留着？','芳香醛的羰基碳与乙醛的 α 碳相连，前者成为带 OH 的碳，乙醛原有的醛基保留。',124,'第 5 题 · 解析'],
  ['脱水氧化','第 5 题 · 两步得到不饱和酸','β-羟基醛脱水形成不饱和醛，再选择性氧化醛基。连写的结构简式没有规定双键构型，不能直接判定能否关环。','若不加选择地用强氧化剂，这一步有什么风险？','新形成的双键也可能被氧化。这里只表达 —CHO 变成 —COOH 的目标，需选择能保留双键和酚羟基的条件。',124,'第 5 题 · 解析'],
  ['成环','第 5 题 · 形成六元内酯环','羧基和邻位酚羟基需要空间上接近。使芳基和羧基位于双键同侧的构型有利于关环，反式前体需先异构化。','环上多出的三个碳能否在两种原料中逐一找到？','蓝点来自芳香醛的羰基，绿点来自乙醛。酚羟基的氧进入内酯环。整个分子有九个碳，净失去一分子水。',124,'第 5 题 · 解析'],
  ['经典法','第 6 题 · 氯原子最后到了哪里','把氯代乙醇法第一步乘 2，相加消去中间体和水。以 2 mol 环氧乙烷为基准，HCl 和 CaCl₂ 按题给反应计。','两步合起来，目标产物中有没有氯原子？','没有。4 mol 氯原子分别进入 2 mol HCl 和 1 mol CaCl₂。目标产物 88 g，净反应物合计 272 g。',124,'第 6 题 · 解析'],
  ['直接氧化','第 6 题 · 同样制取两摩尔产物','近代路线按理想目标反应计算。取 C 12、H 1、O 16、Cl 35.5、Ca 40。条形只表示理论原子利用率。','原子利用率为 100%，能否推出实际收率也是 100%？','不能。直接氧化的理论原子利用率更高，避开氯代物和含氯副产物。实际还要考察选择性、能耗、排放和安全。',124,'第 6 题 · 解析']
 ],i=>{
  let a=''
  if(i<3)a+=hydroxyAldol(i)
  if(i===3)a+=lactone()
  if(i===4)a+=txt(377,29,'2C₂H₄ + 2Cl₂ + Ca(OH)₂  →  2C₂H₄O + 2HCl + CaCl₂',ink,23,650)
   +pill(105,130,173,'2 mol Cl₂',3)+arrow(206,130,289,83,amber)
   +arrow(206,130,289,177,amber)+pill(383,83,165,'2 mol HCl',3)+pill(383,177,165,'1 mol CaCl₂',3)
   +oxide(629,98)+txt(629,212,'目标产物不含氯',jade,20,620)
  if(i===5)a+=atom(134,62,'2C₂H₄ + O₂',ink,23)+arrow(234,62,424,62)+atom(328,26,'催化剂',jade,21)
   +atom(474,62,'2')+oxide(608,62)
   +each(2,j=>{
    const p=j?1:88/272,y=164+j*53
    return txt(96,y,j?'直接氧化':'氯代乙醇法',muted,20,610)+rect(205,y-15,419,30,pale,7)
     +rect(205,y-15,p*419,30,j?jade:amber,7)+atom(698,y,j?'100%':'32.4%',j?jade:amber,21)
   })
  return [a,three(i<4?'碳原子数 结构改变 本步产物':'目标质量 净反应物质量 原子利用率',[
   ['7 + 2','生成醛基','乙醛'],['9','新增 C—C','β-羟基醛'],['9','脱水、氧化','不饱和酸'],['9','分子内酯化','香豆素'],
   ['88 g','272 g','约 32.4%'],['88 g','88 g','100%']
  ][i])]
 })

// P125 no.7. The page gives a flawed route. Stages 3–5 are an application
// of the protection idea on p155, not a claimed laboratory procedure.
function fourCarbon(i){
 const masked=i===2||i===3,acid=i>2
 const c=i===1?amber:masked?plum:jade
 let a=atom(103,118,acid?'HOOC':'HOCH₂',blue,26)+line(149,118,275,118,ink)
  +atom(301,118,'CH',c,26)+bond([328,118],[452,118],masked?1:2,c,0,0,4.2,10)
  +atom(479,118,'CH',c,26)+line(505,118,631,118,ink)
  +atom(677,118,acid?'COOH':'CH₂OH',blue,26)
 if(masked)a+=line(301,96,301,50,c)+atom(301,29,'X',c)+line(479,96,479,50,c)+atom(479,29,'H',c)
 if(i===1)a+=path('M402 67 L366 101 L409 134 L378 166',amber,5)
  +pill(390,32,340,'热的酸性 KMnO₄ 溶液',3)
 if(!i)a+=txt(390,35,'ClCH₂—CH=CH—CH₂Cl',ink,24)+arrow(126,35,126,82,blue)+arrow(654,35,654,82,blue)
 if(i===4)a+=pill(390,37,313,'恢复中间的双键',0)
 return a
}
function acidStereo(x,z){
 const y=119
 return atom(x-43,y,'C')+atom(x+43,y,'C')+bond([x-26,y],[x+26,y],2,jade)
  +each(2,j=>{
   const dir=j?1:-1,flip=!z&&j
   return each(2,k=>{
    const side=k?1:-1,isH=flip?!k:k
    const u=x+dir*(isH?124:126),v=y+side*69
    return bond([x+dir*43,y],[u,v],1,isH?muted:blue,18,isH?17:37,3)
     +atom(u,v,isH?'H':j?'COOH':'HOOC',isH?muted:blue,21)
   })
  })
}
topic('protectfour','531',15,125,'保留四碳骨架和中间的双键',
 '第7题 丁烯二酸 二氯丁烯 丁烯二醇 官能团保护 选择性 氧化 加成 消去 顺丁烯二酸 反丁烯二酸',
 '前两步核对第 7 题的原设计。再按第 155 页的保护思路推演一种候选路线，保持四个碳的位置不变。最后辨认构型。',
 [
  ['先看题设','第 7 题 · 两端的氯换成羟基','从题给的 1,4-二氯-2-丁烯出发。以 NaOH 水溶液加热，按题意先得到二醇。以下结构简式不指定顺反。','目标要求改变哪些部位，哪些结构还必须保留？','希望两端的 —CH₂OH 氧化为 —COOH，保留中间 C=C 和连续的四碳骨架。',125,'第 7 题 · 原设想'],
  ['找出冲突','第 7 题 · 直接强氧化的缺陷','图中折线表示双键有被氧化断裂的风险。不可把热酸性高锰酸钾对该二醇的作用只写为两端氧化。','若双键也发生氧化断裂，原有四个碳还能连在一起吗？','不能。即使两端都能氧化成羧基，中间的碳碳键一旦断裂，也得不到目标分子。',125,'第 7 题 · 解析'],
  ['先保护','用卤化氢加成暂时保护双键','X 代表卤素。借用第 155 页丙烯醛的保护思路，设想先用 HX 加成。此处是候选路线，需检查醇羟基是否也会被取代。','这一步是否让原来的两个双键碳都保留下来？','是。X 和 H 分别加到原双键两端，两个碳仍直接相连。随后必须能移去它们，恢复原位双键。',155,'保护思路 · 类比'],
  ['改两端','只让两个伯醇部位变为羧基','在暂时没有 C=C 的结构上，考虑将两端氧化为羧基。须验证氧化条件能否保留 C—X，并避免其他副反应。','为什么这一步还要留下 C—X 键？','卤素将为下一步消去提供位置。图中只表达保留 C—X 的氧化目标，不保证一个指定氧化剂就能定量实现。',125,'第 7 题 · 候选方案'],
  ['恢复双键','消去后还需得到游离二酸','可考虑在足量碱的醇溶液中加热消去，再酸化羧酸盐。只表示有机物的净结构变化，需检验取代等竞争反应。','消去为什么还要考虑碱的用量和最后的酸化？','两个羧基也会与碱反应。理想情况下消去相邻的 H、X，恢复双键，再经酸化得到丁烯二酸。',125,'第 7 题 · 候选方案'],
  ['核对构型','结构简式没有指定顺式或反式','并列两个可能的构型，不表示产物比例。双键被暂时转成单键后可以转动，恢复双键时不保证回到原构型。','只凭 HOOCCH=CHCOOH 能否判断一定得到顺式？','不能。左侧两个羧基在双键同侧，右侧在异侧。若目标限定其中一种，路线还要解决立体选择性和分离问题。',125,'第 7 题 · 边界']
 ],i=>{
  let a=''
  if(i<5)a+=fourCarbon(i)+bar([
   'NaOH 水溶液、加热　两端分别取代',
   '双键若断裂，四碳骨架不再完整',
   '加成 HX，保留 C—C　需检验羟基相容性',
   '氧化两端，要求保留 C—X',
   '足量碱的醇溶液、加热消去　再酸化'
  ][i],[1,3,2,1,0][i])
  else a+=acidStereo(193,true)+line(390,10,390,238,edge,2)+acidStereo(585,false)
   +txt(193,229,'顺丁烯二酸',blue,21)+txt(585,229,'反丁烯二酸',blue,21)
  return [a,three('阶段 两端基团 中间结构',[
   ['题设取代','—CH₂OH','C=C'],['氧化风险','—CH₂OH','可能断裂'],
   ['候选加成','—CH₂OH','C—C'],['两端氧化','—COOH','C—C'],['消去、酸化','—COOH','C=C'],['检查构型','—COOH','顺式或反式']
  ][i])]
 })

// P132–135. The history passage concerns adoption for structure work.
// The years below are examples from the textbook, not priority claims.
function measurementHistory(i){
 if(!i){
  const x=t=>59+(t-1800)*4.09
  return line(x(1800),123,x(1960),123,muted,3)+each(9,j=>{
   const t=1800+j*20
   return line(x(t),115,x(t),131,muted,2)+txt(x(t),159,t,muted,18)
  })+circle(x(1805),123,9,blue)+circle(x(1952),123,9,jade)
   +line(x(1805),113,x(1805),68,blue,3)+line(x(1952),113,x(1952),68,jade,3)
   +pill(150,37,272,'1805　提取样品',1)+pill(614,37,293,'1952　合成确证',0)
   +bar('吗啡　分离样品和确证结构相隔约 150 年',1)
 }
 if(i===1){
  return each(4,j=>{
   const h=[8,11,1,2][j]*9,x=107+j*186
   return txt(x,23,['C　1.6 mol','H　2.2 mol','N　0.2 mol','O　0.4 mol'][j],colors[j],21,630)
    +each([8,11,1,2][j],k=>rect(x-49,177-k*9,98,7,colors[j],3))
    +atom(x,169-h,[8,11,1,2][j],colors[j],21)
  })+line(21,188,759,188,edge,2)+atom(390,218,'最简整数比  8 ∶ 11 ∶ 1 ∶ 2',ink,23)
 }
 if(i===2){
  return rect(48,10,217,180,pale,6,edge)+line(64,165,249,165,muted,2,'5 5')
   +line(64,26,249,26,blue,2,'5 5')+each(3,j=>circle(157,62+37*j,10,colors[j]))
   +arrow(299,164,299,35,blue)+txt(157,221,'纸色谱 · 斑点',muted,21,620)
   +path('M399 23 V175 H752',ink,3)
   +path('M404 169 H428 C451 169 443 71 465 71 C487 71 478 169 503 169 H521 C548 169 540 33 564 33 C588 33 572 169 611 169 H639 C661 169 656 107 675 107 C694 107 692 169 713 169 H747',jade,3)
   +txt(574,221,'气相色谱 · 按保留时间分离',muted,20,620)
 }
 if(i===3){
  const x=m=>28+(m-9)*6
  return txt(233,24,'戊烷的部分离子',blue,22,620)+line(24,116,432,116,muted,2)
   +[15,29,43,57,72].map(m=>circle(x(m),116,8,m===72?jade:blue)+txt(x(m),151,m,ink,20,650)).join('')
   +arrow(x(43),77,x(43),102,blue)+txt(x(43),58,'最强峰',blue,19)
   +txt(x(72),58,'M⁺·',jade,19,640)+arrow(x(72),77,x(72),102,jade)
   +txt(235,189,'m/z',muted,21)+line(464,17,464,227,edge,2)
   +pill(617,43,271,'医用胶样品',0)+atom(617,99,'相对分子质量 153',jade,21)
   +txt(617,147,'153 ÷ 153 = 1',ink,21)+atom(617,200,'C₈H₁₁NO₂',blue,25)
 }
 if(i===4){
  const peaks=[[2237,'C≡N'],[1732,'酯中 C=O'],[1616,'C=C'],[1188,'C—O—C']]
  return txt(388,22,'图中标出的四处吸收　波数 / cm⁻¹',muted,21,620)
   +line(28,152,752,152,muted,2)+peaks.map(([v,label],j)=>{
    const x=27+(2400-v)*.515,u=94+196*j
    return pill(u,76,166,label,j,21)+line(u,100,x,148,colors[j],2.8)
     +circle(x,152,6,colors[j])+line(x,162,u,185,colors[j],2)
     +atom(u,209,v,colors[j],22)
   }).join('')
 }
 return atom(133,81,'C')+bond([151,81],[223,81],2)+atom(241,81,'C')
  +line(118,70,70,40,blue)+atom(47,27,'Hₐ',blue,22)+line(118,93,70,124,jade)+atom(47,139,'Hᵦ',jade,22)
  +line(258,70,304,40,ink)+atom(341,26,'C≡N',ink,21)
  +line(259,91,304,121,ink)+atom(353,137,'COOR',ink,22)
  +line(424,17,424,168,edge,2)
  +each(5,j=>{
   const x=469+63*j,v=[1,1,2,1,6][j]
   return rect(x-19,154-18*v,38,18*v,[blue,jade,plum,amber,amber][j],3)+atom(x,134-18*v,v,ink,21)
  })+bar('R = CH₂CH(CH₃)₂　氢谱积分比  1 ∶ 1 ∶ 2 ∶ 1 ∶ 6',1)
}
topic('measurements','532',8,132,'从分离样品到确定结构',
 '结构测定方法的发展 吗啡 元素定量 微量分析 色谱 红外 紫外 质谱 核磁共振 X射线衍射 医用胶',
 '对照方法发展史和同节医用胶案例，依次区分分离、定组成、定相对分子质量、辨官能团和分析氢环境。日期按教材叙述。',
 [
  ['方法史','能分离就能知道结构吗','教材用吗啡为例。1805 和 1952 是本页采用的两个节点，后者对应全合成确证。区间内还有结构提出、修正等工作。','为什么拿到样品与确定完整结构是两件事？','分离使研究对象较明确，完整结构还包括组成、原子连接和空间构型。传统化学分析往往需要多种反应逐项验证。',132,'正文 · 图解'],
  ['元素定量','定量分析回答原子比例','19 世纪的元素定量分析和 20 世纪初的微量分析是两项进展。图中用第 133 页 30.6 g 医用胶作计算实例。','氮气为 0.1 mol，为什么柱图中 N 为 0.2 mol？','每个 N₂ 有两个 N。由 CO₂ 和水求 C、H，按只含 C、H、N、O 用质量差求 O 为 6.4 g，即 0.4 mol。每格 0.2 mol。',133,'案例 · 数量换算'],
  ['色谱分离','分开组分，才能各自分析','教材介绍 20 世纪色谱技术对结构研究的推动。两图仅说明不同组分可以分开，无实测保留时间，不把年代当成发明优先权。','纸面的多个斑点和仪器记录的多个峰，能直接给出原子连接吗？','不能。斑点位置、出峰时间提供分离和比对信息，组分也可能重叠。确定连接方式还需要其他证据。',133,'方法史 · 示意'],
  ['质谱','相对分子质量怎样用','左侧为第 134 页戊烷图的部分 m/z 位置，不表示丰度。右侧另用第 133 页医用胶的数据，两个样品不能混用。','戊烷的最强峰对应 43，为什么相对分子质量取 72？','43 来自碎片，72 是这里指认的单电荷分子离子。医用胶的相对分子质量为 153，恰好等于实验式式量。',134,'图 3-2-5 · 读图'],
  ['光谱','吸收对应哪些化学键','紫外与可见光谱可研究生色团。这里取医用胶红外图中四处标注，横轴从大到小，只表示位置，不模拟吸收强度。','为什么看到 1732 cm⁻¹ 的吸收还需看其他区域？','该吸收提示羰基。结合 C—O 吸收和其他结构证据才支持酯基，不能仅凭一个吸收峰确定整个分子。',135,'图 3-2-6 · 标注'],
  ['核磁与衍射','氢谱看环境，衍射补充空间信息','柱高只表示氢谱积分。分子来自本节案例，是异丁酯。教材还介绍了 X 射线衍射对适宜晶体空间结构测定的作用。','末端双键的两个氢为何各占一份？另有六份来自哪里？','双键另一端连着不同的基团，两氢所处环境不同。异丁基中的两个甲基在通常非手性环境中等效，合计六个氢。',135,'图 3-2-7 · 解析']
 ],i=>[measurementHistory(i),three('方法或阶段 解决的问题 证据边界',[
  ['分离与确证','研究对象','还需定结构'],['元素定量','最简整数比','需相对分子质量'],['色谱','分离组分','可能重叠'],
  ['质谱','质量与碎片','需辨认离子'],['红外光谱','化学键','结合其他证据'],['核磁共振','氢的环境','还需空间信息']
 ][i])])

// P145. Draw a bisphenol A diglycidyl ether with n=0 for the terminal
// groups. A generic amine addition below is one possible ring opening.
function filmCut(x,two){
 const y=86
 return rect(x-157,141,314,74,ice,5,edge)+atom(x,178,'基材',blue,21)
  +(two?rect(x-157,12,314,74,ice,5,edge)+atom(x,49,'基材',blue,21):txt(x,47,'外界',muted,22))
  +rect(x-157,y,314,55,mint,0)
  +each(2,k=>path('M'+(x-147)+' '+(101+25*k)+' q17 -16 36 0 t36 0 t36 0 t36 0 t36 0 t36 0 t36 0 t36 0',jade,2.7))
}
function epoxyTriangle(x,y,d=1,tail=false){
 // x is the terminal CH2, x+78*d the substituted CH of the oxirane.
 const z=x+78*d,r=x+39*d
 return atom(x,y,'CH₂',jade,22)+atom(z,y,'CH',jade,22)+bond([x,y],[z,y],1,jade,25,21)
  +atom(r,y-65,'O',jade,22)+bond([x,y],[r,y-65],1,jade,19,16)+bond([z,y],[r,y-65],1,jade,19,16)
  +(tail?bond([z,y],[z+91*d,y],1,ink,22,26)+atom(z+91*d,y,'CH₂',ink,22):'')
}
function bisphenolAndEpoxide(){
 const r=cycle(138,93,48),s=cycle(330,93,48)
 return r.art+s.art+appendRing(r,3,2.13,'HO',blue,21)+appendRing(s,0,2.13,'OH',blue,21)
  +line(...r.pt(0),219,93,ink)+atom(234,93,'C')+line(249,93,...s.pt(3),ink)
  +each(2,j=>line(234,j?113:73,234,j?143:43,ink)+atom(234,j?162:25,'CH₃',ink,21))
  +atom(491,93,'+')+epoxyTriangle(551,111)+line(651,111,675,111,ink)
  +atom(714,111,'CH₂Cl',ink,22)+pill(234,215,274,'双酚 A',1)+pill(633,215,245,'环氧氯丙烷',0)
}
function epoxyModel(){
 return epoxyTriangle(33,104,1,true)+epoxyTriangle(747,104,-1,true)
  +line(228,104,265,104,ink)+atom(281,104,'O',blue)+line(298,104,365,104,blue)
  +atom(390,104,'Ar',blue)+line(415,104,482,104,blue)+atom(499,104,'O',blue)+line(515,104,552,104,ink)
  +txt(391,32,'n = 0　两端保留环氧基',jade,22,640)
  +bar('Ar 在本图代表双酚 A 的 —C₆H₄—C(CH₃)₂—C₆H₄—',1,208,21)
}
topic('coating','533',9,145,'树脂怎样成膜和黏合',
 '涂料 成膜物质 黏合剂 502 α-氰基丙烯酸酯 AB胶 环氧树脂 双酚A 环氧氯丙烷 胺类 交联',
 '先比较保护膜和黏合层的位置，再对照瞬间胶与环氧树脂。用局部结构解释为什么胺类固化剂要单独保存。',
 [
  ['膜与胶','同样成膜，位置有什么不同','左图为涂料中的树脂成膜，右图为两层基材之间的黏合层。线条只示意聚合物，忽略添加剂和真实尺度。','为何考察外墙涂料和黏合剂时，要关心不同的性能？','涂料常要求遮护、耐候和防水。黏合剂既要与两个表面良好结合，也要使黏合层本身有足够的强度。',145,'用途 · 剖面示意'],
  ['瞬间胶','502 怎样快速聚合','以 α-氰基丙烯酸乙酯为例。相邻的氰基和酯基活化双键，微量水分等可引发聚合，生成物连接两个表面。','502 和后面介绍的环氧 AB 胶，固化部位相同吗？','这里是单体中的碳碳双键参与加聚。下面的室温型环氧胶涉及环氧基与胺反应，两者要区分。',145,'黏合剂 · 举例'],
  ['环氧原料','双酚 A 和环氧氯丙烷','教材介绍在碱性条件下由两种原料制备环氧树脂。蓝色标出两个酚羟基，绿色为含一个氧和两个碳的三元环。','为什么环氧氯丙烷中的氧不能看作羟基氧？','三元环上的氧与两个碳成键，没有 O—H 键。双酚 A 的两个羟基都直接连在苯环上。',145,'资料在线 · 改绘'],
  ['环氧两端','先辨认树脂两端的反应部位','取原式 n = 0 的双酚 A 二缩水甘油醚作简化示例。Ar 代表图示二价片段，两个苯环均为对位连接。','若 n 增大，教材图中还会增加什么结构？','中间还含 —O—Ar—O—CH₂—CH(OH)—CH₂— 链节。末端环氧基可与适宜固化剂反应，不应把整条链都画成环氧环。',145,'树脂结构式 · 特例'],
  ['胺开环','一个氨基怎样打开环氧环','画出伯胺在较少取代的碳上开环的一种净结果。左端 R 和胺中的 R′ 分别代表其余结构，不展开质子转移。','三元环少了哪一根键，又多出哪一根连接？','端位 CH₂ 与环氧基中的氧之间的键断开，和 N 形成 C—N 键。原环氧基中的氧成为邻碳上羟基的氧。',145,'室温固化 · 补图'],
  ['交联固化','为何要把 A、B 两组分分开','这里示意具有足够反应位点的环氧组分与多官能胺形成网络。图中的点是连接区域，不代表某一种原子或配方。','只看到两条分子链相连，就能证明形成了三维网络吗？','不能。还需足够多个能继续反应的连接位点和适当转化程度。两组分分开保存可防止提前固化。',145,'室温固化 · 示意']
 ],i=>{
  let a=''
  if(!i)a+=filmCut(182,false)+filmCut(598,true)+line(390,13,390,232,edge,2)
   +txt(182,235,'外表面的保护膜',jade,20)+txt(598,235,'两层间的黏合层',jade,20)
  if(i===1)a+=cyanoCore({X:177,end:'ethyl',outer:blue,acyl:jade,ox:jade})
   +arrow(508,95,623,95,blue)+txt(585,52,'微量水分',blue,20)
   +rect(638,58,124,74,mint,4)+each(3,j=>path('M647 '+(74+j*20)+' q12 -12 25 0 t25 0 t25 0 t25 0',jade,2.5))
   +pill(533,201,412,'C=C 参与加聚，形成黏合层',1)
  if(i===2)a+=bisphenolAndEpoxide()
  if(i===3)a+=epoxyModel()
  if(i===4){
   a+=atom(31,113,'R')+line(48,113,95,113,ink)+epoxyTriangle(195,113,-1)
    +atom(242,113,'+')+atom(307,113,'H₂NR′',plum,23)+arrow(358,113,429,113)
    +atom(456,113,'R')+line(471,113,496,113,ink)+atom(518,113,'CH',ink,22)
    +line(518,92,518,66,jade)+atom(518,46,'OH',jade,22)
    +line(541,113,578,113,ink)+atom(604,113,'CH₂',ink,22)
    +line(630,113,673,113,plum,4)+atom(714,113,'NHR′',plum,22)
    +bar('三元环打开　新形成 C—N 键和 O—H 键',2)
  }
  if(i===5){
   a+=pill(143,48,244,'A　环氧组分',0)+pill(143,158,244,'B　胺类固化剂',2)
    +atom(143,102,'+',ink,23)+arrow(277,103,406,103,muted)+txt(339,62,'开环',jade,20)
    +txt(339,145,'交联',plum,20)
   const p=(j,k)=>[455+j*82+k*10,33+k*77+(j%2)*14]
   a+=each(3,k=>each(4,j=>(j?line(...p(j-1,k),...p(j,k),jade,6):'')
    +(k&&((j+k)%2===0||j===1)?line(...p(j,k-1),...p(j,k),plum,6):'')))
   a+=each(3,k=>each(4,j=>circle(...p(j,k),10,mint,jade,3)))
    +txt(146,219,'使用前分开保存',muted,21)+txt(586,235,'网络示意',muted,20)
  }
  return [a,three('对象 关键部位 本步观察',[
   ['涂料与黏合剂','树脂层','位置不同'],['502 瞬间胶','活化双键','快速加聚'],['树脂原料','酚羟基、环氧基','碱性条件'],
   ['环氧组分','两个末端','三元环'],['环氧与胺','环上碳原子','开环加成'],['室温 AB 胶','多个反应位点','交联固化']
  ][i])]
 })

// P153. Number of oxygen atoms in the glycol chain = 4. The internal two
// are ether oxygens; only the two terminal OH groups are esterified.
function acrylicEnd(x,y,d=1){
 const b=x+64*d,c=x+122*d,o=x+174*d
 return atom(x,y,'CH₂',blue,21)+bond([x,y],[b,y],2,blue,23,21,2.7,7)+atom(b,y,'CH',blue,21)
  +bond([b,y],[c,y],1,blue,21,14)+atom(c,y,'C',blue,21)+bond([c,y-17],[c,y-38],2,blue)
  +atom(c,y-54,'O',blue,21)+bond([c,y],[o,y],1,blue,14,14)+atom(o,y,'O',jade,21)
}
function triEG(y,ester){
 let a=ester?acrylicEnd(30,y)+acrylicEnd(750,y,-1):atom(204,y,'HO',jade,21)+atom(576,y,'OH',jade,21)
 a+=each(3,j=>{
  const x=266+124*j
  const left=x-62+(j===0&&!ester?21:14),right=x+62-(j===2&&!ester?21:14)
  return atom(x,y,'CH₂CH₂',ink,19.6)+line(left,y,x-39,y,ink,2.8)+line(x+39,y,right,y,ink,2.8)
   +(j<2?atom(x+62,y,'O',plum,21):'')
 })
 return a
}
const butylAcrylate=(x,y)=>acrylicEnd(x,y)+normalTail(x+174,y,4,jade,48,30)
function acidByPropene(){
 return atom(106,83,'CH₂=CHCH₃',ink,23)+arrow(202,83,310,83)
  +atom(255,35,'O₂',jade,22)+txt(255,131,'钼铋系催化剂',muted,20)
  +atom(390,83,'CH₂=CHCHO',blue,22)+arrow(479,83,586,83)
  +atom(532,35,'O₂',jade,22)+txt(532,131,'选择性催化氧化',muted,20)
  +atom(683,83,'CH₂=CHCOOH',blue,22)+bar('2C₃H₆ + 3O₂ → 2C₃H₄O₂ + 2H₂O',1)
}
function butanolFromPropene(){
 return atom(120,90,'CH₃CH=CH₂',ink,23)+arrow(218,90,412,41)
  +arrow(218,90,412,142,amber)+txt(273,32,'CO + H₂',jade,22,620)
  +txt(268,157,'钴或铑催化',muted,20)
  +atom(544,41,'CH₃CH₂CH₂CHO',jade,23)+pill(711,41,98,'直链',0,19,37)
  +atom(544,142,'(CH₃)₂CHCHO',amber,23)+pill(711,142,98,'支链',3,19,37)
  +bar('取直链醛，催化加氢　CH₃CH₂CH₂CHO + H₂ → CH₃CH₂CH₂CH₂OH',0,214,20)
}
topic('monomerdesign','53P',4,153,'把两种单体拆回共同原料',
 '离子导体单体 合成路线设计 乙烯 丙烯 二缩三乙二醇二丙烯酸酯 丙烯酸丁酯 环氧乙烷 开环 酯化 羰基合成',
 '从两种目标单体的酯键逆推共同的酸和不同的醇。回到乙烯、丙烯等起始物正推，最后逐项核对酯基、醚键和双键。',
 [
  ['拆开酯键','找共同的酸，再找不同的醇','上方是二缩三乙二醇二丙烯酸酯，下方是丙烯酸正丁酯。蓝色为丙烯酰基，绿色标出酯的单键氧和下方正丁基，紫色为醚氧。','为什么上方单体需要两份丙烯酸，而下方只需一份？','沿酰基碳与单键氧之间逆推。上方两端都要酯化，中间对应二缩三乙二醇。下方只有一个酯基，对应 1-丁醇。',153,'项目活动 2 · 逆推'],
  ['共同的酸','从丙烯得到丙烯酸','第 154 页给出丙烯到丙烯醛的催化反应。后一步补充选择性催化氧化的思路，催化体系需另选。下式为理想总反应。','两次氧化分别要改造哪个位置，不能破坏哪个位置？','甲基先转成醛基，醛基再氧化成羧基。两步都要保留 C=C，不能把任意强氧化条件直接套用到这条路线。',154,'资料卡片 · 补全'],
  ['二元醇','用三个二碳单元得到二元醇','先由乙烯用氧气在银催化、加热下制环氧乙烷。一个环氧乙烷与水开环得乙二醇，再连续开环接入两个二碳单元。','为什么只写三个环氧乙烷，不代表一定只得到这一种醇？','这是目标分子的计量关系。端羟基还可能使更多环氧乙烷开环，需要控制反应并分离不同链长的产物。',154,'开环路线 · 计数'],
  ['一元醇','从丙烯构建四碳直链','丙烯与 CO、H₂ 在钴或铑催化体系中可生成不同骨架的醛。取正丁醛再加氢得到 1-丁醇。两支箭头不表示比例。','若不区分两种醛就继续反应，会对目标单体造成什么影响？','支链醛氢化后形成异丁醇，酯化会得到支链酯。要得到原图的正丁酯，必须考虑直链选择性和分离。',154,'资料卡片 · 推演'],
  ['二酯单体','二元醇的两端都参与酯化','按丙烯酸与二缩三乙二醇的酸催化酯化路线推演，加热并控制副反应。两端的羟基转成酯，保留两个内部醚氧。','为什么不能只看到两个酯基就结束核对？','还要核对两个 C=C 是否保留。两处可聚合的双键有利于后续交联，制备单体时需防止提前聚合。',153,'目标结构 · 正推'],
  ['丁酯单体','正丁醇只需酯化一次','按酸催化酯化路线推演。两种单体的制备均须考虑抑制过早聚合，反应图只给净计量，不是生产工艺。','两个单体都含有双键，为什么承担的结构作用不同？','丙烯酸正丁酯有一个可聚合双键，二酯单体有两个，可连接不同链段。共聚物还需与锂盐复合，才能讨论离子传导。',153,'目标结构 · 正推']
 ],i=>{
  let a=''
  if(!i)a+=triEG(78,true)+line(16,118,764,118,edge,2)+butylAcrylate(30,209)
   +pill(581,185,331,'上方两处　下方一处',1)+txt(581,228,'比较酯基的数目',muted,19)
  if(i===1)a+=acidByPropene()
  if(i===2)a+=pill(105,46,168,'3 个乙烯',1)+arrow(207,46,295,46)+txt(251,89,'O₂、Ag',muted,20)
   +atom(326,46,'3')+oxide(440,46)+atom(553,46,'+')+atom(627,46,'H₂O',blue,23)
   +arrow(443,129,443,167)+triEG(202,false)
   +txt(95,202,'开环后',muted,21)+txt(689,202,'两端有 OH',jade,20)
  if(i===3)a+=butanolFromPropene()
  if(i===4)a+=triEG(99,true)+pill(390,153,405,'酸催化、加热，保留两处 C=C',1)
   +bar('2C₃H₄O₂ + C₆H₁₄O₄ ⇌ C₁₂H₁₈O₆ + 2H₂O',0,216,23)
  if(i===5)a+=butylAcrylate(199,109)+bar('C₃H₄O₂ + C₄H₁₀O ⇌ C₇H₁₂O₂ + H₂O',0,214,23)
  return [a,three('当前分支 核对重点 结构目标',[
   ['逆推','酯键位置','一种酸、两种醇'],['丙烯氧化','保留双键','丙烯酸'],['乙烯路线','三段二碳单元','二缩三乙二醇'],
   ['丙烯增碳','直链四碳醛','1-丁醇'],['二酯','双键 2 个','酯基 2 个'],['正丁酯','双键 1 个','酯基 1 个']
  ][i])]
 })

// P155 asks for a project report. Compare two *proposed* routes to the
// same alcohol on an explicit net basis. Water cancels between hydration
// and aerobic oxidation in route B. No prices or process yields are assumed.
function routeTotal(label,equation,k,y){
 const c=colors[k]
 return rect(10,y-25,760,50,fills[k],12)+txt(87,y,label,c,21,660)
  +line(160,y-14,160,y+14,c,2)+txt(465,y,equation,c,22,650)
}
function greenPath(i){
 if(!i){
  let a=txt(172,23,'含氧链段与 Li⁺',blue,22,620)+txt(584,23,'共聚与交联',jade,22,620)+line(389,8,389,236,edge,2)
  const pt=[[40,90],[119,58],[224,58],[318,90],[319,173],[228,206],[122,206],[38,173]]
  const o=j=>[1,4,7].includes(j)
  a+=pt.map((p,j)=>(o(j)?atom(...p,'O',blue,22):circle(...p,5,ink))
   +(j?bond(pt[j-1],p,1,ink,o(j-1)?18:0,o(j)?18:0,2.8):'')).join('')
  a+=bond(pt[7],[15,131],1,ink,17)+circle(15,131,5,ink)+disc(177,132,27,'Li⁺',amber,22)
  for(const j of [1,4,7]){
   const [x,y]=pt[j];a+=line(177+.29*(x-177),132+.29*(y-132),x+.18*(177-x),y+.18*(132-y),amber,2.6,'4 6')
  }
  a+=each(3,j=>path('M432 '+(83+58*j)+' q30 -26 61 0 t61 0 t61 0 t61 0 t61 0',jade,4))
  a+=each(3,j=>{
   const x=493+61*j,y=j===1?141:83
   return line(x,y,x,y+58,blue,5)+circle(x,y,8,ice,blue,3)+circle(x,y+58,8,ice,blue,3)
  })
  return a
 }
 if(i===1)return butylAcrylate(41,79)+pill(591,78,290,'目标单体中的正丁基',0,20)
  +arrow(300,102,300,140,jade)+txt(306,170,'CH₃CH₂CH₂CH₂OH',jade,23,670)
  +txt(545,170,'两条候选路线的共同目标',muted,19)
  +pill(390,222,642,'比较范围只到 1-丁醇，不包括后面的酯化',1,20)
 if(i===2)return atom(121,54,'CH₃CH=CH₂',ink,23)
  +arrow(225,54,339,54)+txt(281,20,'CO + H₂',jade,20)
  +atom(463,54,'CH₃CH₂CH₂CHO',jade,23)+arrow(565,54,650,54)+txt(608,20,'H₂',blue,21)
  +atom(711,54,'1-丁醇',blue,21)+pill(406,131,494,'直链骨架  3 个碳 + 来自 CO 的 1 个碳',0)
  +routeTotal('路线甲','C₃H₆ + CO + 2H₂ → C₄H₁₀O',0,213)
 if(i===3)return atom(100,38,'2C₂H₄',blue,23)+arrow(168,38,285,38)+txt(226,77,'水合',muted,20)
  +atom(361,38,'2C₂H₅OH',ink,22)+arrow(444,38,565,38)+txt(505,77,'O₂ 氧化',muted,20)
  +atom(668,38,'2CH₃CHO',blue,22)+arrow(669,65,669,119,blue)
  +txt(668,148,'缩合、脱水',muted,20)+arrow(593,148,526,148,blue)
  +atom(393,148,'CH₃CH=CHCHO',blue,22)+arrow(264,148,184,148)
  +txt(225,111,'2H₂',jade,20)+atom(96,148,'1-丁醇',jade,23)
  +routeTotal('路线乙','2C₂H₄ + O₂ + 2H₂ → C₄H₁₀O + H₂O',1,218)
 if(i===4){
  const w=4.2
  return txt(390,23,'按净反应投入的质量 / g　每行目标均为 74 g',ink,21,620)
   +each(2,j=>{
    const y=j?144:75
    return atom(60,y,j?'路线乙':'路线甲',j?blue:jade,21)+rect(119,y-23,74*w,46,mint,5)
     +txt(273,y,'1-丁醇　74',jade,21,650)
     +(j?rect(119+74*w,y-23,18*w,46,sand,4)+atom(119+83*w,y,'水 18',amber,18):'')
     +atom(633,y,j?'74 / 92 ≈ 80.4%':'74 / 74 = 100%',j?blue:jade,21)
   })+bar('这是理想原子利用率，实际收率和成本另计',3,215,21)
 }
 const rows=[['风险','CO 有毒、H₂ 易燃','氧化与加氢要分段'],['分离','分开直链与支链醛','控制缩合副反应'],['成本','气体、催化剂与回收','多步反应、分离与能耗']]
 return pill(275,29,258,'路线甲　丙烯出发',0,20,42)+pill(607,29,267,'路线乙　乙烯出发',1,20,42)
  +rows.map(([label,u,v],j)=>{
   const y=85+j*61
   return rect(9,y-24,762,49,j%2?pale:white)+txt(64,y,label,muted,21,660)
    +txt(275,y,u,jade,20,570)+txt(607,y,v,blue,20,570)
  }).join('')+line(125,58,125,230,edge,2)+line(437,58,437,230,edge,2)
}
topic('greenbrief','53P',7,155,'从材料需求到路线优选',
 '离子导体 绿色合成 项目成果 方案优选 1-丁醇 乙烯 丙烯 路线评价 原子利用率 安全 成本',
 '从离子导体材料的需求出发，选丙烯酸正丁酯的醇原料作比较。用相同产品、相同核算范围比较两条候选路线，再列出尚需验证的事项。',
 [
  ['材料需求','既要传导离子，又要保持形状','按项目思路分别表示含氧链段的局部配位和交联网络。虚线仅示意 Li⁺ 与氧的相互作用，不规定配位数。','把网络交联得越密，离子传导就一定越好吗？','不一定。交联有助于维持形状，过度交联也可能限制链段运动。电导率、机械性能和安全都需实测。',155,'项目成果 · 举例'],
  ['限定目标','把比较范围缩到同一个中间体','选定目标丙烯酸正丁酯，从酯键逆推得到丙烯酸和 1-丁醇。只比较制取 1-丁醇的两条支路，酸和后续酯化暂按相同处理。','若一条路线只算制醇，另一条却把制酸和酯化也算进去，会有什么问题？','产品和边界不一致，投入与副产物无法直接比较。这里都以得到 1 mol 直链 1-丁醇为目标。',153,'目标结构 · 逆推'],
  ['丙烯路线','路线甲 · 先增一个碳，再还原醛基','按资料卡的羰基合成思路，用钴或铑催化丙烯与 CO、H₂ 反应。只沿直链醛追踪，再催化加氢。横式为理想净反应。','为什么单看这条净反应，原子利用率很高，实际却还要分离？','图中原子都进入目标分子。实际还可能生成 2-甲基丙醛，形成支链产物。选择性与分离回收都会影响物料消耗。',154,'资料卡片 · 路线甲'],
  ['乙烯路线','路线乙 · 两个二碳片段先缩合','补充路线。乙烯催化水合得乙醇，催化氧化得乙醛，再羟醛缩合、脱水，最后对双键和醛基充分催化加氢。上图略去小分子。','为什么合并各步后右侧只余一份水？','两份乙烯水合消耗两份水，乙醇氧化生成两份水，两者抵消。缩合脱水另产生一份水，最后加氢需要两份 H₂。',154,'资料卡片 · 路线乙'],
  ['统一核算','同样得到 74 g 目标醇','H 1、C 12、O 16。按两条候选路线的理想净反应比较，条长与质量成正比。催化剂、循环水、分离等实际消耗另核算。','为什么路线甲的 100% 不能直接作为选定路线的理由？','这只是理论上反应物原子进入目标产物的比例。路线甲的支链副产物、气体管理和催化剂回收等，不能从理想净反应读出。',155,'绿色合成 · 计算示例'],
  ['项目结论','暂定优先考察路线甲，列出验证条件','若只按理论原子利用率，优先考察路线甲。两条路线都涉及氢气，表中只列部分待查项目，不能据此判定实际成本或安全等级。','要把暂定方案变成工艺选择，还缺哪些可比较的证据？','比较同一产量下的总收率、选择性、原料价格、催化剂回收、能耗、废物处理和风险控制。还要回到材料性能实测。',155,'项目成果 · 评价示例']
 ],i=>[greenPath(i),three('评价对象 关键问题 本步结论',[
  ['离子导体','传导与形状','需协同验证'],['正丁酯单体','统一比较范围','只比制醇'],
  ['路线甲','直链选择性','三碳加一碳'],['路线乙','选择性与能耗','二碳加二碳'],
  ['理论原子利用率','同一净反应基准','甲高于乙'],['项目决策','风险和实际投入','仍需实测']
 ][i])])
