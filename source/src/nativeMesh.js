// This reader is only called after an exact match with a bundled, audited GLB.
// Use the actual index/position/normal buffers and the full node transforms.
// Neither the lab's ball constructor nor a preview image participates here.
import {Color,Matrix3,Matrix4,Quaternion,Vector3,Box3} from 'three'
import {clamp,touchDrag} from './core'
const V=Vector3,Q=Quaternion
const valid=yes=>{if(!yes)throw new Error('三维文件与本版的网格格式不符。')}
export function decodeGLB(b){
 const raw=new DataView(b.buffer,b.byteOffset,b.byteLength)
 const u32=i=>raw.getUint32(i,true)
 valid(u32(0)===0x46546c67&&u32(4)===2&&u32(8)===b.length&&u32(16)===0x4e4f534a)
 const end=20+u32(12)
 const g=JSON.parse(new TextDecoder().decode(b.subarray(20,end)))
 valid(end+8+u32(end)===b.length&&u32(end+4)===0x004e4942&&g.buffers.length===1&&!g.buffers[0].uri)
 const accessor=(i,idx=false)=>{
  const a=g.accessors[i],v=g.bufferViews[a.bufferView]
  const Type=idx?Uint16Array:Float32Array,n=a.count*(idx?1:3)
  valid(a.componentType===(idx?5123:5126)&&a.type===(idx?'SCALAR':'VEC3'))
  valid(v.buffer===0&&!v.byteStride&&!a.sparse&&(a.byteOffset||0)+n*Type.BYTES_PER_ELEMENT<=v.byteLength)
  const offset=end+8+(v.byteOffset||0)+(a.byteOffset||0)
  valid(offset+n*Type.BYTES_PER_ELEMENT<=b.byteLength)
  return new Type(b.buffer,b.byteOffset+offset,n)
 }
 const stats={objects:0,spheres:0,rods:0,vertices:0,triangles:0}
 const batches=[],box=new Box3(),pt=new V(),normal=new V()
 const walked=new Set()
 function visit(i,parent){
  valid(!walked.has(i))
  walked.add(i)
  const node=g.nodes[i],tr=new Matrix4().compose(
   new V().fromArray(node.translation||[0,0,0]),
   new Q().fromArray(node.rotation||[0,0,0,1]).normalize(),
   new V().fromArray(node.scale||[1,1,1])).premultiply(parent)
  valid(!node.matrix&&tr.determinant()>0)
  if(node.mesh!==undefined){
   const mesh=g.meshes[node.mesh],sphere=mesh.name.startsWith('sphere#')
   valid(sphere||mesh.name.startsWith('rod#'))
   ++stats.objects
   ++stats[sphere?'spheres':'rods']
   for(const p of mesh.primitives){
    valid((p.mode??4)===4)
    const verts=accessor(p.attributes.POSITION),norms=accessor(p.attributes.NORMAL),faces=accessor(p.indices,true)
    const tint=new Color().fromArray(g.materials[p.material].pbrMetallicRoughness.baseColorFactor).convertLinearToSRGB()
    valid(verts.length===norms.length&&faces.length%3===0)
    const n=verts.length/3,nm=new Matrix3().getNormalMatrix(tr)
    const points=new Float32Array(n*6)
    for(let i=0;i<n;i++){
     pt.fromArray(verts,i*3).applyMatrix4(tr)
     normal.fromArray(norms,i*3).applyMatrix3(nm).normalize()
     box.expandByPoint(pt)
     pt.toArray(points,i*6)
     normal.toArray(points,i*6+3)
    }
    for(const k of faces)valid(k<n)
    stats.vertices+=n
    stats.triangles+=faces.length/3
    batches.push({points,faces,rgb:[tint.r*255,tint.g*255,tint.b*255]})
   }
  }
  for(const c of node.children||[])visit(c,tr)
 }
 for(const k of g.scenes[g.scene].nodes)visit(k,new Matrix4())
 valid(walked.size===g.nodes.length&&stats.spheres>0)
 const center=box.getCenter(new V())
 let extent=0
 for(const {points} of batches)for(let i=0;i<points.length;i+=6){
  pt.fromArray(points,i).sub(center).toArray(points,i)
  extent=Math.max(extent,pt.lengthSq())
 }
 const radius=Math.sqrt(extent)
 valid(radius>0&&Number.isFinite(radius))
 // One uniform display scale, after computing all world-space dimensions.
 return {stats,batches,radius,center:center.toArray(),bounds:[box.min.toArray(),box.max.toArray()]}
}

// Perspective-correct triangle rasterizer. It can be used on classroom
// machines without hardware acceleration. The optional edges are barycentric
// distances in pixels. The Z test hides back surfaces and occluded bonds.
export function painter(canvas,mesh){
 const ctx=canvas.getContext('2d',{alpha:true})
 let depth,rgba,w,h
 const scratch=new Float32Array(Math.max(...mesh.batches.map(b=>b.points.length/6))*5)
 return function draw(q,zoom,grid,moving){
  const W=canvas.clientWidth,H=canvas.clientHeight
  if(!W||!H)return
  const scale=Math.min(moving?1:1.56*Math.min(1.3,devicePixelRatio),Math.sqrt((moving?280000:1430000)/(W*H)))
  const nx=Math.max(1,Math.round(W*scale)),ny=Math.max(1,Math.round(H*scale))
  if(w!==nx||h!==ny){
   canvas.width=w=nx
   canvas.height=h=ny
   depth=new Float32Array(w*h)
   rgba=ctx.createImageData(w,h)
  }else{depth.fill(0);rgba.data.fill(0)}
  const pixels=rgba.data
  const m=new Matrix4().makeRotationFromQuaternion(q).elements
  const eye=mesh.radius*4.6,mag=Math.min(w,h)*.426*zoom*4.6
  const line=Math.min(1.4,Math.max(.67,scale*.87)),p=scratch
  for(const {points:v,faces,rgb} of mesh.batches){
   for(let i=0,j=0;i<v.length;i+=6,j+=5){
    const x=v[i],y=v[i+1],z=v[i+2],nx=v[i+3],ny=v[i+4],nz=v[i+5]
    const u=m[0]*x+m[4]*y+m[8]*z,t=m[1]*x+m[5]*y+m[9]*z
    const inv=1/(eye-m[2]*x-m[6]*y-m[10]*z)
    p[j]=w*.5+mag*u*inv
    p[j+1]=h*.5-mag*t*inv
    p[j+2]=inv
    const a=m[0]*nx+m[4]*ny+m[8]*nz,b=m[1]*nx+m[5]*ny+m[9]*nz,c=m[2]*nx+m[6]*ny+m[10]*nz
    const key=Math.max(0,-.49*a+.62*b+.613*c)
    const rim=(1-Math.min(1,Math.abs(c)))**3
    const spec=Math.max(0,-.26*a+.34*b+.904*c)**44
    p[j+3]=(.51+.54*key+.08*Math.max(0,.7*a-.64*b+.31*c))*inv
    p[j+4]=(8+75*spec+24*rim)*inv
   }
   for(let ti=0;ti<faces.length;ti+=3){
    const a=5*faces[ti],b=5*faces[ti+1],c=5*faces[ti+2]
    const ax=p[a],ay=p[a+1],bx=p[b],by=p[b+1],cx=p[c],cy=p[c+1]
    const ub=bx-ax,vb=by-ay,uc=cx-ax,vc=cy-ay
    const det=ub*vc-vb*uc
    if(det>=-1e-7)continue
    const l=Math.max(0,Math.ceil(Math.min(ax,bx,cx)-.5)),r=Math.min(w-1,Math.floor(Math.max(ax,bx,cx)-.5))
    const t=Math.max(0,Math.ceil(Math.min(ay,by,cy)-.5)),bottom=Math.min(h-1,Math.floor(Math.max(ay,by,cy)-.5))
    if(l>r||t>bottom)continue
    const bu=vc/det,bv=-uc/det,cu=-vb/det,cv=ub/det
    const af=grid?1/Math.sqrt((bu+cu)**2+(bv+cv)**2):0
    const bf=grid?1/Math.sqrt(bu*bu+bv*bv):0,cf=grid?1/Math.sqrt(cu*cu+cv*cv):0
    const weight=grid ? .68*Math.min(1,-det/22):0
    for(let y=t;y<=bottom;y++){
     let bi=(l+.5-ax)*bu+(y+.5-ay)*bv,ci=(l+.5-ax)*cu+(y+.5-ay)*cv
     for(let x=l,k=y*w+l;x<=r;x++,k++,bi+=bu,ci+=cu){
      const ai=1-bi-ci
      if(ai<-.00001||bi<-.00001||ci<-.00001)continue
      const z=p[a+2]*ai+p[b+2]*bi+p[c+2]*ci
      if(z<=depth[k])continue
      depth[k]=z
      const bright=(p[a+3]*ai+p[b+3]*bi+p[c+3]*ci)/z
      const glow=(p[a+4]*ai+p[b+4]*bi+p[c+4]*ci)/z
      const wire=grid?weight*Math.max(0,1-Math.min(ai*af,bi*bf,ci*cf)/line):0
      const light=bright*(1-wire),shine=glow*(1-wire)
      const dark=rgb[1]<110
      pixels[4*k]=rgb[0]*light+shine+wire*(dark?141:10)
      pixels[4*k+1]=rgb[1]*light+shine+wire*(dark?235:36)
      pixels[4*k+2]=rgb[2]*light+shine+wire*(dark?224:55)
      pixels[4*k+3]=255
     }
    }
   }
  }
  ctx.putImageData(rgba,0,0)
 }
}

export function interact(canvas,mesh,report){
 const draw=painter(canvas,mesh)
 const points=new Map(),listeners=new AbortController()
 const q=new Q(),qx=new V(1,0,0),qy=new V(0,1,0)
 let scale=1,lines=true,raf=0,alive=true
 function paint(){
  raf=0
  if(!alive||!canvas.isConnected)return
  draw(q,scale,lines,points.size>0)
  const d=canvas.dataset
  d.pose=q.toArray().map(x=>x.toFixed(6)).join(' ')
  d.zoom=scale.toFixed(4)
  d.mesh=lines?'grid':'solid'
  d.busy=points.size?'true':'false'
  report(scale,lines)
 }
 const schedule=()=>{if(!raf&&alive)raf=requestAnimationFrame(paint)}
 function rotate(dx,dy){
  q.premultiply(new Q().setFromAxisAngle(qy,dx))
  q.premultiply(new Q().setFromAxisAngle(qx,dy)).normalize()
  schedule()
 }
 function zoom(k){if(k>0&&Number.isFinite(k))scale=clamp(scale*k,.55,3.8);schedule()}
 const listen=(target,key,fn,opts={})=>target.addEventListener(key,fn,{...opts,signal:listeners.signal})
 touchDrag(canvas)
 const stop=()=>{
  const ids=[...points.keys()]
  points.clear()
  for(const id of ids)if(canvas.hasPointerCapture(id))canvas.releasePointerCapture(id)
  if(ids.length)schedule()
 }
 const move=e=>{
  if(!points.has(e.pointerId))return
  const pt=points.get(e.pointerId),next=[e.clientX,e.clientY]
  const other=[...points.values()].find(a=>a!==pt)
  points.set(e.pointerId,next)
  if(other){
   const span=a=>Math.hypot(a[0]-other[0],a[1]-other[1])
   const before=span(pt),after=span(next)
   if(Math.min(before,after)>10)zoom(after/before)
  }else{
   const f=3.75/Math.max(120,Math.min(canvas.clientHeight,canvas.clientWidth))
   rotate((next[0]-pt[0])*f,(next[1]-pt[1])*f)
  }
 }
 const up=e=>{if(points.delete(e.pointerId))schedule()}
 listen(canvas,'pointerdown',e=>{
  if(e.button!==0||points.size>=2)return
  canvas.setPointerCapture(e.pointerId)
  points.set(e.pointerId,[e.clientX,e.clientY])
 })
 listen(canvas,'pointermove',move)
 for(const action of ['pointerup','pointercancel','lostpointercapture'])listen(canvas,action,up)
 listen(window,'blur',stop)
 listen(document,'visibilitychange',stop)
 listen(canvas,'wheel',e=>{
  if(e.ctrlKey)return
  e.preventDefault()
  zoom(Math.exp(clamp(-e.deltaY*.0014,-.22,.22)))
 },{passive:false})
 const obs=new ResizeObserver(schedule)
 obs.observe(canvas)
 function control(k){
  stop()
  const angle=Math.PI/8
  switch(k){
   case 'left':rotate(-angle,0);break
   case 'right':rotate(angle,0);break
   case 'up':rotate(0,-angle);break
   case 'down':rotate(0,angle);break
   case 'near':zoom(1.22);break
   case 'far':zoom(1/1.22);break
   case 'home':q.identity();scale=1;break
   case 'grid':lines=true;break
   case 'solid':lines=false;break
   default:return
  }
  schedule()
 }
 listen(canvas,'keydown',e=>{
  const action={ArrowLeft:'left',ArrowRight:'right',ArrowUp:'up',ArrowDown:'down',Home:'home','+':'near','=':'near','-':'far'}[e.key]
  if(action){e.preventDefault();control(action)}
 })
 schedule()
 return {control,dispose(){alive=false;obs.disconnect();listeners.abort();cancelAnimationFrame(raf);stop()}}
}
