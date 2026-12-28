// Enumerate the public lab's default and filtered crystal states without a browser.
// This inventory does not check their labels or rendered taps. Use filtered_qa.py.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const dest=process.argv[2]||'work/filtered/states.json'
const config={
 stdin:{contents:'export {crystals,solidModel} from "./src/solid"',resolveDir:process.cwd()},
 bundle:true,platform:'node',format:'cjs',write:false
}
const code=require('esbuild').buildSync(config)
const m={exports:{}}
new Function('module','require',code.outputFiles[0].text)(m,require)
const {crystals,solidModel}=m.exports
let states=[]
for(let x of crystals){
 const sliced=x.id!=='graphite'&&!x.layered&&x.id!=='ice-Ih'&&!x.fragment
 for(const kind of sliced?['all',...new Set(solidModel(x).types)]:['all'])
 for(const cut of sliced?[false,true]:[false])
 for(const repeat of x.fragment||x.id==='blackP'?[1,2,3]:[1,2]){
   const d=solidModel(x,{kind,cut,repeat})
   const n=d.atoms.length
   assert.ok(n>0)
   const state={id:x.id,kind,cut,repeat,n}
   if(n<=2)state.sites=d.atoms
   if(n===2){
     const [a,b]=d.atoms
     const dist=Math.hypot(...a.slice(1).map((v,i)=>v-b[i+1]))
     state.pm=100*(d.angstrom?1:d.cell.lengths[0])*dist
   }
   states.push(state)
 }
}
assert.equal(crystals.length,24)
assert.equal(states.filter(v=>v.n===1).length,12)
assert.equal(states.filter(v=>v.n===2).length,3)
fs.mkdirSync(path.dirname(dest),{recursive:true})
fs.writeFileSync(dest,JSON.stringify(states,null,1)+'\n')
console.log(states.length,'states,',states.filter(v=>v.n<=2).length,'with 1 or 2 particles')
