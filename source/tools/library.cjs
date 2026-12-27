require('./model_classes.cjs')
const {moleculeInfo,glb}=require('../work/build/modeldata.cjs')
const {createHash}=require('crypto')
const {assets,assetKinds,teachingInfo}=require('../work/build/assets.cjs')
const fs=require('fs')
const {books,chapters,lessons,texts}=require('../src/books.json')
const cards=require('../src/cards.json'),figures=require('../src/figures.json')
const links=fs.existsSync('src/links.json')?require('../src/links.json'):[]
const curation=require('../src/lesson_media.json')
const evidence=require('../src/evidence.json')
const coverage=require('../src/coverage.json')
const pages=[]
const dir='dist/data'
fs.mkdirSync(dir,{recursive:true})
function source(i,p){let b=books[i],n=p+b.offset;return 'B'+(i+1)+'-'+(p>=1&&p<=b.last?'P'+p:'D'+n)}
let allCount=0,topicCount=0,stepsCount=0
const lessonsOut=[]
for(const l of lessons){
 let k=cards[l.id];if(!k||k.steps.length!==3)throw Error(l.id)
 const step=k.steps.map(s=>({...s,source:source(l.book,s.page)}))
 const topics=k.topics.map(([p,t],j)=>({source:source(l.book,p),text:t,...coverage[l.id][j]}))
 const relation=links.filter(x=>x[0]===l.id||x[1]===l.id).map(x=>({from:x[0],to:x[1],relation:x[2],note:x[3]}))
 lessonsOut.push({...l,curation:curation[l.id],book:l.book+1,chapter:chapters[l.cid].title,...k,steps:step,topics,relation})
 topicCount+=topics.length;stepsCount+=step.length
}
books.forEach((b,i)=>{
 if(b.pages!==texts[i].length)throw Error(b.title)
 for(let pdf=1;pdf<=b.pages;pdf++){
  const p=pdf-b.offset,l=lessons.find(x=>x.book===i&&x.start<=p&&x.end>=p)
  const ch=chapters.find(x=>x.book===i&&x.start<=p&&x.end>=p)
  const id=source(i,p),figs=(figures[(i+1)+'/'+pdf]||[]).map(([name,caption,x,y,crop,kind,keywords],j)=>{
   if(!caption||!kind||!crop||crop.length!==4||crop.some(n=>!Number.isInteger(n)||n<0)||crop[0]+crop[2]>1000||crop[1]+crop[3]>1000||Math.min(...crop.slice(2))<10)throw Error(id+' '+name+' 图表区域无效')
   return {code:id+'#'+(j+1),source:id,name,caption,x,y,crop,kind,keywords:keywords||undefined}
  })
  const topics=l?cards[l.id].topics.filter(x=>x[0]===p).map(t=>t[1]):[]
  let title=l?.title||(ch?(ch.title+(p>=ch.review?' · 章末自我评价':'')):pdf===b.periodic?'元素周期表':pdf===1?'封面':pdf===b.pages?'封底':p<1?'书前页':p>=b.appendix&&pdf<b.periodic?'附录':pdf>b.periodic?'书后页':'章间页')
  const location=b.short+' · '+(id.includes('-P')?'纸书 '+p+' 页 · ':'')+'PDF '+pdf+' 页'
  pages.push({id,support:evidence[id],book:i+1,pdf,paper:id.includes('-P')?p:0,location,title,lesson:l?.id||'',text:texts[i][pdf-1],topics,figures:figs})
  allCount+=figs.length
 }
})
const pageById=Object.fromEntries(pages.map(p=>[p.id,p]))
for(const [id,s] of Object.entries(evidence))for(const k of [id,...s.connect||[]])if(!pageById[k])throw Error('未找到 '+k)
if(new Set(assets.map(a=>a.id)).size!==assets.length)throw Error('重复素材')
const media=new Set(),meta={},nativeDigests={}
fs.mkdirSync(dir+'/media',{recursive:true})
for(const a of assets){
 if(a.additional.some(x=>!pageById[x])||!pageById[a.source]||a.lessons.find(v=>!cards[v]))throw Error(JSON.stringify(a))
 a.category=assetKinds[a.kind][0]
 a.key=createHash('sha256').update(a.id).digest('hex').slice(0,18)
 if(media.has(a.key))throw Error('素材路径冲突')
 media.add(a.key)
 Object.assign(a,teachingInfo(a))
 a.formats=['html','png',...(['mol','solid'].includes(a.kind)?['glb','json']:a.kind==='cloud'?['json']:a.kind==='compare'?['glb','json']:[])]
 if(fs.existsSync(dir+'/media/'+a.key+'.mp4'))a.formats.push('mp4')
 if(fs.existsSync(dir+'/media/'+a.key+'.svg'))a.formats.push('svg')
 const stepFile=dir+'/media/'+a.key+'.steps.json'
 if(fs.existsSync(stepFile)){
  const sequence=JSON.parse(fs.readFileSync(stepFile,'utf8'))
  if(sequence.length<2||sequence.length>64||sequence.some(x=>!x.name))throw Error('分步图有误 '+a.id)
  for(const state of sequence){
   if(state.source&&![a.source,...a.additional].includes(state.source))throw Error('未登记分步出处 '+a.id+' '+state.source)
  }
  a.stepCount=sequence.length
  a.formats.push('steps')
 }
 if(a.kind==='compare')a.parts=a.id.split('/').slice(2).map(i=>'lab/mol/'+i)
 if(['mol','solid','cloud'].includes(a.kind)){
   const mid=a.id.split('/').pop()
   const info=moleculeInfo(mid)
   meta[a.id]=info
   if(a.kind!=='cloud'){
    const bytes=glb(mid)
    nativeDigests[a.id]=createHash('sha256').update(bytes).digest('hex')
    fs.writeFileSync(dir+'/media/'+a.key+'.glb',bytes)
   }
 }
}
for(const t of lessonsOut){
 for(const s of t.steps)if(!pageById[s.source]||pageById[s.source].lesson!==t.id)throw Error(t.title+s.source)
}
const vocabulary=[...require('../src/vocabulary.json'),...require('../src/elements.json').map(e=>[e.s,e.n])]
const threads=require('../src/threads.json')
for(const t of threads){
 for(let i=0;i<t.ids.length;i++){
  if(!cards[t.ids[i]]||!assets.find(a=>a.id===t.visuals[i]&&a.lessons.includes(t.ids[i])))throw Error('串讲素材不匹配 '+t.title+' '+t.visuals[i])
  if(i&&!links.find(row=>row.slice(0,2).includes(t.ids[i-1])&&row.slice(0,2).includes(t.ids[i])))throw Error('串讲无课目关联 '+t.title+' '+t.ids[i])
 }
}
fs.writeFileSync(dir+'/models.json',JSON.stringify(meta))
fs.writeFileSync('work/build/native-check.json',JSON.stringify(nativeDigests))
const inventory=Object.fromEntries(assets.map(a=>{
 const p=dir+'/media/'+a.key+'.steps.json'
 const steps=a.stepCount?JSON.parse(fs.readFileSync(p,'utf8')).map(x=>[x.name,x.caption,x.explanation,x.parameters.map(e=>[e.label,e.value]),x.question||a.question||'',x.source||a.source]):[]
 return [a.id,[a.key,a.formats,steps]]
}))
fs.writeFileSync('work/build/visuals.json',JSON.stringify(inventory))
const tables=require('./tables.json')
const version=1
fs.writeFileSync(dir+'/library.json',JSON.stringify({version,books,assets,lessons:lessonsOut,pages,vocabulary,threads,tables}))
// Switching a tab in an exported lecture must change its teaching notes.
// Keep only public catalog fields here. Original page images stay scoped to the export.
const guides=Object.fromEntries(assets.map(a=>[a.id,[a.name,a.source,a.additional,a.tip,a.question,a.guide,a.origin]]))
fs.writeFileSync('work/build/guide-index.json',JSON.stringify(guides))
fs.writeFileSync('work/build/brief.json',JSON.stringify({books,chapters,lessons,texts:[]}))
fs.writeFileSync('work/build/stats.json',JSON.stringify({pages:pages.length,lessons:lessons.length,steps:stepsCount,topics:topicCount,figures:allCount,assets:assets.length}))
console.log('册次',books.length,'页',pages.length,'图表定位',allCount,'活动',assets.length,'章节链接',links.length)

