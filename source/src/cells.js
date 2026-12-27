// Reference cells. a, b, c in Å, angles in degrees. Each lattice is scaled
// by exactly one unit, the length of a. Displayed sites are not fractional
// coordinates. Mg uses a non-orthogonal primitive basis in Cartesian space.
export const cells=[
 {
  id:'Si',formula:'Si',name:'晶体硅',shape:'金刚石型',ref:[3,111],
  cod:9011998,a:5.430941,group:'Fd−3m',temperature:'298.15 K',groupNo:227,
  keys:['硅晶体','共价晶体','硅单质','四配位','正四面体'],
  count:'Si　8 × ⅛ + 6 × ½ + 4 = 8',
  info:'每个硅原子与 4 个最近邻硅原子相连。观察晶胞内部的硅原子，它的四个近邻位于正四面体的顶点。',
  note:'按金刚石型结构展开。图中立方体是常规晶胞，截取边界处的原子在完整晶体中同样为四配位。教材第 111 页第 7 题中的小立方体用来定位一组近邻。',
  linkLabel:'共价键',linkMeaning:'可见的 Si—Si 共价连接'
 },
 {
  id:'Mg',formula:'Mg',name:'镁',shape:'六方密堆积',ref:[3,95],
  cod:9012001,a:3.2093,c:5.2103,gamma:120,group:'P6₃/mmc',temperature:'298.15 K',groupNo:194,
  keys:['金属镁','镁晶体','六方密堆积','配位数','ABAB','金属晶体','六方最密堆积'],
  count:'Mg　8 × ⅛ + 1 = 2',
  info:'图中截取一个底面为菱形的晶胞。晶体内部，每个镁原子同层有 6 个近邻，上下相邻两层各有 3 个近邻。',
  note:'基矢 a、b 夹角为 120°。原点平移到镁原子，另一原子的分数坐标为 (⅔, ⅓, ½)。实验晶格的 c/a 约为 1.624，斜向近邻比同层近邻稍近。连线涵盖这两组近邻。',
  linkLabel:'近邻连线',linkMeaning:'同层和相邻层的两组镁近邻，非定域共价键'
 },
 {
  id:'CO2-dry',formula:'CO2',name:'干冰',shape:'立方分子晶体',ref:[3,106],
  cod:9007643,a:5.624,group:'Pa−3',groupNo:205,temperature:'150 K',x:.11850,
  keys:['固态二氧化碳','分子晶体','干冰晶胞','升华','CO₂','二氧化碳晶体'],
  count:'CO₂　8 × ⅛ + 6 × ½ = 4|C　4 个　　O　8 个',
  info:'以碳原子为分子中心，沿不同体对角线方向排列完整的直线形 CO₂。按中心均摊，每晶胞 4 个分子。常压下干冰吸热升华。',
  note:'低压相的衍射平均位置。氧位点 (0.11850, 0.11850, 0.11850) 及其对称等价点给出 C—O 间距约 1.154 Å。不要与气相分子模型的 1.162 Å 混用。边界保留完整分子，剖切与筛选都按分子中心。常温仅加压至 6.06 MPa 不能直接得到干冰。',
  linkLabel:'分子内键',linkMeaning:'仅显示分子内部的 C=O，分子间不画化学键'
 },
 {
  id:'BaTiO3',formula:'BaTiO3',name:'钛酸钡',shape:'立方钙钛矿型',ref:[3,109],
  cod:4124842,a:4.0335,group:'Pm−3m',groupNo:221,temperature:'高温立方相',
  keys:['钙钛矿','钛氧八面体','钡离子','钛离子','氧离子','多种阳离子'],
  count:'Ba　8 × ⅛ = 1|Ti　1 × 1 = 1|O　6 × ½ = 3',
  info:'高温立方相中，钡位于顶点，钛位于体心，氧位于面心。6 个氧围成以钛为中心的正八面体。图中电荷按形式氧化态标注。',
  note:'采用高温相的立方平均结构，所引晶体学条目未列具体温度。室温常见四方相存在偏移，不能用这里的中心对称立方相解释压电性。连线只标记 Ti 与近邻 O 的位置关系。',
  linkLabel:'钛氧近邻',linkMeaning:'只画 Ti 和 O 之间的近邻关系'
 }
].map(d=>({...d,solid:true,source:'COD '+d.cod+' · '+d.temperature,url:'https://www.crystallography.net/cod/'+d.cod+'.html',
 cell:{lengths:[d.a,d.a,d.c??d.a],angles:[90,90,d.gamma??90],lengthUnit:'Å',angleUnit:'°',spaceGroup:d.group,number:d.groupNo,condition:d.temperature}}))
