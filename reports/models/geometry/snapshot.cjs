// Read the application's actual geometry data. The audit parses the separately distributed GLBs in Python.
const fs = require('node:fs')
const path=require('node:path')
const {buildSync}=require('esbuild')
const src=path.resolve(__dirname,'../../src')
const input=`
import molecules from './models.json'
import {crystals,solidModel} from './solid.js'
import {layout,atoms} from './render3d.js'
const dump={}
for(let item of [...molecules,...crystals]){
  const d=item.solid?solidModel(item):item
  const key='lab/'+(d.solid?'solid/':'mol/')+d.id
  const L=layout(d,{style:'ball'})
  dump[key]={R:L.q.toArray(),a:L.a.map(b=>[...b.p.toArray(),b.r]),B:L.B.map(([s,t,r])=>[...s.toArray(),...t.toArray(),r]),lines:L.lines.map(([s,t])=>[...s.toArray(),...t.toArray()]),maxr:L.maxr,
    rings:d.rings||[],atomNames:L.a.map(a=>a.s),smiles:d.smiles,
    ...(d.solid?{}:{stick:layout(d,{style:'stick'}).B.map(([s,t,r])=>[...s.toArray(),...t.toArray(),r])})}
}
module.exports=dump`
const output=buildSync({stdin:{contents:input,resolveDir:src,loader:'js'},platform:'node',bundle:true,format:'cjs',write:false})
const mod={exports:{}}
new Function('module','require',output.outputFiles[0].text)(mod,require)
fs.writeFileSync(path.resolve(__dirname,'runtime-snapshot.json'),JSON.stringify(mod.exports))
console.log(Object.keys(mod.exports).length,'geometries')
