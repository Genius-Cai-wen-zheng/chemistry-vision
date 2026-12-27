import * as T from 'three'
import {touchDrag,clamp} from './core'
import {sampleCloud} from './solid'
const V=T.Vector3,Q=T.Quaternion,vec=(x=0,y=0,z=0)=>new V(x,y,z)
export const atoms={
 H:['氢','#f1f6fc',.294,1.2],C:['碳','#3a4658',.467,1.7],O:['氧','#f14343',.426,1.52],N:['氮','#3977ec',.446,1.55],B:['硼','#ef9f82',.443,1.92],F:['氟','#47d3a2',.393,1.47],Cl:['氯','#51b960',.52,1.75],P:['磷','#fa9029',.54,1.8],S:['硫','#ffc72b',.54,1.8],Br:['溴','#a53c27',.572,1.85],I:['碘','#8142b8',.645,1.98],
 Si:['硅','#d99d62',0.554,2.1],Ge:['锗','#528787',0.575,2.11],Sn:['锡','#657a91',0.63,2.17],Se:['硒','#e79805',0.568,1.9],Te:['碲','#c07013',0.613,2.06],As:['砷','#ad68d5',0.575,1.85],Sb:['锑','#914ead',0.618,2.06],Hg:['汞','#9395b4',0.638,1.55],
 'Cl⁻':['氯离子','#51bf78'],'Cs⁺':['铯离子','#9a78e4'],'Na⁺':['钠离子','#7967dc'],'Ca²⁺':['钙离子','#3285df'],'F⁻':['氟离子','#3bcead'],Cu:['铜','#d78144'],Fe:['铁','#71819b']
}
export const dist=(a,b)=>new V(...a.slice(1)).distanceTo(new V(...b.slice(1)))
export const angle=(a,b,c)=>{const B=new V(...b.slice(1));return new V(...a.slice(1)).sub(B).angleTo(new V(...c.slice(1)).sub(B))*180/Math.PI}
function pose(d){
 if(d.pose)return new Q(...d.pose).normalize()
 const preset={CH3CH2OH:[.32,2.95,-.14],NH3:[-1.12,.29,0],CH4:[-.31,.6,-.23],H2O:[0,Math.PI/2,Math.PI/2],H2S:[0,Math.PI/2,Math.PI/2],HCHO:[0,Math.PI/2,.16],CO2:[0,1.57,.1],C6H6:[.63,-.18,.05],C2H2:[0,1.4,.09],C2H4:[.14,1.27,-.14],C2H6:[.49,1.07,.24],BF3:[.2,-.06,0],CH3COOH:[.7,.36,.2],graphite:[-1.12,.15,.17],SF6:[.45,.68,.25]}
 return new Q().setFromEuler(new T.Euler(...(preset[d.id]||(d.cloud?[.98,-.38,-.28]:d.solid?[.43,-.52,.08]:d.atoms.length===2?[0,1.35,-.06]:[.42,-.42,.1])),'ZXY'))
}
export function layout(d,o){
 const q=pose(d)
 if(o.pairs&&d.id==='H2O')q.premultiply(new Q().setFromAxisAngle(vec(0,1,0),.75))
 if(d.cloud)return {a:[],B:[],lines:[],q,cloud:sampleCloud(d.id,o.cut),fit:[1,1]}
 let points=(d.full||d.atoms).map(t=>new V(...t.slice(1)))
 const center=new T.Box3().setFromPoints(points).getCenter(vec())
 if(d.solid&&d.id!=='graphite')center.setScalar(d.repeat/2)
 const a=d.atoms.map(([s,...xyz],i)=>({p:new V(...xyz).sub(center),s,col:atoms[s][1],r:d.solid?d.radii[i]:o.style==='space'?atoms[s][3]:o.style==='stick'?.136:atoms[s][2]}))
 if(d.motion)for(const v of a)v.r=v.s==='H'?.26:.49
 const B=[],multiple=[],lines=(d.lines||[]).map(b=>b.map(t=>new V(...t).sub(center)))
 if(o.style!=='space'||d.solid)for(let [i,j,n] of d.bonds){
  let u=a[i].p,v=a[j].p,w=v.clone().sub(u).normalize()
  if(d.bondStyle==='links'||d.bondStyle==='nitro'&&[a[i].s,a[j].s].sort().join('')==='NO')n=1
  const rad=d.solid?d.near*(d.id==='graphite'||d.id==='C'?.082:.034):n===2?.066:n===3?.055:o.style==='stick'?.13:.104
  // Bond multiplicity is a glyph. Offset its strokes perpendicular to the
  // projected bond. Atom centers, distances and angles stay in model space.
  for(let k of n===2?[-.5,.5]:n===3?[-1,0,1]:[0]){
   let s=u.clone(),t=v.clone()
   let m=s.clone().lerp(t,.5)
   const mono=d.solid||o.style!=='stick'
   if(k)multiple.push({s,t,m,u,v,w,index:B.length,mono,spacing:rad*2.68*k})
   if(mono)B.push([s,t,rad,d.solid?'#97a9b8':'#abb9c9'])
   else B.push([s,m,rad,a[i].col],[m,t,rad,a[j].col])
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
 const envelope=d.solid?points.map(p=>({p:p.clone().sub(center),r:d.id==='graphite'?.4:.14})):[...a,...lp]
 let maxr=Math.max(...envelope.map(b=>b.p.length()+b.r))
 const fit=['x','y'].map(axis=>Math.max(...envelope.map(b=>Math.abs(b.p.clone().applyQuaternion(q)[axis])+b.r),maxr*.57))
 function separate(rotation,group){
  if(!multiple.length)return
  const front=vec(0,0,1).applyQuaternion(rotation.clone().invert()),off=vec()
  for(const {s,t,m,u,v,w,index,mono,spacing} of multiple){
   off.crossVectors(w,front)
   if(off.lengthSq()<1e-12)off.crossVectors(w,Math.abs(w.x)<.9?vec(1):vec(0,1))
   off.normalize().multiplyScalar(spacing)
   s.copy(u).add(off);t.copy(v).add(off);m.copy(s).lerp(t,.5)
   if(group)for(let i=index;i<=index+(mono?0:1);i++){
    const [from,to]=B[i]
    group.children[a.length+lp.length+i].position.copy(from).lerp(to,.5)
   }
  }
 }
 separate(q)
 return {a,B,lines,lp,q,fit,maxr,envelope,separate}
}
export function buildGL(scene,L,d,o){
 const group=new T.Group();scene.add(group)
 let sphere=new T.SphereGeometry(1,d.solid?30:64,d.solid?22:44)
 const rod=new T.CylinderGeometry(1,1,1,24),mats=new Map()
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
function draw2d(ctx,L,q,s,cx,cy,thumb=false){
 const point=v=>{let p=v.clone().applyQuaternion(q);return [cx+p.x*s,cy-p.y*s,p.z*s]}
 if(L.cloud){
  ctx.globalAlpha=.21
  const step=thumb?6:1
  for(let k=0;k<L.cloud.points.length;k+=step){let [x,y,z,sign]=L.cloud.points[k],p=point(vec(x,y,z));ctx.fillStyle=sign?'#06857d':'#ea6923';ctx.fillRect(p[0],p[1],thumb?1.2:2,thumb?1.2:2)}
  ctx.globalAlpha=1;return
 }
 const items=[]
 for(let a of [...L.a,...L.lp]){
  const [x,y,z]=point(a.p),r=a.r*s
  items.push([z,()=>{
   const g=ctx.createRadialGradient(x-r*.32,y-r*.45,0,x,y,r)
   let co=new T.Color(a.col),color=t=>'#'+co.clone().multiplyScalar(t).getHexString()
   g.addColorStop(0,a.s==='H'?'#fff':'#'+co.clone().lerp(new T.Color('#ffffff'),.52).getHexString())
   g.addColorStop(.25,color(1.14));g.addColorStop(.61,color(.84));g.addColorStop(.91,color(.44));g.addColorStop(1,color(.63))
   ctx.fillStyle=g;ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fill()
  }])
 }
 for(let [u,v,r,col] of [...L.B,...L.lines.map(l=>[...l,.003,'#92aaba'])]){
  if(r<.00045)continue;let [x,y,z]=point(u),[a,b,c]=point(v)
  let len=Math.hypot(x-a,y-b)||.001
  const n=Math.max(1,Math.min(55,Math.ceil(Math.abs(z-c)/Math.max(2,s*r))))
  for(let k=0;k<n;k++)items.push([z+(c-z)*(k+.5)/n-r*s*.8,()=>{
    ctx.beginPath();ctx.lineWidth=Math.max(.6,2*r*s);ctx.lineCap='round';ctx.moveTo(x+(a-x)*k/n,y+(b-y)*k/n);ctx.lineTo(x+(a-x)*(k+1)/n,y+(b-y)*(k+1)/n)
    const dx=(y-b)*r*s/len,dy=(a-x)*r*s/len
    let grad=ctx.createLinearGradient(x-dx,y-dy,x+dx,y+dy)
    grad.addColorStop(0,'#'+new T.Color(col).multiplyScalar(.48).getHexString());grad.addColorStop(.3,col);grad.addColorStop(.67,'#'+new T.Color(col).multiplyScalar(1.4).getHexString());grad.addColorStop(1,col)
    ctx.strokeStyle=grad;ctx.stroke()
  }])
 }
 items.sort((a,b)=>a[0]-b[0]);for(let [,draw] of items)draw()
}
const thumbs=new Map()
export function thumbnail(d){
 if(thumbs.has(d.id))return thumbs.get(d.id)
 const el=document.createElement('canvas');el.width=144;el.height=112
 const L=layout(d,{style:'ball'}),s=d.cloud?54/L.cloud.rmax:Math.min(65/L.fit[0],50/L.fit[1])
 draw2d(el.getContext('2d'),L,L.q,s,72,56,true)
 const url=el.toDataURL();thumbs.set(d.id,url);return url
}
export function linkPair(views,enabled=true,mirror=false){
 if(views.length!==2)return
 views.forEach((v,i)=>v.link(enabled?views[1-i]:null,mirror,i===0))
}
export function viewer(root,d,o,pick){
 let emphasis=[],partner=null,isMirror=false,leader=true
 function rotate(delta){
  q.premultiply(delta).normalize()
  partner?.turn(delta,isMirror)
  dirty=true
 }
 let L=layout(d,o),q=L.q.clone(),scale=1,width=0,height=0,s=1,rotating=!!o.spin,dirty=true,selected=[],gl=null,group,ctx,frame,labels=!!o.labels,axis=!!o.axis
 const canvas=document.createElement('canvas'),overlay=document.createElement('canvas')
 root.prepend(canvas,overlay);overlay.className='overlay';canvas.style.touchAction='none'
 let scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.01,500)
 cam.position.z=110
 const ratio=Math.min(2,window.devicePixelRatio||1),oc=overlay.getContext('2d')
 try{let context=canvas.getContext('webgl2',{alpha:true,antialias:true,preserveDrawingBuffer:true})
  if(context){gl=new T.WebGLRenderer({canvas,context,antialias:true,alpha:true,preserveDrawingBuffer:true});gl.setPixelRatio(ratio);group=buildGL(scene,L,d,o)}
 }catch(e){if(gl)throw e;console.warn(e)}
 if(!gl)ctx=canvas.getContext('2d')
 root.dataset.engine=gl?'WebGL':'Canvas'
 function resize(){
  width=root.clientWidth;height=root.clientHeight
  if(!width||!height)return
  overlay.width=width*ratio;overlay.height=height*ratio
  if(gl)gl.setSize(width,height,false)
  else {canvas.width=width*ratio;canvas.height=height*ratio}
  dirty=true;draw()
 }
 const projected=v=>{let p=v.clone().applyQuaternion(q);return {x:width/2+p.x*s,y:height/2-p.y*s,z:p.z*s}}
 function label(x,y,t,c,bg,sz=17){
  oc.font='bold '+sz+'px "Segoe UI",Arial,sans-serif';oc.textAlign='center';oc.textBaseline='middle'
  if(bg){let w=oc.measureText(t).width;oc.fillStyle=bg;oc.beginPath();oc.roundRect(x-w/2-7,y-sz*.7-2,w+14,sz*1.4+4,8);oc.fill()}
  oc.fillStyle=c;oc.fillText(t,x,y)
 }
 function draw(){
  if(!width||!height)return
  s=scale*(L.cloud?Math.min(width,height)*.54/L.cloud.rmax:Math.min(width*.41/L.fit[0],height*(d.solid?.43:.415)/L.fit[1]))
  if(d.motion){
    const {fit}=d.motion
    const a=vec(1,0,0).applyQuaternion(q),b=vec(0,1,0).applyQuaternion(q)
    const limitX=fit[0]*Math.abs(a.x)+fit[1]*Math.abs(b.x)+.52
    const limitY=fit[0]*Math.abs(a.y)+fit[1]*Math.abs(b.y)+.52
    s=scale*Math.min(width*.464/Math.max(limitX,fit[0]+.5),height*.46/Math.max(limitY,1.08))
  }else if(!L.cloud){
   const envelope=L.envelope
   for(const {p,r} of envelope){
    let v=p.clone().applyQuaternion(q)
    s=Math.min(s,scale*.46*width/(Math.abs(v.x)+r),scale*.455*height/(Math.abs(v.y)+r))
   }
  }
  L.separate?.(q,group)
  if(gl){
   let l=width/2/s,h=height/2/s;Object.assign(cam,{left:-l,right:l,top:h,bottom:-h});cam.updateProjectionMatrix()
   group.quaternion.copy(q);gl.render(scene,cam)
  }else{
   ctx.setTransform(ratio,0,0,ratio,0,0);ctx.clearRect(0,0,width,height);draw2d(ctx,L,q,s,width/2,height/2)
  }
  oc.setTransform(ratio,0,0,ratio,0,0);oc.clearRect(0,0,width,height)
  const pp=L.a.map(b=>projected(b.p))
  if(labels||selected.length||emphasis.length){
   let order=pp.map((_,i)=>i).sort((i,j)=>pp[i].z-pp[j].z)
   for(let i of order){
    let p=pp[i],a=L.a[i],r=s*a.r
    if(emphasis.includes(i)&&!pp.some((t,k)=>t.z>p.z&&Math.hypot(t.x-p.x,t.y-p.y)<s*L.a[k].r*.77)){
     oc.beginPath();oc.arc(p.x,p.y,r+3,0,2*Math.PI);oc.strokeStyle='#fff';oc.lineWidth=5;oc.stroke()
     oc.strokeStyle='#007866';oc.lineWidth=2.6;oc.stroke()
    }
    if(selected.includes(i)){oc.beginPath();oc.arc(p.x,p.y,r+4,0,2*Math.PI);oc.strokeStyle='#087c72';oc.lineWidth=3;oc.stroke();label(p.x,p.y,a.s+'·#'+(i+1),'white','#086e67',17)}
    else if(labels&&!pp.some((t,k)=>t.z>p.z&&Math.hypot(t.x-p.x,t.y-p.y)<s*L.a[k].r+7)){
     const bright=['H','S','F','Cl','Cl⁻','F⁻','B'].includes(a.s)
     label(p.x,p.y,d.motion?['Cl','H(A)','H(B)'][i]:a.s,bright?'#23344b':'white',null,clamp(r*(d.motion?.59:.8),12,25))
    }
   }
  }
  if(selected.length>1){oc.beginPath();for(let [k,i] of selected.entries()){let {x,y}=pp[i];oc[k?'lineTo':'moveTo'](x,y)}oc.setLineDash([6,5]);oc.lineWidth=2.2;oc.strokeStyle='#07887a';oc.stroke();oc.setLineDash([])}
  if(axis&&L.cloud)for(let [i,c] of ['#a84127','#146747','#325ba4'].entries()){
   const v=vec().setComponent(i,L.cloud.rmax*.78),p=projected(v),t=projected(v.multiplyScalar(-1))
   oc.beginPath();oc.moveTo(t.x,t.y);oc.lineTo(p.x,p.y);oc.lineWidth=1;oc.strokeStyle=c;oc.stroke();label(p.x,p.y,'xyz'[i],c,'#ffffffd0')
  }
  dirty=false
 }
 let last=0;function loop(now){
  if(rotating&&!pointers.size&&(!partner||leader&&!partner.held())){
   rotate(new Q().setFromAxisAngle(vec(0,1),Math.min(66,now-(last||now))*.00053))
  }
  last=now;if(dirty)draw();frame=requestAnimationFrame(loop)
 }
 const pointers=new Map();let moved=false,orig=null
 function distance(){let [a,b]=Array.from(pointers.values());return Math.hypot(a.x-b.x,a.y-b.y)}
 function zoom(k,gesture=false){if(!Number.isFinite(k)||k<=0)return;scale=clamp(scale*k,.39,3.25);if(gesture)partner?.zoom(k);dirty=true}
 touchDrag(canvas);canvas.onpointerdown=e=>{if(e.button>0)return;canvas.setPointerCapture(e.pointerId);pointers.set(e.pointerId,{x:e.clientX,y:e.clientY});orig={x:e.clientX,y:e.clientY};moved=pointers.size!==1}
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
   const r=canvas.getBoundingClientRect();let targets=L.a.map((a,i)=>{let p=projected(a.p),ds=Math.hypot(e.clientX-r.left-p.x,e.clientY-r.top-p.y),radius=a.r*s;return {i,ds,depth:p.z+Math.sqrt(Math.max(0,radius*radius-ds*ds)),hit:ds<=radius,near:ds<Math.max(radius+3,17)}}).filter(t=>t.near).sort((a,b)=>b.hit-a.hit||b.depth-a.depth)
   if(targets.length)pick(targets[0].i)
  }
  pointers.delete(e.pointerId);moved=true
 }
 canvas.onpointercancel=canvas.onlostpointercapture=e=>{pointers.delete(e.pointerId);moved=true}
 function release(){
  for(const id of pointers.keys()){if(canvas.hasPointerCapture(id))canvas.releasePointerCapture(id)}
  pointers.clear();orig=null;moved=true
 }
 window.addEventListener('blur',release)
 canvas.addEventListener('wheel',e=>{e.preventDefault();zoom(Math.exp(-e.deltaY*.0014),true)},{passive:false})
 const ro=new ResizeObserver(resize);ro.observe(root);resize();frame=requestAnimationFrame(loop)
 function moveAtoms(row){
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
  dirty=true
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
 return {moveAtoms,zoom,highlight,nudge(direction){
  const x=direction==='up'?1:direction==='down'?-1:0
  const y=direction==='left'?-1:direction==='right'?1:0
  if(x||y)rotate(new Q().setFromAxisAngle(vec(x,y,0),Math.PI/12))
 },turn(delta,mirror=false){
  const adapted=delta.clone();if(mirror){adapted.y*=-1;adapted.z*=-1}
  q.premultiply(adapted).normalize();dirty=true
 },held(){return pointers.size>0},link(other,mirror,first){partner=other;isMirror=mirror;leader=first},reset(){release();q=L.q.clone();scale=1;dirty=true},spin(x){rotating=x},labels(x){labels=x;dirty=true},axis(x){axis=x;dirty=true},select(x){selected=x;dirty=true},pose(){return [q.clone(),scale]},restore([rot,z]){q=rot.clone();scale=z;dirty=true},destroy(){
 cancelAnimationFrame(frame);ro.disconnect();window.removeEventListener('blur',release);release();scene.traverse(m=>{m.geometry?.dispose();m.material?.dispose()});gl?.dispose();gl?.forceContextLoss();canvas.remove();overlay.remove()
 }}
}
