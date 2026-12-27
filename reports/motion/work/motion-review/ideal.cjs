const fs=require('fs'),{raw,test,construct}=require('./paths.cjs')
const src=fs.readFileSync('work/motion-review/original/apparatus.js','utf8')
function proposed(space=90,end=.78,shrink=.70){
 const start=src.indexOf('  let step=ease(t/.48)')
 const stop=src.indexOf('  for(const {x,y,k,reactive}',start)
 const part=`  const step=ease(t/.48)
  // Keep the original order of surplus ions on each side. Alternate columns
  // turn on opposite semicircles, then close up after the labels have passed.
  // These are paths for legible bookkeeping, not molecular dynamics.
  const turn=Math.PI*ease((t-.48)/${(end-.48).toFixed(2)})
  const spacing=${space}-(${space}-49)*ease((t-${shrink})/${(.995-shrink).toFixed(3)})
  $('#mixLabels').innerHTML=t===0?text(215,36,'AgNO₃ 溶液')+text(570,36,'NaCl 溶液')+'<line x1="395" y1="50" x2="395" y2="378" stroke="#8cb5c9" stroke-width="4"/>':text(395,36,t<.48?'溶液混合 · 示意':t===1?'沉淀形成 · 上层仍含可溶离子':'Ag⁺ 与 Cl⁻ 进入晶格')
  for(let k=0;k<4;k++){
   const n=k<2?left:right
   for(let j=0;j<n;j++){
    const reactive=k===0||k===3,rank=k===0?j-(left-amount):j
    let x=99+355*(k>=2)+57*j,y=[205,110,110,267][k]
    if(reactive&&rank>=0&&rank<amount){
     const sign=k===0?-1:1
     const z=ease((t-.48-.015*rank)/.46)
     const radius=31-6.5*z,angle=rank%2?turn:0
     const tx=395+(rank-(amount-1)/2)*spacing+sign*radius*Math.sin(angle)
     const ty=236+79.5*z+sign*radius*Math.cos(angle)
     x+=(tx-x)*step;y+=(ty-y)*step
     if(k===0&&z>=.99999)settled++
    }else{
     const tx=[96+54*j,110+59*j,445+59*j,694-54*(right-1-j)][k]
     x+=(tx-x)*step;y+=((reactive?180:101)-y)*step
    }
    tokens.push({x,y,k,reactive})
   }
  }
`
 return src.slice(0,start)+part+src.slice(stop)
}
const draw=p=>p.split('export function precip')[1].split('function draw(){')[1].split('function reset()')[0].trimEnd().slice(0,-1)
if(require.main===module){
 for(const params of [[90,.78,.7],[84,.8,.68],[80,.82,.68],[86,.8,.72]]){
   const p=proposed(...params);console.log(params,test(draw(p),168,true));console.log(test(draw(p),720))
 }
}
module.exports={proposed,draw}
