import links from './companionLinks.json'
// Explicitly curated by lesson. A shared textbook page alone is not a link.
const byTopic=new Map()
for(const [slug,{models,note}]of Object.entries(links)){
 if(!Array.isArray(models)||models.length&&!note?.trim()||new Set(models).size!==models.length)throw Error('请核对主题模型与讲解 '+slug)
 const paths=models.map(id=>id.includes('/')?'lab/'+id:'lab/mol/'+id)
 byTopic.set(slug,{paths,note:note||''})
}
export function checkCompanions(extras){
 const missing=extras.find(x=>!byTopic.has(x.id))
 if(missing||byTopic.size!==extras.length)throw Error('请补充或核对主题模型映射 '+(missing?.id||''))
}
export function companions(slug){return byTopic.get(slug)?.paths||[]}
export function companionNote(slug){return byTopic.get(slug)?.note||''}
