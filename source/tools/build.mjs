import * as build from 'esbuild'
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import path from 'node:path'
import {execFileSync} from 'node:child_process'
const opts={logOverride:{'css-syntax-error':'error'},bundle:true,target:'chrome100',charset:'utf8',legalComments:'external',minify:true}
await build.build({entryPoints:['src/assets.js'],bundle:true,platform:'node',target:'node18',outfile:'work/build/assets.cjs',legalComments:'none'})
await build.build({entryPoints:['tools/modeldata.js'],bundle:true,platform:'node',target:'node18',outfile:'work/build/modeldata.cjs',legalComments:'none'})
execFileSync('node' ,['tools/library.cjs'],{stdio:'inherit'})
await build.build({...opts,entryPoints:['src/stage.js'],outfile:'work/build/stage.js',plugins:[{name:'compact-library',setup(build){
 build.onResolve({filter:/books\.json$/},()=>({path:path.resolve('work/build/brief.json')}))
}}]})
const read=file=>fs.readFileSync('work/build/'+file,'utf8')
const code=read('stage.js').replace(/<\/script/gi,'<\\/script')
const licenses=['lucide','three'].map(pkg=>pkg+'\n'+fs.readFileSync('node_modules/'+pkg+'/LICENSE','utf8')).join('\n')
const template=`<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="no-referrer"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; font-src data:; connect-src 'none'; object-src 'none'; base-uri 'none'"><link rel="icon" href="data:,"><title>化学视界 · 课堂演示</title><style>${read('stage.css')}</style></head><body><div id="visual-controls"></div><main id="app"><noscript>请用支持 JavaScript 的浏览器打开。</noscript></main><dialog id="modal"></dialog><div id="notify" role="status"></div><div id="ink"></div><script id="visual-data" type="application/json">__CHEM_ASSET_8B3D__</script><script>${code}\n</script><!--\n${(read('stage.js.LEGAL.txt')+'\n'+licenses).replaceAll('--','–')}\n--></body></html>`
fs.writeFileSync('dist/data/stage.html',template)
const fingerprint=paths=>{
 const hash=createHash('sha256')
 for(const f of paths.sort()){
  const buf=fs.readFileSync(f)
  hash.update(f+'\\0'+buf.length+'\\0').update(buf)
 }
 return hash.digest('hex').slice(0,16)
}
const all=fs.readdirSync('src').map(f=>'src/'+f)
fs.writeFileSync('work/build/scene-version.json',JSON.stringify({
 version:'1.0.0',
 build:fingerprint([...all.filter(f=>/\.(js|css|html)$/.test(f)),'tools/build.mjs','package-lock.json','work/build/visuals.json']),
 sceneVersion:fingerprint([...all.filter(f=>f.endsWith('.json')),'tools/tables.json','dist/data/models.json'])
}))
await build.build({...opts,entryPoints:['src/app.js'],outfile:'dist/app.js'})

