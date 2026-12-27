import {viewPage} from './reader'
import './app.css'
import {on,$,$$,books,btn,ic,go,run,close,modal,toast,esc,save} from './core'
import {lab} from './lab'
import {rehearsal} from './rehearsal'
import {explore} from './explore'
import {demos} from './demos'
import {table} from './table'
import {graph} from './graph'
import {board} from './board'
import {personal} from './personal'
import {prep} from './prep'
import {updateCount} from './collection'
import {ink} from './ink'
import {labDownloads} from './stock'
import './large.css'
const pages=[['lab','Box','三维实验室',(type,id,right)=>lab(type,id,right,labDownloads)],['demos','FlaskConical','动态演示',demos],['table','TableProperties','周期表',table],['graph','Network','知识图谱',graph],['board','NotebookPen','智能黑板',board],['prep','BookOpenText','备课资料',prep]]
const logo=`<svg viewBox="0 0 48 48" width="43" height="43" fill="none" aria-hidden="true"><rect x="1" y="1" width="46" height="46" rx="14" fill="#087e72"/><g stroke="#fff" stroke-width="3"><path d="M13 30L23 17L34 28M23 17L31 11"/><circle fill="#fff" cx="13" cy="30" r="4.2"/><circle fill="#fff" cx="23" cy="17" r="3.3"/><circle fill="#83edc6" stroke="#83edc6" cx="34" cy="28" r="4"/><circle fill="#fff" cx="31" cy="11" r="1.6"/></g></svg>`
$('header').innerHTML=`<button class="brand" data-act="help" aria-label="化学视界 使用说明">${logo}<div>化学视界</div></button><nav>${pages.map(([id,i,t])=>btn('go:'+id,i,t)).join('')}</nav><div class="utilities"><button type="button" class="ghost icononly" title="收录当前演示或查看素材夹" aria-label="收录当前演示或查看素材夹" data-act="screenCollect">${ic('FolderOpen')}<small data-cart-count></small></button>${btn('ink','PenLine','','ghost','屏幕批注')}${btn('full','Maximize','','ghost','全屏')}${btn('help','CircleHelp','','ghost','使用说明')}</div>`
let cleanup
function render(){
 close();ink.end();cleanup?.();document.body.classList.remove('focusMode')
 let [id,...args]=location.hash.slice(1).split('/').map(x=>{try{return decodeURIComponent(x)}catch{return ''}})
 let page=pages.find(p=>p[0]==(id==='personal'?'prep':id==='explore'?'demos':id))||pages[0]
 document.title=page[2]+' · 化学视界'
 $$('nav button').forEach((b,i)=>{b.classList.toggle('active',page===pages[i]);if(page===pages[i])b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')})
 delete $('#app').dataset.visual;updateCount();$('#app').className=page[0];$('#app').innerHTML='';$('#app').scrollTop=0
 if(id==='rehearsal'){cleanup=rehearsal()}else if(id==='personal'){document.title='个人资料 · 化学视界';cleanup=personal(...args)}else if(id==='explore'){$('#app').className='explore';cleanup=explore(...args)}else cleanup=page[3](...args)
}
on({go:(...a)=>go(...a.slice(0,-1)),close,page:viewPage,ink:()=>ink.start(),full:async()=>{try{if(document.fullscreenElement)await document.exitFullscreen();else await document.documentElement.requestFullscreen()}catch{toast('请使用浏览器菜单切换全屏，或按 F11')}},help:()=>modal('化学视界 · 使用说明',`
 <div class="prose"><h3>教室大屏</h3><p>单指拖动三维模型，双指捏合缩放。点击右上角的笔会定格当前动态画面。完成批注时清空笔迹，继续原先的播放状态。用全屏键或 F11 增大演示区域。点击任意教材页码可核对纸书页与 PDF 页。</p>
 <div class="row gapSmall wrap">${btn('go:rehearsal','Monitor','希沃课堂演练','chosen')}<small>约 15 分钟，可导出本机实测记录</small></div>
 <h3>备课与投屏</h3><p>用右上角的文件夹收录当前演示，或从「备课资料」选课目、原页和图表。通过素材夹复制备课说明，也可以直接告诉 Kimi Work 或 Kimi Code 你的需求。它能结合私有教材和公开资料，按你的要求设计课件。网页本身不需要 API 密钥。</p>
 <div class="row gapSmall wrap"><a class="btn chosen" target="_blank" rel="noopener" href="examples/polarity.html">${ic('Play')}试讲互动样课</a><small>分子的空间结构与极性 · 12 页</small></div>
 <h3>内容与边界</h3><p>以山东科学技术出版社鲁科版普通高中化学五册为索引，教学讲解、模型与示范数据为辅助材料。不同来源的数据可能有取舍差异。模拟仅用于课堂推理，不能替代实验规范。书籍和文本索引限授权范围内使用。</p>
 <h3>教材原件</h3>${books.map((b,i)=>'<p><a target="_blank" rel="noopener" href="books/'+b.asset+'">'+esc(b.title)+'　'+b.pages+' 页 '+ic('ExternalLink',16)+'</a></p>').join('')}
 <p class="caption">化学视界 1.0　·　数据来源详见各模块与随附的核验说明。</p></div>`)})
document.addEventListener('fullscreenchange',()=>{let el=$('[data-act="full"]');let x=document.fullscreenElement;el.innerHTML=ic(x?'Minimize':'Maximize');el.title=x?'退出全屏':'全屏';el.setAttribute('aria-label',el.title)})
document.addEventListener('click',e=>{let el=e.target.closest('[data-act]');if(el&&!el.disabled)run(el.dataset.act,el)})
$('#modal').addEventListener('click',e=>{if(e.target===$('#modal')){const r=e.target.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)close()}})
window.addEventListener('hashchange',render);render()
