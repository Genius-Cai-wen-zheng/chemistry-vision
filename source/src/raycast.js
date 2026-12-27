// Exact 3D primitives for devices without WebGL 2 and for the library's
// small viewports. No sprites, painter's sort, saved views or angle atlas.
// In camera space z increases towards the eye. A ray through (x,y,0) is
// (x,y,0) + z * (-x/D,-y/D,1). D = Infinity gives an orthographic camera.
import {Color,Vector3} from 'three'
const rgb=new Map()
function linear(hex){
 if(!rgb.has(hex))rgb.set(hex,new Color(hex))
 return rgb.get(hex)
}
const srgb=Uint8ClampedArray.from({length:4097},(_,i)=>{
 const n=i/4096
 return 255*(n<=.0031308?12.92*n:1.055*n**(1/2.4)-.055)
})
const byte=x=>srgb[Math.max(0,Math.min(4096,(x*4096+.5)|0))]
function shade(p,i,c,x,y,z,rx,ry,inv,ao){
 // A broad key, a reflected rim and a smaller specular highlight. Compute
 // illumination from actual surface normals, in linear light.
 const key=Math.max(0,-.424*x+.764*y+.485*z)
 const rim=Math.max(0,.762*x+.2*y-.615*z)
 const fill=Math.max(0,-.609*x+.144*y-.78*z)
 const diff=(.31+.073*y+.72*key+.26*fill+.26*rim)*ao
 const vx=rx*inv,vy=ry*inv,vz=inv
 const ndv=Math.max(0,x*vx+y*vy+z*vz)
 const lx=2*ndv*x-vx,ly=2*ndv*y-vy,lz=2*ndv*z-vz
 let spec=Math.max(0,-.424*lx+.764*ly+.485*lz)
 spec*=spec;spec*=spec;spec*=spec
 let shine=Math.max(0,.762*lx+.2*ly-.615*lz)
 shine*=shine;shine*=shine;shine*=shine
 let sky=Math.max(0,-.609*lx+.144*ly-.78*lz)
 sky*=sky;sky*=sky;sky*=sky
 const edge=1-ndv
 const light=(spec*.14+spec*spec*spec*spec*.59+shine*shine*.38+sky*sky*.24+edge*edge*edge*.09)*ao
 p[i]=byte(c.r*diff*.98+light*.90)
 p[i+1]=byte(c.g*diff+light)
 p[i+2]=byte(c.b*diff*1.048+light*1.13)
 p[i+3]=255
}
// Depth of the front shell of a sphere. Same ray equation for touch picking.
export function shellDepth(x,y,eye,c,r){
 const rx=-x/eye,ry=-y/eye,k=1-c.z/eye
 const dx=x*k-c.x,dy=y*k-c.y
 const a=1+rx*rx+ry*ry,b=dx*rx+dy*ry
 const det=b*b-a*(dx*dx+dy*dy-r*r)
 return det<0?-Infinity:c.z+(Math.sqrt(det)-b)/a
}
export function renderer(canvas){
 const ctx=canvas.getContext('2d',{alpha:true})
 let img,zbuf
 function render(L,q,eye,px,mini=false){
  const w=canvas.width,h=canvas.height
  if(!w||!h)return
  if(!img||w!==img.width||h!==img.height){
   img=ctx.createImageData(w,h)
   zbuf=new Float32Array(w*h)
  }else img.data.fill(0)
  zbuf.fill(-Infinity)
  const pixels=img.data,iz=1/eye,k=1/px
  if(L.cloud){
   // H orbitals are transparent 3D samples of |psi|², not particles with
   // a surface. Accumulate all samples along the line of sight.
   const v=new Vector3(),step=mini?5:1
   for(let j=0;j<L.cloud.points.length;j+=step){
    const [x,y,z,sign]=L.cloud.points[j]
    v.set(x,y,z).applyQuaternion(q)
    const scale=px/(1-v.z*iz)
    const u=Math.round(w*.5+v.x*scale),t=Math.round(h*.5-v.y*scale)
    if(u<0||u>=w-1||t<0||t>=h-1)continue
    for(let a=t;a<=t+1;++a)for(let b=u;b<=u+1;++b){
     const i=4*(a*w+b),old=pixels[i+3]*.76,f=61.2/(61.2+old)
     pixels[i]=pixels[i]*(1-f)+(sign?7:232)*f;pixels[i+1]=pixels[i+1]*(1-f)+(sign?137:111)*f
     pixels[i+2]=pixels[i+2]*(1-f)+(sign?129:56)*f;pixels[i+3]=old+61.2
    }
   }
   ctx.putImageData(img,0,0);return
  }
  // The projections of two endpoint bounding boxes enclose a finite
  // cylinder. Bounds only cull empty space. Every pixel inside is ray-tested.
  let u0,u1,v0,v1
  function grow(p,r){
   const high=px/(1-(p.z+r)*iz),low=px/(1-(p.z-r)*iz)
   u0=Math.min(u0,(p.x-r)*low,(p.x-r)*high)
   u1=Math.max(u1,(p.x+r)*low,(p.x+r)*high)
   v0=Math.min(v0,(-p.y-r)*low,(-p.y-r)*high)
   v1=Math.max(v1,(-p.y+r)*low,(-p.y+r)*high)
  }
  function bounds(a,r,b){
   u0=v0=Infinity;u1=v1=-Infinity
   grow(a,r);if(b)grow(b,r)
   u0=Math.max(0,Math.floor(w*.5+u0));u1=Math.min(w,Math.ceil(w*.5+u1))
   v0=Math.max(0,Math.floor(h*.5+v0));v1=Math.min(h,Math.ceil(h*.5+v1))
  }
  const balls=[...L.a,...L.lp].map(a=>({r:a.r,p:a.p.clone().applyQuaternion(q),col:linear(a.col)}))
  for(const ball of balls){
   const {p,r,col}=ball,r2=r*r,f=1-p.z*iz,ir=1/r
   const neighbors=mini||balls.length>120?[]:balls.filter(b=>b!==ball&&b.p.distanceTo(p)<1.88*r+1.6*b.r)
   bounds(p,r)
   for(let v=v0;v<v1;v++){
    const y=(h*.5-v-.5)*k,ry=-y*iz,dy=y*f-p.y
    for(let u=u0,j=v*w+u;u<u1;u++,j++){
     const x=(u+.5-w*.5)*k,rx=-x*iz,dx=x*f-p.x
     const a=1+rx*rx+ry*ry,b=dx*rx+dy*ry
     const det=b*b-a*(dx*dx+dy*dy-r2)
     if(det<0)continue
     const t=(Math.sqrt(det)-b)/a,z=p.z+t
     if(z<=zbuf[j])continue
     zbuf[j]=z
     const nx=(dx+rx*t)*ir,ny=(dy+ry*t)*ir,nz=t*ir
     let ao=1
     for(let i=0;i<neighbors.length;i++){
      const other=neighbors[i],ax=other.p.x-p.x-r*nx,ay=other.p.y-p.y-r*ny,az=other.p.z-z
      const dot=nx*ax+ny*ay+nz*az
      if(dot<=0)continue
      const d2=ax*ax+ay*ay+az*az
      ao*=1-Math.min(.72,1.15*other.r*other.r*dot/(d2*Math.sqrt(d2)))
     }
     shade(pixels,4*j,col,nx,ny,nz,rx,ry,1/Math.sqrt(a),ao)
    }
   }
  }
  const a=new Vector3(),b=new Vector3(),axis=new Vector3()
  function cylinder(start,end,r,hex){
   if(r<1e-7)return
   a.copy(start).applyQuaternion(q);b.copy(end).applyQuaternion(q)
   axis.subVectors(b,a)
   const len=axis.length()
   if(len<1e-8)return
   axis.multiplyScalar(1/len)
   const {x:sx,y:sy,z:sz}=axis
   const r2=r*r,ir=1/r,col=linear(hex),f=1-a.z*iz
   bounds(a,r,b)
   for(let v=v0;v<v1;v++){
    const y=(h*.5-v-.5)*k,ry=-y*iz,dy=y*f-a.y
    for(let u=u0,j=v*w+u;u<u1;u++,j++){
     const x=(u+.5-w*.5)*k,rx=-x*iz,dx=x*f-a.x
     const v2=1+rx*rx+ry*ry
     const h0=dx*sx+dy*sy,h1=rx*sx+ry*sy+sz
     // Squared distance to the axis is a quadratic in ray depth.
     const A=v2-h1*h1,B=dx*rx+dy*ry-h0*h1,C=dx*dx+dy*dy-h0*h0-r2
     const det=B*B-A*C
     if(det<0&&A>1e-12)continue
     let t=A>1e-12?(Math.sqrt(det)-B)/A:Infinity
     const along=h0+t*h1
     let nx,ny,nz
     if(along<0||along>len){
      if(Math.abs(h1)<1e-12)continue
      const sign=h1>0?1:-1,cap=h1>0?len:0
      t=(cap-h0)/h1
      const cx=dx+t*rx-cap*sx,cy=dy+t*ry-cap*sy,cz=t-cap*sz
      if(cx*cx+cy*cy+cz*cz>r2)continue
      nx=sign*sx;ny=sign*sy;nz=sign*sz
     }else{
      nx=(dx+t*rx-along*sx)*ir;ny=(dy+t*ry-along*sy)*ir;nz=(t-along*sz)*ir
     }
     const z=a.z+t
     if(z<=zbuf[j])continue
     zbuf[j]=z
     shade(pixels,4*j,col,nx,ny,nz,rx,ry,1/Math.sqrt(v2),1)
    }
   }
  }
  for(const [p1,p2,r,col]of L.B)cylinder(p1,p2,r,col)
  for(const [p1,p2]of L.lines)cylinder(p1,p2,Math.max(.0025,.56/px),'#557190')
  ctx.putImageData(img,0,0)
 }
 return render
}

// The same camera ray used for picking spheres can also meet a bond first.
// Intersect its interval inside an infinite tube with the slab between the
// two end planes. Handles end-on, edge-on and both kinds of projection.
export function rodDepth(x,y,eye,a,b,r){
 if(!(r>0))return -Infinity
 let sx=b.x-a.x,sy=b.y-a.y,sz=b.z-a.z
 const len=Math.sqrt(sx*sx+sy*sy+sz*sz)
 if(len<1e-8)return -Infinity
 sx/=len;sy/=len;sz/=len
 const rx=-x/eye,ry=-y/eye,dx=x*(1-a.z/eye)-a.x,dy=y*(1-a.z/eye)-a.y
 const h0=dx*sx+dy*sy,h1=rx*sx+ry*sy+sz
 const A=1+rx*rx+ry*ry-h1*h1,B=dx*rx+dy*ry-h0*h1,C=dx*dx+dy*dy-h0*h0-r*r
 let lo=-Infinity,hi=Infinity
 if(A>1e-12){
  const delta=B*B-A*C
  if(delta<0)return -Infinity
  const root=Math.sqrt(delta)
  lo=(-B-root)/A;hi=(-B+root)/A
 }else if(C>0)return -Infinity
 if(Math.abs(h1)<1e-12){
  if(h0<0||h0>len)return -Infinity
 }else{
  const start=-h0/h1,end=(len-h0)/h1
  lo=Math.max(lo,Math.min(start,end));hi=Math.min(hi,Math.max(start,end))
 }
 return lo<=hi?a.z+hi:-Infinity
}
