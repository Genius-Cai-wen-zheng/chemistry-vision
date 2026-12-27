"""Export independently usable, seekable stills for all ten dynamic scenes.

From the project root, source env.sh, start the local dist site, then run
python -m tools.motion_steps [--dry] [motion motion/1 ph ions balance cell ...].
Rerun the normal library/index build afterwards. Only the five native SVG
scenes get vector exports. Each trajectory is a fresh 2x WebGL render.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

from PIL import Image, ImageStat
from tools.films import D, animations, assets, clock, configure, modes, names
from tools.screens import launch, sync_playwright

WORK = Path('work/motion-review')
ILLUSTRATE = Path('tools/illustrate.js').read_text()
# The first number is the native slider input, not seconds of movie playback.
# The short observation is printed on the image. The extension lives in the
# classroom notes. Do not call the maximum on a trajectory an activation energy.
SCENES = {
 'motion': [
    (0, '三核共线', 'H(A) 位于 H(B) 与 Cl 之间。A、B 仅用来跟踪两个氢核。', '两氢核的间距约为 74 pm。后续观察同一个 H(A) 与另外两个核的距离。'),
    (196, '沿键轴接近', 'Cl 与 H(A) 逐渐靠近，氢分子中两核的间距只略有增加。', '对照初态，势能升高、动能降低，总能量近似不变。'),
    (236, '进入交换区', 'H(A) 与 H(B) 的距离增至约 91 pm，Cl 与 H(A) 的距离缩至约 132 pm。', '这是碰撞区的一个构型。不能凭球棍连线判断键级或认定形成了稳定中间体。'),
    (243, '势能达到峰值', '本条轨迹的势能达到最大值，动能相应降至最低。', '单次碰撞中的势能随时间变化。这里的峰值不能直接用作实验活化能。'),
    (300, '两氢核分离', 'H(A) 靠近 Cl，H(B) 已在远离 H(A)。', '继续跟踪两组核间距，区分短暂接近与最终生成 HCl。'),
    (450, '生成 HCl 与 H·', 'H(A) 留在 Cl 附近，H(B) 远离。新生成的 HCl 仍在振动。', '比较后半程能量曲线的起伏与两组核间距，确认发生了原子交换。'),
 ],
 'motion/1': [
    (0, '倾斜入射', 'H—H 轴与入射方向成 55°，H(A) 在 H(B) 的右上方。', '与沿键正碰相比，初始相对平动能和碰撞参数相同，改变的是初始取向。'),
    (218, '分子转向', 'H(A) 仍在 H(B) 的右上方，H—H 轴与水平方向的夹角已经减小。', '观察取向如何随相互作用改变，不要将初始取向当作全程固定的角度。'),
    (242, '势能达到峰值', '势能达到本条轨迹的峰值，此时两氢核的距离已超过初始值。', '将这一时刻与后续交换区构型比较，势能峰值和某一特定核间距未必同时出现。'),
    (258, '取向趋于平缓', '两氢核几乎处于同一高度，H(A) 与 Cl 的距离已缩至约 136 pm。', '沿着 H(A) 的位置判断原子如何重新组合，连线只辅助辨认。'),
    (300, '出射方向分开', 'H(A) 已在 H(B) 下方，H(B) 开始远离新形成的 HCl。', '这一时刻两氢核的间距已超过 Cl 与 H(A) 的间距。'),
    (450, '产物分离', 'H(B) 从左上方离开，H(A) 与 Cl 组成的 HCl 已明显转向。', '与沿键正碰的末态比较，两条轨迹均生成 HCl，产物的运动方向不同。'),
 ],
 'motion/2': [
    (0, '垂直入射', 'H—H 轴垂直于入射方向，两个氢核到 Cl 等距。', '初始相对平动能与沿键正碰相同。比较取向改变后的碰撞结果。'),
    (191, '对称接近', '两氢核并排接近 Cl，核间距仍接近 74 pm。', '势能升高的同时，H₂ 没有明显转向。'),
    (231, '接近折返点', 'Cl 与 H(A) 的距离约为 200 pm，动能已小到显示为 0.00 kJ/mol。', '两个氢核与 Cl 仍保持对称。这里的 0.00 是舍入后的读数。'),
    (300, '反向离开', 'Cl 与 H(A) 的距离重新增大，两氢核仍相邻。', '比较碰撞区前后的动能和势能，判断相对运动方向的变化。'),
    (450, '保留 H₂', 'H₂ 与 Cl· 已经分开，这次碰撞没有生成 HCl。', '沿键正碰的初始相对平动能也是 50 kJ/mol。相同入射能量下，初始取向会影响结果。'),
 ],
 'motion/3': [
    (0, '低能入射', '三核共线，初始相对平动能由对照组的 50 kJ/mol 降至 20 kJ/mol。', '本组沿用沿键正碰的初始取向和碰撞参数。'),
    (300, '接近并减速', 'Cl 与 H(A) 相距约 189 pm，约一半动能已转化为势能。', '与沿键正碰的 60.0 fs 图比较，此时低能组仍在接近。'),
    (363, '接近折返点', 'Cl 与 H(A) 的距离缩至约 165 pm，两氢核仍相距约 78 pm。', '这一时刻动能极小，显示值经舍入。继续比较两组核间距的变化方向。'),
    (450, '分子反弹', 'Cl 与 H(A) 的距离回升，H—H 间距已接近初始值。', '势能降低，动能增大。结合相邻画面判断 H₂ 已转为远离 Cl·。'),
    (700, '未发生交换', '两氢核仍相邻，H₂ 与 Cl· 分开。', '在此初始条件下，沿键入射也没有发生交换。不可将个别轨迹外推为所有碰撞的统计结果。'),
 ],
 'motion/4': [
    (0, '偏心入射', 'H₂ 的入射路径偏离 Cl 中心 135 pm，H(A) 起初在 H(B) 的右侧。', '取向角为 0°。与同能量的沿键正碰相比，这里改变了碰撞参数。'),
    (243, '氢分子转向', 'H(A) 已略低于 H(B)，两氢核仍然相邻。', '比较最初的水平取向与当前的倾斜取向，注意两核相对位置的改变。'),
    (266, '势能达到峰值', '本条轨迹的势能达到最大值，体系仍有约 24 kJ/mol 动能。', '比较正碰与偏心碰撞，不能把势能峰值理解成所有原子都静止。'),
    (283, '最近接区域', 'Cl 与 H(A) 相距约 164 pm，H—H 轴继续转动。', 'Cl 与 H(A) 最近接的时刻和势能峰值时刻不同。'),
    (350, '接近竖直', 'H(A) 位于 H(B) 下方，H₂ 已经开始远离 Cl·。', '分子在散射后保持完整，同时发生转动。'),
    (465, '散射后转动', 'H(A) 已转至 H(B) 左侧。两氢核仍相邻，未形成 HCl。', '比较起点与终点，左右位置的改变来自分子转动，A、B 标记始终跟随原来的氢核。'),
 ],
 'ph': [
    (0, '起始盐酸', '尚未加入 NaOH 溶液，盐酸呈酸性，酚酞无色。', '按强酸完全电离、忽略活度的模型计算。'),
    (11.75, '加入等量点体积的一半', '盐酸仍有一半未被中和，计算 pH 时还要计入总体积的变化。', '盐酸最初含 2.350 mmol HCl，此时已加入 1.175 mmol NaOH。'),
    (23.45, '等量点前 0.05 mL', '此时盐酸只过量 0.005 mmol，溶液仍呈酸性。', '将这一点与后面相隔 0.01 mL 的几个读数比较。'),
    (23.49, '等量点前 0.01 mL', '盐酸过量 0.001 mmol，酚酞仍呈无色。', '用剩余酸的物质的量除以混合后的体积，检查图中的 pH。'),
    (23.50, '恰好中和', '酸与碱恰好按 1∶1 反应。25 ℃ 下 pH 为 7.00，酚酞仍无色。', '等量点由化学计量确定。实验中的滴定终点依据指示剂变色等信号判断。'),
    (23.51, '等量点后 0.01 mL', '碱过量 0.001 mmol，pH 进入酚酞的变色范围。', '从 23.49 mL 到 23.51 mL 仅增加 0.02 mL，pH 却由 4.69 升至 9.31。'),
    (23.55, '等量点后 0.05 mL', '溶液已呈碱性，pH 略高于酚酞变色范围的上限。', '颜色只作示意，不能据此指定唯一的实验终点。'),
    (25, '两种溶液体积相等', '两种溶液体积相等，但碱液浓度较大，NaOH 已经过量。', '等量点对应的碱液体积是 23.50 mL。'),
    (50, '碱液明显过量', '继续加入碱液，曲线趋缓。应根据过量的 OH⁻ 计算 pH。', '该点用于展示整段曲线，实际滴定应在判定终点时停止。'),
 ],
 'ions': [
    (0, '分开计数', '两种溶液尚未混合，各自含等量的阳离子和阴离子。', '左侧为硝酸银溶液，右侧为氯化钠溶液。分别数出四种离子的份数。'),
    (25, '混合两种溶液', 'Ag⁺ 和 Cl⁻ 逐渐靠近，Na⁺ 和 NO₃⁻ 仍留在溶液中。', '这里以符号移动说明离子重新分布，未按真实的扩散时间绘制。'),
    (48, '核对反应配比', '各有 4 份 Ag⁺ 和 Cl⁻，形成 AgCl 时二者的物质的量之比为 1∶1。', '旁观离子 Na⁺ 和 NO₃⁻ 不写入净离子方程式。'),
    (65, '观察离子排列', 'Ag⁺ 和 Cl⁻ 正向下方聚集，排到图中目标位置后才计入固体。', 'Na⁺ 与 NO₃⁻ 没有进入晶格。演示进度不等于沉淀转化率。'),
    (100, '沉淀与上层溶液', '底部两种离子交错排列，代表 AgCl 晶格的一部分。', '上层仍有 Na⁺ 和 NO₃⁻。模型忽略 AgCl 的微量溶解，0 份不代表浓度严格为零。'),
 ],
 'cell': [
    (0, '辨认正负极', '锌是负极，铜是正极。电子沿外电路由锌极流向铜极。', '两种溶液由 KCl 盐桥连通。图中的箭头和离子符号用于说明迁移方向。'),
    (250, '锌极发生氧化', '锌原子失去电子，形成 Zn²⁺ 进入溶液，锌极质量减小。', '每消耗 1 mol Zn，外电路中就转移 2 mol 电子。'),
    (500, '铜极发生还原', 'Cu²⁺ 在铜极得到电子并析出铜，铜极质量增加。', '已转移 0.02000 mol 电子，对应消耗 0.01000 mol Zn、析出 0.01000 mol Cu。'),
    (750, '盐桥中的离子迁移', '盐桥中的 Cl⁻ 移向锌半电池，K⁺ 移向铜半电池。', '外电路由电子导电，溶液和盐桥由离子迁移导电。两个电极反应同时发生。'),
    (1000, '比较两极质量变化', '消耗的锌与析出的铜物质的量相等，质量变化的绝对值不同。', '锌与铜的摩尔质量分别取 65.38、63.55 g/mol。此处为本段演示的终点。'),
 ],
 'cell/electrolysis': [
    (0, '辨认电极与电源', '电源正极连接石墨阳极，负极连接铁阴极。熔盐中无水。', '电解质为熔融 NaCl，判断放电粒子时只考虑其中的 Na⁺ 与 Cl⁻。'),
    (250, '阳极生成氯气', 'Cl⁻ 移向阳极并失去电子，生成 Cl₂。', '观察阳极附近的气泡与氯气的物质的量，联系氧化半反应。'),
    (500, '阴极生成钠', 'Na⁺ 移向阴极并得到电子，生成金属钠。', '已转移 0.02000 mol 电子，生成 0.02000 mol Na 和 0.01000 mol Cl₂。'),
    (750, '比较两极产物', '两极同时反应，生成的 Na 与 Cl₂ 的物质的量之比为 2∶1。', '产物需要隔离。粒子符号、气泡和金属液滴的大小只作示意。'),
    (1000, '核对电子守恒', '按电流效率 100% 计算，每转移 2 mol 电子生成 2 mol Na 和 1 mol Cl₂。', '阳极失去电子的物质的量等于阴极得到电子的物质的量。'),
 ],
 'balance': [
    (0, '相同起点', '初始投入 1 mol N₂ 与 3 mol H₂，两组均无 NH₃。', '温度和总压强恒定。图中两条曲线的纵坐标均为氨的物质的量分数。'),
    (50, '比较初期变化', '同一相对时间下，加催化剂一组的氨占比更高。', '两组的温度、压强和初始投料相同。组成读数对应未加催化剂的一组。'),
    (100, '催化组先接近平衡', '橙色曲线已接近平衡值，绿色曲线仍在明显上升。', '催化剂加快达到平衡的过程，图中快慢只作示意。'),
    (250, '观察组成变化', '随着反应进行，N₂ 和 H₂ 逐渐减少，NH₃ 逐渐增加。', '每消耗 1 mol N₂，同时消耗 3 mol H₂，生成 2 mol NH₃。'),
    (500, '未催化组接近平衡', '两组的氨占比差距缩小，绿色曲线逐渐趋平。', '此时未催化组的氨占比仍稍低于平衡值。'),
    (1000, '相同平衡组成', '两条曲线趋于同一平衡值。达到动态平衡后，正、逆反应速率相等。', '催化剂不改变平衡组成。图中终点按平衡极限显示。'),
 ],
}

CONTROLS = {'ph': '#pHAmount', 'ions': '#mixProgress', 'balance': '#eqProgress',
            'cell': '#cellProgress', 'cell/electrolysis': '#cellProgress'}
SUB = {
    'ph': '25 ℃　25.00 mL 盐酸（0.0940 mol/L）　滴定剂 0.1000 mol/L NaOH 溶液　指示剂 酚酞',
    'ions': 'Ag⁺ + Cl⁻ → AgCl↓　　AgNO₃ 与 NaCl 各 4 份，图中符号代表等物质的量',
    'cell': '负极　Zn → Zn²⁺ + 2e⁻　　　　正极　Cu²⁺ + 2e⁻ → Cu',
    'cell/electrolysis': '阳极　2Cl⁻ → Cl₂↑ + 2e⁻　　　　阴极　2Na⁺ + 2e⁻ → 2Na',
    'balance': '700 K　10 bar　初始投料 1 mol N₂、3 mol H₂　　绿色为未加催化剂，橙色为加入催化剂',
}
NOTES = {
    'ph': '混合后体积按两溶液体积之和计算。酚酞变色范围约为 pH 8.2～10.0，颜色仅作示意。',
    'ions': '微观示意　·　粒子路径、速度和时间仅用于讲解配比，忽略 AgCl 的微量溶解。',
    'cell': '微观示意　·　粒子符号表示迁移方向，路径、速度和时间均非实测。',
    'cell/electrolysis': '微观示意　·　粒子路径、速度和时间均非实测。电流效率按 100% 计算。',
    'balance': '理想气体模型。读数对应未加催化剂组。横轴为相对时间。',
}
# This readback is also used in the independent test of stage.html + resetState.
READ_SCENE = r"""() => {
 const $=s=>document.querySelector(s), all=s=>Array.from(document.querySelectorAll(s))
 const text=s=>$(s).textContent.trim(), fields=s=>all(s).map(n=>n.textContent.trim())
 const slider=$('#trajAt,#pHAmount,#mixProgress,#cellProgress,#eqProgress')
 const data={selector:'#'+slider.id,value:+slider.value}
 if(slider.id==='trajAt') {
   data.stats=[['模拟时间',text('#trajClock').split(' / ')[0].split(/\s+/).pop()+' fs'],
     ['H(A) 与 H(B)',text('#distH')],['Cl 与 H(A)',text('#distCl')],
     ...['#potE','#kinE','#allE'].map((s,i)=>[['势能','动能','总能量'][i],text(s)+' kJ/mol'])]
   data.phase=text('#trajState')
   data.cursor=$('#trayCursor').getAttribute('d')
   data.mode=text('.trajChoice button.chosen')
   data.conditions=fields('.trajInit b')
   data.engine=$('.trajectory').dataset.engine
 } else if(slider.id==='pHAmount') {
   data.stats=all('.readouts>div').map(e=>[e.querySelector('small').textContent,e.querySelector('b').textContent])
   data.stats.push(['酚酞颜色示意',text('#swatchPH').split('　')[0]])
   data.dot=['cx','cy'].map(k=>+$('#phDot circle').getAttribute(k))
   data.color=$('#liquidPH').getAttribute('fill')
 } else if(slider.id==='mixProgress') {
   const q=fields('.ionTally b')
   data.stats=['Ag⁺','NO₃⁻','Na⁺','Cl⁻'].map((s,i)=>['溶液中 '+s,q[i]+' 份'])
   data.stats.push(['AgCl 固体',q[4].split('　')[1]])
   data.positions=all('#particlesI g[transform]').map(e=>[e.textContent,e.getAttribute('transform')])
   data.batch=[+$('#ag').value,+$('#cl').value]
 } else if(slider.id==='eqProgress') {
   const a=all('.readouts>div').map(e=>[e.querySelector('small').textContent,e.querySelector('b').textContent])
   const b=all('.amounts>div').map(e=>[e.querySelector('b').textContent,e.querySelector('small').textContent])
   data.stats=[a[0],...b,a[1],a[2]]
   data.dots=all('#eqdots circle').map(e=>['cx','cy'].map(k=>+e.getAttribute(k)))
   data.conditions=['kt','kp','kh'].map(k=>+$('#'+k).value)
 } else {
   data.stats=all('.cellData span').map(e=>[e.firstChild.nodeValue.trim(),e.querySelector('b').textContent])
   data.electrodes=['#an','#ca'].map(s=>+$(s).getAttribute('width'))
   data.products=text('#products')
   data.tokens=all('#flow g[transform]').map(e=>[e.textContent,e.getAttribute('transform')])
 }
 return data
}"""
SEEK = """([sel,x])=>{
 const c=document.querySelector(sel)
 if(!c||c.disabled||x<+c.min||x>+c.max)throw Error('Unavailable '+sel+' at '+x)
 c.value=x
 c.dispatchEvent(new Event('input',{bubbles:true}))
 tickFilm(0);tickFilm(0)
 if(+c.value!==x || !c.checkValidity())throw Error('Invalid '+sel+' at '+x)
}"""
# Keep the actual source SVG geometry. Insert the same metric values that
# appear on the screen into illustrate.js's existing native text layout.
VECTOR = """async ({id,title,sub,position,observation,stats,note})=>{
 const illustrate=(
""" + ILLUSTRATE + """
 )
 const box=document.createElement('div')
 box.className='xb-metrics'
 box.hidden=true
 for(const [name,value] of stats){
   const d=document.createElement('div')
   const label=document.createElement('span'),reading=document.createElement('strong')
   label.textContent=name;reading.textContent=value;d.append(label,reading);box.append(d)
 }
 const hint=document.createElement('div')
 hint.className='rx3-equ';hint.hidden=true
 const detail=document.createElement('span');detail.textContent=sub;hint.append(detail)
 document.body.append(box,hint)
 let result
 try{result=await illustrate({id,name:title,scale:1})}
 finally{box.remove();hint.remove()}
 const svg=new DOMParser().parseFromString(result.vector,'image/svg+xml').documentElement
 const [,,w,h]=svg.getAttribute('viewBox').split(' ').map(Number)
 const header=svg.children[1],condition=svg.children[2]
 if(!header||!condition||condition.localName!=='text')throw Error('Missing header')
 const add=(tag,attrs,text)=>{
   const e=document.createElementNS('http://www.w3.org/2000/svg',tag)
   for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v)
   if(text)e.textContent=text
   svg.appendChild(e);return e
 }
 const left=e=>{e.setAttribute('x',22);e.setAttribute('text-anchor','start')}
 left(header);left(condition)
 header.setAttribute('x',38)
 add('rect',{x:22,y:12,width:5,height:22,fill:'#078171'})
 const pos=add('text',{x:w-22,y:31,'text-anchor':'end','font-size':19,'font-weight':600,fill:'#067965'},position)
 condition.textContent=sub
 condition.setAttribute('font-size',16.5)
 const H=h+76
 svg.setAttribute('viewBox','0 0 '+w+' '+H)
 svg.setAttribute('width',2*w);svg.setAttribute('height',2*H)
 svg.firstElementChild.setAttribute('height',H)
 add('rect',{x:20,y:h-1,width:w-40,height:37,rx:6,fill:'#edf7f6'})
 const foot=add('text',{x:w/2,y:h+24,'font-size':17,'font-weight':500,'text-anchor':'middle',fill:'#184c52'},observation)
 const noteLine=add('text',{x:w/2,y:h+61,'font-size':16,'font-weight':450,'text-anchor':'middle',fill:'#405971'},note)
 // Measure native glyphs before rendering. Use a shadow root so that the
 // classroom styles and matching IDs in the live SVG cannot affect the check.
 const host=document.createElement('div');host.style.cssText='position:fixed;left:-6000px;top:0;visibility:hidden'
 document.body.append(host);host.attachShadow({mode:'open'}).append(svg)
 try{
   await document.fonts.ready
   const width=e=>e.getComputedTextLength()
   if(width(header)+width(pos)>w-85)throw Error('Title overlap: '+title)
   for(const [e,max] of [[condition,w-44],[foot,w-64],[noteLine,w-44]]){
     if(width(e)>max)e.setAttribute('font-size',(+e.getAttribute('font-size')*max/width(e)).toFixed(2))
     if(+e.getAttribute('font-size')<15)throw Error('Small type: '+e.textContent)
   }
   for(const e of svg.querySelectorAll('text')){
      const b=e.getBoundingClientRect(),p=svg.getBoundingClientRect()
      if(b.left<p.left-1||b.right>p.right+1||b.top<p.top-1||b.bottom>p.bottom+1)throw Error('Clipped label: '+e.textContent)
   }
 }finally{host.remove()}
 const xml=new XMLSerializer().serializeToString(svg)
 const uri=URL.createObjectURL(new Blob([xml],{type:'image/svg+xml'}))
 const im=new Image();im.src=uri
 try{await im.decode()}finally{URL.revokeObjectURL(uri)}
 const canvas=document.createElement('canvas')
 canvas.width=w*3;canvas.height=H*3
 canvas.getContext('2d').drawImage(im,0,0,canvas.width,canvas.height)
 return {svg:xml,stats:result.stats,img:canvas.toDataURL('image/webp',.98).split(',')[1]}
}"""
MOTION_SET = """([title,sub,observation])=>{
 const $=s=>document.querySelector(s)
 $('.filmTitle h1').textContent=title
 $('.filmTitle b').textContent=sub
 $('.filmFoot span').textContent=observation
 $('.filmFoot b').textContent='微观示意　·　G3 势能面计算轨迹，非实测　·　连线不表示键级'
 tickFilm(0)
 for(const sel of ['.filmTitle','.filmFoot','.stageD','#app']){
   const n=$(sel)
   if(n.scrollWidth>n.clientWidth+1||n.scrollHeight>n.clientHeight+1)throw Error('Clipping '+sel)
 }
}"""
MOTION_STYLE = """
.filmTitle h1{font-size:30px}.filmTitle b{font-size:20px}
.filmTitle,.filmFoot{white-space:nowrap}
.filmFoot span{font-size:21px;color:#164f59;font-weight:550}
.filmFoot b{font-size:18px;color:#476072;font-weight:500}
#energyPlot .timeRange{display:flex;justify-content:space-between;padding:0 13px;color:#476072;font-size:16px}
"""

def fields(pairs):
    return [{'label': k, 'value': v} for k, v in pairs]


def check_state(key, x, s):
    assert s['selector'] == CONTROLS.get(key,'#trajAt') and s['value'] == x
    values = [v for _,v in s['stats']]
    if key.startswith('motion'):
        index = int(key.partition('/')[2] or 0)
        m = modes[index]
        r = m['frames'][x]
        assert s['engine']=='WebGL' and s['mode']==names[index]
        assert s['conditions']==[str(m['kinetic'])+' kJ/mol',str(m['tilt'])+'°',str(round(100*m['impact']))+' pm']
        dist = lambda a,b: math.dist(r[2*a:2*a+2],r[2*b:2*b+2])*100
        expected = [x*m['step'],dist(1,2),dist(0,1),r[6],r[7],r[6]+r[7]]
        for a,b,eps in zip(values,expected,[.001,.05001,.05001,.00501,.00501,.00501]):
            assert abs(float(a.split()[0])-b)<eps,(key,x,a,b)
        assert abs(float(s['cursor'][1:].split()[0])-(8+730*x/(len(m['frames'])-1)))<1e-7
    elif key=='ph':
        excess=(2.35-.100*x)/(25+x)
        ph=7-math.asinh(excess/2e-7)/math.log(10)
        assert values==[f'{x:.2f} mL',f'{ph:.2f}','盐酸' if x<23.5 else '恰好中和' if x==23.5 else 'NaOH',
                        '无色' if ph<=8.2 else '红色' if ph>=10 else '变色中'],(x,values)
        assert math.dist(s['dot'],[310+9.55*x,332-20*ph])<1e-6
    elif key=='ions':
        assert s['batch']==[4,4]
        assert [a[0] for a in s['positions']]==[q for q in ['Ag⁺','NO₃⁻','Na⁺','Cl⁻'] for _ in range(4)]
        ag,no,na,cl,solid=[int(y.split()[0]) for y in values]
        assert ag+solid==cl+solid==no==na==4 and solid==(4 if x==100 else 0)
    elif key=='balance':
        assert s['conditions']==[700,10,3] and all(abs(c[0]-66-.67*x)<1e-6 for c in s['dots'])
        assert values[-2:]==['2.87%','5.57%']
        assert abs(float(values[0][:-1])-(277-s['dots'][0][1])/46)<=.00501
    else:
        n=.00002*x
        expected=[2*n,65.38*n,63.55*n] if key=='cell' else [2*n,n,2*n]
        for label,y in zip(values,expected):
            assert abs(float(label.split()[0])-y) < (.00000501 if label.endswith('mol') else .00050001)
        if key=='cell':
            assert s['electrodes']==[48-.016*x,48+.016*x]
        else:
            assert bool(s['products'])==bool(x)


def describe(key, step, state):
    x,topic,obs,extra=step
    stats=state['stats']
    if key.startswith('motion'):
        s=state['mode']
        time=stats[0][1]
        title=f'Cl· 与 H₂　/　{s}　·　{topic}'
        sub=animations[key][1]
        caption='微观示意。G3 势能面上的经典计算轨迹，非实测。模拟时间以 fs 计，球径示意，连线不表示键级。'
        params=[('初始相对平动能',state['conditions'][0]),('初始取向',state['conditions'][1]),
                ('碰撞参数',state['conditions'][2]),('模拟时间',time)]
        label=time
    else:
        title=animations[key][0]+'　·　'+topic
        sub=SUB[key]
        caption=NOTES[key]
        label=f'{x:.2f} mL' if key=='ph' else f'{x if key=="ions" else x/10:g}%'
        if key=='ph':
            params=[('盐酸','25.00 mL · 0.0940 mol/L'),('NaOH 溶液','0.1000 mol/L'),('指示剂','酚酞'),('已加碱液',label)]
        else:
            params={
                'ions':[('硝酸银','4 份'),('氯化钠','4 份')],
                'balance':[('温度','700 K'),('总压强','10 bar'),('初始投料','1 mol N₂、3 mol H₂'),('组成读数','未加催化剂')],
                'cell':[('电路','闭合'),('盐桥','KCl'),('两极','锌负极、铜正极')],
                'cell/electrolysis':[('电路','闭合'),('电解质','熔融 NaCl'),('两极','石墨阳极、铁阴极')],
            }[key]+[('演示进度',label)]
    return dict(name=label+' · '+topic,caption=caption,explanation=obs+extra,
                parameters=fields(params),stats=stats,input=[[0,x]],title=title,sub=sub)


def vector_image(t,key,step,entry,stem):
    # The two remaining equilibrium readings stay in the metadata. The four
    # printed values use the same quantity labels as the live composition bar.
    stats=entry['stats'][:4] if key=='balance' else entry['stats']
    position=('已加碱液 ' if key=='ph' else '演示进度 ')+entry['parameters'][-1]['value']
    result=t.evaluate(VECTOR,dict(id='demos/'+key,title=entry['title'],sub=entry['sub'],
                                   position=position,observation=step[2],stats=stats,note=entry["caption"]))
    assert result['stats']==stats,(key,result['stats'],stats)
    svg=result['svg']
    root=ET.fromstring(svg)
    assert not re.search(r'<(script|image|foreignObject|animate|style|a\b)|href=|onload=|url\((?!#)|javascript:|NaN|Infinity|undefined',svg,re.I)
    assert all(t in ''.join(root.itertext()) for t in (position,entry['title'],entry['sub'],entry['caption'],step[2],*(v for _,v in stats)))
    Path(str(stem)+'.svg').write_text(svg)
    return base64.b64decode(result['img'])


def write_group(browser,key,folder):
    identity='demos/'+key
    asset=assets[identity]
    code=asset['key']
    native=(D/(code+'.svg')).is_file()
    assert native == ('svg' in asset['formats']) == (key in CONTROLS)
    errors=[]
    t=browser.new_page(viewport={'width':1440,'height':810},device_scale_factor=1 if native else 2)
    t.on('pageerror',lambda e:errors.append(str(e)))
    t.add_init_script(clock)
    t.add_init_script("""try{localStorage.setItem('chem1:renderer3D','"gpu"')}catch{}""")
    try:
        configure(t,key)
        if not native:
            client=t.context.new_cdp_session(t)
            t.add_style_tag(content=MOTION_STYLE)
            t.evaluate("""()=>{
              const n=document.createElement('div')
              n.className='timeRange'
              for(const s of ['0 fs','模拟时间',document.querySelector('#trajClock').textContent.split(' / ')[1]]){
                const txt=document.createElement('span');txt.textContent=s;n.append(txt)
              }
              document.querySelector('#energyPlot').append(n)
            }""")
            t.wait_for_timeout(150)  # ResizeObserver must refit the WebGL viewport.
        entries=[]
        seen=set()
        snapshots=[]
        seq=SCENES[key]
        assert all(a[0]<b[0] for a,b in zip(seq,seq[1:]))
        for num,step in enumerate(seq,1):
            x,_,observation,_=step
            t.evaluate(SEEK,[CONTROLS.get(key,'#trajAt'),x])
            state=t.evaluate(READ_SCENE)
            check_state(key,x,state)
            entry=describe(key,step,state)
            stem=folder/(code+f'.s{num:02d}')
            if native:
                raw=vector_image(t,key,step,entry,stem)
            else:
                t.evaluate(MOTION_SET,[entry['title'],entry['sub'],observation])
                raw=base64.b64decode(client.send('Page.captureScreenshot',
                    dict(format='webp',quality=100,fromSurface=True,
                         clip=dict(x=0,y=0,width=1440,height=810,scale=2)))['data'])
            assert t.evaluate(READ_SCENE)==state,(key,num,'State changed during capture')
            im=Image.open(io.BytesIO(raw))
            assert im.format=='WEBP' and im.width>=2300 and im.height>=1350,(key,num,im.size)
            assert max(ImageStat.Stat(im.resize((160,100))).stddev)>12,(key,num,'Low contrast')
            sig=hashlib.sha256(raw).hexdigest()
            assert sig not in seen,(key,num,'Duplicate')
            seen.add(sig)
            Path(str(stem)+'.webp').write_bytes(raw)
            snapshots.append(dict(num=num,sha256=sig,size=im.size,scene=state))
            entries.append(entry)
        assert len({e['name'] for e in entries})==len(entries)
        assert not errors,errors
        (folder/(code+'.steps.json')).write_text(json.dumps(entries,ensure_ascii=False,separators=(',',':')))
        (WORK/(key.replace('/','_')+'.seeks.json')).write_text(json.dumps(snapshots,ensure_ascii=False,indent=2))
        print(identity,len(entries),im.size,'SVG + WebP' if native else 'WebGL → WebP',flush=True)
    finally:
        t.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry',action='store_true',help='only generate work/motion-review/steps/')
    parser.add_argument('keys',nargs='*',help='examples: motion/1 ph ions')
    args=parser.parse_args()
    keys=[k.removeprefix('demos/') for k in args.keys] or list(SCENES)
    if any(k not in SCENES for k in keys):
        parser.error('Choose from '+', '.join(SCENES))
    WORK.mkdir(parents=True,exist_ok=True)
    dest=WORK/'steps' if args.dry else D
    dest.mkdir(exist_ok=True)
    # Replace regular files atomically, never overwrite in place. This also
    # leaves previously packaged hard links in the distribution untouched.
    with TemporaryDirectory(dir=WORK) as tmp, sync_playwright() as p:
        stage=Path(tmp)
        browser=launch(p)
        try:
            for k in keys:
                write_group(browser,k,stage)
        finally:
            browser.close()
        for f in sorted(stage.iterdir(),key=lambda p:p.suffix=='.json'):
            f.replace(dest/f.name)
    print('Generated',sum(len(SCENES[k]) for k in keys),'steps in',dest)


if __name__=='__main__':
    main()
