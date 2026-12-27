import groups from './vocabulary.json'
import elements from './elements.json'
const known=[...groups,...elements.map(e=>[e.s,e.n])]
const alt=new Map(),lower=new Map()
const roman=/^[a-zA-Z][A-Za-z0-9]*$/
const symbolSeq=/^(?:[A-Z][a-z]?\d*)+$/
for(const group of known)for(const word of group){
 alt.set(word,group)
 if(roman.test(word)){
  const k=word.toLowerCase()
  if(lower.has(k)&&lower.get(k)!==word)lower.set(k,'')
  else lower.set(k,word)
 }
}
export const canonical=s=>String(s??'').trim().normalize('NFKC').replace(/[\uFEFF\u200B]/g,'').replace(/[−—－]/g,'-').replace(/\^(?=\d{0,2}[+-])/g,'')
export function asSymbol(s){
 const k=canonical(s)
 const w=alt.has(k)?k:lower.get(k.toLowerCase())||k
 return symbolSeq.test(w)?w:''
}
export function equivalents(s){
 const k=canonical(s)
 const key=alt.has(k)?k:lower.get(k.toLowerCase())
 return alt.get(key)||[]
}
export function keyFor(s){
 const k=canonical(s)
 const sym=asSymbol(k)
 return sym?'~'+sym+'~':k.replace(/\s/g,'').toLowerCase()
}
export const indexWords=s=>canonical(s).replace(/\s/g,'').toLowerCase()+'|'+(canonical(s).match(/[A-Za-z][A-Za-z0-9]*/g)||[]).map(w=>'~'+w+'~').join('')
export const containsWord=(s,t)=>{
 const w=keyFor(t)
 if(!w)return true
 const idx=indexWords(s)
 return idx.includes(w)||equivalents(t).some(k=>k.length>1&&idx.includes(keyFor(k)))
}
