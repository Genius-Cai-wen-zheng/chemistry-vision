import esbuild from 'esbuild'
import path from 'node:path'
if(!process.argv[2])throw Error('Missing output path')
await esbuild.build({
 entryPoints:['tools/measure_atlas.js'],outfile:process.argv[2],
 target:'chrome100',bundle:true,charset:'utf8',minify:true,legalComments:'external',
 plugins:[{name:'omit-book-text',setup(b){
  b.onResolve({filter:/books\.json$/},()=>({path:path.resolve('work/build/brief.json')}))
 }}]
})
