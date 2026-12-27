const fs=require('fs'),assert=require('assert/strict'),path=require('path')
const T=require('three')
const validator=require('gltf-validator')
const {assets}=require('../dist/data/library.json'),meta=require('../dist/data/models.json')
;(async function run(){
 let count=0,pairs=0,bad=0
 for(const a of assets.filter(a=>['mol','solid'].includes(a.kind))){
  const pathName='dist/data/media/'+a.key+'.glb',raw=fs.readFileSync(pathName)
  const result=await validator.validateBytes(new Uint8Array(raw))
  if(result.issues.numErrors||result.issues.numWarnings){
   bad++
   if(bad<=3)console.log(a.id,result.issues.messages.slice(0,2))
  }
  const model=meta[a.id],doc=JSON.parse(raw.subarray(20,20+raw.readUInt32LE(12)))
  const particles=doc.nodes.slice(1,model.positions.length+1)
  for(const [i,n] of particles.entries()){
   const [s,x,y,z]=model.positions[i]
   assert.equal(n.name,s+' '+(i+1));assert.equal(n.scale[0],n.scale[1]);assert(n.scale[1]===n.scale[2]&&n.scale[2]>0)
   const color=doc.materials[doc.meshes[n.mesh].primitives[0].material]
   assert.equal(color.name,model.legend[s][1])
   for(let j=0;j<i;j++){
    const d=new T.Vector3(...particles[j].translation).distanceTo(new T.Vector3(...n.translation))
    const expected=new T.Vector3(x,y,z).distanceTo(new T.Vector3(...model.positions[j].slice(1)))
    assert(Math.abs(d-expected)<1e-9,a.id+' '+i+' '+j);pairs++
   }
  }
  const q=new T.Quaternion(...doc.nodes[0].rotation)
  assert(Math.abs(q.length()-1)<1e-8)
  assert(doc.nodes[0].children.length+1===doc.nodes.length)
  count++
 }
 console.log({count,pairs,bad});assert.equal(bad,0)
})()

