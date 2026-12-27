import {touchDrag,books} from './core'
export const paper=(b,num)=>num-books[b].offset
export const locator=(b,num)=>{let p=paper(b,num);return p>=1&&p<=books[b].last?'第 '+p+' 页':'PDF '+num}
export const label=(b,num)=>books[b].short+' · '+locator(b,num)
export const sourceFor=(b,num)=>{
 let p=paper(b,num)
 return 'B'+(b+1)+'-'+(p>=1&&p<=books[b].last?'P'+p:'D'+num)
}
export const sourcePaper=(b,p)=>sourceFor(b,+p+books[b].offset)
export function parseSource(s){
 let m=/^B([1-5])-([PD])([1-9]\d{0,2})$/.exec(s)
 if(!m)return null
 let b=m[1]-1,num=Number(m[3])+(m[2]==='P'?books[b].offset:0)
 if(num>books[b].pages||m[2]==='P'&&Number(m[3])>books[b].last)return null
 return {b,num,p:paper(b,num),label:label(b,num),source:sourceFor(b,num)}
}
export function placeImage(panel,url,crop,rotate=0){
 let pic=document.createElement('img')
 pic.alt='教材原页';pic.draggable=false
 panel.classList.add('placedImage')
 panel.appendChild(pic)
 let rect=crop?.length===4?crop:[0,0,1000,1000],zoom=1,panX=0,panY=0,turn=rotate,pts=new Map()
 function display(){
  if(!pic.naturalWidth)return
  let W=panel.clientWidth,H=panel.clientHeight,w=pic.naturalWidth,h=pic.naturalHeight
  let [x,y,a,b]=rect.map(t=>t/1000)
  let swap=turn%2,angle=turn*Math.PI/2
  let scale=Math.min(W/(swap?h*b:w*a),H/(swap?w*a:h*b))*zoom
  let maxX=Math.max(0,((swap?h:w)*scale-W)/2),maxY=Math.max(0,((swap?w:h)*scale-H)/2)
  let dx=(.5-x-a/2)*w*scale,dy=(.5-y-b/2)*h*scale
  let shiftX=dx*Math.cos(angle)-dy*Math.sin(angle),shiftY=dy*Math.cos(angle)+dx*Math.sin(angle)
  let offX=Math.max(-maxX,Math.min(maxX,panX+shiftX)),offY=Math.max(-maxY,Math.min(maxY,panY+shiftY))
  if(crop?.length===4){
   let boundX=Math.max(0,((swap?h*b:w*a)*scale-W)/2),boundY=Math.max(0,((swap?w*a:h*b)*scale-H)/2)
   offX=shiftX+Math.max(-boundX,Math.min(boundX,panX))
   offY=shiftY+Math.max(-boundY,Math.min(boundY,panY))
   pic.style.clipPath='inset('+[y,1-a-x,1-y-b,x].map(v=>Math.max(0,v*100)+'%').join(' ')+')'
   panel.classList.add('detailCrop')
  }
  panX=offX-shiftX;panY=offY-shiftY
  pic.style.width=w*scale+'px';pic.style.height=h*scale+'px'
  pic.style.transform='translate(-50%,-50%) translate('+offX+'px,'+offY+'px) rotate('+turn*90+'deg)'
 }
 function enlarge(k,x=panel.clientWidth/2,y=panel.clientHeight/2){
  let old=zoom;zoom=Math.max(.7,Math.min(7,zoom*k))
  panX+=(zoom/old-1)*(panX+panel.clientWidth/2-x)
  panY+=(zoom/old-1)*(panY+panel.clientHeight/2-y);display()
 }
 function at(x,y,k){let r=panel.getBoundingClientRect();enlarge(k,x-r.left,y-r.top)}
 function dist(){let[a,b]=[...pts.values()];return Math.max(.1,Math.hypot(a.x-b.x,a.y-b.y))}
 touchDrag(panel);panel.onpointerdown=e=>{pts.set(e.pointerId,{x:e.clientX,y:e.clientY});panel.setPointerCapture(e.pointerId)}
 panel.onpointermove=e=>{
  const p=pts.get(e.pointerId);if(!p)return
  let d=pts.size===2?dist():0
  pts.set(e.pointerId,{x:e.clientX,y:e.clientY})
  if(d){let[a,b]=[...pts.values()];at((a.x+b.x)/2,(a.y+b.y)/2,dist()/d)}
  else{panX+=e.clientX-p.x;panY+=e.clientY-p.y;display()}
 }
 panel.onlostpointercapture=panel.onpointercancel=panel.onpointerup=e=>pts.delete(e.pointerId)
 panel.onwheel=e=>{e.preventDefault();at(e.clientX,e.clientY,Math.exp(-e.deltaY*.0015))}
 panel.ondblclick=e=>at(e.clientX,e.clientY,zoom>1?1/zoom:2.2)
 pic.onload=display;pic.src=url
 const ro=new ResizeObserver(display);ro.observe(panel)
 return {destroy(){ro.disconnect();pic.remove()},reset(){pts.clear();turn=rotate;panX=panY=0;zoom=1;display()},zoom:enlarge,rotate(){turn=(turn+1)%4;panX=panY=0;display()}}
}
