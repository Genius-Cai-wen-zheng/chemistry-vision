// Periodic neighbours extracted in Cartesian Å from unmodified COD files
// by tools/site_models.py. Keeping separate ion labels prevents confusing
// SO₃(g) with SO₃²⁻, for example. Rods encode adjacency, not a bond order.
import sites from './localSites.json'
const refs={
 SiO2:['α-石英','SiO₂','环境条件，COD 记室压，未列具体温度','Glinnemann 等，Zeitschrift für Kristallographie 198 (1992), 177–212。','10.1524/zkri.1992.198.14.177',[-.479443803,.868171227,-.087558446,.093519409]],
 SO4:['硫酸根','BaSO₄（重晶石）','293 K','Paulsen 等，Zeitschrift für Kristallographie – New Crystal Structures 238 (2023)。','10.1515/ncrs-2023-0117',[.90475418,.40911603,.11762456,-.01443654]],
 PO4:['磷酸根','γ-Li₃PO₄','合成晶体，COD 未列温压','Bondareva 等，Doklady Akademii Nauk SSSR 240 (1978), 75–77。','',[.59976516,.5517563,.20714302,-.54123795]],
 ClO4:['高氯酸根','KClO₄','120 K','Marabello 等，Acta Crystallographica A 60 (2004), 494–501。','10.1107/S0108767304015260',[.06224087,.60075825,.75725427,-.24855901]],
 SO3:['亚硫酸根','Na₂SO₃·7H₂O','100(2) K','Weil 与 Mereiter，Acta Crystallographica C 76 (2020)。','10.1107/S2053229620004404',[-.60381921,.42665872,.00701146,.67328711]],
 ClO3:['氯酸根','CsClO₃','298(2) K','Reiner 与 Wartchow，莱布尼茨汉诺威大学机构库 (2019)。','10.15488/4740',[-.53276229,.30759045,.39419299,.68276229]],
 CO3:['碳酸根','CaCO₃（方解石）','297.15 K','Markgraf 与 Reeder，American Mineralogist 70 (1985), 590–600。','',[.01551983,.05792078,.96418768,-.25835331]],
 NO3:['硝酸根','NaNO₃','293.15 K','Paul 与 Pryor，Acta Crystallographica B 28 (1972), 2700–2702。','10.1107/S0567740872006806',[.01551983,.05792078,.96418768,-.25835331]]
}
export const localStructures=sites.map(d=>{
 const [name,host,temperature,citation,doi,pose]=refs[d.formula]
 const url='https://www.crystallography.net/cod/'+d.cod+'.html'
 const group=d.formula==='SiO2'?'P3₁21':d.formula==='SO3'?'P2₁/n':d.cell.spaceGroup.replaceAll(' ','').replace(':H','（六方轴）').replace('-','−')
 const common={...d,solid:true,fragment:true,angstrom:true,name,host,pose,group,temperature,groupNo:d.cell.number,
  cell:{...d.cell,condition:temperature,material:host},
  source:'COD '+d.cod+' · '+host+' · '+temperature,
  citation,article:doi?'https://doi.org/'+doi:url,url}
 if(!d.charge)return {...common,ref:[3,104],shape:'共价晶体局部',keys:['石英','石英晶体','二氧化硅','硅氧四面体','共顶角','共价晶体','SiO₂'],
  count:'每个 Si 连 4 个 O|每个 O 桥连 2 个 Si|Si 与 O 个数比　1∶2',
  info:'从一个硅氧四面体出发，沿桥氧找到相邻的硅原子。四面体共用顶角，向空间延伸。晶体的组成比须在完整网络中计算。',
  note:'本例取 α-石英实际结构。图 3-2-11 用于说明连接方式，书上未指定晶型。每个硅原子有两对略不等长的 Si—O 键。桥角约 144.2°。截面外仍有硅氧连接，画面边界的氧也有第二个硅近邻。不能把片段当成一个分子。',
  linkLabel:'共价键',linkMeaning:'只画截取范围内的 Si—O 连接，边界氧的另一硅近邻位于片段外'}
 const e=d.positions[0][0],n=d.edges.length,q=-d.charge,formula=d.formula+['','⁻','²⁻','³⁻'][q]
 const valence={N:5,C:4,S:6,P:5,Cl:7}[e]+n*6+q
 const family=n===4?'四面体形':valence===26?'三角锥形':'平面三角形'
 const polarityExample=valence===24?'三个氧与中心原子共面。':valence===26?'中心原子偏离三个氧所在的平面。':'四个氧围绕中心原子，晶体内的键角可偏离正四面体的理想值。'
 const activity=['SO4','PO4','SO3','ClO3'].includes(d.formula)?'第 54 页的等电子示例。':'按第 54 页的等电子原理补充的对照例。'
 return {...common,formula,ref:[3,54],shape:family,linkLabel:'连接',ion:true,
  keys:[name+'离子',d.formula+'^'+(q===1?'':q)+'-',d.formula+(q===1?'':q)+'-','多原子离子','含氧酸根','等电子原理','价电子总数','价电子对互斥','AX'+n,'晶体局部',host],
  count:'价电子总数　'+valence+'|通式　'+(n===4?'AX₄':'AX₃')+'　　电荷　'+['','−1','−2','−3'][q],
  info:'示出 '+host+' 晶体中的一个'+name+'离子。'+polarityExample+'连杆只示连接关系，不标键级。',
  note:activity+'从该晶体衍射数据中截取一个多原子离子。空间群和晶格参数属于整个晶体。距离和角度只对应所列晶体中的平均位置，不能直接用作游离离子或水合离子的数值。形式电荷标在整个离子上。',
  linkMeaning:'中心原子与氧的连接，不指定键级。电荷指整个离子，周围离子和其他晶格组分未画出'}
})
export function localModel(d,{links=true,repeat=1}={}){
 const n=d.ion?d.positions.length:[21,5,9][repeat-1]||21
 const sites=d.positions.slice(0,n)
 const edges=d.edges.filter(([i,j])=>i<n&&j<n)
 const radii=sites.map(([s])=>d.ion?(s==='O'?.383:s==='C'||s==='N'?.418:.47):(s==='O'?.335:.445))
 const roles=sites.map((a,i)=>d.ion?i?'周围的氧':'中心原子':i===0?'中心硅原子':i<=4?'桥氧':i<=8?'相邻硅原子':'片段边界的氧')
 const nearest=Math.min(...edges.map(([i,j])=>Math.hypot(...[1,2,3].map(k=>sites[i][k]-sites[j][k]))))
 return {...d,atoms:sites,bonds:links?edges:[],radii,types:roles,lines:[],near:nearest,full:sites,allRadii:radii,center:[0,0,0],repeat}
}
