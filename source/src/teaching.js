import {esc,ic,btn,modal,ref,on,$,go,close} from './core'
import {cards,assetBtn,lessonById} from './kb'
import {sourcePaper} from './refs'
import {collectMany} from './collection'
import {assetById,assetName,assetIcon} from './assets'
import materials from './coverage.json'
import './teaching.css'
const caption={'直接':'主题演示','相关':'关联示例','原页':'原页导读'}
export function themeList(id){
 const c=cards[id],l=lessonById(id),b=l.book
 return `<div class="row between wrap topicBar"><span class="caption">按教材顺序选主题，可查原页、打开演示或加入素材夹。</span>
 <div class="row gapSmall">${btn('go:graph:'+id,'Network','知识联系','ghost accent')}</div></div>
 <div class="allThemes col">${c.topics.map(([p,t],i)=>{
  let a=materials[id][i],count=a.visuals.length
  return `<div class="row wrap themeUnit">
   <button class="row themeLead flex" data-act="themeDetail:${id}:${i}"><span class="themePage">第 ${p} 页</span>
    <div class="flex"><b>${esc(t)}</b><small class="${a.mode==='直接'?'emphasis':''}">${count?ic('PlayCircle',16):ic('BookOpenText',16)} ${caption[a.mode]}${count?' · '+count+' 项':''}</small></div>
    ${ic('ChevronRight')}
   </button>
   ${btn('page:'+b+':'+p,'BookOpen','','ghost','查看教材原页')+btn('topicCollect:'+i,'Plus','','ghost','将主题原页加入素材夹')}
  </div>`
 }).join('')}</div>`
}
export function themeDetail(id,index){
 const c=cards[id],l=lessonById(id),b=l.book
 const [p,t]=c.topics[index],v=materials[id][index]
 const options=v.visuals.map(assetById)
 const info=v.mode==='直接'?'先看教材中的问题，再选择适合当前讲解的模型或探究。':v.mode==='相关'?'下列材料可辅助比较，具体结论请回到本主题原页。':'本主题以教材原页为主。'
 const screen=`<div class="col gap themeModal">
  <div class="row wrap gapSmall between">${ref(b,p)}${btn('addTheme:'+id+':'+index,'Plus','原页加入素材夹')}</div>
  <div class="topicNote"><h3>${caption[v.mode]}</h3><p>${esc(v.hint||info)}</p></div>
  <div class="col gapSmall">${options.map((a,i)=>`<section class="lessonAsset">
  <div class="row between gapSmall wrap"><span class="row gapSmall caption">${ic(assetIcon(a))}${assetName(a)}</span><b>${esc(a.name)}</b></div>
  <p>${esc(a.tip)}</p>
  <div class="row gapSmall wrap between">
   <div class="row gapSmall wrap">${btn('go:'+a.id.replaceAll('/',':'),'Play','打开演示','ghost accent')}${a.source!==sourcePaper(b,p)?ref(...a.ref):''}</div>
   ${btn('themeUse:'+id+':'+index+':'+i,'Plus','连同原页加入素材夹')}
  </div></section>`).join('')}</div>
  <div class="row between wrap gapSmall">${index>0?btn('themeDetail:'+id+':'+(+index-1),'ChevronLeft','上一主题'):''}
  ${+index<c.topics.length-1?btn('themeDetail:'+id+':'+(+index+1),'ChevronRight','下一主题'):''}</div>
 </div>`
 modal(t,screen,'bigmodal')
}
export function collectTheme(id,i,k){
 const [p,t]=cards[id].topics[i],items=[['sources',sourcePaper(lessonById(id).book,p),t]]
 if(k!==undefined)items.push(['visuals',materials[id][i].visuals[k]])
 collectMany(items)
}
on({themeDetail,addTheme:(id,i)=>collectTheme(id,i),themeUse:(id,i,k)=>collectTheme(id,i,k)})
