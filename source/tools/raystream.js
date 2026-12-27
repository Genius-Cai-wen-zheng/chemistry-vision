// Feed the offline video exporter from the same Three.js molecular scene.
// World coordinates and the full initial quaternion are applied once. The
// offline renderer then rotates the entire scene about the world's Y axis.
import molecules from '../src/models.json'
import {crystals,solidModel} from '../src/solid'
import {layout,lens} from '../src/render3d'
import {Color} from 'three'
const scenes={}
for(const d of [...molecules,...crystals.map(d=>solidModel(d))]){
 const L=layout(d,{style:'ball'})
 const {eye,extent}=lens(L,true)
 const xyz=p=>p.clone().applyQuaternion(L.q).toArray()
 const col=h=>new Color(h).toArray()
 const a=L.a.map(({p,r,col:c})=>[...xyz(p),r,...col(c)])
 const rods=L.B.map(([u,v,r,c])=>[...xyz(u),...xyz(v),r,...col(c)])
 // Unit-cell edges are a distinct drawing convention. They are not
 // covalent bonds. Give them a fine, constant 1.25px diameter at z=0.
 for(const [u,v] of L.lines)rods.push([...xyz(u),...xyz(v),0,...col('#7088a3')])
 const rows=[[a.length,rods.length,eye,extent*1.078],...a,...rods]
 if(!rows.every(r=>r.every(Number.isFinite)))throw Error(d.id)
 scenes[d.id]=rows.map(r=>r.join(' ')).join('\n')+'\n'
}
console.log(JSON.stringify(scenes))
