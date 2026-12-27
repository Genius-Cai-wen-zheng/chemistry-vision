import {viewer} from './render3d'
import molecules from './models.json'
import {crystals,solidModel,orbitals} from './solid'
import {$,$$,esc,sub,modal,on,go,close,btn} from './core'
const items={mol:molecules,solid:crystals,cloud:orbitals}
const formula=d=>d.cloud?d.shape:sub(d.formula)
const model=path=>{
 const [,kind,id]=path.split('/')
 return items[kind].find(x=>x.id===id)
}
export function companionView(paths,note){
 const list=paths.map(model)
 let current=0,view=null,closed=false
 const info=d=>esc(d.source?.startsWith('PubChem')?'计算构象 · '+d.source:d.source||(d.cloud?'氢原子概率密度采样':'理想晶格 · 教材示意'))
 const nudge=['left','right','up','down'].map((x,i)=>btn('cmRotate:'+x,['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'][i],'','ghost','向'+['左','右','上','下'][i]+'旋转 15°')).join('')
 modal('本主题的三维模型',`<div class="cmShell">
  <div class="cmLeft col">
   <div class="cmSources col scroll">${list.map((d,i)=>`<button class="row between" data-act="cmModel:${i}"><b>${esc(d.name)}</b><span>${formula(d)}</span></button>`).join('')}</div>
   <div class="cmDetail"></div>
   <div class="row gapSmall cmReturn">${btn('close','ArrowLeft','返回讲解','primary')+btn('cmExpand','Expand','实验室','','进入完整实验室')}</div>
  </div>
  <div class="cmRight col"><div class="cmName"></div><div class="cmNote">${esc(note)}</div><div class="viewport" id="cmStage"></div>
   <div class="row cmTools">${nudge+btn('cmZoom:up','Plus','','ghost','放大')+btn('cmZoom:down','Minus','','ghost','缩小')+btn('cmReset','RotateCcw','复位','ghost')}</div>
  </div></div>`,'cmDialog')
 const dialog=$('#modal'),surface=$('#cmStage')
 function choose(i){
  current=i
  const d=list[i]
  view?.destroy()
  view=viewer(surface,d.solid?solidModel(d):d,{style:'ball',perspective:!d.cloud,axis:true})
  $$('.cmSources button').forEach((el,k)=>{el.classList.toggle('chosen',k===i);el.setAttribute('aria-pressed',String(k===i))})
  $('.cmDetail').innerHTML=`<b>${esc(d.shape)}</b><p>${esc(d.info)}</p><small>${info(d)}</small>`
  $('.cmName').innerHTML=`<b>${esc(d.name)}</b>　${formula(d)}`
 }
 const destroy=()=>{if(closed)return;closed=true;view?.destroy();view=null;dialog.onclose=null}
 dialog.onclose=destroy
 on({cmModel:i=>choose(+i),cmZoom:i=>view?.zoom(i==='up'?1.18:1/1.18),cmReset:()=>view?.reset(),
  cmRotate:k=>view?.nudge(k),cmExpand:()=>{const path=paths[current];destroy();go(...path.split('/'))}})
 choose(0)
}
