// Rank the indicated side of a textbook conversion. An occurrence in
// conditions (e.g. ethanol solvent) never counts as a product.
import {canonical} from './lexicon'
export function transferQuery(input){
 const source=canonical(input).slice(0,5000)
 const match=source.match(/^([^\s,，、;；]{1,45})[\s,，、;；]+((?:催化)?(?:氧化|还原|水解|消去|取代|加成|加氢|脱水|酯化|加聚|缩聚|缩合|脱羧|中和|酯交换|分解|裂化|置换)(?:反应)?)[\s,，、;；]+([^\s,，、;；]{1,45})[。?？]?$/)
 if(match)return [match[1]+match[2],match[3].replace(/[。?？]+$/,''),true]
 const t=source.replace(/\s/g,'')
 const pair=t.split(/(?:转化为|转化成|转变为|转变成|转为|制取|制得|制成|制备|得到|生成|合成出|变成|→|⟶|->|=>|到|制)/)
 if(pair.length!==2||!pair[0]||!pair[1]||/^(?:作|备课)/.test(pair[1]))return
 return pair
}
export function transferScore(reaction,pair){
 if(!reaction||!pair)return 0
 let [left,right,exact]=pair
 const method=left.match(/(?:通过|经|发生|的)?(?:催化)?(氧化|还原|水解|消去|取代|加成|加氢|脱水|酯化|加聚|缩聚|缩合|脱羧|中和|酯交换|分解|裂化|置换)(?:反应)?(?:后)?$/)
 if(method){
  if(!reaction.type.includes(method[1])&&!(method[1]==='加氢'&&reaction.type.includes('加成'))&&!(method[1]==='脱水'&&reaction.type==='消去'))return 0
  left=left.slice(0,-method[0].length)
 }
 const matches=(part,isRight)=>[part.name,part.label,part.formula].some(word=>{
  if(!word)return false
  const value=canonical(word).replace(/\s/g,'')
  if(exact)return (isRight?right:left)===value
  if(!isRight)return left.endsWith(value)
  if(!right.startsWith(value))return false
  return !/^(?:溶液|作溶剂|钠|钾|酯|醚|胺|氧化物|[a-z0-9])/i.test(right.slice(value.length))
 })
 const substrate=reaction.reactants.some(t=>matches(t,false)),group=reaction.group==='卤代烃'&&(exact?left==='卤代烃':left.endsWith('卤代烃'))
 if(!substrate&&!group||!reaction.products.some(t=>matches(t,true)))return 0
 return substrate?2:1
}
