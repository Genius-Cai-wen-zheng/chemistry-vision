import * as T from 'three'
import {measuredViews} from './measureView'
import {pickLabels} from './pickLabels'
import {renderer as rayRenderer,shellDepth,rodDepth} from './raycast'
import {touchDrag,clamp,getStore,setStore,scenePaused} from './core'
import {sampleCloud} from './solid'
const V=T.Vector3,Q=T.Quaternion,vec=(x=0,y=0,z=0)=>new V(x,y,z)
export const atoms={
 H:['氢','#f1f6fc',.294,1.2],C:['碳','#3a4658',.467,1.7],O:['氧','#f14343',.426,1.52],N:['氮','#3977ec',.446,1.55],B:['硼','#ef9f82',.443,1.92],F:['氟','#47d3a2',.393,1.47],Cl:['氯','#51b960',.52,1.75],P:['磷','#fa9029',.54,1.8],S:['硫','#ffc72b',.54,1.8],Br:['溴','#a53c27',.572,1.85],I:['碘','#8142b8',.645,1.98],
 Si:['硅','#d99d62',0.554,2.1],Ge:['锗','#528787',0.575,2.11],Sn:['锡','#657a91',0.63,2.17],Se:['硒','#e79805',0.568,1.9],Te:['碲','#c07013',0.613,2.06],As:['砷','#ad68d5',0.575,1.85],Sb:['锑','#914ead',0.618,2.06],Hg:['汞','#9395b4',0.638,1.55],
 'Mg²⁺':['镁离子','#2589b3'],'Cl⁻':['氯离子','#51bf78'],'Cs⁺':['铯离子','#9a78e4'],'Na⁺':['钠离子','#7967dc'],'Ca²⁺':['钙离子','#3285df'],'F⁻':['氟离子','#3bcead'],Mg:['镁','#6c839e'],'Ba²⁺':['钡离子','#9564ba'],'Ti⁴⁺':['钛(Ⅳ)','#157f9b'],'O²⁻':['氧离子','#e64444'],Cu:['铜','#d78144'],Fe:['铁','#71819b']
}
export const dist=(a,b)=>new V(...a.slice(1)).distanceTo(new V(...b.slice(1)))
export const angle=(a,b,c)=>{const B=new V(...b.slice(1));return new V(...a.slice(1)).sub(B).angleTo(new V(...c.slice(1)).sub(B))*180/Math.PI}
function pose(d){
 if(d.pose)return new Q(...d.pose).normalize()
 const preset={blackP:[.23527,1.23903,-.06],'I2-crystal':[.51757,-.99212,-.055],SiC:[.15197,-.4612,.07],MgO:[.35989,-.63889,.045],'ice-Ih':[.42,-.32,.06],Mg:[.5426,-1.1138,.08],Si:[.18,-1.0515,.08],BaTiO3:[.18,-1.1554,.08],'CO2-dry':[.18,-.2831,.08],CH3CH2OH:[.32,2.95,-.14],NH3:[-1.12,.29,0],CH4:[-.31,.6,-.23],H2O:[0,Math.PI/2,Math.PI/2],H2S:[0,Math.PI/2,Math.PI/2],HCHO:[0,Math.PI/2,.16],CO2:[0,1.57,.1],C6H6:[.63,-.18,.05],C2H2:[0,1.4,.09],C2H4:[.14,1.27,-.14],C2H6:[.49,1.07,.24],BF3:[.2,-.06,0],CH3COOH:[.7,.36,.2],graphite:[-1.12,.15,.17],SF6:[.45,.68,.25]}
 return new Q().setFromEuler(new T.Euler(...(preset[d.id]||(d.cloud?[.98,-.38,-.28]:d.solid?[.43,-.52,.08]:d.atoms.length===2?[0,1.35,-.06]:[.42,-.42,.1])),'ZXY'))
}
export function layout(d,o){
 const q=pose(d)
 if(o.pairs&&d.id==='H2O')q.premultiply(new Q().setFromAxisAngle(vec(0,1,0),.75))
 if(d.cloud)return {a:[],B:[],lines:[],q,cloud:sampleCloud(d.id,o.cut),fit:[1,1]}
 let points=(d.full||d.atoms).map(t=>new V(...t.slice(1)))
 const center=new T.Box3().setFromPoints(points).getCenter(vec())
 if(d.solid&&d.id!=='graphite')center.fromArray(d.center)
 const a=d.atoms.map(([s,...xyz],i)=>({p:new V(...xyz).sub(center),s,col:atoms[s][1],r:d.solid?d.radii[i]:o.style==='space'?atoms[s][3]:o.style==='stick'?.136:atoms[s][2]}))
 if(d.motion)for(const v of a)v.r=v.s==='H'?.26:.49
 const B=[],lines=(d.lines||[]).map(b=>b.map(t=>new V(...t).sub(center)))
 const glyphFront=vec(0,0,1).applyQuaternion(q.clone().invert())
 if(o.style!=='space'||d.solid)for(let [i,j,n] of d.bonds){
  let u=a[i].p,v=a[j].p,w=v.clone().sub(u).normalize()
  if(d.bondStyle==='links'||d.bondStyle==='nitro'&&[a[i].s,a[j].s].sort().join('')==='NO')n=1
  const rad=d.id==='ice-Ih'?.024:d.solid?d.near*(d.fragment?(d.ion?.069:.056):['graphite','C','Si','SiC','blackP','I2-crystal'].includes(d.id)?.082:d.id==='CO2-dry'?.067:.034):n===2?.066:n===3?.055:o.style==='stick'?.13:.104
  // Choose the separation vector once in molecular coordinates. A rigid
  // rotation carries every component, including double and triple rods.
  const offset=w.clone().cross(glyphFront)
  if(offset.lengthSq()<1e-12)offset.crossVectors(w,Math.abs(w.x)<.9?vec(1):vec(0,1))
  offset.normalize()
  for(const k of n===2?[-.5,.5]:n===3?[-1,0,1]:[0]){
   const off=offset.clone().multiplyScalar(rad*2.68*k)
   const s=u.clone().add(off),t=v.clone().add(off),m=s.clone().lerp(t,.5)
   const mono=d.solid||o.style!=='stick'
   if(mono)B.push([s,t,rad,d.solid?'#97a9b8':'#abb9c9'])
   else B.push([s,m,rad,a[i].col],[m,t,rad,a[j].col])
  }
 }
 // Intermolecular hydrogen bonds have their own dashed 3D geometry.
 for(const [h,o] of d.hydrogenBonds||[]){
  const u=a[h].p,v=a[o].p
  for(let i=0;i<4;i++){
   const s=.195+i*.136
   B.push([u.clone().lerp(v,s),u.clone().lerp(v,s+.076),.012,'#139889'])
  }
 }
 if(d.motion)for(const [i,j] of [[1,2],[0,1]])B.push([a[i].p,a[j].p,.085,'#98aabe'])
 if(o.style!=='space')for(const ring of d.rings||[]){
  const c=ring.reduce((s,i)=>s.add(a[i].p),vec()).multiplyScalar(1/ring.length)
  let u=a[ring[0]].p.clone().sub(c),v=a[ring[1]].p.clone().sub(c)
  let axis=u.clone().cross(v).normalize();u.multiplyScalar(.535)
  const point=k=>u.clone().applyAxisAngle(axis,2*Math.PI*k/60).add(c)
  for(let i=0;i<60;i++)B.push([point(i),point(i+1),.035,'#557080'])
 }
 // Direction markers for the lone pairs, not additional atoms.
 const lp=[]
 if(o.pairs&&['H2O','NH3'].includes(d.id)){
  let axis=a.slice(1).reduce((s,b)=>s.add(b.p.clone().sub(a[0].p)),vec()).normalize().negate()
  let normal=a[1].p.clone().sub(a[0].p).cross(a[2].p.clone().sub(a[0].p)).normalize()
  const tangent=axis.clone().cross(normal).normalize()
  for(let j of d.id==='H2O'?[-1,1]:[0]){
   let unit=j?axis.clone().multiplyScalar(.57735).addScaledVector(normal,j*.8165):axis
   const pp=a[0].p.clone().addScaledVector(unit,.79)
   for(let s of [-1,1])lp.push({p:pp.clone().addScaledVector(tangent,.105*s),r:.079,col:'#0fa491',s:''})
  }
 }
 const envelope=d.solid?points.map((p,i)=>({p:p.clone().sub(center),r:d.allRadii[i]})):[...a,...lp]
 let maxr=Math.max(...envelope.map(b=>b.p.length()+b.r))
 const fit=['x','y'].map(axis=>Math.max(...envelope.map(b=>Math.abs(b.p.clone().applyQuaternion(q)[axis])+b.r),maxr*.57))
 return {a,B,lines,lp,q,fit,maxr,envelope}
}
export function buildGL(scene,L,d,o){
 const group=new T.Group();scene.add(group)
 // Choose one smooth mesh per scene at construction. For a circle of R
 // pixels, R(1 - cos(pi/n)) <= R*pi²/(2*n²). Target ~0.25 px at
 // normal viewing scale, including perspective magnification. Keep that
 // topology during touch and rotation. Never quantise a world transform.
 const span=clamp(o.renderSize||1080,880,2160)
 const radius=L.maxr||1
 const density=.46*span/radius
 const screenRadius=({r,p})=>density*r/(1-p.length()/(3.65*radius))
 const maxPx=Math.max(0,...L.a.map(screenRadius))
 const detail=(r,lo,hi)=>clamp(Math.ceil(Math.sqrt(20*r)/4)*4,lo,hi)
 const n=d.motion?64:detail(maxPx,20,96)
 const m=d.motion?24:detail(density*Math.max(0,...L.B.map(s=>s[2]))*1.35,12,48)
 const sphere=new T.SphereGeometry(1,n,Math.ceil(n*.625/2)*2)
 const rod=new T.CylinderGeometry(1,1,1,m),mats=new Map()
 function mat(col){
  if(!mats.has(col))mats.set(col,new T.MeshPhongMaterial({color:col,shininess:55,specular:0x818793}))
  return mats.get(col)
 }
 let mesh=[]
 for(let b of [...L.a,...(L.lp||[])]){
  let geo=sphere,material=mat(b.col)
  if(!d.solid&&!d.motion&&o.style!=='stick'){
   geo=sphere.clone();let pos=geo.attributes.position,tint=[]
   const neighbors=L.a.filter(t=>t!==b&&b.p.distanceTo(t.p)<2.55*b.r+2*t.r)
   const normal=vec(),delta=vec(),p=vec()
   for(let k=0;k<pos.count;k++){
    normal.fromBufferAttribute(pos,k);p.copy(b.p).addScaledVector(normal,b.r);let shade=1
    for(let other of neighbors){
     delta.subVectors(other.p,p);let l=delta.length()
     if(l>1e-6)shade*=1-Math.min(.72,(other.r/l)**2*1.15*Math.max(0,delta.dot(normal)/l))
    }
    tint.push(shade,shade,shade)
   }
   geo.setAttribute('color',new T.Float32BufferAttribute(tint,3))
   material=material.clone();material.vertexColors=true
  }
  let obj=new T.Mesh(geo,material);obj.position.copy(b.p);obj.scale.setScalar(b.r)
  if(!d.solid&&!d.motion&&!material.vertexColors) obj.material=material.clone()
  group.add(obj);mesh.push(obj)
 }
 for(let [u,v,r,col] of L.B){
  let obj=new T.Mesh(rod,mat(col));obj.position.copy(u).lerp(v,.5);obj.scale.set(r,u.distanceTo(v),r);obj.quaternion.setFromUnitVectors(vec(0,1),v.clone().sub(u).normalize());group.add(obj)
 }
 if(L.lines.length)group.add(new T.LineSegments(new T.BufferGeometry().setFromPoints(L.lines.flat()),new T.LineBasicMaterial({color:0x557190,transparent:true,opacity:.7})))
 if(L.cloud){
  for(let sign of [true,false]){
   let pts=L.cloud.points.filter(a=>a[3]===sign).flatMap(a=>a.slice(0,3))
   if(!pts.length)continue
   let geom=new T.BufferGeometry()
   geom.setAttribute('position',new T.Float32BufferAttribute(pts,3))
   group.add(new T.Points(geom,new T.PointsMaterial({color:sign?0x078981:0xe86f38,size:2.7,opacity:.24,depthWrite:false,transparent:true,sizeAttenuation:false})))
  }
 }
 const hemi=new T.HemisphereLight(0xf3f7ff,0xb3c1d4,1.07);scene.add(hemi)
 for(let [x,y,z,pow,col] of [[-5,9,6,1.68,0xfffcf9],[4,1,-3,2.0,0xd4e4ff],[-4,1,-5,1.45,0xefffff],[2,4,5,.4,0xf6ffff]]){
  const l=new T.DirectionalLight(col,pow);l.position.set(x,y,z);scene.add(l)
 }
 sphere.computeBoundingSphere()
 return group
}
// Keep a fixed angular field during rotations. The silhouette of a bounding
// sphere seen from D has radius R/sqrt(1-R²/D²) on the plane through O.
export function lens(L,perspective){
 const radius=L.cloud?.rmax||L.maxr
 const eye=perspective?3.65*radius:Infinity
 return {eye,extent:radius/Math.sqrt(1-(radius/eye)**2)}
}
export function thumbnail(canvas,d){
 const L=layout(d,{style:'ball'}),{eye,extent}=lens(L,!L.cloud)
 const render=rayRenderer(canvas)
 const w=canvas.width=176,h=canvas.height=140
 const q=new Q()
 const draw=theta=>{
  q.setFromAxisAngle(vec(0,1,0),theta).multiply(L.q)
  render(L,q,eye,(d.cloud?.55:.458)*Math.min(w,h)/extent,true)
 }
 draw(0);canvas.dataset.ready='1';canvas.dataset.pipeline='raycast-zbuffer'
 return draw
}
export function linkPair(views,enabled=true,mirror=false){
 if(views.length!==2)return
 views.forEach((v,i)=>v.link(enabled?views[1-i]:null,mirror,i===0))
}
// Selecting the renderer never changes the source model. In automatic mode
// prefer a hardware WebGL context. Browsers using an explicit CPU emulator
// can be much slower tessellating the meshes than testing the exact surfaces.
// Retain only the local yes/no result while the document is open.
let choice,emulated
const validMode=v=>['auto','gpu','software'].includes(v)
export function rendererMode(){
 if(!choice){
  const saved=getStore('renderer3D','')
  choice=validMode(saved)?saved:getStore('software3D',false)===true?'software':'auto'
 }
 return choice
}
export function setRendererMode(mode){
 if(!validMode(mode))return false
 choice=mode
 if(mode==='auto')emulated=undefined
 return setStore('renderer3D',mode)
}
function softwareDevice(gl){
 try{
  const ext=gl.getExtension('WEBGL_debug_renderer_info')
  if(!ext)return false
  return /SwiftShader|llvmpipe|softpipe|Software Rasterizer|Basic Render Driver|Windows Advanced Rasterization Platform|\bWARP\b/i.test(gl.getParameter(ext.UNMASKED_RENDERER_WEBGL))
 }catch{return false}
}
export function viewer(root,d,o,pick){
 let emphasis=[],partner=null,isMirror=false,leader=true
 function rotate(delta){
  stopView()
  q.premultiply(delta).normalize()
  partner?.turn(delta,isMirror)
  dirty=true
 }
 let glide=null,viewComplete=null
 let L=layout(d,o),q=L.q.clone(),scale=1,width=0,height=0,s=1,rotating=!!o.spin,dirty=true,selected=[],gl=null,group,software,frame,labels=!!o.labels,axis=!!o.axis
 let canvas=document.createElement('canvas')
 const overlay=document.createElement('canvas')
 root.prepend(canvas,overlay);overlay.className='overlay';canvas.style.touchAction='none'
 const scene=new T.Scene(),orthographic=new T.OrthographicCamera(-1,1,1,-1,.01,500),perspective=new T.PerspectiveCamera()
 orthographic.position.z=110
 let {eye,extent}=lens(L,!!o.perspective)
 function projection(enabled){
  stopView()
  const view=lens(L,enabled);eye=view.eye;extent=view.extent
  root.dataset.projection=enabled?'perspective':'orthographic'
  dirty=true
 }
 projection(!!o.perspective)
 let ratio=Math.min(2,window.devicePixelRatio||1)
 const oc=overlay.getContext('2d')
 function dropScene(){
  scene.traverse(m=>{m.geometry?.dispose();m.material?.dispose()})
  scene.clear();group=null
  gl?.dispose()
 }
 function replaceSurface(){
  const next=document.createElement('canvas')
  next.style.touchAction='none'
  canvas.replaceWith(next);canvas=next
 }
 const mode=rendererMode(),auto=mode==='auto'
 root.dataset.rendererMode=mode
 try{
  let context=mode!=='software'&&!(auto&&emulated)&&canvas.getContext('webgl2',{alpha:true,antialias:true,preserveDrawingBuffer:true,failIfMajorPerformanceCaveat:auto})
  if(auto&&context&&emulated===undefined){
   emulated=softwareDevice(context)
   if(emulated){
    context.getExtension('WEBGL_lose_context')?.loseContext()
    context=null;replaceSurface()
   }
  }
  if(context){
   gl=new T.WebGLRenderer({canvas,context,antialias:true,alpha:true,preserveDrawingBuffer:true})
   gl.setPixelRatio(ratio)
   group=buildGL(scene,L,d,{...o,renderSize:Math.min(root.clientWidth,root.clientHeight)*ratio})
  }
 }catch(e){
  // Context acquisition may succeed before renderer initialization fails.
  // Such a canvas cannot be reused for a software framebuffer.
  console.warn('WebGL 2 初始化失败，切换为三维软件渲染',e)
  dropScene();gl=null;replaceSurface()
 }
 if(!gl)software=rayRenderer(canvas)
 root.dataset.pipeline=gl?'webgl-mesh':'raycast-zbuffer'
 root.dataset.engine=gl?'WebGL':'Canvas'
 // Only the sampling grid is adapted. Projection, occlusion, coordinates,
 // labels, measurement, pointer hit testing and geometry remain unchanged.
 // At rest always draw the full-resolution image of the final pose.
 let grid=-1,late=0,previous=0,overlayPainted=false,playing=false
 function sampling(moving){
  let level=0
  if(moving&&!L.cloud){
   const now=performance.now()
   if(previous&&now-previous>30)late+=now-previous>52?2:1
   previous=now
   level=gl?(late>=5&&width*height*ratio*ratio>900000?2:0):late>=4?2:1
  }else{late=previous=0}
  if(level===grid)return
  grid=level
  if(gl){
   const res=level===2?Math.min(ratio,Math.max(.65,Math.min(1,Math.sqrt(720000/(width*height))))):ratio
   gl.setDrawingBufferSize(width,height,res)
  }else{
   const limit=[1400000,590000,360000][level]
   const res=Math.min([1.45*ratio,Math.min(ratio,1.1),.85][level],Math.sqrt(limit/(width*height)))
   const x=Math.max(1,Math.round(width*res)),y=Math.max(1,Math.round(height*res))
   if(canvas.width!==x)canvas.width=x
   if(canvas.height!==y)canvas.height=y
  }
 }
 function resize(){
  const w=root.clientWidth,h=root.clientHeight,r=Math.min(2,window.devicePixelRatio||1)
  if(!w||!h){width=height=0;return}
  if(grid!==-1&&width===w&&height===h&&ratio===r)return
  width=w;height=h;ratio=r
  overlay.width=width*ratio;overlay.height=height*ratio
  grid=-1;draw()
 }
 const projected=v=>{
  const p=v.clone().applyQuaternion(q),unit=s/(1-p.z/eye)
  return {x:width/2+p.x*unit,y:height/2-p.y*unit,z:p.z,unit,center:p}
 }
 // Atom labels and taps must use the same physical depth order in both
 // renderers. Cell outlines are guides. Only material surfaces block taps.
 function occlusion(){
  const camera=p=>p.clone().applyQuaternion(q)
  const rods=L.B.map(([a,b,r])=>[camera(a),camera(b),r])
  const dots=(L.lp||[]).map(a=>[camera(a.p),a.r])
  return (x,y,z)=>rods.some(([a,b,r])=>rodDepth(x,y,eye,a,b,r)>z+1e-7)||
    dots.some(([c,r])=>shellDepth(x,y,eye,c,r)>z+1e-7)
 }
 function obscured(pp,i,isBlocked){
  const p=pp[i],x=(p.x-width/2)/s,y=(height/2-p.y)/s
  const depth=shellDepth(x,y,eye,p.center,L.a[i].r)
  return pp.some((t,k)=>k!==i&&shellDepth(x,y,eye,t.center,L.a[k].r)>depth+1e-7)||isBlocked(x,y,depth)
 }
 function labelScale(){return clamp(Math.min(width/1140,height/640),1,2)}
 function label(x,y,t,c,bg,sz=Math.round(17*labelScale())){
  oc.font='bold '+sz+'px "Segoe UI",Arial,sans-serif';oc.textAlign='center';oc.textBaseline='middle'
  if(bg){let w=oc.measureText(t).width;oc.fillStyle=bg;oc.beginPath();oc.roundRect(x-w/2-7,y-sz*.7-2,w+14,sz*1.4+4,8);oc.fill()}
  oc.fillStyle=c;oc.fillText(t,x,y)
 }
 function draw(moving=false){
  if(!width||!height)return
  sampling(moving)
  s=scale*Math.min(width,height)*(L.cloud?.54:.447)/extent
  if(d.motion){
    const {fit}=d.motion
    const a=vec(1,0,0).applyQuaternion(q),b=vec(0,1,0).applyQuaternion(q)
    const limitX=fit[0]*Math.abs(a.x)+fit[1]*Math.abs(b.x)+.52
    const limitY=fit[0]*Math.abs(a.y)+fit[1]*Math.abs(b.y)+.52
    s=scale*Math.min(width*.464/Math.max(limitX,fit[0]+.5),height*.46/Math.max(limitY,1.08))
  }
  if(gl){
   const cam=Number.isFinite(eye)?perspective:orthographic
   const l=width/2/s,h=height/2/s
   if(cam===perspective){
    cam.position.z=eye
    cam.fov=2*Math.atan(h/eye)*180/Math.PI
    cam.aspect=width/height
    cam.near=eye*.25;cam.far=eye*2
   }else Object.assign(cam,{left:-l,right:l,top:h,bottom:-h})
   cam.updateProjectionMatrix()
   group.quaternion.copy(q);gl.render(scene,cam)
  }else software(L,q,eye,s*canvas.width/width)
  dirty=false
  const paintLabels=labels||selected.length||emphasis.length
  if(!paintLabels&&!(axis&&L.cloud)){
   if(overlayPainted){oc.clearRect(0,0,width,height);overlayPainted=false}
   return
  }
  overlayPainted=true
  oc.setTransform(ratio,0,0,ratio,0,0);oc.clearRect(0,0,width,height)
  const pp=paintLabels?L.a.map(b=>projected(b.p)):[]
  if(labels||selected.length||emphasis.length){
   let order=pp.map((_,i)=>i).sort((i,j)=>pp[i].z-pp[j].z)
   const isBlocked=occlusion(),callouts=[],size=width<520?15:Math.round(17*labelScale())
   for(let i of order){
    if(!labels&&!selected.includes(i)&&!emphasis.includes(i))continue
    let p=pp[i],a=L.a[i],r=p.unit*a.r
    if(obscured(pp,i,isBlocked))continue
    if(emphasis.includes(i)){
     oc.beginPath();oc.arc(p.x,p.y,r+3,0,2*Math.PI);oc.strokeStyle='#fff';oc.lineWidth=5;oc.stroke()
     oc.strokeStyle='#007866';oc.lineWidth=2.6;oc.stroke()
    }
    if(selected.includes(i)){
     oc.beginPath();oc.arc(p.x,p.y,r+3,0,2*Math.PI);oc.strokeStyle='#087c72';oc.lineWidth=2.5;oc.stroke()
     oc.font='bold '+size+'px "Segoe UI",Arial,sans-serif'
     const text=a.s+'·#'+(i+1)
     callouts.push({i,text,hw:oc.measureText(text).width/2+7,hh:size*.7+2})
    }
    else if(labels){
     const bright=['H','S','F','Cl','Cl⁻','F⁻','B'].includes(a.s)
     label(p.x,p.y,d.motion?['Cl','H(A)','H(B)'][i]:a.s,bright?'#23344b':'white',null,clamp(r*(d.motion?.59:Math.min(.8,2.9/a.s.length)),12,25*labelScale()))
    }
   }
   if(selected.length>1){oc.beginPath();for(let [k,i] of selected.entries()){let {x,y}=pp[i];oc[k?'lineTo':'moveTo'](x,y)}oc.setLineDash([6,5]);oc.lineWidth=2.2;oc.strokeStyle='#07887a';oc.stroke();oc.setLineDash([])}
   if(callouts.length){
    const marks=pickLabels(width,height,pp.map((p,i)=>({...p,r:p.unit*L.a[i].r})),callouts)
    for(const {p,x,y} of marks){
     const start=(p.r+2)/Math.hypot(x-p.x,y-p.y)
     oc.beginPath();oc.moveTo(p.x+(x-p.x)*start,p.y+(y-p.y)*start);oc.lineTo(x,y)
     oc.strokeStyle='#ffffffdf';oc.lineWidth=4;oc.stroke();oc.strokeStyle='#087c72';oc.lineWidth=1.8;oc.stroke()
    }
    for(const {x,y,text} of marks)label(x,y,text,'white','#086e67',size)
   }
  }
  if(axis&&L.cloud)for(let [i,c] of ['#a84127','#146747','#325ba4'].entries()){
   const v=vec().setComponent(i,L.cloud.rmax*.78),p=projected(v),t=projected(v.multiplyScalar(-1))
   oc.beginPath();oc.moveTo(t.x,t.y);oc.lineTo(p.x,p.y);oc.lineWidth=1;oc.strokeStyle=c;oc.stroke();label(p.x,p.y,'xyz'[i],c,'#ffffffd0')
  }
 }
 function orient([goal,k],clock,done){
  stopView()
  viewComplete=done
  glide={from:q.clone(),goal,k,scale,clock}
 }
 function stopView(){
  glide=null
  if(viewComplete){
   const finish=viewComplete
   viewComplete=null
   finish()
  }
 }
 function stopPair(){stopView();partner?.stopView()}
 let last=0;function loop(now){
  if(glide){
   if(scenePaused()||pointers.size||partner?.held())stopView()
   else{
    const t=glide.clock(now),e=t*t*(3-2*t)
    q.slerpQuaternions(glide.from,glide.goal,e).normalize()
    scale=glide.scale+(glide.k-glide.scale)*e
    if(t===1){q.copy(glide.goal);scale=glide.k;glide=null}
    dirty=true
   }
  }
  if(rotating&&!scenePaused()&&!pointers.size&&(!partner||leader&&!partner.held())){
   rotate(new Q().setFromAxisAngle(vec(0,1),Math.min(66,now-(last||now))*.00053))
  }
  last=now
  const moving=rotating||playing||glide!==null||pointers.size>0||partner?.held()
  if(dirty||grid>0&&!moving)draw(moving)
  if(viewComplete&&!glide&&!dirty)stopView()
  if(!moving)previous=late=0
  frame=requestAnimationFrame(loop)
 }
 const pointers=new Map();let moved=false,orig=null
 function distance(){let [a,b]=Array.from(pointers.values());return Math.hypot(a.x-b.x,a.y-b.y)}
 function zoom(k,gesture=false){if(!Number.isFinite(k)||k<=0)return;stopPair();scale=clamp(scale*k,.39,3.25);if(gesture)partner?.zoom(k);dirty=true}
 function bind(){
 touchDrag(canvas);canvas.onpointerdown=e=>{if(e.button>0)return;stopPair();canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});orig={x:e.clientX,y:e.clientY};moved=pointers.size!==1}
 canvas.onpointermove=e=>{
  const old=pointers.get(e.pointerId);if(!old)return
  let prev=pointers.size===2?distance():0
  let x=e.clientX,y=e.clientY;pointers.set(e.pointerId,{x,y})
  if(pointers.size===2){const now=distance();if(prev>6&&now>6)zoom(now/prev,true);return}
  if(pointers.size!==1||(!moved&&Math.hypot(x-orig.x,y-orig.y)<4))return
  moved=true;let dx=x-old.x,dy=y-old.y,mag=Math.hypot(dx,dy)
  if(mag>0){
   const shift=new Q().setFromAxisAngle(vec(dy,dx,0).normalize(),mag*4/Math.max(300,Math.min(width,height)))
   rotate(shift)
  }
  dirty=true
 }
 canvas.onpointerup=e=>{
  if(!moved&&pointers.has(e.pointerId)&&pick){
   const r=canvas.getBoundingClientRect(),px=e.clientX-r.left,py=e.clientY-r.top
   const x=(px-width/2)/s,y=(height/2-py)/s
   const pp=L.a.map(a=>projected(a.p)),isBlocked=occlusion()
   const targets=L.a.map((a,i)=>{
    const p=pp[i],ds=Math.hypot(px-p.x,py-p.y),radius=a.r*p.unit
    const depth=shellDepth(x,y,eye,p.center,a.r),hit=Number.isFinite(depth)
    return {i,ds,depth,hit,near:hit||ds<Math.max(radius+3,17)}
   }).filter(t=>t.near).sort((a,b)=>b.hit-a.hit||(a.hit?b.depth-a.depth:a.ds-b.ds))
   if(targets.length&&!isBlocked(x,y,targets[0].depth)){
    // Expand tiny touch targets only over blank space, never through a
    // different object or towards an atom whose centre is hidden.
    const chosen=targets[0].hit?targets[0]:targets.find(t=>!obscured(pp,t.i,isBlocked))
    if(chosen)pick(chosen.i)
   }
  }
  pointers.delete(e.pointerId);moved=true
 }
 canvas.onpointercancel=canvas.onlostpointercapture=e=>{pointers.delete(e.pointerId);moved=true}
 canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.0014),true)},{passive:false})
 }
 function release(){
  stopPair()
  for(const id of pointers.keys()){if(canvas.hasPointerCapture(id))canvas.releasePointerCapture(id)}
  pointers.clear();orig=null;moved=true
 }
 function lost(e){
  // A presentation can outlive a graphics driver reset. Keep the actual pose,
  // zoom, animation and selection, retire the lost canvas and release captures.
  if(!gl||e.target!==canvas||!canvas.isConnected)return
  e.preventDefault();release()
  dropScene();gl=null;replaceSurface();software=rayRenderer(canvas)
  root.dataset.pipeline='raycast-zbuffer';root.dataset.engine='Canvas'
  grid=-1;bind();resize()
 }
 if(gl)canvas.addEventListener('webglcontextlost',lost,{once:true})
 bind()
 window.addEventListener('blur',release)
 const ro=new ResizeObserver(resize);ro.observe(root);resize();frame=requestAnimationFrame(loop)
 function moveAtoms(row,running=false){
  if(!d.motion)return
  const {offset}=d.motion
  for(let [i,a] of L.a.entries()){
   a.p.set(row[i*2]-offset[0],row[i*2+1]-offset[1],0)
   if(group)group.children[i].position.copy(a.p)
  }
  for(let [i,r] of L.B.entries()){
   const [u,v]=r,sep=u.distanceTo(v)
   // Connectivity guide only. Transient close approaches must never draw
   // H–Cl for a still intact H2, or two full bonds to the exchanging H.
   // These display thresholds do not enter the numerical integration.
   const hh=L.a[1].p.distanceTo(L.a[2].p)
   let f=i===0 ?clamp((1.04-hh)/.22,0,1)
    :clamp((hh-1.04)/.36,0,1)*clamp((1.55-sep)/.18,0,1)
   f=f*f*(3-2*f)
   r[2]=.093*f
   if(group){
    const rod=group.children[i+3]
    rod.visible=f>.005
    rod.position.copy(u).lerp(v,.5);rod.scale.set(r[2],sep,r[2]);rod.quaternion.setFromUnitVectors(vec(0,1),v.clone().sub(u).normalize())
   }
  }
  // Commit positions in the same animation callback as the distances,
  // clock and energy cursor, even if the display is dropping frames.
  playing=running
  draw(running)
 }
 function highlight(ids){
  if(d.motion||d.cloud||d.solid)return
  emphasis=ids||[]
  for(let [i,a] of L.a.entries()){
   const muted=emphasis.length&&!emphasis.includes(i),colour=atoms[a.s][1]
   a.col=muted?'#'+new T.Color(colour).lerp(new T.Color('#d4dee6'),.74).getHexString():colour
   if(gl)group.children[i].material.color.set(a.col)
  }
  dirty=true
 }
 return {moveAtoms,zoom,highlight,projection,orient,stopView,measureViews:(ids)=>measuredViews(L,ids,q),nudge(direction){
  const x=direction==='up'?1:direction==='down'?-1:0
  const y=direction==='left'?-1:direction==='right'?1:0
  if(x||y)rotate(new Q().setFromAxisAngle(vec(x,y,0),Math.PI/12))
 },turn(delta,mirror=false){
  stopView()
  const adapted=delta.clone();if(mirror){adapted.y*=-1;adapted.z*=-1}
  q.premultiply(adapted).normalize();dirty=true
 },held(){return pointers.size>0},link(other,mirror,first){stopView();partner=other;isMirror=mirror;leader=first},reset(){release();q=L.q.clone();scale=1;dirty=true},spin(x){stopView();rotating=x},labels(x){labels=x;dirty=true},axis(x){axis=x;dirty=true},select(x){stopView();selected=x;dirty=true},pose(){return [q.clone(),scale]},restore([rot,z],paint=false){stopView();q=rot.clone();scale=z;dirty=true;if(paint)draw()},destroy(){
 cancelAnimationFrame(frame);ro.disconnect();window.removeEventListener('blur',release);release();canvas.removeEventListener('webglcontextlost',lost);dropScene();gl?.forceContextLoss();canvas.remove();overlay.remove()
 }}
}
