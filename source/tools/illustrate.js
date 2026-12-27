// Retain the application's own generated vector geometry. No code, network paths,
// CSS dependencies or interaction handlers travel in the exported still.
async ({name,id,scale=3})=>{
 const $=q=>document.querySelector(q),all=q=>Array.from(document.querySelectorAll(q))
 const node=$('.xb-board>svg,.rx3-drawing>svg,.x45-figure>svg,.stageD>.titrGraph,.stageD>.dChart,.stageD>svg.device')
 if(!node)throw Error('No SVG for '+id)
 const ns='http://www.w3.org/2000/svg',family='"Microsoft YaHei","Noto Sans CJK SC","Segoe UI",sans-serif'
 const picture=node.cloneNode(true)
 const {width:w,height:h}=node.viewBox.baseVal
 const pad=20,width=w+pad*2
 let bounds=node.getBBox(),lo=Math.min(0,bounds.y-3),hi=Math.max(h,bounds.y+bounds.height+3)
 const $e=(parent,kind,attrs,text)=>{
  const x=document.createElementNS(ns,kind)
  for(let k in attrs)x.setAttribute(k,attrs[k])
  if(text)x.textContent=text
  parent.appendChild(x);return x
 }
 const svg=document.createElementNS(ns,'svg')
 svg.setAttribute('font-family',family)
 const ctx=document.createElement('canvas').getContext('2d')
 const forPrint=s=>s.trim()
  .replace('点选本行查看','待分析')
  .replace('点击这一行继续分析','这一步如何分析？')
  .replace('先解释图示，再切换到“现代例子”。','这项发现有哪些现代应用？')
  .replace('浅绿色是新接入的甲基，点击任一编号碳原子可换位。','浅绿色表示新接入的甲基。')
  .replace('切换水的物态，','水的物态不同，')
  .replace('点选右侧任意配离子','对照配离子的组成和构型')
  .replace('点选位置或算式','找出各位置对晶胞的贡献')
  .replace('可旋转或点选正面多边形','观察正面的多边形')
  .replace('点按峰区查看局部示意','对照峰区与局部示意')
  .replace('点选浅色区域核对边界','观察浅色区域的边界')
  .replace('点选含氢的碳，绿色框标出等效位置','绿色框标出等效位置')
  .replace('点击环上 2 至 6 号碳切换位置','比较环上 2 至 6 号碳的位置')
  .replace('选择原样、反应后的水相或离子对照','比较原样、反应后的水相或离子对照')
  .replace('点击右侧候选式逐个检查','逐一检查候选式')
  .replace('对照表 3-3-1，点选英文简称','对照表 3-3-1 与英文简称')
  .replace('点选下面三栏，核对结构式中的位置','对照下方各栏与结构式中的位置')
 const txt=(x,y,s,size,weight,color,max=width-2*pad)=>{
  s=forPrint(s)
  ctx.font=weight+' '+size+'px '+family
  size=Math.min(size,+(size*max/Math.max(1,ctx.measureText(s).width)).toFixed(2))
  const block=$e(svg,'text',{x,y,'font-size':size,'text-anchor':'middle','font-weight':weight,fill:color})
  let dy=0
  for(const part of s.split(/([_^]\([^()]+\))/)){
   if(!part)continue
   const up=part.startsWith('^('),tag=up||part.startsWith('_(')
   const offset=tag?size*(up?-.38:.26):0
   if(tag||dy)$e(block,'tspan',{dy:offset-dy,'font-size':tag?size*.73:size},tag?part.slice(2,-1):part)
   else block.appendChild(document.createTextNode(part))
   dy=offset
  }
  return block
 }
 const label=node=>{
  if(!node)return ''
  const el=node.cloneNode(true)
  el.querySelectorAll('svg').forEach(x=>x.remove())
  for(const t of el.querySelectorAll('sub,sup')){
   const up=t.localName==='sup'
   const s=t.textContent.replace(/[0-9.+-]/g,n=>(up?'⁰¹²³⁴⁵⁶⁷⁸⁹·⁺⁻':'₀₁₂₃₄₅₆₇₈₉·₊₋')['0123456789.+-'.indexOf(n)])
   t.replaceWith(/[^0-9+-]/.test(t.textContent)?(up?'^':'_')+'('+t.textContent+')':s)
  }
  return el.textContent.trim().replace(/\s+/g,' ')
 }
 let title=label($('.xb-screen h2,.rx3-equ strong,.x45-heading h2'))||name
 let sub=label($('.rx3-equ span,.x45-heading span'))
 if(id==='demos/balance')sub='700 K　10 bar　初始投料 n(N₂) ∶ n(H₂) = 1 ∶ 3　　绿色为未加催化剂，橙色为加入催化剂'
 if(id==='demos/ph')sub='25 ℃　25.00 mL 盐酸（0.0940 mol·L⁻¹）　以 0.1000 mol·L⁻¹ NaOH 溶液滴定'
 if(id==='demos/ions')sub='微观示意　·　Ag⁺ + Cl⁻ → AgCl↓　·　每个符号代表等物质的量'
 if(id.startsWith('demos/cell'))sub='微观示意　·　粒子标记迁移方向，数量与时间未按实际比例绘制'
 const stats=all('.xb-metrics>div,.rx3-numbers>div,.x45-stat>div').map(d=>[label(d.querySelector('span')),label(d.querySelector('strong,b'))])
 let m=stats.length
 const head=sub?76:48,foot=m?84:12
 const height=Math.ceil(head+hi-lo+foot)
 svg.setAttribute('width',width*2);svg.setAttribute('height',height*2)
 svg.setAttribute('viewBox',[0,0,width,height].join(' '))
 $e(svg,'rect',{width,height,fill:'#fff'})
 txt(width/2,31,title,23,650,'#18344d')
 if(sub)txt(width/2,59,sub,17,450,'#405971')
 const root=$e(svg,'g',{transform:'translate('+pad+' '+(head-lo)+')'})
 const raw=$e(root,'g',{})
 while(picture.firstChild)raw.appendChild(picture.firstChild)
 for(const c of raw.querySelectorAll('*')){
  const tag=c.localName
  if(tag==='text'&&c.childElementCount===0)c.textContent=forPrint(c.textContent)
  if(['script','animate','animateTransform','foreignObject','style','image','a','set'].includes(tag)){c.remove();continue}
  for(const attr of [...c.attributes]){
   if(/^(data-|on|role|class|aria-|tabindex|cursor|focusable)/i.test(attr.name))c.removeAttribute(attr.name)
   else if(attr.name==='style'){
    for(const k of ['fill','stroke','font-size','opacity','font-weight','stroke-width','visibility','display','stroke-dashoffset','stroke-dasharray']){
     if(c.style[k]&&!c.style[k].includes('var('))c.setAttribute(k,c.style[k])
    }
    c.removeAttribute('style')
   }
  }
 }
 if(m){
  const top=height-72
  $e(svg,'path',{d:'M22 '+top+' H'+(width-22),stroke:'#d6e4ea',fill:'none'})
  stats.forEach(([title,value],i)=>{
   const cx=pad+(i+.5)*w/m
   if(i)$e(svg,'path',{d:'M'+(pad+w*i/m)+' '+(top+12)+' v44',stroke:'#d6e4ea'})
   txt(cx,top+24,title,16,450,'#4a6172',w/m-13)
   txt(cx,top+51,value,21,650,i?'#233c55':'#067965',w/m-13)
  })
 }
 const svgText=new XMLSerializer().serializeToString(svg)
 const uri=URL.createObjectURL(new Blob([svgText],{type:'image/svg+xml'}))
 const img=new Image();img.src=uri
 try{await img.decode()}finally{URL.revokeObjectURL(uri)}
 const output=document.createElement('canvas')
 output.width=Math.round(width*scale);output.height=Math.round(height*scale)
 output.getContext('2d').drawImage(img,0,0,output.width,output.height)
 return {vector:svgText,img:output.toDataURL('image/webp',.965).split(',')[1],bounds:[bounds.x,bounds.y,bounds.x+bounds.width-w,bounds.y+bounds.height-h],minFont:Math.min(...[...svg.querySelectorAll('text')].map(k=>Number(k.getAttribute('font-size'))||99)),title,sub,stats}
}
