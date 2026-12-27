import {Box,FlaskConical,FlaskRound,TableProperties,Network,Presentation,BookOpen,PenLine,Scan,Maximize,Minimize,Settings2,CircleHelp,BookMarked,CircleX,ChevronRight,ChevronLeft,ChevronDown,ChevronUp,ArrowRight,Search,RotateCw,RotateCcw,Play,Pause,Plus,Minus,Move3d,PanelsTopLeft,Orbit,Shapes,Ruler,ScanLine,GitCompareArrows,Focus,X,Check,ArrowUpRight,ArrowLeft,MousePointer2,Hand,Expand,Shrink,Grid2x2,Grid3x3,Info,Eye,EyeOff,Lightbulb,Layers,Atom,Pointer,ArrowDown,ArrowUp,Download,FileText,MonitorPlay,Printer,Upload,Sparkles,Copy,RefreshCcw,Trash2,Eraser,Undo2,Redo2,SquarePen,NotebookPen,PenTool,FileDown,FolderOpen,LibraryBig,SlidersHorizontal,Clipboard,PanelRightClose,PanelRightOpen,TriangleRight,Triangle,MoveHorizontal,Link2,BookOpenText,Split,Terminal,ExternalLink,Move,ChartNoAxesCombined,ChartSpline,CircleDot,PanelLeft,Type,AlignLeft,Highlighter,Save,FilePlus2,ZoomIn,ZoomOut,Monitor,Expand as Full,Beaker,Grid2x2Plus,Waypoints,ListFilter,Book,Star,Share2,MousePointerClick,GraduationCap,PlayCircle,LayoutGrid,Blend,Workflow,Microscope,Combine,FileSearch,ArrowDownToLine,ArrowLeftRight,Magnet,Sun,PlusCircle,Circle,Database,Square,Menu,LockKeyhole,ShieldCheck,CircleAlert,Ellipsis,Notebook,SquareDashedMousePointer,Pencil,SquareArrowOutUpRight,FlipHorizontal,Image,Unlink,Trash,File} from 'lucide'
import data from './books.json'
export const {books,lessons,chapters,texts}=data
const icons={Box,FlaskConical,FlaskRound,TableProperties,Network,Presentation,BookOpen,PenLine,Scan,Maximize,Minimize,Settings2,CircleHelp,BookMarked,CircleX,ChevronRight,ChevronLeft,ChevronDown,ChevronUp,ArrowRight,Search,RotateCw,RotateCcw,Play,Pause,Plus,Minus,Move3d,PanelsTopLeft,Orbit,Shapes,Ruler,ScanLine,GitCompareArrows,Focus,X,Check,ArrowUpRight,ArrowLeft,MousePointer2,Hand,Expand,Shrink,Grid2x2,Grid3x3,Info,Eye,EyeOff,Lightbulb,Layers,Atom,Pointer,ArrowDown,ArrowUp,Download,FileText,MonitorPlay,Printer,Upload,Sparkles,Copy,RefreshCcw,Trash2,Eraser,Undo2,Redo2,SquarePen,NotebookPen,PenTool,FileDown,FolderOpen,LibraryBig,SlidersHorizontal,Clipboard,PanelRightClose,PanelRightOpen,TriangleRight,Triangle,MoveHorizontal,Link2,BookOpenText,Split,Terminal,ExternalLink,Move,ChartNoAxesCombined,ChartSpline,CircleDot,PanelLeft,Type,AlignLeft,Highlighter,Save,FilePlus2,ZoomIn,ZoomOut,Monitor,Full,Beaker,Grid2x2Plus,Waypoints,ListFilter,Book,Star,Share2,MousePointerClick,GraduationCap,PlayCircle,LayoutGrid,Blend,Workflow,Microscope,Combine,FileSearch,ArrowDownToLine,ArrowLeftRight,Magnet,Sun,PlusCircle,Circle,Database,Square,Menu,LockKeyhole,ShieldCheck,CircleAlert,Ellipsis,Notebook,SquareDashedMousePointer,Pencil,SquareArrowOutUpRight,FlipHorizontal,Image,Unlink,Trash,File}
export function ic(name,size=21){
 const n=icons[name]; if(!n){console.error('unknown icon',name);return ''}
 return '<svg class="ico" width="'+size+'" height="'+size+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+n.map(([tag,attrs])=>'<'+tag+' '+Object.entries(attrs).filter(([k])=>k!='key').map(([k,v])=>k+'="'+v+'"').join(' ')+'/>').join('')+'</svg>'
}
export const $=(sel,root=document)=>root.querySelector(sel), $$=(sel,root=document)=>Array.from(root.querySelectorAll(sel))
export const esc=t=>String(t??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
export const sub=t=>String(t).replace(/\d/g,n=>'₀₁₂₃₄₅₆₇₈₉'[+n]),sup=t=>String(t).replace(/[0-9+-]/g,n=>n==='+'?'⁺':n==='-'?'⁻':'⁰¹²³⁴⁵⁶⁷⁸⁹'[+n])
export const norm=t=>String(t).normalize('NFKC').replace(/[\s\uFEFF]/g,'').toLowerCase()
export const btn=(action,icon,label='',cl='',title='')=>`<button type="button" data-act="${esc(action)}" class="${cl}${!label?' icononly':''}"${title?' title="'+esc(title)+'" aria-label="'+esc(title)+'"':''}>${icon?ic(icon):''}${label?'<span>'+esc(label)+'</span>':''}</button>`
export const seg=(items,cur,act,cl='')=>`<div class="seg ${cl}">${items.map(([v,t,i])=>btn(act+':'+v,i,t,v==cur?'chosen':'')).join('')}</div>`
export const range=(id,val,min,max,step=1,label=id)=>`<input type="range" aria-label="${esc(label)}" id="${id}" min="${min}" max="${max}" step="${step}" value="${val}">`
export const clamp=(x,min,max)=>Math.min(max,Math.max(min,x))
let timer
export function toast(msg){clearTimeout(timer);let dialog=$('#modal'),spot=dialog?.open?dialog:document.body,tip=$('#notify')||document.createElement('div');tip.id='notify';tip.setAttribute('role','status');spot.appendChild(tip);tip.textContent=msg;$('#notify').classList.add('show');timer=setTimeout(()=>tip.classList.remove('show'),3200)}
export function modal(title,body,cl=''){let el=$('#modal');if(el.open)el.onclose?.();let n=$('#notify',el);if(n){n.classList.remove('show');document.body.appendChild(n)}el.className=cl;el.innerHTML=`<div class="modalHead"><h2>${esc(title)}</h2>${btn('close','X','','ghost','关闭')}</div><div class="modalBody">${body}</div>`;if(!el.open)el.showModal();$('.modalBody').scrollTop=0}
export function close(){$('#modal').close()}
export function save(name,data,type='text/plain;charset=utf-8'){let a=document.createElement('a');a.href=URL.createObjectURL(data instanceof Blob?data:new Blob([data],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2e4)}
export async function copy(t){try{await navigator.clipboard.writeText(t);toast('已复制到剪贴板')}catch{modal('请选中并复制',`<textarea class="copyText" readonly>${esc(t)}</textarea>`);$('.copyText').select()}}
export const findLesson=(b,p)=>lessons.find(l=>l.book==b&&l.start<=p&&l.end>=p)
export function ref(b,p,txt=''){return btn('page:'+b+':'+p,'BookOpen',txt||books[b].short+' · 第 '+p+' 页','ref')}
export const actions={}
export const on=map=>Object.assign(actions,map)
export function run(act,el){const [k,...args]=act.split(':');return actions[k]?.(...args,el)}
export function go(...args){close();if(window.chemRoute)return window.chemRoute(...args);let hash='#'+args.map(encodeURIComponent).join('/');if(location.hash===hash)window.dispatchEvent(new Event('hashchange'));else location.hash=hash}
export function getStore(k,def){try{return JSON.parse(localStorage.getItem('chem1:'+k))??def}catch{return def}}
export function setStore(k,x){try{localStorage.setItem('chem1:'+k,JSON.stringify(x));return true}catch{return false}}

// Chromium may suppress the next tap during a fling. Apply only to dedicated
// finger-drag surfaces, never to an ordinary scrolling column.
const consumeMove=e=>{if(e.cancelable)e.preventDefault()}
export const touchDrag=node=>node.addEventListener('touchmove',consumeMove,{passive:false})


// Stop teaching time while writing on the glass. Each animation keeps its own
// play/pause state, so an already paused scene stays paused after annotation.
export const scenePaused=()=>document.hidden||document.documentElement.classList.contains('annotating')
