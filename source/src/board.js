import {$,$$,btn,ic,on,modal,seg,ref,copy,esc,go} from './core'
import {samples,balance,checkWritten} from './balance'
import './board.css'
export function board(init='0'){
 let idx=Number(init),stage=0,raw='',example,calc,error
 const labels=['骨架','配平','核对守恒','反应分析']
 $('main').innerHTML=`<div class="boardEntry row gap wrap"><h1>智能黑板</h1><input class="flex" id="eq" aria-label="输入方程式" maxlength="340" autocapitalize="off" spellcheck="false" autocomplete="off" placeholder="例如 Al + O2 = Al2O3"><div class="row gapSmall">${btn('bHelp','CircleHelp','输入说明')}${btn('bCheck','ShieldCheck','核对原式')}${btn('solve','Combine','配平','primary')}</div></div>
 <div class="split boardSplit"><div class="black col"><div class="row between wrap gap"><div id="steps"></div><div class="row gapSmall">${btn('ink','PenLine','批注','ghost')}${btn('copyEq','Copy','','ghost','复制当前方程式')}</div></div>
 <div class="flex col scroll blackInner"></div><div class="row between wrap gapSmall boardFoot"></div></div>
 <aside class="panel col"><div class="row between boardSide"><h2>常用反应</h2><small>点选后逐步讲解</small></div><div class="eqList scroll flex">${samples.map((x,i)=>`<button data-act="useEq:${i}"><b>${x[0]}</b><span>${balance(x[1]).bare}</span></button>`).join('')}</div></aside></div>`
 const input=$('#eq')
 function solve(start){
  raw=input.value.trim();stage=start;error='';example=null;calc=null
  try{
   calc=start===4?checkWritten(raw):balance(raw)
   idx=samples.findIndex(x=>balance(x[1]).bare===calc.bare)
   example=samples[idx]
  }catch(e){error=e.message;idx=-1}
  draw()
 }
 function use(k){input.value=(samples[k]||samples[0])[1];solve(0);let b=$('.eqList .active');if(b)b.scrollIntoView({block:'nearest'})}
 function draw(){
  $$('.eqList button').forEach((b,i)=>b.classList.toggle('active',i===idx))
  const checking=stage===4&&!error
  $('.blackInner').classList.toggle('written',checking)
  $('#steps').innerHTML=error?'':checking?'<b class="row gapSmall">'+ic('ShieldCheck')+'核对原式　·　保留输入系数</b>':seg(labels.slice(0,example?4:3).map((t,i)=>[i,t]),stage,'bstep')
  $('main').dataset.visual=example&&!checking?'board/'+idx:''
  const foot=$('.boardFoot')
  $('.blackInner').innerHTML=error?`<div class="err"><h2>请检查输入</h2><p>${esc(error)}</p>${btn('bHelp','CircleHelp','查看写法','ghost')}</div>`:`
   <p class="condition">${esc(checking?(calc.issues.length?'未守恒　'+calc.issues.join('、'):'元素与总电荷守恒　·　还需核对条件和产物'):example?example[0]+'　·　'+example[2]:'自定义方程式　·　仅核对计量关系，反应条件与可行性须另行判断')}</p>
   <div class="bigEq" style="--chars:${Math.max(12,calc.result.length)}">${calc.strings.map((x,i)=>`<span>${i===0?'':i===calc.cut?'<i>'+calc.arrow+'</i>':'<i>+</i>'}${stage&&calc.coeffs[i]>1?'<b>'+calc.coeffs[i]+'</b>':''}${esc(x)}</span>`).join('')}</div>
   ${stage===0?'<p class="chalkTip">哪些元素在两侧的原子数不同？试着只调整化学计量数。</p>':stage===1?`<p class="chalkTip">最简整数比　<b>${calc.coeffs.join(' ∶ ')}</b></p><p class="chalkNote">按各元素分别列守恒关系${calc.rows.some(x=>x.name==='电荷')?'，再列电荷守恒关系':''}，取互质正整数解。</p>`:(stage===2||checking)?`
   <table class="chkTable"><thead><tr><th>核对项</th><th>左侧合计</th><th>右侧合计</th><th>结果</th></tr></thead><tbody>${calc.rows.map(r=>`<tr class="${r.left!==r.right?'mismatch':''}"><td>${esc(r.name)}</td><td>${summed(r.count.slice(0,calc.cut),r.left)}</td><td>${summed(r.count.slice(calc.cut),r.right)}</td><td>${r.left===r.right?ic('Check')+' 守恒':ic('CircleAlert')+' 相差 '+Math.abs(r.left-r.right)}</td></tr>`).join('')}</tbody></table>`:`
   <div class="bAnalysis">${example[3]||example[4]?[3,4].filter(i=>example[i]).map(i=>'<div><strong>'+(i===3?'氧化':'还原')+'</strong> '+example[i]+'</div>').join(''):'<div>各元素的化合价均不变</div>'}<p>${example[5]}</p></div>`}
  `
  if(checking){
   foot.innerHTML='<span class="writtenHint">只核对计量关系。守恒不能证明反应可行。</span>'+btn('solve','Combine','按骨架配平','primary')
   return
  }
  foot.innerHTML=`${example?ref(...example[6]):'<span></span>'}<div class="row gapSmall">${stage>0&&!error?btn('bstep:'+(stage-1),'ChevronLeft','上一步','ghost'):''}${error?'':stage===(example?3:2)?btn('bstep:0','RotateCcw','重新讲解','primary'):btn('bstep:'+(stage+1),'ChevronRight',labels[stage+1],'primary')}</div>`
 }
 function summed(a,s){let t=a.filter(v=>v!==0);return t.length>1?t.map(v=>v<0?'('+v+')':v).join(' + ')+' = '+s:s}
 function update(){if(raw!==input.value){$('main').dataset.visual='';$('.blackInner').innerHTML='<p class="chalkTip">「核对原式」保留系数，按「配平」或回车键重新计算。</p>';$('#steps').innerHTML='';$('.boardFoot').innerHTML='';calc=null;$$('.eqList button').forEach(x=>x.classList.remove('active'))}else solve(0)}
 input.oninput=update;input.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing)solve(1)}
 on({bCheck:()=>solve(4),bstep:s=>{stage=+s;draw()},solve:()=>solve(1),useEq:k=>use(+k),copyEq:()=>copy(calc?(stage?calc.result:calc.bare):input.value),bHelp:()=>modal('怎样输入方程式',`
 <div class="prose"><p>用英文大小写输入元素符号，以 + 连接物质，用 =、→ 或 ⇌ 分隔两侧。点「核对原式」保留系数并逐项比较，点「配平」则按骨架重新求最简整数比。</p>
 <h3>分子、离子和结晶水</h3><p>Al + O2 = Al2O3<br>Fe^3+ + OH^- = Fe(OH)3↓<br>Zn = Zn^2+ + e^-<br>CuSO4·5H2O = CuSO4 + H2O</p>
 <p>请用 ^ 标电荷，也可以直接粘贴规范上下标。气态、液态、固态和水溶液标记写为 (g)、(l)、(s)、(aq)。条件应另写在批注中。</p>
 <h3>同位素示踪</h3><p>质量数写在元素左上角，例如 ¹⁸O 或 ^18O。可试 H₂¹⁸O → H₂ + ¹⁸O₂。支持常见核素，D、T 分别按 ²H、³H 统计。标记原子与未标记原子分别守恒，不能凭配平判定迁移途径。</p>
 <h3>计算边界</h3><p>本地按元素和电荷守恒求唯一比例。不会预测产物，也不能确认给定分子式是否存在。若比例不唯一，会提示补充条件。「反应分析」只对内置例题开放。</p></div>`)})
 use(idx)
}
