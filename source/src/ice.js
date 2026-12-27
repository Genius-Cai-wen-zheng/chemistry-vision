// Fortes et al., J. Chem. Phys. 120 (2004), 11376–11379.
// Neutron-refined mean sites at 100 K, COD 9015208. Occupancies are
// ensemble averages. The edge orientation below is a teaching choice,
// not a claim of proton ordering. See tools/ice_check.py.
const a=4.497479,c=7.322382
export const iceIh={
 id:'ice-Ih',formula:'H2O',name:'六方冰 Ih',shape:'分子晶体 · 局部',solid:true,
 ref:[3,77],cod:9015208,a,c,gamma:120,group:'P6₃/mmc',groupNo:194,temperature:'100 K',
 keys:['冰','普通冰','水分子','氢键','冰晶体','六元环','孔穴','密度','分子晶体'],
 cell:{lengths:[a,a,c],angles:[90,90,120],lengthUnit:'Å',angleUnit:'°',spaceGroup:'P6₃/mmc',number:194,condition:'100 K'},
 source:'COD 9015208 · 100 K · 氢位示例',url:'https://crystallography.net/cod/9015208.cif',
 count:'六元环　6 个水分子|加近邻　18 个水分子',
 info:'沿孔穴看六元环，侧转观察起伏。实线是 O—H 共价键，青色虚线是氢键。加近邻后，环中每个分子参与 4 条氢键。这里只画局部，边缘连接未画全。',
 note:'Fortes 等，2004，DOI 10.1063/1.1765099。普通六方冰的 100 K 粉末中子衍射平均结构。两类氢位点的占据率均为 ½。图中按冰规则选取一种示意排布，每个氧有两个近氢，每对相邻氧之间有一个氢。不能由此断定宏观氢有序。截取完整水分子，未显示完整晶胞。图中角度源于晶体平均位点，不代表孤立气态水。',
 linkLabel:'氢键',linkMeaning:'实线连接同一分子的 O—H，虚线表示分子间 H···O 氢键'
}
// Hexagonal coordinates in a 120° basis. Impose the symmetry constraints on
// the rounded CIF x,y values. H2 (0.45100,0.90190) is on 12k (x,2x,z).
const u=1/3,v=2/3,x=.45095,y=2*x
const oxygen=[[u,v,.0614],[u,v,.4386],[v,u,.5614],[v,u,.9386]]
// Two chosen donor positions for each oxygen. Each target is addressed
// by its site index and the integer translation of the target cell.
const donor=[
 [[u,v,.1964,1,0,0,0],[x,1-x,.0179,3,0,0,-1]],
 [[1-y,1-x,.4821,2,-1,0,0],[x,y,.4821,2,0,1,0]],
 [[1-x,x,.5179,1,0,0,0],[v,u,.6964,3,0,0,0]],
 [[1-x,1-y,.9821,0,0,-1,1],[y,x,.9821,0,1,0,1]]
]
const metric=([p,q,r])=>[p-.5*q,Math.sqrt(3)*.5*q,r*c/a]
const length=(p,q)=>Math.hypot(...p.map((e,i)=>e-q[i]))
const key=({t,i,j,k})=>[t,i,j,k].join('/')
const point=({i,j,k},[p,q,r])=>metric([i+p,j+q,k+r])
function neighbors(){
 const ring=[],others=[]
 for(let t=0;t<4;t++)for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++){
  const site={t,i,j,k:0}
  const p=point(site,oxygen[t])
  site.p=p
  if((t===1||t===2)&&Math.abs(Math.hypot(p[0],p[1])-1/Math.sqrt(3))<1e-6)ring.push(site)
  else others.push(site)
 }
 ring.sort((a,b)=>Math.atan2(a.p[1],a.p[0])-Math.atan2(b.p[1],b.p[0]))
 const shell=others.filter(s=>ring.some(r=>length(r.p,s.p)*a<3))
 if(ring.length!==6||shell.length!==12)throw Error('冰 Ih 的近邻筛选错误')
 return {ring,shell}
}
const {ring,shell}=neighbors()
export function iceModel({repeat=1,links=true}={}){
 const selected=repeat===2?[...ring,...shell]:ring
 const slots=new Map(selected.map((s,j)=>[key(s),3*j]))
 const atoms=[],bonds=[],types=[],radii=[],hydrogenBonds=[]
 for(const site of selected){
  const n=atoms.length
  const local=n<18?'ring':'neighbor'
  atoms.push(['O',...site.p]);radii.push(.102);types.push(local)
  for(const h of donor[site.t]){
   const [,,,t,di,dj,dk]=h
   const m=atoms.length
   atoms.push(['H',...point(site,h)]);radii.push(.063);types.push(local)
   bonds.push([n,m,1])
   const to=slots.get(key({t,i:site.i+di,j:site.j+dj,k:site.k+dk}))
   if(links&&to!==undefined)hydrogenBonds.push([m,to])
  }
 }
 return {...iceIh,atoms,bonds,hydrogenBonds,types,radii,lines:[],full:atoms,allRadii:radii,
  near:.97000619/a,center:metric([0,0,.5]),repeat}
}
