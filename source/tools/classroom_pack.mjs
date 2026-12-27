import {build} from 'esbuild'
import fs from 'node:fs'
import path from 'node:path'
import assert from 'node:assert/strict'
const read=p=>fs.readFileSync(p,'utf8')
const out='work/classroom-pack'
const ids=['H2O','NH3','CH4','CO2']
const all=JSON.parse(read('src/models.json'))
const models=ids.map(id=>all.find(x=>x.id===id))
assert(models.every(m=>m.source==='NIST CCCBDB'))
for(const m of models){
 const geo=JSON.parse(read('dist/data/models.json'))['lab/mol/'+m.id]
 assert.deepEqual(geo.positions,m.atoms)
}
fs.writeFileSync(out+'/selected.json',JSON.stringify(models))
await build({entryPoints:['tools/classroom_home.js'],outfile:out+'/home.js',bundle:true,charset:'utf8',minify:true,
 target:'chrome100',legalComments:'external',plugins:[{name:'reference-pages',setup(b){
  b.onResolve({filter:/books\.json$/},()=>({path:path.resolve('work/build/brief.json')}))
 }}]})
const template=read('tools/classroom_home.html')
const css=read(out+'/home.css')
const code=read(out+'/home.js').replace(/<\/script/gi,'<\\/script')
const document=template.replace('<link rel="stylesheet" href="home.css">',()=>'<style>'+css+'</style>')
 .replace('<script src="home.js"></script>',()=>'<script>'+code+'</script>')
assert(!/<script src|rel="stylesheet"/i.test(document))
fs.writeFileSync(out+'/home.html',document)
