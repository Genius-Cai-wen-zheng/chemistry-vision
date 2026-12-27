import './extra45.css'
import {ic,esc,sup,sub,scenePaused,btn} from './core'

export const extras=[]
const tips45={
 wool:'比较肽链滑移和原位两种情形，追踪浸水与干燥前后氢键的配对。',
 ionicliquid:'逐步改变水分子的影响，判断阴离子的作用对象和纤维素的分散状态。',
 gold:'调到 500 ℃，比较块体金和 2 nm 金的参考熔点，再改变比较温度。',
 cluster:'改变铝原子或电子数，给三种金属簇分别匹配教材中类比的元素。',
 numbering:'给羟基、双键和三键依次定位，翻转主链编号，判断哪个方向更合适。',
 phenoltest:'先判断四种现象，再区分碳酸作用下的浑浊和溴水检验中的白色沉淀。',
 routes:'在四条路线中比较制酸、制醇的支路，找出被共用的中间体，再评价取舍。',
 bromide:'比较原样、取代后的水相和离子对照，判断银离子检验能提供什么证据。',
 decolor:'切换两种不饱和烃和两种有色溶液，比较褪色现象及反应类型。',
 fuelratio:'固定烃的物质的量，改变碳碳键，比较碳的质量分数与耗氧量。',
 fused:'先数各个碳，再标出每个碳连的氢，比较联苯、萘和蒽的分子式。',
 pentanal:'按醛和酮两类列出 C₅H₁₀O 构造，对照碳骨架、官能团类型与位置异构。',
 polaraddition:'先标出羰基两端的电性，再比较甲醇和胺加成后氧、氮的连接位置。',
 sugartest:'比较蔗糖、淀粉和纤维素水解前后的颜色证据，再看葡萄糖对照。',
 pentose:'切换两种糖，比较 2 号碳所连基团，再找出 RNA 和 DNA 中不同的常见碱基。',
 electrolyte:'从二元醇切换到两种单体，点选溶盐、传导与交联所对应的结构。',
 opening:'依次增加含两个碳的片段，追踪开环后保留的羟基和新增的醚键。',
 emission:'先比较掺杂前后的共轭链，再接通发光层电源，区分导电和发光。',
 modify:'对照A、B 两类侧链变化和 C 中的双键，数清醚键、酯基与碳碳双键。',
 transester:'追踪两种颜色的醇残基，找出改性分子 A 中与原甲酯不同的部分。',
 interface:'先区分材料内部的共价连接和界面氢键，再比较氰基与氰离子。',
 graft:'分别接枝、切断主链和改变侧基，比较每个分子的结构单元数。',
 resin:'按产品上的数字或英文简称查材料，比较 2 号与 4 号的单体。',
 monomer:'标出链节边界，比较氯丁橡胶与腈纶要怎样恢复单体的双键。',
 alternating:'放大一段交替共聚链，切换划分方式，解释结构单元数和链节数的差异。',
 lactate:'先观察酯键水解，再依次切断五处连接，核对耗水量与片段数。',
 recrystal:'比较两种溶剂下的析出量，再让杂质同时析出，区分回收量和纯度。',
 gravimetry:'保持物质的量相同，切换 N₂ 和三种卤化银，按原子守恒求元素质量。',
 evidence:'依次查看相对分子质量、红外与氢谱数据，排除不符的 C₃H₈O 异构体。',
 combustion:'逐条分析甲、乙方案的读数，找出反映同一份 CO 的两项数据。',
 hexene:'先求分子式，再移动双键，找出氧化产物只有丙酸的结构。',
 esterbalance:'先让乙醇浓度加倍，再改成水浓度减半。比较两次变化后的 Q / K。',
 reflux:'播放同一小份蒸气的流向，切换回流与蒸馏，比较冷凝液去向。',
 harden:'逐个给油脂的双键加氢，再标出三个酯基，判断产物能否皂化。',
 amine:'在苯胺和铵盐间切换，追踪质子的去向与氮原子的成键数。',
 fold:'从一级读到四级，再切换亚基种类，区别三维构象和多链组合。',
 substrate:'保持二糖不变，切换两种酶，比较匹配关系和水解产物。',
 dimer:'拉近两分子羧酸，数羟基氢和羰基氧之间的虚线，再对照乙酸与丙醇的沸点。',
 carboxyl:'在丙酸中区分羧基氢和 α-H，再比较羧基中羟基与整个羧基的变化。',
 acyl:'保留左侧乙酰基，轮换右侧五种基团，核对每一类化合物的名称。',
 amide:'切换乙酰胺水解的酸碱条件，分别追踪羰基碳和氮的去向。',
 estername:'切换左右两部分，找出一对同分异构的酯，再对照水解产物判断名称。',
 vibration:'播放伸缩示意，比较戊烯和戊炔特征吸收的位置，留意波数轴的方向。',
 order:'从晶体换到液晶和普通液体，比较棒状分子的位置和长轴取向。',
 tube:'点亮两侧边界，逐步卷曲石墨烯，从横截面核对两边何时重合。',
 pincer:'选择紫外光或可见光，播放手柄与钳头的联动，追踪被夹分子的转动。',
 types:'比较冰和金刚石，再看铜和氯化钠，先辨认微粒再推断晶体类型。',
 density:'点选电子云密度峰区，再只看中心位置，说明平面图还缺少哪一维信息。',
 backbone:'对照附录键长，分别按 143 pm 和 123 pm 补键、补氢，比较分子式。',
 methods:'从分子式换到空间结构，逐一切换测定手段，比较每种证据的判断范围。',
 hardness:'选定碳化硅，切换键能、熔点与硬度三张图，比较它在图中的顺序。',
 ferrous:'保留其他还原剂并关掉 Fe²⁺，观察两种信号，再改变邻二氮菲一侧的 pH。',
 rotation:'改变十份混合物中的右旋体占比，找到偏振方向复原的时刻。',
 anisotropy:'比较沿石墨层面和垂直层面的电导率，核对相差多少个数量级。',
 fullerene:'转动碳笼，分辨两种多边形，再分别按共用边和顶点计算数量。',
 neutral:'对照氯气与氯化氢，再切换 C—H 和 Si—H，检查电子对偏向哪一侧。',
 size:'在氯分子内和分子间分别选择核间距，核对不同半径怎样定义。',
 oxygen:'点选两个最高的已占轨道，数未成对电子，再与磁性现象和谱带对应。',
 mbth:'让参照和待测样品保持同色，改变干扰条件，检验同色是否能推出同浓度。',
 air:'对同一批目标分子切换通风、吸附和化学转化，追踪分子的最终去向。',
 doublet:'从低分辨到高分辨，观察黄带和强度曲线，读出两个峰的波长差。',
 diffraction:'从一个落点开始累积图样，再切到均匀对照，解释环状分布说明了什么。',
 levels:'对照第四电子层和第四能级组，数出方框，核对第四周期的元素个数。',
 trend:'点选同一周期的相邻元素，切换三个参数，找出第一电离能的例外。',
 polarize:'切换四种卤化银，比较实测键长与离子半径之和，再联系电子分布偏移。',
 hydrides:'先遮住第 2 周期的点，预测同族变化，逐族揭示并找出例外。',
 alloy:'将上层移过一格，再对照置换和填隙情形，找出哪些位置发生了变化。',
 molecular:'切换碘和干冰，由分子中心数出实际分子数，再换图标数原子。',
 silicate:'比较独立、链状和网络中的桥氧，每个四面体各能分到几个氧？',
 radical:'逐步数两侧自由基，再到终止步骤，切换结合方式判断能否再生氯自由基。',
 benzylic:'比较甲苯、乙苯和叔丁基苯，先数与苯环直接相连的碳上的氢，再判断产物。',
 bromine:'逐份增加可反应的溴，比较乙烯和乙炔的碳碳键以及剩余溴的量。',
 ethanol:'选出消去和氧化两种转化，对照红色断键位置，判断失去的是哪一个氢。',
 surfactant:'追踪亲水基和亲油基，播放油污离开织物的过程，辨认小油滴外层的基团。',
 series:'改变第二个分子的碳数，再换成环与烯，检查相差 CH₂ 是否足够。',
 xylene:'依次把甲基放在第 2 至 6 位，比较哪些位置命名时可以合并。',
 boiling:'分别选择甲醇组和乙醇组，比较相对分子质量和沸点之差。',
 aspirin:'比较水解前后的两种检验信号，再揭示结构，检查哪些结论能由证据支持。',
 drift:'先撤去电压观察电子运动，再交换两端电势，判断电流与电子漂移的方向。',
 heme:'拖动载氧前后的位置，对照卟啉环平面，数一数直接与铁配位的原子。',
 chelate:'在三类配体间切换，逐个点亮配位键，比较配体数与配位数。',
 iso:'对照两组 AX₃ 型离子，核对总价电子数和中心原子上的孤电子对。',
 uv:'把波长从 300 nm 调到 400 nm，比较每摩尔光子的能量与常见键能。',
 bilayer:'拖动滑块排齐磷脂，突出亲水端，说明两个叶层的方向为什么相反。',
 lines:'点选红光和紫光两条谱线，比较能级差，再切换吸收和发射方向。',
 fill:'把原子序数从 6 调到 8，数未成对电子。再查看铬和铜的 4s 轨道。',
 jump:'分别选择钠、镁、铝，找出电离能相对跃升最大的一步。',
 carbonyl:'先看部分电荷，预测甲醛与氨基之间的新键，再用产物核对。',
 distance:'拖动核间距找到能量最低点，继续靠近时观察作用方向。',
 pairs:'切换甲烷、氨和水，隐藏孤电子对后比较分子形状和键角。',
 donor:'选择银氨配离子和铵离子，先辨认孤电子对供体，再看成键结果。',
 hbonds:'换成邻位和对位两种异构体，打开氢键标注，解释沸点差异。',
 color:'让待测管和不同标准管并排，先估计浓度区间再核对。',
 repeat:'让有序排列向右移动一格或两格，再加入空位，比较同类粒子的重合数。',
 lattice:'依次查看 NaCl、NaBr、NaI 的离子间距、晶格能与熔点变化。',
 lcd:'将偏振片调至正交，切换电场，比较屏幕明暗和偏振方向。',
 xyz:'只改一项分数坐标，比较相同坐标差在三条晶轴上对应的长度。',
 chain:'换一个甲基作为起点，追踪最长碳链，再比较两个编号方向。',
 cis:'交换右侧基团位置，对比 1-丁烯和 2-丁烯能否形成顺反异构体。',
 replace:'换一个碳骨架，依次选取代位置，检查哪些氢得到同一种一氯代物。',
 butanol:'从七种构造开始，依次加入红外和氢谱证据，记录还剩几种。',
 beta:'切换取代和消去两条路径，追踪溴与相邻碳上氢原子的去向。',
 tracer:'标记乙醇中的氧，逐步看成键变化，判断标记留在水还是酯中。',
 pairing:'换一对互补碱基，找出糖、磷酸基团和碱基，再数氢键。',
 dipeptide:'交换甘氨酸与丙氨酸的次序，比较肽键和两端基团。',
 adhesive:'点选单体中的三个官能团，比较聚合前后哪部分连接发生变化。',
 retro:'从目标酯逆推醇和酸，再换前体路线，比较碳原子去向。',
 spectrum:'在红外和氢谱之间切换，点选峰或积分柱，核对结构中的对应部位。',
 polymer:'改变链节数，比较聚苯乙烯与尼龙的聚合度，再核对脱水数。',
 lithium:'切换充电和放电，追踪锂离子方向，再查看聚合物内的迁移。',
 area:'把立方体每棱三等分，先保持紧贴再分开，比较暴露的表面积。',
 ring:'点选两种环式和链式结构，对照碳编号，找出 1 号碳上的变化。',
 amino:'选择甘氨酸或丙氨酸，改变酸碱条件，判断两端基团和净电荷。',
 overlap:'缩短原子间距，切换正面和侧向重叠，比较重叠区相对核间轴的位置。',
 phenol:'对照苯酚和苯甲醇，标出羟基与苯环的连接位置，再比较取代部位。',
 vectors:'切换水与二氧化碳，再把等键模型的键角拉到 180°，观察合箭头。',
 mirror:'播放镜像的 12 个旋转方位，换成两个相同取代原子后重新比较。',
 share:'切换铜与氯化钠晶胞，点选顶点、棱心和面心核对各自贡献。',
 neighbor:'选择 CaF₂，交替以钙和氟离子为中心，转动图形并比较最近邻数。',
 crown:'依次选择 Li⁺、Na⁺、K⁺，平移到冠醚中心，比较各环的空腔尺寸。',
 mass:'点选戊烷的 43 和 72 两个峰，再到丙烯酸酯谱图寻找分子离子峰。',
 paper:'改变两组分迁移快慢的差异，播放展开过程，判断何时会只见一个斑点。',
 element:'从碳氢氮三种元素开始，依次求出氧的质量、实验式和分子式。',
 aldehyde:'切换两种氧化剂，观察乙醛和丙酮两侧是否出现相同的阳性信号。',
 soap:'逐个标出水解的酯基，核对消耗的碱和生成的脂肪酸钠的量。',
 affinity:'对照氮和氧，再比较氟与氯，指出哪些气态原子得电子时需要吸热。',
 bonds:'选择碳碳键，比较单键、双键和三键的长度与键能是否成倍变化。',
 hybrid:'由甲烷切换到乙烯和乙炔，数一数每个碳留下几个未杂化 p 轨道。',
 flow:'拉近带电棒，再改变电荷符号，观察哪股细流发生明显偏转。',
 ligands:'固定中心离子，点选不同配体，比较配离子电荷和溶液颜色。',
 band:'对比纯硅、掺砷硅和掺镓硅，追踪受激电子并找出空穴。',
 dipole:'分别选择三种作用，拉近分子，观察正、负电荷重心怎样改变。',
 ice:'分别标出中心水分子提供和接受的氢键，再按两个分子共享核算。',
 iron:'保持 Fe³⁺ 和 SCN⁻ 同时存在，只改酸度，检查显色能否受到干扰。',
 stack:'先堆两层，再选择第三层回到 A 或移到 C，追踪重复周期。',
 silica:'从晶体硅切换到二氧化硅，先看一条 Si—O—Si，再展开四条分支，说明为何氧硅比是 2 ∶ 1。',
 shuttle:'切换酸碱条件，播放环的移动，比较位点 2 质子化前后的优先位置。',
 bragg:'把掠射角设为 30°，切换三种晶面间距，观察合成波何时消失。',
 skeletal:'先数折点和线端，再标碳补氢，留意氯乙烷中标有 Cl 的一端。',
 groups:'点选两幅结构中的 —OH，比较与它直接相连的是哪一类碳。',
 diene:'切换 1,2-加成和 1,4-加成，核对产物中保留双键的位置。',
 cleave:'改变双键两侧碳所连的氢数，先预测氧化产物再核对。',
 benzene:'依次显示 σ 骨架、六个 p 轨道和离域大 π 键，拖动倾角观察。',
 addition:'对照丙烯和乙烯的双键两端，预测 H、Cl 分别连到哪个碳上。',
 alcohol:'比较三种醇，先找羟基和相连碳上的氢，再判断能否生成醛或酮。',
 starch:'分别选择未水解、部分水解和完全水解，比较两份样品的特征信号。',
 ester:'比较水、酸性和碱性三种条件，揭示产物，圈出生成羧酸盐的一项。',
 network:'把单体可聚合双键数改为两个，逐步添加链间桥，观察网络形成。',
 aldol:'追踪两分子乙醛的四个碳，指出加成后新增的键以及脱水后的位置。',
 unsat:'先算校正氢数，再显示不饱和度分配，比较一个环与一个双键的贡献。',
 identify:'换一个未标名样品，逐项揭示证据，记录最少几项可以唯一判断。',
 nmr:'比较苯和丙酮的氢谱，再点选乙酸乙酯各组信号，核对等效氢数。',
 sidechain:'逐一替换主链旁的酯基片段，检查主链连接和聚合度有没有变化。',
 exchange:'让树脂依次结合三个钙离子，核对每次释放的 H⁺ 数和电荷守恒。',
 protect:'先查看直接氧化的风险，再按保护、转化、恢复三步追踪双键。',
}

// Fixed drawing coordinates keep the same relationships on a whiteboard and in a slide.
const teal='#087b6e',navy='#1b3c56',gray='#546d81',mint='#e0f4ed',ice='#f0f5f9',edge='#cad9e3',blue='#2d64a9',amber='#ad531e',sand='#fff1e3',purple='#74489b',lilac='#f3edfb',rose='#ae3450'
const join=(n,f)=>Array.from({length:n},(_,i)=>f(i)).join('')
const line=(x,y,X,Y,c=gray,w=3,dash='')=>`<line x1="${x}" y1="${y}" x2="${X}" y2="${Y}" stroke="${c}" stroke-width="${w}" stroke-linecap="round"${dash?` stroke-dasharray="${dash}"`:''}/>`
const rect=(x,y,w,h,c=ice,r=12,stroke='none',sw=1.5)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}" rx="${r}" stroke="${stroke}" stroke-width="${sw}"/>`
const circ=(x,y,r,c,s='none',sw=2)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${c}" stroke="${s}" stroke-width="${sw}"/>`
const path=(d,c=gray,w=3,fill='none',dash='')=>`<path d="${d}" fill="${fill}" stroke="${c}" stroke-width="${w}" stroke-linejoin="round" stroke-linecap="round"${dash?` stroke-dasharray="${dash}"`:''}/>`
const text=(x,y,t,c=navy,sz=22,wt=550,anchor='middle')=>`<text x="${x}" y="${y}" dy=".34em" text-anchor="${anchor}" font-size="${sz}" font-weight="${wt}" fill="${c}">${esc(t)}</text>`
const tag=(x,y,w,t,c=teal,bg=mint,sz=20)=>rect(x-w/2,y-20,w,40,bg,10)+text(x,y,t,c,sz,640)
const arrow=(x,y,X,Y,c=teal,w=3,dash='')=>{
 const len=Math.max(.01,Math.hypot(X-x,Y-y)),u=(X-x)/len,v=(Y-y)/len,b=X-u*13,d=Y-v*13
 return line(x,y,b,d,c,w,dash)+path(`M${b-v*6} ${d+u*6} L${X} ${Y} L${b+v*6} ${d-u*6} Z`,c,2,c)
}
const bond=(x,y,X,Y,n=1,c=navy,w=3)=>{
 const len=Math.max(.01,Math.hypot(X-x,Y-y)),u=(X-x)/len,v=(Y-y)/len
 return join(n,i=>{const d=9*(i-(n-1)/2);return line(x-d*v,y+d*u,X-d*v,Y+d*u,c,w)})
}
const node=(x,y,txt,c=teal,r=27,sz=24)=>circ(x,y,r,c)+text(x,y,txt,'white',sz,650)
const select=(k,v,title,body)=>`<g data-choose="${k}" data-value="${v}" role="button" tabindex="0" aria-label="${esc(title)}">${body}</g>`
const choice=(k,label,items,cur,cols=(items.length>4?Math.ceil(items.length/2):items.length))=>`<div><label>${label}</label><div class="x45-row" role="group" aria-label="${esc(label)}" style="--xcols:${cols}">${items.map((t,i)=>`<button type="button" data-choose="${k}" data-value="${i}" aria-pressed="${cur===i}">${t}</button>`).join('')}</div></div>`
const dial=(k,label,val,lo,hi,shown=val,play=false)=>`<div><label>${label}<b data-read="${k}">${shown}</b></label><div class="x45-range">${[-1,1].map(i=>`<button type="button" aria-label="${i<0?'减少':'增加'}${esc(label)}" data-choose="${k}" data-value="${val+i}"${(i<0?val<=lo:val>=hi)?' disabled':''}>${ic(i<0?'Minus':'Plus')}</button>`).join(`<input type="range" aria-label="${esc(label)}" min="${lo}" max="${hi}" value="${val}" data-slider="${k}">`)}${play?`<button type="button" class="x45-play" aria-label="播放变化" data-play="${k}">${ic('Play')}</button>`:''}</div></div>`

const further={numbering:[28],backbone:[131],silicate:[104],routes:[121],mass:[158],ferrous:[81,83],hydrides:[74],ice:[75,76,77],hybrid:[48,49],pairs:[44,49,51,52,54],bilayer:[58],bonds:[45],neutral:[26],overlap:[40],lithium:[152],donor:[64],ligands:[66],drift:[68],band:[69],neighbor:[62,63],trend:[22,24,26],jump:[23],aldol:[154],protect:[154],lines:[3],doublet:[6],fill:[12,13,14],adhesive:[105],modify:[105],fold:[99],reflux:[94],aldehyde:[78],starch:[79],sugartest:[79,80],beta:[55,52],bromide:[56],ethanol:[52,63,64],phenoltest:[66,68],radical:[26],xylene:[65]}
function exhibit(id,name,lesson,page,keywords,initial,scene){
 extras.push({id:'x'+lesson[0]+'-'+id,name,lesson,ref:[Number(lesson[0])-1,page],refs:(further[id]||[]).map(p=>[Number(lesson[0])-1,p]),keywords:keywords.split(' '),tip:tips45[id],describe(){const t=scene({...initial});return {question:t[6],guide:t[7]}},render(root,onPage){
  root.innerHTML=`<div class="x45"><div class="x45-body"><div class="x45-main"><div class="x45-heading"></div><div class="x45-figure"></div><div class="x45-stat" aria-live="polite"></div><div class="x45-caption"></div></div><div class="x45-side"><div class="x45-controls"></div><div class="x45-q"><strong>${ic('Lightbulb')}课堂追问</strong><p></p><p class="x45-note" hidden></p></div><div class="x45-bottom"><button type="button" data-reveal></button><button type="button" data-reset>${ic('RotateCcw')}复位</button></div></div></div></div>`
  const box=root.firstElementChild,el=q=>box.querySelector(q),controls=el('.x45-controls')
  let s={...initial},show=false,playing='',timer=null
  const stop=()=>{clearInterval(timer);timer=null;playing=''}
  function draw(sliding=false){
   const [title,subtitle,figure,stats,caption,settings,question,detail,stepPage]=scene(s)
   if(stepPage){
    box.dataset.currentPage=`page:${Number(lesson[0])-1}:${stepPage}`
    onPage?.(stepPage)
   }else delete box.dataset.currentPage
   const focus=box.contains(document.activeElement)&&document.activeElement.dataset?.choose
      ?[document.activeElement.dataset.choose,document.activeElement.dataset.value,document.activeElement.tagName]:null
   const sourceLabel=stepPage?btn(box.dataset.currentPage,'BookOpen',subtitle,'x45-source'):`<span>${subtitle}</span>`
   el('.x45-heading').innerHTML=`<h2>${title}</h2>`+sourceLabel
   el('.x45-figure').innerHTML=`<svg viewBox="0 0 780 320" aria-label="${esc(title)}">${figure}</svg>`
   el('.x45-stat').innerHTML=stats.map(([k,v])=>`<div><b>${v}</b><span>${k}</span></div>`).join('')
   el('.x45-caption').innerHTML=ic('Info')+`<div>${caption}</div>`
   if(!sliding)controls.innerHTML=settings
   else{
    // Keep the active range input mounted while a finger is on the glass.
    const tmp=document.createElement('div');tmp.innerHTML=settings
    const current=controls.querySelectorAll('[data-read],button,input')
    for(const [i,newEl] of [...tmp.querySelectorAll('[data-read],button,input')].entries()){
     const old=current[i]
     if(old?.matches('input'))old.value=newEl.value
     else if(old)old.replaceWith(newEl)
    }
   }
   if(playing){const btn=el(`[data-play="${playing}"]`);if(btn){btn.innerHTML=ic('Pause');btn.setAttribute('aria-label','暂停变化')}}
   el('.x45-q p').textContent=question
   el('.x45-note').textContent=detail
   el('.x45-note').hidden=!show
   const reveal=el('[data-reveal]')
   reveal.innerHTML=ic(show?'EyeOff':'Eye')+(show?'收起点拨':'查看点拨')
   reveal.className=show?'chosen':'primary'
   reveal.setAttribute('aria-expanded',String(show))
   if(focus)el(`${focus[2].toLowerCase()}[data-choose="${focus[0]}"][data-value="${focus[1]}"]`)?.focus({preventScroll:true})
  }
  function act(e){
   const hit=e.target.closest('[data-choose],[data-play],[data-reveal],[data-reset]')
   if(!hit||hit.disabled)return
   const {choose,value,play}=hit.dataset,oldPlay=playing
   stop()
   if(choose)s[choose]=Number(value)
   else if(hit.hasAttribute('data-reset')){s={...initial};show=false}
   else if(hit.hasAttribute('data-reveal'))show=!show
   else if(play&&play!==oldPlay){
    const slider=el(`[data-slider="${play}"]`),max=Number(slider.max)
    if(s[play]===max)s[play]=Number(slider.min)
    playing=play
    timer=setInterval(()=>{
     if(!box.isConnected){stop();return}
     if(scenePaused())return
     s[play]++;if(s[play]>=max)stop()
     draw(true)
    },Math.max(155,Math.min(900,5000/(max-Number(slider.min)))))
   }
   draw()
  }
  box.addEventListener('click',act)
  box.addEventListener('keydown',e=>{if(e.target.matches('g[data-choose]')&&['Enter',' '].includes(e.key)){e.preventDefault();act(e)}})
  box.addEventListener('input',e=>{if(e.target.dataset.slider){stop();s[e.target.dataset.slider]=Number(e.target.value);draw(true)}})
  draw()
  return ()=>{stop();box.remove()}
 }})
}


// 411. Wavelengths rounded as in fig. 1-1-2. Only the four visible lines on that plate are represented.
exhibit('lines','氢原子谱线与跃迁','411',4,'氢原子光谱 玻尔 激发态 电子层 能级 光子 频率',{n:0,abs:0},({n,abs})=>{
 const wl=[656,486,434,410],colors=['#ff665c','#5ce6ff','#8c9aff','#bd87fa'],names=['红','蓝绿','蓝紫','紫']
 const from=n+3,a=abs?2:from,b=abs?from:2,w=wl[n],nu=2.998e17/w
 const levels=[282,209,144,97,55]
 let fig=rect(4,8,332,304,ice,17)+text(24,22,'氢原子能级示意',gray,20,500,'start')
 fig+=join(5,i=>line(107,levels[i],308,levels[i],i==0||i==n+1?teal:'#a6b8ca',3.5)+text(57,levels[i],`n = ${i+2}`,i===n+1?teal:navy))
 fig+=arrow(150+n*40,levels[a-2],150+n*40,levels[b-2]+(abs?6:-6),teal,5)+circ(150+n*40,levels[a-2],8,amber)
 fig+=rect(355,8,421,304,'#12263e',17)+text(374,39,abs?'相应的吸收波长':'可见区的发射谱线','#c6dce8',21,520,'start')
 fig+=rect(376,86,378,129,'#080e1c',6)
 const xx=w=>392+1.26*(w-390)
 for(const i of [3,2,1,0]){
  const x=xx(wl[i]),c=colors[i]
  fig+=select('n',i,wl[i]+' nm',rect(x-15,78,30,144,'transparent',0)+`<g opacity="${i===n?1:.4}">`+line(x,90,x,211,c,i===n?5:2.5)+`</g>`+(i===n?`<g class="x45-pulse">${rect(x-7,87,14,127,c,6)}</g>`:'')+text(x,232+(i===2?29:0),wl[i],c,19))
 }
 fig+=text(566,289,`波长 λ / nm　·　${names[n]}光`,'white',20)
 return [`n = ${a} → n = ${b}　${abs?'吸收':'发射'}光子`,'|ΔE| = hν = hc/λ',fig,
  [['波长',w+' nm'],['频率 / Hz',(nu/1e14).toFixed(2)+' × 10¹⁴'],['单个光子能量 / J',(nu*6.626e-15).toFixed(2)+' × 10⁻¹⁹']],
  '点选谱线或右侧的电子层。谱线位置按图 1-1-2 的整数波长标注，能级间距仅作示意。',
  choice('abs','跃迁方向',['发射','吸收'],abs)+choice('n','与 n = 2 配对的电子层',[3,4,5,6].map(v=>'n = '+v),n,2),
  '同一对能级之间，改变跃迁方向会改变光子的波长吗？',
  '不会。两能级的能量差绝对值相同，只是原子吸收或释放能量的方向相反。能量差越大，频率越高，波长越短。']
})

// 412. Neutral ground-state configurations. The two exceptions below are checked explicitly.
exhibit('fill','基态原子的轨道排布','412',15,'电子排布式 泡利不相容原理 洪特规则 未成对电子 铬 铜',{z:8},({z})=>{
 const symbol='H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr'.split(' ')[z-1]
 const orbitals=[['1s',1],['2s',1],['2p',3],['3s',1],['3p',3],['4s',1],['3d',5],['4p',3]]
 let left=z,unpaired=0,pairs=0,conf=[],special=z===24||z===29
 let fig=rect(5,6,770,308,ice,16)
 orbitals.forEach(([label,size],i)=>{
  const count=Math.min(left,(i===5&&special)?1:size*2)
  left-=count
  const unp=Math.min(count,2*size-count)
  unpaired+=unp;pairs+=Math.max(0,count-size)
  if(count)conf.push(label+sup(count))
  const x=i<4?28:364,y=50+(i%4)*73
  fig+=text(x,y,label+(count?sup(count):''),!count?gray:unp?amber:teal,24,650,'start')
  fig+=join(size,j=>{
   let X=x+70+j*63,occupied=j<count,paired=j+size<count
   return rect(X,y-28,57,56,!occupied?'white':paired?mint:sand,7,!occupied?edge:paired?'#a2d8c9':'#eeccab')+
    (occupied?arrow(X+(paired?17:28),y+15,X+(paired?17:28),y-16,paired?teal:amber,3):'')+(paired?arrow(X+40,y-15,X+40,y+16,teal,3):'')
  })
 })
 const ordered=conf.slice().sort((a,b)=>a[0]-b[0]||'spd'.indexOf(a[1])-'spd'.indexOf(b[1]))
 return [`${symbol}　${ordered.join(' ')}`,'基态 · 中性原子',fig,
 [['原子序数',z],['已配对电子',2*pairs],['未成对电子',unpaired]],
 '每框代表一个轨道。橙色框有一个电子，绿色框中两个电子自旋相反。按电子层书写排布式，方框按构造原理的填充顺序分列。',
 dial('z','原子序数',z,1,36,symbol+' · '+z,true)+`<div><label>典型原子</label><div class="x45-row" style="--xcols:4">${[6,7,8,11,18,19,24,29].map((n,i)=>`<button type="button" data-choose="z" data-value="${n}" aria-pressed="${n===z}">${['C','N','O','Na','Ar','K','Cr','Cu'][i]}</button>`).join('')}</div></div>`,
 special?'铬、铜原子的 4s 轨道为什么只有一个电子？':'比较碳、氮、氧的 2p 轨道，为什么多加一个电子后未成对电子数反而会减少？',
 special?'3d 和 4s 能量相近，需看原子整体能量。基态铬为 3d⁵4s¹，基态铜为 3d¹⁰4s¹，分别对应 3d 半充满和全充满。':'等能的三个 2p 轨道先由自旋平行的电子分占。氮的三个 2p 电子都未配对，氧的第四个 2p 电子开始与已有电子配对。']
})

// 413. Exercise 5 on p. 29, kJ per mole. Keep exact textbook values.
exhibit('jump','逐级电离能的突变','413',29,'第一电离能 元素周期律 价电子 原子结构',{metal:1,step:1},({metal,step})=>{
 const metals=['Na','Mg','Al'],values=[[496,4562,6912,9543],[738,1451,7733,10540],[577,1817,2745,11575]]
 const row=values[metal],x=i=>150+i*170,y=v=>280-v*.0195
 const before=metals[metal]+(step?sup((step>1?step:'')+'+'):'')
 const after=metals[metal]+sup((step?step+1:'')+'+')
 let fig=text(12,18,'电离能 / (kJ·mol⁻¹)',gray,20,530,'start')
 for(const v of [0,3000,6000,9000,12000])fig+=line(64,y(v),757,y(v),edge,1.3)+text(57,y(v),v,gray,17,500,'end')
 fig+=join(4,i=>{
  const hi=i===metal+1,c=hi?amber:teal
  return select('step',i,'第'+(i+1)+'电离能',rect(x(i)-68,28,136,278,'transparent',0)+rect(x(i)-41,y(row[i]),82,280-y(row[i]),c,6)+text(x(i),y(row[i])-17,row[i],c,23,680)+text(x(i),300,'I'+sub(i+1),i===step?navy:gray,23,640)+(i===step?rect(x(i)-47,y(row[i])-5,94,289-y(row[i]),'none',9,navy,3):''))
 })
 return [`${before}(g) → ${after}(g) + e⁻`,'气态基态微粒 · 逐级失电子',fig,
 [['本级电离能 / (kJ·mol⁻¹)',row[step]],['与上一级相比',step?(row[step]/row[step-1]).toFixed(2)+' 倍':'第一级'],['移去电子的能级',step>metal?'2p':metal===2&&step===0?'3p':'3s']],
 '点选柱形读取该级电离能。橙色柱表示开始移去第二层电子，深色轮廓表示当前选中值。纵轴从零起，各元素共用同一刻度。',
 choice('metal','第三周期的元素',metals,metal)+choice('step','第几次电离',['I₁','I₂','I₃','I₄'],step),
 '从钠换到镁和铝，最大幅度的相对跃升出现在第几次电离？',
 '钠、镁、铝分别有一、二、三个第三层电子。将它们全部移去后，下一次要移去距核更近、受到更强吸引的内层电子。']
})

exhibit('carbonyl','甲醛与氨基的成键部位','41P',32,'甲醛 氨基 电负性 部分电荷 羰基 加成反应',{stage:1},({stage})=>{
 const done=stage===3,marked=stage>0&&!done,active=stage===2
 let fig=rect(9,18,762,282,ice,18)
 const t=(x,y,s,c=navy)=>text(x,y,s,c,34,650)
 if(!done){
  fig+=t(83,150,'R')+bond(104,150,156,150)+t(180,150,'N',teal)+bond(181,174,181,214)+t(180,242,'H')+
  bond(204,150,269,150,1,marked?amber:navy)+t(295,150,'H',blue)+t(382,150,'＋',gray)+
  t(505,150,'C',blue)+bond(528,150,624,150,2,marked?amber:navy)+t(652,150,'O',teal)+bond(488,133,454,90)+bond(488,168,454,211)+t(437,68,'H')+t(437,233,'H')
  if(marked)fig+=join(4,i=>text([180,294,504,653][i],106,['δ⁻','δ⁺','δ⁺','δ⁻'][i],i===0||i===3?teal:blue,24,680))
  if(active)fig+=path('M175 82 Q343 -43 503 82',teal,3,'none','7 7')+path('M294 178 Q456 388 651 178',blue,3,'none','7 7')
 }else{
  fig+=t(114,155,'R')+bond(139,155,217,155)+t(244,155,'N',teal)+bond(245,180,245,224)+t(244,249,'H')+
   bond(269,155,364,155,1,amber,6)+t(390,155,'C',blue)+bond(391,129,391,91)+t(390,67,'H')+bond(391,180,391,221)+t(390,246,'H')+
   bond(415,155,490,155)+t(516,155,'O',teal)+bond(544,155,621,155,1,amber,6)+t(648,155,'H',blue)
   fig+=text(315,120,'新键',amber,20)+text(582,120,'新键',amber,20)
 }
 return [['识别相邻基团','比较电负性','配对带部分异号电荷的原子','检查加成后的连接'][stage],'R 代表有机基团',fig,
 [['氨基一侧',done?'N—C':'N—H'],['羰基一侧',done?'C—O':'C＝O'],['碳的成键数','4']],
 done?'橙色标出新生成的 C—N 和 O—H 键。示意式追踪原子连接变化，不表示反应的实际历程。':'蓝色和绿色区分两组原子。δ 表示部分电荷，虚线仅标出预期的新连接。按教材简化为一个氨基与一分子甲醛。',
 dial('stage','结构推断',stage,0,3,`${stage+1} / 4`,true)+choice('stage','直接查看',['原有连接','部分电荷','预测连接','加成产物'],stage,2),
 '已知氧的电负性大于碳，氮的电负性大于氢，预期哪两个重原子之间成键？',
 '羰基碳带部分正电荷，氨基氮带部分负电荷，可形成 C—N 键。电负性提供初步判断，反应是否发生还取决于其他结构与条件。']
})


exhibit('distance','两个氢原子靠近时','421',39,'核间距 共价键 键长 氢分子 能量最低',{r:53},({r})=>{
 const pm=r*2,x=n=>72+(n-30)*1.79,v=n=>(1-Math.exp(-.019*(n-74)))**2-1,y=n=>133-127*v(n)
 const phase=pm===74?'平衡距离':pm<74?'净排斥':'净吸引'
 const dx=pm*.32,center=630
 let fig=text(7,19,'相对能量 / (kJ·mol⁻¹)',gray,19,530,'start')+arrow(72,276,72,42,gray,2)+arrow(71,133,466,133,gray,2)+text(61,133,0,gray,19,500,'end')+
 text(62,260,'−436',gray,19,530,'end')+line(74,260,x(74),260,edge,2,'6 5')+line(x(74),136,x(74),260,edge,2,'6 5')+
 text(x(74),111,'74',teal,20,640)+text(395,210,'核间距 / pm',gray,19)+
 path('M'+Array.from({length:211},(_,i)=>[x(i+30),y(i+30)].join(' ')).join('L'),teal,4)+circ(x(74),260,6,teal)+
 line(x(pm),y(pm),x(pm),281,amber,1.8,'4 5')+circ(x(pm),y(pm),8,amber,'white',2)+tag(x(pm),294,63,pm,amber,sand)+
 rect(485,16,289,288,ice,16)+text(center,47,'核间距示意',gray,21)
 for(const d of [-dx,dx]){
  fig+=`<g opacity=".15">${circ(center+d,147,61,teal)}</g>`+circ(center+d,147,7,teal)+text(center+d,147,'+', 'white',12)
 }
 if(pm!==74){
  const dir=pm>74?1:-1
  fig+=arrow(578-dir*19,224,578+dir*19,224,amber)+arrow(688+dir*19,224,688-dir*19,224,amber)
 }
 fig+=tag(center,267,152,phase,amber,sand)
 return ['H₂ 的势能曲线','按 1 mol H₂ 计 · 教材示意值',fig,
 [['当前核间距',(pm/1000).toFixed(3)+' nm'],['平衡键长','0.074 nm'],['教材图示能量差 / (kJ·mol⁻¹)','436']],
 '按图 2-1-1 取远离时为零点，436 kJ·mol⁻¹ 为教材示意能量差。Morse 曲线只示趋势，不用于测定真实势阱深度。',
 dial('r','改变核间距',r,15,120,pm+' pm')+
 `<div><label>比较三个位置</label><div class="x45-row" style="--xcols:3">${[21,37,106].map((n,i)=>`<button type="button" data-choose="r" data-value="${n}" aria-pressed="${r===n}">${['过近','最低点','相距较远'][i]}</button>`).join('')}</div></div>`,
 '把核间距从远处逐渐缩小，体系能量会一直降低吗？',
 '在平衡距离附近，吸引和排斥的作用抵消。距离更短时排斥占优，能量反而升高。最低点的横坐标给出平衡键长。']
})

exhibit('pairs','孤电子对与分子形状','422',53,'价电子对互斥理论 VSEPR 孤电子对 键角 甲烷 氨 水',{m:1,mode:0},({m,mode})=>{
 const names=['CH₄','NH₃','H₂O'],centers=['C','N','O'],angles=['109°28′','107.3°','104.5°'],shapes=['正四面体形','三角锥形','角形']
 let fig=''
 for(let j=0;j<3;j++){
  const x=134+j*256,y=154
  let g=rect(x-121,6,242,308,m===j?mint:ice,16,m===j?'#9fdbcd':'none',2)+text(x,33,names[j],navy,25,670)
  // Conventional stereochemical drawing. Two ordinary bonds in the plane,
  // plus adjacent solid and hashed wedges. Lone pairs replace the latter.
  const half=[Math.acos(-1/3),107.3*Math.PI/180,104.5*Math.PI/180][j]/2
  const u=94*Math.sin(half),v=94*Math.cos(half)
  const pos=[[-u,v],[u,v],[46,-73],[-46,-73]]
  for(let i=0;i<4;i++){
   const [dx,dy]=pos[i],X=x+dx,Y=y+dy,lone=i>=4-j
   if(lone){
    if(mode===0)g+=`<g transform="translate(${x+dx*.75} ${y+dy*.72}) rotate(${i===3?-32:32})"><ellipse rx="21" ry="30" fill="#eee2fb" stroke="${purple}" stroke-width="1.5"/>${circ(-6,-3,4,purple)+circ(6,-3,4,purple)}</g>`
   }else{
    if(i<2)g+=line(x,y,X,Y,gray,4)
    else if(i===2)g+=path(`M${x} ${y}L${X-12} ${Y-7.56}L${X+12} ${Y+7.56}Z`,gray,1,gray)
    else g+=join(7,k=>{
     const t=.305+.071*k,cx=x+dx*t,cy=y+dy*t
     return line(cx-12*t,cy+7.56*t,cx+12*t,cy-7.56*t,gray,2.7)
    })
    g+=circ(X,Y,21,'white',gray)+text(X,Y,'H',gray,20)
   }
  }
  g+=node(x,y,centers[j],teal)
  g+=text(x,261,mode?shapes[j]:`${4-j} 个成键方向 ＋ ${j} 对孤电子对`,mode?teal:purple,mode?23:16,600)
  g+=text(x,291,angles[j],navy,21)
  fig+=select('m',j,names[j],g)
 }
 return [names[m]+'　'+shapes[m],'四个空间取向 · 楔线示意',fig,
 [['中心原子的孤电子对',m+' 对'],['成键方向',4-m],['教材键角',angles[m]]],
 '实楔朝前，虚楔朝后，普通线在纸面内。紫色椭圆示意孤电子对。纸面角不能代替实际键角。',
 choice('m','选中一个分子',names,m)+choice('mode','比较两种视角',['显示孤电子对','只看原子'],mode),
 '三个中心原子周围都是四个取向，分子形状和键角为什么不同？',
 '分子形状只看原子的位置。孤电子对占据空间，对成键电子对的排斥较强，氨和水的键角都小于理想四面体角。']
})

exhibit('donor','配位键的电子对来自哪里','423',65,'配位键 配体 中心离子 银氨配离子 孤电子对 铵离子',{m:0,done:0},({m,done})=>{
 const formula=['[Ag(NH₃)₂]⁺','[Cu(H₂O)₄]²⁺','NH₄⁺'][m],cnt=[2,4,1][m],central=['Ag⁺','Cu²⁺','H⁺'][m],lig=m===1?'H₂O':'NH₃',donor=m===1?'O':'N'
 const x=390,y=160
 let fig=rect(6,6,768,308,ice,18)
 if(m===2&&done){
  for(const [u,v] of [[0,49],[0,-49],[-111,0],[111,0]]){
   const X=x+u*1.64,Y=y+v*2
   fig+=line(x,y,X,Y,teal,5)+node(X,Y,'H',teal,25)
  }
  fig+=node(x,y,'N',blue,35,27)+path('M160 35H148V285H160 M620 35H632V285H620',navy,3)+text(654,39,'+',navy,28)
 }else{
  for(let j=0;j<cnt;j++){
   const dir=j%2?1:-1,dx=j<2?dir:0,dy=j>=2?dir:0
   const dist=dx?(done?170:235):(done?97:118),X=x+dx*dist,Y=y+dy*dist
   if(done)fig+=line(x,y,X,Y,teal,5)
   else fig+=arrow(X-dx*85,Y-dy*54,x+dx*56,y+dy*49,teal,3,'6 5')+
    circ(X-dx*67-6*dy,Y-dy*41-6*dx,4.6,teal)+circ(X-dx*67+6*dy,Y-dy*41+6*dx,4.6,teal)
   fig+=rect(X-52,Y-28,104,56,'white',13,teal,2)+text(X,Y,(dx<0?(m===1?'H₂O':'H₃N'):(m===1?'OH₂':'NH₃')),teal,24,680)
  }
  fig+=node(x,y,done?(m===1?'Cu':'Ag'):central,blue,41,25)
  if(done)fig+=path('M122 45H108V275H122 M658 45H672V275H658',navy,3)+text(701,45,m===1?'2+':'+',navy,25)
 }
 return [done?formula:`${central} + ${cnt===1?'':cnt}${lig} → ${formula}`,done?'共用电子对':'箭头由供体指向受体',fig,
 [['电子对提供者',lig+' 中的 '+donor],['接受者',central],['提供的孤电子对',cnt+' 对']],
 m===2?'铵离子的四个 N—H 键性质相同。图中只表示成键关系，实际构型为正四面体。':'按教材简化式表示配位关系。方框标出配体，成键后配离子的电荷标在方括号外。水合铜离子按教材简化式表示，未画出完整水合层。',
 choice('m','成键实例',['银氨配离子','水合铜离子','铵离子'],m,1)+choice('done','观察电子对',['提供方向','成键结果'],done),
 'NH₃ 和 H₂O 都是电中性分子，为什么可以参与配位？',
 '中性分子也有可能提供孤电子对。氨中的氮、水中的氧都有孤电子对，能与提供空轨道的微粒形成配位键。']
})


const phenyl=(x,y,r=61,c=navy)=>path('M'+Array.from({length:6},(_,j)=>`${x+r*Math.cos(j*Math.PI/3)} ${y+r*Math.sin(j*Math.PI/3)}`).join('L')+'Z',c,3)+circ(x,y,r*.6,'none',c,2.8)
exhibit('hbonds','氢键形成在分子内还是分子间','424',76,'氢键 分子间作用力 沸点 邻羟基苯甲醛 对羟基苯甲醛',{para:1,show:1},({para,show})=>{
 const name=para?'对羟基苯甲醛':'邻羟基苯甲醛'
 const atom=(x,y,label)=>text(x,y,label,label==='O'?teal:navy,26,660)
 let fig=rect(4,12,772,295,ice,14)
 if(!para){
  fig+=phenyl(298,196,72)+bond(370,196,434,196)+atom(454,196,'O')+line(462,177,474,155)+atom(483,138,'H')
  fig+=line(334,134,359,90)+atom(369,74,'C')+bond(387,74,436,74,2)+atom(454,74,'O')+line(355,63,329,44)+atom(310,36,'H')
  if(show)fig+=line(476,121,461,90,amber,4,'5 7')+tag(614,110,169,'分子内氢键',amber,sand)
 }else{
  for(const x of [174,585]){
   fig+=phenyl(x,166,60)+line(x+60,166,x+99,166)+atom(x+117,166,'C')+
   bond(x+128,151,x+144,124,2)+atom(x+153,107,'O')+line(x+126,181,x+144,212)+atom(x+153,230,'H')+
   line(x-60,166,x-98,166)+atom(x-116,166,'O')+line(x-127,154,x-144,134)+atom(x-154,120,'H')
  }
  if(show)fig+=line(346,109,412,118,amber,4,'6 7')+tag(380,52,175,'分子间氢键',amber,sand)
 }
 fig+=text(390,284,name,gray,21)
 return [name,'同分异构体 · C₇H₆O₂',fig,
 [['熔点',para?'115 ℃':'2 ℃'],['沸点',para?'246.6 ℃':'196.5 ℃'],['图示氢键位置',show?(para?'分子之间':'同一分子内'):'已隐藏']],
 '熔点和沸点取自图 2-4-8。橙色虚线表示可能形成的氢键，示意图仅画出一处，不按距离比例绘制。',
 choice('para','羟基与醛基的相对位置',['邻位','对位'],para)+choice('show','氢键标注',['隐藏','显示'],show),
 '两种分子都有羟基和醛基，为什么对位异构体的沸点更高？',
 '邻位的两个基团靠近，容易在一个分子内部形成氢键。对位异构体的基团相距较远，分子之间的氢键有利于增强分子间的结合。']
})

exhibit('color','亚铁配合物的标准色阶','42P',84,'邻二氮菲 比色法 亚铁离子 铁元素 配合物 检验',{u:2,k:3,show:0},({u,k,show})=>{
 const letters='abcdef',sample=u+.5
 // Intentionally illustrative. Neither the display nor a photograph is a colorimeter.
 const tube=(x,n,name,kind=0)=>{
  const hue=`hsl(${22-n*4},${n?79:13}%,${n?85-8*n:97}%)`
  let g=kind?rect(x-42,4,84,302,kind===1?mint:ice,13):''
  g+=text(x,26,name,kind===1?teal:navy,22,640)
  g+=path(`M${x-25} 50V217 a25 25 0 0 0 50 0 V50`,gray,2.5,'#fafcfd')+
   path(`M${x-22} 116 Q${x} 121 ${x+22} 116 V217 a22 22 0 0 1 -44 0 Z`,hue,1,hue)+
   line(x-28,50,x+28,50,gray,3)+line(x-16,66,x-16,215,'#ffffff99',5)+
   text(x,276,kind===2&&!show?'？':n||'空白',kind===1?teal:navy,22,640)
  return g
 }
 let fig=join(6,i=>select('k',i,letters[i]+' 管',tube(56+i*93,i,letters[i],k===i?1:0)))+line(579,22,579,300,edge,2)+tube(642,k,letters[k],1)+tube(731,sample,'待测',2)
 const range=u+'～'+(u+1)
 return ['Fe²⁺ 与邻二氮菲显色','浓度数值单位为 10⁻⁴ mol·L⁻¹',fig,
 [['当前参照管',letters[k]],['待测液与参照相比',sample>k?'较深':'较浅'],['待测液所在范围',show?range:'待判断']],
 '点选左侧任一标准管，在待测液旁并排比色。标准浓度据图 2-5-3，待测液和色深均为教学示意，不可用于实际定量。',
 dial('k','标准管',k,0,5,letters[k])+choice('u','更换模拟待测液',['甲','乙','丙','丁','戊'],u,5)+choice('show','报告浓度范围',['先估计','核对'],show),
 '为什么要比较一浅一深两支相邻标准管？',
 '相邻两支管能给出更窄的浓度区间。实际比较需保证显色条件、观察方向和光程相同，颜色不能直接给出每片补铁剂的含铁量。']
})


exhibit('repeat','晶体的周期性与缺陷','431',92,'晶体 非晶体 周期性重复排列 晶体缺陷 平移',{mode:0,shift:2},({mode,shift})=>{
 let n=0,match=0
 const point=(i,j)=>mode===2?[84+72*i+16*Math.sin(i*11+j*43),84+56*j+15*Math.cos(j*13+i*6)]:[84+72*i,84+56*j]
 let fig=rect(5,6,770,307,ice,14)+arrow(84,32,84+72*shift,32,amber,3)+text(107+72*shift,32,`平移 ${shift} 格`,amber,20,600,'start')
 const missing=(i,j)=>mode===1&&i===4&&j===1
 for(let j=0;j<4;j++)for(let i=0;i<9;i++){
  const [x,y]=point(i,j),c=(i+j)%2?blue:teal
  if(missing(i,j)){fig+=text(x,y,'×',rose,29,640);continue}
  fig+=circ(x,y,13,c)+text(x,y,(i+j)%2?'B':'A','white',15,650)
  if(i+shift<=8){
   const [X,Y]=point(i+shift,j)
   n++
   if(!missing(i+shift,j)&&Math.hypot(X-x-shift*72,Y-y)<.01&&shift%2===0)match++
   fig+=circ(x+shift*72,y,19,'none',amber,2.7)
  }
 }
 fig+=text(390,296,'实心点为原图，橙色圆环标出平移后的位置',gray,19)
 return [['两种微粒交替排列','保留一个空位','缺少长程周期的排列'][mode],'二维截面示意',fig,
 [['同类微粒重合数',match],['落入比较区的标记数',n],['平移距离',shift+' 格']],
 '只比较两幅图重叠的部分。位置重合还要核对微粒种类。示意图只沿横向平移，真实晶体还需考察三维排列。',
 choice('mode','排列方式',['周期排列','一个空位','无序排列'],mode)+dial('shift','向右平移',shift,1,4,shift+' 格'),
 '有一处空位的晶体和非晶体有何区别？为什么移动一格并不够？',
 '交替的 A、B 微粒要平移偶数格才会同类重合。一个空位破坏局部重复，周围仍可找到长程有序。无序区域不具备这样的整体周期。']
})

exhibit('lattice','离子间距、晶格能与熔点','432',102,'离子晶体 晶格能 熔点 离子间距 氯化钠 氧化镁',{pick:2,field:1},({pick,field})=>{
 const ions=['NaCl','NaBr','NaI','MgO'],anions=['Cl⁻','Br⁻','I⁻','O²⁻'],vals=[[276,290,311,205],[787,736,686,3890],[801,750,662,2800]],labels=['离子间距','晶格能','熔点'],units=['pm','kJ·mol⁻¹','℃']
 const col=vals[field],d=vals[0][pick]*.84,ax=212-d/2,bx=212+d/2
 let fig=rect(4,8,413,302,ice,16)+text(210,38,'最近邻离子中心的距离',gray,21)
 fig+=line(ax,158,bx,158,gray,2,'5 5')+node(ax,158,pick===3?'Mg²⁺':'Na⁺',teal,38,24)+node(bx,158,anions[pick],blue,41,24)
 fig+=line(ax,207,ax,240,gray,2)+line(bx,207,bx,240,gray,2)+line(ax,229,bx,229,gray,2)+text(212,264,vals[0][pick]+' pm',teal,23)
 fig+=text(600,37,labels[field]+' / '+units[field],gray,22)
 fig+=join(4,i=>{
  const y=92+i*58,len=169*col[i]/Math.max(...col)
  return select('pick',i,ions[i],rect(429,y-26,346,52,i===pick?mint:'transparent',8)+text(443,y,ions[i],navy,21,640,'start')+rect(518,y-13,len,26,i===pick?teal:'#91afca',5)+text(762,y,col[i],i===pick?teal:navy,22,640,'end'))
 })
 return [ions[pick]+'　'+(pick===3?'二价离子':'一价离子'),'同类晶体结构 · 表 3-2-3',fig,
 labels.map((k,i)=>[k+' / '+units[i],vals[i][pick]]),
 '点选右图的数据行切换晶体。球心距离按表中数值缩放，球的大小只用于标记。晶格能按拆散为气态离子所吸收的能量计。',
 choice('pick','离子晶体',ions,pick,2)+choice('field','比较的量',labels,field),
 '同样是 1∶1 型的离子晶体，MgO 的晶格能为什么远高于 NaCl？',
 'Mg²⁺ 和 O²⁻ 的电荷数绝对值都较大，离子间距又短，静电作用更强。三种钠盐的离子电荷数相同，可单独观察间距变化的影响。']
})

exhibit('lcd','扭转液晶怎样控制明暗','433',114,'液晶 各向异性 偏振 显示器 电场',{field:0,angle:3},({field,angle})=>{
 const degrees=angle*30,rot=field?0:90,brightness=Math.round(100*Math.cos((rot-degrees)*Math.PI/180)**2)
 const plate=(x,a,label)=>`<g transform="translate(${x} 153)">`+circ(0,0,62,ice,edge,2)+`<g transform="rotate(${-a})">`+line(-46,0,46,0,teal,6)+join(4,i=>line(-34,[-30,-15,15,30][i],34,[-30,-15,15,30][i],teal,2))+`</g></g>`+text(x,252,label,gray,19)
 let fig=plate(77,0,'起偏片')+arrow(147,153,183,153,amber)+rect(195,54,286,199,ice,14)
 fig+=join(5,j=>join(3,i=>{
   const a=22.5*j
   return `<g transform="translate(${230+54*j} ${94+i*59})">${field?circ(0,0,9,teal)+circ(0,0,4,'#bbf0d9'):`<g transform="rotate(-${a})">${line(-15,0,14,0,teal,13)+circ(14,0,6.5,'#69cabb')}</g>`}</g>`
 }))
 fig+=text(338,27,field?'分子长轴沿光路方向':'分子取向逐层扭转',teal,21)+text(338,284,'沿光路逐层观察',gray,19)
 fig+=arrow(491,153,522,153,amber)+plate(595,degrees,'检偏片')+arrow(666,153,688,153,amber)+rect(697,88,71,130,`hsl(173, 62%, ${14+.74*brightness}%)`,11)+text(732,252,'出光',gray,19)
 return [`${field?'加上':'撤去'}电场　·　${brightness>75?'明亮':brightness<25?'暗':'部分透光'}`,'理想化扭转液晶盒',fig,
 [['偏振方向转过',rot+'°'],['两偏振片夹角',degrees+'°'],['相对透光强度',brightness+'%']],
 '液晶各层画的是沿光路观察到的方向，圆点表示长轴指向观察方向。拓展模型忽略损耗，相对出光强度按夹角的余弦平方估算。夹角指入射到检偏片的光的偏振方向和检偏片透光轴之间的角度。',
 choice('field','电场',['撤去电场','施加电场'],field)+dial('angle','两偏振片夹角',angle,0,3,degrees+'°',true),
 '两偏振片正交时，为什么电场状态会决定屏幕明暗？',
 '在此理想模型中，撤去电场后液晶使偏振方向旋转 90°，光能通过第二片。加电场后偏振方向不再旋转，正交检偏片阻挡出光。']
})

exhibit('xyz','从分数坐标到原子间距','43P',124,'青蒿素 X射线衍射 晶胞 分数坐标 原子间距 键长',{a:6,b:5,c:0},({a,b,c})=>{
 const lengths=[2.4077,.9443,.6356],d=[a,b,c].map((n,i)=>n*lengths[i]/100),dist=Math.hypot(...d)
 const proj=(a,b,c)=>[50+a*529+b*128,290-b*88-c*134]
 let fig=''
 for(const i of [0,1])for(const j of [0,1]){
  fig+=line(...proj(0,i,j),...proj(1,i,j),edge,2.8)+line(...proj(i,0,j),...proj(i,1,j),edge,2.8)+line(...proj(i,j,0),...proj(i,j,1),edge,2.8)
 }
 const A=proj(0,0,0),B=proj(a/100,b/100,c/100)
 fig+=text(319,305,'a = 2.4077 nm',navy,20)+text(688,304,'b = 0.9443 nm',navy,18)+text(100,51,'c = 0.6356 nm',navy,19)
 fig+=line(73,69,50,211,gray,1.5,'5 6')+line(...A,...B,amber,4)+circ(...A,7,teal)+circ(...B,7,amber)
 fig+=text(30,289,'P',teal,21,660)+text(B[0]+16,B[1]-14,'Q',amber,21,680)+
 tag(431,23,370,`Q (${(a/100).toFixed(2)}, ${(b/100).toFixed(2)}, ${(c/100).toFixed(2)})`,amber,sand,22)
 return ['PQ = '+dist.toFixed(4)+' nm','直角晶胞 · P 在原点',fig,
 ['a','b','c'].map((k,i)=>[k+' 方向分量 / nm',d[i].toFixed(4)]),
 '棱长取自青蒿素晶胞，P、Q 是自设练习点，不代表实测原子位置。图为斜投影，距离按三方向分量平方和开方计算。',
 ['a','b','c'].map((k,i)=>dial(k,'沿 '+k+' 轴的分数坐标',[a,b,c][i],0,100,([a,b,c][i]/100).toFixed(2))).join(''),
 '把同一个分数坐标从 a 轴换到 c 轴，距离会相同吗？',
 '不一定。分数坐标要乘以对应棱长。此处计算给定两点的直线距离，判断晶体中的最近邻还要比较相邻晶胞的周期像。']
})


// 511. Alternative paths through one carbon skeleton (textbook, pp. 9–10).
exhibit('chain','给支链烷烃选主链','511',10,'烷烃 系统命名法 取代基 支链 主链 乙基 甲基',{route:0,reverse:0},({route,reverse})=>{
 const pts=[[69,202],[176,202],[283,202],[390,202],[497,202],[604,202],[711,202],[176,117],[283,117],[283,38],[390,117]]
 const bonds=[[0,1],[1,2],[2,3],[3,4],[4,5],[5,6],[1,7],[2,8],[8,9],[3,10]]
 const selected=[[0,1,2,3,4,5,6],[7,1,2,3,4,5,6],[10,3,4,5,6]][route]
 if(reverse)selected.reverse()
 const branches=bonds.filter(([i,j])=>selected.includes(i)!==selected.includes(j)).map(([i,j])=>1+Math.max(selected.indexOf(i),selected.indexOf(j))).sort((a,b)=>a-b)
 let fig=rect(5,7,770,305,ice,15)
 for(const [i,j] of bonds){
  const main=selected.includes(i)&&selected.includes(j)
  fig+=line(...pts[i],...pts[j],main?teal:amber,main?6:3)
 }
 pts.forEach(([x,y],i)=>{
  const n=selected.indexOf(i),s=['CH₃','CH','CH','CH','CH₂','CH₂','CH₃','CH₃','CH₂','CH₃','CH₃'][i]
  fig+=rect(x-39,y-22,78,44,n<0?sand:mint,9,n<0?'#efc9aa':'#9ed5c7')+text(x,y,s,n<0?amber:teal,24,650)
  if(n>=0)fig+=node(x+(i===10?60:i>=7?-60:0),y+(i>=7?0:48),n+1,teal,16,17)
 })
 fig+=text(710,44,'绿色为候选主链',teal,20,590,'end')+text(710,78,'棕色为支链',amber,20,590,'end')
 fig+=text(390,287,route===2?'还能找到更长的连续碳链':reverse?'从另一端开始，第一处支链编号更小':'2,4-二甲基-3-乙基庚烷',route===2||reverse?amber:teal,22,670)
 return ['选主链 → 定编号 → 写名称','同一碳骨架 · C₁₁H₂₄',fig,
 [['候选主链碳数',selected.length],['支链数',branches.length],['支链位置编号',branches.join('，')]],
 '按本册系统命名法的示例，先写甲基，再写乙基。主链可以转弯，不能重复经过同一个碳原子。',
 choice('route','从哪一端连到最右端',['左端甲基','左上甲基','右上甲基'],route,1)+choice('reverse','编号方向',['向右编号','从右往回'],reverse),
 '从左端或左上甲基开始，为什么会得到相同名称？',
 '这两端的甲基连接同一个碳，沿任一方向伸向最右端都能得到七碳主链。取代基的位置、种类也相同，只是互换了两个等效甲基。']
})

exhibit('cis','双键两端与顺反异构','512',20,'顺反异构 立体异构 2-丁烯 1-丁烯 碳碳双键',{end:0,swap:0},({end,swap})=>{
 const name=end?'1-丁烯':'2-丁烯'
 const draw=(x,flip,main)=>{
  const g=flip?['H',end?'CH₂CH₃':'CH₃']:[end?'CH₂CH₃':'CH₃','H']
  let v=rect(x-186,10,372,300,main?mint:ice,16)+text(x,39,main?'参照结构':'比较结构',gray,20)+line(x-169,157,x-81,157,'#a3b8c3',2,'6 7')+line(x+81,157,x+169,157,'#a3b8c3',2,'6 7')+
   bond(x-38,157,x+38,157,2)+text(x-58,157,'C',navy,27,650)+text(x+58,157,'C',navy,27,650)
  for(const dx of [-1,1])for(const dy of [-1,1]){
   const t=dx<0?(end||dy>0?'H':'H₃C'):g[dy<0?0:1],c=t==='H'?gray:teal
   v+=line(x+dx*71,157+dy*13,x+dx*99,157+dy*46,c,3)+text(x+dx*(t==='CH₂CH₃'?121:127),157+dy*68,t,c,t==='CH₂CH₃'?21:25,650)
  }
  return v+text(x,279,end?'1-丁烯':flip?'反-2-丁烯':'顺-2-丁烯',teal,24,650)
 }
 return [name+' 的空间排布','双键两端的基团',draw(197,false,true)+draw(583,Boolean(swap),false),
 [['左端所连基团',end?'H、H':'H、CH₃'],['右端所连基团',end?'H、C₂H₅':'H、CH₃'],['两图关系',!end&&swap?'顺反异构体':'同一物质']],
 '切换比较图右端的上下位置，用两张结构式做对照。切换操作不表示分子绕双键自由转动。',
 choice('end','改变双键位置',['2-丁烯','1-丁烯'],end)+choice('swap','比较图的右端基团',['原位置','上下对调'],swap),
 '把 1-丁烯比较图翻转后能否与原图重合？2-丁烯呢？',
 '1-丁烯左端连两个相同的氢，整个分子一起翻转后可重合。2-丁烯的两个甲基可分别处在同侧和异侧，这两种构型不能靠整体转动重合。']
})

// Equivalence classes count constitution only. Stereoisomers are intentionally grouped.
exhibit('replace','从等效氢数一氯代物','513',26,'烷烃 取代反应 同分异构体 一氯代物 等效氢',{m:0,pos:0,mark:0},({m,pos,mark})=>{
 const names=['丙烷','正丁烷','异丁烷','新戊烷']
 const examples=[
  [[[180,148],[390,148],[600,148]],[[0,1],[1,2]],[0,1,0],['1-氯丙烷','2-氯丙烷']],
  [[[96,148],[292,148],[488,148],[684,148]],[[0,1],[1,2],[2,3]],[0,1,1,0],['1-氯丁烷','2-氯丁烷']],
  [[[160,181],[390,181],[620,181],[390,61]],[[0,1],[1,2],[1,3]],[0,1,0,0],['1-氯-2-甲基丙烷','2-氯-2-甲基丙烷']],
  [[[160,141],[390,141],[620,141],[390,44],[390,237]],[[0,1],[1,2],[1,3],[1,4]],[0,-1,0,0,0],['1-氯-2,2-二甲基丙烷']]
 ]
 const [pts,edges,groups,products]=examples[m]
 const index=pos<pts.length&&groups[pos]>=0?pos:0,group=groups[index]
 const hydrogen=i=>4-edges.filter(e=>e.includes(i)).length
 const h=pts.reduce((a,_,i)=>a+(groups[i]===group?hydrogen(i):0),0)
 let fig=rect(6,8,768,303,ice,17)+edges.map(([i,j])=>bond(...pts[i],...pts[j])).join('')
 pts.forEach(([x,y],i)=>{
  const chosen=i===index,lit=group===groups[i],replace=chosen&&mark
  const n=hydrogen(i)-(replace?1:0),t=replace&&i===0?'ClCH₂':'C'+(n?'H'+(n>1?sub(n):''):'')+(replace?'Cl':'')
  const item=rect(x-71,y-29,142,58,replace?sand:lit?mint:'white',11,chosen?amber:lit?teal:edge,chosen?3:1.5)+text(x,y,t,replace?amber:lit?teal:navy,27,660)
  fig+=groups[i]<0?item:select('pos',i,'选择位置 '+(i+1),item)
 })
 fig+=text(390,290,mark?products[group]:'点选含氢的碳，绿色框标出等效位置',mark?amber:gray,20)
 const labels=m===0?['左','中','右']:m===1?['左一','左二','右二','右一']:['左','中','右','上','下']
 return [names[m]+'的一氯代物','只讨论构造异构',fig,
 [['原分子中等效氢数',h],['一氯代物构造数',products.length],['该位置被取代的氢','1 个']],
 '橙色轮廓标出选中的位置。原分子中等效的氢分别被氯替换时，得到相同构造。这里只作结构比较。',
 choice('m','切换碳骨架',names,m,2)+`<div><label>取代位置</label><div class="x45-row" style="--xcols:${groups.filter(n=>n>=0).length}">${pts.map((_,i)=>groups[i]===-1?'':`<button type="button" data-choose="pos" data-value="${i}" aria-pressed="${index===i}">${labels[i]}</button>`).join('')}</div></div>`+choice('mark','观察结构',['比较氢环境','替换一个氢'],mark),
 '为什么新戊烷有十二个氢，却只有一种一氯代物？',
 '中心碳没有氢，四个甲基等效，甲基上的氢也等效。替换任意一个氢都得到相同构造。']
})

exhibit('butanol','七种构造与两张谱图','51P',41,'同分异构体 丁醇 红外光谱 氢谱 核磁共振氢谱 醇 醚',{k:1,pick:1},({k,pick})=>{
 const species=[
  ['CH₃CH₂CH₂CH₂OH','1-丁醇','1∶2∶2∶2∶3'],
  ['CH₃CH(OH)CH₂CH₃','2-丁醇','1∶1∶2∶3∶3'],
  ['(CH₃)₂CHCH₂OH','2-甲基-1-丙醇','1∶1∶2∶6'],
  ['(CH₃)₃COH','2-甲基-2-丙醇','1∶9'],
  ['CH₃OCH₂CH₂CH₃','甲基正丙基醚','2∶2∶3∶3'],
  ['CH₃OCH(CH₃)₂','甲基异丙基醚','1∶3∶6'],
  ['CH₃CH₂OCH₂CH₃','乙醚','4∶6']
 ]
 const keep=[7,4,2,1][k],possible=i=>k===3?i===1:i<keep
 const [formula,title,area]=species[pick]
 let fig=text(25,26,'候选构造',gray,19,550,'start')+text(408,26,'筛选',gray,19)
 species.forEach(([f],i)=>{
  const y=59+39*i
  fig+=select('pick',i,f,rect(8,y-18,455,36,i===pick?mint:ice,8,i===pick?teal:'none')+text(21,y,i+1,gray,17,500,'start')+text(51,y,f,possible(i)?navy:gray,21,600,'start')+
   text(412,y,possible(i)?'保留':'排除',possible(i)?teal:gray,19,560))
 })
 const ratios=area.split('∶').map(Number)
 fig+=rect(481,9,293,302,ice,14)+text(627,41,title,navy,22,650)+text(627,80,'各组氢的相对数目',gray,19)
 const step=244/ratios.length
 fig+=ratios.map((v,i)=>{
  const x=506+step*(i+.5),h=122*v/Math.max(...ratios)
  return rect(x-step*.28,251-h,step*.56,h,teal,5)+text(x,235-h,v,teal,21)
 }).join('')+text(627,282,area,navy,20,620)
 return ['C₄H₁₀O　'+['先列举构造','红外有 O—H 强宽峰','氢谱有五组信号','积分比为 1∶1∶2∶3∶3'][k],'逐条加入试剂 X 的证据',fig,
 [['保留的构造',keep+' 种'],['当前查看',pick<4?'醇':'醚'],['符合已有证据',possible(pick)?'是':'否']],
 '点选左侧结构式查看氢数。采用教材的简化分组，2-丁醇的亚甲基合并计数。柱图按数目排序，不表示化学位移或实测峰高。',
 dial('k','已加入的证据数',k,0,3,k+' / 3',true)+dial('pick','查看第几个候选',pick,0,6,pick+1),
 '看到 3363 cm⁻¹ 附近的强宽峰后，为什么还要比较氢谱积分？',
 '强宽峰支持存在羟基，排除三种醚。五组氢还留下两种直链醇，积分中有两组各占三份，支持两个不同的甲基，可定位为 2-丁醇。']
})


exhibit('beta','溴代烃的取代与消去','521',56,'卤代烃 α碳 β氢 取代反应 消去反应 1-溴丙烷',{mode:1,stage:1},({mode,stage})=>{
 const elimination=mode===1,blocked=mode===2,product=stage===2&&!blocked,active=stage===1
 let fig=rect(7,10,766,299,ice,16)
 const T=(x,y,t,c=navy)=>text(x,y,t,c,32,650)
 const left='CH₃'
 fig+=T(106,162,left)+line(152,162,239,162)+T(267,162,blocked?'C':'CH')+
  bond(304,162,437,162,product&&elimination?2:1,product&&elimination?teal:navy,product&&elimination?5:3)+T(487,162,'CH₂')
 if(!product||!elimination)fig+=line(272,137,272,86,active&&elimination?amber:navy,active&&elimination?6:3)+T(272,57,blocked?'CH₃':'H',!elimination?navy:amber)
 if(blocked)fig+=line(272,190,272,235)+T(272,264,'CH₃')
 if(!product||!elimination)fig+=line(536,162,627,162,product?teal:active&&!blocked?amber:navy,active||product?6:3)+T(667,162,product?'OH':'Br',product?teal:amber)
 if(!product){
  fig+=tag(487,79,119,'α 碳',blue,'#e2edfd')+tag(176,blocked?239:242,119,'β 碳',teal,mint)+line(487,102,487,134,blue,2,'3 5')+line(209,222,249,185,teal,2,'3 5')
  if(blocked)fig+=tag(548,256,268,'β 碳没有相连的 H',amber,sand)
 }else fig+=tag(388,249,342,elimination?'丙烯　CH₃CH＝CH₂':'1-丙醇　CH₃CH₂CH₂OH')
 return [[ '生成醇的取代','生成烯烃的消去','检查 β 碳是否连氢'][mode],blocked?'2,2-二甲基-1-溴丙烷':'1-溴丙烷 · NaOH '+(elimination?'乙醇':'水')+'溶液，加热',fig,
 [['β 碳上的氢',blocked?'0 个':'2 个'],['需比较的键',blocked?'β-C—H':elimination?'C—Br 与 C—H':'C—Br'],['预测结果',blocked?'不能直接消去':elimination?'生成双键':'溴被羟基取代']],
 '按原分子标出 α、β 碳。有 β-H 时展开画出其中一个。加粗的橙色线标出断键位置，绿色线标出新键或改变的键。',
 choice('mode','对照三种情形',['羟基取代溴','消去形成双键','没有 β-H 的反例'],mode,1)+choice('stage','追踪连接变化',['原结构','断键处','判断结果'],stage),
 '能否仅凭分子中有 C—Br 键就断定可以消去生成烯烃？',
 '按教材讨论的相邻消去模型，还需邻位碳上有氢。反例的 β 碳已经和四个碳相连，没有可以脱去的氢。']
})

exhibit('tracer','酯化时氧原子去了哪里','522',64,'酯化反应 羧基 羟基 同位素示踪法 乙酸乙酯 氧18',{stage:0,trace:1},({stage,trace})=>{
 const main=stage===2,y=183
 const atom=(x,y,label,c=navy)=>text(x,y,label,c,32,640)
 const oxygen=(x,y)=>trace?rect(x-34,y-25,68,50,mint,9,teal)+atom(x,y,'¹⁸O',teal):atom(x,y,'O')
 let fig=rect(6,10,768,300,ice,14)
 fig+=atom(69,y,'CH₃')+bond(114,y,147,y)+atom(171,y,'C')+bond(171,157,171,106,2)+atom(171,78,'O')
 if(main){
  fig+=line(194,y,242,y,teal,5)+oxygen(283,y)+line(322,y,361,y)+atom(420,y,'C₂H₅')+atom(510,y,'＋')+atom(569,y,'H',amber)+line(588,y,621,y,teal,5)+atom(641,y,'O',amber)+line(662,y,694,y)+atom(714,y,'H',amber)
  fig+=text(274,259,'乙酸乙酯',teal,24)+text(640,259,'水',amber,24)
 }else{
  if(stage===1)fig+=rect(266,145,122,78,sand,10,'#dea176')+rect(451,145,63,78,sand,10,'#dea176')
  fig+=line(192,y,264,y,stage?amber:navy,stage?6:3)+atom(287,y,'O',stage?amber:navy)+line(308,y,333,y)+atom(354,y,'H',stage?amber:navy)+atom(421,y,'＋')+
  atom(482,y,'H',stage?amber:navy)+line(510,y,541,y,stage?amber:navy,stage?6:3)+oxygen(581,y)+line(623,y,637,y)+atom(697,y,'C₂H₅')
  fig+=text(214,259,'乙酸',navy,23)+text(588,259,'乙醇',navy,23)
 }
 fig+=tag(534,63,394,trace?'绿色标记追踪乙醇中的 ¹⁸O':'暂不使用同位素标记',trace?teal:gray,trace?mint:'white')
 return ['乙酸 ＋ 乙醇 ⇌ 乙酸乙酯 ＋ 水','按正向酯化追踪原子',fig,
 [['氧原子总数','3 个'],['水中的氧来自',main?'乙酸':'待追踪'],['醇中的氧进入',main?'酯的单键氧':'待追踪']],
 '按教材简化模型，酸提供羟基，醇提供氢，两者生成水。¹⁸O 是稳定同位素，图中忽略副反应与氧交换。',
 choice('trace','乙醇的羟基氧',['不标记','标记 ¹⁸O'],trace)+choice('stage','反应前后对照',['反应物','标出脱去部分','生成物'],stage,1),
 '如果不标记任何氧，只看反应物和生成物的化学式，能确定酯中的单键氧来自哪里吗？',
 '只能核对总数。标记乙醇的羟基氧后，在乙酸乙酯中发现标记，可支持醇的氧保留下来并作为酯的单键氧。']
})

exhibit('pairing','核苷酸与互补碱基','523',84,'核酸 DNA 核苷酸 氢键 碱基 配对 脱氧核糖',{pair:0,part:2},({pair,part})=>{
 const n=pair?3:2,bases=pair?['G','C']:['A','T'],full=pair?['鸟嘌呤','胞嘧啶']:['腺嘌呤','胸腺嘧啶']
 let fig=rect(6,8,768,304,ice,16)
 const sugar=part===1?teal:gray,phos=part===0?blue:gray
 for(let i=0;i<2;i++){
  const x=i?651:129,y=160,dir=i?-1:1
  const px=x-45*dir,py=y-dir*88
  fig+=line(x,y,px,py,gray,4)+line(x,y,x-45*dir,y+107*dir,gray,4)+line(px,py,px-19*dir,py-39*dir,gray,4)
  fig+=select('part',0,'磷酸基团',node(px,py,'P',phos,31,25))
  fig+=select('part',1,'脱氧核糖',path(`M${x+46*dir} ${y}l${-33*dir} -43h${-43*dir}l${-19*dir} 64l${62*dir} 22 Z`,sugar,3,part===1?mint:'white')+text(x-4*dir,y,'糖',sugar,25))
  fig+=line(x+46*dir,y,x+85*dir,y,gray,4)
  const c=part===2?i?purple:teal:gray
  fig+=select('part',2,full[i],rect(x+dir*149-65,y-52,130,104,i?lilac:mint,16,c,2.7)+text(x+dir*149,y-14,bases[i],c,31,710)+text(x+dir*149,y+24,full[i],c,20))
 }
 fig+=select('part',3,'氢键',rect(345,98,90,124,'transparent',0)+join(n,i=>line(350,160+(i-(n-1)/2)*33,430,160+(i-(n-1)/2)*33,amber,part===3?6:3,'7 8')))
 fig+=text(390,44,['磷酸基团','脱氧核糖','互补碱基','碱基之间的氢键'][part],[blue,teal,teal,amber][part],24,660)+text(390,276,'每侧为一条链的片段，虚线跨越两条链',gray,20)
 const detail=['磷酸基团把相邻脱氧核糖通过磷酸二酯键连接起来。','脱氧核糖属于五碳糖，一侧连接含氮碱基。RNA 中对应的糖是核糖。','同一对碱基分别位于两条链上。A 与 T 配对，G 与 C 配对。','A、T 之间有两个氢键，G、C 之间有三个。沿单链连接糖和磷酸基团的是共价键。'][part]
 return [`DNA 局部　·　${bases.join(' 与 ')} 配对`,'脱氧核糖核苷酸',fig,
 [['氢键数',n+' 个'],['糖的种类','脱氧核糖'],['骨架的连接','共价键']],
 '点选图中的糖、磷酸基团、碱基或氢键。图中 P 代表磷酸基团，只示意连接关系和氢键数，省略具体原子和螺旋构型。',
 choice('pair','互补碱基对',['A 与 T','G 与 C'],pair)+choice('part','局部结构',['磷酸基团','五碳糖','碱基','氢键'],part,2),
 ['磷酸基团怎样把相邻的糖连接起来？','连接碱基的糖和 RNA 中的相同吗？','两条链上的互补碱基怎样配对？','互补碱基之间和单链骨架中各由什么作用连接？'][part],detail]
})

exhibit('dipeptide','两种氨基酸怎样连成二肽','524',99,'氨基酸 甘氨酸 丙氨酸 脱水缩合 肽键 二肽',{order:0,formed:1},({order,formed})=>{
 const aa=order?['丙氨酸','甘氨酸']:['甘氨酸','丙氨酸'],groups=order?['CH','CH₂']:['CH₂','CH']
 const name=order?'丙氨酰甘氨酸':'甘氨酰丙氨酸'
 const atom=(x,y,s,c=navy)=>text(x,y,s,c,28,660)
 let fig=rect(6,8,768,304,ice,15)
 const y=161
 const backbone=(x,label)=>{
  let v=atom(x,y,label)
  if(label==='CH')v+=line(x,184,x,217)+atom(x,246,'CH₃',purple)
  return v
 }
 if(formed){
  fig+=rect(277,48,202,145,mint,14,'#8dd1bc')+
  atom(64,y,'H₂N')+line(104,y,150,y)+backbone(190,groups[0])+line(230,y,303,y)+atom(326,y,'C',teal)+
   bond(326,138,326,100,2,teal)+atom(326,76,'O',teal)+line(347,y,392,y,teal,6)+atom(431,y,'NH',teal)+
   line(467,y,504,y)+backbone(545,groups[1])+line(585,y,619,y)+atom(687,y,'COOH')
  fig+=text(379,227,'肽键',teal,23)+text(66,120,'氨基端',gray,19)+text(687,120,'羧基端',gray,19)
 }else{
  fig+=atom(62,y,'H₂N')+line(99,y,122,y)+backbone(161,groups[0])+line(199,y,221,y)+atom(243,y,'C')+bond(243,139,243,98,2)+atom(243,75,'O')+
   line(266,y,292,y)+atom(326,y,'OH',amber)+atom(390,y,'＋')+
   atom(438,y,'H',amber)+line(457,y,473,y)+atom(505,y,'NH')+line(535,y,555,y)+backbone(593,groups[1])+line(630,y,644,y)+atom(707,y,'COOH')
  fig+=text(99,69,aa[0],teal,20)+text(592,69,aa[1],teal,20)+text(380,252,'合计脱去 H₂O',amber,20)
 }
 return [formed?name:aa.join(' ＋ '),'从氨基端读向羧基端',fig,
 [['第一种原料',aa[0]],['第二种原料',aa[1]],['形成的肽键数',formed?'1':'0']],
 '每种氨基酸各取一个分子。橙色标出用于形成水的部分，绿色框标出 —CO—NH—。用结构简式比较残基顺序，未画立体构型。',
 choice('order','先写哪一种氨基酸',['甘氨酸在左','丙氨酸在左'],order)+choice('formed','连接状态',['两个分子','缩合成二肽'],formed),
 '交换两种氨基酸的先后顺序，发生变化的是什么？',
 '两个二肽的组成相同、肽键数相同，完全水解都可得到相同的两种氨基酸。氨基端和羧基端的残基互换，原子连接关系随之改变。']
})

exhibit('adhesive','医用胶单体的三个官能团','52P',106,'医用胶 碳碳双键 氰基 酯基 加聚反应 结构修饰',{part:0,chain:2},({part,chain})=>{
 const labels=['碳碳双键','氰基','酯基','烷基'],uses=['参与加聚','活化双键','活化与水解','调节性能'],colors=[teal,blue,amber,purple]
 const c=i=>i===part?colors[i]:gray
 const atom=(x,y,s,i)=>text(x,y,s,c(i),31,660)
 const alkyl=['CH₃','C₂H₅','C₄H₉','C₈H₁₇'][chain]
 let fig=rect(6,7,768,306,ice,15)
 const regions=[[38,111,230,87],[171,209,246,80],[364,20,198,181],[579,111,172,87]],hi=regions[part]
 fig+=rect(...hi,'white',12,c(part),2)
 fig+=select('part',0,labels[0],rect(...regions[0],'transparent')+atom(97,155,'CH₂',0)+bond(149,155,210,155,2,c(0),4)+atom(234,155,'C',0))
 fig+=select('part',1,labels[1],rect(...regions[1],'transparent')+line(234,179,234,226,c(1))+atom(234,253,'C',1)+bond(257,253,332,253,3,c(1))+atom(359,253,'N',1))
 fig+=line(258,155,389,155)
 fig+=select('part',2,labels[2],rect(...regions[2],'transparent')+atom(413,155,'C',2)+bond(413,130,413,84,2,c(2))+atom(413,57,'O',2)+line(437,155,497,155,c(2))+atom(521,155,'O',2))
 fig+=line(547,155,604,155)
 fig+=select('part',3,labels[3],rect(...regions[3],'transparent')+atom(668,155,alkyl,3))
 fig+=text(600,258,labels[part]+' · '+uses[part],c(part),23,660)
 const answers=['碳碳双键能参与加聚，许多单体通过新的碳碳单键相连，形成聚合物。','氰基可活化相邻双键。氰基与碳骨架以共价键相连，不能等同于溶液中的 CN⁻。','酯基使邻近双键更容易参加加聚，还可发生水解，因而与材料的降解性质有关。','按教材的改性案例，增加酯氧上烷基的碳链长度有助于改善柔韧性，材料安全性需独立评价。']
 return ['α-氰基丙烯酸'+['甲酯','乙酯','正丁酯','正辛酯'][chain],'官能团与材料性能',fig,
 [['选中结构',labels[part]],['所选烷基碳数',[1,2,4,8][chain]],['双键类型','C＝C、C＝O']],
 '点选结构式中的基团，比较改变烷基前后保留的官能团。结构相似不能证明生物相容性，普通瞬干胶不可替代医用胶。',
 choice('part','观察一种结构',labels,part,2)+choice('chain','与酯氧相连的烷基',['甲基','乙基','正丁基','正辛基'],chain,2),
 ['哪一条双键参与单体之间的连接？','氰基与游离的氰离子相同吗？','酯基与加聚和降解分别有什么关系？','保持三个官能团不变，改变碳链能影响什么？'][part],answers[part]]
})


exhibit('retro','从苯甲酸苄酯逆推前体','531',119,'逆合成分析法 酯化反应 苯甲酸苯甲酯 绿色合成 路线设计',{step:1,route:0},({step,route})=>{
 const c=step?amber:navy
 let fig=rect(6,8,768,304,ice,14)
 if(step<2){
  const y=step?102:174
  fig+=phenyl(124,y,59)+line(183,y,244,y)+text(267,y,'C',teal,29,660)+bond(267,y-19,267,y-47,2,teal)+text(267,y-68,'O',teal,28,650)
  fig+=line(291,y,356,y,c,step?6:3)+text(381,y,'O',blue,30,650)+line(407,y,455,y,blue)+text(502,y,'CH₂',blue,29,660)+line(548,y,597,y,blue)+phenyl(657,y,59,blue)
  if(step){
   fig+=line(324,45,324,153,amber,2.5,'7 7')+arrow(259,172,204,215,teal)+arrow(453,172,542,215,blue)
   fig+=tag(200,249,285,'苯甲酸　C₆H₅COOH')+tag(573,249,342,'苯甲醇　C₆H₅CH₂OH',blue,'#e3effd')
  }else fig+=text(390,275,'先找相邻的 C＝O 和 C—O 键',gray,20)
 }else{
  const block=(x,y,t,bg=mint,fg=teal)=>rect(x-94,y-30,188,60,bg,10)+text(x,y,t,fg,22,650)
  fig+=block(116,158,route===2?'两种直接原料':'甲苯','white',navy)
  fig+=block(386,75,route===2?'苯甲酸钠':'苯甲酸')+block(386,234,route===2?'氯甲基苯':'苯甲醇','#e3effd',blue)
  fig+=block(659,158,'苯甲酸苄酯',sand,amber)
  fig+=arrow(483,75,563,135,teal)+arrow(483,234,563,182,blue)
  if(route===2)fig+=line(214,158,243,158,gray,2)+path('M282 75 H243 V234 H282',gray,2)
  else {
   fig+=arrow(210,137,284,77,teal)
   if(route===0)fig+=arrow(210,182,284,232,blue)
   else fig+=arrow(386,111,386,199,blue)+text(369,155,'部分转化',blue,18,580,'end')
  }
  fig+=text(388,292,'仅表示原料关系，省略中间步骤和副产物',gray,19)
 }
 const data=[
 ['实验室路线①','两支并行','从甲苯分两路得到苯甲酸和苯甲醇，适于讨论平行合成。但教材方案放大时氧化剂和酸的消耗较大。'],
 ['实验室路线③','部分转化','先得到苯甲酸，再将一部分转为苯甲醇。路线虽短，还原剂的成本和反应环境要求却较高。'],
 ['工业实例','盐与卤代烃','教材给出的工业实例采用苯甲酸钠与氯甲基苯。原料的取得方式、成本和污染控制都会影响选择。']
 ][route]
 return [['目标分子 · 苯甲酸苄酯','从酯逆推可能的酸和醇',data[0]][step],'C₆H₅COOCH₂C₆H₅',fig,
 step!==2?[['官能团','酯基'],['酰基碳数',7],['醇残基碳数',7]]:[['合成思路',data[1]],['目标酯的碳数',14],['路线对照','第 120—121 页']],
 step===0?'蓝色区域对应酯中的醇残基。先确认氧原子与苯环之间是否还有一组 CH₂。':step===1?'在酰基碳与单键氧之间作逆合成切分，给酰基补上羟基，给另一段的氧补上氢。虚线表示思维上的切分。':data[2],
 choice('step','分析步骤',['看结构','逆推','正向检验'],step)+(step===2?choice('route','对比路线',['实验室路线①','实验室路线③','工业实例'],route,1):''),
 '为什么不能直接用苯酚代替苯甲醇，按同样结构得到目标酯？',
 '苯酚的羟基直接连苯环，苯甲醇多一个亚甲基。目标酯的单键氧和苯环之间恰好隔着一个亚甲基。']
})

exhibit('spectrum','用红外和氢谱定位官能团','532',135,'红外光谱 核磁共振氢谱 化学位移 医用胶 不饱和度 积分面积',{mode:0,pick:1},({mode,pick})=>{
 const ir=[2237,1732,1616,1188],ratios=[1,1,2,1,6]
 const k=mode?pick:Math.min(pick,3)
 const names=mode?['末端 Hₐ','末端 Hᵦ','—OCH₂—','次甲基','两个 CH₃']:['C≡N','酯羰基','C＝C','C—O—C']
 const x=i=>mode?124+i*134:62+(4000-ir[i])/3500*665
 const active=i=>k===i?amber:navy
 let fig=rect(5,4,770,103,ice,14)
 const spans=mode?[['Hₐ',0],['Hᵦ',1],['C＝C(C≡N)—C(＝O)—O—',-1],['CH₂',2],['—',-1],['CH',3],['(CH₃)₂',4]]:[['CH₂＝C',2],['(',-1],['C≡N',0],[')—',-1],['C(＝O)',1],['—O—',3],['CH₂—CH(CH₃)₂',-1]]
 fig+='<text x="390" y="50" text-anchor="middle" dy=".34em" font-size="27" font-weight="650">'+spans.map(([v,i])=>`<tspan fill="${active(i)}">${v}</tspan>`).join('')+'</text>'
 fig+=text(390,92,mode?'末端两氢分别记为 Hₐ 和 Hᵦ':'高亮表示吸收峰对应的主要结构',gray,17)
 if(mode){
  fig+=line(52,273,734,273,edge,2)
  fig+=join(5,i=>{
   const h=18*ratios[i],X=x(i)
   return select('pick',i,names[i],rect(X-61,116,122,193,'transparent',4)+rect(X-29,273-h,58,h,k===i?amber:teal,7)+text(X,253-h,ratios[i],active(i),22,660)+text(X,298,names[i],active(i),18,580))
  })
  fig+=text(44,136,'氢谱各组的积分份数',gray,19,530,'start')
 }else{
  fig+=text(61,133,'特征吸收位置',gray,19,560,'start')+line(62,165,727,165,teal,2.6)
  fig+=join(4,i=>select('pick',i,names[i],rect(x(i)-11,138,22,123,'transparent',2)+path(`M${x(i)-11} 165 L${x(i)} 232 L${x(i)+11} 165`,k===i?amber:teal,3.5)+text(x(i),i===2?262:140,ir[i],active(i),20,660)))
  fig+=line(62,279,727,279,gray,2)+text(62,301,'4000',gray,18)+text(727,301,'500',gray,18)+text(390,301,'波数 / cm⁻¹',gray,19)
 }
 const evidence=mode?['末端双键氢之一，与另一氢的化学环境不同。','同一碳上的两氢也可能给出两组不同信号。','醇残基中的亚甲基直接和氧相连，共有两个氢。','支链分叉处的碳只连一个氢。','两个甲基在此分子中等效，合计六个氢。'][k]:
 ['氰基中的 C≡N 三键贡献两个不饱和度。','酯基里的 C＝O 键贡献一个不饱和度。','末端碳碳双键贡献一个不饱和度。','酯基的 C—O—C 片段与酯羰基的证据应一起考虑。'][k]
 return ['C₈H₁₁NO₂　·　'+names[k],mode?'图 3-2-7 积分归属':'图 3-2-6 特征吸收',fig,
 [['当前信号',mode?ratios[k]+' 份':ir[k]+' cm⁻¹'],['分子不饱和度','4'],['氢谱积分比','1∶1∶2∶1∶6']],
 evidence+(mode?' 柱图表示积分份数，横向按结构排列，不表示实测化学位移。':' 只标书中四个特征峰，峰形与深度不表示实测强度。'),
 choice('mode','分析证据',['红外光谱','氢谱积分'],mode)+choice('pick',mode?'分组归属':'波数 / cm⁻¹',mode?names:ir,k,2),
 '为何双键末端的两个氢要分开计为 1 和 1？',
 '双键另一端连有氰基和酯基。一个氢与氰基同侧，另一个在异侧，两者不能靠双键自由转动互换，因而处于不同的化学环境。']
})

exhibit('polymer','一条链有几个链节','533',140,'聚合度 链节 结构单元 加聚反应 缩聚反应 尼龙 聚苯乙烯',{m:1,n:3},({m,n})=>{
 const count=n*(m?2:1),water=m?count-1:0,w=Math.min(169,632/n),start=390-w*n/2
 let fig=rect(5,9,770,303,ice,15)
 if(m)fig+=tag(205,47,330,'A　—NH(CH₂)₆NH—')+tag(570,47,337,'B　—CO(CH₂)₄CO—',blue,'#e3effd')
 else fig+=tag(390,47,470,'A　—CH₂—CH(C₆H₅)—')
 fig+=line(start-19,160,780-start+19,160,navy,3)
 if(m)fig+=text(start-34,160,'H',navy,21)+text(780-start+44,160,'OH',navy,21)
 else fig+=text(start-39,160,'⋯',gray,24)+text(780-start+39,160,'⋯',gray,24)
 for(let i=0;i<n;i++){
  const x=start+i*w
  fig+=path(`M${x+4} 115V102H${x+w-4}V115`,amber,2.4)+text(x+w/2,86,'链节 '+(i+1),amber,17,590)
  const unit=(X,k)=>node(X,160,k?'B':'A',k?blue:teal,Math.min(27,w/5),22)
  fig+=m?unit(x+w/4,0)+unit(x+w*3/4,1):unit(x+w/2,0)
 }
 if(m){
  fig+=join(water,i=>node(start+(i+1)*w/2,222,'水',amber,16,16))
  fig+=text(390,274,`${count} 个单体连成一条开链，形成 ${water} 个酰胺键`,navy,22,590)
 }else fig+=text(390,249,'加成聚合时，单体中的原子全部进入链节',teal,23,590)
 return [m?'尼龙-66 的缩聚':'聚苯乙烯的加聚',m?'己二胺与己二酸各 n 个':'苯乙烯 n 个',fig,
 [['链节数 n',n],['聚合度',count],['脱水分子数',water]],
 m?'高分子按一条不成环的链计，两端分别为氨基和羧基。每个橙色小球表示在相应连接处脱去的一个水分子。':'每个圆点代表一个苯乙烯提供的结构单元。图中只示意重复片段，不展开末端基团。',
 choice('m','聚合方式',['加聚','缩聚'],m)+dial('n','示意链节数 n',n,1,6,n,true),
 '为什么尼龙-66 的链节数为 n，聚合度却按 2n 计算？',
 '本册按单体提供的结构单元总数计聚合度。尼龙-66 的一个链节含一个己二胺残基和一个己二酸残基。2n 个单体连为一条开链，脱去 2n−1 个水分子。']
})

exhibit('lithium','锂离子穿过聚合物基体','53P',151,'锂离子电池 离子导体 醚键 酯基 聚合物 电场 交联',{view:0,charge:0,t:4},({view,charge,t})=>{
 const fraction=charge?t/12:1-t/12,dx=charge?1:-1
 let fig=''
 if(!view){
  fig+=rect(88,106,604,174,ice,16)+rect(88,106,129,174,mint,15)+rect(563,106,129,174,'#e1edfc',15)
  fig+=join(5,j=>join(3,i=>circ(117+i*36,129+32*j,11,(i+j)%2===0?teal:'#79bdb3'))+line(575,124+34*j,680,124+34*j,navy,7))
  fig+=text(153,298,'正极材料',teal,21)+text(628,298,'石墨负极',blue,21)
  fig+=path('M153 106V52H625V106',gray,4)+tag(390,52,144,charge?'外接电源':'外部负载',gray,ice)
  fig+=arrow(390-dx*143,52,390-dx*88,52,amber,4)+arrow(390+dx*88,52,390+dx*143,52,amber,4)
  fig+=text(390,14,'电子经外电路传递',amber,18,640)
  fig+=text(390,135,'离子导体',gray,20)+arrow(390-dx*132,201,390+dx*132,201,blue,4,'7 7')
  fig+=node(201+378*fraction,201,'Li⁺',blue,23,19)
  // On charging there is a power supply in the gap. Do not draw an electron crossing the supply.
  const x=153+472*fraction
  fig+=(Math.abs(x-390)>94?node(x,52,'e⁻',amber,19,18):circ(390-92*dx,52,4,amber)+circ(390+92*dx,52,4,amber))
  fig+=text(390,255,charge?'Li⁺ 向负极移动':'Li⁺ 向正极移动',blue,20)
 }else{
  fig+=rect(6,9,768,301,ice,16)
  fig+=text(390,44,'聚合物链段中的醚氧与 Li⁺ 相互作用',navy,23,620)
  const x=101+fraction*576
  for(let i=0;i<5;i++){
   const X=101+i*144,Y=240
   if(i<4)fig+=line(X+25,Y,X+36,Y,gray,3)+text(X+72,Y,'CH₂CH₂',gray,18,620)+line(X+108,Y,X+119,Y,gray,3)
   const near=Math.abs(x-X)<103
   fig+=node(X,Y,'O',near?teal:gray,23,22)
   if(near)fig+=line(X,213,x,148,teal,3,'5 7')
  }
  fig+=text(52,240,'⋯',gray,25)+text(729,240,'⋯',gray,25)+node(x,120,'Li⁺',blue,28,22)
  fig+=text(390,287,'虚线表示暂时的结合，未示出全部配位原子',gray,19)
 }
 return [view?'局部放大　·　醚氧的作用':charge?'充电时的粒子迁移':'放电时的粒子迁移','按图 3-4-1 左正右负',fig,
 [['Li⁺ 净迁移方向',charge?'正极 → 负极':'负极 → 正极'],['电子通路','外电路'],['Li⁺ 通路','离子导体']],
 '单个标记示意总体迁移方向，忽略无规则运动、链段构象变化及其他离子。滑块位置不代表真实时间或电池电量。',
 choice('view','观察尺度',['完整电池','局部醚键'],view)+choice('charge','电池状态',['放电','充电'],charge)+dial('t','迁移进度',t,0,12,t+' / 12',true),
 '聚合物基体既要保持形状，又要让 Li⁺ 迁移，哪些结构分别承担这些作用？',
 '交联有助于保持形状。酯基有利于锂盐溶解，醚氧可与 Li⁺ 不断结合和分离，配合链段运动帮助离子迁移。']
})


// Additional comparisons in multi-topic lessons.
exhibit('area','颗粒变小，表面积怎样变','433',115,'纳米材料 比表面积 颗粒尺寸 界面 立方体',{n:3,separate:1},({n,separate})=>{
 const scale=separate?1.35:1,step=122/(n*scale-(scale-1)),a=step*scale
 const proj=(x,y,z)=>[209+(x-y)*a,163+(x+y)*a*.51-z*a]
 const poly=(p,c)=>path('M'+p.map(v=>v.join(' ')).join('L')+' Z','#fff',1,c)
 let fig=rect(5,8,410,305,ice,16)
 for(let z=0;z<n;z++)for(let x=0;x<n;x++)for(let y=0;y<n;y++){
  const [u,v]=proj(x,y,z)
  const points=[[u,v-step],[u+step,v-.49*step],[u,v+.02*step],[u-step,v-.49*step],[u+step,v+.51*step],[u,v+1.02*step],[u-step,v+.51*step]]
  const face=(ids,c)=>poly(ids.map(i=>points[i]),c)
  fig+=face([1,2,5,4],'#18736c')+face([2,3,6,5],'#4aa79b')+face([0,1,2,3],'#8bd8c8')
 }
 fig+=text(596,43,'暴露在外的总面积',navy,23,650)
 const mult=separate?n:1
 for(const j of [0,1]){
  const y=113+j*106,len=46*(j?mult:1)
  fig+=text(450,y-21,j?'当前':'原来',gray,20,600,'start')+text(738,y-21,j?6*mult+'a²':'6a²',j?teal:navy,21,660,'end')+
   rect(449,y,288,30,ice,5)+rect(449,y,len,30,j?teal:blue,5)
 }
 return [`每条棱分成 ${n} 等份`,'理想立方体 · 原棱长 a',fig,
 [['总体积','a³'],['小立方体数',n**3],['外表面积之比',`${mult}∶1`]],
 '把同一块材料等分并完全分开，总体积保持不变。图中为几何模型，不表示真实纳米颗粒的形貌或堆积空隙。',
 dial('n','每条棱等分数',n,1,6,n,true)+choice('separate','小块是否分开',['紧密拼合','完全分开'],separate),
 '每块的棱长变成原来的 1/n，全部分开后总表面积为什么反而增大？',
 '每块表面积变为原来的 1/n²，一共有 n³ 块，相乘得到 n 倍。颗粒越小，单位体积暴露的表面积越大，表面原子的影响往往越明显。']
})

exhibit('ring','葡萄糖的环链平衡','523',81,'葡萄糖 单糖 氧环式结构 链式结构 银镜反应 羟基 醛基',{focus:1,number:1},({focus,number})=>{
 const names=['α-D-葡萄糖','链式葡萄糖','β-D-葡萄糖'],pct=['36.4%','＜0.0026%','63.6%']
 let fig=''
 for(let i=0;i<3;i++){
  const x=136+254*i,selected=focus===i,bg=selected?mint:ice
  let g=rect(x-111,7,222,302,bg,14)+text(x,32,names[i],selected?teal:navy,21,650)
  if(i===1){
   g+=line(x,85,x,249,navy,2.7)+text(x,71,'CHO',amber,23,680)+text(x,258,'CH₂OH',navy,19,620)
   for(let j=0;j<4;j++){
    const y=112+35*j
    g+=line(x-28,y,x+28,y,navy,2.7)+text(x-49,y,j===1?'HO':'H',navy,18)+text(x+49,y,j===1?'H':'OH',j===3?teal:navy,18)
    if(number)g+=text(x-10,y-15,j+2,blue,15)
   }
   if(number)g+=text(x-40,71,1,blue,16)+text(x-44,258,6,blue,16)
  }else{
   const y=163
   const pts=[[x+69,y],[x+39,y+44],[x-32,y+44],[x-66,y],[x-34,y-48],[x+35,y-48]]
   pts.forEach((p,j)=>{g+=line(...p,...pts[(j+1)%6],navy,j===1?6:2.6)})
   g+=circ(...pts[5],14,bg)+text(...pts[5],'O',teal,22,680)
   for(let j=0;j<5;j++){
    const [X,Y]=pts[j],d=[i===0?1:-1,1,-1,1,-1][j]
    g+=line(X,Y,X,Y+d*32,j===0?amber:navy,2.5)
    g+=text(X+(j===3?-7:0),Y+d*49,j===4?'CH₂OH':'OH',j===0?amber:navy,j===4?16:18,600)
    if(j===4&&number)g+=text(X-38,Y-49,6,blue,15,620)
    if(number)g+=text(X+[13,-11,-15,-13,-13][j],Y+[ -7,-18,1,-7,-7 ][j],j+1,blue,15,620)
   }
  }
  g+=text(x,289,pct[i],selected?teal:gray,19,640)
  fig+=select('focus',i,names[i],g)
 }
 fig+=text(263,156,'⇌',teal,26,600)+text(517,156,'⇌',teal,26,600)
 return [names[focus],'水溶液中的三种主要表示',fig,
 [['图示占比',pct[focus]],['1 号碳处',focus===1?'醛基':'半缩醛羟基'],['1、2 号碳上的羟基',['同侧','不适用','异侧'][focus]]],
 '教材第 81 页所列占比为近似值。环式用简化的霍沃思投影，环顶点省略碳和相连的氢，橙色标出 1 号碳处的变化。',
 choice('focus','比较结构',['α 环式','链式','β 环式'],focus)+choice('number','碳原子编号',['隐藏','显示'],number),
 '链式葡萄糖占比很低，为什么葡萄糖溶液仍可出现明显的银镜反应？',
 '链式葡萄糖有醛基。它被氧化后，环式与链式之间的平衡发生移动，环式分子继续转化为链式，补充被消耗的部分。']
})

exhibit('amino','氨基酸在不同酸碱条件下','524',98,'氨基酸 两性离子 羧基 氨基 甘氨酸 丙氨酸',{m:0,level:1},({m,level})=>{
 const forms=['阳离子','两性离子','阴离子'],names=['甘氨酸','丙氨酸']
 let fig=rect(7,8,766,304,ice,14)
 const left=level===2?'H₂N':'H₃N⁺',right=level===0?'COOH':'COO⁻'
 fig+=text(391,50,'氨基一侧',blue,20,590)+text(391,270,'羧基一侧',amber,20,590)
 fig+=rect(108,105,166,104,'#e3effd',11)+rect(505,105,166,104,sand,11)
 fig+=text(191,157,left,blue,37,670)+line(276,157,345,157,navy,3)+text(390,157,m?'CH':'CH₂',navy,33,650)+line(437,157,503,157,navy,3)+text(588,157,right,amber,34,670)
 if(m)fig+=line(390,176,390,203,navy,3)+text(390,226,'CH₃',navy,25,600)
 fig+=arrow(327,50,195,95,blue,2.3)+arrow(454,269,587,222,amber,2.3)
 fig+=text(189,241,level===2?'未质子化':'质子化',blue,20)+text(588,68,level?'已失去 H⁺':'保留羧基氢',amber,20)
 return [names[m]+'　·　'+forms[level],'仅画出代表性微粒',fig,
 [['净电荷',['+1','0','−1'][level]],['氨基一侧',level===2?'0':'＋1'],['羧基一侧',level?'−1':'0']],
 '用三种典型条件比较主要存在形式，实际溶液里各形态共存，比例随 pH 连续改变。此模型只讨论侧链不参与电离的两种氨基酸。',
 choice('m','氨基酸',['甘氨酸','丙氨酸'],m)+choice('level','溶液的酸碱条件',['酸性较强','等电点附近','碱性较强'],level,1),
 '两性离子的净电荷为零，意味着氨基和羧基都不带电吗？',
 '两性离子中 —NH₃⁺ 和 —COO⁻ 分别带正、负电荷。遇酸时羧酸根可结合 H⁺，遇碱时质子化的氨基可失去 H⁺。']
})


exhibit('overlap','头碰头与肩并肩的轨道重叠','421',41,'σ键 π键 共价键 原子轨道 轨道重叠 氮气 氮氮三键',{mode:1,t:7,phase:1},({mode,t,phase})=>{
 const dx=mode?159-14*t:191-12*t
 let fig=rect(8,8,764,304,ice,16)
 for(const side of [-1,1]){
  const x=390+side*dx,y=159
  for(const sign of [-1,1]){
   const c=sign===1?teal:purple
   const angle=mode?(sign===1?-90:90):side*sign===1?180:0
   const p=mode?[x,y-73*sign]:[x-side*73*sign,y]
   fig+=`<g transform="translate(${x} ${y}) rotate(${angle})"><path d="M0 0 C24 -28 42 -72 89 -65 C158 -51 158 51 89 65 C42 72 24 28 0 0" fill="${c}" fill-opacity=".29" stroke="${c}" stroke-width="2.5"/></g>`
   if(phase)fig+=text(p[0],p[1]-13,sign===1?'+':'−',c,31,680)
  }
 }
 fig+=line(30,159,747,159,navy,2,'9 8')+circ(390-dx,159,8,navy)+circ(390+dx,159,8,navy)+text(702,183,'核间轴',navy,18)
 fig+=tag(96,39,144,mode?'π 键方向':'σ 键方向',navy,'white')
 return [mode?'平行 p 轨道侧向重叠':'p 轨道沿核间轴重叠','氮分子中的一种重叠方式',fig,
 [['重叠方式',mode?'肩并肩':'头碰头'],['成键类型',mode?'π 键':'σ 键'],['N≡N 中此类键数',mode?'2 个':'1 个']],
 '两个黑点代表原子核。颜色和正负号表示轨道波函数的相位，并不表示所带电荷。轮廓重叠只作定性示意，不衡量实际键强。',
 choice('mode','p 轨道方向',['沿核间轴','垂直核间轴'],mode)+dial('t','示意两核接近',t,0,8,t+' / 8',true)+choice('phase','相位符号',['隐藏','显示'],phase),
 '肩并肩时，核间轴上下都有重叠区，为什么这仍然只算一个 π 键？',
 '上下两部分来自同一对 p 轨道，构成一个 π 键。氮分子中还有一对与图示方向垂直的 p 轨道侧向重叠，形成另一个 π 键。']
})

exhibit('phenol','苯环与羟基的相互影响','522',67,'苯酚 苯甲醇 酚羟基 邻位 对位 取代反应 弱酸性',{mode:1,pos:1},({mode,pos})=>{
 let fig=rect(7,6,766,308,ice,16)
 if(mode===0){
  fig+=line(390,32,390,288,edge,2)
  for(const i of [0,1]){
   const x=i?496:116,y=148
   fig+=phenyl(x,y,70)+line(x+70,y,x+112,y,i?gray:teal)+text(x+(i?146:142),y,i?'CH₂':'OH',i?navy:teal,26,650)
   if(i)fig+=line(x+181,y,x+207,y,gray)+text(x+235,y,'OH',teal,26,650)
   fig+=text(x+71,255,i?'苯甲醇　·　醇羟基':'苯酚　·　酚羟基',teal,22,610)
  }
 }else{
  const x=213,y=160,r=103
  fig+=phenyl(x,y,r)+line(x+r,y,386,y,teal)+text(427,y,'OH',teal,31,650)
  for(let i=0;i<6;i++){
   const c=i===0?teal:i%2?amber:gray,X=x+r*Math.cos(Math.PI*i/3),Y=y+r*Math.sin(Math.PI*i/3)
   fig+=select('pos',i,'环上 '+(i+1)+' 号碳',(i===pos?circ(X,Y,32,'white',c,3):'')+node(X,Y,i+1,c,22,21))
  }
  fig+=tag(599,91,237,['羟基所连的碳','邻位','间位','对位','间位','邻位'][pos],pos===0?teal:pos%2?amber:gray,pos===0?mint:pos%2?sand:'white',22)
  fig+=text(600,161,pos===0?'这里已经连接羟基':pos%2?'此处的氢较易被取代':'与邻、对位作比较',navy,21,600)
  fig+=text(600,221,'橙色为 2、4、6 位',amber,20)
 }
 return [mode?'羟基对苯环的影响':'苯环对羟基的影响','苯酚的局部结构',fig,
 mode?[['邻位','2、6 位'],['间位','3、5 位'],['对位','4 位']]:[['苯酚羟基','直接连苯环'],['苯甲醇羟基','连接侧链'],['酸性较强者','苯酚']],
 mode?'点选环上数字辨认位置。数字代替相应碳原子，未画出与碳相连的氢。教材所举苯酚取代反应中，邻位和对位较易发生取代。':'苯甲醇里，羟基和苯环之间隔着一个亚甲基。苯酚在水中表现弱酸性，能与 NaOH 溶液反应。',
 choice('mode','比较方向',['看羟基','看苯环'],mode)+(mode?choice('pos','苯环上的位置',[1,2,3,4,5,6],pos,3):''),
 '两种分子都含苯环和羟基，为什么不能都归入酚类？',
 '分类要看连接方式。苯酚的羟基与苯环直接相连，两者相互影响，酚羟基的氢较易电离，苯环的邻位和对位也较活泼。']
})


// Unit vectors show the chemistry arrow convention, not electric dipole moments in debye.
exhibit('vectors','极性键的方向怎样合成','422',58,'分子极性 极性分子 极性键 水 二氧化碳 键角 矢量',{m:0,t:118},({m,t})=>{
 const angle=[104.5,180,t][m],a=angle*Math.PI/360,dx=Math.sin(a),dy=Math.cos(a),s=m===0?-1:1
 const y=164-68*dy,ax=['O','C','A'][m],x=['H','O','X'][m],sum=angle===180?0:2*dy
 let f=rect(6,8,386,304,ice,17)+text(199,35,'从 δ⁺ 指向 δ⁻',gray,20)+rect(404,8,370,304,mint,17)+text(589,35,sum?'平移后作平行四边形':'等长反向的两个箭头',teal,20)
 for(const u of [-1,1]){
  const px=199+140*dx*u,py=y+140*dy,ox=-dy*u*21,oy=dx*21
  f+=bond(199,y,px,py,m===1?2:1,gray)
  const pts=[.25,.76].map(v=>[199+140*dx*u*v+ox,y+140*dy*v+oy])
  if(s<0)pts.reverse()
  f+=arrow(...pts[0],...pts[1],blue,4)+node(px,py,x,s<0?amber:teal,27)+text(px,py+43,s<0?'δ⁺':'δ⁻',s<0?amber:teal,19)
 }
 f+=node(199,y,ax,s<0?teal:amber,28)+text(199,y-45,s<0?'δ⁻':'δ⁺',s<0?teal:amber,19)+text(199,284,angle+'°',navy,23)
 const yy=156-100*s*dy,ey=156+100*s*dy
 for(const u of [-1,1]){
  const tx=589+u*100*dx
  if(sum)f+=line(tx,156,589,ey,blue,2.5,'7 5')
  f+=arrow(589,yy,tx,156,blue,4)
 }
 f+=circ(589,yy,5,blue)+(sum>.16?arrow(589,yy,589,ey,rose,5):sum?line(589,yy,589,ey,rose,5):circ(589,yy,10,'none',rose,3))
 f+=text(589,282,sum?'合箭头沿角平分线':'两个箭头完全抵消',rose,21)
 return [`${['水','二氧化碳','等键模型 AX₂'][m]}的两根键极性箭头能抵消吗`,'每根蓝箭头取单位长度',f,
  [['键角 θ',angle+'°'],['合箭头长度',sum.toFixed(2)],['判别',sum?'有极性':'无极性']],
  '合箭头长度为 2 cos(θ/2)。只在同一模型内比较方向与相对大小，不能把这个数值当作实测偶极矩。',
  choice('m','比较对象',['H₂O','CO₂','自定 AX₂'],m)+(m===2?dial('t','模型键角',t,60,180,t+'°',true):''),
  '水和二氧化碳都含极性共价键，为什么分子的极性不同？',
  'CO₂ 中两条 C=O 键等效，表示电子云偏移的两根箭头等长、反向，正、负电荷重心重合。水分子呈角形，两根箭头沿对称轴的分量同向，因此水分子有极性。']
})

// Tetrahedral rotation group A4. Every allowed orientation is an even permutation.
const rotations45=[[0,1,2,3],[1,0,3,2],[2,3,0,1],[3,2,1,0],[1,2,0,3],[2,0,1,3],[1,3,2,0],[3,0,2,1],[2,1,3,0],[3,1,0,2],[0,2,3,1],[0,3,1,2]]
exhibit('mirror','镜像能靠旋转重合吗','422',55,'手性 对映异构体 不对称碳原子 四面体 旋光性 对称面',{m:0,t:0},({m,t})=>{
 const left=[m?'Cl':'Br','Cl','F','H'],mirror=[left[1],left[0],left[2],left[3]]
 const counts=rotations45.map(p=>p.filter((j,i)=>left[i]===mirror[j]).length),best=Math.max(...counts),n=counts[t]
 const right=rotations45[t].map(j=>mirror[j]),color={F:blue,Cl:teal,Br:amber,H:gray}
 let f=rect(5,6,370,308,ice,18)+rect(405,6,370,308,lilac,18)+line(390,15,390,305,purple,3,'8 7')
 for(const [k,groups] of [left,right].entries()){
  const cx=k?590:190,cy=178
  f+=text(cx,29,k?(t?`镜像旋转 · 方位 ${t+1}`:'原始镜像'):'参照分子',k?purple:navy,20)
  for(const [i,[u,v]] of [[-114,0],[114,0],[0,-92],[0,92]].entries()){
   const x=cx+u,y=cy+v,g=groups[i]
   f+=u?path(`M${cx} ${cy} L${x} ${cy-12} V${cy+12}Z`,gray,1,gray):join(7,j=>line(cx-3-j,cy+v*(j+2)/10,cx+3+j,cy+v*(j+2)/10,gray,3))
   f+=node(x,y,g,color[g],27,23)
   if(k)f+=circ(x,y,32,'none',left[i]===g?teal:rose,3)
  }
  f+=node(cx,cy,'C',navy,23)
 }
 return [`${m?'CHCl₂F':'CHBrClF'} 与它的镜像`,'绿圈同位相同　红圈同位不同',f,
  [['当前重合',n+' / 4'],['遍历后最多重合',best+' / 4'],['手性判别',best===4?'非手性':'手性']],
  '实楔指向观察者，虚楔指向后方。右图只做刚体旋转，遍历正四面体顶点相互对齐的全部 12 个方位。',
  choice('m','中心碳连接的原子',['四种不同','两个相同'],m)+dial('t','旋转镜像',t,0,11,`${t+1} / 12`,true),
  '把溴换成第二个氯，为什么不必交换任何两根键就能与镜像重合？',
  '两个氯相同时，这个分子有对称面。四个相连原子全不相同时，镜像改变了空间排列的手性，任何刚体旋转都不能使这对分子重合。']
})


// One conventional cube may show more particle centres than its effective count.
exhibit('share','晶胞里的粒子怎样均摊','431',96,'晶胞 均摊法 切割法 顶点 棱心 面心 体心 铜 氯化钠 氯化铯',{m:0,k:0},({m,k})=>{
 const labels=['顶点','棱心','面心','体心'],ns=[8,12,6,1],shares=[8,4,2,1],times=['⅛','¼','½','1']
 const species=[['Cu','','Cu',''],['Cl⁻','Na⁺','Cl⁻','Na⁺'],['Cl⁻','','','Cs⁺']][m],counts=[4,4,1]
 const positions=[],xyz=(i,j,h)=>[46+100*i+45*h,85+100*j-25*h]
 let f=rect(6,7,370,306,ice,17)
 for(const i of [0,2])for(const j of [0,2])for(const h of [0,2]){
  if(i===0)f+=line(...xyz(0,j,h),...xyz(2,j,h),gray,2.5)
  if(j===0)f+=line(...xyz(i,0,h),...xyz(i,2,h),gray,2.5)
  if(h===0)f+=line(...xyz(i,j,0),...xyz(i,j,2),gray,2.5)
 }
 for(let i=0;i<3;i++)for(let j=0;j<3;j++)for(let h=0;h<3;h++){
  const p=[i,j,h].filter(v=>v===1).length
  if(species[p]||k===p)positions.push([p,...xyz(i,j,h)])
 }
 for(const [i,x,y] of positions.sort((a,b)=>Number(a[0]===k)-Number(b[0]===k))){
  const c=species[i]==='Cl⁻'?teal:species[i]==='Cu'?amber:blue
  if(i===k)f+=circ(x,y,20,'#fff',rose,3)
  f+=select('k',i,labels[i],circ(x,y,i===k?14:10,species[i]?c:'white',species[i]?'#fff':edge,2))
 }
 for(let i=0;i<4;i++){
  const y=54+i*64,c=i===k?rose:navy
  f+=select('k',i,labels[i],rect(394,y-27,379,54,i===k?'#fff0f3':ice,12,i===k?rose:'none')+text(443,y,labels[i],c,21)+text(535,y,species[i]||'空',species[i]==='Cl⁻'?teal:species[i]==='Cu'?amber:species[i]?blue:gray,21)+text(673,y,`${species[i]?ns[i]:0} × ${times[i]} = ${species[i]?ns[i]/shares[i]:0}`,c,21))
 }
 f+=text(584,288,`每个${labels[k]}由 ${shares[k]} 个晶胞占有`,navy,19)
 return [`${['铜','氯化钠','氯化铯'][m]}晶胞的分摊计算`,'点选位置或算式',f,
  [['每个该位点计入',species[k]?times[k]:'0'],['该类粒子贡献',species[k]?`${ns[k]/shares[k]} 个 ${species[k]}`:'未占据'],['晶胞实际粒子数',m?`${counts[m]} 阳 + ${counts[m]} 阴`:'4 个 Cu']],
  '红圈表示当前同类位置，空心表示未占据。这里取立方晶胞，顶点、棱心、面心的粒子分别由相邻的 8、4、2 个晶胞共有。',
  choice('m','对照立方晶胞',['Cu','NaCl','CsCl'],m)+choice('k','查看位置',labels,k),
  '氯化钠晶胞里，氯离子占顶点和面心，钠离子占棱心和体心。两种离子数相等吗？',
  '氯离子共 8 × ⅛ + 6 × ½ = 4 个。钠离子共 12 × ¼ + 1 = 4 个。化学式表示这两种离子的最简个数比。']
})

exhibit('neighbor','从最近邻数到离子个数比','432',101,'离子晶体 配位数 正八面体 正四面体 氯化钠 氯化铯 氟化钙',{m:2,k:0,t:4},({m,k,t})=>{
 const formula=['NaCl','CsCl','CaF₂'][m],ions=[['Na⁺','Cl⁻'],['Cs⁺','Cl⁻'],['Ca²⁺','F⁻']][m]
 const counts=[[6,6],[8,8],[8,4]][m],n=counts[k],v=[],c=[blue,teal],names={4:'正四面体',6:'正八面体',8:'立方体'}
 if(n===6)for(let i=0;i<3;i++)for(const d of [-1,1])v.push([0,1,2].map(j=>i===j?d:0))
 else for(const a of [-1,1])for(const b of [-1,1])for(const z of [-1,1])if(n===8||a*b*z===1)v.push([a,b,z].map(u=>u/Math.sqrt(3)))
 const phi=(12+2*t)*Math.PI/180,theta=.32,r=135
 const project=([a,b,z])=>{
  const x=a*Math.cos(phi)-b*Math.sin(phi),y=a*Math.sin(phi)+b*Math.cos(phi),h=y*Math.sin(theta)-z*Math.cos(theta),d=y*Math.cos(theta)+z*Math.sin(theta)
  return [205+r*x,160+r*h,d]
 }
 const points=v.map(project)
 let f=rect(5,6,400,308,ice,17)
 points.forEach(([x,y],i)=>{
  for(let j=0;j<i;j++){
   const len=Math.hypot(...v[i].map((a,k)=>a-v[j][k]))
   if(Math.abs(len-({4:Math.sqrt(8/3),6:Math.SQRT2,8:2/Math.sqrt(3)})[n])<.001)f+=line(x,y,points[j][0],points[j][1],gray,2.5,'6 5')
  }
  f+=line(x,y,205,160,c[k],3)
 })
 for(const [x,y,d] of [...points,[205,160,0]].sort((a,b)=>a[2]-b[2])){
  if(x===205&&y===160)f+=circ(x,y,20,c[k],'white',3)
  else f+=circ(x,y,15+3*d,c[1-k],'white',2)
 }
 f+=text(595,33,'中心和最近邻',navy,23)
 for(const i of [0,1]){
  const y=88+i*70
  f+=select('k',i,ions[i],rect(426,y-29,342,58,i===k?mint:ice,11,i===k?teal:'none')+circ(451,y,13,c[i])+text(515,y,ions[i],c[i],23)+text(580,y,'→',gray,23)+text(677,y,`${counts[i]} 个 ${ions[1-i]}`,c[1-i],21))
 }
 f+=text(594,225,'从两端计算同一批相邻关系',gray,20)+text(594,271,`1 × ${counts[0]} = ${m===2?2:1} × ${counts[1]}`,teal,27,680)
 return [`${formula} 中 ${ions[k]} 的最近邻`,'虚线勾勒多面体轮廓',f,
  [['异号最近邻',`${n} 个 ${ions[1-k]}`],['近邻围成',names[n]],['阳、阴离子数比',m===2?'1 ∶ 2':'1 ∶ 1']],
  '只取与中心离子距离最近的一层异号离子。相邻关系的总数等于某类离子数乘以该类离子的配位数。',
  choice('m','晶体模型',['NaCl','CsCl','CaF₂'],m)+choice('k','选择中心离子',ions,k)+dial('t','转动观察',t,0,12,`${12+2*t}°`,true),
  'CaF₂ 中一个钙离子有 8 个最近邻氟离子，为什么化学式中氟的下标是 2？',
  '每个氟离子又同时邻近 4 个钙离子。从两侧统计，钙离子数 × 8 等于氟离子数 × 4，得到个数比 1 ∶ 2。']
})

exhibit('crown','冠醚空腔与离子识别','433',118,'超分子 冠醚 主客体 分子识别 金属离子 锂 钠 钾',{m:1,k:1,t:6},({m,k,t})=>{
 const ions=['Li⁺','Na⁺','K⁺'],n=m+4,r=75+22*m,ir=44+22*k,ox=203,oy=160,cx=203+(1-t/6)*365
 const at=(j,q)=>[ox+Math.cos(-Math.PI/2+j*2*Math.PI/(3*n))*q,oy+Math.sin(-Math.PI/2+j*2*Math.PI/(3*n))*q]
 const positions=Array.from({length:3*n},(_,i)=>at(i,r+(i%3?14:0))),fit=m===k
 let f=rect(6,7,386,306,ice,18)+rect(414,7,360,306,k===m?mint:sand,18)
 f+=text(594,38,`空腔与 ${ions[k]} 的相对大小`,navy,20)+text(594,281,t<6?'让客体离子靠近空腔':fit?'图示尺寸相配':m>k?'空腔相对偏大':'空腔相对偏小',fit?teal:amber,20)
 for(const [i,[x,y]] of positions.entries()){
  const [X,Y]=positions[(i+1)%positions.length]
  f+=line(x,y,X,Y,navy,4)
 }
 if(t===6&&fit)for(let j=0;j<n;j++)f+=line(ox,oy,...positions[j*3],teal,3,'6 5')
 f+=`<g opacity="${fit?.92:.78}">`+circ(cx,oy,ir,['#af5425','#198369','#765aa8'][k],'white',2)+`</g>`+(t>2&&t<6?'':text(cx,oy,ions[k],'#fff',27,660))
 for(let j=0;j<n;j++)f+=node(...positions[j*3],'O',rose,16,19)
 if(t===6){
  f+=circ(593,153,r-31,'none',gray,3)+circ(593,153,ir,'none',purple,3)+text(593,154,fit?'匹配':m>k?'有空隙':'超出',fit?teal:amber,22)
 }
 return [`${n*3}-冠-${n} 的尺寸选择性`,'圆的大小只表相对关系',f,
  [['成环原子',`${3*n} 个`],['朝向空腔的氧',`${n} 个`],['图示匹配离子',ions[m]]],
  '对照图 3-3-9 看空腔与离子尺寸。灰圈是简化的空腔边界，紫圈代表离子。实际选择性还受溶剂、构象等因素影响。',
  choice('m','冠醚',['12-冠-4','15-冠-5','18-冠-6'],m)+choice('k','客体离子',ions,k)+dial('t','平移比较尺寸',t,0,6,t===6?'重叠观察':'靠近中',true),
  '把 Na⁺ 换成 K⁺，为什么图中与它匹配的冠醚环也增大了？',
  'K⁺ 半径较大。较大的空腔使环上多个氧原子能同时与它形成合适的相互作用。尺寸匹配有利于识别，但不能单独确定结合强弱。']
})


// Stick heights are rounded visual readings of the labelled sticks only. Peak positions are from the plates.
exhibit('mass','质谱中最高的峰说明什么','532',134,'质谱图 质荷比 分子离子 峰 戊烷 相对分子质量 质谱仪 碎片离子',{m:0,k:2},({m,k})=>{
 const plotted=m?[[26,4],[27,25],[29,12],[39,5],[41,18],[43,2],[55,100],[56,50],[57,5],[73,37],[85,7],[99,2],[128,1]]:[[15,1.5],[29,25],[43,100],[57,3],[72,10]]
 const ids=m?[55,56,73,99,128]:[15,29,43,57,72],mz=ids[k],base=m?55:43,top=mz===base,whole=k===4,w=m?140:80,dx=650/w
 const ion=m?(whole?'C₇H₁₂O₂⁺·':'待判定'):['CH₃⁺','C₂H₅⁺','C₃H₇⁺','C₄H₉⁺','C₅H₁₂⁺·'][k]
 let f=rect(5,5,770,310,ice,16)+text(33,24,'相对丰度',gray,18,550,'start')
 f+=line(76,58,76,252,gray,2)+line(76,252,748,252,gray,2)
 for(const j of [0,50,100]){
  const y=252-1.82*j
  f+=text(66,y,j+'%',gray,17,500,'end')+line(76,y,746,y,j?edge:gray,1.5)
 }
 for(let j=0;j<=w;j+=m?20:10)f+=text(76+dx*j,276,j,gray,17)+line(76+dx*j,252,76+dx*j,259,gray,2)
 f+=text(409,305,'质荷比 m/z',gray,18)
 const slot=m?145:567
 f+=rect(slot-54,49,143,107,'white',13,edge,1)+text(slot+17,75,'m/z = '+mz,teal,20)+text(slot+17,106,top?'基峰':whole?'分子离子峰':'选中峰',navy,19)+text(slot+17,135,ion,navy,20)
 for(const [mass,h] of plotted){
  const x=76+dx*mass,y=252-1.82*h,active=mz===mass,j=ids.indexOf(mass),c=active?rose:mass===base?teal:gray
  let stem=line(x,251,x,y,c,active?6:m?2:3)
  if(j!==-1){
   const tagX=x+(m&&mass===56?23:0)
   stem+=text(tagX,y-20,mass,c,19,active?700:550)+rect(tagX-16,y-37,32,Math.max(55,270-y),'transparent',4)
   if(active)stem+=circ(x,y,6,rose)
   stem=select('k',j,'选择 '+mass,stem)
  }
  f+=stem
 }
 return [`${m?'丙烯酸酯':'戊烷'}的质谱证据`,m?'第 158 页 · 迁移练习':'第 134 页 · 图 3-2-5',f,
  [['选中峰 m/z',mz],['基峰 m/z',base],['样品相对分子质量',m?128:72]],
  '只选教材标注的峰，峰高按原图近似绘制。两幅图中的分子离子都带一个单位正电荷。最强峰定为 100%，分子离子峰可能很弱。',
  choice('m','教材谱图',['戊烷','丙烯酸酯'],m)+choice('k','追踪质荷比',ids,k),
  m?'图中 m/z 为 55 的峰最高，可以将相对分子质量定为 55 吗？':'m/z 为 43 的峰最强，为什么教材由 72 确定戊烷的相对分子质量？',
  m?'不可以。最高峰只说明对应离子的相对丰度最大。教材提供的相对分子质量为 128，结合元素分析可推出分子式 C₇H₁₂O₂。':'图中 43 对应碎片离子 C₃H₇⁺，72 对应单电荷分子离子。识别分子离子峰需要考虑碎片和同位素，不能一概取最右峰。',m?158:134]
})

exhibit('paper','纸上色谱为什么能分离混合物','532',133,'纸上色谱 色谱法 分离 混合物 流动相 固定相',{m:0,t:17},({m,t})=>{
 const q=t/20,front=251-212*q,xs=[153,276,399],a=251-158*q,b=251-[60,158,176][m]*q
 const dist=Math.abs(a-b),apart=dist>22
 let f=rect(6,7,482,306,ice,17)+rect(73,23,399,250,'white',5,edge)
 f+=rect(74,front,397,272-front,'#e6f5fc',0)+line(75,251,471,251,gray,2,'5 6')+line(75,front,471,front,blue,2,'8 5')
 f+=text(40,251,'起点',gray,18)+(front<223?text(40,front,'前沿',blue,18):'')
 const spot=(x,y,c)=>`<ellipse cx="${x}" cy="${y}" rx="24" ry="${9+q*3}" fill="${c}" opacity=".8"/>`+`<ellipse cx="${x}" cy="${y}" rx="15" ry="7" fill="${c}" />`
 for(const [i,xx] of xs.entries())f+=text(xx,293,['对照 A','混合物','对照 B'][i],navy,19)
 f+=spot(xs[0],a,teal)+spot(xs[2],b,amber)
 if(dist<2)f+=spot(xs[1],a,purple)
 else f+=spot(xs[1],a,teal)+spot(xs[1],b,amber)
 f+=text(637,33,'离起点的距离示意',navy,21)
 for(const [i,y] of [a,b].entries()){
  const yy=81+i*60,c=i?amber:teal
  f+=text(525,yy,i?'B':'A',c,24)+rect(552,yy-11,189,22,ice,6)
  if(q>0)f+=rect(552,yy-11,189*(251-y)/212,22,c,6)
 }
 f+=tag(636,210,246,t===0?'起点重合':m===1?'共同迁移':apart?'两斑点可分辨':'两斑点有重叠',apart?teal:purple,apart?mint:lilac,20)+text(636,269,'同一展开条件下比较',gray,18)
 return ['对照斑点与混合样品','纸上色谱原理拓展 · 定性模型',f,
  [['前沿位置',q===0?'起点':q===1?'终点':'上移中'],['相对迁移',t===0?'尚未展开':m===1?'A 与 B 相同':m===2?'B 快于 A':'A 快于 B'],['混合样斑点',apart?'可分辨':'未分开']],
  '流动相向上移动，组分在两相间的分配不同，迁移快慢就可能不同。教材在方法史中提到纸上色谱，此图用假想组分说明原理。',
  choice('m','组分迁移差异',['明显','相同','接近'],m)+dial('t','展开进程',t,0,20,`${5*t}%`,true),
  '混合物一栏只有一个斑点，能否直接断定样品为纯物质？',
  '不能。两种物质在某种条件下可能迁移得一样远，或因展开不足而重叠。比较另一种条件下的分离情况有助于判断。']
})

exhibit('element','用燃烧数据还原分子式','532',133,'燃烧分析法 元素组成 实验式 分子式 元素分析 医用胶 相对分子质量',{step:1,focus:3},({step,focus})=>{
 const symbol=['C','H','N','O'],colors=[navy,blue,purple,rose],data=[
  ['70.4 g CO₂','70.4 ÷ 44','1.6','19.2','8'],
  ['19.8 g H₂O','19.8 ÷ 18 × 2','2.2','2.2','11'],
  ['2.24 L N₂','2.24 ÷ 22.4 × 2','0.2','2.8','1'],
  ['30.6 g 样品','6.4 ÷ 16','0.4','6.4','2']]
 const explanation=['每 1 mol CO₂ 含 1 mol 碳原子','每 1 mol H₂O 含 2 mol 氢原子','标准状况下按 22.4 L/mol 换算 N₂，再乘 2','m(O) = 30.6 − 19.2 − 2.2 − 2.8 = 6.4 g']
 let f=''
 for(const [j,x] of [46,174,377,534,633,727].entries())f+=text(x,29,['元素','已知','求 n 的算式','n / mol','m / g','最简比'][j],gray,19)
 data.forEach(([t,e,q,g,z],j)=>{
  const y=80+j*55,c=colors[j],visible=step>0||j!==3
  f+=select('focus',j,symbol[j],rect(5,y-24,770,48,focus===j?mint:ice,8,focus===j?teal:'none')+node(46,y,symbol[j],c,18,21)+text(174,y,t,navy,21)+text(377,y,visible?e:'差量法',c,20)+text(534,y,visible?q:'?',navy,21)+text(633,y,visible?g:'?',navy,21)+text(727,y,step>=2?z:'?',teal,23))
 })
 f+=text(390,294,step===0&&focus===3?'先由已知产物求碳、氢、氮三种元素的质量':step===3?'实验式式量为 153，所测相对分子质量为 153.0，倍数为 1':explanation[focus],teal,21)
 return ['从样品质量到医用胶的分子式','教材实测数据 · 氮气已换算为标准状况',f,
  [['样品质量','30.6 g'],['实验式',step>=2?'C₈H₁₁NO₂':'待推导'],['分子式',step===3?'C₈H₁₁NO₂':'待核对']],
  '按案例只含 C、H、N、O 计算。先求碳、氢、氮三元素的质量，再由差量求氧。把各元素的原子物质的量都除以 0.2 mol，得到最简整数比。',
  choice('step','推导过程',['碳氢氮','推算氧','最简比','分子式'],step,2)+choice('focus','点选元素查看依据',symbol,focus),
  '为什么不能把二氧化碳和水中所含氧元素的质量相加作为样品中的氧？',
  '燃烧过程中外界氧气也参与反应，生成物中的氧有不同来源。样品只含这四种元素时，可以从样品总质量中扣除碳、氢、氮的质量。']
})


// Observation-only diagrams. No reagent preparation or reaction protocol.
exhibit('aldehyde','乙醛与丙酮的还原性对照','523',77,'醛基 醛 酮 银镜反应 乙醛 丙酮 氧化亚铜 银氨溶液 还原性 氢氧化铜',{m:0,t:9},({m,t})=>{
 const q=t/10
 let f=''
 for(let k=0;k<2;k++){
  const x=71+394*k,y=172,j=x+174
  f+=rect(x-64,6,372,308,ice,17)+text(x+119,35,k?'丙酮　CH₃COCH₃':'乙醛　CH₃CHO',k?navy:teal,22)
  f+=path(`M${x-38} 122 V229 A38 38 0 0 0 ${x+38} 229 V122Z`,'none',0,m?'#9ac9e9':'#dfeef6')
  if(m&&k===0){
   for(let i=0;i<74*q;i++){
    const a=2.39996*i,r=Math.sqrt(i/74),u=32*Math.cos(a)*r,v=17*Math.sin(a)*r
    f+=circ(x+u,235+v+(1-q)*36*Math.cos(i)-6*(1-q),4.4,i%2?'#bc5737':'#91321f')
   }
  }
  if(!m&&!k&&q>0){
   for(let i=-37;i<=37;i++){
    const y0=216-97*q+7*Math.sin(i*.18),y1=226+Math.sqrt(37**2-i**2),v=Math.round(158+75*Math.cos((i+11)/8))
    f+=line(x+i,y0,x+i,y1,`rgb(${v},${v+9},${v+17})`,1.8)
   }
  }
  if(m&&k&&q>0)f+=`<g opacity="${q}">`+path(`M${x-38} 122 V229 A38 38 0 0 0 ${x+38} 229 V122Z`,'none',0,'#d9e2e9')+`</g>`
  f+=path(`M${x-44} 75 h5 V228 A39 39 0 0 0 ${x+39} 228 V75 h5`,gray,3)+line(x-43,75,x+43,75,gray,2)+line(x-28,90,x-28,218,'white',4)
  f+=text(j,93,'O',rose,25)+bond(j,113,j,135,2)+text(j,154,'C',navy,25)+line(j-15,165,j-53,187,navy)+line(j+15,165,j+53,187,k?navy:teal,4)+text(j-62,206,'H₃C',navy,21)+text(j+62,206,k?'CH₃':'H',k?navy:teal,22)
  f+=text(j,251,k?'羰基两侧都是碳':'羰基碳上有氢',k?gray:teal,19)
  f+=text(x+120,290,t===0?'现象对照前':k?(m?'无砖红色 Cu₂O':'无银镜'):(m?'砖红色 Cu₂O':'银镜 · 金属银'),k?gray:m?amber:teal,21)
 }
 return [`${m?'氧化亚铜沉淀':'银镜'}出现在哪一侧`,m?'新制 Cu(OH)₂，碱性条件下加热':'银氨溶液，60—70 ℃ 水浴',f,
  [['被氧化的物质','乙醛'],['醛基碳的化合价','+1 → +3'],['受电子的元素',m?'Cu　+2 → +1':'Ag　+1 → 0']],
  '图示仅比较乙醛与丙酮的特征信号。乙醛中醛基被氧化，在碱性条件下生成乙酸盐。右侧只表示未出现相同的特征产物。',
  choice('m','氧化剂',['银氨溶液','新制 Cu(OH)₂'],m)+dial('t','显示特征现象',t,0,10,t===0?'初始':t===10?'完整':'显现中',true),
  '两者都有羰基，为什么这两项检验能把乙醛和丙酮区分开？',
  '乙醛的醛基能被这两种弱氧化剂氧化，丙酮在相同条件下不显相应阳性。其他还原性物质也可能给出阳性，判断未知物时要结合其他证据。']
})

exhibit('soap','油脂皂化中的三个酯基','524',93,'酯基 油脂 硬脂酸甘油酯 水解反应 皂化反应 甘油 高级脂肪酸钠 肥皂',{t:1,m:0},({t,m})=>{
 const r=m?'C₁₅H₃₁':'C₁₇H₃₅',acid=m?'棕榈酸':'硬脂酸',count=3-t
 let f=rect(6,6,231,308,ice,16)+rect(249,6,517,308,mint,16)+text(121,22,t===3?'甘油':'甘油骨架',navy,20)+text(506,22,t===3?acid+'钠':acid+'形成的酯基或盐',teal,20)
 f+=line(68,103,68,285,gray,3)
 for(let i=0;i<3;i++){
  const y=110+87*i,broken=i<t,x=broken?498:314
  f+=rect(19,y-20,97,40,ice,3)+text(68,y,i===1?'CH':'CH₂',navy,23)+line(107,y,149,y,navy,3)+text(173,y,'O',blue,25)
  if(broken)f+=text(198,y,'H',blue,25)+text(278,y,'+',gray,25)+text(362,y,'Na⁺',purple,23)+text(429,y,'⁻O',teal,23)+line(449,y,x-17,y,teal,3)
  else f+=line(193,y,x-17,y,rose,5)
  f+=text(x,y,'C',navy,24)+bond(x,y-16,x,y-34,2)+text(x,y-50,'O',teal,23)+line(x+18,y,x+81,y,gray)+text(x+144,y,r,navy,23)
  if(!broken)f+=text(x+313,y,'酯基',rose,19)
 }
 return [`${acid}甘油酯的碱性水解`,t===3?'三处酯基均已水解':'红线标出待水解的酯键',f,
  [['剩余酯基',`${count} 个`],['消耗 NaOH',`${t} mol`],['生成脂肪酸钠',`${t} mol`]],
  '以 1 mol 油脂为基准，各分子都按图示水解相同数目的酯基。分步只用于追踪键和计量关系，不表示实际水解顺序或速率。',
  choice('m','选取油脂',['硬脂酸甘油酯','棕榈酸甘油酯'],m)+dial('t','每分子已水解的酯基',t,0,3,`${t} 个`,true),
  '为什么酯基全部水解后得到的甘油和脂肪酸钠的物质的量之比是 1 ∶ 3？',
  '一个油脂分子中只有一个甘油骨架，却有三个酯基。每个酯基水解消耗一个 OH⁻，形成一个羧酸根。全部水解后甘油骨架上恢复三个羟基。']
})


// Table 1-3-1 adopts the convention in which a positive electron affinity means heat released.
exhibit('affinity','得一个电子一定释放能量吗','413',25,'电子亲和能 第一电子亲和能 放热 吸热 氟 氯 电离能',{k:4,t:1},({k,t})=>{
 const sym=['Li','C','N','O','F','Cl','Br','I'],energy=[59.6,122,-71,141,328,349,325,295],e=energy[k]
 let f=rect(5,6,488,307,ice,16)+text(57,29,'第一电子亲和能 / (kJ·mol⁻¹)',gray,19,550,'start')
 f+=line(24,233,475,233,gray,2)+text(17,233,0,gray,16)
 energy.forEach((v,i)=>{
  const x=52+i*58,y=233-.42*v,c=i===k?rose:v<0?amber:teal
  f+=select('k',i,sym[i],rect(x-23,52,46,242,'transparent',4)+rect(x-13,Math.min(y,233),26,Math.abs(y-233),c,4)+text(x,y+(v<0?11:-18),String(v).replace('-','−'),c,18)+text(x,302,sym[i],i===k?rose:navy,18))
 })
 f+=rect(506,6,268,307,e>0?mint:sand,16)+text(640,39,'气态原子得电子',navy,20)
 f+=text(640,88,`${sym[k]}(g) + e⁻`,navy,24)+arrow(640,117,640,174,navy,3)+text(640,207,t?`${sym[k]}⁻(g)`:'?',navy,26)
 if(t)f+=text(640,265,(e>0?'释放 ':'吸收 ')+Math.abs(e)+' kJ/mol',e>0?teal:amber,21)
 return [`${sym[k]} 的第一电子亲和能`,'按教材的能量正负号约定',f,
  [['气态原子',sym[k]],['能量变化',t?(e>0?'放热':'吸热'):'待判别'],['电子亲和能 / (kJ·mol⁻¹)',String(e).replace('-','−')]],
  '按教材表 1-3-1 列值，其他资料的测值可能有差异。本表释放能量记为正，吸收记为负，与对应反应的焓变符号相反。',
  choice('k','比较元素',sym,k)+choice('t','图示依据',['仅数据','显示能量'],t),
  '对照氮、氧和氟，再比较氟与氯。能否把电负性的顺序直接套给电子亲和能？',
  '不能。氮原子得一个电子要吸收能量。氯的第一电子亲和能比氟大，氟的电负性却比氯大，这两个量描述的过程不同。']
})

exhibit('bonds','沿着同一组键比较键长与键能','421',44,'键长 键能 共价键 碳碳双键 碳碳三键 卤化氢 断键',{m:0,k:1},({m,k})=>{
 const sets=[[['C','C',154,347],['C','C',134,614],['C','C',121,839]],[['H','F',92,565],['H','Cl',127,431],['H','Br',141,363]],[['Cl','Cl',199,243],['Br','Br',228,193],['I','I',266,151]]]
 const rows=sets[m],n=rows[k],units=(i)=>m?1:i+1,names=rows.map(([a,b],i)=>a+['—','= ','≡'][units(i)-1].trim()+b)
 let f=rect(6,7,768,306,ice,17)+text(188,29,'按核间距同比例绘制',navy,20)+text(529,29,'键能 / (kJ·mol⁻¹)',navy,20)
 rows.forEach(([a,b,d,E],i)=>{
  const y=90+84*i,c=i===k?teal:gray
  f+=select('k',i,names[i],rect(17,y-35,746,70,i===k?'white':'transparent',12,i===k?teal:'none')+bond(63,y,63+d,y,units(i),c,3)+node(63,y,a,c,22,20)+node(63+d,y,b,c,22,20)+rect(400,y-11,260,22,edge,7)+rect(400,y-11,E*.303,22,i===k?amber:'#819ab0',7)+text(713,y,E,i===k?amber:navy,22))
 })
 return [`${names[k]} 的两个键参数`,'表 2-1-1 与表 2-1-2 对读',f,
  [['键长',`${n[2]} pm`],['键能',`${n[3]} kJ/mol`],['相对本组第一行',`${(n[3]/rows[0][3]).toFixed(2)} 倍键能`]],
  '比较同组的核间距、键能和键型。图中圆心表示原子核的位置，圆的大小只为显示符号。表列不少键能为平均值。',
  choice('m','比较系列',['碳碳键','氢卤键','卤素单质'],m)+choice('k','选择共价键',names,k),
  '若把碳碳双键看成两个完全一样的碳碳单键，会与哪些数据矛盾？',
  '碳碳双键键能为 614 kJ/mol，小于两倍单键键能 694 kJ/mol。双键由一个 σ 键和一个 π 键组成，两种成键方式不同。']
})

exhibit('hybrid','碳原子怎样分配四个价轨道','422',50,'杂化轨道理论 甲烷 乙烯 乙炔 sp³ sp² σ键 π键',{m:1,t:1},({m,t})=>{
 const types=['sp³','sp²','sp'],formula=['甲烷 CH₄','乙烯 C₂H₄','乙炔 C₂H₂'][m],h=4-m
 const bondsN=[1,2,3][m],name=types[m]
 let f=rect(5,7,372,306,ice,16)+text(191,37,'一个碳原子的价轨道',navy,20)
 for(let i=0;i<4;i++){
  const x=66+83*i,c=i<h?teal:purple
  f+=rect(x-32,78,64,51,i<h?mint:lilac,9,c,1.5)+text(x,104,i?'2p':'2s',c,20)
  f+=rect(x-32,202,64,51,i<h?mint:lilac,9,c,1.5)+text(x,228,i<h?(t?name:'?'):'2p',c,21)
 }
 const mid=66+(h-1)*41.5
 f+=line(66,144,66+(h-1)*83,144,teal,3)+arrow(mid,145,mid,193,teal,3)
 for(let j=h;j<4;j++)f+=arrow(66+83*j,141,66+83*j,191,purple,3)
 f+=text(191,285,`参与杂化 ${h} 个　保留 ${m} 个`,gray,19)
 f+=rect(391,7,383,306,mint,16)+text(582,37,'成键示意 · 平面投影',teal,20)
 const carbon=m?[[511,159],[657,159]]:[[582,159]]
 for(const [i,[x,y]] of carbon.entries()){
  const s=i?1:-1
  const positions=m===0?[[0,-81],[0,81],[-81,0],[81,0]]:m===1?[[s*44,-75],[s*44,75]]:[[s*76,0]]
  for(const [j,[u,v]] of positions.entries()){
   if(m===0&&j>=2)f+=path(`M${x} ${y}L${x+u} ${y-11}V${y+11}Z`,teal,1,teal)
   else if(m===0)f+=join(7,h=>line(x-h-3,y+Math.sign(v)*(22+h*7),x+h+3,y+Math.sign(v)*(22+h*7),teal,3))
   else f+=line(x,y,x+u,y+v,teal,3)
   f+=node(x+u,y+v,'H',gray,17,19)
  }
 }
 if(m)f+=bond(511,159,657,159,t?bondsN:1,teal,3)
 for(const [x,y] of carbon)f+=node(x,y,'C',navy,22,22)
 f+=text(582,283,t?['四面体方向','平面三角形方向','直线形方向'][m]:m?'只看 σ 骨架':'四根 C—H σ 键',teal,19)
 return [`${formula} 的杂化方式`,'绿色为杂化轨道　紫色为未杂化的 p 轨道',f,
  [['杂化类型',t?name:'待推断'],['每个碳形成的 σ 键',`${h} 个`],['分子中的 π 键',t?`${m} 个`:'待推断']],
  '碳的 1 个 2s 和若干 2p 轨道参与杂化，轨道总数保持为 4 个。右侧为结构示意，同一多重键中含一个 σ 键，其他为 π 键。',
  choice('m','比较分子',['CH₄','C₂H₄','C₂H₂'],m)+choice('t','表示方式',['σ 骨架','完整键型'],t),
  '每个乙炔碳原子留下两个未杂化 p 轨道，为什么整个分子形成两个 π 键？',
  '两端碳原子各提供两个互相垂直的 p 轨道。取向对应的两个轨道侧向重叠形成一个 π 键，两组轨道共形成两个 π 键。']
})


exhibit('flow','带电棒旁的两股细流','422',57,'分子极性 极性分子 水 四氯化碳 橡胶棒 液流偏转',{s:1,t:7},({s,t})=>{
 const q=t/10
 let f=''
 for(let m=0;m<2;m++){
  const x=112+394*(1-m),rod=x+229-q*111,end=x+(m?0:q*q*118),c=m?purple:blue
  f+=rect(x-106,7,375,306,ice,16)+text(x+78,33,m?'四氯化碳 CCl₄':'水 H₂O',navy,22)
  f+=line(x,95,x,258,gray,2,'6 6')+rect(x-20,62,40,32,'white',7,gray,2)
  f+=path(`M${x} 95 Q${x} 180 ${end} 255`,c,7)
  f+=rect(rod-13,76,26,114,navy,12)
  for(let j=0;j<3;j++)f+=text(rod,99+j*34,s?'−':'+','white',20)
  f+=text(x+77,284,m?'偏转不明显':t===0?'棒较远':'朝带电棒弯曲',c,20)
 }
 return ['带电棒靠近时，细流会转向哪里','教材图 2-2-17 · 现象与推演',f,
  [['带电棒',s?'带负电':'带正电'],['水分子','有永久偶极'],['四氯化碳分子','无永久偶极']],
  '虚线表示竖直方向。四氯化碳有毒，只看教材图。直线表示偏转不明显。换电荷符号为推演，不能凭偏转大小判断分子极性。',
  choice('s','带电棒所带电荷',['正电','负电'],s)+dial('t','带电棒相对位置',t,0,10,t===10?'近':t===0?'远':'由远及近',true),
  '把带负电的棒换成带正电的棒，水流会向相反的方向偏转吗？',
  '通常仍向棒偏转。改变棒的电荷符号，液流感应带电的符号也可随之改变。液流偏转受导电性、电场分布等影响，不能仅归因于水分子取向。']
})

exhibit('ligands','同一中心离子为什么显不同颜色','423',67,'配合物 配体 中心离子 氯离子 铜离子 铁离子 氨 配位平衡 显色',{m:0,k:1},({m,k})=>{
 const examples=[
  [['H₂O',4,'[Cu(H₂O)₄]²⁺','蓝色','#5a9ad8'],['Cl⁻',4,'[CuCl₄]²⁻','黄绿色','#b4bc49'],['NH₃',4,'[Cu(NH₃)₄]²⁺','深蓝色','#2b4caa']],
  [['H₂O',6,'[Fe(H₂O)₆]³⁺','极浅紫色','#eeeaf5'],['Cl⁻',4,'[FeCl₄]⁻','黄色','#edc24b'],['SCN⁻',1,'[Fe(SCN)]²⁺','红色','#b94238']]
 ][m]
 const [lig,n,spec,name,shade]=examples[k],ion=m?'Fe³⁺':'Cu²⁺'
 let f=rect(5,6,382,308,ice,16)+text(196,32,'配体组成示意 · 省略空间构型',gray,18)
 for(let i=0;i<n;i++){
  const a=i*2*Math.PI/n,px=196+122*Math.cos(a),py=173+104*Math.sin(a)
  f+=line(196,173,px,py,teal,3)+tag(px,py,95,lig,teal,'white',21)
 }
 f+=node(196,173,ion,m?amber:blue,38,21)
 for(let i=0;i<3;i++){
  const [,,txt,,color]=examples[i],y=98*i+62
  f+=select('k',i,txt,rect(403,y-45,370,90,i===k?mint:ice,14,i===k?teal:'none')+rect(425,y-31,61,62,color,8,edge)+text(619,y,txt,i===k?teal:navy,23))
 }
 return [`${ion} 的配位环境与溶液颜色`,'点选右侧任意配离子',f,
  [['中心离子',ion],['图示配体',`${n} 个 ${lig}`],['典型颜色',name]],
  m?'抑制水解时水合铁离子肉眼近无色。SCN⁻ 可有不同配比，这里省略水配体。连线仅示配体种类和个数，不表示配位原子或空间构型。':'水合铜离子按教材简式表示。图中连线只表示配位关系。颜色用于比较，实际溶液可能同时含有多种配合物。',
  choice('m','中心离子',['Cu²⁺','Fe³⁺'],m)+choice('k','配体',examples.map(v=>v[0]),k),
  '氯化铜溶液由黄绿色逐渐转为蓝色，是否说明铜元素发生了氧化还原反应？',
  '这两种配离子中的铜都是 +2 价。氯离子和水分子竞争配位，改变它们的相对浓度能移动配位平衡，从而改变溶液的颜色。']
})

exhibit('band','掺杂怎样改变硅的导电性','423',70,'半导体 掺杂 空带 满带 禁带 导带 电子 空穴',{m:1,k:1},({m,k})=>{
 const dop=['Si','As','Ga'][m],y0=m===1?128:230,y1=m===2?189:81
 let f=rect(6,6,340,308,ice,15)+text(176,31,'硅晶体局部连接示意',gray,20)
 for(const [x,y] of [[79,95],[273,95],[79,247],[273,247]]){
  f+=line(x,y,176,171,gray,3)+node(x,y,'Si',gray,28,21)
 }
 f+=node(176,171,dop,[gray,teal,purple][m],35,26)
 f+=rect(361,6,412,308,mint,16)+arrow(407,277,407,52,gray,2.5)+text(408,31,'能量',gray,18)
 f+=rect(442,47,293,53,'#d6e4f6',7)+rect(442,218,293,55,'#89acd5',7)
 f+=text(515,73,'上方能带',navy,19)+text(515,246,'下方能带',navy,19)
 if(m)f+=line(459,y0===230?y1:y0,709,y0===230?y1:y0,m===1?teal:purple,3)
 f+=text(514,157,['禁带','施主能级','受主能级'][m],m===2?purple:teal,19)
 if(k){
  f+=arrow(665,y0-6,665,y1+11,amber,3)
  if(m!==1)f+=circ(665,230,10,'white',rose,3)
 }
 f+=node(665,k?y1:y0,'−',blue,11,16)+text(570,294,'蓝点为电子　红圈为空穴',navy,18)
 return [`${['纯硅','掺砷硅','掺镓硅'][m]}的能带示意`,'仅比较能级相对高低',f,
  [['图中中心原子',dop],['材料类型',['本征','n 型','p 型'][m]],['主要载流子',['电子与空穴','电子','空穴'][m]]],
  '图中只跟踪一个电子的去向。纯硅受激可形成电子和空穴。掺杂引入靠近上方或下方能带的能级，使产生载流子需要的能量降低。',
  choice('m','选取硅晶体',['纯硅','掺 As','掺 Ga'],m)+choice('k','跟踪电子',['激发前','激发后'],k),
  '砷和镓的价电子数与硅相差多少，为什么会形成两种不同的多数载流子？',
  '砷比硅多一个价电子，能提供较易被激发的电子。镓比硅少一个价电子，能接受邻近的电子并留下空穴。整个晶体仍保持电中性。']
})

exhibit('dipole','三种范德华力的电荷分布','424',73,'范德华力 取向力 诱导力 色散力 电荷重心 瞬时偶极 极性分子',{m:1,t:8,flip:0},({m,t,flip})=>{
 const q=t/10,d=146+(1-q)*89,types=[['永久偶极','永久偶极'],['永久偶极','诱导偶极'],['瞬时偶极','诱导偶极']][m]
 let f=rect(6,7,768,306,ice,17)
 for(let i=0;i<2;i++){
  const cx=390+(i?d:-d),ind=i&&m>0,dir=flip?-1:1,shift=dir*(ind?18*q*q:18)
  f+=text(cx,39,types[i],ind?purple:navy,21)
  f+=`<ellipse cx="${cx+shift}" cy="157" rx="108" ry="67" fill="#cde3f9" stroke="${blue}" stroke-width="2.5"/>`
  f+=circ(cx,157,10,amber)+circ(cx+shift,157,7,blue)
  if(!ind||q>.2){
   f+=text(cx-61*dir,157,'δ⁺',amber,22)+text(cx+74*dir,157,'δ⁻',blue,22)
  }
  f+=text(cx,254,!ind?m===2?'瞬时偏移':'已有极性':q?'电荷重心偏移':'重心近似重合',navy,19)
 }
 if(q>.35)f+=arrow(390-d+116,157,383,157,teal,3)+arrow(390+d-116,157,397,157,teal,3)
 f+=text(390,291,'橙点表示正电荷重心　蓝点表示负电荷重心',gray,18)
 return [`${['取向力','诱导力','色散力'][m]}从何而来`,'只画一种有利于吸引的取向',f,
  [['左侧示例',m===2?'非极性分子':'极性分子'],['右侧示例',m===0?'极性分子':'非极性分子'],['右侧电荷分布',!m?'有永久偶极':q?'受诱导':'近似对称']],
  '椭圆示意电子云。右侧非极性分子受邻近电场作用会产生诱导偶极。色散力普遍存在，实际分子间常有多种作用同时存在。',
  choice('m','比较作用',['取向力','诱导力','色散力'],m)+dial('t','相对间距',t,0,10,t===10?'近':t?'逐渐靠近':'远',true)+choice('flip','切换偏移方向',['向右','向左'],flip),
  '两个非极性分子都没有永久偶极，为什么仍有分子间吸引？',
  '电子分布有涨落，某一瞬间正负电荷重心可能不重合。瞬时偶极使邻近分子发生相关的偏移，从而产生色散吸引。']
})


exhibit('ice','一摩尔冰有多少氢键','424',79,'冰晶体 氢键 水 四面体 升华热 氢键作用能',{n:1,k:2},({n,k})=>{
 const ox=196,oy=161
 let f=rect(7,6,378,308,ice,15)+text(196,28,'以一个水分子为中心',gray,19)
 for(let i=0;i<4;i++){
  const u=i%2?1:-1,v=i<2?-1:1,x=ox+u*105,y=oy+v*79,donate=i<2,active=k===2||k===Number(!donate),c=active?teal:edge
  const hx=ox+u*105*(donate?.36:.64),hy=oy+v*79*(donate?.36:.64)
  f+=line(x,y,ox,oy,c,3.5,'6 7')+line(donate?ox:x,donate?oy:y,hx,hy,navy,3)
  f+=node(hx,hy,'H',donate?blue:gray,13,15)
  for(const [du,dv] of donate?[[u*32,9],[-u*6,-31]]:[[u*24,-23]])f+=line(x,y,x+du,y+dv,navy,3)+node(x+du,y+dv,'H',gray,12,14)
  f+=node(x,y,'O',rose,18,18)
 }
 f+=node(ox,oy,'O',rose,22,21)+text(196,291,'虚线为氢键　实线为共价键',navy,18)
 f+=text(584,34,'从每个分子数一次',navy,21)
 for(let j=0;j<2;j++){
  const y=93+j*79
  f+=rect(402,y-32,366,64,k===j||k===2?mint:ice,13)+text(480,y,j?'接受氢键':'提供氢键',navy,20)+text(647,y,`${n} × 2 = ${n*2} mol`,teal,22)
 }
 f+=text(585,234,'每条氢键被两个分子共用',gray,19)+text(585,276,`${4*n} mol ÷ 2 = ${2*n} mol`,teal,24,660)
 return [`理想冰晶体中的氢键计数`,'近似四面体的平面投影',f,
  [['水的物质的量',n+' mol'],['中心分子参与氢键','4 条'],['晶体中氢键总量',2*n+' mol']],
  '忽略晶体表面和缺陷。蓝色的氢属于中心水分子，它既可通过两个氢提供氢键，也可通过氧上的两对孤电子对接受氢键。',
  choice('k','高亮中心水分子参与的氢键',['提供','接受','全部'],k)+dial('n','水的物质的量',n,1,6,n+' mol'),
  '按课本第 79 页第 9 题，升华热取 51 kJ/mol，其中范德华力贡献 11 kJ/mol，估算氢键作用能。',
  '每摩尔水参与的氢键总量按均摊计为 2 mol。按题设，先从 51 kJ 中扣除 11 kJ，再除以 2 mol，可估得 20 kJ/mol。这是按本题数据的估算，正文所列值为 18.8 kJ/mol。']
})

exhibit('iron','检验铁离子时为什么要控制酸度','42P',81,'补铁剂 铁离子 水解 配位竞争 硫氰酸根 显色 干扰',{acid:0,iron:1,test:1},({acid,iron,test})=>{
 const red=acid&&iron&&test,conflict=iron&&!acid,color=red?'#c44840':conflict?'#e0b963':'#e4edf0'
 let f=rect(6,7,298,306,ice,17)+text(155,32,'样品的显色信号',gray,19)
 f+=path('M85 122 V221 Q85 235 101 235 H209 Q225 235 225 221 V122 Z','none',0,color)
 f+=path('M76 73 H86 V221 Q86 235 101 235 H209 Q224 235 224 221 V73 H234',gray,3)+line(85,122,225,122,gray,1.5)+line(98,85,98,207,'white',4)
 if(conflict)for(let j=0;j<23;j++)f+=circ(113+j%7*15+Math.sin(j)*3,226-Math.floor(j/7)*6,4,'#9b5632')
 f+=text(155,277,red?'出现红色':conflict?'水解可能干扰':'未见红色',red?rose:conflict?amber:gray,21)
 f+=text(539,35,'哪些因素改变判断',navy,21)
 for(const [i,[label,value]] of [
  ['样品中有 Fe³⁺',iron?'有':'无'],
  ['水解程度',!iron?'无 Fe³⁺':acid?'受到抑制':'较强'],
  ['SCN⁻ 的信号',!test?'未引入':red?'红色明显':conflict?'可能受抑制':'无红色']
 ].entries()){
  const y=98+i*76
  f+=rect(327,y-29,441,58,i===2?mint:ice,12)+text(441,y,label,navy,21)+text(659,y,value,i===2&&red?rose:teal,21)
 }
 return ['没有变红能排除 Fe³⁺ 吗','用同一组条件做对照',f,
  [['溶液酸度',acid?'较强':'较弱'],['SCN⁻',test?'有':'无'],['检验结果',!test?'未加试剂':red?'出现阳性':'未见阳性']],
  '依据课本讨论简化处理。酸度不足时，水解及可能出现的沉淀会干扰显色。图中不规定适用于所有浓度的 pH 界限。',
  choice('iron','样品中的 Fe³⁺',['无','有'],iron)+choice('acid','样品酸度',['酸度较低','酸度较高'],acid)+choice('test','是否有 SCN⁻',['无','有'],test),
  '同一批药片的两份样品一份变红，一份没有变红。能据此断言两片药的铁元素价态不同吗？',
  '还要排除检验条件的差异。固定样品和显色试剂，单独改变酸度，观察水解与配位竞争对显色的影响，再结合空白对照判断。']
})

exhibit('stack','密置层的第三层放在哪里','432',99,'金属晶体 等径圆球 密置层 最密堆积 六方最密堆积 面心立方 堆积模型',{m:1,t:3},({m,t})=>{
 const names=m?'ABCABC':'ABABAB',colors=[teal,amber,purple]
 let f=rect(6,6,424,308,ice,15)+text(218,29,'沿堆叠方向俯视',gray,18)
 const pts=[]
 for(let l=0;l<t;l++){
  const a=names.charCodeAt(l)-65
  for(let j=-3;j<=3;j++)for(let i=-4;i<=4;i++){
   const x=218+65*(i+j/2)+(a===1?32.5:0),y=170+56.29165*j+[0,18.7639,37.5278][a]
   if(x>42&&x<394&&y>74&&y<275)pts.push([x,y,a,l])
  }
 }
 for(const [x,y,a,l] of pts)f+=`<g opacity="${l===t-1?1:.68}">`+circ(x,y,31.5,colors[a],'#fff',1.4)+circ(x-8,y-8,10,'#ffffff45')+`</g>`
 f+=text(602,29,'各层的投影位置',gray,18)
 for(let j=0;j<6;j++){
  const a=names.charCodeAt(j)-65,y=285-j*42
  f+=text(492,y,`第 ${j+1} 层`,j<t?navy:gray,18)+line(546,y,741,y,edge,2)
  for(let i=0;i<3;i++)f+=circ(578+60*i,y,8,ice,edge,1)
  if(j<t)f+=node(578+60*a,y,names[j],colors[a],18,19)
 }
 return [`${m?'ABC':'AB'} 型最密堆积`,m?'面心立方 · 例如铜':'六方最密 · 例如镁',f,
  [['已显示层数',`${t} 层`],['层序',names.slice(0,t)],['重复周期',m?'3 层':'2 层']],
  '同一层内圆球紧密排列，下一层的球落在三角形空隙上方。蓝绿、橙、紫代表三类投影位置。右图按类别对齐，横向位置不作度量。',
  choice('m','第三层的位置',['回到 A','移到 C'],m)+dial('t','逐层叠放',t,1,6,`${t} 层`,true),
  '为什么前两层完全一样，却会出现两种不同的最密堆积方式？',
  '在 B 层上方还可选两类三角形空隙。第三层与第一层对齐形成 ABAB 排列，选另一类位置并按三层重复就得到 ABCABC 排列。']
})

exhibit('silica','从硅晶体到二氧化硅网络','432',104,'共价晶体 二氧化硅 碳化硅 晶体硅 金刚石 正四面体 共价键',{m:2,t:1},({m,t})=>{
 const center=m===3?'C':'Si',name=['晶体硅','碳化硅','二氧化硅','金刚石'][m],other=['Si','C','Si','C'][m],c=center==='Si'?blue:navy,n=t?4:1
 let f=rect(6,6,401,308,ice,16)
 for(let i=0;i<n;i++){
  const u=i%2?1:-1,v=i<2?-1:1,X=205+u*145,Y=160+v*103,bx=205+u*83,by=160+v*33
  if(m===2)f+=line(205,160,bx,by,blue,4)+line(bx,by,X,Y,blue,4)+node(bx,by,'O',rose,19,20)
  else f+=line(205,160,X,Y,gray,4)
  f+=node(X,Y,other,other==='Si'?blue:navy,24,20)
 }
 f+=node(205,160,center,c,31,26)
 f+=text(590,36,'围绕中心原子数最近邻',navy,20)
 const data=[
  ['每个 Si 连接 4 个 Si','每个 Si—Si 键两端共享','每个 Si 平均分摊 2 个键'],
  ['每个 Si 连接 4 个 C','每个 C 连接 4 个 Si','Si 与 C 个数比为 1 ∶ 1'],
  ['每个 Si 连接 4 个 O','每个 O 连接 2 个 Si','Si 与 O 个数比为 1 ∶ 2'],
  ['每个 C 连接 4 个 C','每个 C—C 键两端共享','每个 C 平均分摊 2 个键']
 ][m]
 data.forEach((item,j)=>{f+=tag(591,98+j*76,340,item,j===2?teal:navy,j===2?mint:ice,19)})
 return [`${name}的局部成键`,'投影示意 · 省略向外延伸的键',f,
  [['中心',center],['直接相连的原子',m===2?'O':other],['晶体的化学式',['Si','SiC','SiO₂','C'][m]]],
  '图中的 Si 或 C 按四面体方向成键。把晶体硅的每条 Si—Si 连接替换为 Si—O—Si，可帮助理解二氧化硅的网络组成。',
  choice('m','共价晶体',['晶体硅','碳化硅','二氧化硅','金刚石'],m,2)+choice('t','展开范围',['一条分支','全部四条'],t),
  '为什么硅原子周围有四个氧，组成却写成 SiO₂？',
  '每个氧桥连两个硅，按连接关系每个硅分摊 4 × ½ = 2 个氧。SiO₂ 反映原子的最简个数比，晶体中没有独立的 SiO₂ 分子。']
})


exhibit('shuttle','酸碱变化怎样移动分子梭','433',118,'分子梭 超分子 分子识别 酸碱性 质子化 冠醚',{acid:1,t:6},({acid,t})=>{
 const x=219+342*(acid?t/10:1-t/10)
 let f=rect(5,6,770,308,ice,17)+text(390,30,'环状分子 B 可沿轴状分子 A 移动',navy,20)
 f+=path(`M${x-37} 163 A37 76 0 0 1 ${x+37} 163`,purple,13)
 f+=line(76,163,704,163,gray,12)+circ(75,163,34,navy)+circ(705,163,34,navy)
 f+=rect(151,141,136,44,blue,8)+text(204,163,'＋','white',22)+text(234,163,'＋','white',22)
 f+=rect(494,141,134,44,acid?teal:'#9bb8c5',8)+text(561,163,acid?'NH₂⁺':'NH',acid?'white':navy,22)
 f+=path(`M${x-37} 163 A37 76 0 0 0 ${x+37} 163`,purple,13)
 f+=text(219,62,'位点 1',blue,20)+text(561,62,'位点 2',teal,20)
 if(t<10)f+=arrow(390-(acid?56:-56),254,390+(acid?56:-56),254,purple,4)
 f+=text(390,278,acid?'位点 2 获得质子，环更倾向于停在这里':'位点 2 失去质子，环更倾向于位点 1',teal,21)
 return [`分子梭向位点 ${acid?2:1} 移动`,'图 3-3-11 的结构示意',f,
  [['环境',acid?'酸性':'碱性'],['位点 2',acid?'质子化':'去质子化'],['较强识别位置',acid?'位点 2':'位点 1']],
  '左右两端的大基团把环限制在轴上。切换介质后，拖动滑块比较分子梭的两种状态。横向位置只用于说明切换方向。',
  choice('acid','介质变化',['转为碱性','转为酸性'],acid)+dial('t','环的位置',t,0,10,t===10?'目标位点':t===0?'原位点':'移动中',true),
  '改变介质后，轴的骨架没有断裂，环为什么会换一个停留位置？',
  '介质改变位点 2 的质子化状态，从而改变它与环之间的非共价作用。两个识别位点的相对作用强弱发生改变，环的优先停留位置跟着改变。']
})

exhibit('bragg','晶面间距怎样影响衍射','43P',123,'X射线衍射 晶体 周期性 晶面间距 布拉格 衍射角',{k:0,t:30},({k,t})=>{
 const d=[1,1.5,2][k],a=t*Math.PI/180,ratio=2*d*Math.sin(a),p=ratio*2*Math.PI,u=163*Math.cos(a),v=163*Math.sin(a)
 let f=rect(5,6,394,308,ice,18)+text(202,29,'相邻晶面的散射示意',navy,20)
 for(let i=0;i<2;i++){
  const y=174+49*d*i,c=i?purple:teal
  f+=line(27,y,377,y,edge,2)+join(11,j=>circ(42+32*j,y,6,gray))
  f+=arrow(202-u,y-v,202,y,c,3.5)+arrow(202,y,202+u,y-v,c,3.5)
 }
 f+=line(37,174,37,174+49*d,gray,2,'4 4')+text(24,174+24.5*d,'d',navy,20)
 f+=rect(412,6,361,308,mint,18)+text(592,30,'等振幅的两列波',navy,20)
 for(let i=0;i<3;i++){
  const y=[82,151,251][i],c=[teal,purple,rose][i],wave=x=>{const s=x*Math.PI/30;return 17*((i===1?0:Math.sin(s))+(i===0?0:Math.sin(s+p)))}
  f+=text(455,y,['上层','下层','合成'][i],c,18)+line(492,y,747,y,edge,2)+path(join(121,j=>`${j?'L':'M'}${496+2*j} ${y-wave(j)}`),c,3)
 }
 f+=line(428,200,754,200,edge,2)
 return ['两层散射波何时相互加强','衍射原理拓展 · 两晶面简化模型',f,
  [['光程差 ÷ 波长',ratio.toFixed(3)],['相对强度',`${(100*Math.cos(p/2)**2).toFixed(1)}%`],['光程差为整倍波长',Math.abs(ratio-Math.round(ratio))<1e-6?'是':'否']],
  'θ 是射线与晶面的夹角，光程差为 2d sin θ。只叠加两列等振幅波并按最大强度归一化，不能当作青蒿素晶体的实测衍射谱。',
  choice('k','晶面间距 d',['1 λ','1.5 λ','2 λ'],k)+dial('t','掠射角 θ',t,10,50,`${t}°`,true),
  '固定 θ 为 30°，把晶面间距从 1 个波长改成 1.5 个波长，合成波有何变化？',
  '此时光程差恰好等于晶面间距。相差一个波长时两列波同相加强，相差一个半波长时反相抵消。真实晶体的衍射还受晶胞内原子排布影响。']
})


exhibit('skeletal','键线式里的碳和氢藏在哪里','511',6,'键线式 丁烷 氯乙烷 环戊烷 碳骨架 结构简式',{m:0,t:1},({m,t})=>{
 const name=['丁烷','氯乙烷','环戊烷'][m],mols=['C₄H₁₀','C₂H₅Cl','C₅H₁₀']
 const xy=[[[90,212],[196,127],[302,212],[408,127]],[[131,214],[243,126],[355,214]],Array.from({length:5},(_,j)=>[251+123*Math.sin(j*2*Math.PI/5),168-112*Math.cos(j*2*Math.PI/5)])][m]
 const labels=[['CH₃','CH₂','CH₂','CH₃'],['CH₃','CH₂','Cl'],Array(5).fill('CH₂')][m],total=[10,5,10][m]
 let f=rect(6,7,485,306,ice,16)
 for(let i=0;i<xy.length-(m===2?0:1);i++)f+=line(...xy[i],...xy[(i+1)%xy.length],navy,4.5)
 xy.forEach(([x,y],i)=>{
  const cl=labels[i]==='Cl'
  if(t||cl)f+=rect(x-37,y-21,74,42,cl?lilac:mint,10)+text(x,y,cl?'Cl':t===1?'C':labels[i],cl?purple:teal,23)
 })
 f+=text(633,36,'按四价补氢',navy,22)
 for(const [i,l] of ['相连 1 根单键','相连 2 根单键'].entries()){
  const count=labels.filter(e=>e===(i?'CH₂':'CH₃')).length
  f+=rect(504,67+83*i,269,71,ice,11)+text(637,86+i*83,l,gray,18)+text(637,118+i*83,t===2?`${count} 个 ${i?'CH₂':'CH₃'}`:'补几个氢？',teal,20)
 }
 f+=text(638,267,t===2?mols[m]:'逐个检查碳原子',teal,23)
 return [`从键线式读出${name}的组成`,'非碳元素保留元素符号',f,
  [['碳原子数',t?m===1?2:xy.length:'待标出'],['氢原子数',t===2?total:'待补全'],['分子式',t===2?mols[m]:'待确定']],
  '这里的折点和未标元素的线端均代表碳。按碳原子形成四个共价键补氢，已标出 Cl 的线端只表示氯原子。',
  choice('m','教材示例',['丁烷','氯乙烷','环戊烷'],m)+choice('t','逐步读图',['键线式','标出碳','补全氢'],t),
  '把一条五碳直链的两端连起来形成环，分子中氢原子数会怎样改变？',
  '原来的两个末端甲基各少连一个氢，碳原子之间多形成一根单键。戊烷的分子式为 C₅H₁₂，环戊烷的分子式为 C₅H₁₀。']
})

exhibit('groups','多个官能团怎样划分','511',8,'官能团 醛基 羧基 酯基 酚羟基 碳碳双键 卤素原子',{m:0,k:3},({m,k})=>{
 const types=m?['酚羟基','酯基']:['醛基','碳碳双键','氯原子','羧基'],j=k%types.length
 const note=m?['羟基直接连在苯环上','羰基碳同时连着烷氧基']:['末端羰基碳连着氢','碳碳双键位于主链中','氯与饱和碳原子相连','羟基直接连在羰基碳上']
 const regions=[]
 const C=i=>i===j?rose:navy,region=(i,x,y,w,h)=>{
  regions.push(select('k',i,types[i],rect(x,y,w,h,'transparent')))
  return rect(x,y,w,h,i===j?'#ffebf0':ice,14,i===j?rose:edge,1.7)
 }
 let f=''
 if(!m){
  f+=region(0,15,39,153,163)+region(1,194,126,202,76)+region(2,433,38,85,68)+region(3,544,39,219,163)
  f+=text(51,164,'H',C(0),25)+line(72,164,111,164,C(0))+text(130,164,'C',C(0),25)+bond(130,141,130,94,2,C(0))+text(130,72,'O',C(0),25)
  f+=line(150,164,209,164)+text(239,164,'CH',C(1),25)+bond(270,164,318,164,2,C(1))+text(350,164,'CH',C(1),25)
  f+=line(382,164,439,164)+text(475,164,'CH',navy,25)+line(471,139,471,99,C(2))+text(471,72,'Cl',C(2),25)
  f+=line(508,164,569,164)+text(588,164,'C',C(3),25)+bond(588,140,588,94,2,C(3))+text(588,72,'O',C(3),25)+line(608,164,680,164,C(3))+text(714,164,'OH',C(3),25)
 }else{
  f+=region(0,221,7,115,58)+region(1,396,47,211,161)+phenyl(240,162,78)
  f+=line(279,94.45,279,58,C(0))+text(279,36,'OH',C(0),25)
  f+=line(318,162,428,162)+text(450,162,'C',C(1),25)+bond(450,142,450,103,2,C(1))+text(450,82,'O',C(1),25)
  f+=line(470,162,550,162,C(1))+text(571,162,'O',C(1),25)+line(591,162,660,162)+text(708,162,'CH₃',navy,25)
 }
 f+=regions.join('')+tag(390,279,511,`${types[j]}　${note[j]}`,rose,'#ffebf0',21)
 return ['按连接方式圈出官能团','点选浅色区域核对边界',f,
  [['已选官能团',types[j]],['官能团种类',types.length],['含氧官能团','2 类']],
  '按表 1-1-1 的分类判别整个官能团。羧基中的羰基和羟基合在一起构成羧基，酯基也不再重复计作酮羰基与醚键。',
  choice('m','第 8 页迁移练习',['链状分子','含苯环分子'],m)+choice('k','标出官能团',types,j,2),
  '为什么两幅结构都能看到 —OH，却只有第二幅含酚羟基？',
  '判别羟基应先看与它直接相连的碳。第一幅的 —OH 连在羰基碳上，属于羧基。第二幅的 —OH 直接与苯环相连，属于酚羟基。']
})

exhibit('diene','共轭二烯烃的两种加成结果','513',31,'共轭二烯烃 1,3-丁二烯 加成反应 溴 碳碳双键',{m:1,k:1},({m,k})=>{
 const xs=[107,292,487,672],orders=k?(m?[1,2,1]:[1,1,2]):[2,1,2],sites=m?[0,3]:[0,1]
 let f=rect(5,6,770,308,ice,16)
 for(let i=0;i<3;i++){
  const j=orders[i]
  f+=bond(xs[i]+47,135,xs[i+1]-47,135,j,j===2?teal:gray,4)
 }
 xs.forEach((x,i)=>{
  const active=sites.includes(i)
  f+=node(x,49,i+1,active?amber:gray,19,20)+text(x,135,i===0||i===3?'CH₂':'CH',navy,28)
  if(active)f+=line(x,162,x,208,amber,4,k?'':'6 6')+text(x,233,k?'Br':'?',amber,26)
 })
 f+=text(390,286,k?(m?'1,4-二溴-2-丁烯':'3,4-二溴-1-丁烯'):'按上方编号追踪同一组碳原子',teal,21)
 return ['1,3-丁二烯与一分子溴加成','碳的追踪编号保持不变',f,
  [['加成位置',m?'1，4':'1，2'],['加成后保留双键',m?'C₂ 与 C₃ 间':'C₃ 与 C₄ 间'],['产物分子式','C₄H₆Br₂']],
  '用同一套编号追踪碳的位置，产物名称按双键位次尽量小重新编号。只比较两种构造，未展开讨论立体异构。',
  choice('m','比较加成方式',['1,2-加成','1,4-加成'],m)+choice('k','观察步骤',['定位碳原子','显示产物'],k),
  '选择 1,4-加成后，中间的碳碳键为什么要变为双键？',
  '两端各新连一个溴原子，原来的两个双键都变成单键。为了满足中间两个碳原子的四价，二者之间的单键相应变为双键。']
})

exhibit('cleave','从双键两端推断氧化产物','513',38,'烯烃 氧化反应 氧化断裂 酸性高锰酸钾 羧酸 酮 结构推断',{a:1,b:2,t:1},({a,b,t})=>{
 const names=['CH₂','CHR','CR₂'],products=['CO₂ + H₂O','CH₃COOH','CH₃COCH₃'],keys=['二氧化碳和水','乙酸','丙酮']
 let f=rect(5,6,770,308,ice,16)
 for(const [i,m] of [a,b].entries()){
  const d=i?1:-1,x=390+d*77,y=103,c=i?purple:teal
  f+=text(x,y,'C',c,30,650)
  for(let j=0;j<2;j++){
   const v=j?1:-1,term=j<m?(i?'CH₃':'H₃C'):'H'
   f+=line(x+d*23,y+v*13,x+d*74,y+v*45,c,3.3)+text(x+118*d,y+v*58,term,navy,23)
  }
  f+=arrow(x,y+41,390+d*176,212,c,3.5)
  f+=tag(390+d*176,251,282,t?products[m]:'?',c,i?lilac:mint,23)+text(390+d*176,290,`原双键碳连 ${2-m} 个氢`,c,18)
 }
 f+=bond(337,103,443,103,2,navy,3.5)+line(390,63,390,151,rose,3,'7 5')
 return ['双键断裂后，各个碳走向哪里','第 38 页表格 · R 取甲基',f,
  [['左侧产物',t?keys[a]:'待推断'],['右侧产物',t?keys[b]:'待推断'],['总碳原子数',2+a+b]],
  '按教材中烯烃被酸性高锰酸钾充分氧化的模型判断。只追踪有机物骨架及含碳产物，省略氧化剂和方程式配平。',
  choice('a','左侧双键碳',names,a)+choice('b','右侧双键碳',names,b)+choice('t','查看对应关系',['先预测','核对产物'],t),
  '只得到乙酸和丙酮两种含碳产物，原双键两侧分别连着哪些基团？',
  '形成乙酸的一侧原来连一个氢和一个甲基。形成丙酮的一侧原来连两个甲基。把两个羰基碳的位置用碳碳双键连回去即可。']
})


exhibit('benzene','苯的两种画法与离域大 π 键','513',36,'苯 共振式 离域大π键 碳碳键 p轨道 σ键',{m:1,t:5},({m,t})=>{
 const ellipse=(x,y,rx,ry,fill,c,w,opacity=1)=>`<ellipse cx="${x}" cy="${y}" rx="${rx}" ry="${ry}" fill="${fill}" stroke="${c}" stroke-width="${w}" opacity="${opacity}"/>`
 let f=rect(6,6,350,308,ice,17)+text(181,35,'两种经典共振式',navy,21)+text(181,152,'↔',teal,29)
 for(const x of [92,270]){
  const p=(i,r)=>[x+r*Math.sin(i*Math.PI/3),152-r*Math.cos(i*Math.PI/3)]
  for(let i=0;i<6;i++){
   f+=line(...p(i,66),...p(i+1,66),navy,3.6)
   if(i%2===Number(x===92))f+=line(...p(i,52),...p(i+1,52),navy,3)
  }
 }
 f+=text(181,265,'共同描述一个分子',teal,20)
 f+=rect(368,6,405,308,mint,17)
 const a=.12+t*.028,px=i=>570+128*Math.cos(i*Math.PI/3),py=i=>162+113*Math.sin(i*Math.PI/3)*Math.sin(a),h=52*Math.cos(a)
 if(m===2)f+=ellipse(570,162+h,128,113*Math.sin(a),'none',blue,27,.53)
 if(m===1)for(let i=0;i<6;i++)f+=ellipse(px(i),py(i)+h*.62,18,h*.68,blue,'white',1.3,.72)
 for(let j=0;j<6;j++)f+=line(px(j),py(j),px(j+1),py(j+1),navy,4)
 for(let j=0;j<6;j++)f+=circ(px(j),py(j),11,navy,'white',1.4)
 if(m===1)for(let i=0;i<6;i++)f+=ellipse(px(i),py(i)-h*.62,18,h*.68,rose,'white',1.3,.72)
 if(m===2)f+=ellipse(570,162-h,128,113*Math.sin(a),'none',rose,27,.53)
 f+=text(570,30,['碳骨架与 σ 键','六个平行的 p 轨道','环平面上下的离域 π 电子云'][m],navy,20)+text(570,293,'六个碳碳键等长',teal,20)
 return ['六个碳原子共用一个 π 体系','紫红和蓝色区分轨道相位',f,
  [['每个碳的杂化','sp²'],['离域 π 电子','6 个'],['不同碳碳键长','1 种']],
  '六个未参与杂化的 p 轨道平行，侧向重叠形成离域体系。云图示意空间分布，省去氢原子。双向箭头表示共振关系。',
  choice('m','观察层次',['σ 骨架','p 轨道','大 π 键'],m)+dial('t','改变观察倾角',t,0,10,t===0?'近侧视':'斜视',true),
  '把两张共振式画成两个结构不断交替，能解释苯的真实结构吗？',
  '两种共振式都是表示同一分子电子分布的简化方式，分子中没有交替出现的两套键长。六个碳碳键的性质介于单键和双键之间。']
})

exhibit('addition','丙烯与氯化氢的加成取向','521',50,'加成反应 不对称烯烃 丙烯 乙烯 卤代烃 极性 部分电荷',{m:0,t:1},({m,t})=>{
 const c1=m?'H₂C':'CH',c2='CH₂',product=t===2
 let f=rect(5,6,770,308,ice,17)
 if(!m)f+=text(131,146,'H₃C',navy,27)+line(173,146,260,146,navy,4)
 f+=text(307,146,c1,teal,28)+bond(355,146,485,146,product?1:2,navy,4)+text(533,146,c2,purple,28)
 if(t===1&&!m)f+=text(307,91,'δ⁺',teal,22)+text(533,91,'δ⁻',purple,22)
 if(product)f+=line(307,179,307,229,teal,4)+line(533,179,533,229,purple,4)
 else f+=line(346,253,491,253,gray,3)
 f+=text(307,253,'Cl',teal,27)+text(533,253,'H',purple,27)
 if(t===1){
  if(!m)f+=arrow(307,209,307,176,teal,3)+arrow(533,209,533,176,purple,3)
  f+=text(259,253,'δ⁻',teal,20)+text(571,253,'δ⁺',purple,20)
 }
 f+=text(390,38,product?(m?'氯乙烷':'2-氯丙烷'):m?'两个双键碳等价':'甲基影响双键两端的电子分布',navy,21)
 return [`${m?'乙烯':'丙烯'}的两个双键碳`,'图示只追踪新键的连接位置',f,
  [['双键两端',m?'等价':'不等价'],['反应前后碳数',m?'2 → 2':'3 → 3'],['教材所示产物',product?(m?'氯乙烷':'2-氯丙烷'):'待判断']],
  '按教材的部分电荷模型分析 HCl 对丙烯的加成取向。δ⁺、δ⁻ 是相对电荷分布，图示不描述反应历程，也不表示所有加成的通则。',
  choice('m','改变双键两端的基团',['丙烯','乙烯'],m)+choice('t','逐步判断',['反应物','电荷分布','产物'],t),
  '若对乙烯交换 H 和 Cl 的连接方向，是否会得到第二种构造异构体？',
  '乙烯双键两端等价，交换连接方向仍得到氯乙烷。丙烯双键两端不等价，教材例子中 H 连到末端碳上，Cl 连到中间碳上。']
})

exhibit('alcohol','醇能否氧化成醛或酮','522',64,'醇 1-丙醇 2-丙醇 催化氧化 醛 酮 羟基 氢原子',{m:0,t:1},({m,t})=>{
 const names=['1-丙醇','2-丙醇','2-甲基-2-丙醇'],al=['CH₃CH₂','H₃C','H₃C'][m],right=m?'CH₃':'H',product=t===2&&m!==2
 let f=rect(6,6,476,308,ice,17)+rect(495,6,278,308,mint,17)
 f+=text(243,159,'C',navy,28)+text(91,159,al,navy,24)+line(157,159,219,159,navy)+line(267,159,352,159,navy)+text(395,159,right,navy,24)
 f+=bond(243,130,243,79,product?2:1,navy)+text(243,52,'O',teal,25)
 if(!product){
  const c=t>0&&m!==2?amber:navy
  f+=line(265,52,313,52,c,3)+text(340,52,'H',c,25)
  f+=line(243,188,243,231,c,3)+text(243,258,m===2?'CH₃':'H',c,25)
  if(t===1&&m!==2)f+=circ(340,52,23,'none',amber,2)+circ(243,258,23,'none',amber,2)
 }
 f+=text(635,53,'羟基所在的碳',navy,20)
 for(let i=0;i<3;i++){
  f+=node(565+70*i,134,i<2-m?'H':'C',i<2-m?amber:navy,23,23)
 }
 f+=text(635,192,'反应前的三个邻接原子',gray,18)+text(635,224,'另有一个氧原子',gray,18)
 f+=text(635,275,m===2?'不符合脱氢条件':product?(m?'得到丙酮':'得到丙醛'):'检查是否连有氢',teal,20)
 return [`${names[m]}的催化氧化`,'不改变碳骨架的脱氢模型',f,
  [['原来与该碳相连的氢',`${2-m} 个`],['能否形成羰基',m===2?'此途径不行':'可以'],['图示有机产物',m===2?'无':product?(m?'丙酮':'丙醛'):'待推断']],
  '形成羰基时，羟基和连接羟基的碳各失去一个氢。第三个例子作结构对照，只讨论本节的催化氧化方式，图中省略氧气和水。',
  choice('m','结构对照',['1-丙醇','2-丙醇','叔丁醇'],m)+choice('t','检查断键部位',['原结构','找两个氢','看结果'],t),
  '为什么 1-丙醇形成醛，2-丙醇却形成酮？',
  '1-丙醇的羟基碳原有两个氢，氧化后仍保留一个氢而成为醛基。2-丙醇的羟基碳原来只连一个氢，氧化后羰基两侧都是甲基。']
})


exhibit('starch','怎样判断淀粉的水解程度','523',80,'淀粉 水解 碘水 新制氢氧化铜 葡萄糖 还原性 砖红色沉淀',{t:1},({t})=>{
 const blueTest=t<2,redTest=t>0
 let f=rect(6,6,767,308,ice,17)+text(390,30,['尚未水解','剩余淀粉和水解产物共存','完全水解为葡萄糖'][t],navy,20)
 for(let i=0;i<10;i++){
  const x=82+68*i,connected=i<[10,6,0][t]
  if(connected&&i>0)f+=line(x-60,84,x-8,84,blue,5)
  f+=circ(x,84,19,connected?blue:teal,'white',1.5)
 }
 for(let i=0;i<2;i++){
  const x=201+378*i,c=i?(redTest?amber:gray):(blueTest?blue:gray)
  f+=arrow(390,114,x+96-i*192,156,gray,2.5)+rect(x-169,166,338,126,'white',12)
  f+=rect(x-138,190,65,76,i?'#e8eff6':blueTest?'#283784':'#d8ac68',8,edge,1)
  if(i&&redTest)f+=join(23,j=>circ(x-129+(j%7)*8,259-Math.floor(j/7)*7+Math.sin(j)*2,4.5,'#b14a2a'))
  f+=text(x+36,202,i?'还原性检验':'碘水检验',navy,20)+text(x+36,247,i?(redTest?'有砖红色沉淀':'无砖红色沉淀'):(blueTest?'显蓝色':'不显蓝色'),c,20)
 }
 return ['两份样品提供的不同证据','蓝色相连单元表示剩余淀粉',f,
  [['淀粉特征信号',blueTest?'有':'无'],['还原糖特征信号',redTest?'有':'无'],['判断', ['未见水解','部分水解','符合完全水解'][t]]],
  '酸水解后冷却分样。一份用碘水，另一份用 NaOH 调至碱性，加新制 Cu(OH)₂ 并加热。小球只示意糖单元，假设有关物质足以检出。',
  choice('t','比较水解阶段',['未水解','部分水解','完全水解'],t),
  '出现砖红色 Cu₂O 沉淀，就能说明原来的淀粉已经完全水解了吗？',
  '还不能。该信号支持存在还原性产物。若另一份样品仍能使碘溶液显蓝色，说明还含有淀粉，水解只进行了部分。']
})

exhibit('ester','乙酸乙酯水解的条件对照','524',95,'乙酸乙酯 酯的水解 酯化反应 平衡移动 酸性水解 碱性水解',{k:1,t:1},({k,t})=>{
 const row=['水','酸性','碱性'],data=[['较慢','可逆','乙酸'],['加快','可逆','乙酸'],['较快','趋于完全','乙酸钠']]
 let f=rect(6,6,768,129,mint,17)
 f+=text(390,43,`CH₃COOCH₂CH₃ + ${k===2?'NaOH':'H₂O'}`,navy,25)
 f+=text(390,94,t?(k===2?'→ CH₃COONa + CH₃CH₂OH':'⇌ CH₃COOH + CH₃CH₂OH'):'推断含氧产物',teal,25)
 for(let i=0;i<3;i++){
  const x=131+i*258,c=i===k?teal:navy
  f+=select('k',i,row[i],rect(x-123,149,246,161,i===k?mint:ice,13,i===k?teal:'none')+text(x,179,row[i],c,23)+text(x,231,`水解${data[i][0]}`,c,21)+text(x,275,t?data[i][1]:'产物待判断',c,20))
 }
 return ['同一种酯的三种水解环境','约 70 ℃ 水浴，比较快慢与程度',f,
  [['所选环境',row[k]],['含乙酰基的主要产物',t?data[k][2]:'待判断'],['另一有机产物',t?'乙醇':'待判断']],
  '水中水解缓慢，酸催化可加快反应。碱性一栏按氢氧化钠足量处理，生成羧酸盐使水解更彻底。图示只做定性比较。',
  choice('k','选择对照',['水','酸性','碱性'],k)+choice('t','反应结果',['遮住产物','显示产物'],t),
  '为什么酸性水解能写成可逆反应，而碱性水解在这里用单向箭头？',
  '酸催化也会加快逆向的酯化，平衡常数不因催化而改变。碱参与反应，水解生成的羧酸在足量碱作用下转为难以直接酯化的羧酸盐。']
})

exhibit('network','双键数目与医用胶的交联','52P',107,'医用胶 双键 加聚反应 交联聚合 高分子 网状结构 分子修饰',{m:1,t:3},({m,t})=>{
 const n=m?t:0
 let f=rect(5,7,279,306,ice,17)+text(145,35,'简化单体',navy,20)
 f+=rect(44,102,204,103,'white',16,edge)+text(145,156,'单体骨架',navy,20)
 for(let i=0;i<m+1;i++){
  const x=m?96+i*99:145
  f+=bond(x-22,85,x+22,85,2,teal,3.5)+line(x+22,85,x+22,103,teal,3)
 }
 f+=text(145,248,m?'可有两处参与加聚':'只有一处参与加聚',teal,19)+text(145,282,'每对平行线代表 C=C',gray,17)
 f+=rect(296,7,479,306,mint,17)+text(535,34,'聚合物的连接关系',navy,20)
 for(let i=0;i<3;i++)for(let j=0;j<7;j++){
  const x=336+66*j,y=91+76*i+7*Math.sin(i+j)
  if(j)f+=line(x,y,x-66,91+76*i+7*Math.sin(i+j-1),teal,5)
  f+=circ(x,y,9,teal)
 }
 for(let i=0;i<n;i++){
  const j=[1,4,5,2][i],r=i%2,x=336+j*66,y=91+76*r+7*Math.sin(j+r),Y=167+76*r+7*Math.sin(j+r+1)
  f+=line(x,y,x,Y,amber,5)+circ(x,y,11,amber)+circ(x,Y,11,amber)
 }
 f+=text(534,289,n?'橙色表示连接不同链的桥':'示意线形链',n?amber:teal,19)
 return ['分子结构改变，链之间怎样连接','依据图 2-5-3 的结构特点抽象',f,
  [['单体含 C=C',m+1+' 个'],['图示链间桥',n+' 处'],['结构特征',n>=2?'相互连接':n?'出现交联':'独立长链']],
  '左图只比较可聚合的双键数，不是结构式。含多个可反应双键的单体有机会把不同分子链连接起来，实际交联程度还取决于反应情况。',
  choice('m','单体可聚合的双键',['一个','两个'],m)+(m?dial('t','显示链间连接',t,0,4,t+' 处',true):''),
  '教材的改性结构 C 有两个碳碳双键，可以据此判定它一定更适合作医用胶吗？',
  '两个双键提供交联机会，可能改善耐水、耐热等性能。评价医用胶还要考察降解、柔韧性及安全性，不能由结构单独断定。']
})

exhibit('aldol','羟醛缩合如何增长碳链','531',116,'羟醛缩合 乙醛 α氢 增长碳链 碳骨架 脱水 醛基',{t:1},({t})=>{
 const labels=[['H₃C','CHO','CH₃','CHO'],['H₃C','CH','CH₂','CHO'],['H₃C','CH','CH','CHO']][t],xs=[112,299,481,669]
 let f=rect(6,6,768,308,ice,16)
 f+=text(390,35,['辨认两个乙醛分子','形成新的碳碳单键','脱水形成碳碳双键'][t],navy,22)
 for(let i=0;i<4;i++){
  const x=xs[i],c=i<2?teal:purple
  f+=text(x,162,labels[i],c,26)+node(x,235,i+1,c,18,20)
  if(i<3&&(i!==1||t))f+=bond(x+48,162,xs[i+1]-48,162,i===1&&t===2?2:1,i===1?amber:c,4)
 }
 if(!t)f+=text(390,162,'+',gray,25)+text(300,96,'羰基碳',teal,20)+text(481,96,'α 碳',purple,20)
 if(t===1)f+=line(299,139,299,101,amber,3)+text(299,79,'OH',amber,22)
 if(t===2)f+=text(390,90,'另生成 H₂O',amber,21)
 f+=text(390,285,t?'橙色标出新连接的两碳之间的键':'青色、紫色区分两个分子的碳',navy,19)
 return ['两个乙醛分子的碳去向','稀碱催化，编号用于追踪原子来源',f,
  [['最长连续碳链',t?'4 个碳':'2 个碳'],['醛基数',t?'1 个':'2 个'],['总分子式或组成',['2 C₂H₄O','C₄H₈O₂','C₄H₆O + H₂O'][t]]],
  '先由一个分子的 α 碳与另一个分子的羰基碳连接，生成同时含羟基和醛基的化合物。继续脱水后，碳链长度不变。',
  choice('t','碳链构建步骤',['两个乙醛','加成','脱水'],t),
  '第一次连接时有一个醛基转为含羟基的结构，另一个醛基去了哪里？',
  '第 2 个碳由羰基碳变为连接羟基的碳。第 4 个碳上的醛基保留下来，仍位于新碳链末端。']
})


exhibit('unsat','由分子式核算不饱和度','532',129,'不饱和度 烯烃 脂环 苯环 羰基 氰基 有机物分子式',{m:4,t:1},({m,t})=>{
 const rows=[
  ['C₃H₆',3,6,0,0,['一个双键或一个环']],
  ['C₂H₂',2,2,0,0,['碳碳三键','碳碳三键']],
  ['C₂H₃Cl',2,3,0,1,['碳碳双键']],
  ['C₆H₆',6,6,0,0,['苯环','苯环','苯环','苯环']],
  ['C₈H₁₁NO₂',8,11,1,0,['碳碳双键','羰基','氰基','氰基']],
  ['C₉H₈O₄',9,8,0,0,['苯环','苯环','苯环','苯环','酯羰基','羧基中的羰基']]
 ]
 const [formula,c,h,n,x,items]=rows[m],hEq=h+x-n,d=c+1-hEq/2
 let f=rect(6,6,768,128,ice,17)+text(390,36,`校正氢数　${h} + ${x} − ${n} = ${hEq}`,navy,22)
 f+=text(390,91,`不饱和度　${c} + 1 − ${hEq} ÷ 2 = ${t?d:'?'}`,teal,26)
 if(t){
  const labels=[...new Set(items)],span=732/labels.length,colors=[teal,blue,purple]
  labels.forEach((item,j)=>{
   const count=items.filter(i=>i===item).length,cx=390+span*(j-(labels.length-1)/2),color=colors[j]
   f+=rect(cx-span/2+6,152,span-12,142,ice,14)+text(cx,260,item,color,20)
   f+=join(count,a=>node(cx+(a-(count-1)/2)*51,201,1,color,19,20))
  })
 }else f+=text(390,227,'试算后列出可能的环和多重键',gray,22)
 return [`${formula} 缺少几对氢`,'每个彩色圆点表示 1 个不饱和度',f,
  [['碳原子总数',c],['校正氢数',hEq],['不饱和度',t?d:'待计算']],
  '常见中性有机分子按 H + 卤素 − N 校正氢数，氧不计。以饱和链烃为基准。下方仅举可能结构，苯环按 1 个环和 3 个双键计。',
  choice('m','选择分子式',rows.map(r=>r[0]),m,2)+choice('t','核对思路',['先计算','分配不饱和度'],t),
  'C₃H₆ 的不饱和度为 1，可以断定它一定含碳碳双键吗？',
  '丙烯和环丙烷都符合这个分子式。一个环与一个双键各贡献 1 个不饱和度，还需要其他结构证据加以区分。']
})

exhibit('identify','四瓶无色溶液的证据排除','532',130,'官能团检验 物质鉴别 乙醇 乙醛 乙酸 苯酚 显色 氧化亚铜',{m:0,t:2},({m,t})=>{
 const names=['乙醇','乙醛','乙酸','苯酚'],samples=[2,0,3,1],actual=samples[m],yes=['紫色','有气泡','砖红色'],tests=['FeCl₃ 显色','NaHCO₃ 放气','Cu₂O 沉淀']
 const signal=i=>i===actual
 const remain=[0,1,2,3].filter(i=>[3,2,1].slice(0,t).every(j=>(i===j)===signal(j)))
 let f=rect(5,6,767,308,ice,16)+text(33,34,'逐项揭示样品 '+['甲','乙','丙','丁'][m]+' 的证据',navy,20,550,'start')
 const colors=[purple,teal,amber]
 for(let j=0;j<3;j++){
  const x=142+j*248,y=117,known=j<t,positive=signal(3-j),c=!known?gray:positive?colors[j]:navy
  f+=select('t',j+1,tests[j],rect(x-112,61,224,112,known?'white':'#e4edf3',12,known?edge:'none')+text(x,90,tests[j],navy,20)+text(x,141,known?positive?yes[j]:'无该信号':'?',c,22))
 }
 f+=text(33,207,'仍符合已知证据的候选物',gray,18,550,'start')
 for(let i=0;i<4;i++){
  const x=116+i*182,active=remain.includes(i)
  f+=tag(x,260,163,names[i],active?teal:gray,active?mint:'#e2eaf0',21)
  if(!active)f+=line(x-39,260,x+39,260,gray,2)
 }
 return ['足够的证据才能排除候选物','四个编号对应不同样品',f,
  [['已揭示证据',`${t} 项`],['剩余候选',`${remain.length} 种`],['当前判断',remain.length===1?names[actual]:'证据不足']],
  '假设待测物只可能是乙醇、乙醛、乙酸或苯酚之一。各项用独立样品。第三项在碱性条件下加新制 Cu(OH)₂ 并加热，只比较特征信号。',
  choice('m','样品编号',['甲','乙','丙','丁'],m)+dial('t','逐项查看证据',t,0,3,`${t} / 3`,true),
  '三项特征信号都没有出现时，为什么可以在这四个候选中判为乙醇？',
  '这三项分别用于辨认苯酚、乙酸和乙醛。在给定范围内排除这三种后仅剩乙醇。若候选物未知，缺少这三种信号无法单独证明是乙醇。']
})

exhibit('nmr','六种有机物的等效氢与氢谱','532',136,'核磁共振氢谱 等效氢 化学位移 乙醛 乙醇 苯 乙酸乙酯 丙酮 乙酸',{m:3,k:0},({m,k})=>{
 // Each marker stands for a group of peaks. Positions read approximately from the printed axis.
 const rows=[
  ['苯','C₆H₆',[[7.3,6,'苯环上的氢']]],
  ['乙酸','CH₃COOH',[[11.4,1,'羧基氢'],[2.1,3,'甲基氢']]],
  ['乙醇','CH₃CH₂OH',[[3.7,2,'亚甲基氢'],[2.9,1,'羟基氢'],[1.2,3,'甲基氢']]],
  ['乙酸乙酯','CH₃COOCH₂CH₃',[[4.1,2,'亚甲基氢'],[2.0,3,'乙酰基甲基氢'],[1.3,3,'乙基甲基氢']]],
  ['乙醛','CH₃CHO',[[9.8,1,'醛基氢'],[2.2,3,'甲基氢']]],
  ['丙酮','CH₃COCH₃',[[2.1,6,'两个等效甲基的氢']]]
 ]
 const [name,formula,peaks]=rows[m],j=k%peaks.length,scale=m===1?14:10,at=delta=>735-686*delta/scale
 let f=rect(6,7,767,306,ice,16)+text(31,34,'氢谱信号组位置',navy,20,500,'start')+text(746,34,formula,teal,23,660,'end')
 f+=line(49,201,735,201,navy,2)
 for(let v=0;v<=scale;v++)f+=line(at(v),201,at(v),210,gray,2)+text(at(v),229,v,gray,17)
 f+=text(390,254,'化学位移 δ / ppm',gray,18)
 for(const [i,[s,n,label]] of peaks.entries()){
  const x=at(s),c=i===j?rose:teal
  f+=select('k',i,label,rect(x-21,57,42,144,'transparent',5)+line(x,198,x,108,c,i===j?5:3)+node(x,86,n,c,18,20))
 }
 f+=text(390,293,`当前信号　${peaks[j][2]}　${peaks[j][1]} 个 H`,rose,21)
 return [`${name}有几组氢谱信号`,'等高标记只示位置 · 圆内为氢数',f,
  [['信号组数',peaks.length],['选中位置约为',peaks[j][0].toFixed(1)+' ppm'],['各组氢原子数',peaks.map(p=>p[1]).join(' ∶ ')]],
  '按教材第 136 页图估读位置，忽略裂分和峰形。可交换的羟基氢位移随条件改变。圆内为按结构数出的氢数，不能从峰高直接读取。',
  choice('m','比较分子',rows.map(v=>v[0]),m,3)+choice('k','从左到右选择信号',peaks.map((p,i)=>'第 '+(i+1)+' 组'),j),
  '苯和丙酮的氢谱都只有一组主要信号，为什么仍可区分？',
  '两者各有六个等效氢，所处的化学环境却不同。教材图中苯环氢的信号约在 7.3 ppm，丙酮的甲基氢信号约在 2.1 ppm。']
})


exhibit('sidechain','聚醋酸乙烯酯的侧基转化','533',143,'聚醋酸乙烯酯 聚乙烯醇 高分子化学反应 侧基转化 聚合度 酯交换',{t:2},({t})=>{
 const n=4
 let f=rect(5,6,770,308,ice,16)+text(390,36,'跟踪主链上连续的四个结构单元',navy,20)
 f+=line(37,104,742,104,gray,3)+text(24,104,'⋯',navy,20)+text(756,104,'⋯',navy,20)
 for(let i=0;i<n;i++){
  const x=83+179*i,c=i<t?teal:purple
  f+=rect(x-32,85,64,38,ice,1)+text(x,104,'CH₂',navy,22)+rect(x+60,85,58,38,ice,1)+text(x+89,104,'CH',navy,22)
  f+=line(x+89,125,x+89,169,c,4)+tag(x+89,196,130,i<t?'OH':'OCOCH₃',c,i<t?mint:lilac,21)
 }
 f+=text(390,267,t?`图示消耗 ${t} 个 CH₃OH，生成 ${t} 个 CH₃COOCH₃`:'紫色标出原聚合物的酯基片段',teal,21)
 return ['侧基改变，主链发生了什么','按图示顺序逐一标记',f,
  [['观察的结构单元',n+' 个'],['转化得到的羟基',`${t} 个`],['聚合度','不变']],
  '聚醋酸乙烯酯在 NaOH 作用下与甲醇发生酯交换，侧基转变后可得到聚乙烯醇。图中用 —OCOCH₃ 简写 —O—C(＝O)—CH₃，逐一标记只用于计数。',
  dial('t','已转化的侧基',t,0,4,t+' / 4',true),
  '对照聚合物降解，为什么这里不能把甲醇参与的转化解释为主链被切断？',
  '主链碳原子之间的单键始终保留，侧基由酯基片段转为羟基。聚合度不变，但每个转化单元的组成和聚合物的性质都会改变。']
})

exhibit('exchange','树脂怎样交换水中的钙离子','533',146,'离子交换树脂 阳离子交换树脂 高分子 磺酸基 硬水 软化 钙离子',{n:2},({n})=>{
 let f=rect(5,6,433,308,ice,17)+rect(449,6,325,308,mint,17)+text(222,35,'树脂的固定基团',navy,21)+text(612,35,'水相中的离子',teal,21)
 f+=line(62,68,62,291,navy,7)
 for(let j=0;j<3;j++){
  const y=100+77*j
  for(const u of [-1,1]){
   f+=line(62,y+u*17,114,y+u*17,navy,3)+text(178,y+u*17,'R—SO₃⁻',navy,19)+line(235,y+u*17,284,y+(j<n?0:u*17),gray,2,'5 5')
  }
  if(j<n){
   f+=node(312,y,'Ca²⁺',blue,28,19)+node(583,y,'H⁺',amber,20,17)+node(641,y,'H⁺',amber,20,17)
  }else f+=node(304,y-17,'H⁺',amber,16,15)+node(304,y+17,'H⁺',amber,16,15)+node(612,y,'Ca²⁺',blue,28,19)
 }
 return ['一个 Ca²⁺ 能替换几个 H⁺','磺酸型阳离子交换树脂',f,
  [['已结合钙离子',n+' 个'],['向水相释放 H⁺',2*n+' 个'],['剩余水相 Ca²⁺',3-n+' 个']],
  '示例中有六个交换位点。只追踪参与交换的阳离子，水相的其他离子和水分子省略。实际交换程度取决于平衡及树脂容量。',
  dial('n','发生交换的 Ca²⁺',n,0,3,n+' 个',true),
  '为什么一个磺酸根位点不能只用一个 Ca²⁺ 替下一个 H⁺ 就完成计量？',
  '每个固定磺酸根带一个单位负电荷。一个 Ca²⁺ 带两个单位正电荷，需对应两个负电荷位点，同时替下两个 H⁺，才能保持电荷守恒。']
})

exhibit('protect','选择性转化怎样保留双键','53P',155,'官能团保护 选择性转化 醛基 羧基 碳碳双键 有机合成路线',{k:1,t:2},({k,t})=>{
 const labels=['起始结构','保护双键','氧化醛基','恢复双键']
 let f=rect(5,6,770,308,ice,16),j=k?t:Math.min(1,t)
 for(let i=0;i<(k?4:2);i++){
  const x=k?111+186*i:232+315*i
  if(i>0)f+=arrow(x-(k?103:192),66,x-82,66,gray,3)
  f+=tag(x,66,148,k?labels[i]:i?'直接强氧化':labels[0],i===j?'white':navy,i===j?teal:'white',20)
 }
 const protectedNow=k&&(t===1||t===2),lost=!k&&j===1
 f+=rect(63,126,365,95,lost?'#ffeaee':protectedNow?sand:mint,15)
 f+=text(245,173,lost?'双键也可能被氧化':protectedNow?'双键暂时转化':'CH₂＝CH',lost?rose:protectedNow?amber:teal,25)
 if(!lost)f+=line(435,173,507,173,navy,4)
 f+=tag(628,173,200,(k?t>=2:lost)?'—COOH':'—CHO',purple,lilac,24)
 f+=text(390,271,lost?'不能保证同时得到目标结构':k&&t===3?'目标官能团和原双键同时保留':j===0?'要改变醛基，还要保留碳碳双键':'暂时改变容易同时反应的部位',lost?rose:navy,20)
 return ['从不饱和醛到不饱和羧酸','只比较结构目标和选择性',f,
  [['目标变化','—CHO → —COOH'],['另一部位',lost?'有被氧化风险':protectedNow?'已保护':'C=C'],['路线判断',lost?'存在冲突':k&&t===3?'满足结构目标':'待完成']],
  '教材以卤化氢加成暂时保护双键，再用消去反应恢复。橙框表示暂时改变双键的结构，不代表具体化学式。实际路线还需评估反应选择性和副产物。',
  choice('k','比较路线',['直接强氧化','保护后转化'],k)+choice('t','查看步骤',k?labels:['起点','强氧化'],j,2),
  '为什么保护和恢复步骤表面上多走了两步，却仍有可能是值得的？',
  '目标要求只把醛基变为羧基。强氧化也可能破坏碳碳双键，保护后有机会提高选择性。最终还要综合安全、收率、成本与废物量。']
})


// Free-electron model. Random motion and a drift term are shown on different illustrative scales.
exhibit('drift','金属中的电子怎样定向移动','423',69,'金属键 自由电子 金属阳离子 定向移动 金属导电 电流',{m:1,t:5},({m,t})=>{
 const d=[0,1,-1][m],dir=['无净漂移','向右','向左'][m],opposite=['无净电流','向左','向右'][m]
 let f=rect(37,68,706,184,ice,18)
 if(d){
  f+=arrow(390+d*194,45,390-d*194,45,amber,4)+text(390,21,'约定电流方向',amber,18)
  f+=arrow(390-d*194,273,390+d*194,273,blue,4)+text(390,298,'电子平均漂移方向',blue,18)
 }else f+=text(390,32,'未加电压',gray,20)+text(390,286,'电子仍在运动，宏观上没有净电流',navy,20)
 for(let i=0;i<8;i++)for(let j=0;j<2;j++)f+=node(96+84*i,119+82*j,'+',teal,20,21)
 for(let i=0;i<3;i++)for(let j=0;j<9;j++){
  const base=65+74*j+4*Math.cos(i*9+j),phase=j*21.46+i*7.4
  const X=s=>55+((base-55+6*s*d+16*Math.sin(s*.68+phase)+1340)%670),Y=s=>83+77*i+8*Math.cos(s*.91+phase)
  if(t&&Math.abs(X(t)-X(t-1))<100)f+=line(X(t-1),Y(t-1),X(t),Y(t),'#93b5e0',3)
  f+=node(X(t),Y(t),'−',blue,8,13)
 }
 if(d)f+=node(24,160,d===1?'−':'+',navy,18,19)+node(756,160,d===1?'+':'−',navy,18,19)
 return ['电子有序漂移时，哪些粒子留在原位','绿球为金属阳离子，蓝点为电子',f,
  [['左端电势',d===0?'两端相同':d>0?'较低':'较高'],['电子平均漂移',dir],['约定电流',opposite]],
  '显示金属内部的一个区域，移出边界的电子由另一侧补入。省去晶格振动，放大定向漂移，点数和运动轨迹仅作示意。',
  choice('m','电势差',['不加电压','右端接正极','左端接正极'],m)+dial('t','观察电子运动',t,0,32,t+' / 32',true),
  '没有电势差时，电子还在运动，为什么测不到持续电流？',
  '无外加电场时各方向的运动在宏观上相互抵消。施加电压后，电子在无规则运动之外还有平均漂移，方向与约定电流相反。']
})

exhibit('heme','血红蛋白载氧前后的配位','423',67,'配位键 配体 血红蛋白 亚铁离子 卟啉环 氧分子 咪唑环',{t:3},({t})=>{
 const q=t/8,y=206-51*q,ox=334-111*q,oy=83-13*(1-q),bound=t===8
 const anchors=[[91,196],[355,112],[130,99],[316,211]]
 let f=rect(6,6,437,308,ice,16)
 f+=path('M91 196 L130 99 L355 112 L316 211 Z',teal,6,mint)
 for(const [X,Y] of anchors)f+=line(223,y,X,Y,gray,2.8)
 for(const [X,Y] of anchors)f+=node(X,Y,'N',teal,16,18)
 f+=line(223,y,153,270,navy,4)+node(153,270,'N',purple,18,19)+text(243,274,'咪唑环氮',purple,19)
 f+=line(ox,oy,ox+35,oy-31,rose,4)
 if(bound)f+=line(223,y,ox,oy,navy,4)
 f+=node(ox,oy,'O',rose,16,16)+node(ox+35,oy-31,'O',rose,16,16)+node(223,y,'Fe²⁺',amber,26,18)
 f+=text(612,26,'由侧面看铁的位置',navy,21)+line(476,155,748,155,teal,6)
 f+=node(615,y,'Fe²⁺',amber,26,18)+text(615,269,bound?'铁进入环平面':t===0?'约在平面下方 0.08 nm':'位置变化示意',navy,19)
 if(bound)f+=line(615,82,615,131,navy,3)+node(615,82,'O',rose,16,16)+line(632,82,650,69,rose,3)+node(666,63,'O',rose,16,16)
 return ['载氧对铁配位环境的影响','简化模型 · 绿色为卟啉环平面',f,
  [['来自卟啉环的氮','4 个'],['来自咪唑环的氮','1 个'],['图示配位数',bound?'6':t===0?'5':'5 → 6']],
  '对照图 2-3-9 的两个端点，采用教材中的 Fe²⁺ 表示。中间位置只为展示两幅图的对应关系，不代表实测轨迹或反应历程。',
  dial('t','比较载氧前后',t,0,8,bound?'载氧后':t?'过渡示意':'载氧前',true),
  '氧分子由两个原子组成，为什么这里配位数只增加 1？',
  '配位数按与中心直接连接的配位原子数计算。图中氧分子只有一端直接与铁连接，原来的五个氮原子仍与铁配位。']
})

exhibit('chelate','配体数与配位数能否画等号','42P',83,'邻二氮菲 多齿配体 配位数 螯合物 EDTA 配位原子 亚铁离子',{m:1,t:3},({m,t})=>{
 const name=['H₂O','邻二氮菲','EDTA⁴⁻'][m],d=[1,2,6][m],n=6/d,colors=[teal,purple,amber,blue,rose,'#527b43']
 const donors=[['O','O','O','O','O','O'],['N','N','N','N','N','N'],['N','O','O','N','O','O']][m]
 const xy=(i,r=101)=>[215+1.27*r*Math.cos((.5+i)*Math.PI/3),159+r*Math.sin((.5+i)*Math.PI/3)]
 let f=rect(6,6,418,308,ice,16)
 for(let i=0;i<6;i++){
  const a=Math.floor(i/d),c=colors[a]
  f+=line(215,159,...xy(i),i<t?c:edge,i<t?4:2,i<t?'':'5 5')
  if(d>1&&(i+1)%d>0)f+=path('M'+xy(i).join(' ')+' Q'+xy(i+.5,165).join(' ')+' '+xy(i+1).join(' '),c,8)
 }
 for(let i=0;i<6;i++)f+=node(...xy(i),donors[i],colors[Math.floor(i/d)],21,21)
 f+=node(215,159,'M',navy,29,26)
 f+=text(604,32,'六配位的三种情形',navy,21)
 for(let i=0;i<3;i++){
  const y=92+78*i,nn=[6,3,1][i],dd=6/nn
  f+=select('m',i,['水','邻二氮菲','EDTA'][i],rect(441,y-32,332,64,i===m?mint:ice,13,i===m?teal:'none')+text(512,y,['水','邻二氮菲','EDTA⁴⁻'][i],navy,20)+text(677,y,`${nn} × ${dd} = 6`,teal,21))
 }
 return [`${name} 作为配体时怎样数`,'相同颜色代表同一个配体',f,
  [['配体数',n+' 个'],['每个配体提供',d+' 个配位原子'],['已标出的配位键',`${t} / 6`]],
  'M 代表中心离子。图中沿外围的色带只表示配位原子属于同一配体，连线不表示配体内部的实际化学键，也不表示空间构型。',
  choice('m','配体类型',['水','邻二氮菲','EDTA⁴⁻'],m)+dial('t','逐个数配位原子',t,0,6,t+' 个',true),
  '亚铁离子与三个邻二氮菲形成配离子时，为什么铁的配位数为 6？',
  '每个邻二氮菲分子有两个参与配位的氮原子。三个配体共提供六个配位原子。EDTA⁴⁻ 在图示配合物中可由两个氮和四个氧配位。']
})


exhibit('iso','同为 AX₃，形状为什么可能不同','422',54,'等电子原理 价电子总数 价电子对互斥理论 硫酸根 磷酸根 亚硫酸根 氯酸根',{m:1,k:1},({m,k})=>{
 const rows=[
  [['SO₄²⁻','S',6,2],['PO₄³⁻','P',5,3],['ClO₄⁻','Cl',7,1]],
  [['SO₃²⁻','S',6,2],['ClO₃⁻','Cl',7,1]],
  [['CO₃²⁻','C',4,2],['NO₃⁻','N',5,1]]
 ][m],n=m?3:4,j=k%rows.length,[formula,A,a,q]=rows[j],tot=a+6*n+q
 const pts=[[[90,159],[288,159],[189,60],[189,258]],[[65,195],[311,195],[188,266]],[[78,223],[300,223],[189,60]]][m]
 let f=rect(6,6,367,308,ice,17)
 for(let i=0;i<n;i++){
  const [x,y]=pts[i]
  if(m===0&&i<2)f+=path(`M189 159 L${x} ${y-14} L${x} ${y+14} Z`,gray,1,gray)
  else if(m===0)f+=join(7,h=>line(189-h-3,159+Math.sign(y-159)*(30+h*8),189+h+3,159+Math.sign(y-159)*(30+h*8),gray,3))
  else if(i===2&&m===1)f+=path(`M189 159 L${x-14} ${y} L${x+14} ${y} Z`,gray,1,gray)
  else f+=line(189,159,x,y,gray,4,m===0&&i===3?'4 8':'')
  f+=node(x,y,'O',teal,22,21)
 }
 f+=node(189,159,A,navy,29,24)
 if(m===1)f+=circ(181,97,5.5,purple)+circ(197,97,5.5,purple)+text(189,57,'一对孤电子对',purple,18)
 f+=text(580,37,'各离子的价电子总数',navy,21)
 rows.forEach(([name,_,v,c],i)=>{
  const y=98+i*69
  f+=select('k',i,name,rect(389,y-29,379,58,i===j?mint:ice,12,i===j?teal:'none')+text(455,y,name,navy,22)+text(633,y,`${v} + ${n} × 6 + ${c} = ${tot}`,teal,20))
 })
 f+=text(578,291,'中心原子 + 氧原子 + 负电荷',gray,18)
 return [`${formula} 的空间结构`,'只标出中心原子附近的空间取向',f,
  [['通式','AX'+sub(n)],['价电子总数',tot],['空间结构',['正四面体形','三角锥形','平面三角形'][m]]],
  '先核对通式，再核对价电子总数。第三组为迁移举例。图中连线只示意原子位置，省略外围氧的孤电子对和具体键级。',
  choice('m','对照组',['AX₄ · 32','AX₃ · 26','AX₃ · 24'],m)+choice('k','中心原子不同的粒子',rows.map(r=>r[0]),j),
  'SO₃²⁻ 与 CO₃²⁻ 都是 AX₃ 型，为什么不能据此判定二者结构相同？',
  '两者的价电子总数分别是 26、24。亚硫酸根的中心硫原子有一对孤电子对，呈三角锥形。碳酸根呈平面三角形。']
})

exhibit('uv','紫外光子和键能可以直接比较吗','421',45,'紫外光 光子 键能 波长 光谱 防晒霜',{t:300,m:0},({t,m})=>{
 const E=119626.5656/t,bonds=['C—C','C＝C','H—Cl','H—F'],energy=[347,614,431,565]
 let f=rect(6,6,768,308,ice,17)
 f+=text(36,28,'按每摩尔粒子比较能量 / (kJ·mol⁻¹)',navy,20,550,'start')
 const labels=['光子',...bonds]
 for(let i=0;i<5;i++){
  const y=76+i*48,v=i?energy[i-1]:E,c=i===0?purple:i-1===m?teal:gray
  const shape=text(83,y,labels[i],c,20)+rect(146,y-11,522,22,edge,6)+rect(146,y-11,v*.82,22,c,6)+text(716,y,Math.round(v),c,21)
  f+=i?select('m',i-1,labels[i],rect(25,y-22,733,44,'transparent')+shape):shape
 }
 f+=line(146+E*.82,58,146+E*.82,292,purple,2,'5 5')
 return [`${t} nm 光子的能量尺度`,'每摩尔光子能量 E = Nₐhc/λ',f,
  [['每摩尔光子',Math.round(E)+' kJ'],[bonds[m]+' 键能',energy[m]+' kJ/mol'],['光子能量与键能之比',(E/energy[m]).toFixed(2)]],
  '把一个光子的能量乘以阿伏加德罗常数，再与教材表 2-1-2 的键能比较。这里只比较能量尺度，不表示入射光子都会被吸收或造成断键。',
  dial('t','光的波长',t,200,400,t+' nm')+choice('m','比较共价键',bonds,m,2),
  '把波长从 300 nm 调到 400 nm，每摩尔光子的能量如何变化？能据此直接预言断键吗？',
  '光子能量与波长成反比，每摩尔能量从约 399 kJ 降到约 299 kJ。分子是否吸收及能量如何转移也会影响结果。']
})

exhibit('bilayer','磷脂怎样形成双层结构','422',59,'亲水性 疏水性 磷脂双层 细胞膜 非共价作用 分子极性',{t:8,m:0},({t,m})=>{
 const q=t/10
 let f=rect(6,6,768,308,'#e8f5fc',17)
 if(t>=6)f+=rect(31,121,718,76,sand,16)
 for(let i=0;i<14;i++)for(let j=0;j<2;j++){
  const x=56+51*i+6*(1-q)*Math.sin(i*1.3),y=158+(j?1:-1)*(59+17*(1-q)*Math.cos(i*1.2)),a=(j?180:0)+(1-q)*(65*Math.sin(i*4+j)+10)
  const head=teal,tail=m?edge:amber
  f+=`<g transform="translate(${x} ${y}) rotate(${a})">`+path('M-7 7 L-7 47',tail,6)+path('M7 7 L7 27 L15 34 L15 47',tail,6)+circ(0,0,16,head,'white',1.5)+'</g>'
 }
 f+=text(390,32,'上方水相',blue,19)+text(390,290,'下方水相',blue,19)
 if(t>=8)f+=tag(391,159,183,m?'疏水尾藏在内侧':'疏水区',amber,'#fff9ee',19)
 return ['两端性质不同的磷脂怎样排列','图 2-2-21 的局部示意',f,
  [['青绿色圆头','亲水端'],['两条长尾','疏水端'],['膜的中部','疏水区']],
  '每个符号代表一个磷脂分子。滑块只把各自方向调整到双层排列，不描述组装的真实过程。模型省略膜蛋白和胆固醇等组分。',
  dial('t','整理双层取向',t,0,10,t===10?'排齐':'调整中',true)+choice('m','观察重点',['完整分子','突出亲水端'],m),
  '膜的两面都接触水，为什么两个叶层中的磷脂朝向相反？',
  '两侧的亲水端分别与各自一侧的水相接触。疏水尾彼此靠拢形成双层内部，带电离子通常难以直接穿过该疏水区。']
})


exhibit('surfactant','油污怎样从织物进入水中','513',35,'表面活性剂 亲油基 亲水基 疏水基 十二烷基苯磺酸钠 洗涤剂 油脂 乳化',{t:14,k:0},({t,k})=>{
 const label=['油污附着','界面吸附','油滴脱离','分散在水中'][t<1?0:t<9?1:t<17?2:3]
 let f=rect(3,6,472,305,'#e7f5fb',14)
 const drop=(x,y,r,n,spread=1,start=0,arc=2*Math.PI)=>{
  let s=circ(x,y,r,'#ffdfa6',amber,1.7)
  for(let j=0;j<n;j++){
   const a=start+arc*(j+.5)/n,A=(r+9)*Math.cos(a),B=(r+9)*Math.sin(a)
   const bump=1+spread*0.35
   s+=`<g transform="translate(${x+A*bump} ${y+B*bump}) rotate(${a*180/Math.PI})">`+path('M-4 0 L-11 -2 L-17 2 L-24 -2 L-31 2 L-36 0',k===1?gray:amber,k===2?6:4.5)+circ(0,0,k===1?11:8,k===2?gray:teal,'white',1.5)+'</g>'
  }
  return s
 }
 if(t<=8){
  const n=t*2
  f+=drop(235,205,78,n,0,Math.PI*.79,Math.PI*1.42)
 }else if(t<=16){
  const s=(t-8)/8
  f+=drop(235,205-57*s,78,16+Math.round(4*s),0,Math.PI*(.79+.21*s),Math.PI*(1.42+.58*s))
 }else{
  const s=.78+.22*(t-16)/8
  f+=drop(236-129*s,144+42*s,44,11,0)+drop(236,144-50*s,44,11,0)+drop(236+129*s,144+35*s,44,11,0)
 }
 f+=rect(3,278,472,34,'#c7d7e4',10)+join(23,i=>line(10+i*20,282,23+i*20,308,'#9eb3c3',5))+tag(240,295,120,'织物表面',navy,ice,19)
 f+=text(31,32,'水',blue,22)+text(621,50,'界面上的离子',navy,23,680)
 f+=rect(508,87,134,106,sand,10)+rect(643,87,126,106,'#e7f5fb',10)+text(570,113,'油相',amber,20)+text(708,113,'水相',blue,20)
 f+=text(540,155,'C₁₂H₂₅',k===1?gray:amber,20,670)+line(572,155,587,155,k===1?gray:amber,3)+phenyl(608,155,21,k===1?gray:amber)+line(629,155,647,155)+tag(690,155,92,'SO₃⁻','white',k===2?gray:teal,21)
 f+=text(574,227,'亲油基',k===1?gray:amber,22,650)+text(700,227,'亲水基',k===2?gray:teal,22,650)
 return [label,'十二烷基苯磺酸根离子示意',f,[['亲水基','—SO₃⁻'],['亲油基','长链烷基苯基'],['油污的变化','物理分散']],'图中省略 Na⁺ 和水分子。用分段示意图表示摩擦、振动时的去污过程，符号个数和尺寸不代表实际数量与比例。',dial('t','播放去污过程',t,0,24,label,true)+choice('k','追踪两端',['两端','亲水基','亲油基'],k),'分散后，哪些基团直接面向水？油脂分子中的酯基断裂了吗？','亲水基朝向水，亲油基伸入油相。油滴被包围后可以分散进入水中。这里的去污原理无需油脂水解。']
})

exhibit('series','相差一个 CH₂ 就是同系物吗','511',8,'同系列 同系物 通式 烷烃 烯烃 炔烃 环丙烷 分子式',{m:1,n:4},({m,n})=>{
 const names=['烷烃','单烯烃','单炔烃','环与烯'],u=m===3?1:m
 const draw=(y,x,ring)=>{
  const num=2*x+2-2*u,h=(s)=>s>1?'H'+sub(s):s===1?'H':''
  let f=rect(10,y-65,760,130,ice,16)+text(98,y,`C${sub(x)}H${sub(num)}`,navy,29,670)
  const points=Array.from({length:x},(_,i)=>ring?[473+50*Math.sin(i*Math.PI*2/x),y-48*Math.cos(i*Math.PI*2/x)]:[473+(i-(x-1)/2)*90,y])
  for(let i=0;i<x-(ring?0:1);i++)f+=bond(...points[i],...points[(i+1)%x],i||ring?1:u+1,i||ring?navy:teal)
  for(let i=0;i<x;i++){
   let [a,b]=points[i],s=ring?'CH₂':i?'C'+h((i===x-1?3:2)-(i<2?u:0)):h(3-u)+'C'
   f+=rect(a-29,b-16,58,32,i<2&&!ring?mint:ice,6)+text(a,b,s,i<2&&!ring?teal:navy,22,640)
  }
  return f
 }
 const k=m===3?3:n,f=draw(76,2,false)+draw(244,k,m===3)+tag(389,160,327,['烷烃　CₙH₂ₙ₊₂','链状单烯烃　CₙH₂ₙ','链状单炔烃　CₙH₂ₙ₋₂','对照　乙烯与环丙烷'][m],teal,'white',20)
 return ['先比组成差，再比结构','以两个碳的分子作参照',f,[['组成差',`${k-2} 个 CH₂`],['结构特征',m===3?'环与双键不同':'相似'],['是否互为同系物',m===3?'否':'是']],'前三组只取无支链的链烃，多重键都在链端。环丙烷和乙烯虽然相差 CH₂，但分别含三元环和双键。',choice('m','比较对象',names,m,2)+(m===3?'':dial('n','第二个分子的碳数',n,3,7,n,true)),'为什么同样符合 CₙH₂ₙ 的两个分子可能不属于同系列？','同系列还要求结构相似。在本例中，组成相差若干个 CH₂ 的链状单烯烃互为同系物。含一个环的环烷烃也符合相同通式。']
})

exhibit('xylene','第二个取代基在哪里','513',32,'二甲苯 苯的同系物 邻位 间位 对位 同分异构体 甲基 苯酚',{k:1,m:0},({k,m})=>{
 const j=k+1,d=Math.min(j,6-j),color=[navy,teal,amber,purple][d]
 const pose=(i,r,c=211,v=161)=>[c+r*Math.sin(i*Math.PI/3),v-r*Math.cos(i*Math.PI/3)]
 const labels=['邻','间','对'],a=m?'羟基':'甲基',b=m?'甲基苯酚':'二甲苯'
 let f=rect(3,5,410,310,ice,17)+line(211,15,211,305,edge,3,'7 6')+
 path('M'+Array.from({length:6},(_,i)=>pose(i,80).join(' ')).join('L')+'Z',navy,3.5)+circ(211,161,45,'none',navy,2.8)
 for(let i=0;i<6;i++){
  let [x,y]=pose(i,80),c=i===0?teal:i===j?color:gray
  if(i===0||i===j){
   const [X,Y]=pose(i,135)
   f+=line(x,y,X,Y,c,4)+tag(X,Y,76,i===0&&m?'OH':'CH₃','white',c,21)
  }
  const dot=circ(x,y,27,'transparent')+circ(x,y,18,i===0||i===j?c:'white',c,2.5)+text(x,y,i+1,i===0||i===j?'white':gray,19,650)
  f+=i===0?dot:select('k',i-1,`在 ${i+1} 号位置放置甲基`,dot)
 }
 f+=text(588,33,'按两个位置的最短间隔归类',navy,21,650)
 for(let z=1;z<4;z++){
  const y=32+z*63,c=d===z?color:gray
  f+=select('k',z-1,labels[z-1]+'位',rect(443,y-26,314,52,d===z?ice:'white',10,d===z?color:edge)+text(497,y,labels[z-1]+'位',c,22,700)+text(646,y,`1 → ${['2 或 6','3 或 5','4'][z-1]}`,c,22))
 }
 f+=text(595,286,m?`${d+1}-甲基苯酚`:`1,${d+1}-二甲苯`,color,26,650)
 return [labels[d-1]+b,'点击环上 2 至 6 号碳切换位置',f,[['1 号位置',a],['最短间隔',`${d} 条边`],['相对位置种数','3 种']],'图中固定编号便于追踪。命名时可反向编号，使取代基位次尽可能小。酚的示例见本册第 65 页。',choice('m','1 号碳上连接',['甲基','羟基'],m)+choice('k','另一取代位置上的甲基',['2','3','4','5','6'],k),'把 3 号位的甲基移到 5 号位，会得到新的构造异构体吗？','不会。以穿过 1、4 号碳的直线为对称轴，3 与 5、2 与 6 分别等效。因此固定第一处后只得到三种不同的相对位置。']
})

exhibit('boiling','相对分子质量相近，沸点差多少','522',61,'氢键 甲醇 乙醇 分子间作用力 沸点 烷烃 烯烃',{m:0,k:1},({m,k})=>{
 const data=[ [['甲醇','CH₃OH',32,65],['乙烷','CH₃CH₃',30,-89],['乙烯','CH₂＝CH₂',28,-102]],
 [['乙醇','CH₃CH₂OH',46,78],['丙烷','CH₃CH₂CH₃',44,-42],['丙烯','CH₃CH＝CH₂',42,-48]] ][m]
 const [al,co]=[data[0],data[k+1]],X=v=>530+v*2.1
 let f=text(107,24,'结构简式',gray,20)+text(242,24,'Mᵣ',gray,22)+text(537,24,'沸点 / ℃',gray,21)
 for(let v=-100;v<=100;v+=50)f+=line(X(v),50,X(v),263,v===0?gray:edge,v===0?2.8:1.7,'6 5')+text(X(v),285,v,gray,19)
 for(let i=0;i<3;i++){
  const y=86+69*i,[name,formula,mass,temp]=data[i],c=i===k+1?amber:i===0?teal:gray
  f+=select('k',i===0?k:i-1,'比较'+name,
   rect(5,y-27,763,54,'transparent')+rect(5,y-27,265,54,i===k+1?sand:i===0?mint:ice,10)+text(107,y,formula,c,21,650)+text(242,y,mass,c,21,650)+rect(Math.min(X(0),X(temp)),y-16,Math.abs(2.1*temp),32,c,6)+text(X(temp)+(temp>0?28:-29),y,temp,c,21,700))
 }
 return [`${al[0]}比${co[0]}的沸点高 ${al[3]-co[3]} ℃`,'教材表 2-2-1',f,[['相对分子质量之差',al[2]-co[2]],['醇的沸点',al[3]+' ℃'],[co[0]+'的沸点',co[3]+' ℃']],'每组比较一种醇和两种烃。柱长从 0 ℃ 起算，向左为负温度。只根据相对分子质量无法解释同组的巨大温差。',choice('m','试选一组分子',['甲醇组','乙醇组'],m)+choice('k','和哪类烃比较',['烷烃','烯烃'],k),'醇分子中什么结构使分子间的吸引增强？沸腾需要破坏 O—H 共价键吗？','醇分子的羟基可与另一分子中的氧形成 O—H···O 氢键，烃缺少这种相互作用。汽化需要克服分子间作用力，分子内共价键通常保留。']
})

exhibit('aspirin','阿司匹林水解前后的证据','532',131,'阿司匹林 官能团 酯基 羧基 酚羟基 水解 水杨酸 显色反应',{m:0,k:1,show:0},({m,k,show})=>{
 const signal=!k||m,focus=k?teal:amber,who=m?'水杨酸':'阿司匹林'
 let f=rect(5,5,441,310,ice,12)+text(219,33,show?who:m?'水解后所得芳香酸':'未水解的纯样品',navy,22,650)
 if(show){
  f+=phenyl(135,194,74)+line(209,194,267,194,amber,4)+text(323,194,'COOH',amber,28,680)
  f+=line(172,130,197,87,teal,4)+text(208,82,m?'OH':'OC(＝O)CH₃',teal,26,670,'start')
  f+=text(219,288,m?'另有乙酸生成':'相邻的羧基和酯基',gray,20)
 }else{
  f+=text(220,92,m?'C₇H₆O₃':'C₉H₈O₄',navy,34,680)+phenyl(115,205,63,gray)
  f+=text(294,184,'还含什么基团？',gray,21,650)+text(294,229,'位置是否确定？',gray,21,650)
 }
 f+=text(609,32,k?'酚羟基显色信号':'羧酸与 HCO₃⁻ 的反应',focus,22,650)
 const fill=k&&signal?'#8864b8':k?'#f7e6ab':'#ddf0fa'
 f+=path('M558 72 V191 A50 50 0 0 0 658 191 V72',gray,4)+path('M562 133 V191 A46 46 0 0 0 654 191 V133 Z',fill,1,fill)
 if(!k)f+=join(9,i=>circ(582+((i*19)%56),93+13*i,4+i%4,'none',blue,2))
 f+=text(611,279,!k?'有 CO₂ 放出':m?'显紫色':'无特征紫色',signal?k?purple:blue:gray,23,680)
 return ['用两组独立证据识别官能团','理想纯样品的定性推理',f,[['样品',m?'水解产物之一':'水解前'],['所检验的结构',k?'酚羟基':'羧基'],['预期信号',signal?'阳性':'阴性']],'分别比较未水解的阿司匹林和分离出的水杨酸。条件取适于各项检验的范围，颜色仅作示意。两项证据不能单独确定取代位置。',choice('m','待比较物',['水解前','水解后'],m)+choice('k','检验证据',['碳酸氢钠','氯化铁'],k)+choice('show','对照结构',['先推断','看答案'],show),'水解前后都能与碳酸氢钠反应，为什么只有水解后的芳香酸显紫色？','两者都有羧基。阿司匹林的酚羟基已酯化，酯基水解后得到水杨酸和乙酸，水杨酸中出现可与 Fe³⁺ 配位显色的酚羟基。']
})


exhibit('radical','自由基怎样传递与终止','513',27,'甲烷 氯代 自由基 取代反应 链引发 链传递 链终止 未成对电子',{t:2,k:0},({t,k})=>{
 const rows=[['Cl₂','','Cl·','Cl·'],['Cl·','CH₄','·CH₃','HCl'],['·CH₃','Cl₂','CH₃Cl','Cl·'],[['Cl·','Cl·','Cl₂',''],['·CH₃','Cl·','CH₃Cl',''],['·CH₃','·CH₃','CH₃—CH₃','']][k]]
 const names=['链引发','传递之一','传递之二','链终止'],step=rows[t]
 const n=(a,b)=>a.includes('·')+b.includes('·')
 let f=''
 for(let i=0;i<4;i++){
  const x=105+i*190,c=i===t?teal:gray
  if(i<3)f+=arrow(x+72,42,x+111,42,edge,3)
  f+=select('t',i,names[i],rect(x-73,14,146,56,i===t?mint:ice,11,c,1.4)+text(x,42,names[i],c,21,650))
 }
 f+=rect(8,103,764,121,ice,12)+arrow(345,162,429,162,gray,4)+(t===0?text(387,135,'光照',amber,22,660):'')
 for(let i=0;i<2;i++){
  const [a,b]=step.slice(i*2,i*2+2),x=i?606:173
  if(b)f+=text(x,162,'+',gray,30)
  for(let j=0;j<(b?2:1);j++){
   const s=j?b:a,q=b?x+(j?87:-87):x,on=s.includes('·')
   f+=rect(q-(b?67:108),127,b?134:216,70,on?sand:'white',14,on?amber:edge)+text(q,162,s,on?amber:navy,31,700)
  }
 }
 f+=text(390,272,['一个分子的键均裂，出现两个自由基','氯自由基夺氢，甲基自由基生成','氯自由基再生，可以继续夺氢','两个未成对电子配对成键，自由基数减少'][t],t===3?navy:teal,23,640)
 return [names[t],'· 表示未成对电子',f,[['反应前的自由基数',n(step[0],step[1])],['反应后的自由基数',n(step[2],step[3])],['此步净变化',['+2','0','0','−2'][t]]],'每一步独立计数。传递的两步能多次交替发生，链终止可以在不同阶段出现。图中省略后续多次氯代。',dial('t','切换反应步骤',t,0,3,names[t],true)+choice('k','预选终止方式，在末步查看',['氯与氯','甲基与氯','两个甲基'],k),'同样能得到 CH₃Cl，为什么图中有一步属于传递，另一步属于终止？','甲基自由基和氯分子反应会再生氯自由基，传递仍能继续。甲基和氯两个自由基直接结合时，消耗两个自由基，没有新的自由基生成。']
})

exhibit('benzylic','苯环侧链能否氧化成羧基','513',34,'甲苯 乙苯 苯的同系物 酸性高锰酸钾 侧链 氧化反应 苯甲酸',{m:2,t:1},({m,t})=>{
 const names=['苯','甲苯','乙苯','叔丁基苯'],num=[0,3,2,0][m],yes=!!num
 let f=rect(4,7,423,306,ice,14)+phenyl(120,162,73)
 if(m!==0){
  f+=line(193,162,272,162,gray,4)+node(281,162,'C',t?teal:navy,24,23)
  const groups=[[],['H','H','H'],['H','H','CH₃'],['CH₃','CH₃','CH₃']][m]
  for(let i=0;i<3;i++){
   const a=[-Math.PI/2,Math.PI/2,0][i],c=groups[i]==='H'&&t?amber:gray,x=281+91*Math.cos(a),y=162+91*Math.sin(a)
   f+=line(281+24*Math.cos(a),162+24*Math.sin(a),x,y,c,3.7)+tag(x,y,groups[i]==='H'?45:72,groups[i],c,c===amber?sand:'white',22)
  }
 }else f+=line(193,162,262,162)+text(282,162,'H',gray,26)
 if(t===2&&yes){
  f+=arrow(443,162,510,162,teal,4)+phenyl(592,162,59)+line(651,162,691,162,teal)+text(730,162,'COOH',teal,23,670)
  f+=text(635,264,'主要芳香产物',teal,21)
 }else{
  const s=t===0?'先找到与苯环直接相连的碳':m===0?'没有烷基侧链':`该碳上有 ${num} 个氢`
  f+=text(602,104,s,navy,21,650)
  f+=tag(602,191,295,t===2?'不发生这类侧链氧化':!t?'再数它上面的氢':'能生成苯甲酸吗？',t===2?amber:teal,t===2?sand:mint,20)
 }
 return [names[m]+'的结构判断','酸性高锰酸钾氧化的定性比较',f,[['烷基侧链',m?'有':'无'],['相连碳上的氢',!t?'待判断':m?num+' 个':'无此碳'],['按此规律推断',t<2?'待判断':yes?'可氧化':'不适用']],'对照甲苯和乙苯时，只追踪留在芳香产物中的碳，省去其他产物。叔丁基苯用于检验教材所述条件的适用范围。',choice('m','选择分子',names,m,2)+choice('t','分析步骤',['看结构','数氢','核对'],t),'乙苯比甲苯多一个碳，为什么图中两者的芳香产物相同？','两者紧邻苯环的侧链碳上都有氢，氧化后这个碳成为羧基碳。乙苯更远处的碳不留在芳香产物中。叔丁基苯虽有侧链，相应位置却没有氢。']
})

exhibit('bromine','一个三键能加成几份溴','513',30,'乙炔 乙烯 溴 加成反应 碳碳三键 碳碳双键 卤代烃 饱和程度',{m:1,t:1},({m,t})=>{
 const limit=m+1,num=Math.min(t,limit),remain=t-num,order=1+limit-num
 const name=[['乙烯','1,2-二溴乙烷'],['乙炔','1,2-二溴乙烯','1,1,2,2-四溴乙烷']][m][num]
 let f=rect(4,6,491,308,ice,14)+bond(160,156,339,156,order,teal,4)
 for(let j=0;j<2;j++){
  const x=160+j*179,groups=m?['H']:['H','H']
  for(let i=0;i<num;i++)groups.push('Br')
  const dirs=[[0],[-1.02,1.02],[0,-1.56,1.56]][groups.length-1]
  for(let i=0;i<groups.length;i++){
   const a=dirs[i],X=x+(j?1:-1)*100*Math.cos(a),Y=156+100*Math.sin(a)*(j?1:-1)
   f+=line(x,156,X,Y,gray)+node(X,Y,groups[i],groups[i]==='Br'?amber:gray,23,21)
  }
  f+=node(x,156,'C',teal,26)
 }
 f+=text(632,43,'Br₂ 的去向',navy,22,650)
 for(let i=0;i<2;i++){
  const y=111+i*86,c=i>=t?gray:i<num?teal:amber
  f+=rect(510,y-35,254,69,i>=t?ice:i<num?mint:sand,12)+text(686,y,['未加入','已加成','剩余'][i>=t?0:i<num?1:2],c,21,650)
  if(i<t&&i>=num)f+=line(548,y,605,y,c,4)
  for(let j=0;j<2;j++)f+=circ(548+j*57,y,21,i<t?c:'white',c,1.8)+text(548+j*57,y,'Br',i<t?'white':c,19,650)
 }
 f+=text(636,273,['单','双','三'][order-1]+'键',teal,22,680)
 return [name,'只示意连接关系，省略空间构型',f,[['对应的烃量','1 mol'],['参加加成的 Br₂',num+' mol'],['剩余 Br₂',remain+' mol']],'按教材的逐步加成模型核算，假定每一步按给定量完全反应。实际产物可能是混合物，图中不区分立体异构体。',choice('m','原来的烃',['乙烯','乙炔'],m)+dial('t','可供加成的溴',t,0,2,t+' mol',true),'取等物质的量的乙烯和乙炔，为什么完全加成所需的 Br₂ 量不同？','每消耗一份 Br₂，碳碳键的键级降低一，两个碳各连上一个溴。双键可加成一次，三键可逐步加成两次，碳骨架保留。']
})

exhibit('ethanol','从乙醇的断键位置推断产物','522',62,'醇 羟基 断键 碳氧键 氢氧键 α氢 β氢 取代反应 消去反应 醚 醇钠',{k:2,t:1},({k,t})=>{
 const types=['卤素取代','形成醚','消去','生成醇钠','氧化','酯化'],labels=['C—O','C—O','C—O 和 β-C—H','O—H','O—H 和 α-C—H','O—H'],product=['CH₃CH₂Br','CH₃CH₂OCH₂CH₃','CH₂＝CH₂','CH₃CH₂ONa','CH₃CHO','CH₃COOCH₂CH₃']
 let f=rect(4,5,465,309,ice,14)
 const atoms=[[123,156,'C'],[226,156,'C'],[320,156,'O'],[412,156,'H'],[123,61,'H'],[123,251,'H'],[43,156,'H'],[226,61,'H'],[226,251,'H']]
 const cuts=[[2],[2],[2,4],[3],[3,7],[3]][k]
 for(const [a,b] of [[0,1],[1,2],[2,3],[0,4],[0,5],[0,6],[1,7],[1,8]]){
  const [x,y]=atoms[a],[X,Y]=atoms[b],on=t&&cuts.includes(b)
  f+=line(x,y,X,Y,on?rose:gray,on?6:3.2,on?'8 6':'')
 }
 for(let i=0;i<atoms.length;i++){
  const [x,y,s]=atoms[i]
  f+=node(x,y,s,i===2?teal:i<2?navy:t&&cuts.includes(i)?rose:gray,i<3?26:20,22)
 }
 f+=text(85,106,'β',navy,22)+text(188,106,'α',navy,22)
 f+=text(623,59,'本例考察的键',gray,20)+text(623,106,t?labels[k]:'?',rose,23,680)+arrow(623,139,623,182,t===2?teal:edge,4)
 f+=tag(623,231,283,t===2?product[k]:'预测有机产物',teal,mint,22)
 const notes=['以溴取代羟基为例。','标出提供乙基的乙醇分子。另一分子需断开 O—H 键。','羟基及相邻碳上的一个氢离去，两碳间形成双键。','两个乙醇分子各提供一个羟基氢，生成一个氢分子。','羟基氢和 α 位的一个氢被移去，羟基氧成为羰基氧。','与乙酸形成乙酸乙酯，乙醇的氧保留在酯中。']
 return [types[k]+'涉及哪些键',['与 HBr 反应','浓硫酸，140 ℃','浓硫酸，迅速加热至约 170 ℃','与金属钠反应','铜或银催化，加热','与乙酸反应，浓硫酸催化、加热'][k],f,[['原料','乙醇'],['考察部位',t?labels[k]:'待判断'],['产物类别',t===2?['卤代烃','醚','烯烃','醇钠','醛','酯'][k]:'待判断']],(t===2?notes[k]:'先判断含氧基团的去留，再检查相邻碳上的氢。')+' 红色虚线表示所考察的断键。只比较乙醇的净结构变化，省略其他产物。',choice('k','比较转化类型',types,k,3)+choice('t','推断进度',['结构','断键','产物'],t),'乙醇生成乙醚与生成乙烯时，除提供羟基的分子外，还需检查哪个位置？','形成醚时，另一个乙醇分子的羟基提供氢，发生分子间脱水。形成乙烯时，同一个乙醇分子中与 α 碳相邻的 β 碳提供氢。']
})


exhibit('polarize','卤化银的实测键长为何偏短','423',63,'离子极化 卤化银 银离子 卤素离子 键长 离子半径 溶解度 共价性',{k:2,t:1},({k,t})=>{
 const names=['AgF','AgCl','AgBr','AgI'],anion=['F⁻','Cl⁻','Br⁻','I⁻'][k],sum=[246,294,309,333][k],dist=[246,277,288,299][k],d=sum-dist
 const ra=63,rb=52+k*8,ox=119,oy=144,cx=ox+ra+rb-t*k*3
 let f=rect(7,7,391,306,ice,14)+circ(ox,oy,ra,'#d9e8fa',blue,3)+circ(ox+ra+rb,oy,rb,'none',gray,2.5)
 f+=`<ellipse cx="${cx-t*k*4.5}" cy="${oy}" rx="${rb+t*k*5}" ry="${rb-t*k*2.2}" fill="${mint}" stroke="${teal}" stroke-width="3" opacity=".88"/>`
 f+=node(ox,oy,'Ag⁺',blue,28,21)+node(cx,oy,anion,teal,28,21)+text(199,41,'离子电子分布示意',navy,22,660)
 f+=text(199,269,t?'示意阴离子电子分布偏移':'未考虑极化的球形模型',t?teal:gray,20,630)
 f+=text(589,35,'核间距离 / pm',navy,22,660)
 for(let i=0;i<2;i++){
  let y=99+106*i,v=i?dist:sum,c=i?teal:blue
  f+=text(424,y-25,i?'实测键长':'离子半径之和',c,21,650,'start')+text(755,y-25,v,c,22,670,'end')
  f+=rect(422,y,340,27,ice,5)+rect(422,y,v,27,c,5)
 }
 f+=line(422+sum,130,422+sum,151,blue,2,'4 4')+line(422+sum,201,422+sum,235,blue,2,'4 4')+text(591,277,`差值　${sum} − ${dist} = ${d}`,navy,22,670)
 return [names[k]+' 的两种距离','表 2-3-1 的数据换算为 pm',f,[['离子半径之和',sum+' pm'],['实测值比半径和短',d+' pm'],['溶解度 / (mol·L⁻¹)',['14.2','1.33×10⁻⁵','7.31×10⁻⁷','9.22×10⁻⁹'][k]]],'右图用教材数据。左图放大电子分布偏移，只强调卤素离子变形的趋势，灰色圆为球形参照。两种距离相等不等于极化为零。',choice('k','切换卤化银',names,k)+choice('t','电子分布',['球形参照','考虑极化'],t),'由 AgCl 到 AgI，键长自身也在变长。为什么仍说键长因极化而缩短？','要与同一晶体的离子半径之和比较。较大的阴离子更容易极化，使键中的共价性增强。与球形模型相比，AgI 的键长缩短得更多。']
})

exhibit('hydrides','氢化物沸点曲线中的例外','424',78,'气态氢化物 沸点 范德华力 氢键 氟化氢 水 氨 甲烷',{k:2,m:1},({k,m})=>{
 const fam=['ⅣA','ⅤA','ⅥA','ⅦA'],names=[['CH₄','SiH₄','GeH₄','SnH₄'],['NH₃','PH₃','AsH₃','SbH₃'],['H₂O','H₂S','H₂Se','H₂Te'],['HF','HCl','HBr','HI']][k]
 // Ordinal ranks within a single family. The original plot is qualitative here.
 const rank=[[0,1,2,3],[2,0,1,3],[3,0,1,2],[3,0,1,2]][k]
 const P=i=>[144+i*171,236-rank[i]*55]
 let f=rect(5,4,770,310,ice,15)+arrow(76,253,76,27,gray,3)+arrow(76,253,746,253,gray,3)+text(43,42,'高',gray,20)+text(43,235,'低',gray,20)
 for(let i=0;i<4;i++){
  const [x,y]=P(i),c=i===0&&k?amber:teal
  f+=text(x,287,`第 ${i+2} 周期`,gray,20)
  if(i===0&&!m){
   f+=rect(x-50,42,100,196,'white',10,edge)+text(x,114,names[0],gray,23,660)+text(x,168,'?',gray,33,680)
   continue
  }
  if(i>1||i===1&&m)f+=line(x,y,...P(i-1),i===1&&k?amber:teal,4)
 }
 for(let i=m?0:1;i<4;i++){
  const [x,y]=P(i),c=i===0&&k?amber:teal
  f+=circ(x,y,10,c,'white',2)+text(x,y-26,names[i],c,22,680)
 }
 return [fam[k]+' 族元素氢化物的沸点','仅示本族内高低顺序',f,[['第 2 周期对应物质',names[0]],['第 2 与第 3 周期比较',!m?'待预测':k?'前者较高':'前者较低'],['主要变化',!m?'待核对':k?'明显转折':'依次升高']],'根据第 7 题图将每一族的沸点按高低分级。纵轴不表示温差，跨组不能按此图比较绝对温度。氧族分析见第 74 页。',choice('k','主族',fam,k)+choice('m','第 2 周期数据',['先遮住','再揭示'],m),'只看后三个周期能预测整个系列吗？为什么水和甲烷各自的曲线不同？','同族中第 3 至第 5 周期的氢化物，随相对分子质量增大，范德华力通常增强。NH₃、H₂O、HF 分子间还能形成氢键，使沸点反常升高。']
})

exhibit('alloy','不同原子怎样影响金属形变','432',100,'合金 金属固溶体 金属间隙化合物 金属键 延展性 原子半径 滑移',{m:1,t:6},({m,t})=>{
 const shift=54*t/12
 let f=rect(4,5,462,310,ice,15)+arrow(142,26,142+45+shift,26,teal,4)+line(32,160,439,160,gray,2.5,'6 6')
 for(let j=0;j<4;j++)for(let i=0;i<6;i++){
  const a=m===1&&((j===1&&i===2)||(j===2&&i===4)),x=48+i*54+j%2*27+(j<2?shift:0),y=160+(j-1.5)*48+(j<2?-1:1)*(m===2?16:1)
  f+=circ(x,y,a?21:26,a?amber:teal,'white',1.5)
  if(a)f+=circ(x,y,27,'none',amber,1.7)
 }
 if(m===2)for(const x of [130,292])f+=circ(x,161,12,amber,'white',1.5)
 f+=text(233,292,'虚线标出比较的两层之间',gray,19)
 f+=text(620,40,['纯金属','置换型固溶体','填隙示意'][m],navy,23,650)
 f+=circ(523,105,19,teal)+text(629,105,'主体金属原子',teal,20,650)
 if(m)f+=circ(523,168,m===1?15:10,amber)+text(637,168,m===1?'另一金属的原子':'较小的填隙原子',amber,20,650)
 f+=tag(619,251,292,['滑动后仍可保持金属键','局部变形增加滑移阻力','填隙原子影响局部结构'][m],m?amber:teal,m?sand:mint,20)
 return ['金属原子层的相对位移','对照模型，不表示受力大小',f,[['主体排列','金属原子层'],['其他原子的位置',['无','原有位点','原子间隙'][m]],['比较的结构改变',['整体错动','占据原位','进入间隙'][m]]],'按相同的指定行程移动上层，未模拟实际受力、位错和原子轨迹。为便于观察，二维切片略拉开层距，原子尺寸仅作示意。',choice('m','组成变化',['纯金属','置换','填隙'],m)+dial('t','上层相对移动',t,0,12,t===0?'起点':t===12?'移动一格':'移动中',true),'置换与填隙的区别是什么？为何某些合金比纯金属难变形？','置换原子占据原金属位点，尺寸差异会造成局部畸变，增加滑移阻力。小原子可进入晶体间隙，也会影响近邻的排列和相互作用。']
})

exhibit('molecular','碘与干冰晶胞中的分子数','432',106,'分子晶体 碘 干冰 二氧化碳 分子间作用力 升华 晶胞 分摊',{m:1,k:1,t:0},({m,k,t})=>{
 const xyz=(a,b,c)=>[39+(m?95:130)*a+49*c,86+94*b-25*c]
 let f=rect(2,3,443,314,ice,15)
 const points=[]
 for(let a=0;a<3;a++)for(let b=0;b<3;b++)for(let c=0;c<3;c++){
  const n=[a,b,c].filter(i=>i===1).length
  if(n===0){
   if(!a)f+=line(...xyz(0,b,c),...xyz(2,b,c),gray,2.5)
   if(!b)f+=line(...xyz(a,0,c),...xyz(a,2,c),gray,2.5)
   if(!c)f+=line(...xyz(a,b,0),...xyz(a,b,2),gray,2.5)
  }
  if(!n||n===2)points.push([n/2,...xyz(a,b,c)])
 }
 for(const [cat,x,y] of points.sort((a,b)=>Number(a[0]===k)-Number(b[0]===k))){
  let s=circ(x,y,23,cat===k?'white':'transparent',cat===k?teal:'none',2.5)
  if(!t)s+=circ(x,y,11,cat===k?teal:gray,'white',1.7)
  else{
   s+=line(x-13,y+6,x+13,y-6,navy,5)+circ(x-13,y+6,8,m?rose:purple)+circ(x+13,y-6,8,m?rose:purple)
   if(m)s+=circ(x,y,8,navy)
  }
  f+=select('k',cat,cat?'面心位置':'顶点位置',s)
 }
 f+=text(607,35,m?'立方体晶胞':'长方体晶胞',navy,23,650)
 for(let i=0;i<2;i++){
  let y=102+i*73
  f+=select('k',i,i?'面心位置':'顶点位置',rect(461,y-30,302,60,i===k?mint:ice,13,i===k?teal:'none')+text(515,y,i?'面心':'顶点',i===k?teal:gray,22)+text(658,y,i?'6 × ½ = 3':'8 × ⅛ = 1',i===k?teal:navy,23,670))
 }
 f+=text(611,257,`每个晶胞共 4 个 ${m?'CO₂':'I₂'}`,navy,23,640)
 return [(m?'干冰':'碘晶体')+'中的分子中心','据图 3-2-12、图 3-2-13',f,[['有效分子数','4 个'],['每个分子的原子数',m?'3 个':'2 个'],['晶胞中原子总数',m?'12 个':'8 个']],'位置以分子中心表示。图标只区分分子种类，省略具体取向和准确尺寸。分子在晶体中的实际方向及晶胞棱长见原图。',choice('m','选择分子晶体',['碘','干冰'],m)+choice('k','查看共有关系',['顶点','面心'],k)+choice('t','表示方式',['分子中心','简化图标'],t),'同样是四个分子，为什么两个晶胞的原子总数不同？升华主要克服什么作用？','I₂ 是双原子分子，CO₂ 是三原子分子。两个晶胞分别分摊到 8 和 12 个原子。升华主要克服分子间作用力，分子内共价键保留。']
})

exhibit('silicate','共用几个氧能连成硅酸盐链','432',109,'硅氧四面体 硅酸盐 硅酸钠 共用顶角 链状结构 原硅酸盐 二氧化硅',{m:1,k:1},({m,k})=>{
 const n=[0,2,4][m],r=4-n/2,form=['Na₄SiO₄','Na₂SiO₃','SiO₂'][m]
 let f=rect(4,7,438,307,ice,13)
 const ds=[[0,-1],[0,1],[-1,0],[1,0]]
 for(let i=0;i<4;i++){
  const [a,b]=ds[i],X=217+a*107,Y=160+b*82,c=i<n?teal:amber
  if(i<n)f+=line(X,Y,217+a*174,160+b*133,c,3.7,'6 6')+node(217+a*174,160+b*133,'Si',gray,19,18)
  f+=line(217,160,X,Y,c,3.7)+node(X,Y,'O',c,20,22)
  if(k)f+=text(X+31,Y-22,i<n?'½':'1',c,23,700)
 }
 f+=node(217,160,'Si',blue,28,23)+text(604,32,'按一个中心 Si 计数',navy,22,650)
 const lines=[['非桥氧',4-n,'1',4-n,amber],['桥氧',n,'½',n/2,teal]]
 for(let i=0;i<2;i++){
  const [label,count,w,sum,c]=lines[i],y=105+i*70
  f+=rect(455,y-30,317,60,i?mint:sand,12)+text(515,y,label,c,21,650)+text(668,y,k?`${count} × ${w} = ${sum}`:`${count} 个`,c,22,670)
 }
 f+=tag(613,261,301,k?`Si ∶ O = 1 ∶ ${r}`:'每个共用氧要算几次？',navy,ice,21)
 return [form+' 中的硅氧四面体','二维连接图，省略金属离子',f,[['每个 Si 直接连接','4 个 O'],['共用顶角数',n],['对应结构',['独立四面体','链状','三维网络'][m]]],'以一个四面体为中心，只画出通过桥氧相连的邻近 Si。真实的四条键不共面，网络参照第 104 页的二氧化硅模型。',choice('m','共用顶角的方式',['独立','链状','网络'],m)+choice('k','氧原子的计数',['先观察','看分摊'],k),'Na₂SiO₃ 中每个 Si 都连接四个氧，为什么化学式里氧的下标为 3？','链中两个非桥氧各计 1，两个桥氧各被两侧的 Si 共用，每个计一半。每个 Si 对应 3 个 O，链中并不存在独立的简单 SiO₃²⁻。']
})


exhibit('doublet','钠的黄光里藏着几条谱线','411',5,'钠原子光谱 发射光谱 线状光谱 电子自旋 分辨率 谱线分裂',{t:9,k:0},({t,k})=>{
 const X=v=>80+(v-587.8)*210,Y=v=>70+(v-550)*6.4
 let f=rect(64,17,654,37,'#183149',7)
 for(const w of [589,589.6])f+=line(Y(w),22,Y(w),49,'#ffd166',3.5)
 for(let v=550;v<=650;v+=10)f+=line(Y(v),54,Y(v),61,gray,1.7)+text(Y(v),76,v,gray,18,560)
 f+=rect(64,109,654,139,navy,9)
 const profile=v=>[589,589.6].reduce((s,w)=>s+Math.exp(-.5*((v-w)/(.5-.029*t))**2),0)
 const max=Math.max(...Array.from({length:631},(_,i)=>profile(587.8+i/210)))
 if(!k){
  for(let i=0;i<315;i++){
   const p=profile(587.8+i/105)/max
   if(p>.005)f+=line(80+2*i,122,80+2*i,235,`rgba(255,207,77,${p})`,2.6)
  }
 }else{
  const pts=Array.from({length:631},(_,i)=>`${80+i} ${234-profile(587.8+i/210)/max*104}`)
  f+=path('M'+pts.join('L'),'#ffd166',4)
 }
 for(let i=0;i<6;i++){
  const v=587.8+i*.6
  f+=line(X(v),248,X(v),258,gray,1.7)+text(X(v),275,v.toFixed(1),i===2||i===3?amber:gray,20,630)
 }
 f+=text(391,306,'波长 / nm',gray,18)
 return ['从 550—650 nm 到局部放大','上方为波段概览，下方为黄线附近',f,[['较短波长','589.0 nm'],['较长波长','589.6 nm'],['波长差','0.6 nm']],'两条黄线的位置据图 1-1-4。演示用等强的理想峰改变展宽，曲线高度归一化。实际强度、线宽与仪器响应会有差别。',dial('t','模拟分辨能力',t,0,15,t<6?'较低':t<11?'中等':'较高',true)+choice('k','局部呈现方式',['观察谱线','看强度曲线'],k),'从模糊的一条黄带到分开的双线，发生改变的是原子能级，还是观测分辨能力？','改变的是观测分辨能力。两个峰的位置没有变。钠黄双线说明相关能级存在更细的差别，教材把它与电子自旋联系起来。']
})

const diffraction45=(()=>{
 let seed=615394
 const rnd=()=>((seed=seed*16807%2147483647)-1)/2147483646
 const tuples=[]
 for(let i=0;i<5500;i++){
  const u=rnd(),r=u<.24?Math.sqrt(rnd())*42:u<.95?[62,72,102,119][Math.floor(rnd()*4)]+(rnd()+rnd()+rnd()-1.5)*4:142*Math.sqrt(rnd())
  const a=rnd()*2*Math.PI
  tuples.push([r,a,143*Math.sqrt(rnd()),rnd()*2*Math.PI])
 }
 return tuples
})()
exhibit('diffraction','从单个落点到电子衍射环','411',8,'电子衍射 波动性 电子云 铝箔 微观粒子 量子力学',{t:5,k:1},({t,k})=>{
 const count=[1,5,20,60,150,350,700,1400,2800,5500][t]
 let f=rect(17,5,357,310,'#0d2539',13),d=''
 for(const [r,a,R,A] of diffraction45.slice(0,count)){
  const v=k?r:R,w=k?a:A
  d+=`M${(196+v*Math.cos(w)).toFixed(1)} ${(160+v*Math.sin(w)).toFixed(1)}h.2`
 }
 f+=path(d,'#adf4ec',t===0?5:t<6?3.6:2.4)
 f+=text(578,37,'许多次探测的落点分布',navy,23,650)+text(582,112,count.toLocaleString('zh-CN'),teal,44,700)+text(580,159,'个模拟落点',gray,21)
 f+=line(432,198,731,198,edge,2)+text(578,238,t<4?'只见少量离散点':t<6?'继续积累，寻找规律':k?'逐渐看出同心环':'分布较均匀',k?teal:gray,22,650)+text(579,282,'单个点只代表一次记录',gray,19)
 return ['大量落点怎样显示波动性','对照图 1-1-9 的铝箔衍射图样',f,[['当前图样',k?'环状分布':'均匀分布'],['点的位置','探测屏上'],['单个点能否显示衍射','不能']],'根据定性分布生成模拟落点。环数、间距与明暗未拟合实测值。均匀分布只作统计对照，探测屏上的落点不同于原子内的电子云。',choice('k','对比两种统计分布',['均匀对照','衍射示意'],k)+dial('t','积累落点',t,0,9,count+' 个',true),'电子逐个被记录成点，为什么还要观察大量电子留下的图样？','单个点无法呈现分布规律。许多记录累积形成有规律的衍射图样，这为电子的波动性提供了证据。图上的环不表示电子绕核运转的轨迹。']
})

exhibit('levels','电子层与能级组如何区分','412',16,'近似能级图 能级组 电子层 周期 徐光宪 鲍林 原子轨道 价电子',{t:4,k:1,level:4},({t,k,level})=>{
 const letters='spdf',rows=[]
 for(let n=1;n<=6;n++)for(let j=0;j<Math.min(n,4);j++){
  const v=(10*n+7*j)/10,group=Math.floor(v)
  if(group<=6&&(k?group===t:n===level))rows.push({n,j,v,group})
 }
 rows.sort((a,b)=>a.v-b.v)
 const sum=rows.reduce((s,r)=>s+2*r.j+1,0),size=k?t:level
 let f=text(67,28,'能级',gray,21)+text(224,28,'n + 0.7l',gray,21)+text(400,28,'能级组',gray,21)+text(624,28,'原子轨道',gray,21)
 for(const [i,{j,n,v,group}] of rows.entries()){
  const y=78+64*i,c=n===group?teal:purple
  f+=rect(7,y-25,766,52,n===group?mint:lilac,10)+text(70,y,n+letters[j],c,24,680)+text(224,y,`${n} + 0.7×${j} = ${v.toFixed(1)}`,c,20,650)+text(400,y,group,c,24,680)
  const num=2*j+1
  for(let idx=0;idx<num;idx++)f+=rect(625+35*(idx-j)-14,y-14,28,28,'white',4,c,2)
 }
 if(rows.length<4)f+=text(390,275,`共 ${rows.map(r=>2*r.j+1).join(' + ')} 个轨道，每个轨道最多容纳两个电子`,navy,21,640)
 const controls=choice('k','按哪项归类',['电子层','能级组'],k)+(k?dial('t','第几能级组',t,1,6,t,true):dial('level','电子层 n',level,1,4,level,true))
 return [k?`第 ${size} 能级组与第 ${size} 周期`:`第 ${size} 电子层的能级`,'每个方框代表一个原子轨道',f,[['归类依据',k?'整数部分相同':'n 相同'],['轨道数',sum],['最多容纳的电子',2*sum]],'按徐光宪近似规则，s、p、d、f 的 l 分别取 0、1、2、3。紫色行表示电子层与能级组序号不同。此顺序只具有近似意义。',controls,'第四电子层和第四能级组里各包含哪些能级？为什么第四周期只有 18 种元素？','第四电子层有 4s、4p、4d、4f，最多容纳 32 个电子。第四能级组有 4s、3d、4p，最多容纳 18 个电子，对应第四周期的 18 种元素。']
})

exhibit('trend','三个参数怎样反映元素周期律','413',28,'元素周期律 原子序数 原子半径 电负性 第一电离能 鲍林标度 作图',{m:1,k:0,t:4},({m,k,t})=>{
 const names=['Li Be B C N O F','Na Mg Al Si P S Cl'][k].split(' '),
 data=[[[134,90,82,77,75,73,71],[154,130,118,111,106,102,99]],[[520,899,800,1086,1402,1314,1681],[496,738,577,786,1012,999,1256]],[[1,1.5,2,2.5,3,3.5,4],[.9,1.2,1.5,1.8,2.1,2.5,3]]][m][k]
 const label=['原子半径','第一电离能','电负性'],unit=['pm','kJ·mol⁻¹',''][m],max=[200,2000,4][m],fmt=v=>m===2?v.toFixed(1):v
 const X=i=>127+95*i,Y=v=>254-215*v/max
 let f=''
 for(let i=0;i<=4;i++){
  const y=Y(i*max/4)
  f+=line(85,y,753,y,edge,1.5)+text(75,y,fmt(i*max/4),gray,19,530,'end')
 }
 for(let i=1;i<7;i++)f+=line(X(i-1),Y(data[i-1]),X(i),Y(data[i]),teal,4)
 for(let i=0;i<7;i++){
  const x=X(i),y=Y(data[i]),c=i===t?amber:teal
  let part=rect(x-42,0,84,314,'transparent',0)
  if(i===t)part+=line(x,y+10,x,253,amber,2,'6 6')
  part+=circ(x,y,i===t?11:8,c,'white',2)+text(x,y-24,fmt(data[i]),c,20,680)+tag(x,288,79,names[i],c,i===t?sand:ice,21)
  f+=select('t',i,names[i],part)
 }
 return [label[m]+(unit?' / '+unit:'（鲍林标度）'),'横轴依次列出同周期主族元素',f,[['原子序数',3+k*8+t],[label[m],`${fmt(data[t])} ${unit}`],['与前一元素比较',t?data[t]>data[t-1]?'增大':'减小':'起点']],'据图 1-3-2、图 1-3-4 和图 1-3-5 选点。半径以 pm 计。周期表工具采用 PubChem 数值和范德华半径，定义、数值可能不同。',choice('k','横向比较',['第二周期','第三周期'],k)+choice('m','纵轴参数',label,m)+dial('t','选中元素',t,0,6,names[t],true),'第一电离能曲线的两次下降，也出现在另外两条曲线上吗？','第二周期从 Be 到 B、N 到 O 出现局部下降，第三周期有类似现象。需要结合能级和电子排布分析，不能把总体趋势理解为每一步都单调。']
})


exhibit('neutral','从电负性推断共用电子偏向','421',43,'键的极性 非极性键 极性键 电负性 部分电荷 氯化氢 氯分子 断键',{k:1,t:1},({k,t})=>{
 const values={C:2.5,H:2.1,O:3.5,F:4,Cl:3,N:3,I:2.5,Si:1.8}
 const names=['Cl—Cl','H—Cl','H—F','H—I','C—O','C—Cl','C—H','Si—H','N—H','O—H']
 const [a,b]=names[k].split('—'),d=values[b]-values[a],mark=t?Math.sign(d):0,c=mark===1?teal:mark===-1?amber:gray,mid=271+44*d*t
 let f=rect(6,6,527,308,ice,12)
 f+=line(271,44,271,268,edge,2.5,'7 7')+line(120,160,422,160,gray,3)
 f+=`<ellipse cx="${mid}" cy="160" rx="${119-Math.abs(d)*t*9}" ry="53" fill="${d?mint:'white'}" stroke="${c}" opacity=".88" stroke-width="2"/>`
 for(let i=0;i<2;i++){
  const x=120+302*i,s=i?b:a,sign=mark*(i?-1:1)
  f+=node(x,160,s,sign<0?teal:sign>0?amber:navy,45,31)
  f+=text(x,246,'χ = '+values[s].toFixed(1),navy,22,630)
  if(sign)f+=text(x,75,sign<0?'δ⁻':'δ⁺',sign<0?teal:amber,30,700)
 }
 f+=circ(mid,146,8,c)+circ(mid,174,8,c)
 if(mark)f+=arrow(271,75,271+mark*75,75,c,4)
 f+=text(652,68,'电负性差值',gray,22)+text(652,129,Math.abs(d).toFixed(1),teal,42,680)
 f+=tag(652,217,208,!t?'先预测':mark?`偏向 ${mark>0?b:a}`:'不偏移',teal,mint,22)
 return [names[k]+' 的键极性','圆点表示共用电子对',f,[['左侧电负性',values[a].toFixed(1)],['右侧电负性',values[b].toFixed(1)],['所示键型',!t?'待推断':d?'极性键':'非极性键']],'取本册第 26 页图 1-3-5 的电负性。图中只表现局部偏移方向和相对差别。部分电荷还受分子环境影响，不能直接由差值定量计算。',choice('k','选择需要比较的键',names,k,5)+choice('t','分析进度',['预测偏向','显示结果'],t),'同样与氢成键，C—H 和 Si—H 的电子偏移方向为什么相反？','本表中 C、H、Si 的电负性依次减小。C—H 中电子偏向 C，Si—H 中偏向 H。比较 C—O 和 C—Cl 还可以判断极性强弱。']
})

exhibit('size','原子半径是怎样量出来的','413',21,'共价半径 范德华半径 金属半径 原子半径 核间距离 氯分子 金属晶体',{k:1,t:1},({k,t})=>{
 const type=['共价半径','范德华半径','金属半径'][k]
 let f=rect(4,6,773,305,ice,14)
 const metal=k===2,x=metal?300:k?275:137,X=metal?466:k?505:275
 if(!metal){
  for(const a of [137,505])f+=line(a,155,a+138,155,navy,6)
  for(const a of [137,275,505,643]){
   f+=circ(a,155,66,'#ddedf2',blue,2)+node(a,155,'Cl',blue,27,24)
  }
 }else{
  for(const a of [134,300,466,632])f+=circ(a,155,82,'#ebefe9',teal,2.6)+node(a,155,'M',teal,26,24)
 }
 if(t){
  const u=(X+x)/2,c=k===1?amber:teal
  f+=line(x,155,x,50,c,2,'5 4')+line(X,155,X,50,c,2,'5 4')+line(u,50,u,238,c,2.5,'5 4')
  f+=arrow(x,60,u,60,c,3.5)+arrow(X,60,u,60,c,3.5)+text((x+u)/2,36,'r',c,22,670)+text((X+u)/2,36,'r',c,22,670)
 }
 f+=text(390,276,['同一分子内两个成键氯原子的核间距','相邻分子间最近两个氯原子的核间距','金属晶体中最近邻同种原子的核间距'][k],navy,21,650)
 return [type+'的取值依据','两端选择同种原子',f,[['参照结构',metal?'单质金属':'氯分子晶体'],['测得距离','d'],['半径',t?'r = d / 2':'待判断']],'圆只是表示原子所在区域。相邻氯分子采用简化排列，距离不按实测值绘制。图中三种半径都由核间距离定义。',choice('k','比较测量情形',['分子内','分子间','金属中'],k)+choice('t','观察方式',['先判断','显示分段'],t),'同是氯原子，共价半径和范德华半径为什么可以不同？','两者对应不同的相邻关系，前者取成键原子间距的一半，后者取不同分子最近邻原子间距的一半。电子分布没有明确的硬边界。']
})

exhibit('oxygen','氧分子的顺磁性来自哪两个电子','421',42,'氧气 顺磁性 分子轨道 光电子能谱 未成对电子 洪特规则 紫外光电子能谱',{k:0,m:1},({k,m})=>{
 const group=['π*2p','π2p','σ(2p𝓏)','σ*2s','σ2s'],count=[2,4,2,2,2],bands=['12—14','16—18','18—21','24—28','38—43']
 let f=arrow(41,287,41,29,gray,2.5)+text(41,304,'低',gray,18)+text(41,13,'高',gray,18)
 for(let i=0;i<5;i++){
  const y=[34,94,154,214,274][i],c=i===k?teal:gray
  let s=rect(70,y-25,347,51,i===k?mint:ice,10)+text(147,y,group[i],c,23,660)
  for(let j=0;j<(i<2?2:1);j++){
   const x=i<2?268+j*86:311
   s+=rect(x-33,y-19,66,38,'white',5,c,1.7)+text(x,y-1,i===0?'↑':'↑↓',i===0?amber:c,26,700)
  }
  f+=select('k',i,group[i],s)
  if(m){
   f+=arrow(420,y,463,y,c,2.7)
   const w=[100,75,120,44,40][i]
   let p=rect(468,y-25,304,51,i===k?mint:'white',9)
   if(i<3){
    const ticks=[[.5,1,.9,.4,.2],[.26,.45,.6,.95,1,.8,.52,.3],[.37,1,.78,.3,0,.45,.67,.62,.3]][i]
    for(let j=0;j<ticks.length;j++)if(ticks[j])p+=line(489,y+4*(j-(ticks.length-1)/2),489+ticks[j]*w,y+4*(j-(ticks.length-1)/2),c,2.2)
   }else p+=path(`M489 ${y-20} Q${489+2*w} ${y} 489 ${y+20}`,c,2.5,'none','5 4')
   f+=select('k',i,group[i]+' 对应谱带',p+text(684,y,bands[i],c,21,650))
  }
 }
 if(!m){
  f+=rect(441,6,329,305,ice,14)+text(605,44,'液氧受磁场吸引',navy,22,630)
  f+=rect(450,104,80,103,blue,9)+text(490,156,'N','white',30,670)+rect(682,104,80,103,rose,9)+text(722,156,'S','white',30,670)
  f+=path('M530 128 Q601 153 682 128 L682 174 Q605 200 530 174 Z',blue,2,'#badff8')+text(606,157,'O₂',navy,22,700)+text(606,263,'存在未成对电子',teal,21,630)
 }
 return ['O₂ 的 12 个外层电子',m?'右列为谱带所在的大致电离能范围 / eV':'左箭头表示轨道能量升高',f,[['选中轨道组',group[k]],['该组电子数',count[k]],['该组未成对电子数',k===0?2:0]],'据图 2-1-5 和图 2-1-6 简化，仅列出有外层电子占据的分子轨道。能级间距和峰高不按比例，谱带范围按图粗读。',choice('m','对照的实验证据',['磁性现象','光电子能谱'],m)+choice('k','选择轨道组',group,k,3),'只用 O＝O 的结构式，能解释液氧被磁场吸引吗？','简单的结构式没有显示氧分子的两个未成对电子。分子轨道模型中，两个能量相同的 π*2p 轨道各有一个自旋状态相同的电子，对应氧分子的顺磁性。']
})

exhibit('mbth','甲醛显色越深，结论越可靠吗','41P',33,'甲醛的检测 MBTH 羰基 显色 比色法 检测干扰 乙醛',{t:2,k:1},({t,k})=>{
 const colors=['#f1f6ea','#c3e1d4','#82c6bc','#339997','#096975']
 let f=rect(5,7,770,307,ice,15)
 const strip=(x,y,i,title)=>{
  const c=colors[i]
  return rect(x-91,y-31,182,63,'white',10,edge)+circ(x-53,y,22,c,gray,1.5)+text(x+26,y,title,navy,18,610)
 }
 f+=text(387,37,'示意参照色阶',navy,22,630)
 for(let j=0;j<5;j++)f+=select('t',j,'第 '+(j+1)+' 级',rect(55+j*137,66,118,49,colors[j],10,j===t?amber:edge,j===t?4:1)+text(114+j*137,91,j+1,j<3?navy:'white',23,660))
 f+=line(53,143,728,143,edge,2)+strip(148,219,t,'参照')+strip(388,219,t,'待测')
 f+=text(619,198,k?'有其他醛存在':'未见已知干扰',k?amber:teal,20,670)+text(619,241,k?'能直接定量吗？':'可据标准估读',navy,19)
 f+=text(267,286,'两份颜色接近，是否足以判定甲醛含量相同？',gray,19,590)
 return ['同色信号与不同样品组成','MBTH 检测的干扰分析',f,[['参照色阶',t+1],['干扰条件',k?'可能有乙醛':'已排查'],['判断范围',k?'需排除干扰':'相对比较']],'五级色阶只供课堂推理，不对应实际浓度。两侧固定同色，考察干扰物是否改变信号的解释。不能使用屏幕颜色判断空气达标。',dial('t','改变两份共同的颜色',t,0,4,'第 '+(t+1)+' 级',true)+choice('k','待测样品',['排除干扰','可能含乙醛'],k),'乙醛和甲醛都含有醛基。如果其他醛也对显色有贡献，读数能代表甲醛的真实浓度吗？','同样的显色深度可能来自不同成分的共同作用。应先验证方法的选择性并排除干扰。排除干扰且条件相同时，才能用相应的标准色卡估读。']
})

exhibit('air','通风、吸附与化学转化的区别','41P',34,'甲醛的去除 通风 活性炭 物理吸附 吸附容量 化学转化',{m:1,t:7},({m,t})=>{
 const n=Math.min(t,m===1?6:12),states=['移出空间','吸附在表面','转化为其他物质']
 let f=rect(6,15,373,290,ice,15,edge,2)+text(192,46,'室内空气',navy,22,650)
 const dot=(x,y,c=teal)=>node(x,y,'甲',c,16,17)
 for(let i=n;i<12;i++)f+=dot(69+(i%4)*83,107+Math.floor(i/4)*62)
 f+=arrow(391,161,452,161,m===1&&n===6?amber:teal,4)+rect(465,15,308,290,m===1?sand:ice,15)+text(619,46,states[m],navy,22,650)
 if(m===1){
  for(let i=0;i<6;i++){
   const x=523+(i%3)*94,y=129+Math.floor(i/3)*89
   f+=path(`M${x-28} ${y-9} v16 q28 44 56 0 v-16`,gray,9)
   if(i<n)f+=dot(x,y)
  }
  f+=text(619,272,n===6?'所示位点已占满':'仍有未占位点',amber,20,650)
 }else{
  for(let i=0;i<n;i++){
   const x=507+(i%4)*74,y=107+Math.floor(i/4)*62
   f+=m===0?dot(x,y):node(x,y,'产',purple,16,17)
  }
  f+=text(619,275,m===0?'甲醛仍在外界':'原分子发生改变',gray,19)
 }
 f+=text(192,278,'“甲”代表甲醛分子',gray,18)
 return [['通风使室内外空气交换','吸附材料的容量有限','化学反应改变分子组成'][m],'理想化去向模型',f,[['起始符号数',12],['留在室内空气中',12-n],[['移到室外','吸附位点占用','被转化'][m],m===1?n+' / 6':n]],'从相同的目标分子数出发，不计持续释放与解吸。每个符号仅用于区分去向，未设定实际速率、去除效率或投料量。',choice('m','比较去除原理',['通风','物理吸附','化学转化'],m)+dial('t','逐个跟踪目标分子',t,0,12,`${t} / 12`,true),'为什么在物理吸附图中继续移动滑块，室内空气中的分子数仍可能不再减少？','模型中吸附位点有限，全部占满后无法继续容纳目标分子。吸附和通风只是改变去向。化学转化还需考虑试剂与产物的安全性。']
})


exhibit('ferrous','褪色能证明样品中含有亚铁离子吗','42P',82,'补铁剂 亚铁离子 邻二氮菲 显色 干扰 还原性 配体 酸碱性',{k:1,m:1,t:5},({k,m,t})=>{
 const acid=t<2,base=t>9,ok=k&&!acid&&!base
 const r=k||m,c1=r?'#ebeff0':'#9c58b2',c2=ok?'#e66d36':'#edf3f6'
 let f=rect(4,6,372,307,ice,14)+rect(398,6,376,307,ice,14)
 const tube=(x,y,c)=>path(`M${x-36} ${y-60} V${y+29} A36 36 0 0 0 ${x+36} ${y+29} V${y-60}`,gray,3.5)+path(`M${x-32} ${y-13} V${y+29} A32 32 0 0 0 ${x+32} ${y+29} V${y-13} Z`,c,1,c)
 f+=text(191,39,'酸性高锰酸钾',navy,21,660)+tube(110,146,'#9c58b2')+arrow(163,154,219,154,gray,3)+tube(269,146,c1)
 f+=text(191,251,r?'紫色褪去':'紫色保留',r?purple:gray,21,680)+text(191,286,'保持酸性条件不变',gray,19)
 f+=text(586,39,'邻二氮菲显色',navy,21,660)+tube(478,146,c2)+text(633,109,'pH = '+t,navy,25,680)
 f+=text(635,165,!k?'无目标离子':acid?'配体被质子化':base?'OH⁻ 竞争':'适宜范围',ok?teal:amber,21,660)
 f+=text(586,251,!k?'无特征橙红色':ok?'特征橙红色':'显色可能受抑制',ok?amber:gray,21,680)+text(586,286,'教材给出的适宜 pH 为 2—9',gray,18)
 return ['两份样品，两条检验证据','假定不含额外的显色干扰物',f,[['Fe²⁺',k?'有':'无'],['其他还原剂',m?'有':'无'],['能否只靠褪色检出 Fe²⁺','不能']],'两份样品彼此独立，左侧始终为酸性。右侧只示意是否有特征显色，不显示其他颜色、沉淀或浓度差。适宜范围据第 83 页。',choice('k','目标离子 Fe²⁺',['无','有'],k)+choice('m','可使高锰酸钾褪色的其他成分',['无','有'],m)+dial('t','右侧的 pH',t,0,12,t,true),'排除样品中的 Fe²⁺，再保留其他还原剂。哪些现象仍然可能出现？','其他还原剂也能使酸性高锰酸钾褪色。邻二氮菲在适宜条件下与 Fe²⁺ 配位显橙红色。过酸时配体易质子化，过碱时 OH⁻ 参与竞争。']
})

exhibit('rotation','对映体混合后的旋光性','422',55,'对映异构体 手性分子 旋光性 偏振光 等量混合 乳酸',{t:7,k:1},({t,k})=>{
 const net=t-(10-t),f0=(net/10),fmt=v=>v===0?'0':(v>0?'+':'−')+(Math.abs(v)===1?'':Math.abs(v).toFixed(1))+'α'
 let f=rect(6,6,358,308,ice,15)+text(186,40,'等份对映体',navy,22,670)
 for(let i=0;i<10;i++){
  const a=i<t
  f+=node(63+(i%5)*62,108+Math.floor(i/5)*67,a?'+':'−',a?teal:purple,24,25)
 }
 f+=text(186,254,`${t} 份右旋体　${10-t} 份左旋体`,navy,20,630)
 const cx=578,cy=155,R=113,a=k?f0*.86:0,d=(radius,ang)=>[cx+radius*Math.sin(ang),cy-radius*Math.cos(ang)]
 f+=circ(cx,cy,R+10,'white',edge,2.5)+line(...d(R,0),...d(-R,0),gray,2.6,'7 5')+line(...d(R,a),...d(-R,a),a>0?teal:a<0?purple:navy,6)
 if(a)f+=path('M'+Array.from({length:30},(_,j)=>d(76,a*j/29).join(' ')).join('L'),amber,3.5)
 f+=circ(cx,cy,8,amber)+text(cx,298,k?'透射光的偏振方向':'入射光的偏振方向',navy,20,640)
 return ['两种对映体的旋光作用如何抵消','保持总浓度与光程相同',f,[['右旋体贡献',fmt(t/10)],['左旋体贡献',fmt(-(10-t)/10)],['总旋光角',k?fmt(f0):'待预测']],'以相同条件下纯右旋体溶液的旋光角为 α，假定两者贡献可线性相加。图中转角只示意方向及相对大小，旋光方向不能直接推出绝对构型。',dial('t','右旋体所占份数',t,0,10,t+' / 10',true)+choice('k','偏振方向',['入射','通过样品后'],k),'当右旋体和左旋体各占五份时，总旋光角为零。溶液中的分子失去手性了吗？','没有。两种对映体仍各有手性。在相同条件下，它们的旋光作用大小相同而方向相反。等物质的量混合时，旋光作用相互抵消。']
})

exhibit('anisotropy','石墨中沿哪个方向更易导电','431',91,'晶体 各向异性 石墨 层状结构 电导率 平行 垂直',{k:0,t:0},({k,t})=>{
 const zrows=[-1,0,1]
 let f=rect(6,6,450,307,ice,14)
 for(const h of zrows){
  const points=[]
  const flat=(x,y)=>[82+22*x+7*y,161+84*h-10*y]
  for(let i=0;i<5;i++)for(let j=0;j<4;j++){
   const coords=Array.from({length:6},(_,l)=>flat(i*3+1.5*(j%2)+Math.cos(l*Math.PI/3),(j-1.5)*Math.sqrt(3)/2+Math.sin(l*Math.PI/3)))
   for(let l=0;l<6;l++){
    const [x,y]=coords[l],[X,Y]=coords[(l+1)%6]
    f+=line(x,y,X,Y,h===0?teal:gray,2.5)
    points.push([x,y])
   }
  }
  for(const [x,y] of points)f+=circ(x,y,4.8,h===0?teal:gray)
 }
 if(k)f+=arrow(225,33,225,284,amber,6)
 else f+=arrow(40,198,407,198,amber,6)
 f+=text(614,40,k?'垂直层面':'平行层面',amber,23,660)+text(614,99,'相对电导率',gray,21)
 f+=text(614,168,t?k?'1':'约 10⁴':'?',teal,36,700)+tag(612,248,289,'垂直层面的值记作 1',navy,ice,19)
 return ['固定材料，改变测量方向','箭头表示所比较的方向',f,[['晶体','石墨'],['方向',k?'垂直层面':'平行层面'],['表现出的性质',t?'各向异性':'待推断']],'教材第 91 页给出两个方向电导率的近似比值。图中的层状结构只显示局部，未按层间距和键长的实际比例绘制。',choice('k','改变方向',['平行层面','垂直层面'],k)+choice('t','比较电导率',['预测','核对'],t),'同一块石墨，只改变测量方向，电导率为什么能相差约四个数量级？','层内有离域电子，电子沿层面移动相对容易。相邻层间作用较弱，垂直方向的导电能力低得多。这体现了石墨导电性的各向异性。']
})

// Truncating each edge of an icosahedron at both thirds yields 60 vertices.
// A pentagon replaces each original vertex; every triangular face becomes a hexagon.
const ball45=(()=>{
 const a=(1+Math.sqrt(5))/2,src=[],pts=[],faces=[],edgeId=new Map()
 for(const u of [-1,1])for(const v of [-a,a])src.push([0,u,v],[v,0,u],[u,v,0])
 const nb=src.map(([x,y,z])=>src.flatMap(([X,Y,Z],i)=>Math.abs(Math.hypot(x-X,y-Y,z-Z)-2)<1e-5?[i]:[]))
 const idx=(i,j)=>edgeId.get(12*i+j)
 for(let i=0;i<12;i++)for(const j of nb[i]){
  edgeId.set(12*i+j,pts.length)
  pts.push(src[i].map((v,k)=>(2*v+src[j][k])/3))
 }
 for(let i=0;i<12;i++){
  const ring=[nb[i][0]]
  while(ring.length<5)ring.push(nb[i].find(j=>!ring.includes(j)&&nb[j].includes(ring[ring.length-1])))
  faces.push(ring.map(j=>idx(i,j)))
 }
 for(let i=0;i<12;i++)for(const j of nb[i])if(i<j)for(const k of nb[i])if(j<k&&nb[j].includes(k)){
  faces.push([idx(i,j),idx(j,i),idx(j,k),idx(k,j),idx(k,i),idx(i,k)])
 }
 return {pts,faces}
})()
exhibit('fullerene','从足球烯的面数到碳原子数','432',112,'足球烯 C60 富勒烯 碳的同素异形体 五边形 六边形 分子晶体',{k:0,t:3},({k,t})=>{
 const angle=t*Math.PI/18,b=.37
 const projected=ball45.pts.map(([x,y,z])=>{
  const u=x*Math.cos(angle)-z*Math.sin(angle),v=x*Math.sin(angle)+z*Math.cos(angle)
  return [202+88*u,160+88*(y*Math.cos(b)-v*Math.sin(b)),v*Math.cos(b)+y*Math.sin(b)]
 })
 const faces=ball45.faces.map(ar=>({ar,depth:ar.map(i=>projected[i][2]).reduce((s,v)=>s+v,0)/ar.length})).sort((a,b)=>a.depth-b.depth)
 let f=rect(4,4,394,312,ice,13)
 for(const {ar,depth} of faces){
  if(depth<-.00001)continue
  const pent=ar.length===5,c=(k===0&&pent)||(k===1&&!pent)?pent?teal:purple:navy
  const body=path('M'+ar.map(id=>projected[id].slice(0,2).join(' ')).join('L')+'Z',k===2?amber:navy,k===2?4.3:2.5,c===navy?pent?mint:'white':c)
  f+=select('k',pent?0:1,pent?'五边形':'六边形',body)
 }
 for(const [x,y,z] of projected)if(z>0)f+=circ(x,y,k===3?6:3.4,k===3?rose:navy,k===3?'white':'none',1.4)
 const opts=['五边形','六边形','共用边','顶点']
 f+=text(588,33,['12 个五边形','20 个六边形','每条边由两个面共用','每个顶点由三个面共用'][k],[teal,purple,amber,rose][k],23,680)
 for(let i=0;i<2;i++){
  const y=94+64*i,c=i?purple:teal
  f+=rect(416,y-25,350,51,i?lilac:mint,11)+text(477,y,opts[i],c,21,650)+text(647,y,i?'20 × 6 = 120':'12 × 5 = 60',c,22,660)
 }
 f+=text(588,225,k<2?'按面累计，共 180 次':k===2?'180 ÷ 2 = 90 条边':'180 ÷ 3 = 60 个顶点',navy,23,680)
 f+=text(589,282,k===3?'一个顶点代表一个碳原子':'每个碳连接三个相邻碳',gray,19)
 return ['C₆₀ 的封闭笼状结构','可旋转或点选正面多边形',f,[['多边形面数','32'],['共用边数',k<2?'待计算':'90'],['碳原子数',k===3?'60':'待核对']],'据第 112 页第 13 题拓展。采用理想截角二十面体，按连接关系数边，不区分键长与键级。此图只表示单个分子。',choice('k','观察与计数',opts,k,2)+dial('t','绕轴转动',t,0,36,`${10*t}°`,true),'为什么把 12×5 和 20×6 相加后，要分别除以 2 和 3 才能得到边数和碳数？','逐面数边时每条边被数了两次。逐面数顶点时，每个顶点同时属于一个五边形和两个六边形，因此算了三次。C₆₀ 晶体由这样的分子组成。']
})


// Centres estimated in the ab projection of Figure 3-4-3. The obscured contours
// support a region of overlap only; the diagram is not a coordinate data set.
exhibit('density','从青蒿素电子云密度图寻找原子','43P',124,'青蒿素 晶体 X射线衍射 电子云密度 原子位置 分数坐标 结构测定',{k:1,t:1},({k,t})=>{
 const peak=[[220,149,3],[265,238,7],[317,263,3],[355,272,4],[486,273,5],[494,340,7],[588,404,4],[636,374,4],[568,114,4],[714,115,4],[829,249,4],[984,275,4],[753,417,5],[713,516,6],[859,541,4],[514,562,6],[516,660,7],[673,669,4],[792,694,4],[668,786,4]]
 const map=([x,y])=>[26+x*.36,2+y*.36]
 let f=rect(0,3,416,313,ice,15)+arrow(27,26,84,26,navy,2.4)+arrow(27,26,27,78,navy,2.4)+text(97,26,'b',navy,18)+text(27,94,'a',navy,18)
 for(const [i,p] of peak.entries()){
  const [x,y]=map(p)
  if(t<2)for(let j=0;j<p[2];j++)f+=circ(x,y,(j+1)*21/p[2],'none',i===k?teal:gray,i===k?2:1.35)
 }
 if(t!==0){
  for(const [i,p] of peak.entries()){
   const [x,y]=map(p)
   f+=circ(x,y,4.8,i===k?rose:navy,'white',1.2)
  }
 }
 const sel=map(peak[k])
 f+=circ(...sel,26,'none',rose,2.7)
 for(const [i,p] of peak.entries())f+=select('k',i,`选取第 ${i+1} 处`,circ(...map(p),14,'transparent'))
 f+=text(594,38,'局部峰区',navy,23,650)
 for(let j=0;j<peak[k][2];j++)f+=circ(593,144,78*(j+1)/peak[k][2],'none',teal,2.8)
 if(t)f+=node(593,144,'',rose,7)
 const obscured=[2,4,6].includes(k)
 f+=text(593,259,obscured?'重叠峰区需结合三维信息':'估计该峰中心所在位置',obscured?amber:teal,20,650)+text(593,293,'此投影没有给出 c 轴坐标',gray,18)
 return ['从平面投影到候选位置','点按峰区查看局部示意',f,[['分子式','C₁₅H₂₂O₅'],['每个分子中 C 与 O 合计','20 个'],['所示投影平面','ab 面']],'据图 3-4-3 近似读出峰区位置并简化等高线。重叠处只作示意。圈数不用于定量，不能据此得到精修坐标、原子种类或键长。',choice('t','依次查看',['峰区','标中心','位置图'],t)+dial('k','选择局部峰区',k,0,19,`${k+1} / 20`,true),'某两个峰在这张图上很近，就说明对应原子一定形成了共价键吗？','还缺少垂直投影面的位置信息。须依据三维电子云密度分布估计原子种类与坐标，再求实际距离，并结合典型键长和价键数作判断。']
})

exhibit('backbone','由键长推测骨架，再补氢','43P',125,'原子间距 键长 碳氧双键 氢原子 确定结构 价键数 骨架 乙醛 乙醇',{m:1,t:1},({m,t})=>{
 const X=[135,344,548],Y=156,d=m?123:143
 let f=rect(7,6,767,306,ice,15)
 if(t===0){
  for(let j=0;j<2;j++)f+=line(X[j]+32,Y,X[j+1]-32,Y,gray,2.2,'6 5')
 }else f+=bond(X[0],Y,X[1],Y,1,navy,4)+bond(X[1],Y,X[2],Y,1+m,teal,4)
 if(t===2){
  for(const [i,dx,dy] of [[0,-87,0],[0,0,-90],[0,0,90],[1,0,90],...(m?[]:[[1,0,-90],[2,91,0]])]){
   const x=X[i]+dx,y=Y+dy
   f+=line(X[i],Y,x,y,gray,3)+node(x,y,'H',gray,20,20)
  }
 }
 for(let i=0;i<3;i++)f+=node(X[i],Y,i===2?'O':'C',i===2?teal:navy,28,25)
 f+=text(239,120,'154 pm',navy,21,640)+text(447,120,`${d} pm`,teal,21,640)
 f+=text(390,284,['先查相邻原子的参考键长','按中性碳四价、氧二价补足氢原子',m?'乙醛　CH₃CHO':'乙醇　CH₃CH₂OH'][t],navy,22,650)
 if(t<2)f+=text(388,49,'参考值　C—C 154 pm　C—O 143 pm　C＝O 123 pm',gray,20,620)
 return ['三个重原子的简化练习','用第 131 页附录中的参考键长',f,[['C 与 O 的连接',t?m?'双键':'单键':'待推断'],['氧上需补氢',t<2?'待判断':m?'0 个':'1 个'],['整个分子需补氢',t<2?'待判断':m?'4 个':'6 个']],'借用青蒿素测定的思路，改用只含两个碳和一个氧的中性小分子。所给间距取参考值，图中长度和角度不代表真实空间构型。',choice('m','碳氧间距',['143 pm','123 pm'],m)+choice('t','依次求解',['核间距','成键','补氢'],t),'两个碳和一个氧的位置顺序相同，为什么补出的氢原子数相差两个？','碳氧双键比单键多占据碳和氧各一个价键，因此两端各少连一个氢。实际判断还要考虑键长的变化范围和更多结构证据。']
})

exhibit('methods','青蒿素的结构证据能说明哪一步','43P',122,'青蒿素 高分辨质谱 元素分析 核磁共振谱 红外光谱 X射线衍射 分子式 过氧基团',{m:1,k:0},({m,k})=>{
 const names=['组成','基团','片段','空间结构'],probes=['质谱与元素分析','化学实验与红外光谱','结合核磁共振谱','晶体 X 射线衍射']
 const hints=['相对分子质量 282.33','含酯基和过氧基团','含酯基的六元环等片段','原子坐标、键长与键角']
 const info=['C₁₅H₂₂O₅','—O—O—','—CH₃','(x, y, z)'],ok=m===k
 let f=''
 for(let i=0;i<4;i++){
  const y=45+i*75,c=i===m?teal:gray
  f+=select('m',i,names[i],rect(10,y-30,330,59,i===m?mint:ice,12,c,1.5)+text(91,y,names[i],c,20,660)+text(242,y,info[i],c,23,670))
 }
 f+=arrow(351,157,400,157,ok?teal:edge,4)+rect(416,8,355,299,ok?mint:ice,13)
 f+=text(591,44,'当前考察的证据',gray,21)+text(591,102,probes[k],navy,25,680)+text(591,169,hints[k],teal,23,650)
 f+=tag(591,245,291,ok?'与所选目标对应':`主要对应“${names[k]}”`,ok?teal:amber,ok?'white':sand,20)
 return ['选择目标，再核对测定方法','按教材叙述的研究阶段配对',f,[['研究目标',names[m]],['当前证据主要支持',names[k]],['本轮对应',ok?'符合':'再比较']],'按第 122 页的研究过程拆分主要贡献。这里的阶段是简化归类，各方法实际能相互补充，复杂结构需要综合判断。',choice('m','目标信息',names,m,2)+choice('k','研究手段',['质谱与元素分析','反应和红外','结合核磁','晶体衍射'],k,2),'既然已经得到分子式和部分结构片段，为什么仍要分析晶体衍射数据？','相同分子式和片段可以对应不同骨架。晶体衍射数据经解析可给出原子空间位置，再由原子间距、成键规律等推测完整结构。']
})

exhibit('hardness','相似共价晶体的三项数据','432',105,'共价晶体 熔点 硬度 键能 金刚石 碳化硅 晶体硅',{m:1,k:0},({m,k})=>{
 const names=['金刚石','碳化硅','晶体硅'],bonds=['C—C','C—Si','Si—Si'],fields=['键能 / (kJ·mol⁻¹)','熔点 / ℃','硬度等级']
 const table=[[347,301,226],[3500,2830,1412],[10,9,7]],max=[400,4000,10][m],v=(j,i)=>(j===1&&i===0?'> ':'')+table[j][i]
 let f=text(455,28,fields[m],gray,22)
 for(let i=0;i<3;i++){
  let y=91+i*82,c=k===i?teal:gray,w=464*table[m][i]/max
  f+=select('k',i,names[i],rect(6,y-33,766,66,i===k?mint:ice,12)+text(71,y,names[i],c,21,670)+text(165,y,bonds[i],c,19)+rect(211,y-17,w,34,c,6)+text(726,y,v(m,i),c,21,670)+(m===1&&i===0?arrow(211+w,y,211+w+32,y,c,4):''))
 }
 return ['金刚石、碳化硅与晶体硅','数据来自表 3-2-4',f,[['键能 / (kJ·mol⁻¹)',v(0,k)],['熔点 / ℃',v(1,k)],['硬度等级',v(2,k)]],'用相似结构的三种晶体作比较。箭头表示表中只给出了下限。硬度是等级，不能把两个等级的比值理解为硬度之比。',choice('m','观察指标',['键能','熔点','硬度'],m)+choice('k','突出一种晶体',names,k),'三项指标的排列次序是否相同？这种比较能够直接推广到所有晶体吗？','表中三种晶体的结构相似，键能较大的对应较高的熔点和硬度。其他类型晶体的构成粒子和相互作用不同，不能只用此表判断。']
})


exhibit('vibration','双键和三键的红外吸收在哪里','421',46,'分子光谱 红外吸收 波数 透过率 伸缩振动 键能 1-戊烯 1-戊炔',{m:0,t:4},({m,t})=>{
 const names=['1-戊烯','1-戊炔'],order=m+2
 let f=rect(2,8,302,304,ice,13)
 const v=m?2100:1650,delta=(m?77:85)+14*Math.sin(4*Math.PI*t/24*v/1650)
 f+=text(153,42,m?'碳碳三键':'碳碳双键',navy,22,670)+bond(153-delta,142,153+delta,142,order,teal,4)+node(153-delta,142,'C',teal,27)+node(153+delta,142,'C',teal,27)
 f+=text(153,223,m?'HC≡C—R':'H₂C＝CH—R',navy,23,670)+text(153,270,'R 为正丙基',gray,18)
 const X=w=>365+(2600-w)*.26
 f+=arrow(354,254,354,38,gray,2.4)+arrow(354,254,759,254,gray,2.4)+text(365,17,'透过率',gray,18)+text(578,304,'波数 / cm⁻¹',gray,18)
 for(let j=0;j<4;j++){
  const w=2500-400*j
  f+=line(X(w),254,X(w),263,gray,2)+text(X(w),274,w,gray,18)
 }
 const p=Array.from({length:291},(_,j)=>[X(2600-j*5),75+118*Math.exp(-.5*((2600-j*5-v)/28)**2)])
 f+=path('M'+p.map(a=>a.join(' ')).join('L'),m?purple:teal,4)+line(X(v),194,X(v),204,amber,2,'4 4')+line(X(v),235,X(v),251,amber,2,'4 4')+text(X(v),219,m?'约 2100':'约 1650',amber,20,640)
 return [names[m]+' 中的不饱和键','只示意图 2-1-12 标出的一个吸收带',f,[['伸缩部位',m?'C≡C':'C＝C'],['振动频率',m?'相对较高':'相对较低'],['吸收时的透过率','降低']],'波数由左向右递减。峰位按教材图估读，省去其余吸收，深度和宽度仅作示意。伸缩动画大幅减速并放大振幅。',choice('m','切换有机物',names,m)+dial('t','伸缩示意',t,0,24,`${t} / 24`,true),'从 1-戊烯切换到 1-戊炔，对应的不饱和键吸收带为什么向左移？','碳碳三键的伸缩振动频率通常较高，对应较高波数。图上横轴从高波数向低波数排列，所以特征吸收带出现在更靠左的位置。']
})

const positions45=[1,2].map(m=>{
 let seed=54691*m
 const rnd=()=>((seed=seed*16807%2147483647)-1)/2147483646,pts=[]
 for(let i=0;i<30000&&pts.length<30;i++){
  const x=35+rnd()*404,y=36+rnd()*246
  if(pts.every(([a,b])=>Math.hypot(x-a,y-b)>49))pts.push([x,y])
 }
 return pts
})
exhibit('order','改变位置和方向，辨认液晶','433',114,'液晶 聚集状态 各向异性 分子排列 分子长轴 长程有序 流动性',{m:1,t:3},({m,t})=>{
 const labels=['晶体','液晶','液体']
 let f=rect(4,5,466,310,ice,14)
 for(let i=0;i<6;i++)for(let j=0;j<5;j++){
  const v=i*14.89+j*9.542,[a0,b0]=m?positions45[m-1][i*5+j]:[50+i*74,46+57*j],x=a0+(m?4:1.1)*Math.sin(v+Math.PI*t/10),y=b0+(m?4:1.1)*Math.cos(1.7*v+Math.PI*t/8)
  const a=(m===0?0:m===1?.095*Math.sin(t/3+v):v+t*.13*Math.sin(v+.5))+.29,c=m===2?blue:m?teal:gray
  const draw=d=>[x+Math.sin(a)*d,y-Math.cos(a)*d]
  f+=line(...draw(-15),...draw(15),c,12)+circ(...draw(15),5,c,'white',.8)
 }
 f+=text(625,44,'棒状分子排列',navy,23,670)
 for(let j=0;j<2;j++){
  let y=119+j*107,yes=j?m<2:!m
  f+=text(625,y-24,j?'长轴取向有序':'位置周期排列',gray,21)+tag(625,y+20,218,yes?'有':'无',yes?teal:gray,yes?mint:ice,21)
 }
 return [labels[m]+'的局部排列','以具有取向有序的液晶为例',f,[['位置',!m?'有周期性':'无三维周期性'],['取向',m===2?'无序':'有序'],['宏观流动性',m?'有':'无']],'图中用同一批棒状分子比较典型晶体、向列相液晶和普通液体。位置扰动只用于提示运动，未表示真实扩散速度和各类液晶的全部排列。',choice('m','比较状态',labels,m)+dial('t','观察运动',t,0,20,`${t} / 20`,true),'从晶体到液晶，再到普通液体，长轴取向与分子位置是否同时失去有序性？','此例中，液晶已失去晶体那样的三维位置周期性，仍有共同的取向。因而在具有流动性的同时，某些宏观性质仍有各向异性。']
})

// Build a honeycomb patch with matching boundaries. The wrapped representation
// preserves surface arc lengths and identifies the two equivalent boundary rows.
const mesh45=(()=>{
 const points=[],refs=new Map(),edges=[]
 for(let i=-1;i<=6;i++)for(let j=-1;j<=6;j++){
  const cx=1+3*i+1.5*(j%2),cy=Math.sqrt(3)*j/2
  for(let k=0;k<6;k++){
   const x=Math.round(2*(cx+Math.cos(k*Math.PI/3)))/2,y=Math.round(2*(cy+Math.sin(k*Math.PI/3))/Math.sqrt(3))*Math.sqrt(3)/2
   const label=[x,y].join(',')
   if(x<0||x>18||y<0||y>6.1||refs.has(label))continue
   refs.set(label,points.length)
   for(const [idx,[X,Y]] of points.entries())if(Math.abs(Math.hypot(X-x,Y-y)-1)<1e-5)edges.push([idx,points.length])
   points.push([x,y])
  }
 }
 return {points,edges}
})()
exhibit('tube','一张六角网怎样卷成碳纳米管','433',115,'碳纳米管 纳米材料 石墨烯 六边形 单壁 多壁 富勒烯',{t:9,m:1},({t,m})=>{
 const theta=2*Math.PI*t/18,R=theta?18/theta:0,scale=23+12*t/18
 const arc=(x,y)=>{
  const u=theta?R*Math.sin(theta*x/18):x,v=theta?R*(Math.cos(theta*x/18)-(1+Math.cos(theta/2))/2):0
  return [245+scale*u,160+scale*(y*.89-v*.42),v]
 }
 const pts=mesh45.points.map(([x,y])=>arc(x-9,y-3.03))
 let f=rect(3,6,486,308,ice,15)
 const pieces=[]
 for(const [i,j] of mesh45.edges){
  const [x,y,z]=pts[i],[X,Y,Z]=pts[j]
  pieces.push([(z+Z)/2,line(x,y,X,Y,(z+Z)<0?'#9db4c4':teal,3.4)])
 }
 for(const [i,[x,y,z]] of pts.entries()){
  const u=mesh45.points[i][0],seam=m&&(u===0||u===18)
  pieces.push([z+.001,circ(x,y,seam?6:4.6,seam?amber:z<0?gray:navy,'white',.8)])
 }
 f+=pieces.sort((a,b)=>a[0]-b[0]).map(p=>p[1]).join('')
 f+=text(631,43,'沿轴向观察',navy,22,650)
 f+=path('M'+Array.from({length:81},(_,i)=>{
  const x=18*i/80-9,u=theta?R*Math.sin(theta*x/18):x,v=theta?R*(Math.cos(theta*x/18)-(1+Math.cos(theta/2))/2):0
  return [630+u*13,157+v*13].join(' ')
 }).join('L'),teal,6)
 for(const s of [-1,1])f+=circ(630+s*13*(theta?R*Math.sin(theta/2):9),157+(theta?R*(Math.cos(theta/2)-1)*6.5:0),8,m?amber:teal)
 f+=tag(636,258,252,t===0?'石墨烯片层':t===18?'无缝管状结构':'比较两侧边界',teal,mint,21)
 return ['从平面碳网到单壁管','右图显示横截面',f,[['局部环形','六边形'],['卷曲示意',t===0?'平面':t===18?'闭合':'未闭合'],['管壁层数',t===18?'1 层':'尚未成管']],'按图 3-3-4 的构造思路示意一种卷曲方向。橙点标出应重合的两列等效位点，边界对齐后只计一次。未模拟真实制备过程。',dial('t','围绕轴线卷曲',t,0,18,t*20+'°',true)+choice('m','观察边界',['碳网','突出边界'],m),'从石墨烯到理想单壁碳纳米管，网内每个碳的相邻碳数和整体形状怎样变化？','整体由平面变为无缝中空的管。忽略管端与缺陷时，管壁碳原子仍各与三个相邻的碳连接。多壁管可看成多个直径不同的管嵌套。']
})

exhibit('pincer','光照怎样带动分子钳','433',121,'分子钳 偶氮苯 顺反异构 二茂铁 锌卟啉 配位作用 分子识别 超分子',{m:1,t:4},({m,t})=>{
 const s=m?t/12:1-t/12,angle=.41-s*.22
 let f=rect(4,6,771,308,ice,16)
 const px=395,py=164
 f+=text(158,30,'锌卟啉钳头',navy,21,650)+text(px,30,'二茂铁轴',navy,21,650)+text(644,30,'偶氮苯手柄',navy,21,650)
 const arms=[]
 for(const j of [-1,1]){
  let a=194*Math.cos(angle),b=194*Math.sin(angle)
  const X=px-a,Y=py+j*b,U=px+a,V=py-j*b
  arms.push({x:X,y:Y,X:U,Y:V})
  f+=line(X,Y,U,V,purple,12)+rect(X-36,Y-23,72,46,'#d9e7f0',12,blue,3)+node(X,Y,'Zn',blue,20,18)
  f+=circ(U,V,11,teal)
 }
 f+=circ(px,py,36,lilac,purple,4)+node(px,py,'Fe',purple,24,20)
 const a=arms[0],b=arms[1]
 const bend=32*s+12
 f+=path(`M${a.X} ${a.Y} L${a.X+32} ${a.Y-6} L${a.X+32+bend} ${py+13} L${a.X+32-bend/5} ${py-13} L${b.X+32} ${b.Y+6} L${b.X} ${b.Y}`,teal,6)
 f+=line(a.x-42,a.y,a.x-97,py-22,blue,3,'7 5')+line(b.x-42,b.y,b.x-97,py+22,blue,3,'7 5')
 f+=line(a.x-98,py-26,b.x-98,py+26,amber,5)
 for(let j of [-1,1]){
  const x=a.x-98,y=py+24*j
  f+=line(x-29*Math.cos(1.08*s),y-j*27*Math.sin(1.08*s),x+29*Math.cos(1.08*s),y+j*27*Math.sin(1.08*s),amber,12)
 }
 f+=text(120,285,'被夹持的分子',amber,19)+text(592,285,t===0?(m?'初态为反式':'初态为顺式'):s===1?'紫外光下趋于顺式':s===0?'可见光下趋于反式':'两端位置联动',teal,20,650)
 return ['从光响应到分子联动','按第 4 题图抽象为连杆模型',f,[['照射选择',m?'紫外光':'可见光'],['手柄目标构型',m?'顺式':'反式'],['参与夹持','配位等作用']],'紫色表示由轴连接的两臂，虚线表示夹持相互作用。仅示意两臂相对运动及被夹分子的转动，不表示实际夹角、分子尺度和反应速率。',choice('m','改变照射',['可见光','紫外光'],m)+dial('t','观察联动',t,0,12,t===12?'终态':t===0?'初态':'变化中',true),'为什么手柄位置的变化能够改变被夹分子两部分之间的相对取向？','光照改变偶氮苯的顺反构型，带动两臂绕二茂铁轴相对转动。钳头通过配位等作用与客体相连，使客体两部分沿单键发生相对转动。']
})

exhibit('types','四种晶体靠什么结合在一起','431',93,'离子晶体 金属晶体 共价晶体 分子晶体 构成微粒 氯化钠 铜 金刚石 冰',{m:3,k:1},({m,k})=>{
 const names=['氯化钠','铜','金刚石','冰'],type=['离子晶体','金属晶体','共价晶体','分子晶体'][m]
 let f=rect(4,5,430,310,ice,15)
 if(m<2){
  for(let j=0;j<3;j++)for(let i=0;i<4;i++){
   const x=64+i*96+(m&&j%2?18:0),y=73+j*87
   if(m===0){
    const pos=(i+j)%2===0
    f+=node(x,y,pos?'Na⁺':'Cl⁻',pos?blue:teal,pos?26:32,19)
   }else{
    f+=node(x,y,'+',amber,22,23)
    if(k)f+=node(x+32,y+32,'−',teal,12,18)
   }
  }
 }else if(m===2){
  for(const [x,y] of [[109,76],[327,76],[109,245],[327,245]]){
   if(k)f+=bond(x,y,217,160,1,teal,5)
   f+=node(x,y,'C',navy,25,23)
  }
  f+=node(217,160,'C',teal,27,24)
 }else{
  const water=(x,y,a)=>node(x,y,'O',rose,21,20)+join(2,j=>{
   const angle=a+(j?1.82:0),X=x+58*Math.cos(angle),Y=y+58*Math.sin(angle)
   return line(x+22*Math.cos(angle),y+22*Math.sin(angle),X,Y,gray,3)+node(X,Y,'H',gray,17,17)
  })
  f+=water(80,178,0)+water(217,178,0)+water(354,178,-1.1)
  if(k)f+=line(161,178,190,178,teal,4,'5 5')+line(298,178,327,178,teal,4,'5 5')
 }
 f+=text(599,41,'主要构成微粒',gray,20)+text(599,98,['Na⁺ 与 Cl⁻','金属阳离子和自由电子','C 原子','H₂O 分子'][m],navy,22,650)
 f+=text(599,172,'维系结构的主要作用',gray,20)+tag(599,235,329,k?['离子键','金属键','共价键','分子间作用力（以氢键为主）'][m]:'先据微粒判断',teal,mint,m===3?19:21)
 return [names[m]+'属于哪种晶体','只看局部关系，省略完整空间排列',f,[['样品',names[m]],['是否以分子为基本微粒',m===3?'是':'否'],['晶体类型',k?type:'待判断']],'冰的局部图中只选出两条氢键。金刚石只画一个中心碳的四个近邻。铜用正、负号区分金属阳离子和自由电子。',choice('m','选择样品',names,m,2)+choice('k','观察步骤',['先看微粒','再看作用'],k),'冰和金刚石都含共价键，为什么它们属于不同类型的晶体？','冰中的共价键连接成水分子，分子间主要通过氢键结合。金刚石的共价键把碳原子连接成三维网络，没有独立的小分子。']
})


exhibit('dimer','两个羧基如何相互形成氢键','524',89,'羧酸 羧基 氢键 二聚体 苯甲酸 乙酸 丙醇 沸点',{m:0,t:7},({m,t})=>{
 const shift=60-6*t,link=t>=8
 let f=rect(4,6,772,308,ice,14)
 for(let j=0;j<2;j++){
  const s=j?-1:1,x=390-s*(123+shift),Y=155
  f+=line(x,Y,x-76*s,Y,navy,3.5)
  if(m)f+=phenyl(x-132*s,Y,56)
  else f+=text(x-111*s,Y,j?'CH₃':'H₃C',navy,27,650)
  f+=bond(x,Y,x+53*s,Y-77*s,2,blue)+bond(x,Y,x+53*s,Y+77*s,1,teal)+bond(x+53*s,Y+77*s,x+107*s,Y+77*s,1,teal)
  f+=node(x,Y,'C',navy,21,22)+node(x+53*s,Y-77*s,'O',blue,21,21)+node(x+53*s,Y+77*s,'O',teal,21,21)+node(x+107*s,Y+77*s,'H',teal,16,18)
  if(link)f+=line(x+127*s,Y+77*s,390+s*(49+shift),Y+77*s,amber,4,'6 6')
 }
 f+=text(390,155,link?'两条氢键':'找两对 O 和 H',link?amber:gray,19,640)
 if(m)f+=text(390,285,'苯甲酸分子之间的羧基缔合',navy,21)
 else f+=text(390,285,'沸点　乙酸 118 ℃　　1-丙醇 97.4 ℃',navy,21,630)
 return [(m?'苯甲酸':'乙酸')+'的环状二聚体模型','橙色虚线表示氢键',f,[['羟基氢','提供氢键'],['羰基氧','接受氢键'],['两个羧基之间',link?'两条氢键':'逐渐靠近']],'用一对分子说明缔合的可能方式，未表示液体中各类缔合体的比例。苯甲酸晶体结构还可对照《物质结构与性质》第 107 页。',choice('m','选择羧酸',['乙酸','苯甲酸'],m)+dial('t','调整分子间距',t,0,10,link?'缔合示意':'靠近中',true),'乙酸和 1-丙醇的相对分子质量都是 60，为什么乙酸的沸点较高？','羧基中的羟基氢能与另一分子的羰基氧形成氢键。两个羧基可借两条氢键缔合，分子间吸引较强。汽化需要克服这些作用。']
})

exhibit('carboxyl','丙酸中两个位置的氢作用相同吗','524',91,'羧基 羧基氢 α氢 取代反应 还原反应 羧酸衍生物 酸性 丙酸',{m:0,t:1},({m,t})=>{
 const sel=['羧基氢','α-H','羧基羟基','整个羧基'][m],label=['电离','被氯原子取代','形成乙酯','还原成醇'][m]
 let f=rect(5,6,770,216,ice,14)
 const atoms=[[135,131,'CH₃'],[255,131,'C'],[255,62,'H'],[255,193,'H'],[389,131,'C'],[457,59,'O'],[473,187,'O'],[571,187,'H']]
 const mark=[[7],[2],[6,7],[4,5,6,7]][m]
 for(const [a,b] of [[0,1],[1,2],[1,3],[1,4],[4,5],[4,6],[6,7]])f+=bond(atoms[a][0],atoms[a][1],atoms[b][0],atoms[b][1],b===5?2:1,mark.includes(b)?amber:gray,3.4)
 for(const [i,[x,y,l]]of atoms.entries()){
  const c=mark.includes(i)?amber:l==='O'?teal:l==='H'?gray:navy
  f+=l==='CH₃'?tag(x,y,87,l,'white',navy,23):node(x,y,l,c,l==='H'?17:22,21)
 }
 f+=text(203,83,'α',navy,22,660)+text(655,77,sel,amber,22,680)+text(655,118,t?label:'预测变化',navy,20)
 f+=tag(390,270,686,t?['CH₃CH₂COO⁻　＋　H⁺','CH₃CHClCOOH','CH₃CH₂COOCH₂CH₃','CH₃CH₂CH₂OH'][m]:'先写出变化后的主要有机粒子',teal,mint,24)
 return ['从丙酸的结构找反应部位','橙色突出所考察的原子或基团',f,[['母体','丙酸'],['所选部位',sel],['变化',t?label:'待判断']],'产物栏只示意对应的结构变化，省略条件和副产物。羧基中的羰基和羟基会相互影响，不能把性质作简单相加。',choice('m','比较反应部位',['羧基氢','α-H','羧基羟基','整个羧基'],m,2)+choice('t','推断步骤',['找部位','看产物'],t),'羧基氢与 α-H 都有一定反应活性，为什么不能把两者都当作羧酸在水中电离出的 H⁺？','羧酸通常电离的是羧基中 O—H 的氢。α-H 连在与羧基碳相邻的碳上，可在适当条件下发生取代，与羧酸在水中的电离不同。']
})

exhibit('acyl','保留乙酰基，替换相连的基团','524',91,'酰基 羧酸衍生物 酯 酰胺 酰卤 酸酐 乙酰氯 乙酸酐',{m:2,t:1},({m,t})=>{
 const label=['羧酸','酯','酰胺','酰卤','酸酐'],names=['乙酸','乙酸甲酯','乙酰胺','乙酰氯','乙酸酐'],group=['OH','OCH₃','NH₂','Cl','OC(＝O)CH₃']
 let f=rect(25,24,297,260,mint,12)+rect(379,24,371,260,lilac,12)
 f+=text(174,56,'保持乙酰基',teal,22,680)+text(563,56,'比较相连的基团',purple,22,680)
 f+=text(98,209,'H₃C',teal,32,640)+bond(137,209,213,209,1,teal,4)+text(238,209,'C',teal,33,650)+bond(238,183,238,132,2,teal,4)+text(238,106,'O',teal,31,650)
 f+=line(268,209,404,209,navy,4)
 if(m===4){
  f+=text(428,209,'O',purple,31,630)+line(449,209,520,209,purple,4)+text(545,209,'C',purple,31,640)+bond(545,183,545,132,2,purple,3.6)+text(545,106,'O',purple,31,630)+line(571,209,635,209,purple,4)+text(684,209,'CH₃',purple,31,640)
 }else f+=text(415,209,group[m],purple,31,650,'start')
 return [t?names[m]+'中的酰基':'当前属于哪一类有机物？','对照第 91、92、96、97 页',f,[['保留部分','CH₃CO—'],['相连部分','—'+group[m]],['分类',t?label[m]:'待判断']],'用同一个乙酰基作结构比较。右边的原子或基团替代羧基中的羟基，可得到不同衍生物。图中连线表示连接关系。',choice('m','与乙酰基相连的部分',['羟基','甲氧基','氨基','氯原子','乙酰氧基'],m,3)+choice('t','辨认类别',['独立判断','核对名称'],t),'乙酰胺与有机胺都有含氮基团，为什么乙酰胺归为羧酸衍生物？','乙酰胺中氮原子直接连在酰基的羰基碳上。比较甲胺，氮直接连的是甲基。不能只看是否写有 —NH₂，还需看它与谁相连。']
})

exhibit('amide','乙酰胺水解后氮在哪里','524',97,'酰胺 乙酰胺 水解反应 羧酸盐 铵盐 氨 酸性 碱性',{k:0,t:1},({k,t})=>{
 const acid=k===0
 let f=rect(4,6,772,308,ice,14)+text(390,37,'乙酰胺中的 C—N 键',navy,21,640)
 f+=text(236,105,'CH₃C(＝O)',teal,29,660)+line(334,105,420,105,t?rose:gray,4,t?'6 5':'')+text(471,105,'NH₂',purple,29,660)
 if(t){
  f+=arrow(269,143,243,213,teal,3.4)+arrow(473,143,553,213,purple,3.4)
  f+=tag(215,254,324,acid?'CH₃COOH':'CH₃COO⁻',teal,mint,28)+tag(566,254,269,acid?'NH₄⁺':'NH₃',purple,lilac,28)
 }else f+=text(390,238,'先预测含碳和含氮的两部分各以什么形式存在',gray,22)
 return ['乙酰胺在'+(acid?'酸':'碱')+'性条件下水解',acid?'强酸中长时间加热':'强碱中长时间加热',f,[['原料中的氮','酰胺氮'],['碳骨架去向',t?acid?'乙酸':'乙酸根':'待判断'],['氮的去向',t?acid?'铵离子':'氨':'待判断']],'假定已充分水解，只表示主要产物的存在形式，省略反应物中的酸、碱、水和旁观离子。通常条件下酰胺比酯难水解。',choice('k','水解环境',['酸性','碱性'],k)+choice('t','追踪产物',['看反应物','看主要产物'],t),'为什么酸性条件中得到铵盐，碱性条件中得到羧酸盐？','酸性条件下含氮部分主要以 NH₄⁺ 存在，羧酸主要保留分子形式。碱性条件下羧酸失去质子成为羧酸根，含氮部分主要以 NH₃ 存在。']
})

exhibit('estername','从水解产物读出酯的名称','524',92,'酯的命名 甲酸乙酯 乙酸甲酯 苯甲酸甲酯 水解反应 同分异构体',{m:0,k:1,t:1},({m,k,t})=>{
 const acid=['甲酸','乙酸','苯甲酸'][m],alcohol=['甲醇','乙醇'][k],ester=acid+alcohol[0]+'酯'
 const R=['H','CH₃','C₆H₅'][m],S=['CH₃','CH₂CH₃'][k]
 let f=rect(4,5,772,310,ice,14)+rect(50,42,308,116,mint,13)+rect(380,42,347,116,lilac,13)
 f+=text(197,102,R+'C(＝O)',teal,30,660)+line(301,102,406,102,navy,4)+text(420,102,'O'+S,purple,30,660,'start')
 if(t){
  f+=arrow(186,163,186,197,teal,3)+arrow(557,163,557,197,purple,3)
  f+=tag(190,231,292,R+'COOH',teal,mint,25)+tag(554,231,328,['CH₃OH','CH₃CH₂OH'][k],purple,lilac,25)
  f+=text(190,284,acid,teal,21,670)+text(554,284,alcohol,purple,21,670)
 }else f+=text(390,238,'先从酰基判断酸，再从烃氧基判断醇',gray,22)
 return [t?ester:'判断这种酯的名称','按酸性水解对应的产物命名',f,[['来源之一',t?acid:'哪种酸'],['来源之二',t?alcohol:'哪种醇'],['酯的分子式',[['C₂H₄O₂','C₃H₆O₂'],['C₃H₆O₂','C₄H₈O₂'],['C₈H₈O₂','C₉H₁₀O₂']][m][k]]],'本图分子式按结构逐项计数。选取甲酸与乙醇的组合，再换成乙酸与甲醇，检查两次所得酯的连接顺序。',choice('m','左侧 R',['H','CH₃','C₆H₅'],m)+choice('k','右侧烃基',['甲基','乙基'],k)+choice('t','命名过程',['先判断','看水解产物'],t),'为什么甲酸乙酯和乙酸甲酯的名称不同，分子式却相同？','两者都含三个碳、六个氢和两个氧，分子式均为 C₃H₆O₂。酰基和醇残基中的碳数分配不同，属于构造异构体。']
})


// 524. Only compare instantaneous quotients. No rate constants or equilibrium yields are fitted here.
exhibit('esterbalance','改变浓度，酯化平衡如何移动','524',93,'乙酸 乙醇 酯化反应 可逆反应 乙酸乙酯 化学平衡 浓度 反应商',{m:0,t:4},({m,t})=>{
 const names=['乙酸','乙醇','乙酸乙酯','水'],mult=t/4,ratio=m<2?1/mult:mult,dir=Math.sign(1-ratio)
 const color=dir>0?teal:dir<0?purple:navy,base=[87,254,524,691]
 let g=rect(0,7,338,214,mint)+rect(440,7,338,214,lilac)
 for(const [i,x]of base.entries()){
  const c=i<2?teal:purple,v=i===m?mult:1
  g+=select('m',i,names[i],rect(x-72,15,144,196,'white',11,i===m?c:'none',3)+text(x,42,names[i],c,22)+rect(x-46,67,92,94,ice,4)+rect(x-46,161-47*v,92,47*v,c,4)+line(x-57,114,x+57,114,amber,2.8,'5 5')+text(x,185,v+' 倍',navy,21))
 }
 g+=text(390,111,'⇌',navy,45)
 if(dir)g+=arrow(dir>0?185:595,247,dir>0?595:185,247,color,5)
 else g+=text(390,247,'原平衡',navy,22)
 g+=text(390,289,`Q / K = ${m<2?'1 / '+mult:mult+' / 1'} ${dir>0?'<':dir<0?'>':'='} 1`,color,26)
 return ['乙酸 + 乙醇 ⇌ 乙酸乙酯 + 水','橙色虚线为各自的原平衡浓度',g,[['改变的组分',names[m]],['瞬时 Q / K',Number(ratio.toFixed(3))+''],['平衡移动',dir>0?'向酯化方向':dir<0?'向水解方向':'不移动']],'假设温度不变，四种组分在同一相中，仅改变一种组分的浓度。柱高按各自原值归一化。按理想模型判断方向，不能读出最终产量。',choice('m','选中一种组分',names,m,2)+dial('t','相对原浓度',t,1,8,mult+' 倍',true),'增大乙醇浓度与移走一部分水，为什么都能促进乙酸转化？','反应商的分子为酯和水的浓度之积，分母为酸和醇的浓度之积。两种变化都使 Q 小于 K，体系向生成酯的方向发生净反应。']
})

exhibit('reflux','冷凝下来的液体去了哪里','524',96,'回流 蒸馏 冷凝 乙酸乙酯 沸点 分离 提纯',{m:0,t:3},({m,t})=>{
 const cycle=m?[[100,207],[100,84],[306,84],[306,207]]:[[100,207],[100,84],[248,84],[248,207]]
 const len=cycle.slice(1).map(([x,y],i)=>Math.hypot(x-cycle[i][0],y-cycle[i][1])),total=len.reduce((a,b)=>a+b)
 let r=total*t/20,j=0;while(j<2&&r>len[j])r-=len[j++]
 const p=cycle[j],q=cycle[j+1],x=p[0]+r*(q[0]-p[0])/len[j],y=p[1]+r*(q[1]-p[1])/len[j]
 let g=rect(0,2,399,314,ice)+tag(174,248,m?144:302,'原体系',navy,'white',21)
 if(m)g=rect(0,2,399,314,ice)+tag(100,248,152,'原体系',navy,'white',21)+tag(306,248,152,'接收体系',teal,mint,21)
 const end=m?306:248
 g+=arrow(100,214,100,84,amber,5)+arrow(100,84,end,84,gray,5)+arrow(end,84,end,214,teal,5)+text(100,48,'蒸气',amber,21)+text(end,48,'液体',teal,21)+tag((100+end)/2,150,92,'冷凝',blue,'white')+circ(x,y,14,j===0?amber:j===2?teal:blue,'white',4)
 g+=text(592,30,'纯物质的沸点 / ℃',navy,22)
 ;[['乙酸乙酯',77.1],['乙醇',78.5],['乙酸',117.9]].forEach(([n,v],i)=>{const y=84+57*i;g+=text(423,y,n,i?navy:teal,20,600,'start')+rect(517,y-11,v*1.47,22,i?gray:teal,4)+text(758,y,v,navy,21,600,'end')})
 g+=tag(592,268,336,'酯和醇仅相差 1.4 ℃',amber,sand,22)
 return [m?'蒸馏时冷凝液另行收集':'回流时冷凝液回到原体系','左图为流向概念图',g,[['用途',m?'分离组分':'减少挥发损失'],['当前示踪物',j===0?'蒸气':j===2?'冷凝液':'正在冷凝'],['冷凝液去向',m?'接收体系':'原体系']],'沸点数据取自表 2-4-2。左图只追踪一小份物质的去向，装置结构见图 2-4-5 和图 2-4-6。',choice('m','对照两种过程',['回流','蒸馏'],m)+dial('t','沿流向追踪',t,0,20,Math.round(t*5)+'%',true),'乙酸乙酯的沸点最低，能否据此判断最初收集到的液体是纯酯？','不能。乙醇和乙酸乙酯的沸点很接近，多种物质都可能进入蒸气。回流减少挥发损失，蒸馏利用挥发性差异实现一定程度的分离。']
})

exhibit('harden','油脂硬化改变了哪一种键','524',94,'油脂 氢化 硬化 双键 油酸甘油酯 硬脂酸甘油酯 皂化',{t:1,m:0},({t,m})=>{
 let g=rect(0,0,776,320,ice)+rect(427,12,188,294,m?mint:'white')+text(508,35,'酯基',teal,21)+text(190,35,'每条烃链的中间片段',gray,20)
 for(let i=0;i<3;i++){
  const y=93+79*i,c=i<t?teal:amber
  g+=text(59,y,'⋯',gray,23)+line(77,y,102,y,navy,3)+text(145,y,i<t?'CH₂':'CH',c,26)+bond(188,y,238,y,i<t?1:2,c,4)+text(278,y,i<t?'CH₂':'CH',c,26)+line(322,y,353,y,navy,3)+text(378,y,'⋯',gray,23)
  g+=line(398,y,433,y,navy,3)+text(523,y,'C(=O)―O',teal,26)+line(603,y,646,y,navy,3)+text(691,y,i===1?'CH':'CH₂',navy,26)
  if(i>0)g+=line(691,y-55,691,y-23,navy)
 }
 return ['油酸甘油酯的三个碳碳双键','由教材完全加氢方程式作计数推演',g,[['每摩尔原料已耗 H₂',t+' mol'],['剩余 C=C 每分子',3-t+' 个'],['仍有的酯基', '3 个']],'只考虑烃链中 C=C 的加成。每条烃链共 17 个碳，首尾片段用省略号表示。中间图用于计数，实际部分氢化产物可能是混合物。',dial('t','已加氢的双键数',t,0,3,t+' 个',true)+choice('m','核对其他官能团',['观察双键','标出酯基'],m),'把三个碳碳双键全部加氢，所得油脂是否仍能皂化？','完全加氢得到硬脂酸甘油酯，每个烃基由 C₁₇H₃₃ 变为 C₁₇H₃₅，三个酯基仍存在，仍可发生碱性水解。']
})

exhibit('amine','苯胺接受质子后的电荷','524',97,'胺 苯胺 氨基 盐酸苯胺 铵盐 酸碱性',{m:0,t:0},({m,t})=>{
 const salt=(m+t)%2!==0
 let g=rect(0,2,460,316,ice)+phenyl(104,157,76)+line(180,157,266,157)+node(295,157,salt?'N⁺':'N',teal,28)
 for(const y of [63,251])g+=line(295,157+Math.sign(y-157)*28,295,y-Math.sign(y-157)*20)+node(295,y,'H',gray,20,19)
 if(salt)g+=line(323,157,381,157,amber)+node(401,157,'H',amber,20,19)+text(403,89,'Cl⁻',blue,25)
 else g+=circ(329,150,4,amber)+circ(329,164,4,amber)
 g+=text(619,45,m?'碱性环境':'酸性环境',navy,24)+tag(619,106,262,m?'C₆H₅NH₃⁺':'C₆H₅NH₂',purple,lilac,25)+arrow(618,140,618,195,teal)+text(655,165,m?'失 H⁺':'得 H⁺',amber,21,600,'start')+tag(619,236,262,t?(m?'C₆H₅NH₂':'C₆H₅NH₃⁺'):'？',teal,mint,25)
 return [salt?'盐酸苯胺中的两种离子':'苯胺中的氮有一对孤电子','橙色标记与质子得失有关的部位',g,[['图中氮的成键数',salt?'4':'3'],['含氮粒子的电荷',salt?'+1':'0'],['存在形式',salt?'铵盐':'游离胺']],'只比较两种主要形式。左图在铵盐状态下画出 Cl⁻，右图只追踪含氮粒子。实际各形式的比例与酸碱性有关。',choice('m','变化方向',['苯胺成盐','铵盐变胺'],m)+choice('t','追踪含氮粒子',['变化前','变化后'],t),'苯胺和乙酰胺都写有 NH₂，为什么不能都用胺的碱性来解释？','苯胺的氮可用孤电子对与质子结合。乙酰胺中氮直接连着羰基碳，孤电子对发生离域，氮接受质子的能力很弱。']
})


exhibit('fold','肽链上的四个结构层次','524',100,'蛋白质 一级结构 二级结构 三级结构 四级结构 多肽 α-螺旋 β-折叠 氢键',{m:1,k:0},({m,k})=>{
 const chain=(x,y,s,c)=>`<g transform="translate(${x} ${y}) scale(${s})">`+
  path('M-68 43 C-124 3 -26 -80 37 -30 S4 73 -20 56 S-14 -92 68 -52 S-3 48 6 2 S43 -16 67 32',c,15)+
  path('M-60.125 -27.25 C-34.75 -46.75 5.5 -55 37 -30 C68.5 -5 60.25 20.75 41.125 38.125','white',21)+
  path('M-60.125 -27.25 C-34.75 -46.75 5.5 -55 37 -30 C68.5 -5 60.25 20.75 41.125 38.125',c,15)+circ(-68,43,10,'white',c,5)+circ(67,32,10,c)+'</g>'
 const n=['一级结构','二级结构','三级结构','四级结构'],labels=[['氨基酸残基的顺序','从一端依次读取','肽键'],['肽链中规则的局部构象',k?'β-折叠':'α-螺旋',k?'相邻肽段间的氢键':'同一肽链内的氢键'],['单条肽链的整体构象','多段局部结构进一步卷曲','氢键、二硫键等'],['多条肽链的空间组合',k?'含不同种亚基':'相同亚基组合','亚基间相互作用']][m]
 let g=rect(0,4,474,312,ice)+text(632,64,n[m],navy,28)+tag(632,133,282,labels[0],teal,mint,20)+text(632,197,labels[1],navy,19)+text(632,256,labels[2],purple,22)
 if(m===0){
  const a=['甲','乙','丙',k?'甲':'乙','丙','丁'],c=[teal,blue,purple,amber]
  g+=line(52,150,419,150,navy,6)+join(a.length,i=>node(52+i*73.5,150,a[i],c['甲乙丙丁'.indexOf(a[i])],27))+text(235,65,'肽链的一小段',gray,21)+arrow(49,222,418,222,gray)+text(235,264,'残基顺序',navy,21)
 }else if(m===1&&!k){
  const pt=i=>[34+i*4.5,152+78*Math.sin(i*Math.PI/10)]
  g+=join(3,i=>line(56+90*i,226,146+90*i,226,amber,3.5,'6 7')+line(101+90*i,74,191+90*i,74,amber,3.5,'6 7'))
  g+=join(90,i=>line(...pt(i),...pt(i+1),Math.cos((i+.5)*Math.PI/10)>0?teal:'#82b5af',14))
  g+=text(237,278,'虚线代表氢键',amber,20)
 }else if(m===1){
  g+=join(3,j=>join(6,i=>line(63+66*i,55+j*65,63+66*i,119+j*65,amber,3,'5 6')))
  g+=join(4,j=>join(12,i=>line(35+33*i,55+j*65+(i%2?9:-9),35+33*(i+1),55+j*65+(i%2?-9:9),j%2?blue:teal,12)))
  g+=text(237,293,'虚线代表氢键',amber,19)
 }else if(m===2)g+=chain(231,151,1.86,teal)+(k?circ(104,231,32,'none',amber,4)+circ(355,211,32,'none',amber,4)+tag(236,287,279,'一条肽链，两个末端',teal,'white'):text(231,275,'○ 与 ● 标出两个末端',gray,19))
 else g+=join(4,i=>chain(124+i%2*216,89+Math.floor(i/2)*142,1.03,k&&i%2?purple:teal))
 return [n[m]+'关注什么','据图 2-4-9 绘制的层次示意',g,[['考察范围',['残基序列','局部','整条肽链','多个亚基'][m]],['示意对象',[k?'序列乙':'序列甲',k?'β-折叠':'α-螺旋','单条肽链',k?'非均一':'均一'][m]],['图中肽链',[ '一小段','局部片段','1 条','4 条'][m]]],'丝带代表肽链，仅用于区分层次。图中不同层次分别举例，各图不构成实际的折叠路径。只有含多个亚基的蛋白质才有四级结构。',choice('m','从哪个层次观察',n,m,2)+choice('k','切换示例',[['序列甲','序列乙'],['α-螺旋','β-折叠'],['看形状','数末端'],['同种亚基','两种亚基']][m],k),'一条肽链中同时存在螺旋和折叠，是否说明它已经具有四级结构？','螺旋和折叠是局部构象，均属二级结构。判断四级结构要看是否有多个亚基按一定方式组合，不能按局部构象的种数推断。']
})

exhibit('substrate','相同分子式能否被同一种酶识别','524',100,'酶 专一性 麦芽糖 蔗糖 水解 葡萄糖 果糖',{m:0,k:1,t:3},({m,k,t})=>{
 const match=m===k,done=match&&t===10,names=['麦芽糖','蔗糖']
 const unit=(x,y,u,outlined=false)=>{const c=u?purple:teal;return (u?path(`M${x} ${y-36} L${x+38} ${y+31} H${x-38}Z`,c,3,outlined?'white':lilac):rect(x-35,y-35,70,70,outlined?'white':mint,9,c,3))+(outlined?'':text(x,y+(u?11:0),u?'果':'葡',c,22))}
 const y=52+Math.min(t,7)*(match?18.5:3),sep=done?94:44
 let g=rect(0,3,401,314,ice)+rect(55,130,290,137,navy,51)+unit(156,180,0,true)+unit(244,180,k,true)+text(200,239,names[k]+'酶','white',20)
 if(!done)g+=line(156,y,244,y,navy,4)
 g+=unit(200-sep,done?59:y,0)+unit(200+sep,done?59:y,m)+text(200,292,'图形表示识别关系',gray,18)
 g+=text(599,47,names[m]+'　C₁₂H₂₂O₁₁',navy,24)+tag(599,120,321,t>=7?(match?'此处能催化水解':'此处不催化水解'):'能识别吗？',match?teal:amber,match?mint:sand,22)
 if(done)g+=text(599,196,'水解产物',gray,20)+text(599,247,m?'葡萄糖 + 果糖':'葡萄糖 + 葡萄糖',navy,25)
 else g+=text(599,204,'葡　表示葡萄糖单元',teal,21)+text(599,248,'果　表示果糖单元',purple,21)
 return ['两种二糖的水解对照','在教材所举的两个例子中比较',g,[['待识别的二糖',names[m]],['催化剂',names[k]+'酶'],['本模型的结论',t<7?'待判断':match?'匹配':'不匹配']],'依据图形区分两种二糖的结构单元。省略糖苷键的详细连接方式和参与反应的水，图形不代表分子外形和酶的实际构象。',choice('m','选二糖',names,m)+choice('k','选催化剂',['麦芽糖酶','蔗糖酶'],k)+dial('t','识别示意',t,0,10,t<7?'接近':t<10?'比较':'结果',true),'麦芽糖和蔗糖分子式相同，水解产物的种类为何不同？','麦芽糖水解得到葡萄糖，蔗糖水解得到葡萄糖和果糖。二糖中的结构单元及连接方式不同，酶对所催化的反应有选择性。']
})


// 532. Solubility: schematic molecule counts, not a measured curve.
exhibit('recrystal','溶解度的变化怎样影响重结晶','532',127,'重结晶 分离 提纯 溶解度 溶剂 杂质',{k:0,m:0,t:5},({k,m,t})=>{
 const a=Math.floor(t*(k?4:20)/10),b=m&&t>=8?1:0,h=27.5
 let g=rect(0,0,421,319,ice)
 for(let i=0;i<24;i++){
  const c=i<a,x=c?122+i%6*h:44+i%8*47+(Math.floor(i/8)%2)*10,y=c?276-Math.floor(i/6)*h:50+Math.floor(i/8)*47+(3*i%7)*3
  g+=c?rect(x-11,y-11,22,22,teal,3):circ(x,y,11,teal)
 }
 g+=node(b?303:369,b?278:216,'杂',amber,16,17)+text(41,246,'析出',gray,18,600,'start')
 g+=text(608,28,'目标物在溶剂中的分配',navy,21)
 ;[['溶液中',24-a,blue],['晶体中',a,teal]].forEach(([n,v,c],i)=>{const y=89+i*62;g+=text(443,y,n,c,20,500,'start')+rect(525,y-12,184,24,ice,5)+rect(525,y-12,184*v/24,24,c,5)+text(755,y,v,c,23,600,'end')})
 g+=tag(601,221,326,b?'另有杂质同时析出':'杂质仍留在溶液中',b?amber:teal,b?sand:mint,20)+text(601,282,'图符个数表示相对量',gray,19)
 return ['从热的澄清溶液开始降温','同样的起始用量，不同的溶解度变化',g,[['目标物起始量','24 份'],['目标物析出',a+' 份'],['析出物中有杂质',a+b?b?'有':'无':'尚未析出']],'理论模型假定每个温度下都已达到溶解平衡。圆形和方形分别表示溶解和析出的目标物。杂质按是否同时析出作定性比较。',choice('k','降温时目标物的溶解度',['明显降低','略有降低'],k)+choice('m','杂质在低温下',['易溶','也会析出'],m)+dial('t','降温进程',t,0,10,t===10?'较冷':t?'降温中':'较热',true),'析出的固体越多，就说明重结晶的提纯效果越好吗？','不一定。目标物遇冷溶解度显著降低时回收量较大。如果杂质也同时析出，固体的总量增加，纯度却可能下降。']
})

exhibit('gravimetry','由测得的物质反推元素含量','532',128,'元素分析 氮元素 卤素 氮气 卤化银 质量分数 定量分析',{m:0,t:3},({m,t})=>{
 const names=['N','Cl','Br','I'],elements=[14,35.5,80,127],sym=names[m],product=m?'Ag'+sym:'N₂',y=m?1:2
 const amount=t*y,prodmass=(m?108+elements[m]:28)*t,mass=amount*elements[m]
 let g=rect(2,4,355,312,ice)+text(179,38,'可测物质中的组成',navy,22)+text(179,78,t+' mmol '+product,teal,24)
 for(let i=0;i<t;i++){const x=103+i%2*154,Y=134+Math.floor(i/2)*64;g+=rect(x-56,Y-24,112,48,'white',20)+node(x-29,Y,m?'Ag':'N',m?gray:teal,22,20)+node(x+29,Y,sym,teal,22,20)}
 g+=arrow(375,157,424,157)
 g+=text(603,38,'按原子守恒换算',navy,22)+tag(603,98,320,m?`m(${product}) = ${prodmass} mg`:`V(N₂) = ${(22.4*t).toFixed(1)} mL`,blue,ice,23)+tag(603,170,320,`n(${sym}) = ${t} × ${y} mmol`,teal,mint,23)+text(603,247,`m(${sym}) = ${amount} × ${elements[m]} mg`,teal,23)
 return [m?'一个卤化银化学式单位含一个卤素原子':'一个氮分子含两个氮原子','按图 3-2-2 比较计量关系',g,[['测得的物质',product],['样品中 '+sym+' 的物质的量',amount+' mmol'],['样品中 '+sym+' 的质量',mass+' mg']],'假定待测元素完全转化。用整数份额作计算练习，图符代表计量关系。N₂ 按标准状况 22.4 L/mol 计算，Ag 的相对原子质量取 108。',choice('m','分析哪一种元素',names,m)+dial('t','可测物质的量',t,1,6,t+' mmol',true),'测出同样物质的量的 N₂ 与 AgCl，反推氮原子和氯原子的数目相同吗？','每 1 mmol N₂ 对应 2 mmol 氮原子，每 1 mmol AgCl 只对应 1 mmol 氯原子。再乘相应原子的摩尔质量，除以样品质量，就能求质量分数。']
})

exhibit('evidence','三种候选结构与四组氢谱信号','532',138,'结构式 同分异构体 相对分子质量 红外光谱 核磁共振氢谱 化学位移 丙醇',{t:1,k:0},({t,k})=>{
 const rows=[['CH₃CH₂CH₂OH','1-丙醇','2、1、2、3'],['(CH₃)₂CHOH','2-丙醇','6、1、1'],['CH₃CH₂OCH₃','甲乙醚','3、2、3']]
 const remain=t===0?3:t===1?2:1
 let g=rect(0,3,372,314,ice)+text(186,32,'题给证据',navy,21)+text(186,78,'相对分子质量 60',blue,23)+text(186,126,t>=1?'C—H、O—H、C—O':'待查红外吸收',t?teal:gray,21)
 if(t>=2){
  const at=a=>339-76*a
  g+=line(35,253,339,253,gray,2)+join(5,i=>line(at(i),253,at(i),259,gray,2)+text(at(i),276,i,gray,17))+text(187,302,'化学位移 / ppm',gray,17)
  for(const [pos,n]of [[3.5,2],[2,1],[1.5,2],[1,3]]){
   g+=rect(at(pos)-7,253-n*23,14,n*23,teal,2)+text(at(pos),236-n*23,n,teal,19)
  }
 }else g+=tag(186,213,274,'待查氢谱',gray,'white')
 for(const [i,[s]]of rows.entries()){
  const c=i<remain?teal:gray,y=41+65*i
  g+=select('k',i,s,rect(394,y-27,382,54,i<remain?mint:ice,9,i===k?c:'none',2.5)+text(510,y,s,c,21)+text(708,y,i<remain?'保留':'排除',c,20))
 }
 g+=text(585,230,rows[k][1]+' 各组等效氢的个数',gray,19)+text(585,275,t>=2?rows[k][2]:'？',navy,22)
 return ['从三种 C₃H₈O 构造中筛选','第 6 题 · 点击右侧候选式逐个检查',g,[['现有证据',['质谱','再加红外','再加氢谱'][t]],['剩余候选',remain+' 种'],['检查的候选',k<remain?'符合':'不符']],'左图按题图近似定位，柱高表示积分比，略去峰的裂分。右侧只比较各组氢的数目，不按化学位移顺序排序。羟基氢按题给谱图计。',dial('t','累积证据',t,0,2,['质谱','红外','氢谱'][t],true)+choice('k','对照结构',['1-丙醇','2-丙醇','甲乙醚'],k),'只凭相对分子质量和羟基吸收能否在两种丙醇之间作出选择？','不能。两种醇的相对分子质量都是 60，都含有羟基。2-丙醇中的两个甲基等效，给出一组共 6 个氢的信号，与题图的四组信号不符。']
})

exhibit('combustion','两套分析数据是否相互独立','532',138,'燃烧分析法 不完全燃烧 一氧化碳 实验式 元素组成 守恒',{k:0,t:2},({k,t})=>{
 const rows=k?[['总增重 5.6 g','m(H₂O) + m(CO₂)','总量'],['CuO 管减重 0.64 g','0.64 ÷ 16 = 0.04','n(CO)'],['CaCO₃ 4.0 g','4.0 ÷ 100 = 0.04','n(CO)']]:[['吸水增重 2.52 g','2.52 ÷ 18 × 2 = 0.28','n(H)'],['吸收 CO₂ 1.32 g','1.32 ÷ 44 = 0.03','n₁(C)'],['CO 生成 CO₂ 1.76 g','1.76 ÷ 44 = 0.04','n₂(C)']]
 let g=text(130,30,'测量结果',gray,20)+text(431,30,'由读数换算',gray,20)+text(694,30,'对象',gray,20)
 for(const [i,[n,eq,target]]of rows.entries()){
  let y=79+59*i,c=k&&i>0?amber:teal
  g+=rect(4,y-25,772,50,t>i?(k&&i>0?sand:mint):ice)+text(130,y,n,navy,20)+text(431,y,t>i?eq:'？',c,21)+text(693,y,t>i?target:'待分析',c,22)
 }
 g+=text(390,277,t<3?'分别给出碳和氢的物质的量，还是多次测量同一产物？':k?'第二、三行都反映同一份 CO 的量':'n(C) ∶ n(H) = (0.03 + 0.04) ∶ 0.28 = 1 ∶ 4',k?amber:teal,22)
 return ['测得三项数据，能求实验式吗','第 7 题 · 物质的量以 mol 计',g,[['分析方案',k?'乙':'甲'],['独立的读数关系',k?Math.min(2,t)+' 个':t+' 个'],['由这组读数求实验式',t<3?'待分析':k?'信息不足':'CH₄']],'只分析题目给出的质量变化。n₁(C)、n₂(C) 分别来自原燃烧产物中的 CO₂ 和 CO。乙方案按碱石灰同时吸收水和二氧化碳处理。',choice('k','选用题中数据',['甲方案','乙方案'],k)+dial('t','分析读数',t,0,3,t+' / 3',true),'乙方案中，CuO 减少的质量与最后生成的 CaCO₃ 质量为什么不能分开计算碳和氢？','CO 转化为 CO₂ 时带走 CuO 中的氧，而这份 CO₂ 又用于生成 CaCO₃。两者给出同一份 CO 的量。首次增重只给出水和 CO₂ 的总质量。']
})

exhibit('hexene','由燃烧数据和断裂产物定位双键','532',138,'分子式 燃烧分析法 氧化 双键 己烯 丙酸 同分异构体',{m:0,t:1},({m,t})=>{
 let g=rect(1,1,777,95,ice)+text(390,27,'样品 6.51 g　　CO₂ 20.47 g　　H₂O 8.36 g　　相对分子质量 84',navy,20)
 g+=text(390,69,t?'n(C) ≈ 0.465 mol　　n(H) ≈ 0.929 mol　　最简比 1 ∶ 2':'由燃烧产物推断碳、氢两种元素的质量',teal,21)
 const x=i=>72+128*i
 if(t>=2){
  for(let i=0;i<5;i++)g+=bond(x(i)+35,168,x(i+1)-35,168,i===m?2:1,i===m?amber:navy)
  for(let i=0;i<6;i++)g+=text(x(i),168,i===m||i===m+1?i?'CH':'CH₂':i===0||i===5?'CH₃':'CH₂',i===m||i===m+1?amber:navy,24)
  if(t>=3){
   let cut=x(m)+64
   g+=line(cut,116,cut,219,rose,3,'5 6')
   g+=tag(cut/2,266,cut-22,['CO₂','乙酸','丙酸'][m],teal,mint,22)+tag(390+cut/2,266,758-cut,['戊酸','丁酸','丙酸'][m],purple,lilac,22)
  }else g+=text(390,267,'若氧化产物只有丙酸，双键能在哪两碳之间？',teal,22)
 }else g+=text(390,160,t?'实验式 CH₂　　84 ÷ 14 = 6':'先由 CO₂、H₂O 各自的量算出碳和氢的量',teal,25)+text(390,242,t?'分子式 C₆H₁₂　　不饱和度为 1':'题给现象进一步提示存在 C=C',gray,22)
 return ['六个碳要怎样分成两段','第 8 题 · 只比较直链单烯烃',g,[['实验式',t?'CH₂':'待求'],['分子式',t?'C₆H₁₂':'待求'],['只生成丙酸',t<3?['1-己烯？','2-己烯？','3-己烯？'][m]:m===2?'符合':'不符']],'产物中 C、H 的质量和约 6.51 g，支持样品仅含碳、氢。强氧化断裂时末端 CH₂ 氧化为 CO₂。这些证据不能区分顺反构型。',dial('t','分步推断',t,0,3,['题设','分子式','比较位置','断裂产物'][t],true)+choice('m','假设双键位置',['1-己烯','2-己烯','3-己烯'],m),'题中为什么只得到丙酸就能排除支链以及双键偏向一端的结构？','丙酸含三个碳。两段都生成丙酸，说明双键每端都连一个氢和一个乙基，拼回双键便是 CH₃CH₂CH=CHCH₂CH₃。']
})


// 533. Count structural units, not covalent bonds or atoms, in these finite chain models.
exhibit('graft','接枝、断链和侧基变化如何区分','533',142,'接枝 降解 聚合度 高分子化学反应 高抗冲聚苯乙烯 侧基',{m:0,t:2},({m,t})=>{
 const N=12,parts=m===1?t+1:1,added=m===0?t*3:0
 let g=rect(1,2,777,316,ice)+text(390,35,['蓝色支链连接到绿色主链上','标出被切断的主链连接','标记发生变化的侧基'][m],navy,21)
 const x=i=>59+i*60,y=i=>m===1?155+((Math.floor(i/3)%2)&&i<3*t||i>=3*t&&t%2?20:-20):m===0?209:167
 for(let i=0;i<N;i++){
  if(i&&m===1&&i%3===0&&i<=3*t)g+=line(x(i)-30,95,x(i)-30,210,rose,3,'6 6')
  else if(i)g+=line(x(i-1),y(i-1),x(i),y(i),teal,6)
  if(m===0&&i%3===1&&(i-1)/3<t)g+=join(3,j=>line(x(i),y(i)-j*43,x(i),y(i)-(j+1)*43,blue,5)+circ(x(i),y(i)-(j+1)*43,14,blue))
  if(m===2){
   const c=i%3===1&&(i-1)/3<t?amber:gray
   g+=line(x(i),y(i),x(i),y(i)-62,c,4)+rect(x(i)-13,y(i)-75,26,26,c,6)
  }
  g+=circ(x(i),y(i),17,teal)
 }
 const counts=m===1?[...Array(t).fill(3),N-3*t]:[N+added]
 g+=text(390,271,'各条独立分子的结构单元数　'+counts.join('、'),navy,23)
 return [['接枝改变一个分子的大小','降解使原来的一条链分开','侧基变化保留原来的主链'][m],'每个圆点代表一个结构单元',g,[['原分子聚合度','12'],['变化后分子数',parts+' 个'],['数均聚合度',Number(((N+added)/parts).toFixed(1))+'']],'示意有限链。接枝时每次增添含三个单元的支链，断链时不丢失原单元。数均聚合度按结构单元总数除以该组分子数计算。',choice('m','高分子变化类型',['接枝','断链','改侧基'],m)+dial('t','图中变化次数',t,0,3,t+' 次',true),'切断一条主链的三个位置后，图中的结构单元总数为什么没有减少？','断链使这些单元分属更多分子，图中的结构单元总数仍是 12。接枝会增加相连的结构单元，单纯改侧基则保留原聚合度。']
})

exhibit('resin','由塑料标识追溯单体','533',144,'塑料标识 树脂 单体 聚乙烯 聚丙烯 聚酯 聚氯乙烯 聚苯乙烯',{m:1,k:0},({m,k})=>{
 const items=[['PET','聚对苯二甲酸乙二醇酯','—OCH₂CH₂OCOC₆H₄CO—','乙二醇、对苯二甲酸'],['HDPE','高密度聚乙烯','—CH₂—CH₂—','乙烯'],['PVC','聚氯乙烯','—CH₂—CHCl—','氯乙烯'],['LDPE','低密度聚乙烯','—CH₂—CH₂—','乙烯'],['PP','聚丙烯','—CH₂—CH(CH₃)—','丙烯'],['PS','聚苯乙烯','—CH₂—CH(C₆H₅)—','苯乙烯'],['Others','其他塑料','代码未指定唯一的链节','不能唯一确定']]
 const [code,name,unit,origin]=items[m]
 let g=join(7,i=>select('m',i,items[i][0],rect(8+110*i,8,104,56,m===i?teal:ice)+text(60+110*i,36,items[i][0],m===i?'white':navy,21)))
 g+=path('M155 88 L46 261 H264 Z',teal,7,mint)+text(155,198,m+1,teal,63,700)+text(155,292,'材料代码示意',gray,18)
 g+=text(533,118,name,navy,25)+tag(533,190,470,unit,teal,mint,24)+text(533,264,k?origin:'对应哪种单体？',k?purple:gray,23)
 return ['塑料标识中的 1 至 7','对照表 3-3-1，点选英文简称',g,[['标识代码',String(m+1)],['英文简称',code],['聚合类型',!k?'待判断':m===6?'无法确定':m?'加聚':'可用缩聚']],'链节为简写，PET 中苯环为对位连接。标识主要用于识别材料种类。耐热性、使用限制和回收条件还应核对具体产品说明。',choice('m','按标识代码选择',['1','2','3','4','5','6','7'],m,4)+choice('k','从链节推断',['先判断','查看单体'],k),'2 号和 4 号对应同一种单体，为什么还能分成不同材料？','两者的单体都是乙烯。聚乙烯分子链的支化程度等因素会影响堆积与密度。加工方式、助剂也会影响制品的性能。']
})

exhibit('monomer','从加聚物的主链还原单体','533',149,'加聚反应 单体 链节 共轭双键 氯丁橡胶 聚异戊二烯 聚丙烯腈 有机玻璃',{m:0,t:1},({m,t})=>{
 const rows=[['氯丁橡胶','氯丁二烯','Cl'],['聚异戊二烯','异戊二烯','CH₃'],['聚丙烯腈','丙烯腈','C≡N'],['聚甲基丙烯酸甲酯','甲基丙烯酸甲酯','COOCH₃']]
 const [name,mono,side]=rows[m],diene=m<2,x=diene?[155,312,468,625]:[286,494],n=x.length
 const segment=(y,v)=>{
  let s=''
  for(let i=0;i<n;i++){
   const c=i===1?m===2?'CH':'C':i===2?'CH':'CH₂'
   s+=text(x[i],y,c,navy,25)
   if(i)s+=bond(x[i-1]+37,y,x[i]-37,y,diene?(i===2?2-v:1+v):1+v,v?teal:navy,3.5)
  }
  s+=line(x[1],y+20,x[1],y+44,purple)+text(x[1]-7,y+62,side,purple,22,600,'start')
  if(m===3)s+=line(x[1],y-17,x[1],y-34,purple)+text(x[1],y-53,'CH₃',purple,22)
  if(!v)for(const j of [1,-1]){
   const a=j===1?x[n-1]:x[0]
   s+=line(a+j*38,y,a+j*99,y,t?rose:navy,3,t?'6 6':'')+text(a+j*123,y,'⋯',gray,21)
  }
  return s
 }
 let g=rect(0,2,778,148,ice)+segment(79,0)
 if(t===2)g+=segment(237,1)
 else g+=text(391,230,t?(diene?'把中间双键改为单键，同时在两端恢复双键':'在主链两个碳之间恢复双键'):'先找出由一个单体贡献的主链碳原子',teal,23)
 const ask=['为什么氯丁橡胶不能直接在保留的双键两侧各再加一个双键？','怎样把聚异戊二烯的甲基放回单体的正确位置？','丙烯腈中的碳氮三键也要改变吗？','反推有机玻璃的单体时，酯基中的羰基如何处理？'][m]
 const answer=[
  '氯丁二烯含氯，属于卤代烃。还原两个共轭双键时，中间双键变成单键，两侧单键各变为双键，才能符合碳的成键数。',
  '异戊二烯有四个主链碳和一个甲基。保持甲基连在2号碳，把中间双键改成单键，在两端恢复双键，得到 CH₂=C(CH₃)CH=CH₂。',
  '保留侧基中的 C≡N。在链节的两个主链碳之间恢复一条双键，得到丙烯腈 CH₂=CH—C≡N。',
  '保留 —COOCH₃ 和 —CH₃ 两个侧基，酯基中的 C=O 不变。恢复两个主链碳之间的 C=C，得到 CH₂=C(CH₃)COOCH₃。'
 ][m]
 const legend=t?'红色虚线标出与相邻链节的连接。':'省略号表示主链继续延伸。'
 const caption=legend+(diene?'按 1,4-加聚反推。只画原子连接，不区分顺反。':m===2?'这里以聚丙烯腈为例，实际腈纶也可以是共聚物。':'观察甲基和酯基连接在哪个主链碳上。')
 return [name+'的链节与单体','上方为链节，紫色为侧基',g,[['每个链节的主链碳',n+' 个'],['单体',t===2?mono:'待核对'],['单体中的 C=C',t===2?(diene?'2 个':'1 个'):'待判断']],caption,
  choice('m','选择高分子',['氯丁橡胶','聚异戊二烯','腈纶','有机玻璃'],m,2)+dial('t','反推单体',t,0,2,['观察链节','标出边界','核对单体'][t],true),ask,answer]
})

exhibit('alternating','两种单体的交替排列','533',150,'共聚反应 交替排列 苯乙烯 丙烯腈 结构单元 聚合度 链节',{t:3,m:0},({t,m})=>{
 const colors=[teal,purple],bgs=[mint,lilac],sides=['C₆H₅','N≡C'],width=(746-10)/t,x=i=>24+i*width
 let g=join(2,i=>tag(191+398*i,41,355,['A　CH₂=CH—C₆H₅','B　CH₂=CH—C≡N'][i],colors[i],bgs[i],24))
 g+=line(21,177,760,177,navy,3)
 for(let i=0;i<t;i++){
  if(m===1)g+=rect(x(i)+3,106,width-7,173,'none',12,amber,3)
  for(let j=0;j<2;j++){
   const X=x(i)+(j+.5)*width/2
   if(m===0)g+=rect(X-width/4+7,113,width/2-14,159,'none',12,colors[j],2.5)
   g+=text(X,137,j?'B':'A',colors[j],20)+rect(X-50,155,100,44,bgs[j],10)+text(X,177,'CH₂—CH',colors[j],20)+line(X+24,199,X+24,218,colors[j],3)+tag(X+(j?10:16),240,67,sides[j],colors[j],bgs[j],19)
  }
 }
 g+=text(390,302,m?'一个橙色框对应一个链节':'一个有色框对应一个结构单元',m?amber:gray,19)
 return ['交替共聚链中的 A 和 B','第 5 题 · 两种单体交替连接',g,[['A 与 B 的数目',t+' 与 '+t],['图示结构单元',2*t+' 个'],['图示链节',t+' 个']],'只画交替聚合物中的一段。按教材定义，结构单元与单体一一对应，链节是使组成和结构都重复的最小单位。',dial('t','显示 AB 组合',t,1,3,t+' 组',true)+choice('m','按哪种单位划分',['结构单元','链节'],m),'两种不同的小分子一起参与聚合，是否就一定发生了缩聚？','判断时应看成键变化及有无小分子生成。本例中两种单体的双键都参加加成，没有脱去小分子，属于加聚反应。']
})

exhibit('lactate','聚乳酸断链后生成多少片段','533',147,'聚乳酸 酯基 水解 降解 缩聚反应 生物可降解型 聚合度',{t:1,k:0},({t,k})=>{
 const n=6,x=i=>70+i*128
 let g=rect(0,3,779,109,ice)+text(390,28,'聚乳酸主链中的一处酯键',gray,19)
 g+=text(217,76,k?'⋯CH(CH₃)—C(=O)OH':'⋯CH(CH₃)—C(=O)',teal,24)+text(558,76,k?'HO—CH(CH₃)⋯':'O—CH(CH₃)⋯',purple,24)
 if(!k)g+=line(336,76,470,76,rose,4)
 else g+=text(391,76,'+',navy,25)
 for(let i=0;i<n;i++){
  const y=202+(i<t&&i%2===1||i>=t&&t%2===1?17:-17)
  if(i&&i>t)g+=line(x(i)-101,y,x(i)-27,y,teal,6)
  if(i&&i<=t)g+=line(x(i)-64,144,x(i)-64,252,rose,3,'5 6')
  g+=node(x(i),y,i+1,teal,27)
 }
 g+=text(390,286,t===5?'全部水解得到 6 个乳酸分子':'每个圆点代表一个来自乳酸的结构单元',navy,21)
 return ['一条含六个结构单元的聚乳酸短链','上图观察局部，下图独立计数',g,[['已水解的酯键',t+' 个'],['消耗水分子',t+' 个'],['独立片段或分子',t+1+' 个']],'按单条直链的理想水解计数，红色虚线表示断开的位置，端基省略。教材把聚乳酸列为可降解医用材料，实际降解速度与多种因素有关。',choice('k','观察局部连接',['水解前','水解后'],k)+dial('t','依次断开酯键',t,0,5,t+' / 5',true),'六个乳酸分子缩聚成一条直链，脱水分子数为什么是五而不是六？','每形成一个酯键，两个原本独立的片段连成一个，脱去一分子水。六个单体连成一条直链只需五处连接，完全水解恰好消耗五分子水。']
})


// 52P. The textbook contrasts A and B. In A the extra oxygen is an ether oxygen.
exhibit('modify','比较三种改性分子的连接方式','52P',107,'医用胶 结构修饰 醚键 酯基 降解性 交联 氰基',{m:1,t:1},({m,t})=>{
 const names=['正丁酯','改性 A','改性 B','改性 C']
 const side=['CH₂CH₂CH₂CH₃','CH₂CH₂OCH₃','CH(CH₃)COOC₄H₉','R'][m],core=m===3?'CH₃CH=CHCH=C(CN)COO':'CH₂=C(CN)COO'
 const desc=['正丁基','侧链另含醚键','侧链另含酯基','含两个共轭的 C=C'][m]
 const v=[1,1,1,2][m],e=[1,1,2,1][m]
 let g=rect(0,0,778,316,ice)+text(390,34,'正丁酯参照物',gray,21)+text(390,86,'CH₂=C(CN)COOCH₂CH₂CH₂CH₃',navy,27)+tag(390,143,162,'结构对照',teal,mint,20)
 g+=`<text x="390" y="205" font-size="27" font-weight="620" text-anchor="middle" dy=".34em"><tspan fill="${m===3?purple:teal}">${core}</tspan><tspan fill="${m===3?teal:purple}">${side}</tspan></text>`
 g+=tag(390,274,538,t?desc:'与参照物逐段比较',purple,lilac,21)
 return [m?'图 2-5-3 中的'+names[m]:'正丁酯参照物（第 105 页）','C 中的 R 按普通饱和烷基计',g,[['碳碳双键',t?v+' 个':'？'],['酯基',t?e+' 个':'？'],['醚键',t?(m===1?'1 个':'0 个'):'？']],'仅依据图示结构辨认。A 中新增的是醚键，B 中新增的是酯基。不能把醚键直接当作易水解的酯基，材料的实际降解性仍需数据验证。',choice('m','对照图中的结构',names,m,2)+choice('t','核对结构变化',['自主辨认','显示结果'],t),'A、B 的醇残基都比简单烷基含更多氧，能否据此断定两者多了同一种官能团？','看新增氧是否与羰基碳直接相连。A 的侧链多出醚键，B 多出酯基。C 的变化位于另一侧，教材讨论了它参与交联聚合的可能性。']
})

exhibit('transester','追踪酯交换中的两段醇残基','52P',107,'酯交换反应 医用胶 结构修饰 醇 酯基 官能团转化',{m:1,t:0},({m,t})=>{
 const newR=m?'CH₂CH₂OCH₃':'CH₂CH₃',cut=t===1
 let g=rect(1,3,778,314,ice)+text(390,37,m?'X 表示 CH₂=C(CN)—':'X 表示 CH₃—',gray,21)
 const show=(y,acid,isnew)=>{
  const c=isnew?purple:blue,group=isnew?newR:'CH₃',z=cut?rose:navy
  return text(217,y,acid?'X—C(=O)':'H',navy,27)+line(acid?286:242,y,385,y,z,3,cut?'6 6':'')+rect(389,y-31,303,62,isnew?lilac:'white',10)+text(403,y,'O—'+group,c,26,560,'start')
 }
 g+=show(108,true,t===2)+show(202,false,t!==2)+text(390,282,['酯与另一种醇','对照两种烷氧基的归属','新酯与甲醇'][t],teal,21)
 return [m?'从甲酯到图中改性分子 A':'乙酸甲酯与乙醇的酯交换','保留 X—C(=O) 部分',g,[['原酯的醇残基','—OCH₃'],['新酯的醇残基',t===2?'—O'+newR:'待推断'],['伴随生成的醇',t===2?'CH₃OH':'待推断']],'教材采用催化剂。两种颜色代表两个烷氧基。虚线标出前后连接关系的变化，不描述中间体或实际原子历程。',choice('m','比较两种酯',['乙酸甲酯','项目甲酯'],m)+dial('t','醇残基的去向',t,0,2,['反应物','标记连接','产物'][t],true),'发生酯交换后，原酯中的羰基碳和甲氧基分别出现在何种产物中？','羰基碳留在新酯的酰基中，原来的甲氧基对应生成的甲醇。新酯中的烷氧基和参与反应的另一种醇有关。']
})

exhibit('interface','固化和界面黏合是同一件事吗','52P',106,'医用胶 氰基 氰离子 氢键 加聚反应 黏合 官能团',{m:0,t:2},({m,t})=>{
 let g=rect(0,0,778,319,ice)
 if(m){
  g+=tag(198,60,312,'与碳骨架共价相连',teal,mint,22)+tag(583,60,310,'独立阴离子',purple,lilac,22)+text(190,157,'R—C≡N',teal,38)+text(581,157,'[ C≡N ]⁻',purple,38)+text(190,242,'以有机腈为例',navy,21)+text(581,242,'氰离子',navy,21)
 }else{
  g+=rect(20,254,738,50,navy,12)+text(389,278,'含有 N—H 的界面', 'white',19)
  for(let i=0;i<4;i++){
   const x=98+i*192
   if(i<3)g+=line(x+40,60,x+152,60,teal,5)
   g+=tag(x,60,105,'链段',teal,mint,20)+line(x,80,x,97,navy)+text(x,110,'C',navy,19)+bond(x,124,x,148,3,navy,2.5)+text(x,162,'N',navy,19)+text(x,232,'H',amber,19)+line(x,244,x,254,amber)
   if(i<t)g+=line(x,178,x,215,amber,3,'5 6')
  }
 }
 return [m?'氰基和氰离子怎样区别':'材料内部连接与界面相互作用',m?'比较连接方式及电荷':'橙色虚线标记可能的氢键',g,m?[['左侧','含氰基的分子'],['右侧','CN⁻'],['是否同一粒子','否']]:[['材料内部','共价连接'],['界面示例','氢键'],['已标出的氢键',t+' 处']],m?'R 表示烃基。结构不同的粒子有不同的性质，不能将氰基等同于氰离子，也不能从这一差别推出某种材料一定安全。':'氰基的氮可作为氢键受体，N—H 可作为供体。这里只比较不同位置的作用，略去其他基团与空间细节。标记先后不代表反应顺序。',choice('m','选择证据',['黏合界面','氰基与离子'],m)+(m?'':dial('t','逐处标记',t,0,4,t+' / 4',true)),'能够迅速聚合成固体，是否就足以说明这种材料能牢固黏合不同的表面？','固化时单体间形成共价连接，界面黏合还取决于材料能否接触表面并形成足够强的相互作用。安全性、耐久性与柔韧性都需要另外评价。']
})


exhibit('electrolyte','从导电需求找出聚合物中的功能基团','53P',153,'离子导体 二缩三乙二醇 二缩三乙二醇二丙烯酸酯 丙烯酸丁酯 酯基 醚键 交联',{m:2,k:1},({m,k})=>{
 const names=['二缩三乙二醇','丙烯酸丁酯','二缩三乙二醇二丙烯酸酯']
 const parts=[[['HO—',3],['CH₂CH₂',3],['—O—',1],['CH₂CH₂',3],['—O—',1],['CH₂CH₂',3],['—OH',3]],[['CH₂=CH',2],['—COO—',0],['CH₂CH₂CH₂CH₃',3]],[['CH₂=CH',2],['—COO—',0],['CH₂CH₂',3],['—O—',1],['CH₂CH₂',3],['—O—',1],['CH₂CH₂',3],['—OOC—',0],['CH=CH₂',2]]][m]
 const use=['溶解锂盐','与 Li⁺ 相互作用','参与加聚'],features=['酯基','醚键','碳碳双键'],colors=[teal,purple,amber],cnt=[0,1,2].map(i=>parts.filter(q=>q[1]===i).length)
 let g=rect(0,0,780,140,ice)+text(390,32,names[m],navy,21)
 g+='<text x="390" y="90" dy=".34em" font-size="'+(m===2?21:25)+'" text-anchor="middle" font-weight="650">'+parts.map(([label,i])=>`<tspan fill="${i===k?colors[i]:gray}">${label}</tspan>`).join('')+'</text>'
 for(let i=0;i<3;i++)g+=select('k',i,features[i],rect(8+i*258,166,246,142,i===k?[mint,lilac,sand][i]:ice,13,i===k?colors[i]:'none',2)+text(131+i*258,196,features[i],colors[i],22)+text(131+i*258,240,cnt[i]+' 个',navy,25)+text(131+i*258,282,cnt[i]?use[i]:'无此基团',colors[i],20))
 return ['两种共聚单体和一种前体','点选下面三栏，核对结构式中的位置',g,[['当前高亮',features[k]],['对应基团',cnt[k]+' 个'],['每个分子的 C=C 加聚位点',cnt[2]+' 处']],'简式中 —COO— 和 —OOC— 分别表示 —C(=O)—O— 和 —O—C(=O)—。酯基中的氧不另计作醚氧。这里只讨论教材给出的功能分工。',choice('m','比较三种结构',['二元醇','丁酯','二丙烯酸酯'],m)+choice('k','追踪性能依据',['溶盐','传导','聚合'],k),'两种丙烯酸酯中哪一种能使不同聚合物链之间建立共价连接？','二缩三乙二醇二丙烯酸酯的两端各有一个碳碳双键，可以分别参与不同位置的加聚，从而产生交联。丙烯酸丁酯只有一个碳碳双键。']
})

exhibit('opening','环氧乙烷开环怎样连接片段','53P',154,'开环 碳骨架 醚键 乙二醇 二缩三乙二醇 结构单元',{n:2,m:0},({n,m})=>{
 const names=['乙二醇','一缩二乙二醇','二缩三乙二醇']
 let g=rect(2,2,263,316,ice)+text(131,37,'三元环',navy,22)+text(55,114,'CH₂',navy,24)+text(207,114,'CH₂',navy,24)+text(131,235,'O',teal,24)+line(86,114,175,114,navy)+line(64,132,122,215,m?rose:navy,3,m?'6 6':'')+line(199,132,142,215,teal)
 g+=text(131,283,m?'标记一条 C—O':'两个等效碳',m?rose:gray,19)+arrow(281,163,327,163)
 const w=126,x=i=>551+(i-(n-1)/2)*w
 g+=text(552,36,names[n-1],navy,22)+text(552,84,n+' 个环氧乙烷分子 + 1 个水分子',gray,19)
 for(let i=0;i<n;i++){
  const c=m&&i===n-1?teal:navy
  g+=tag(x(i),157,94,'CH₂CH₂',c,m&&i===n-1?mint:ice,20)
  if(i)g+=text(x(i)-63,157,'O',purple,19)
 }
 g+=text(x(0)-69,157,'HO',blue,19)+text(x(n-1)+69,157,'OH',m?teal:blue,19)+text(552,241,'两端各保留一个羟基',teal,21)
 return ['醇链中的两个碳为一组','每个浅色框含一个 —CH₂CH₂— 片段',g,[['碳原子',n*2+' 个'],['醚键',n-1+' 个'],['羟基','2 个']],'按第 154 页的三种产物比较连接关系。环打开后保留碳碳单键。图中略去部分连线，按从左到右的次序连接，不模拟实验或反应机理。',dial('n','含两个碳的片段数',n,1,3,n+' 组',true)+choice('m','观察部位',['看整体','追踪末段'],m),'连续增加两个碳的片段时，为什么羟基数没有随之增加？','每增长一个片段，原来的一个端羟基在新结构中对应醚键，片段另一端又有一个羟基，两个端羟基的总数不变。']
})

exhibit('emission','共轭链导电与聚合物发光','533',147,'高分子导体 高分子半导体 共轭 聚乙炔 掺杂 发光 PLED',{m:0,k:0,t:4},({m,k,t})=>{
 let g=rect(0,0,780,320,ice)
 if(m){
  g+=rect(45,89,370,48,navy,10)+rect(45,137,370,54,k?'#ffe981':lilac,2)+rect(45,191,370,48,teal,10)+text(230,113,'电极','white',20)+text(230,164,'聚合物发光层',navy,22)+text(230,215,'透明电极','white',20)
  if(k)for(let i=0;i<5;i++)g+=arrow(85+i*73,245,85+i*73,265+(t+i)%6*7,amber,4)
  g+=tag(600,74,238,k?'施加合适电压':'电源断开',teal,mint,20)+text(600,154,'电能 → 光能',navy,24)+text(600,241,k?'可以发光':'无电致发光',amber,22)
 }else{
  const xy=i=>[60+73*i,151+i%2*44]
  for(let i=0;i<9;i++)g+=bond(...xy(i),...xy(i+1),i%2?1:2,i%2?navy:teal,3)
  g+=line(18,177,60,151,navy)+line(717,195,760,169,navy)+join(10,i=>circ(...xy(i),7,navy))+text(390,36,'聚乙炔链中的单、双键交替排列',navy,22)
  if(k)g+=join(5,i=>node(101+i*144,94,'碘',purple,19,17))+arrow(164,258,617,258,teal,3)+node(181+t*40,258,'+',teal,18,22)+text(390,297,'正电荷载流子迁移示意',teal,18)
  else g+=text(390,266,'有共轭链，不等于一定有很高的电导率',gray,20)
 }
 return [m?'聚合物电致发光二极管':'碘掺杂对聚乙炔的影响',m?'发光器件的分层示意':'未画出氢原子和实际的掺杂结构',g,[['材料',m?'发光聚合物':'聚乙炔'],['外部条件',m?k?'通电':'断电':k?'碘掺杂':'未掺杂'],['比较内容',m?k?'发光':'未发光':k?'导电性升高':'导电性较低']],'两种功能分别举例。图符表示相对变化，未给出载流子浓度、电导率和亮度数值。发光器件另选适当的半导体聚合物。',choice('m','对比材料功能',['导电','发光'],m)+choice('k',m?'电源状态':'有无掺杂',m?['断开','接通']:['未掺杂','碘掺杂'],k)+(k?dial('t','过程示意',t,0,10,t+' / 10',true):''),'聚乙炔经掺杂后能够导电，是否就能据此认定它适合做发光层？','导电说明材料中存在能定向移动的载流子。发光还要求输入的能量能以光的形式释放。选择材料时要分别核对电学和光学性质。']
})


exhibit('pentanal','七种含羰基的 C₅H₁₀O 构造','523',73,'醛 酮 同分异构体 碳骨架异构 官能团位置异构 官能团类型异构 戊醛 戊酮',{m:0,k:1,t:0},({m,k,t})=>{
 const data=[['戊醛','CH₃CH₂CH₂CH₂CHO'],['2-甲基丁醛','CH₃CH₂CH(CH₃)CHO'],['3-甲基丁醛','(CH₃)₂CHCH₂CHO'],['2,2-二甲基丙醛','(CH₃)₃CCHO'],['2-戊酮','CH₃COCH₂CH₂CH₃'],['3-戊酮','CH₃CH₂COCH₂CH₃'],['3-甲基-2-丁酮','CH₃COCH(CH₃)₂']]
 const q=m?k%3+4:k%4
 const pairs=[[0,1],[0,4],[4,5]],row=pairs[t],type=['碳骨架异构','官能团类型异构','官能团位置异构'][t]
 let g=rect(0,0,780,123,ice)+text(390,37,data[q][0],teal,22)+text(390,86,data[q][1],navy,28)
 g+=text(390,163,'对照例 '+(t+1)+'　'+type,gray,20)
 for(let j=0;j<2;j++){
  const [name,s]=data[row[j]],x=193+j*394
  g+=tag(x,221,371,s,j?purple:teal,j?lilac:mint,21)+text(x,275,name,navy,20)
 }
 return ['固定分子式，在醛和酮中分类列举','上图枚举，下图另列三组对照',g,[['所选类别',m?'酮':'醛'],['羰基碳连接的碳数',m?'2 个':'1 个'],['该类构造数',m?'3 种':'4 种']],'只计开链饱和一元醛、酮的构造，不计立体异构。酮中的 CO 表示 C(=O)。上图逐种查看，下图固定比较三类典型例子。',choice('m','限定羰基位置',['醛','酮'],m)+choice('k','枚举这一类',m?['①','②','③']:['①','②','③','④'],q-(m?4:0))+choice('t','选择下方对照',['碳骨架','类型','位置'],t),'怎样有序列出三种酮，避免把沿主链反向书写的同一结构重复计数？','羰基两侧共四个碳。按 1+3 分配时，三个碳的烷基有正丙基和异丙基两种。按 2+2 分配时，两边均为乙基，只有一种。']
})

exhibit('polaraddition','羰基加成时两部分怎样连接','523',75,'醛 酮 羰基 加成反应 极性 乙醛 氨的衍生物 醇',{k:0,m:0,t:0},({k,m,t})=>{
 const frag=m?'NHR':'OCH₃',left=k?'H':'CH₃'
 let g=rect(0,2,778,316,ice)+text(85,169,left,navy,26)+line(126,169,238,169,navy)+node(270,169,'C',navy)+bond(300,169,449,169,t===2?1:2,navy)+node(480,169,'O',teal)+line(270,196,270,248,navy)+node(270,270,'H',gray,20,19)
 if(t!==2)g+=text(270,121,'δ⁺',amber,22)+text(480,121,'δ⁻',teal,22)
 if(!t)g+=text(270,56,m?'RNH':'CH₃O',purple,26)+line(316,56,450,56,gray)+text(480,56,'H',amber,26)
 else if(t===1)g+=text(270,37,frag,purple,24)+arrow(270,59,270,95,purple,3)+text(480,37,'H',amber,26)+arrow(480,59,480,95,amber,3)
 else g+=text(261,57,frag,purple,24,550,'start')+line(270,81,270,140,purple)+text(480,57,'H',amber,26)+line(480,81,480,140,amber)
 g+=text(642,129,['分析极性','对应两端','加成产物'][t],navy,22)+text(642,187,t===2?'C—O':'C=O',teal,25)
 return [(k?'甲醛':'乙醛')+'羰基两端的连接关系','配对着色只表示形式上的连接变化',g,[['供比较的分子',m?'RNH₂':'CH₃OH'],['羰基碳新接',t===2?'—'+frag:'待判断'],['原羰基氧新接',t===2?'H':'待判断']],'依据表 2-3-1，只追踪加成一步。R 表示烃基。水溶液中的平衡和后续脱水等未画出，箭头不表示电子转移或反应机理。',choice('k','比较两种醛',['乙醛','甲醛'],k)+choice('m','参与加成',['甲醇','胺'],m)+dial('t','分析步骤',t,0,2,['看极性','两端配对','看产物'][t],true),'羰基碳和氧的电性不同，醇或胺中的氧、氮更容易和哪一端相连？','羰基氧吸引共用电子，碳带部分正电。醇的氧或胺的氮可提供孤电子对，与羰基碳形成新键，原羰基氧在加成产物中形成羟基。']
})

exhibit('sugartest','糖类水解前后的两种检验证据','523',79,'单糖 双糖 多糖 水解 葡萄糖 蔗糖 淀粉 纤维素 还原糖 氢氧化铜 碘水',{k:1,m:0,t:0},({k,m,t})=>{
 const names=['葡萄糖','蔗糖','淀粉','纤维素'],classes=['单糖','双糖','多糖','多糖'],products=['葡萄糖','葡萄糖与果糖','葡萄糖','葡萄糖']
 const sample=i=>!k||i?products[k]:names[k],pos=i=>m?k===2&&!i:!k||i
 let g=''
 for(let i=0;i<2;i++){
  const x=194+i*392,yes=pos(i),y=143,c=m?yes?'#2d477d':'#cb883a':yes?'#ebdcce':'#b6d8ed'
  g+=rect(x-187,5,374,310,i===t?mint:ice,12,i===t?teal:'none',2)+text(x,37,i?k?'完全水解后':'不再水解':'原样',navy,21)+text(x,78,sample(i),teal,22)
  g+=path(`M${x-56} ${y-32}v54a56 56 0 0 0 112 0v-54`,gray,3)+path(`M${x-51} ${y}v22a51 51 0 0 0 102 0v-22Z`,c,1,c)
  if(!m&&yes)g+=path(`M${x-41} ${y+52}a51 51 0 0 0 82 0Z`,'#a74824',1,'#b95024')
  g+=text(x,267,m?yes?'显蓝色':'无特征蓝色':yes?'有砖红色沉淀':'无砖红色沉淀',navy,21)
 }
 return [names[k]+'的证据对照','两项检验用各自独立的样品',g,[['原样类别',classes[k]],['所选的一组',t?k?'水解后':'原样对照':'原样'],['此项证据',pos(t)?'阳性':'阴性']],'酸水解样品冷却后分开检验。铜试剂一份先用 NaOH 调至碱性，再加新制 Cu(OH)₂ 并加热。按教材条件作定性比较。图中液色无定量含义。',choice('k','待比较的样品',names,k,2)+choice('m','检验证据',['新制氢氧化铜','碘水'],m)+choice('t','突出比较的一侧',['左侧','右侧'],t),'蔗糖水解后有砖红色沉淀，能证明原样有游离醛基吗？','不能。水解后有还原性单糖生成。阳性证据可来自产物，也不能唯一认定是葡萄糖。']
})

exhibit('pentose','核糖与脱氧核糖相差哪一个氧','523',83,'核糖 脱氧核糖 五碳醛糖 RNA DNA 胸腺嘧啶 尿嘧啶',{m:0,k:1},({m,k})=>{
 const y=i=>38+i*61,X=184
 let g=rect(1,1,381,318,ice)+line(X,57,X,261,navy,3)
 for(let i=0;i<5;i++){
  const Y=y(i),c=i===1?teal:navy
  g+=text(36,Y,i+1,c,20)
  if(i===0||i===4)g+=text(X,Y,i?'CH₂OH':'CHO',navy,23)
  else g+=rect(166,Y-17,36,34,ice,6)+text(X,Y,'C',c,21)+text(84,Y,'H',gray,21)+line(104,Y,159,Y,gray)+line(209,Y,266,Y,c)+tag(309,Y,76,m&&i===1?'H':'OH',c,i===1?mint:'white',21)
 }
 g+=text(585,40,m?'2-脱氧核糖':'核糖',teal,25)+text(585,92,m?'C₅H₁₀O₄':'C₅H₁₀O₅',navy,25)
 if(k){
  g+=text(585,148,(m?'DNA':'RNA')+' 的常见碱基',gray,21)
  g+=join(4,i=>node(468+i*77,216,['A','G','C',m?'T':'U'][i],i===3?purple:teal,24))
  g+=text(585,279,m?'T　胸腺嘧啶':'U　尿嘧啶',purple,22)
 }else g+=tag(585,216,347,m?'第 2 位由羟基变为氢':'第 2 位连有羟基',teal,mint,22)
 return ['由五碳醛糖辨认核酸的组成','左图比较游离糖的链式结构',g,[['链式醛基','1 个'],['链式羟基',m?'3 个':'4 个'],['对应的核酸',m?'DNA':'RNA']],'核苷酸中糖采用环状结构。链式投影用于识别碳原子编号和比较含氧基团，不能把左图直接当作核酸中的糖环结构。',choice('m','五碳醛糖',['核糖','脱氧核糖'],m)+choice('k','右图侧重',['羟基位置','核酸组成'],k),'用一个氢原子替代羟基，为什么只少一个氧原子，氢原子总数却不变？','原来 —OH 中已有一个氢，以 —H 替代时，前后氢原子总数不变。两种糖中的碳原子均为五个，脱氧核糖少一个氧原子。']
})


exhibit('bromide','检出溴元素还是溴离子','521',55,'卤代烃 取代反应 溴丙烷 溴离子 硝酸银 溴化银 沉淀',{k:0,m:0},({k,m})=>{
 const names=['1-溴丙烷','取代后的水相','溴化钠溶液'],salt=k>0
 let g=rect(0,0,407,320,ice)+text(202,41,names[k],navy,24)
 if(k<2)g+=text(142,133,'CH₃CH₂CH₂',navy,25)+line(231,133,291,133,navy)+text(327,133,k?'OH':'Br',k?teal:amber,25)
 if(k)g+=node(142,k===1?238:147,'Na⁺',blue,32,21)+node(269,k===1?238:147,'Br⁻',amber,32,21)
 else g+=text(200,235,'溴仍与碳共价相连',amber,22)
 const color=m?'#83553a':salt?'#f1dfa1':'#dcf1fb'
 g+=text(597,42,'银离子检验的证据',navy,22)+path('M541 80 V176 A55 55 0 0 0 651 176 V80',gray,4)+path('M546 107 V176 A50 50 0 0 0 646 176 V107Z','#e2f4fd',2,'#e2f4fd')
 if(m||salt)g+=path('M549 193 A50 50 0 0 0 643 193Z',color,2,color)
 g+=tag(598,274,346,m?'氧化银可能干扰判断':salt?'出现浅黄色 AgBr':'不能直接检出 Br⁻',m?amber:teal,m?sand:mint,21)
 return ['有机溴与水中 Br⁻ 的区别','选择原样、反应后的水相或离子对照',g,[['样品中有溴元素','有'],['存在游离 Br⁻',salt?'有':'无'],['银离子证据',m?'受干扰':salt?'阳性':'阴性']],'教材取代反应中，与 NaOH 水溶液共热后冷却、静置。取上层水相，用稀硝酸酸化，再加硝酸银。强碱性时 Ag₂O 可能干扰观察。图中只示意沉淀，不画分层。',choice('k','比较样品',['原样','反应后','NaBr'],k)+choice('m','水相背景',['硝酸酸化','强碱性'],m),'直接检验原样没有得到浅黄色沉淀，为什么不能据此认定样品中不含溴？','1-溴丙烷中的溴以共价键连接，银离子直接检验的是溶液中游离的 Br⁻。较强碱性下 Ag₂O 的颜色会干扰对 AgBr 沉淀的判断。']
})

exhibit('decolor','两种溶液褪色的原因相同吗','513',29,'乙烯 乙炔 加成反应 氧化反应 溴 酸性高锰酸钾 褪色',{m:1,k:1,t:4},({m,k,t})=>{
 let g=rect(1,1,359,318,ice)+text(180,58,m?'乙炔':'乙烯',navy,24)+text(68,143,m?'HC':'H₂C',navy,27)+bond(111,143,249,143,m?3:2,teal,4)+text(292,143,m?'CH':'CH₂',navy,27)
 g+=text(180,242,m?'碳碳三键':'碳碳双键',teal,22)
 for(let i=0;i<2;i++){
  const x=474+i*204,c=k?'#783798':'#c57934'
  g+=path(`M${x-49} 59 V180 A49 49 0 0 0 ${x+49} 180 V59`,gray,3.5)
  g+=`<g opacity="${i?1-t/10:1}">`+path(`M${x-44} 115 V180 A44 44 0 0 0 ${x+44} 180 V115Z`,c,1,c)+'</g>'
  g+=text(x,267,i?'观察中':'原色参照',navy,21)
 }
 g+=arrow(542,148,610,148,teal,4)
 return [k?'酸性高锰酸钾溶液的颜色':'含溴溶液的颜色','只表示颜色变化方向',g,[['待比较的烃',m?'C₂H₂':'C₂H₄'],['有色组分',k?'MnO₄⁻':'Br₂'],['主要反应',t<10?'先判断':k?'氧化':'加成']],'对照图 1-3-6 和图 1-3-7。假设有色组分逐渐耗尽，颜色深浅不对应实测浓度、反应时间或速率。',choice('m','选择不饱和烃',['乙烯','乙炔'],m)+choice('k','选择现象',['含溴溶液','酸性高锰酸钾'],k)+dial('t','观察褪色',t,0,10,t===10?'结果':t?'变化中':'开始',true),'两种烃都能使两种溶液褪色，能只凭颜色确定是双键还是三键吗？','不能。含溴溶液褪色可用加成解释，酸性高锰酸钾溶液褪色与氧化有关。两种现象都不是某一种不饱和键独有的证据。']
})

exhibit('fuelratio','等物质的量的三种烃需要多少氧','513',28,'烷烃 烯烃 炔烃 完全燃烧 质量分数 化学计量 碳氢比',{m:1,t:1},({m,t})=>{
 const hyd=6-2*m,names=['乙烷','乙烯','乙炔'],h2o=hyd/2*t,oxy=t*2+hyd/4*t
 let g=rect(0,3,276,314,ice)+text(138,38,names[m],navy,24)+bond(78,150,198,150,m+1,teal,3)
 for(let i=0;i<2;i++){
  const x=78+i*120
  for(let j=0;j<hyd/2;j++){
   const dx=j===0?(i?56:-56):0,dy=j?j===1?-62:62:0
   g+=line(x,150,x+dx,150+dy,gray,3)+node(x+dx,150+dy,'H',gray,17,16)
  }
  g+=node(x,150,'C',teal,23)
 }
 g+=text(138,274,'w(C) = '+(2400/(24+hyd)).toFixed(1)+'%',navy,22)+text(528,36,'完全燃烧的产物 / mol',navy,22)
 for(const [i,[label,num]]of [['CO₂',2*t],['H₂O',h2o]].entries()){
  const y=104+75*i,c=i?blue:teal
  g+=text(345,y,label,c,22)+join(12,j=>rect(405+26*j,y-21,19,42,j<num?c:ice,5))+text(749,y,num,c,24)
 }
 g+=tag(530,268,463,`n(O₂) = ${2*t} + ${h2o} ÷ 2 = ${oxy} mol`,teal,mint,21)
 return ['固定碳原子数，比较耗氧量','仅作原子守恒计算',g,[['烃的物质的量',t+' mol'],['需要 O₂',oxy+' mol'],['生成 CO₂',t*2+' mol']],'取碳、氢相对原子质量分别为 12、1。不同燃烧条件会影响实际产物，教材提到的黑烟与不完全燃烧有关。图中左侧仅示意连接。',choice('m','选择含两个碳的烃',names,m)+dial('t','烃的物质的量',t,1,4,t+' mol',true),'同为 1 mol，乙炔的碳元素质量分数更大，为什么需氧量反而较少？','每种烃每摩尔都含 2 mol 碳原子，完全转化为 CO₂ 所需的氧相同。乙炔含氢较少，生成的水少，耗氧总量也较少。']
})

exhibit('fused','苯环相连与稠合时怎样数碳氢','513',33,'多环芳烃 稠环芳烃 二苯甲烷 联苯 萘 蒽 共用碳原子',{m:2,k:1},({m,k})=>{
 const n=m===3?3:2,r=63,w=Math.sqrt(3)*r,strings=['二苯甲烷','联苯','萘','蒽'],p=new Map(),links=new Map()
 const center=i=>252+(i-(n-1)/2)*(m===0?268:m===1?205:w)
 const get=(x,y)=>{const id=Math.round(x*100)+','+Math.round(y*100);if(!p.has(id))p.set(id,{x,y,deg:0});return id}
 const add=(i,j)=>{const id=[i,j].sort().join(':');if(links.has(id))return;links.set(id,[i,j]);p.get(i).deg++;p.get(j).deg++}
 for(let i=0;i<n;i++){
  const pts=Array.from({length:6},(_,j)=>{const a=(j*2+1)*Math.PI/6;return get(center(i)+r*Math.cos(a),151+r*Math.sin(a))})
  for(let j=0;j<6;j++)add(pts[j],pts[(j+1)%6])
 }
 if(m<2){
  const a=get(center(0)+w/2,151+r*.5),b=get(center(1)-w/2,151+r*.5)
  if(m===0){const c=get(252,220);add(a,c);add(c,b)}else add(a,b)
 }
 let g=rect(0,0,507,319,ice)
 for(const [i,j] of links.values()){const a=p.get(i),b=p.get(j);g+=line(a.x,a.y,b.x,b.y,navy,3)}
 let h=0
 for(const {x,y,deg} of p.values()){
  const num=m===0&&x===252?2:3-deg
  h+=num;g+=node(x,y,k===0?'C':''+num,num?teal:amber,19,18)
 }
 g+=text(253,40,k?'每个碳所连的氢原子数':'先数不同的碳原子',gray,20)
 g+=text(645,58,strings[m],navy,25)+tag(643,131,245,m>=2?'苯环共边':m?'单键相连':'经 CH₂ 相连',teal,mint,21)+text(646,206,'碳原子　'+p.size,navy,22)+text(646,261,'氢原子　'+(k?h:'？'),navy,22)
 return ['不同连接方式的多环芳烃','图中只画碳骨架，未标芳香键',g,[['苯环数',n+' 个'],['稠合处共用碳数',m>=2?(n-1)*2+' 个':'0 个'],['分子式',k?['C₁₃H₁₂','C₁₂H₁₀','C₁₀H₈','C₁₄H₁₀'][m]:'待核对']],'每个顶点代表一个碳。与三个碳相邻的芳环碳不再连氢，二苯甲烷中的桥接碳另连两个氢。图只表示相邻关系，实际键角与空间排列另看分子模型。',choice('m','改变连接方式',strings,m,2)+choice('k','逐点检查',['数碳','标注氢数'],k),'萘和联苯都有两个苯环，为什么萘少了两个碳、两个氢？','联苯的两个苯环以单键相连，含 12 个碳和 10 个氢。萘的两个环共用一条边上的两个碳，共用碳都不连氢，故为 C₁₀H₈。']
})


exhibit('numbering','主链两端谁应该从一开始编号','522',60,'醇 命名 羟基 取代基 双键 三键 主链 编号',{m:0,k:0,t:1},({m,k,t})=>{
 const rows=[['3-甲基-2-丁醇',['CH₃','CH','CH','CH₃'],2,1,'CH₃','羟基',1],['3-乙基-2-己烯',['CH₃','CH','C','CH₂','CH₂','CH₃'],1,2,'CH₂CH₃','双键',0],['3-甲基-1-丁炔',['CH','C','CH','CH₃'],0,2,'CH₃','三键',0]]
 const [name,chain,feature,branch,substituent,key,correct]=rows[m],n=chain.length,loc=i=>k?n-i:i+1,x=i=>390+(i-(n-1)/2)*121
 let g=rect(0,0,778,316,ice)
 for(let i=0;i<n;i++){
  if(i)g+=bond(x(i-1)+34,157,x(i)-34,157,m&&i===feature+1?m+1:1,m&&i===feature+1?teal:navy)
  g+=text(x(i),157,chain[i],navy,24)+node(x(i),84,loc(i),i===feature||m&&i===feature+1?teal:gray,19,19)
 }
 g+=line(x(branch),178,x(branch),209,purple)+text(x(branch),229,substituent,purple,22)
 if(!m)g+=line(x(feature),178,x(feature),209,teal)+text(x(feature),229,'OH',teal,22)
 g+=text(390,283,t?(k===correct?name:key+'应取较小位次，换一端试试'):'先标出'+key+'与取代基的位置',t&&k!==correct?amber:teal,23)
 return ['从哪一端给主链编号',m?'第 28 页 · '+(m===1?'烯烃':'炔烃')+'编号':'第 60 页 · 醇的编号',g,[[key+'位次',''+(m?Math.min(loc(feature),loc(feature+1)):loc(feature))],['支链位次',''+loc(branch)],['当前编号',t?k===correct?'合适':'需调整':'自主判断']],'只比较选定主链的编号。双键、三键用连接两碳中较小的编号表示位置。本页的醇、烯、炔分别讨论，不涉及多种主官能团的优先级。',choice('m','选一个教材例子',['醇','烯烃','炔烃'],m)+choice('k','编号起点',['左端','右端'],k)+choice('t','核对结果',['先判断','查看提示'],t),'在醇的例子中，从左边编号会使甲基位次更小，为什么仍应从右边编号？','对题中的醇，主链要包含羟基所连的碳，并使羟基获得较小位次。右端起编，羟基位次是 2，甲基位次是 3。',m?28:60]
})

exhibit('phenoltest','苯酚的四组现象各能说明什么','522',67,'苯酚 苯酚钠 弱酸性 碳酸 三溴苯酚 氯化铁 取代反应',{m:1,t:1},({m,t})=>{
 const rows=[['苯酚与氢氧化钠','C₆H₅O⁻','可溶性提高','弱酸性'],['苯酚钠与碳酸','C₆H₅OH','可出现浑浊','酸性比较'],['苯酚和溴水','C₆H₂Br₃OH','白色沉淀','邻对位取代'],['苯酚和氯化铁','含铁配合物','显紫色','酚的显色']]
 const [name,formula,result,reason]=rows[m]
 let g=rect(0,0,412,319,ice)+phenyl(155,153,70)+line(225,153,279,153,teal)+text(312,153,(!m&&t||m===1&&!t)?'O⁻':'OH',teal,24)
 if(m===2&&t)for(let i=1;i<6;i+=2){
  const x=r=>155+r*Math.cos(i*Math.PI/3),y=r=>153+r*Math.sin(i*Math.PI/3)
  g+=line(x(70),y(70),x(99),y(99),amber)+text(x(121),y(121),'Br',amber,22)
 }
 g+=text(206,293,t&&m===3?'仍展示原苯酚结构':t?formula:'变化前',navy,20)
 g+=text(600,31,'现象示意',navy,21)+path('M540 67V167A60 60 0 0 0 660 167V67',navy,3)
 const c=m===2?'#e8ae48':t&&m===3?'#8855a7':t&&m===1?'#d6dfe9':'#d6eeff'
 g+=path('M545 105V167A55 55 0 0 0 655 167V105Z',c,1,c)
 if(t&&m===2)g+=path('M547 182A55 55 0 0 0 653 182Z',edge,2,'white')
 if(t&&m===1||!t&&!m)g+=join(40,i=>circ(553+i*41%94,112+i*19%76,3.5,'white'))
 g+=tag(600,273,298,t?result:'待判断',teal,mint,22)
 return [name,m===2?'将苯酚稀溶液滴入溴水':m===1?'向苯酚钠溶液通入 CO₂':'对照第 66—68 页',g,[['主要依据',t?reason:'待观察'],['对应对象',m<2?'酚羟基':m===2?'苯环上的氢':'酚类显色'],['反应后关注',t?formula:'？']],'颜色与浑浊仅示意可观察到的变化。酸性比较选取苯酚含量较高的情形，浑浊与溶解度、浓度和温度有关。',choice('m','选择证据',['与强碱','与碳酸','与溴水','与氯化铁'],m,2)+choice('t','观察进程',['原样','看现象'],t),'出现浑浊和出现白色沉淀，能否用同一种有机物来解释？','碳酸能使苯酚钠转变为溶解度较小的苯酚，分散的苯酚可使液体浑浊。苯酚与溴水的白色沉淀则是环上发生取代形成的 2,4,6-三溴苯酚。']
})

exhibit('routes','按不同目标比较四条候选路线','531',120,'合成路线 逆合成分析法 苯甲酸 苯甲醇 苯甲酸苯甲酯 酯化 绿色合成',{m:0,k:0},({m,k})=>{
 const stages=[['甲苯','苯甲酸'],['甲苯','苄基氯','苯甲醇','苯甲酸'],['甲苯','苯甲酸'],['甲苯','二氯甲基苯','苯甲醛','苯甲酸']]
 const alcohol=[['甲苯','苄基氯','苯甲醇'],['甲苯','苄基氯','苯甲醇'],['甲苯','苯甲酸','苯甲醇'],['甲苯','二氯甲基苯','苯甲醛','苯甲醇']]
 const why=['两条支路各自得到一种酯化原料','制酸前须经过醇，所需步骤增加','制醇依赖成本较高的还原剂','C₆H₅CHCl₂ 水解经 C₆H₅CH(OH)₂ 形成苯甲醛，再分支'][m]
 let g=''
 ;[stages[m],alcohol[m]].forEach((row,i)=>{
  const y=76+i*99,w=590/row.length
  for(let j=0;j<row.length;j++){
   const x=10+w*(j+.5),c=j===row.length-1?(i?purple:teal):navy
   g+=tag(x,y,w-30,row[j],c,j===row.length-1?(i?lilac:mint):ice,19)
   if(j<row.length-1)g+=arrow(x+w/2-10,y,x+w/2+11,y,gray,2.2)
  }
  g+=arrow(595,y,636,119+12*i,teal,3)
 })
 g+=rect(636,80,140,91,mint)+text(706,108,'酯化',teal,21)+text(706,145,'目标酯',navy,20)
 g+=tag(390,265,729,k?why:'观察两条支路中相同与不同的中间物质',k?amber:teal,k?sand:mint,21)
 return ['路线'+['①','②','③','④'][m]+'　苯甲酸苯甲酯','上支路制酸，下支路制醇',g,[['制酸的图示转化',stages[m].length-1+' 次'],['制醇的图示转化',alcohol[m].length-1+' 次'],['教材实验室评价',k?m===0?'较合理':'有局限':'待推断']],'按第 120 页示意图拆分两支，重复段可以共用，不应把支路步数直接相加。图中每条箭头只描述结构转化，未列操作条件。',choice('m','切换课本路线',['①','②','③','④'],m)+choice('k','评价依据',['先分析','看提示'],k),'路线③看起来步骤也不多，为什么实验室评价与工业评价还需考虑其他因素？','教材指出路线③的还原剂成本高且条件要求严。实验室比较倾向路线①，工业还要考虑大规模生产的成本、污染与资源利用，见第 121 页。']
})


exhibit('wool','羊毛纤维中的氢键如何重排','424',77,'羊毛 氢键 蛋白质 羰基 分子间作用力',{t:0,k:1},({t,k})=>{
 const shift=k?Math.max(0,Math.min(1,(t-3)/4))*112:0,wet=t>1&&t<9
 let g=rect(2,2,776,316,ice)+text(390,29,'羊毛纤维中相邻肽链的局部',navy,20)+line(84,72,683,72,teal,10)+line(57+shift,257,613+shift,257,purple,10)
 for(let i=0;i<5;i++){
  const x=122+i*112
  g+=text(x,108,'C=O',teal,21)+text(x+shift+14,202,'H',purple,21)+line(x+shift+14,217,x+shift+14,228,purple,2.5)+text(x+shift+14,240,'N',purple,21)
  if(!wet&&i<5-shift/112)g+=line(x+shift+14,125,x+shift+14,187,amber,3,'5 6')
  if(wet)g+=line(x+14,125,x+14,139,amber,3,'3 4')+node(x+14,161,'H₂O',blue,22,17)
 }
 g+=text(390,292,wet?'水分子也可以形成氢键':shift?'氢键的配对位置已经改变':'橙色虚线代表氢键',gray,20)
 return ['浸水与干燥前后的配对位置','一段肽链上的若干氢键位点',g,[['所处阶段',t<2?'起初':wet?'浸水':'干燥后'],['相对位置',shift?'发生改变':'保持原位'],['配对',wet?'有水参与':shift?'重新配对':'原有配对']],'用两段肽链说明教材中的一种解释。模型只追踪部分位点，不表示键角、链间距或真实形变量。羊毛织品的变形还会受纤维表面结构等因素影响。',choice('k','比较肽链相对滑移',['不滑移','滑移一格'],k)+dial('t','观察配对变化',t,0,10,t<2?'原位':wet?'浸水':'干燥',true),'同样经历浸水和干燥，为什么有的纤维难以恢复原形？','浸水使水有机会参与原来的氢键。若肽链发生相对滑移，干燥后新形成的氢键可能连接不同位点，纤维原有形状就可能发生改变。']
})

exhibit('ionicliquid','水分子如何影响纤维素的溶解','432',103,'离子液体 纤维素 溶解度 再生 氢键 阴离子',{t:1},({t})=>{
 const sep=140-69*t/8
 let g=rect(0,0,475,319,ice)
 for(const sign of [1,-1]){
  const y=159+sign*sep
  g+=line(42,y,436,y,teal,9)
  for(let i=0;i<4;i++){
   const x=70+114*i
   g+=text(x,y-sign*27,'OH',teal,18)
   if(!t)g+=line(x,y-sign*43,x,y-sign*75,amber,3,'4 5')+node(x,y-sign*94,'−',purple,15,18)
  }
 }
 if(t)for(let j=0;j<4;j++){
  const x=71+j*112
  if(t===8)g+=line(x,130,x,188,amber,3,'5 6')
  else g+=node(x,157,'−',purple,16,19)+line(x+19,157,x+29,157,amber,2.5,'2 5')+node(x+47,157,'水',blue,16,15)
 }
 g+=text(624,52,'某些离子液体',navy,23)+text(624,114,'阴离子的作用对象',gray,19)+tag(624,175,264,t?'水分子参与竞争':'纤维素中的羟基',purple,lilac,20)+text(624,253,t===8?'纤维素可析出':t?'溶解能力下降':'有利于溶解',teal,21)
 return ['离子液体与纤维素的相互作用','阴离子可参与形成氢键的情形',g,[['绿线','纤维素链'],['虚线','相互作用'],['链间距离示意',t===8?'较近':t?'靠近':'较远']],'只比较相互作用的变化趋势，非粒子计数模型。省略阳离子及多数水分子，末图突出纤维素，不再画离子。不同离子液体的溶解能力有别。',dial('t','水的影响',t,0,8,!t?'初始':t<8?'竞争中':'析出',true),'某些离子液体能够溶解纤维素，为什么水分子的参与可能让它重新析出？','阴离子能和纤维素上的羟基形成氢键。水分子参与竞争后，原来有利于分散纤维素链的相互作用减弱，纤维素的溶解度可随之下降。']
})

exhibit('gold','同样是金，颗粒尺寸会影响熔点吗','433',116,'纳米材料 胶体金 金 纳米颗粒 熔点 颗粒尺寸',{k:1,t:5},({k,t})=>{
 const T=t*100
 let g=rect(0,0,778,317,ice)
 const X=temp=>125+temp/1200*588
 for(let i=0;i<2;i++){
  const y=89+i*109,v=i?327:1064,melt=T>v
  g+=text(61,y,i?'2 nm':'块体金',navy,20)+line(125,y,713,y,edge,13)+line(125,y,X(v),y,i?teal:amber,13)+circ(X(v),y,10,i?teal:amber,'white',3)
  g+=text(X(v),y-35,k?(i?'约 ':'')+v+' ℃':'？',navy,21)
  g+=text(139,y+37,k?melt?'高于参考熔点':'低于参考熔点':'待判断',gray,18,500,'start')
 }
 g+=line(X(T),66,X(T),110,blue,3.5,'5 6')+line(X(T),174,X(T),220,blue,3.5,'5 6')+text(388,285,'比较温度　'+T+' ℃',blue,21)
 return ['金的两组熔点数据','选必 2 第 116 页 · 两种尺寸分别比较',g,[['块体金熔点',k?'1 064 ℃':'待预测'],['2 nm 金的参考值',k?'约 327 ℃':'待预测'],['两者相差',k?'约 737 ℃':'待核对']],'蓝色虚线表示选定温度。教材只列出两组熔点，不能由此在尺寸与熔点之间作线性插值。纳米金的实际熔化行为还受环境、形状等因素影响。',choice('k','查看教材参考值',['先预测','读数据'],k)+dial('t','比较温度',t,0,12,T+' ℃',true),'同一种元素的两份样品，为什么不能只按块体金的熔点来判断状态？','纳米颗粒中表面原子的比例较大，表面原子的邻近环境与内部不同。教材给出的 2 nm 金的参考熔点明显低于块体金，物质的尺寸也会影响性质。']
})

exhibit('cluster','铝原子簇为什么被称作超原子','433',117,'超原子 铝 金属簇 电负性 稀有气体 类比',{m:0,k:0},({m,k})=>{
 const labels=['Al₁₃','Al₁₃⁻','Al₁₄'],targets=['氯原子','稀有气体','碱土金属'],props=['电负性相近','氧气中表现出惰性','某些性质相似']
 const n=m===2?14:13
 let g=rect(0,0,360,319,ice)+text(180,34,labels[m],teal,27)
 for(let i=0;i<n;i++){
  const left=i>=10?10:i>=5?5:1
  const x=i===0?180:180+(i-left-(i>=10?(n-11)/2:i>=5?2:1.5))*58
  const y=i===0?238:i>=10?183:i>=5?128:73
  g+=node(x,y,'Al',teal,21,17)
 }
 g+=text(180,286,'按原子个数排布',gray,18)+arrow(385,155,449,155,teal,4)
 g+=text(611,50,'教材类比对象',gray,21)+tag(611,120,287,targets[k],purple,lilac,23)+text(611,193,k===m?'匹配':'请再比较',k===m?teal:amber,21)+text(611,259,props[m],navy,20)
 return ['从三种铝簇中寻找性质类比','比较某一性质，不能推出全部性质相同',g,[['铝原子数',n+' 个'],['簇的总电荷',m===1?'−1':'0'],['价电子总数',String(3*n+(m===1?1:0))]],'按每个中性 Al 原子贡献三个价电子计数。图符只用来数原子，真实空间排列见图 3-3-8。类比关系以正文给出的研究结果为准。',choice('m','选一种金属簇',labels,m)+choice('k','尝试匹配',['氯原子','稀有气体','碱土金属'],k),'Al₁₃ 和 Al₁₃⁻ 含有相同数目的铝原子，为什么不能当作同一微粒？','Al₁₃⁻ 比中性 Al₁₃ 多一个电子，两者电荷和电子排布不同。教材分别用电负性、氧气中的惰性作类比，要注意比较的是哪一项性质。']
})

