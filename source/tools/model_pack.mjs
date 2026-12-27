// Build one self-contained classroom file using the regular lab and real native
// models. The mesh payload is byte-identical across assets. Check before sharing.
import {build} from 'esbuild'
import fs from 'node:fs'
import path from 'node:path'
import {createHash} from 'node:crypto'
import assert from 'node:assert/strict'
const text=p=>fs.readFileSync(p,'utf8')
const json=p=>JSON.parse(text(p))
const sha=buf=>createHash('sha256').update(buf).digest('hex')
const scriptJSON=obj=>JSON.stringify(obj).replace(/</g,'\\u003c')
const out='work/model-pack'
fs.mkdirSync(out,{recursive:true})
fs.mkdirSync('output',{recursive:true})
const {assets}=json('dist/data/library.json')
const geometries=json('dist/data/models.json')
const stamp=json('work/build/scene-version.json')
const files={},catalog={},used=new Set(),n={mol:0,solid:0,cloud:0}
let common
const extName={mol:'01-分子',solid:'02-晶体与离子',cloud:'03-原子轨道'}
for(const a of assets){
 const {id,kind,source,name,origin,category,tip}=a
 if(!Object.hasOwn(extName,kind))continue
 const object=geometries[id]
 assert(object&&Object.hasOwn(geometries,id))
 const stem=String(++n[kind]).padStart(3,'0')+'_'+name.normalize('NFC').replace(/[<>:"/\\|?*\x00-\x1f]+/g,'-').replace(/[. ]+$/,'')
 const row={kind,category,name,source,additional:a.additional||[],stem,origin,tip}
 const relative=extName[kind]+'/'+stem
 assert(stem.length<=80)
 assert(!used.has(relative.toLowerCase()))
 used.add(relative.toLowerCase())
 if(a.formats.includes('glb')){
  const raw=fs.readFileSync('dist/data/media/'+a.key+'.glb')
  assert(raw.subarray(0,4).toString()==='glTF'&&raw.readUInt32LE(4)===2&&raw.readUInt32LE(8)===raw.length)
  assert.equal(raw.subarray(16,20).toString(),'JSON')
  const nbytes=raw.readUInt32LE(12),offset=20+nbytes
  const tail=raw.subarray(offset)
  assert.equal(tail.subarray(4,8).toString(),'BIN\0')
  if(!common)common=tail
  assert(tail.equals(common),id+' mesh payload differs')
  Object.assign(row,{file:relative+'.glb',sha256:sha(raw)})
  files[id]={...row,key:a.key}
  row.prefix=raw.subarray(0,offset).toString('base64')
  assert(Buffer.concat([Buffer.from(row.prefix,'base64'),common]).equals(raw))
 }else{
  assert.equal(kind,'cloud')
  files[id]={...row}
 }
 catalog[id]=row
}
assert.equal(Object.keys(catalog).length,Object.keys(geometries).length)
assert.deepEqual(n,{mol:414,solid:24,cloud:7})
await build({entryPoints:['tools/model_shelf.js'],outfile:out+'/shelf.js',bundle:true,target:'chrome100',charset:'utf8',minify:true,legalComments:'external',
 plugins:[{name:'textbook-titles',setup(b){b.onResolve({filter:/books\.json$/},()=>({path:path.resolve('work/build/brief.json')}))}}]})
const css=text(out+'/shelf.css')
assert(!/<\/style/i.test(css))
const code=text(out+'/shelf.js').replace(/<\/script/gi,'<\\/script')
const credits=['lucide','three'].map(id=>id+'\n'+text('node_modules/'+id+'/LICENSE'))
if(fs.existsSync(out+'/shelf.js.LEGAL.txt'))credits.push(text(out+'/shelf.js.LEGAL.txt'))
const licenses=credits.join('\n\n')
const [head,foot]=text('src/index.html').replace('<link rel="stylesheet" href="app.css">',()=>'<style>'+css+'</style>')
 .replace('鲁科版高中化学','离线三维模型库').split('<script src="app.js"></script>')
assert(foot)
const page={
 a:head+'<script type="application/json" id="shelf-head">',
 b:'</script><script type="application/json" id="native-data">',
 c:'</script><script id="shelf-script">',
 d:'</script>'+foot,
}
const payload={stamp,entry:'lab/mol/CH4',catalog,geometries,mesh:common.toString('base64'),licenses}
const standalone=page.a+scriptJSON(page)+page.b+scriptJSON(payload)+page.c+code+page.d
assert.equal(standalone.match(/<script[^>]*>/ig).length,3)
const filename='ChemistryVision-3D.html'
fs.writeFileSync('output/'+filename,standalone)
fs.writeFileSync(out+'/catalog.json',JSON.stringify({stamp,counts:n,viewer:filename,sha256:sha(standalone),assets:files},null,1)+'\n')
fs.writeFileSync(out+'/licenses.txt',licenses)
console.log(n, Buffer.byteLength(standalone),sha(standalone))
