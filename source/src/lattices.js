// The site generator in solid.js applies one coordinate convention per
// structure. These diffraction records set the scale, not the ball radii.
// A translation of the origin cannot affect distances or coordination.
const nbs='https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular539v'
const data={
 NaCl:{
  cod:9003308,a:5.6401,group:'Fm−3m',groupNo:225,temperature:'25 ℃，原记录 P = 0.0 kbar',
  citation:'Walker 等，American Mineralogist 89 (2004), 204–210，msl416031。',article:'https://doi.org/10.2138/am-2004-0124',
  note:'取石盐端元，按常规立方晶胞展开。各轴的分数坐标同时平移 ½，以 Cl⁻ 为原点。连线表示最近邻异号离子之间的位置关系。'
 },
 CsCl:{
  cod:9008789,a:4.123,group:'Pm−3m',groupNo:221,temperature:'25 ℃（NBS 测定），COD 条目未列温压',
  citation:'Swanson 与 Fuyat，NBS Circular 539 II (1953), 44–45。结构参照 Wyckoff，Crystal Structures 1 (1963)。',article:nbs+'2.pdf#page=48',
  note:'NBS 给出的 25 ℃ 晶格常数与 COD 汇编值一致。各轴的分数坐标同时平移 ½，以 Cl⁻ 为原点。顶点和体心的离子不同，布拉菲点阵为简单立方。'
 },
 CaF2:{
  cod:2300449,a:5.463209,group:'Fm−3m',groupNo:225,temperature:'298 K，混合粉末中的萤石相',
  citation:'Schreyer 等，Journal of Applied Crystallography 47 (2014), 659–667，CaF2_BTEM。',article:'https://doi.org/10.1107/S1600576714003379',
  note:'按混合粉末 X 射线衍射中分离并精修的 CaF₂ 相展开。晶格常数为 5.463209(47) Å。以 Ca²⁺ 为原点，8 个 F⁻ 占据晶胞内部的四面体空隙。'
 },
 C:{
  cod:2300702,a:3.566636,group:'Fd−3m',groupNo:227,temperature:'293 K，100 kPa，二维中子衍射数据精修',
  citation:'Houben 等，Journal of Applied Crystallography 56 (2023), 633–642，diamond 2D。',article:'https://doi.org/10.1107/S1600576723002819',
  note:'晶格常数为 3.566636(7) Å。晶体学文件采用原点选择 2，三个分数坐标各加 ⅛ 后以碳原子为顶点。',
  linkMeaning:'金刚石晶胞内可见的 C—C 共价连接',linkLabel:'共价键'
 },
 Cu:{
  cod:5000216,a:3.615,group:'Fm−3m',groupNo:225,temperature:'25 ℃ 参考值（衍射表标 26 ℃），COD 条目未列温压',
  citation:'Swanson 与 Tatge，NBS Circular 539 I (1953), 15–16，表 5。',article:nbs+'1.pdf#page=19',
  note:'采用 NBS 正文给出的 25 ℃ 参考值 3.6150 Å。表 5 的实测温度为 26 ℃。COD 5000216 书目误作 359，此处按原刊 539 引用。'
 },
 Fe:{
  cod:9006587,a:2.8654,group:'Im−3m',groupNo:229,temperature:'298 K，加压实验前，原记录 P = 0.0 GPa',
  citation:'Zhang 与 Guyot，Physics and Chemistry of Minerals 26 (1999), 206–211。',article:'https://doi.org/10.1007/s002690050178',
  note:'选取加压前纯铁的结构记录。体心与顶点是同种原子。这里的空间群只描述原子排列。'
 },
 graphite:{
  cod:9011577,a:2.464,c:6.711,gamma:120,group:'P6₃/mmc',groupNo:194,temperature:'天然六方石墨，中子衍射，COD 条目未列温压',
  citation:'Trucano 与 Chen，Nature 258 (1975), 136–137。',article:'https://doi.org/10.1038/258136a0',
  note:'AB 堆叠，晶胞沿 c 轴跨两层。模型的层内 C—C 间距为 a/√3，约 1.423 Å，层间距为 c/2，即 3.3555 Å。教材采用 0.142 nm 和 0.335 nm，讲解时区分取值来源。',
  linkMeaning:'仅标记层内相邻碳原子的共价连接，不区分键级，未画出离域电子',linkLabel:'层内连接'
 }
}
export function lattice(id){
 const d=data[id]
 const {cod,a,c,gamma,group,groupNo,temperature}=d
 const linkMeaning=['Cu','Fe'].includes(id)?'近邻金属原子间的位置关系，不表示定域共价键':'最近邻异号离子的位置关系，不代表独立分子'
 return {linkMeaning,...d,source:'COD '+cod+' · '+temperature,url:'https://www.crystallography.net/cod/'+cod+'.html',
  cell:{lengths:[a,a,c??a],angles:[90,90,gamma??90],lengthUnit:'Å',angleUnit:'°',spaceGroup:group,number:groupNo,condition:temperature}}
}
