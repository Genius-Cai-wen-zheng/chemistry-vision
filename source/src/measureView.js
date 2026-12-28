// Rigid camera orientations for a measured triple. Coordinates, bonds and
// the measured angle never change. A face view is perpendicular to ABC.
// Looking along AC brings A and C onto one orthographic ray. In the
// collinear case there is no unique plane and all three share that ray.
import {Matrix4,Quaternion,Vector3} from 'three'
import {rodDepth,shellDepth} from './raycast'
const yAxis=new Vector3(0,1,0)
const yaw=radians=>new Quaternion().setFromAxisAngle(yAxis,radians)

function visible(L,indices,q){
 const turn=p=>p.clone().applyQuaternion(q)
 const sites=L.a.map(b=>turn(b.p))
 const rods=L.B.map(([a,b,r])=>[turn(a),turn(b),r])
 const lone=(L.lp||[]).map(b=>[turn(b.p),b.r])
 // Only opaque surfaces participate, as in the picking implementation.
 return indices.filter(i=>{
  const {x,y,z}=sites[i],top=z+L.a[i].r+1e-7
  return !sites.some((p,k)=>k!==i&&shellDepth(x,y,Infinity,p,L.a[k].r)>top)
   &&!rods.some(([a,b,r])=>rodDepth(x,y,Infinity,a,b,r)>top)
   &&!lone.some(([p,r])=>shellDepth(x,y,Infinity,p,r)>top)
 }).length
}

export function measuredViews(L,indices,prior){
 if(indices.length!==3||new Set(indices).size!==3)return null
 const [a,b,c]=indices.map(i=>L.a[i]?.p)
 if(![a,b,c].every(p=>p&&Number.isFinite(p.lengthSq())))return null
 const u=a.clone().sub(b),v=c.clone().sub(b),x=c.clone().sub(a)
 if(Math.min(x.lengthSq(),u.lengthSq(),v.lengthSq())<1e-16)return null
 x.normalize()
 let z=u.normalize().cross(v.normalize())
 const collinear=z.lengthSq()<1e-18
 if(collinear){
  // Use an auxiliary camera direction only to choose a roll angle for a line.
  const undo=prior.clone().invert()
  z=x.clone().cross(yAxis.clone().applyQuaternion(undo))
  if(z.lengthSq()<1e-12)z=x.clone().cross(new Vector3(1,0,0).applyQuaternion(undo))
 }
 const y=z.normalize().cross(x).normalize()
 z=x.clone().cross(y).normalize()
 const matrix=new Matrix4().makeBasis(x,y,z).transpose()
 const face=new Quaternion().setFromRotationMatrix(matrix).normalize()
 const candidates=[face,yaw(Math.PI).multiply(face)].map(rotation=>({
  rotation,count:visible(L,indices,rotation),angle:prior.angleTo(rotation)
 }))
 // Prefer the unobstructed side and then the shorter turn. Neither option
 // mirrors the molecule. Both are proper rotations, including chiral sites.
 candidates.sort((a,b)=>b.count-a.count||a.angle-b.angle)
 const {rotation:front,count}=candidates[0]
 return {front,side:yaw(Math.PI/2).multiply(front).normalize(),collinear,count}
}

export function companionPose(from,to,other,mirrored){
 const delta=to.clone().multiply(from.clone().invert()).normalize()
 // Same convention as manual linked rotation, including R/S pairs.
 if(mirrored){delta.y*=-1;delta.z*=-1}
 return delta.multiply(other).normalize()
}

// One clock for both canvases. A delayed callback may carry an old
// frame timestamp. Use wall time on the first callback of each frame,
// and share the resulting fraction for the other canvas.
export function cameraClock(duration,now=()=>performance.now()){
 const start=now()
 let frame=-1,t=0
 return stamp=>{
  if(stamp!==frame){
   frame=stamp
   const dt=Math.max(0,now()-start)
   t=duration>0?Math.min(1,dt/duration):1
  }
  return t
 }
}
