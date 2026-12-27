// Index original H.264 samples by both decode order and measured presentation
// time. No transcoding. The browser reads packets only after matching SHA-256.
import assert from 'node:assert/strict'
import {execFileSync} from 'node:child_process'
import {createHash} from 'node:crypto'
import fs from 'node:fs'
const cache='work/rotation-review/index'
export function packets(file,data){
 fs.mkdirSync(cache,{recursive:true})
 const hash=createHash('sha256').update(data).digest('hex')
 const path=cache+'/'+hash+'.json'
 if(!fs.existsSync(path)){
  const dump=execFileSync('ffprobe',['-v','error','-of','json','-show_entries',
   'stream=codec_name,time_base,profile,width,height,nb_frames,extradata_size:packet=pts,dts,flags,size,pos',file])
  fs.writeFileSync(path,dump)
 }
 const {packets:list,streams}=JSON.parse(fs.readFileSync(path))
 assert.equal(streams.length,1)
 const v=streams[0]
 assert.equal(v.codec_name,'h264')
 assert.equal(v.width,960)
 assert.equal(v.height,960)
 assert.equal(list.length,192)
 const [a,b]=v.time_base.split('/').map(Number)
 const config=data.indexOf('avcC')+4
 assert(config>8&&config+v.extradata_size<Number(list[0].pos))
 assert.equal(data.readUInt32BE(config-8),v.extradata_size+8)
 assert.equal(data[config],1)
 const seq=Buffer.alloc(5*list.length),used=new Set(),start=Number(list[0].pos)
 assert.equal(start,data.indexOf('mdat')+4)
 assert(list[0].flags.startsWith('K')&&list[0].pts===0)
 let offset=start
 for(const [i,p]of list.entries()){
  const pos=Number(p.pos),size=Number(p.size),frame=p.pts*24*a/b
  assert(Number.isInteger(frame)&&frame>=0&&frame<192&&!used.has(frame))
  used.add(frame)
  assert(i===0||p.dts>list[i-1].dts)
  assert(pos===offset&&size>4&&size<0x80000000)
  offset+=size
  assert(offset<=data.length)
  seq.writeUInt32LE(size+(p.flags.startsWith('K')?0x80000000:0),5*i)
  seq.writeUInt8(frame,5*i+4)
 }
 assert.equal(offset,data.length)
 return {config,size:v.extradata_size,start,seq:seq.toString('base64')}
}
if(process.argv.includes('--preflight')){
 const cat=JSON.parse(fs.readFileSync('dist/data/library.json'))
 let n=0
 for(const r of cat.assets.filter(a=>!a.parts?.length&&a.formats.includes('glb'))){
  const file='dist/data/media/'+r.key+'.mp4'
  packets(file,fs.readFileSync(file))
  n++
  if(n%50===0)console.log(n,'verified')
 }
 assert.equal(n,438)
 console.log(n,'streams,',n*192,'packets validated')
}
