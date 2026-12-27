import {comparisonCells,phosphorus} from './crystalComparisons'
import {localStructures,localModel} from './localStructure'
import {lattice} from './lattices'
import {cells} from './cells'
import {iceIh,iceModel} from './ice'
import {Vector3 as V} from 'three'
export const crystals=[
 ['NaCl','氯化钠','离子晶体','Cl⁻ 在顶点和面心，Na⁺ 在棱心和体心。每个离子的第一配位层有 6 个异号离子。','Cl⁻　8 × ⅛ + 6 × ½ = 4|Na⁺　12 × ¼ + 1 = 4',101],
 ['CsCl','氯化铯','离子晶体','中心和顶点是两种离子。每个 Cs⁺ 周围有 8 个最近邻 Cl⁻，反之亦然。','Cl⁻　8 × ⅛ = 1|Cs⁺　1 × 1 = 1',101],
 ['CaF2','氟化钙','离子晶体','Ca²⁺ 呈面心立方排列，F⁻ 占据全部四面体空隙。Ca²⁺ 的配位数是 8，F⁻ 的配位数是 4。','Ca²⁺　8 × ⅛ + 6 × ½ = 4|F⁻　8 × 1 = 8',101],
 ['C','金刚石','共价晶体','每个碳与 4 个最近邻碳形成共价键，构成正四面体配位。边界处向外延伸的键未画出。','C　8 × ⅛ + 6 × ½ + 4 = 8',104],
 ['Cu','铜','面心立方','铜原子占据立方体的顶点和面心。在完整晶体中，每个原子有 12 个最近邻。','Cu　8 × ⅛ + 6 × ½ = 4',95],
 ['Fe','α-铁','体心立方','常温下 α-铁的一个原子位于立方体中心，周围是 8 个最近邻铁原子。','Fe　8 × ⅛ + 1 = 2',98],
 ['graphite','石墨','层状结构','这是 AB 堆叠的局部片段。教材给出层内 C—C 间距 142 pm，层间距 335 pm。界面显示层内连接，未画出离域电子。','层内配位数　3|层内键角　120°',108]
].map(([id,name,shape,info,count,page])=>({id,name,shape,info,count,ref:[3,page],formula:id==='graphite'?'C':id,solid:true,...lattice(id)}))
crystals.push(...cells,iceIh,...localStructures,...comparisonCells)
export function solidModel(d,{repeat=1,cut=false,links=true,kind='all'}={}){
 if(d.id==='blackP')return phosphorus(d,{repeat,links})
 if(d.fragment)return localModel(d,{repeat,links})
 if(d.id==='ice-Ih')return iceModel({repeat,links})
 const sites=[],lines=[],bonds=[],radii=[],visible=[],atomTypes=[]
 const put=(s,x,y,z,size,k,cz=z)=>{sites.push([s,x,y,z]);radii.push(size);atomTypes.push(k);visible.push((!cut||cz<=repeat*.5)&&(kind==='all'||k===kind))}
 const {id}=d,hex=id==='Mg',dry=id==='CO2-dry',iodine=id==='I2-crystal'
 const metric=([u,v,w])=>hex?[u-v*.5,Math.sqrt(3)*.5*v,w*d.c/d.a]:iodine?[u,v*d.b/d.a,w*d.c/d.a]:[u,v,w]
 if(id==='graphite'){
  for(let k=0;k<repeat+1;k++)for(let i=-4;i<=4;i++)for(let j=-4;j<=4;j++)for(let s=0;s<=1;s++){
   const a=d.a/Math.sqrt(3), x=(i+j)*1.5*a+(k%2+s)*a,y=(i-j)*Math.sqrt(3)*a/2
   if(Math.abs(x)<(repeat+1)*2.2&&Math.abs(y)<(repeat+1)*1.96)put('C',x,y,d.c/2*k,.39,'all')
  }
 }else{
  if(hex){
   // Origin shifted to an A site, B at (2/3, 1/3, 1/2). This is an
   // oblique parallelepiped, not a rectangular array of fractional points.
   for(let i=0;i<=repeat;i++)for(let j=0;j<=repeat;j++)for(let k=0;k<=repeat;k++){
    put('Mg',...metric([i,j,k]),.194,'corner',k)
    if(i<repeat&&j<repeat&&k<repeat)put('Mg',...metric([i+2/3,j+1/3,k+.5]),.194,'body',k+.5)
   }
  }else for(let x=0;x<=repeat*4;x++)for(let y=0;y<=repeat*4;y++)for(let z=0;z<=repeat*4;z++){
   const q=[x,y,z],m=q.filter(a=>a%4===0).length
   const add=(s,r)=>put(s,x/4,y/4,z/4,r,['body','face','edge','corner'][m])
   if(q.every(a=>a%2===0)){
    if(id==='NaCl')m%2===1?add('Cl⁻',.135):add('Na⁺',.093)
    if(id==='MgO')m%2===1?add('O²⁻',.133):add('Mg²⁺',.083)
    if(id==='SiC'&&m%2===1)add('Si',.09)
    if(iodine&&m%2===1){
     // Keep the entire molecule at each selected molecular centre. The
     // orientation changes between integer and half-integer z planes.
     const sign=z%4===0?1:-1
     for(const side of [-1,1]){
      const p=metric([x/4,y/4+side*.15*sign,z/4+side*.117])
      put('I',...p,.104,m===3?'corner':'face',z/4)
     }
    }
    if(id==='CsCl'){if(m===3)add('Cl⁻',.146);if(m===0)add('Cs⁺',.14)}
    if(id==='CaF2'&&m%2===1)add('Ca²⁺',.1)
    if((id==='C'||id==='Si')&&m%2===1)add(id,.076)
    if(id==='BaTiO3'){
     if(m===3)add('Ba²⁺',.15)
     if(m===0)add('Ti⁴⁺',.087)
     if(m===1)add('O²⁻',.112)
    }
    if(dry&&m%2===1){
     // Pa-3, carbon on 4a. The orbit of oxygen on 8c is made of
     // +/- pairs. Keep both oxygen sites of each displayed molecule.
     const [dx,dy,dz]=m===3?[1,1,1]:z%4===0?[1,-1,-1]:x%4===0?[-1,1,-1]:[-1,-1,1]
     add('C',.063)
     for(const v of [d.x,-d.x])put('O',x/4+dx*v,y/4+dy*v,z/4+dz*v,.059,m===3?'corner':'face',z/4)
    }
    if(id==='Cu'&&m%2===1)add('Cu',.139)
    if(id==='Fe'&&(m===3||m===0))add('Fe',.155)
   }else if(q.every(a=>a%2===1)){
    if(id==='CaF2')add('F⁻',.089)
    if(id==='SiC'&&(x+y+z)%4===3)add('C',.073)
    if((id==='C'||id==='Si')&&(x+y+z)%4===3)add(id,.076)
   }
  }
  for(let i=0;i<=repeat;i++)for(let j=0;j<=repeat;j++)for(let axis=0;axis<3;axis++){
   let start=[i,j],end=[i,j];start.splice(axis,0,0);end.splice(axis,0,repeat);lines.push([metric(start),metric(end)])
  }
 }
 const near={MgO:.5,SiC:Math.sqrt(3)/4,'I2-crystal':iodine?2*Math.hypot(.15*d.b,.117*d.c)/d.a:0,NaCl:.5,CsCl:Math.sqrt(3)/2,CaF2:Math.sqrt(3)/4,C:Math.sqrt(3)/4,Cu:Math.sqrt(.5),Si:Math.sqrt(3)/4,Mg:hex?Math.hypot(1/Math.sqrt(3),d.c/(2*d.a)):0,BaTiO3:.5,'CO2-dry':d.x*Math.sqrt(3),Fe:Math.sqrt(3)/2,graphite:d.a/Math.sqrt(3)}[id]
 const idx=sites.map((_,i)=>i).filter(i=>visible[i])
 if(links)for(let a=0;a<idx.length;a++)for(let b=0;b<a;b++){
  const v=i=>new V(...sites[idx[i]].slice(1))
  const length=v(a).distanceTo(v(b))
  if(iodine){
   if(Math.floor(idx[a]/2)===Math.floor(idx[b]/2))bonds.push([a,b,1])
  }else if(dry){
   if(Math.floor(idx[a]/3)===Math.floor(idx[b]/3)&&Math.abs(length-near)<1e-5)bonds.push([a,b,2])
  }else if(Math.abs(length-near)<1e-5||hex&&Math.abs(length-1)<1e-5)bonds.push([a,b,1])
 }
 return {...d,atoms:idx.map(i=>sites[i]),bonds,types:idx.map(i=>atomTypes[i]),radii:idx.map(i=>radii[i]),lines,near,full:sites,allRadii:radii,center:metric([repeat/2,repeat/2,repeat/2]),repeat}
}
export const orbitals=[
 ['1s','球形','基态无节点。离核越远，单位体积出现电子的概率越小。',6],
 ['2s','球形','在距核 2a₀ 处有球形径向节点。剖开观察内外区域的相位差异。',6],
 ['2p_z','哑铃形','沿 z 轴分布，xy 平面是节点。颜色表示波函数的正负号。',7],
 ['2p_x','哑铃形','沿 x 轴分布，yz 平面是节点。每个轨道最多容纳两个自旋相反的电子。',7],
 ['2p_y','哑铃形','沿 y 轴分布，xz 平面是节点。三个 2p 轨道有不同的空间取向。',7],
 ['3d_xy','四叶形','四个瓣位于 x、y 轴之间。xz 与 yz 平面为节点。',7],
 ['3d_z²','轴向双瓣与环带','以 z 轴为对称轴。两侧轴向区域与中间环带的波函数符号相反。',7]
].map(([id,shape,info,p])=>({id,name:id.replace('_',''),formula:'H',shape,info,ref:[3,p],cloud:true}))
// Hydrogen orbitals: sample r²|R|² numerically, then reject directions by |Y|².
export function sampleCloud(id,cut=false){
 let seed=27;const random=()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
 const n=+id[0],rmax=[0,6,18,32][n],N=3000,sum=[],points=[]
 let total=0
 for(let i=0;i<N;i++){
  const r=(i+.5)*rmax/N
  let poly=n===1?1:id==='2s'?2-r:n===2?r:r*r
  total+=r*r*poly*poly*Math.exp(-2*r/n);sum.push(total)
 }
 for(let i=0;i<32000;i++){
  let x,y,z,fn
  do{
   z=random()*2-1;let p=random()*2*Math.PI
   x=Math.sqrt(1-z*z)*Math.cos(p);y=Math.sqrt(1-z*z)*Math.sin(p)
   fn=({ '2p_x':x,'2p_y':y,'2p_z':z,'3d_xy':2*x*y,'3d_z²':(3*z*z-1)/2 })[id]??1
  }while(random()>fn*fn)
  if(cut&&x>0)continue
  const target=random()*total;let lo=0,hi=N-1
  while(lo<hi){let mid=(lo+hi)>>1;if(sum[mid]<target)lo=mid+1;else hi=mid}
  let r=(lo+random())*rmax/N
  points.push([x*r,y*r,z*r,id==='2s'?r<2:fn>=0])
 }
 return {points,rmax}
}
