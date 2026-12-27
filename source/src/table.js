import elements from './elements.json'
import molecules from './models.json'
import {$,$$,ic,btn,seg,on,sup,sub,ref,modal,esc,norm} from './core'
import './table.css'
const classes=['Alkali metal','Alkaline earth metal','Transition metal','Post-transition metal','Metalloid','Nonmetal','Halogen','Noble gas','Lanthanide','Actinide']
const cn=['碱金属','碱土金属','过渡区金属','其他金属','类金属','其他非金属','卤素','稀有气体','镧系','锕系']
const colors=['#ffe1d7','#faedbc','#dbe9fa','#e6def9','#d4eddb','#c8eee8','#f8d8e7','#d4eaf6','#ffedcf','#f2dede']
const blockColors={s:'#ffe2c1',p:'#fff3b5',d:'#f8d8e7',ds:'#bdebdc',f:'#e6dcfa'}
const list=[['cat','类别'],['block','结构分区'],['r','范德华半径'],['en','电负性'],['ie','第一电离能']]
const units={r:'pm',en:'',ie:'kJ·mol⁻¹'}
const foot={r:'这里按范德华半径绘圆。不同定义的半径不能直接混用。',en:'电负性衡量原子吸引成键电子的能力。观察同一主族由上到下的变化。',ie:'比较第二、三周期，留意 Be 与 B、N 与 O 以及 Mg 与 Al、P 与 S 的相对高低。',cat:'点击元素查看核外排布。按 PubChem 分类，部分边界元素有不同分类习惯。',block:'按教材图 1-2-7，H 位于 s 区。He 位于 p 区的 0 族，基态排布为 1s²，是个例外。'}
const groupLabels=['','ⅠA','ⅡA','ⅢB','ⅣB','ⅤB','ⅥB','ⅦB','Ⅷ','Ⅷ','Ⅷ','ⅠB','ⅡB','ⅢA','ⅣA','ⅤA','ⅥA','ⅦA','0']
function block(e){return e.g===0?'f':e.g<=2?'s':e.g<=10?'d':e.g<13?'ds':'p'}
function cfg(e){
 const ord=([n,l])=>Number(n)*4+'spdf'.indexOf(l)
 const parts=e.c.match(/[1-7][spdf]\d+/g).sort((a,b)=>ord(a)-ord(b))
 return [e.c.match(/^\[\w+\]/)?.[0],...parts.map(s=>s.slice(0,2)+sup(s.slice(2)))].filter(Boolean).join(' ')
}
export function table(id='O'){
 $('main').dataset.visual='table'
 let cur=elements.find(x=>x.s===id)||elements[7],k='cat',pin=null
 function style(e){
  const c=k==='cat'?colors[classes.indexOf(e.cat)]:k==='block'?(blockColors[block(e)]||'#eff4f6'):null
  if(c)return 'background:'+c
  if(!e[k])return 'background:#eff3f5;color:#52657a'
  let max=k==='r'?350:k==='ie'?2400:4,f=Math.min(1,+e[k]/max)
  return 'background:hsl(173,48%,'+(97-f*70)+'%);color:'+(f>.87?'white':'#030f11')
 }
 function pos(e){
  let col=e.g||e.z-(e.z>=89?89:57)+3,row=e.g?e.p:e.p+2
  return 'grid-column:'+(col+1)+';grid-row:'+(row+1)
 }
 function draw(){
  $('#app').innerHTML=`<div class="row between wrap gap tableTop"><h1>元素周期表</h1>${seg(list,k,'metric')}<div class="row gapSmall"><input id="eSearch" placeholder="铁 / Fe / 26" aria-label="查找元素">${btn('findEl','Search','','','查找元素')}${btn('eInfo','Info','','ghost','数据说明')}</div></div>
  <div class="split elwrap"><section class="panel elboard"><div class="elGrid">
  ${Array.from({length:18},(_,i)=>'<span style="grid-column:'+(i+2)+';grid-row:1">'+(i+1)+'</span>').join('')}
  ${Array.from({length:7},(_,i)=>'<span style="grid-column:1;grid-row:'+(i+2)+'">'+(i+1)+'</span>').join('')}
  ${[6,7].map((p,i)=>`<button class="jump" style="grid-column:4;grid-row:${p+1}" data-act="elem:${57+i*32}">${i?'89–103':'57–71'}</button><span style="grid-column:2/4;grid-row:${9+i}">${i?'锕系':'镧系'}</span>`).join('')}
  <div class="elHero"></div>
  ${elements.map(e=>`<button class="el" data-act="elem:${e.z}" style="${pos(e)};${style(e)}" title="${e.z} ${e.s} ${e.n} ${units[k]!==undefined&&e[k]?e[k]+' '+units[k]:''}"><small>${e.z}</small><b>${e.s}</b><span>${e.n}</span>${k==='r'&&e.r?'<i style="width:'+(e.r/338*90)+'%"></i>':''}</button>`).join('')}
  </div></section>
  <aside class="panel padded scroll elInfo"></aside></div>`
  $('#eSearch').onkeydown=e=>{if(e.key==='Enter')find()}
  update()
 }
 function update(){
  $$('.el').forEach((x,i)=>{x.classList.toggle('sel',i===cur.z-1);x.classList.toggle('pin',i===pin?.z-1)})
  const legend=k==='cat'?cn.map((n,i)=>[n,colors[i]]):k==='block'?Object.entries(blockColors).map(([a,b])=>[a+' 区',b]):[]
  $('.elHero').innerHTML=legend.length?legend.map(([n,c])=>'<span><i style="background:'+c+'"></i>'+n+'</span>').join(''):'<div class="row gapSmall"><span>低</span><div class="spectrum"></div>高　灰色为无数据</div>'
  let e=cur,show=[cur,...(pin&&pin!==cur?[pin]:[])]
  let models=molecules.filter(m=>m.atoms.some(a=>a[0]===e.s)).slice(0,4)
  $('.elInfo').innerHTML=`<div class="row gap"><div class="elementLogo" style="${style(e)}">${e.s}</div><div><h1>${e.n} <small>${e.z}</small></h1><p>第 ${e.p} 周期　${e.g?'第 '+e.g+' 族（'+groupLabels[e.g]+'）':cn[classes.indexOf(e.cat)]}</p></div></div>
  <div class="cfg"><small>基态电子排布${e.z>=103?'（含理论预测）':''}</small><b>${esc(cfg(e))}</b><div>分层电子数　${e.shells.join(' / ')}</div></div>
  <table><thead><tr><th>性质</th>${show.map(x=>'<th>'+x.s+'</th>').join('')}</tr></thead><tbody>
  ${list.slice(2).map(([m,t])=>`<tr class="${m===k?'highlight':''}"><td>${t}${units[m]?'<small> '+units[m]+'</small>':''}</td>${show.map(x=>'<td>'+(x[m]||'—')+'</td>').join('')}</tr>`).join('')}
  </tbody></table>
  ${btn('pinEl','GitCompareArrows',pin?'取消对比 · '+pin.s:'固定 '+cur.s+' 对比','full '+(pin?'chosen':''))}
  <p class="caption">${pin===cur?'再选一个元素即可并列比较。':foot[k]}</p>
  ${ref(3,({cat:16,block:18,r:21,en:26,ie:23})[k])}
  ${models.length?'<h3>相关分子</h3><div class="row wrap gapSmall">'+models.map(x=>btn('go:lab:mol:'+x.id,null,x.name)).join('')+'</div>':''}
  ${window.chemRoute?'':btn('go:graph:'+(e.n),'Network','查找教材联系','full primary')}`
 }
 function find(){
  const t=norm($('#eSearch').value);let e=elements.find(x=>[x.n,x.s.toLowerCase(),''+x.z].includes(t))
  if(e){cur=e;update();$('#eSearch').value=''}else{let el=$('#eSearch');el.setCustomValidity('请输入正确的元素名、符号或原子序数');el.reportValidity();el.oninput=()=>el.setCustomValidity('')}
 }
 on({findEl:find,elem:z=>{cur=elements[z-1];update()},metric:m=>{k=m;draw()},pinEl:()=>{pin=pin?null:cur;update()},eInfo:()=>modal('周期表数据说明',`<div class="prose"><p>元素数据取自 <a href="https://pubchem.ncbi.nlm.nih.gov/periodic-table/" target="_blank" rel="noopener">PubChem Periodic Table ↗</a>。第一电离能由 eV 换算至 kJ·mol⁻¹。元素半径采用范德华半径，电负性为鲍林标度。缺值以“—”显示。</p><p>类别与分区是两种不同的视图。分区沿用教材的五区画法，镧系与锕系均标为 f 区，第 11、12 族单列为 ds 区。按电子层和能级顺序排列各项，不代表电子的填充次序。铹取 PubChem 的 5f¹⁴ 7s² 7p¹ 写法，教材附录周期表括号中给出另一种可能的排布 5f¹⁴ 6d¹ 7s²。重元素部分数据来自预测，中文生僻字可能需要新版系统字体。</p><p>教材侧重变化趋势，表中数值的定义和取整请与教材区分。</p>${ref(1,14)} ${ref(3,21)}</div>`)})
 draw()
}
