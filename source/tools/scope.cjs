// Create a compact, local gate separately from the full book index. A rejected
// prompt never needs to open any book, start the MCP server, or access a network.
const fs=require('fs')
const db=require('../dist/data/library.json')
const skip=new Set('摩尔 标准状况 单质 化合物 电导率 铁盐 分子 空间结构 氮循环 内能 能量守恒定律 动态平衡 平衡状态 正极 负极 阴极 阳极 燃料电池 油脂 蛋白质 葡萄糖 氨基酸 淀粉 糖类 吸附 重心 各向异性 吸收 过渡态 石墨 液晶 纳米材料 自由电子 基态 激发态 对称性 单糖 多糖 核酸 质谱 红外光谱 单体 酸雨 富营养化 复合膨松剂 含氯消毒剂 消毒剂 社会性科学议题 雾霾 科学论证 富集 车用燃料 能量变化 安全气囊 氧化 蒸馏 酒精度 选择性 过滤 甲醛 色谱 补铁剂 柠檬酸 二氧化碳 青蒿素 半导体材料 锂离子电池 原子 分子 铁 盐 水 气体 液体 硅 血红蛋白 晶体 单糖 化学能 气态 基团 基因 电子层 能级 溶液 溶解度 化学 药品'.split(' '))
const terms=new Set()
const add=w=>{if(w&&w.length>=2&&!skip.has(w)&&/\p{Script=Han}/u.test(w))terms.add(w)}
for(const l of db.lessons)for(const x of l.terms)add(x)
for(const x of db.assets)if(x.kind==='mol')add(x.name.split(' · ')[0])
for(const g of db.vocabulary)if(g.length>1&&g[0].length>2)for(const w of g.slice(1))if(w.length>=3)add(w)
for(const w of '摩尔质量 摩尔体积 NaCl晶体 标准状况下 标准状态下 分子极性 空间构型 分子构型 分子形状 价层电子对 化学式 电子排布 电子层排布 化学反应 化学方程式 化学平衡 反应方程式 反应式 离子共存 电荷数 原子守恒 物料守恒 质子守恒 盐的水解 溶解平衡 电化学 反应条件 氧化还原 平衡常数 溶解性 胶体性质 氯气制备 氧化数 原子结构 原子核外 共价 价键 孤对电子 孤电子 水分子 氨分子 氢分子 化学性质 杂化 轨道重叠 分子间 氢键 极性键 勒夏特列 吸热反应 熵增 熵减 焓变 摩尔反应焓 溶液浓度 浓度计算 卤素 卤代 含氧酸 主族元素 正四面体形 反应机理 化学计量 化合价 钢铁锈蚀 铁生锈 酸碱滴定 离子积 反应焓 氧化物 酸碱中和 酸碱盐 晶胞结构 溶度积常数 银氨溶液 水溶液 铜锌电池 铜锌原电池 锌铜原电池 电解饱和 钝化现象 氨气 喷泉实验 焰色反应 热值计算 气体摩尔 硫酸铜 硝酸银 石灰水 有机物 有机推断 乙烯加成 同分异构 芳香族 聚合反应 官能团 银镜 乙醇 褪色反应 检验氯离子 乙酸乙酯 白色沉淀 红褐色沉淀 碳碳双键 有机化学 有机反应 结构简式 核磁共振 酸性强弱 碱性强弱 鉴别离子 烃类 碱金属 铝热反应 酸性高锰酸钾 键线 光气 氧化铜 饱和食盐水 铁离子 铵根离子 氢氧根 离子方程 铁三角 硝酸根 硫酸根 配平 化学实验 小苏打 纯碱 电极电势 电极方程 盖斯定律 甲基橙 酚酞 滴定曲线 滴定管 烧杯 试管 氢气制备 过量少量 精炼铜 浓稀硝酸 相对原子质量 相对分子质量 分子质量 气体常数 原子量 燃烧热 侯氏制碱 氨碱法 原子轨道 水的电离 饱和溶液 强酸 强碱 弱酸 弱碱 弱电解质 配离子 配位数 电负性 烯烃 取代基 螯合物'.split(' '))add(w)
// B1 p.74 and B4 p.123 also appear in teaching requests without a formula.
for (const w of ['高锰酸钾','晶体衍射','晶体的衍射']) add(w)
const formulas=new Set('CH4 NH3 H2O CO2 NaCl HCl Cl2 Fe2O3 Fe3O4 CuSO4 BaSO4 MgO CaO AgNO3 NH4Cl KMnO4 NaOH Na2CO3 NaHCO3 O2 N2 H2 H2SO4 HNO3 SO2 H2O2 CH3COOH Cu2O Ksp Kw Ka Kb pH VSEPR sp3 sp2'.split(' '))
for(const a of db.assets)if(a.kind==='mol'){
 const f=a.name.split(' · ')[1];if(f&&f.length>=3)formulas.add(f)
}
for(const g of db.vocabulary)if(/^(?:[A-Z][a-z]?[0-9]*){2,}[+-]?$/.test(g[0])&&g[0].length>=3)formulas.add(g[0])
fs.writeFileSync('dist/data/scope.json',JSON.stringify({terms:[...terms].sort((a,b)=>b.length-a.length),formulas:[...formulas].sort()}))

