// Control inventory for slides. Use the very same public input events as the classroom.
(action) => {
 const $=q=>document.querySelector(q), all=q=>[...document.querySelectorAll(q)]
 const get=(d)=>d.getAttribute('aria-label')||''
 const text=el=>el?.textContent.trim().replace(/\s+/g,' ')||''
 const group=()=>all('.xb-options, .xb-slider, .rx3-option, .rx3-player, .x45-controls>div').filter(x=>!x.hidden)
 const shape=x=>{
  const range=x.querySelector('input[type=range]'), bs=[...x.querySelectorAll('[aria-pressed]')]
  const n=x.querySelector('[role=group]')||x
  if(range){
   return {name:get(range),cur:+range.value,lo:+range.min,hi:+range.max,step:range.step?+range.step:1,label:range.getAttribute('aria-valuetext')||text(x.querySelector('output,b')),player:x.classList.contains('rx3-player')}
  }
  const value=bs.findIndex(b=>b.getAttribute('aria-pressed')==='true')
  return {name:get(n)||text(x.querySelector('label,strong,.xb-title')),opts:bs.map(text),cur:value,label:text(bs[value])||'待判断',disabled:bs.map(b=>b.disabled)}
 }
 if(action==='reset')$('.exBody [data-xreset],.exBody [data-rx3="reset"],.exBody [data-reset]')?.click()
 if(Array.isArray(action))for(const [idx,n] of action){
  const g=group()[idx]
  if(!g)throw Error('未找到控件 '+idx+' '+location.hash)
  const r=g.querySelector('input[type=range]')
  if(r){r.value=n;r.dispatchEvent(new Event('input',{bubbles:true}));continue}
  const b=g.querySelectorAll('[aria-pressed]')[n]
  if(!b||b.disabled)throw Error('未找到选项 '+idx+'/'+n+' '+location.hash)
  b.click()
 }
 const info=group().map(shape)
 let explanation=text($('.xb-answer p, .rx3-hint p,.x45-note'))
 let caption=text($('.xb-source,.rx3-hint strong,.x45-caption'))
 const question=text($('.x45-q p:not(.x45-note), .xb-screen h2'))
 const locator=($('.xh-source,.xr-source')?.dataset.act||$('.x45[data-current-page]')?.dataset.currentPage)?.match(/^page:(\d+):(\d+)$/)
 const source=locator?'B'+(+locator[1]+1)+'-P'+locator[2]:''
 return {info,explanation,caption,question,source}
}

