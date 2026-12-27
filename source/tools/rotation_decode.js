// Paired playback, fed exclusively by the digest-checked local MP4. Decode in
// DTS order; use the presentation timestamp of the *actual* output frame for
// the GLB quaternion. Keep the two paints inside one animation callback.
export function playPair(bytes,stream,from,show,end,fallback){
 const frames=192,fps=24
 let active=true,decoder,loop,timeout,flushing=false,origin,ordinal=0
 let at=stream.start
 const queue=[]
 function stop(){
  if(!active)return
  active=false
  cancelAnimationFrame(loop)
  clearTimeout(timeout)
  for(const frame of queue)frame.close()
  queue.length=0
  if(decoder&&decoder.state!=='closed')decoder.close()
 }
 function fail(){
  if(!active)return
  stop()
  fallback()
 }
 function pump(){
  if(!active||flushing)return
  try{
   // Decode a short window, including the B-frames a codec needs to retain.
   while(ordinal<frames&&decoder.decodeQueueSize+queue.length<7){
    const length=seq.getUint32(ordinal*5,true),size=length&0x7fffffff
    const index=seq.getUint8(ordinal*5+4)
    if(at+size>bytes.length||index>=frames||size<4)throw Error('packet')
    decoder.decode(new EncodedVideoChunk({
     type:length>>>31?'key':'delta',data:bytes.subarray(at,at+size),
     timestamp:Math.round(index*1e6/fps),duration:Math.round(1e6/fps)
    }))
    at+=size
    ordinal++
   }
   if(ordinal===frames){
    flushing=true
    decoder.flush().then(()=>{if(active&&!queue.length)fail()},fail)
   }
  }catch{fail()}
 }
 function present(t){
  loop=0
  if(!active||!queue.length)return
  if(origin===undefined)origin=t
  const due=from+Math.floor((t-origin)*fps/1000)
  const index=f=>Math.round(f.timestamp*fps/1e6)
  let now
  while(queue.length&&index(queue[0])<=due){
   now?.close()
   now=queue.shift()
  }
  if(now){
   const i=index(now)
   try{show(now,i)}catch{fail();return}finally{now.close()}
   if(i===frames-1){
    stop()
    end()
    return
   }
   clearTimeout(timeout)
   timeout=setTimeout(fail,7000)
   pump()
  }
  if(active&&queue.length&&!loop)loop=requestAnimationFrame(present)
 }
 function output(frame){
  if(!active||Math.round(frame.timestamp*fps/1e6)<from){frame.close();return}
  queue.push(frame)
  if(!loop)loop=requestAnimationFrame(present)
 }
 let seq
 // Defer even immediate errors so the caller already owns the disposer.
 queueMicrotask(()=>{
  if(!active)return
  try{
   const description=bytes.subarray(stream.config,stream.config+stream.size)
   const profile=Array.from(description.subarray(1,4),v=>v.toString(16).padStart(2,'0')).join('')
   seq=new DataView(Uint8Array.from(atob(stream.seq),c=>c.charCodeAt(0)).buffer)
   decoder=new VideoDecoder({output,error:fail})
   decoder.configure({codec:'avc1.'+profile,codedWidth:960,codedHeight:960,description})
   decoder.ondequeue=pump
   timeout=setTimeout(fail,7000)
   pump()
  }catch{fail()}
 })
 return stop
}
