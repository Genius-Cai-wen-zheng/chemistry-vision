import './classroom_home.css'
import {$,$$,esc,ic,sub} from '../src/core'
import {viewer,angle,dist} from '../src/render3d'
import set from '../work/classroom-pack/selected.json'
import data from '../work/classroom-pack/links.json'

const dialog=$('#modal')
const stage=$('#model')
const renderIcons=root=>$$('[data-i]',root).forEach(el=>{el.innerHTML=ic(el.dataset.i)})
const pair=x=>x.id==='CO2'?[0,1,2]:[1,0,2]
const read=x=>{
 const [i,j,k]=pair(x)
 const [a,b,c]=[i,j,k].map(n=>x.atoms[n])
 return {key:[a[0],b[0],c[0]].join('—'),angle:angle(a,b,c),length:dist(a,b)}
}
function show(name,html){
 $('#modalName').textContent=name
 $('#body').innerHTML=html
 renderIcons($('#body'))
 if(!dialog.open)dialog.showModal()
 dialog.scrollTop=0
}
let active,rotation=false,view
function spin(enabled){
 rotation=enabled
 view?.spin(enabled)
 const el=$('[data-act="spin"]')
 el.setAttribute('aria-pressed',String(enabled))
 el.setAttribute('aria-label',enabled?'暂停旋转':'自动旋转')
 el.innerHTML=ic(enabled?'Pause':'Play')+(enabled?'暂停旋转':'自动旋转')
}
function change(id){
 const mol=set.find(x=>x.id===id)
 if(!mol)return
 active=mol
 spin(false);view?.destroy()
 view=viewer(stage,mol,{style:'ball',perspective:true},()=>{})
 stage.dataset.id=mol.id
 stage.setAttribute('aria-label',mol.name+'分子球棍模型，可拖动旋转')
 $$('#models button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mol===id)))
 const {angle:degrees}=read(mol)
 $('#formula').innerHTML=`<b>${sub(mol.formula)}</b><span>${esc(mol.shape)}</span><span>${degrees.toFixed(1)}°</span>`
}
const sources=()=>{
 const mol=active,calc=read(mol)
 return show('模型依据和版本',`
 <h3>${esc(mol.name)}　${sub(mol.formula)}</h3>
 <p>气相参考构型。${calc.key} 键角按坐标计算为 ${calc.angle.toFixed(2)}°，所选的第一段键长为 ${calc.length.toFixed(3)} Å。显示值经过舍入。旋转、缩放和透视不会改变坐标。</p>
 <p>结构数据见 NIST CCCBDB。教材关联见鲁科版选择性必修 2 第 ${Number(mol.ref[1])} 页。球径和杆的粗细只用于辨认原子与连接。${esc(mol.info)}</p>
 <a class="link" href="${data.shelf}#lab/mol/${mol.id}" target="_blank" rel="noopener">${ic('Ruler')}在模型库中测量和查看来源 ${ic('ArrowUpRight')}</a>
 <h3>化学视界　${esc(data.version.version)}</h3>
 <p>浏览器构建 ${esc(data.version.build)}。本页使用化学视界的三维实验室和同一组坐标，开源组件许可见「三维」文件夹中的 licenses.txt。网页只在本机读取随包文件。</p>
 <p>现场核验请记录屏幕、系统缩放、浏览器和播放软件版本。交互目标与性能建议见到校检查单，仍需在学校大屏上试用。</p>`)
}
const ppt=()=>show('用 PowerPoint 上课',`
 <p>请在解压后的「课件」目录中双击下面的文件，让 PPT 与配套网页留在一起。</p>
 <p class="file">${ic('Presentation')}分子的空间结构与极性.pptx</p>
 <p>课件内有 7 个原生三维对象，教学时间、提示与来源写在每页备注里。支持三维模型的桌面 PowerPoint 通常可在编辑视图旋转，放映时可用的操作取决于当前版本。</p>
 <p>测量、结构对比和孤电子对示意请点课件里的绿色按钮。若学校不允许外部链接，请按「上课前请读.txt」的页码表直接双击相应网页。关闭网页可回到课件。</p>
 <div class="group"><a class="link" target="_blank" rel="noopener" href="课件/课件预览.pdf">${ic('FileText')}查看 PDF</a>
 <a class="link" target="_blank" rel="noopener" href="课件/上课前请读.txt">${ic('BookOpen')}查看页码表</a></div>`)
const prepare=()=>show('备课资料',`
 <p>随堂包可直接演示。要查教材原页、提取图片或使用 Kimi 辅助备课，请在教师电脑上安装化学视界完整版。具体教学思路与视觉风格由老师指定。</p>
 <a class="link" href="课程总表.html" target="_blank" rel="noopener">${ic('LibraryBig')}打开五册课程和素材索引 ${ic('ArrowUpRight')}</a>
 <h3>把原始资料带进课件</h3>
 <p>「课件」里的教案原文.docx 可在 Word 中查看。三维库内有 414 个分子、24 个晶体及相关结构和 7 个轨道。选择「保存与取材」可以带走原始三维文件、数据或交互组合。</p>
 <h3>在 Kimi 中试一试</h3>
 <p>把下面的要求连同「课件」里的教案交给已连接化学视界的 Kimi。可在末尾添加自己的版式要求。</p>
 <textarea readonly aria-label="示例提示">请读这份教案，按我的课堂顺序制作一节 35 分钟的课。先用教材液流实验提出问题，再用真实三维模型比较水、氨、甲烷和二氧化碳。核对原图、键角及出处，把来源和条件写进讲者备注。教材是参考来源之一，补充资料另列。保留教案和模型原件，给我一份新课件。</textarea>
 <button class="link" data-act="copy">${ic('Copy')}复制备课要求</button> <span id="result" role="status"></span>
 <p>仓库地址和自动安装入口在本包根目录 AGENTS.md 中。教师需要私有仓库读取权限。</p>`)
async function copy(){
 const el=$('#body textarea'),result=$('#result')
 try{await navigator.clipboard.writeText(el.value);result.textContent='已复制'}
 catch{if(!el.isConnected)return;el.focus();el.select();result.textContent='已选中，请手动复制'}
}
const actions={
 prepare,pptx:ppt,sources,copy,
 close:()=>dialog.close(),
 full:async()=>{try{
  if(document.fullscreenElement)await document.exitFullscreen()
  else await document.documentElement.requestFullscreen()
 }catch{show('全屏','<p>请使用浏览器菜单中的全屏功能。</p>')}},
 spin:()=>spin(!rotation),
 reset:()=>{spin(false);view.reset()},
 plus:()=>view.zoom(1.18),
 minus:()=>view.zoom(1/1.18)
}
renderIcons(document)
$('#activities').innerHTML=data.entries.map(a=>`<a href="${esc(a.href)}" target="_blank" rel="noopener">
 <div class="tileIcon">${ic(a.icon)}</div>
 <div class="tileText"><div class="subject">${esc(a.book)}　·　第 ${a.source.split('-P')[1]} 页</div><h3>${esc(a.title)}</h3>
 <p>${esc(a.activity)}</p></div>${ic('ArrowUpRight')}</a>`).join('')
$('#models').innerHTML=set.map(m=>`<button data-mol="${m.id}">${esc(m.name)}</button>`).join('')
document.addEventListener('click',e=>{
 const el=e.target.closest('button');if(!el)return
 if(el.dataset.mol)return change(el.dataset.mol)
 const k=el.dataset.act
 if(['left','right','up','down'].includes(k)){spin(false);view.nudge(k);return}
 if(Object.hasOwn(actions,k))actions[k]()
})
document.addEventListener('fullscreenchange',()=>{
 const b=$('[data-act="full"]'),max=!!document.fullscreenElement
 b.title=max?'退出全屏':'全屏';b.setAttribute('aria-label',b.title)
 b.innerHTML=ic(max?'Minimize':'Maximize')
})
dialog.addEventListener('close',()=>{$('#body').replaceChildren()})
window.addEventListener('pagehide',e=>{if(!e.persisted)view?.destroy()})
change('H2O')
