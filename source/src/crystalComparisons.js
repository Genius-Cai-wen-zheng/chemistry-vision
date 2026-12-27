// Orthogonal axes in all four reference cells. For the first three models
// solid.js normalizes every Cartesian component by a (also y and z).
// Black-phosphorus layers are clipped as complete sheets, in Å.
const references=[
 {
  id:'MgO',formula:'MgO',name:'氧化镁',shape:'离子晶体',cod:9000490,a:4.211,
  ref:[3,102],keys:['方镁石','氧化镁晶胞','氯化钠型','晶格能','离子间距','配位数'],
  group:'Fm−3m',groupNo:225,temperature:'24 ℃，原记录 1 atm',
  citation:'Hazen，American Mineralogist 61 (1976), 266–271。标准装样。',
  count:'O²⁻　8 × ⅛ + 6 × ½ = 4|Mg²⁺　12 × ¼ + 1 = 4',
  info:'与氯化钠同型。围绕体心的 Mg²⁺，沿三个轴的正、负方向各能找到一个最近的 O²⁻。正负离子的配位数都是 6。',
  note:'原点平移 (½, ½, ½)，使 O²⁻ 位于顶点和面心。按本组晶格参数算得 Mg—O 近邻间距 210.55 pm，对照模型的 Na—Cl 为 282.005 pm。分析表 3-2-3 时使用表中给出的 205 pm、276 pm。',
  linkLabel:'近邻连线',linkMeaning:'只标最近邻异号离子，不表示单独的 MgO 分子'
 },
 {
  id:'SiC',formula:'SiC',name:'立方碳化硅',shape:'共价晶体 · 3C 型',cod:1010995,a:4.348,
  ref:[3,105],keys:['碳化硅','金刚砂','3C-SiC','β-SiC','闪锌矿型','键能','硬度','四面体配位'],
  group:'F−43m',groupNo:216,temperature:'合成立方型，COD 未列温压',
  citation:'Braekken，Zeitschrift für Kristallographie 75 (1930), 572–573。',
  count:'Si　8 × ⅛ + 6 × ½ = 4|C　晶胞内部 4 个',
  info:'从金刚石型骨架出发，交替安放硅和碳。在完整晶体中，每个 Si 周围有 4 个 C，每个 C 周围有 4 个 Si。',
  note:'碳化硅有多种晶型。这里选常规立方晶胞，a = 4.348(5) Å。Si 位于顶点和面心，一处 C 的分数坐标为 (¼, ¼, ¼)。Si—C 距离为 √3 a/4，约 188.3 pm。',
  linkLabel:'共价键',linkMeaning:'只画相邻 Si 与 C 的共价连接，边界外的近邻未显示'
 },
 {
  id:'I2-crystal',formula:'I2',name:'正交晶体碘',shape:'分子晶体',cod:1010091,a:7.255,b:4.795,c:9.78,molecularCenter:true,
  ref:[3,106],keys:['晶体碘','碘晶体','单质碘','碘晶胞','固态碘','碘分子','分子中心','均摊'],
  group:'Cmce',groupNo:64,temperature:'正交晶型，COD 未列温压',
  citation:'Harris、Mack Jr. 与 Blake，JACS 50 (1928), 1583–1600。',article:'https://doi.org/10.1021/ja01393a009',
  count:'按分子中心均摊|I₂　8 × ⅛ + 6 × ½ = 4',
  info:'逐一看顶点和面心的碘分子。分子在不同高度的取向不同。切换位置筛选时，以分子中心归类，两端的原子一起保留。',
  note:'图 3-2-12 的三条边约为 0.73、0.48、0.98 nm。分子中心分布在顶点和面心，但完整结构的布拉菲点阵是 C 底心正交。空间群早期写作 Cmca。此组坐标的分子内 I—I 距离约 270.3 pm。',
  linkLabel:'分子内键',linkMeaning:'仅连接每个 I₂ 内的两个碘原子，不连接相邻分子'
 },
 {
  id:'blackP',formula:'P',name:'正交黑磷',shape:'皱褶层状结构',cod:4307698,a:3.3164,b:10.484,c:4.3793,angstrom:true,layered:true,
  ref:[3,109],keys:['黑磷','黑磷晶体','磷烯','磷单质','皱褶','层间距','层状晶体','同素异形体'],
  group:'Cmce',groupNo:64,temperature:'室温，CIF 标为 293 K，论文摘要为 295 K',
  citation:'Lange、Schmidt 与 Nilges，Inorganic Chemistry 46 (2007), 4028–4035。',article:'https://doi.org/10.1021/ic062192q',
  count:'层内每个 P 连 3 个 P|相邻层中面相距 524.2 pm',
  info:'先看一层，沿侧面观察上下交错的磷原子。每一层本身有起伏。再叠加一层，分清同层的两排原子和相邻的两层。',
  note:'取黑磷晶体的 P 位点，空间群旧称 Cmca。两类层内键长约 222.5、224.5 pm。相邻层中面间隔 b/2，与跨层最近原子间距不同。单层视图截自体相晶体，未对自由磷烯做结构弛豫。',
  linkLabel:'层内连接',linkMeaning:'只连接层内的磷原子，不跨层补键，片段边界外的邻居未画出'
 }
]
export const comparisonCells=references.map(d=>{
 const {a,b=a,c=a,cod,group,groupNo,temperature}=d
 const url='https://www.crystallography.net/cod/'+cod+'.html'
 return {solid:true,source:'COD '+cod+' · '+temperature,url,article:url,...d,
  cell:{lengths:[a,b,c],angles:[90,90,90],lengthUnit:'Å',angleUnit:'°',spaceGroup:group,number:groupNo,condition:temperature}}
})
export function phosphorus(d,{repeat=1,links=true}={}){
 const {a,b,c}=d,u=.10162,v=.08068,atoms=[],types=[],bonds=[]
 const layers=repeat===3?1:repeat+1
 for(let k=0;k<layers;k++){
  const start=atoms.length
  for(let i=0;i<3;i++)for(let j=0;j<4;j++)for(let s of [-1,1]){
   // The C centring translates each adjacent sheet by (1/2,1/2,0).
   for(const h of [0,.5]){
    const X=(i+h+k/2)%3,Y=k/2+s*u,Z=j+h+(h?-1:1)*s*v
    atoms.push(['P',a*X,b*Y,c*Z]);types.push('layer'+(k+1))
   }
  }
  if(links)for(let i=start;i<atoms.length;i++)for(let j=start;j<i;j++){
   const r=Math.hypot(...[1,2,3].map(t=>atoms[i][t]-atoms[j][t]))
   if(r>2.22&&r<2.25)bonds.push([i,j,1])
  }
 }
 const radii=atoms.map(()=>.49)
 return {...d,atoms,types,bonds,lines:[],radii,allRadii:radii,full:atoms,near:Math.hypot(.5*a,(.5-2*v)*c),
  center:[1.25*a,(layers-1)*b/4,1.75*c],repeat}
}
