// Exercise the actual camera code with all production triples. The independent
// assertions below use Cartesian operations on arrays and an explicit rotation matrix.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const {buildSync}=require('esbuild')
const root=process.cwd(),out=process.argv[2]||'work/measure-views/results.json'
fs.mkdirSync(path.dirname(out),{recursive:true})
const pkg=path.resolve(path.dirname(out),'measure-views.cjs')
buildSync({stdin:{contents:`export {measuredViews,companionPose,cameraClock} from './src/measureView'
export {layout} from './src/render3d'
export {species} from './tools/modeldata'
export {Vector3,Quaternion} from 'three'`,resolveDir:root},platform:'node',bundle:true,outfile:pkg})
const {species,layout,measuredViews,companionPose,cameraClock,Quaternion:Q,Vector3:V}=require(pkg)
const sub=(v,u)=>v.map((x,k)=>x-u[k]),norm=v=>Math.hypot(...v)
const dot=(a,b)=>a.reduce((s,w,k)=>s+w*b[k],0)
const cross=([x,y,z],[u,v,w])=>[y*w-z*v,z*u-x*w,x*v-y*u]
const angle=(u,v)=>Math.atan2(norm(cross(u,v)),dot(u,v))*180/Math.PI
function rows({x,y,z,w}){
 return [[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],
  [2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],
  [2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]
}
const take=(M,p)=>M.map(r=>dot(r,p))
const reflect=([x,y,z])=>[-x,y,z]
const metrics={},models=[],record=(id,n,bound)=>{
 assert(Number.isFinite(n)&&Math.abs(n)<=bound,id+' '+n+' > '+bound)
 metrics[id]=Math.max(metrics[id]||0,Math.abs(n))
}
function rigid(q){
 const R=rows(q)
 record('determinant',dot(R[0],cross(R[1],R[2]))-1,1e-11)
 for(let i=0;i<3;i++)for(let j=0;j<3;j++)record('orthogonality',dot(R[i],R[j])-(i===j?1:0),2e-12)
 return R
}
let pairs=0
function triple(L,p,q,idx){
 const src=idx.map(k=>p[k]),before=sub(src[0],src[1]),after=sub(src[2],src[1])
 const theta=angle(before,after)
 const {front,side,collinear,count}=measuredViews(L,idx,q)
 const scale=Math.max(norm(before),norm(after))
 const flat=rigid(front),edge=rigid(side)
 const [a,b,c]=src.map(v=>take(flat,v)),[u,v,w]=src.map(v=>take(edge,v))
 // Near-collinear input can have a tiny orthogonal component.
 record('faceDepth',Math.max(Math.abs(a[2]-b[2]),Math.abs(b[2]-c[2]))/scale,collinear?2e-9:2e-11)
 const proj=d=>[d[0],d[1],0]
 record('faceAngleDeg',angle(proj(sub(a,b)),proj(sub(c,b)))-theta,2e-7)
 record('edgeAlignment',norm(proj(sub(u,w)))/scale,2e-11)
 if(collinear)record('endOn',norm(proj(sub(u,v)))/scale,2e-9)
 record('sideStepDeg',angle(flat[2],edge[2])-90,1e-9)
 for(const view of [[a,b,c],[u,v,w]]){
  const aa=sub(view[0],view[1]),cc=sub(view[2],view[1])
  record('angleDeg',angle(aa,cc)-theta,2e-9)
  record('length',norm(aa)/norm(before)-1,1e-10)
  record('length',norm(cc)/norm(after)-1,1e-10)
 }
 // The manual and automatic paths must rotate right- and left-handed
 // models without ever interchanging their handedness.
 for(const mirror of [false,true]){
  const buddy=q.clone()
  if(mirror){buddy.y=-buddy.y;buddy.z=-buddy.z}
  const paired=rigid(companionPose(q,side,buddy,mirror))
  for(const p of [[.75,-.33,.152],[.023,.55,-.97],[-1.2,.07,.99]]){
   const expected=take(edge,p)
   const actual=take(paired,mirror?reflect(p):p)
   record('companion',norm(sub(actual,mirror?reflect(expected):expected)),5e-12)
  }
  pairs++
 }
 return {theta,collinear,count}
}
const total={sites:0,anglePairs:0,extra:0,linear:0,occluded:0,insufficientSites:0}
for(const d of species){
 if(d.cloud)continue
 const opts={perspective:true,style:'ball',links:true,pairs:false,repeat:1}
 const L=layout(d,opts)
 const snap=JSON.stringify(L.a.map(b=>b.p.toArray()))
 const starts=L.a.map(b=>b.p.toArray())
 const p=d.atoms.map(a=>a.slice(1,4)),n=p.length
 const id='lab/'+(d.solid?'solid/':'mol/')+d.id
 assert.equal(p.length,starts.length)
 for(let k=1;k<n;k++)record('centering',norm(sub(sub(starts[k],starts[0]),sub(p[k],p[0]))),3e-11)
 const adj=p.map(()=>new Set())
 for(const [a,b] of d.bonds){adj[a].add(b);adj[b].add(a)}
 const triples=[]
 adj.forEach((s,i)=>{for(const a of s)for(const b of s)if(a<b)triples.push([a,i,b])})
 const m={id,sites:n,anglePairs:triples.length,extra:0,linear:0,occluded:0}
 if(n<3)total.insufficientSites++
 else{
  const set=new Set(triples.map(String))
  for(const idx of [[0,Math.floor(n/2),n-1],[n-1,0,1]]){
   if(!set.has(String(idx))){triples.push(idx);m.extra++}
  }
 }
 for(const [i,idx] of triples.entries()){
  const varied=i%3?L.q.clone():new Q(.213,.579,-.305,-.261).normalize()
  try{
   const r=triple(L,p,varied,idx)
   if(!i)m.first={sites:idx.map(n=>n+1),angleDeg:r.theta,visible:r.count}
   if(r.collinear)m.linear++
   if(r.count!==3)m.occluded++
  }catch(e){console.error(id,idx);throw e}
 }
 assert.equal(JSON.stringify(L.a.map(b=>b.p.toArray())),snap)
 for(const key of ['sites','anglePairs','extra','linear','occluded'])total[key]+=m[key]
 models.push(m)
}
assert.equal(models.length,438)
const bad=[]
function reject(name,p,idx){
 const L={a:p.map(x=>({p:new V(...x),r:.01})),B:[]}
 assert.equal(measuredViews(L,idx,new Q()),null,name)
 bad.push(name)
}
const points=[[0,0,1],[0,0,0],[1,0,0]]
reject('two',points,[0,1]);reject('absent',points,[1,2,4]);reject('repeat',points,[1,1,2])
for(const h of [[0,0,1],[0,0,0],[NaN,0,0],[Infinity,4,0]]){
 reject(String(h[0])+'/'+h[2],[points[0],points[1],h],[0,1,2])
}
// Both members of a pair get an identical fraction at a given frame even
// when the first draw consumes a large part of the transition.
let now=2000
const clock=cameraClock(550,()=>now),timeline=[]
for(const [stamp,at,value] of [[1933,2137.5,.25],[1933,2330,.25],[2300,2412.5,.75],[2300,2650,.75],[2333,2900,1],[2490,3100,1]]){
 now=at
 const sampled=clock(stamp)
 assert.equal(sampled,value)
 timeline.push({stamp,at,sampled})
}
assert.equal(cameraClock(0,()=>now)(0),1)
const result={timeline,totals:{...total,models:models.length,companionPairs:pairs},maxAbs:metrics,refused:bad,models}
fs.writeFileSync(out,JSON.stringify(result,null,1)+'\n')
console.log(JSON.stringify({totals:result.totals,maxAbs:metrics,refused:bad.length}))
