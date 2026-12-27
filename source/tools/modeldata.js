import molecules from '../src/models.json'
import {crystals,solidModel,orbitals} from '../src/solid'
import {atoms,layout,dist,angle} from '../src/render3d'
import * as T from 'three'

export const species=[...molecules,...crystals.map(x=>solidModel(x)),...orbitals]
const materialMap=Object.fromEntries(species.map(m=>[m.id,m]))
const round=n=>Number(n.toFixed(3))
export function moleculeInfo(id){
 const d=materialMap[id]
 if(d.cloud)return {model:'氢原子轨道',orbital:d.name,shape:d.shape,guide:d.info,meaning:'按 |ψ|² 抽样，各点为概率分布的样本。颜色区分波函数正负相位，不能据此判断电荷或电子轨迹。'}
 const legend=Object.fromEntries([...new Set(d.atoms.map(a=>a[0]))].map(e=>[e,atoms[e].slice(0,2)]))
 if(d.cell)return {model:d.ion?'晶体内多原子离子':d.fragment?'晶体局部':'晶体',id,name:d.name,formula:d.formula,structure:d.shape,guide:d.info,count:d.count,legend,cell:d.cell,
  ...(d.fragment?{host:d.host,centerLabel:d.centerLabel,rawSHA256:d.rawSHA256,...(d.ion?{charge:d.charge}:{})}:{}),
  source:d.source,url:d.url,note:d.note,citation:d.citation,article:d.article,unit:d.angstrom||id==='graphite'?'Å':'晶格常数 a = 1',positions:d.atoms,nearest:d.near,
  sites:d.types,links:d.bonds.map(([a,b,n])=>[a+1,b+1,d.ion?'连接':id==='CO2-dry'?2:['Si','C','ice-Ih','quartz','SiC','I2-crystal','blackP'].includes(id)?1:id==='graphite'?'层内连接':'近邻']),
  ...(d.hydrogenBonds?{hydrogenBonds:d.hydrogenBonds.map(([h,o])=>[h+1,o+1]),positionScope:'六元环局部，使用两进两出的氢位示例。氢键表每行依次为供体侧 H、受体 O 的序号。'}:{}),
  meaning:(d.fragment?'正交笛卡尔坐标，单位 Å。晶格常数与空间群属于整体晶体。':id==='graphite'||d.layered?'正交笛卡尔坐标，单位 Å，直接表示层状片段。':'以 a 为长度单位的正交笛卡尔坐标。乘以 cell.lengths[0] 得 Å。')+'连接用从 1 开始的行号。'+d.linkMeaning+'。'+(id==='CO2-dry'||d.molecularCenter?'位置筛选以分子中心分类，整分子保留。':'')+'球半径为示意。'}
 if(d.solid)return {model:'晶体',id,name:d.name,formula:d.formula,structure:d.shape,guide:d.info,count:d.count,legend:legend,
  source:'理想晶体结构示意',unit:d.angstrom||id==='graphite'?'Å':'晶胞边长 = 1',positions:d.atoms,nearest:round(d.near),meaning:'理想模型。球半径示意。'+(['C','graphite'].includes(id)?'连线表示可见范围内的共价连接。':'线段表示可见的最近邻关系或晶胞棱边。')}
 // One-based atom labels follow the classroom measurement interface.
 const adj=d.atoms.map(()=>[]),bonded=d.bonds.map(([j,k,m])=>{
  adj[j].push(k);adj[k].push(j)
  const noOrder=d.bondStyle==='links'||d.bondStyle==='nitro'&&[d.atoms[j][0],d.atoms[k][0]].sort().join('')==='NO'
  return [j+1,k+1,noOrder?'连接':m===1.5?'芳香环连接':m,round(100*dist(d.atoms[j],d.atoms[k]))]
 })
 const angles=[]
 for(const [j,ns] of adj.entries())for(const [i,a] of ns.entries())for(const k of ns.slice(i+1))
  angles.push([a+1,j+1,k+1,round(angle(d.atoms[a],d.atoms[j],d.atoms[k]))])
 return {model:'分子',id,name:d.name,formula:d.formula,shape:d.shape,condensed:d.condensed||undefined,smiles:d.smiles||undefined,source:d.source,url:d.url||undefined,InChIKey:d.inchiKey||undefined,reflection:d.reflection||undefined,guide:d.info,legend,
  conventions:'坐标中每行依次为元素和 x、y、z，单位 Å。行号从 1 起。连接表为两原子行号、模型标记、核间距 pm。键角表为三个行号与角度 °，中间为顶点。数值由模型坐标计算，保留三位小数供复算，精度受原数据限制。课堂取值以教材和来源条件为准。颜色、球半径与多重键间距是示意。',
  positions:d.atoms,bonds:bonded,angles}
}
const axisY=new T.Vector3(0,1,0)
const cylinder=new T.CylinderGeometry(1,1,1,24)
const ball=new T.SphereGeometry(1,44,32)
// glTF 2.0 meshes: share the same shape data for every instance, keep native
// nodes and PBR materials, no custom shader, extension, network asset or rig.
export function glb(id){
 const d=materialMap[id]
 const spec=layout(d,{style:'ball'})
 const scene={asset:{generator:'ChemView classroom models',version:'2.0',extras:{
    source:d.source||'Ideal crystal',label:d.name,url:d.url,formula:d.formula,
    textbook:'B'+(d.ref[0]+1)+'-P'+d.ref[1],
    unit:d.angstrom||id==='graphite'?'Å':d.cell?'a':d.solid?'cell edge = 1':'Å',
    unitScope:'Coordinates refer to particle centres before any viewer fitting. Teaching scale only. Sphere and rod radii are symbolic.',
    ...(d.cell?{cell:d.cell,notes:d.note,citation:d.citation,article:d.article,...(d.fragment?{host:d.host,charge:d.ion?d.charge:undefined,centerLabel:d.centerLabel,rawSHA256:d.rawSHA256,linkMeaning:d.linkMeaning}:{})}:d.solid?{notes:'理想结构示意。'+d.info}:{}),
    ...(d.hydrogenBonds?{hydrogenBonds:d.hydrogenBonds.map(([h,o])=>[h+1,o+1]),legend:'虚线氢键依次为 H、O 的序号，从 1 开始。'}:{})
   }},
   scene:0,scenes:[{nodes:[0]}],nodes:[],materials:[],meshes:[],buffers:[],bufferViews:[],accessors:[]}
 const buffers=[],colors=new Map(),used=new Map()
 let offset=0
 function addAttr(attr,target){
  const bytes=Buffer.from(attr.array.buffer,attr.array.byteOffset,attr.array.byteLength)
  const view=scene.bufferViews.push({buffer:0,byteOffset:offset,byteLength:bytes.length,target})-1
  buffers.push(bytes);offset+=bytes.length
  if(offset%4){buffers.push(Buffer.alloc(4-offset%4));offset+=4-offset%4}
  const bound=attr.itemSize===3?new T.Box3().setFromBufferAttribute(attr):null
  return scene.accessors.push({bufferView:view,componentType:attr.array instanceof Uint16Array?5123:attr.array instanceof Uint32Array?5125:5126,
   count:attr.count,type:attr.itemSize===3?'VEC3':'SCALAR',...(bound?{min:bound.min.toArray(),max:bound.max.toArray()}:{})})-1
 }
 function geometry(g){
  return {attributes:{POSITION:addAttr(g.attributes.position,34962),NORMAL:addAttr(g.attributes.normal,34962)},indices:addAttr(g.index,34963)}
 }
 const sphere=geometry(ball),rod=(spec.B.length+spec.lines.length)>0?geometry(cylinder):null
 function mesh(type,rgb){
  const key=type+rgb
  if(!colors.has(rgb)){
   const col=new T.Color(rgb).toArray()
   colors.set(rgb,scene.materials.push({name:rgb,pbrMetallicRoughness:{baseColorFactor:[...col,1],metallicFactor:0.025,roughnessFactor:0.35}})-1)
  }
  if(!used.has(key))used.set(key,scene.meshes.push({name:key,primitives:[{...(type==='sphere'?sphere:rod),material:colors.get(rgb)}]})-1)
  return used.get(key)
 }
 const root={name:d.name,rotation:spec.q.toArray(),children:[]}
 scene.nodes.push(root)
 function put(node){root.children.push(scene.nodes.push(node)-1)}
 for(const [i,a]of spec.a.entries())put({name:a.s+' '+(i+1),mesh:mesh('sphere',a.col),translation:a.p.toArray(),scale:[a.r,a.r,a.r]})
 const lines=spec.lines.map(([p,q])=>[p,q,.006,'#557190'])
 for(const [i,[a,b,r,rgb]]of [...spec.B,...lines].entries()){
  const q=new T.Quaternion().setFromUnitVectors(axisY,b.clone().sub(a).normalize())
  put({name:'segment '+(i+1),mesh:mesh('rod',rgb),translation:a.clone().lerp(b,.5).toArray(),rotation:q.toArray(),scale:[r,a.distanceTo(b),r]})
 }
 scene.buffers.push({byteLength:offset})
 const raw=Buffer.from(JSON.stringify(scene))
 let doc=Buffer.concat([raw,Buffer.alloc((4-raw.length%4)%4,32)]),bin=Buffer.concat(buffers)
 const ints=list=>{const buf=Buffer.alloc(4*list.length);list.forEach((z,i)=>buf.writeUInt32LE(z,i*4));return buf}
 return Buffer.concat([ints([0x46546c67,2,28+doc.length+bin.length,doc.length,0x4e4f534a]),doc,ints([bin.length,0x004e4942]),bin])
}

