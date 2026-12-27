// Teacher-selectable models, static orthographic illustrations and optional perspective video rendered from rigid 3D geometry.
import molecules from '../src/models.json'
import {crystals,solidModel,orbitals} from '../src/solid'
import {layout,buildGL,lens} from '../src/render3d'
import * as T from 'three'
const species=[...molecules,...crystals.map(d=>solidModel(d)),...orbitals]
const gl=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:true})
const cam=new T.OrthographicCamera(-1,1,1,-1,.01,500)
cam.position.z=110
const camera=new T.PerspectiveCamera()
let current,scene,group,L
function init(key,renderSize){
 if(key+':'+renderSize===current)return
 if(scene){
  const gs=new Set(),ms=new Set()
  scene.traverse(o=>{if(o.geometry)gs.add(o.geometry);if(o.material)ms.add(o.material)})
  for(let g of gs)g.dispose()
  for(let m of ms)m.dispose()
 }
 current=key+':'+renderSize
 const d=species.find(x=>x.id===key)
 if(!d)throw Error('Missing '+key)
 const opts={style:'ball',renderSize}
 L=layout(d,opts)
 scene=new T.Scene()
 group=buildGL(scene,L,d,opts)
}
function paint({key,limit=1500,turn=null,cut=0}){
 init(key,limit)
 const spin=turn!=null
 const q=L.q.clone()
 if(spin)q.premultiply(new T.Quaternion().setFromAxisAngle(new T.Vector3(0,1,0),turn))
 let w=limit,h=limit,left,right,top,bottom
 if(!L.cloud&&!spin){
  const bounds=new T.Box3()
  for(let {p,r}of L.a){
   const t=p.clone().applyQuaternion(q)
   bounds.expandByPoint(t.clone().addScalar(r));bounds.expandByPoint(t.clone().subScalar(r))
  }
  const {min,max}=bounds
  const dx=max.x-min.x,dy=max.y-min.y,pad=.046*Math.max(dx,dy)
  left=min.x-pad;right=max.x+pad;top=max.y+pad;bottom=min.y-pad
  let s=limit/Math.max(right-left,top-bottom)
  w=Math.min(limit,Math.ceil(s*(right-left)))
  h=Math.min(limit,Math.ceil(s*(top-bottom)))
 }else{
  const scale=L.cloud?.rmax||L.maxr*1.08
  left=bottom=-scale;top=right=scale
 }
 if(gl.domElement.width!==w||gl.domElement.height!==h)gl.setSize(w,h,false)
 Object.assign(cam,{left,right,top,bottom});cam.updateProjectionMatrix()
 group.quaternion.copy(q)
 if(spin)gl.setClearColor('#ffffff',1)
 else gl.setClearColor(0,0)
 if(spin&&!L.cloud){
  const {eye,extent}=lens(L,true)
  camera.position.z=eye
  camera.near=.25*eye;camera.far=2*eye
  camera.fov=2*Math.atan(extent*1.078/eye)*180/Math.PI
  camera.aspect=w/h
  camera.updateProjectionMatrix()
  gl.render(scene,camera)
 }else gl.render(scene,cam)
 return gl.domElement.toDataURL(spin?'image/jpeg':'image/webp',spin?.94:.97).split(',')[1]
}
window.paint=paint

