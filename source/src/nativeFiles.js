// Local, read-only inspection of the model3d parts on actual slides. Read only
// the directory, the required OOXML parts and the referenced model bytes.
// Do not instantiate scripts, textures, external targets or unverified GLB.
const Mb=1048576
const text=new TextDecoder('utf-8',{fatal:true})
function check(p,msg='文件内容不完整。请从原文件重新导出。'){if(!p)throw new Error(msg)}
const crcLut=Uint32Array.from({length:256},(_,c)=>{
 for(let k=0;k<8;k++)c=c&1?(c>>>1)^0xedb88320:c>>>1
 return c
})
function crc32(bytes){
 let crc=-1
 for(const b of bytes)crc=(crc>>>8)^crcLut[(crc^b)&255]
 return ~crc>>>0
}
const view=b=>new DataView(b.buffer,b.byteOffset,b.byteLength)
const u16=(d,p)=>d.getUint16(p,true),u32=(d,p)=>d.getUint32(p,true)
const limits='课件超出本机检查范围。请在副本中保留需检查的几页再试。'
async function read(blob,pos,len){
 check(pos>=0&&len>=0&&pos+len<=blob.size)
 return new Uint8Array(await blob.slice(pos,pos+len).arrayBuffer())
}
async function inflate(bytes,n){
 let stream
 try{stream=new DecompressionStream('deflate-raw')}catch{
  throw new Error('浏览器不支持读取压缩课件。请用新版 Edge、Chrome 或 Firefox。')
 }
 const reader=new Blob([bytes]).stream().pipeThrough(stream).getReader()
 const out=new Uint8Array(n)
 let offset=0
 try{
  for(;;){
   const {value,done}=await reader.read()
   if(done)break
   check(value.length<=n-offset)
   out.set(value,offset)
   offset+=value.length
  }
 }finally{await reader.cancel().catch(()=>{})}
 check(offset===n)
 return out
}
async function zip(blob){
 check(blob.size<=512*Mb,limits)
 const tail=await read(blob,Math.max(0,blob.size-65557),Math.min(blob.size,65557))
 const t=view(tail)
 let p=tail.length-22
 for(;p>=0;p--)if(u32(t,p)===0x06054b50&&p+22+u16(t,p+20)===tail.length)break
 check(p>=0,'请选择未加密的 .pptx 课件或单独的 .glb 文件。')
 const count=u16(t,p+10),size=u32(t,p+12),start=u32(t,p+16)
 check(u32(t,p+4)===0&&u16(t,p+8)===count&&count<=20000&&size<=6*Mb,limits)
 check(start+size===blob.size-tail.length+p)
 const raw=await read(blob,start,size),d=view(raw),files=new Map()
 let pos=0,budget=96*Mb
 for(let i=0;i<count;i++){
  check(pos+46<=size&&u32(d,pos)===0x02014b50)
  const nl=u16(d,pos+28),next=pos+46+nl+u16(d,pos+30)+u16(d,pos+32)
  check(next<=size&&nl>0&&nl<=1500)
  const name=text.decode(raw.subarray(pos+46,pos+46+nl))
  check(!files.has(name)&&!name.includes('\\')&&!name.startsWith('/')&&!name.includes('\0')&&!name.split('/').includes('..'))
  files.set(name,{pos:u32(d,pos+42),n:u32(d,pos+24),packed:u32(d,pos+20),crc:u32(d,pos+16),method:u16(d,pos+10),flags:u16(d,pos+8)})
  pos=next
 }
 check(pos===size)
 async function get(name){
  const item=files.get(name)
  check(item,'课件中缺少需要的部件。')
  const {pos,n,packed,method,flags,crc}=item
  check((flags&1)===0&&[0,8].includes(method),'只支持常规未加密的 PowerPoint 文件。')
  check(n<=6*Mb&&packed<=7*Mb&&(budget-=n)>=0,limits)
  const h=view(await read(blob,pos,30))
  check(u32(h,0)===0x04034b50&&u16(h,6)===flags&&u16(h,8)===method)
  const length=u16(h,26),offset=pos+30+length+u16(h,28)
  check(length<=1500&&offset+packed<=start)
  check(text.decode(await read(blob,pos+30,length))===name)
  const content=await read(blob,offset,packed)
  const b=method===8?await inflate(content,n):content
  check(b.length===n&&crc32(b)===crc)
  return b
 }
 return {files,get}
}
const pml='http://schemas.openxmlformats.org/presentationml/2006/main'
const rel='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
const pkg='http://schemas.openxmlformats.org/package/2006/relationships'
const modelNS='http://schemas.microsoft.com/office/drawing/2017/model3d'
const modelRel='http://schemas.microsoft.com/office/2017/06/relationships/model3d'
function xml(b){
 const s=text.decode(b)
 check(!/<!(DOCTYPE|ENTITY)\b/i.test(s),'无法安全读取此课件的 XML。')
 const doc=new DOMParser().parseFromString(s,'application/xml')
 check(!doc.querySelector('parsererror'))
 return doc.documentElement
}
function children(node,ns,tag){
 check(node)
 return Array.from(node.children).filter(x=>x.namespaceURI===ns&&x.localName===tag)
}
function part(base,target){
 check(target&&!/[?#\\\0]/.test(target)&&!target.startsWith('//')&&!target.includes(':'))
 const path=target[0]==='/'?[]:base.split('/').slice(0,-1)
 for(const v of target.split('/')){
  if(v===''||v==='.')continue
  if(v==='..'){check(path.length);path.pop()}
  else path.push(v)
 }
 return path.join('/')
}
async function relations(z,file){
 const edge=file.lastIndexOf('/')+1
 const name=file.slice(0,edge)+'_rels/'+file.slice(edge)+'.rels'
 const table=new Map()
 if(!z.files.has(name))return table
 const root=xml(await z.get(name))
 check(root.namespaceURI===pkg&&root.localName==='Relationships')
 for(const r of children(root,pkg,'Relationship')){
  const key=r.getAttribute('Id')
  check(key&&!table.has(key))
  table.set(key,{kind:r.getAttribute('Type'),target:r.getAttribute('Target'),external:r.hasAttribute('TargetMode')&&r.getAttribute('TargetMode')!=='Internal'})
 }
 return table
}
export async function meshDigest(bytes){
 check(globalThis.crypto?.subtle,'请在受支持的本机浏览器窗口中打开化学视界。')
 const arr=new Uint8Array(await crypto.subtle.digest('SHA-256',bytes))
 return [...arr].map(x=>x.toString(16).padStart(2,'0')).join('')
}
export async function inspectFile(blob,registry){
 const rows=[],objects=new Map()
 const ppt=/\.pptx$/i.test(blob.name)
 check(ppt||/\.glb$/i.test(blob.name),'文件格式不符。请选择 .pptx 或 .glb。')
 const status=(state)=>({state})
 async function match(b){
  if(b.length<20||u32(view(b),0)!==0x46546c67||u32(view(b),4)!==2||u32(view(b),8)!==b.length)return status('invalid')
  const sha256=await meshDigest(b),id=registry.get(sha256)
  if(!id)return {state:'other',sha256}
  objects.set(id,b)
  return {state:'same',id,sha256}
 }
 if(!ppt){
  check(blob.size<=6*Mb,limits)
  rows.push({slide:null,...await match(await read(blob,0,blob.size))})
  return {kind:'glb',rows,objects}
 }
 const z=await zip(blob)
 const pres='ppt/presentation.xml'
 const root=xml(await z.get(pres))
 check(root.localName==='presentation'&&root.namespaceURI===pml,'当前仅识别标准 PowerPoint PPTX 的原生三维对象。')
 const lists=children(root,pml,'sldIdLst')
 check(lists.length===1,'课件里没有可检查的幻灯片。')
 const pages=children(lists[0],pml,'sldId'),projection=await relations(z,pres)
 check(pages.length<=800,limits)
 const cache=new Map()
 for(const [i,page] of pages.entries()){
  const edge=projection.get(page.getAttributeNS(rel,'id'))
  check(edge?.kind===rel+'/slide'&&!edge.external)
  const source=part(pres,edge.target)
  const slide=xml(await z.get(source))
  check(slide.localName==='sld'&&slide.namespaceURI===pml)
  const tree=children(children(slide,pml,'cSld')[0],pml,'spTree')[0]
  check(tree)
  const found=[...tree.getElementsByTagNameNS(modelNS,'model3d')].filter(el=>{
   const parent=el.parentElement
   return parent?.namespaceURI==='http://schemas.openxmlformats.org/drawingml/2006/main'&&parent.localName==='graphicData'&&
    parent.getAttribute('uri')===modelNS&&parent.parentElement?.localName==='graphic'&&
    parent.parentElement.parentElement?.localName==='graphicFrame'&&parent.parentElement.parentElement.namespaceURI===pml
  })
  if(!found.length)continue
  const refs=await relations(z,source)
  for(const node of found){
   check(rows.length<1500,limits)
   const link=refs.get(node.getAttributeNS(rel,'embed'))
   let hit=status(node.hasAttributeNS(rel,'link')?'external':'broken')
   if(link?.external)hit=status('external')
   else if(link?.kind===modelRel){
    const dest=part(source,link.target)
    const f=z.files.get(dest)
    if(f&&f.n>6*Mb)hit=status('large')
    else if(f){
     if(!cache.has(dest))cache.set(dest,await match(await z.get(dest)))
     hit=cache.get(dest)
    }
   }
   rows.push({slide:i+1,hidden:['false','0','off'].includes(slide.getAttribute('show')),...hit})
  }
 }
 return {kind:'pptx',slides:pages.length,rows,objects}
}
