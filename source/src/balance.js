import elements from './elements.json'
const fail=m=>{throw new Error(m)}
const symbols=new Set(elements.map(e=>e.s))
const isotopeMasses={H:[1,2,3],He:[3,4],Li:[6,7],B:[10,11],C:[12,13,14],N:[14,15],O:[16,17,18],F:[18,19],Na:[22,23,24],Mg:[24,25,26],Si:[28,29,30],P:[31,32,33],S:[32,33,34,35,36],Cl:[35,36,37],K:[39,40,41],Ca:[40,42,43,44,45,46,48],Fe:[54,56,57,58,59],Co:[59,60],Cu:[63,64,65],Br:[79,81],I:[123,125,127,131],U:[234,235,238]}
const superscript=d=>String(d).replace(/\d/g,d=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[d])
function gcd(a,b){a=a<0n?-a:a;b=b<0n?-b:b;while(b)[a,b]=[b,a%b];return a||1n}
const rat=(n,d=1n)=>{if(d===0n)fail('出现无效系数');let g=gcd(n,d)*(d<0n?-1n:1n);return [n/g,d/g]}
const mul=([a,b],[c,d])=>rat(a*c,b*d)
const sub=([a,b],[c,d])=>rat(a*d-c*b,b*d)
function parseFormula(s){
 if(s.length>80||!s)fail('请缩短或补全化学式')
 let out={},charge=0
 let phase=s.match(/(\((?:s|g|l|aq)\)|↑|↓)$/)?.[1]||''
 s=s.slice(0,s.length-phase.length)
 if(phase&&/(?:\((?:s|g|l|aq)\)|↑|↓)$/.test(s))fail('每种物质请只标一个状态或箭头，例如 CO2(g) 或 CO2↑。')
 let ion=s.match(/\^(\d{0,2})([+-])$/)
 if(ion){if(ion[1].startsWith('0'))fail('请检查离子电荷');charge=(ion[1]?+ion[1]:1)*(ion[2]=='+'?1:-1);if(!charge)fail('请检查离子电荷');s=s.slice(0,-ion[0].length)}
 const formula=s
 if(s==='e'&&charge===-1&&!phase)return {formula,phase,charge,out}
 function put(o,k,x){let total=(o[k]||0)+x;if(!Number.isSafeInteger(total)||total>100000)fail('原子个数超出教学范围');o[k]=total}
 if(/[+\-^]/.test(s))fail('离子电荷请写成 Fe^3+ 或 SO4^2-，物质之间用 + 分隔。')
 for(let [idx,frag] of s.split('·').entries()){
  let i=0
  function number(){let n=frag.slice(i).match(/^\d+/)?.[0];if(!n)return 1;if(n[0]==='0'||n.length>4)fail('请检查化学式下标');i+=n.length;return +n}
  function read(close='',depth=0){
   let res={};if(depth>6)fail('括号层数过多')
   while(i<frag.length&&frag[i]!==close){
    if(frag[i]==='('||frag[i]==='['){let next=frag[i++]==='('?')':']';let child=read(next,depth+1),n=number();for(let k of Object.keys(child))put(res,k,child[k]*n)}
    else{
     const mass=frag.slice(i).match(/^\{([1-9]\d{0,2})\}/)
     if(mass)i+=mass[0].length
     let k=frag.slice(i).match(/^[A-Z][a-z]?/)?.[0]
     if(!mass&&(k==='D'||k==='T')){i++;put(res,k==='D'?'²H':'³H',number());continue}
     if(!k||!symbols.has(k))fail('无法识别「'+frag+'」中的元素或符号。请检查大小写、下标和括号。')
     i+=k.length
     if(mass){
      if(!isotopeMasses[k]?.includes(+mass[1]))fail('暂不支持核素 '+superscript(mass[1])+k+'。请核对元素和质量数。')
      k=superscript(mass[1])+k
     }
     put(res,k,number())
    }
   }
   if(close&&frag[i++]!==close)fail('请配对括号')
   if(!Object.keys(res).length)fail('化学式不完整')
   return res
  }
  let m=idx?number():1
  for(const [k,n] of Object.entries(read()))put(out,k,n*m)
 }
 return {formula,phase,charge,out}
}
export function prettySpecies({formula,phase,charge}){
 let s=formula.split('·').map((f,i)=>{
 let lead=(i?f.match(/^\d+/)?.[0]:'')||''
 return lead+f.slice(lead.length).replace(/\{(\d+)\}|\d/g,(d,m)=>m?superscript(m):'₀₁₂₃₄₅₆₇₈₉'[d])
 }).join('·')
 if(charge)s+=(Math.abs(charge)>1?String(Math.abs(charge)).replace(/\d/g,d=>'⁰¹²³⁴⁵⁶⁷⁸⁹'[d]):'')+(charge>0?'⁺':'⁻')
 return s+phase
}
function parseReaction(input){
 if(input.length>340)fail('方程式过长')
 let raw=input.trim().replace(/\s+/g,'')
 if(/[{}｛｝]/.test(raw))fail('标记核素请用 ¹⁸O 或 ^18O。')
 if(/(?<![A-Za-z)\]0-9₀-₉])[₀-₉]/.test(raw))fail('下标应紧跟元素或括号，系数请用普通数字。')
 raw=raw.replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]*[⁺⁻]/g,v=>'^'+v.normalize('NFKC'))
   .replace(/[⁰¹²³⁴⁵⁶⁷⁸⁹]+(?=[A-Z])/g,v=>'{'+v.normalize('NFKC')+'}')
   .replace(/\^([1-9]\d{0,2})(?=[A-Z])/g,'{$1}')
 if(/[⁰¹²³⁴⁵⁶⁷⁸⁹]/.test(raw))fail('质量数写在元素左上角，电荷写在右上角，例如 ¹⁸O、Fe³⁺。')
 let plain=raw.normalize('NFKC').replace(/[−–]/g,'-').replace(/[∙.]/g,'·').replace(/\s+/g,'').replace(/<=>|<->|⇄/g,'⇌')
 if(/[@~]/.test(plain))fail('离子电荷请用 ^+、^- 或 ^2+ 等形式')
 plain=plain.replace(/\^(\d*)-/g,'^$1~').replace(/-+>|=>|=/g,'→').replace(/~/g,'-')
 const sides=plain.split(/[→⇌]/)
 if(sides.length!==2||!sides.every(Boolean))fail('用 =、→ 或 ⇌ 分开反应物和生成物。')
 let arrow=plain.includes('⇌')?'⇌':'→'
 const given=[]
 let parts=sides.map(t=>t.replace(/\^(\d*)\+/g,'^$1@').split('+').map(s=>{
  if(/^0/.test(s))fail('原有的系数请用正整数')
  const multiple=s.match(/^\d+/)?.[0]||'1'
  if(multiple.length>5)fail('系数请用 1 至 99999 的整数')
  given.push(Number(multiple))
  return parseFormula(s.replace('@','+').replace(/^\d+/,''))
 }))
 let all=parts.flat(),n=all.length,cut=parts[0].length
 if(n>16)fail('每条方程式最多支持 16 项')
 if(all.some(x=>x.phase&&['↑','↓'].includes(x.phase)&&all.indexOf(x)<cut))fail('气体和沉淀箭头请标在生成物一侧。')
 let names=new Set(all.flatMap(x=>Object.keys(x.out)))
 if(!names.size)fail('请至少输入一种物质')
 if(all.some(x=>x.charge))names.add('电荷')
 let rows=[...names].map(name=>({name,raw:all.map(x=>name==='电荷'?x.charge:(x.out[name]||0))}))
 const strings=all.map(prettySpecies)
 const net=new Map()
 strings.forEach((key,i)=>net.set(key,(net.get(key)||0)+(i<cut?-given[i]:given[i])))
 if(Array.from(net.values()).every(x=>!x))fail('两侧没有净变化，请核实反应物与生成物。')
 return {all,cut,rows,arrow,strings,given}
}
function totals(parsed,coeffs){
 const {all,cut,rows,arrow,strings}=parsed
 for(let r of rows){
  r.count=r.raw.map((v,j)=>v*coeffs[j])
  r.left=r.count.slice(0,cut).reduce((x,y)=>x+y,0)
  r.right=r.count.slice(cut).reduce((x,y)=>x+y,0)
 }
 const joined=c=>strings.map((s,i)=>(i===0?'':i===cut?' '+arrow+' ':' + ')+(c[i]>1?c[i]:'')+s).join('')
 return {all,strings,coeffs,cut,rows,arrow,result:joined(coeffs),bare:joined([])}
}
// Audit the supplied coefficients before any solver or normalization runs.
export function checkWritten(input){
 const parsed=parseReaction(input)
 const calc=totals(parsed,parsed.given)
 return {...calc,issues:calc.rows.filter(r=>r.left!==r.right).map(r=>r.name)}
}
export function balance(input){
 const parsed=parseReaction(input),{all,cut,rows}=parsed,n=all.length
 if(n===2&&parsed.strings[0]===parsed.strings[1])fail('两侧物质相同，无法给出净反应。')
 for(let {name,raw} of rows)if(name!=='电荷'&&(!raw.slice(0,cut).some(Boolean)||!raw.slice(cut).some(Boolean)))fail(name+' 只出现在一侧，请检查是否漏写物质或同位素标记。')
 let a=rows.map(r=>r.raw.map((x,i)=>rat(BigInt(i<cut?x:-x)))),piv=[]
 for(let j=0;j<n;j++){
  let i=piv.length,k=a.findIndex((row,t)=>t>=i&&row[j][0]!==0n)
  if(k<0)continue
  ;[a[k],a[i]]=[a[i],a[k]]
  const inv=[a[i][j][1],a[i][j][0]];a[i]=a[i].map(v=>mul(v,inv))
  for(let t=0;t<a.length;t++)if(t!==i){const f=a[t][j];a[t]=a[t].map((v,h)=>sub(v,mul(f,a[i][h])))}
  piv.push(j)
 }
 if(piv.length===n)fail('不能同时满足原子与电荷守恒，请检查物质和离子电荷。')
 if(piv.length!==n-1)fail('比例不唯一。可去掉两侧相同的物质、拆开独立反应，或先写分子式确定各离子的比例。')
 const free=all.findIndex((_,i)=>!piv.includes(i))
 const vec=all.map((_,i)=>i===free?rat(1n):mul(rat(-1n),a[piv.indexOf(i)][free]))
 let l=vec.reduce((s,[,b])=>s*b/gcd(s,b),1n)
 const nums=vec.map(([x,y])=>x*l/y)
 let g=nums.reduce(gcd)
 if(nums.some(t=>t<=0n))fail('没有全为正数的配平比例，请检查各物质所在一侧。')
 if(nums.some(t=>t/g>99999n))fail('系数超出教学显示范围')
 let coeffs=nums.map(t=>Number(t/g))
 const calc=totals(parsed,coeffs)
 if(calc.rows.some(r=>r.left!==r.right))fail('守恒复核失败')
 return calc
}
export const samples=[
 ['铁与氯气','Fe + Cl2 = FeCl3','点燃，氯气充足','Fe　0 → +3　共失去 6e⁻','Cl　0 → −1　共得到 6e⁻','还原剂 Fe，氧化剂 Cl₂。2 个 Fe 原子与 3 个 Cl₂ 分子共转移 6 个电子。',[0,17]],
 ['铜锌原电池','Zn + Cu^2+ = Zn^2+ + Cu','锌与含 Cu²⁺ 的溶液反应','Zn　0 → +2　失去 2e⁻','Cu　+2 → 0　得到 2e⁻','锌是还原剂，铜离子是氧化剂。原电池将两半反应分开。',[2,15]],
 ['铁与铁离子','Fe + Fe^3+ = Fe^2+','水溶液中','Fe　0 → +2　失去 2e⁻','Fe　+3 → +2　共得到 2e⁻','单质铁是还原剂，Fe³⁺ 是氧化剂。两种价态的铁都转化为 Fe²⁺。',[0,88]],
 ['氢氧化亚铁氧化','Fe(OH)2 + O2 + H2O = Fe(OH)3','潮湿、有氧条件','Fe　+2 → +3　共失去 4e⁻','O　0 → −2　共得到 4e⁻','Fe(OH)₂ 是还原剂，O₂ 是氧化剂。水中的氧保持 −2 价。',[0,91]],
 ['合成氨','N2 + H2 ⇌ NH3','工业条件为高温、高压和催化剂','H　0 → +1　共失去 6e⁻','N　0 → −3　共得到 6e⁻','按正向反应，氢气是还原剂，氮气是氧化剂。系数给出反应比例，不能据此认定完全转化。',[2,84]],
 ['甲烷燃烧','CH4 + O2 = CO2 + H2O','点燃，氧气充足','C　−4 → +4　失去 8e⁻','O　0 → −2　共得到 8e⁻','甲烷是还原剂，氧气是氧化剂。电子数按最简方程式中化合价的形式变化计算。',[1,94]],
 ['银离子沉淀','Ag^+ + Cl^- = AgCl↓','两种溶液混合，离子积超过溶度积','','','生成难溶物，各元素化合价不变。',[0,61]],
 ['中和反应','H^+ + OH^- = H2O','强酸与强碱的稀溶液','','','酸碱中和时氢离子与氢氧根离子生成水，化合价没有改变。',[0,61]],
 ['铜离子沉淀','Cu^2+ + OH^- = Cu(OH)2↓','稀硫酸铜与适量氢氧化钠溶液混合','','','每个 Cu²⁺ 需要两个 OH⁻，生成难溶的蓝色氢氧化铜。',[0,58]],
 ['碳酸盐与酸','CO3^2- + H^+ = CO2↑ + H2O','强酸足量','','','若强酸不足，产物可能包含 HCO₃⁻，须根据题意另列方程式。',[0,58]],
 ['乙醇催化氧化','CH3CH2OH + O2 = CH3CHO + H2O','铜或银催化，加热','醇羟基所连 C　−1 → +1　共失去 4e⁻','O　0 → −2　共得到 4e⁻','乙醇是还原剂，氧气是氧化剂。只比较反应前后变价的碳。',[1,110]],
 ['乙酸与乙醇','CH3COOH + CH3CH2OH ⇌ CH3COOCH2CH3 + H2O','浓硫酸催化，加热','','','可逆的酯化反应。反应前后相应原子的化合价不变。',[1,113]],
 ['酯化中的氧示踪','CH3COOH + CH3CH2¹⁸OH ⇌ CH3CO¹⁸OCH2CH3 + H2O','浓硫酸催化，加热，乙醇羟基中的氧用 ¹⁸O 标记','','','按教材示踪结果，乙醇中的氧保留在酯中。¹⁸O 是稳定同位素。只靠守恒无法确定氧的去向，需要实验判断。',[4,64]],
 ['锌极半反应','Zn = Zn^2+ + e^-','铜锌原电池放电，锌片为负极','Zn　0 → +2　失去 2e⁻','','电子经外电路流向正极。右侧 Zn²⁺ 和两个电子所带电荷的代数和为零。',[2,14]],
 ['铜极半反应','Cu^2+ + e^- = Cu','铜锌原电池放电，铜片为正极','','Cu　+2 → 0　得到 2e⁻','Cu²⁺ 在正极得到电子，铜在电极表面析出。两个半反应相加时要消去电子。',[2,14]],
 ['硫酸根离子检验','Ba^2+ + SO4^2- = BaSO4↓','先用稀盐酸排除干扰，再用氯化钡溶液检验','','','生成白色硫酸钡沉淀。此处只列出生成硫酸钡的净离子方程式。',[0,61]],
 ['硫酸与氢氧化钡','H2SO4 + Ba(OH)2 = BaSO4↓ + H2O','稀硫酸与氢氧化钡溶液恰好完全反应','','','同时生成硫酸钡沉淀和水。应按反应物的组成关联沉淀和中和这两个过程，只列离子方程式的原子和电荷守恒条件，无法限定这两个过程的比例。',[0,58]]
]
