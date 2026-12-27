// Protect the source inventory as well as the public-facing vocabulary.
// This is a necessary composition test, not proof of structural identity.
const assert=require('node:assert/strict')
const fs=require('node:fs')
function checkStructure(m) {
 const elements=new Set(m.atoms.map(a=>a[0]))
 const only=allowed=>[...elements].every(s=>allowed.includes(s))
 if(m.group==='烃'||/烃$/.test(m.shape)&&!m.shape.includes('卤代')){
  assert(elements.has('C')&&elements.has('H')&&only(['C','H']),m.id+' 烃只能由碳、氢两种元素组成')
 }
 if(m.shape.includes('卤代烃')){
  const halogens=['F','Cl','Br','I']
  assert(elements.has('C')&&halogens.some(s=>elements.has(s))&&only(['C','H',...halogens]),m.id+' 卤代烃的元素组成不符')
  assert(m.bonds.some(([i,j,n])=>n===1&&[i,j].some(k=>m.atoms[k][0]==='C')&&[i,j].some(k=>halogens.includes(m.atoms[k][0]))),m.id+' 缺少碳卤键')
 }
 if(m.shape==='共轭二烯烃'||m.tag==='共轭双键'){
  const cc=n=>m.bonds.filter(([i,j,order])=>order===n&&m.atoms[i][0]==='C'&&m.atoms[j][0]==='C')
  const db=cc(2).map(([i,j])=>[i,j])
  assert(db.length===2&&new Set(db.flat()).size===4&&cc(1).some(([i,j])=>
     db[0].includes(i)&&db[1].includes(j)||db[1].includes(i)&&db[0].includes(j)),m.id+' 共轭双键的连接不符')
 }
}
const entries=require('../src/models.json')
for(const m of entries)checkStructure(m)
const rows=fs.readFileSync('tools/model_guide.txt','utf8').split(/\r?\n/).filter(s=>s&&!s.startsWith('#'))
for(const row of rows){
 const [id,name,source,group,shape,tag,condensed,info]=row.split(/\s+/)
 const a=entries.find(m=>m.id===id)
 assert(a,id)
 for(const [key,value] of Object.entries({shape,tag,info}))assert.equal(a[key],value,id+' '+key+' 与素材源不一致')
}
if(require.main===module) {
 const d=entries.find(m=>m.id==='chloroDiene'),b=entries.find(m=>m.id==='butadiene')
 assert.equal(d.shape,'卤代烃');assert.equal(d.tag,'共轭双键')
 assert.throws(()=>checkStructure({...d,shape:'共轭二烯烃'}),/只能由碳/)
 assert.throws(()=>checkStructure({...d,bonds:d.bonds.filter(([i,j])=>d.atoms[i][0]!=='Cl'&&d.atoms[j][0]!=='Cl')}),/碳卤键/)
 assert.throws(()=>checkStructure({...b,shape:'卤代烃'}),/元素组成/)
 assert.throws(()=>checkStructure({...b,bonds:b.bonds.filter(e=>e[2]===2)}),/连接不符/)
 console.log(entries.length,'models,',rows.length,'source entries, 4 invalid variants rejected')
}
