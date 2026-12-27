import {touchDrag,$,btn,ic,on,save,toast} from './core'
let sheet=null,active=false,ctx,canvas,strokes=[],undo=[],current=null,pen='#df402d',eraser=false,thick=4,pointer,high=false
const colors=['#df402d','#1565d8','#087766','#14293c','#ffffff']
function paint(stroke){
 if(stroke.clear){ctx.clearRect(0,0,innerWidth,innerHeight);return}
 let {points:p,col,del,width,marker}=stroke;if(!p.length)return
 ctx.globalCompositeOperation=del?'destination-out':'source-over';ctx.globalAlpha=marker?.33:1
 ctx.strokeStyle=col;ctx.fillStyle=col;ctx.lineWidth=width;ctx.lineJoin='round';ctx.lineCap='round'
 const pt=([x,y])=>[x*innerWidth,y*innerHeight]
 ctx.beginPath()
 if(p.length===1){ctx.arc(...pt(p[0]),width/2,0,2*Math.PI);ctx.fill()}
 else {ctx.moveTo(...pt(p[0]));for(let i=1;i<p.length;i++)ctx.lineTo(...pt(p[i]));ctx.stroke()}
 ctx.globalAlpha=1;ctx.globalCompositeOperation='source-over'
}
function redraw(){ctx.clearRect(0,0,innerWidth,innerHeight);for(let s of strokes)paint(s);if(current)paint(current)}
function resize(){if(!active)return;let r=Math.min(2,devicePixelRatio);canvas.width=innerWidth*r;canvas.height=innerHeight*r;ctx.setTransform(r,0,0,r,0,0);redraw()}
function tools(){
 $('#inkbar').innerHTML=colors.map((c,i)=>`<button class="swatch ${pen===c&&!eraser?'chosen':''}" data-act="inkTool:${i}" aria-label="${['红','蓝','绿','深色','白'][i]}笔"><i style="background:${c}"></i></button>`).join('')+
 btn('inkTool:marker','Highlighter','',high?'chosen':'ghost','荧光笔')+btn('inkTool:eraser','Eraser','',eraser?'chosen':'ghost','橡皮')+
 btn('inkTool:undo','Undo2','','ghost','撤销')+btn('inkTool:redo','Redo2','','ghost','恢复')+btn('inkTool:clear','Trash2','','ghost','清屏')+btn('inkTool:move','ArrowUp','','ghost','移动工具栏')+btn('inkTool:end','Check','完成','primary')
}
function start(){
 if(active)return
 active=true
 document.documentElement.classList.add('annotating')
 sheet=document.querySelector('main:not([inert])')
 if(sheet)sheet.inert=true
 let root=$('#ink');root.innerHTML='<canvas></canvas><div id="inkbar"></div>';root.classList.add('inking')
 canvas=$('canvas',root);touchDrag(canvas);ctx=canvas.getContext('2d');resize();tools()
 const pos=e=>[e.clientX/innerWidth,e.clientY/innerHeight]
 canvas.onpointerdown=e=>{if(current)return;pointer=e.pointerId;canvas.setPointerCapture(pointer);current={points:[pos(e)],col:pen,del:eraser,width:eraser?38:high?21:thick,marker:high&&!eraser};undo=[];paint(current)}
 canvas.onpointermove=e=>{if(current&&e.pointerId===pointer){current.points.push(pos(e));if(high)redraw();else paint({...current,points:current.points.slice(-2)})}}
 canvas.onpointerup=canvas.onpointercancel=canvas.onlostpointercapture=e=>{if(current&&pointer===e.pointerId){strokes.push(current);current=null;redraw()}}
 window.addEventListener('resize',resize)
}
function end(){if(active){
 if(sheet)sheet.inert=false
 sheet=null
 document.documentElement.classList.remove('annotating')
 window.removeEventListener('resize',resize);$('#ink').className='';$('#ink').innerHTML='';current=null;strokes=[];undo=[];active=false}}
on({inkTool:k=>{switch(k){
 case 'end':return end()
 case 'clear':if(strokes.length&&!strokes[strokes.length-1].clear){strokes.push({clear:true});undo=[]}break
 case 'undo':if(strokes.length)undo.push([strokes.pop()]);break
 case 'redo':if(undo.length)strokes.push(...undo.pop());break
 case 'move':$('#inkbar').classList.toggle('topbar');break
 case 'eraser':eraser=!eraser;high=false;break
 case 'marker':high=!high;eraser=false;break
 default:pen=colors[k];eraser=false
 }tools();redraw()}})
window.addEventListener('keydown',e=>{if(e.key==='Escape'&&active)end()})
export const ink={start,end}
