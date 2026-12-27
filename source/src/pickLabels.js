// Place up to three measurement callouts in the same CSS pixel space as
// the canvas. Never move atoms, their centre marks, or the measuring lines.
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x))
const gap=(x,y,b)=>Math.hypot(Math.max(0,Math.abs(b.x-x)-b.hw),Math.max(0,Math.abs(b.y-y)-b.hh))
function cuts(p,q,box){
 let l=0,h=1
 for(const [k,size] of [['x',box.hw+2],['y',box.hh+2]]){
  const d=q[k]-p[k],v=box[k]-p[k]
  if(Math.abs(d)<1e-6){if(Math.abs(v)>size)return false;continue}
  const a=(v-size)/d,b=(v+size)/d
  l=Math.max(l,Math.min(a,b));h=Math.min(h,Math.max(a,b))
  if(h<=l)return false
 }
 return true
}
export function pickLabels(w,h,atoms,annotations){
 const placed=[]
 for(const {i,text,hw,hh} of annotations){
  const p=atoms[i]
  if(p.x<0||p.x>w||p.y<0||p.y>h||w<2*hw+6||h<2*hh+6)continue
  let best=null
  const dir=Math.atan2(p.y-h*.5,p.x-w*.5)
  for(let more=0;more<Math.max(w,h);more+=18){
   for(let n=0;n<24;n++){
    const a=dir+(n%2?-1:1)*Math.ceil(n/2)*Math.PI/12
    const u=Math.cos(a),v=Math.sin(a)
    const d=p.r+7+Math.abs(u)*hw+Math.abs(v)*hh+more
    const x=clamp(p.x+u*d,hw+3,w-hw-3),y=clamp(p.y+v*d,hh+3,h-hh-3)
    const box={i,text,x,y,hw,hh,p}
    if(placed.some(b=>Math.abs(b.x-x)<b.hw+hw+6&&Math.abs(b.y-y)<b.hh+hh+6))continue
    let cost=Math.hypot(x-p.x,y-p.y)+n*.42
    if(best&&cost>=best.cost)continue
    for(const b of placed)if(cuts(p,box,b)||cuts(b.p,b,box))cost+=800
    for(const atom of atoms){
     const near=gap(atom.x,atom.y,box)
     if(near<atom.r+4)cost+=(near<atom.r?400:4)+atom.r+4-near
     if(best&&cost>=best.cost)break
    }
    if(!best||cost<best.cost)best={...box,cost}
   }
   if(best&&best.cost<more+p.r+hh+22)break
  }
  // With very little room the complete list still appears below the model.
  if(best&&best.cost<400)placed.push(best)
 }
 return placed
}
