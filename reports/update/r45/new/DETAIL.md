# 候选发行版分项实测

构建号 d628440b6f6aef3d，场景 75ca6398b267311f。Firefox 153.0，断网，视口 1366 × 768 CSS px。

[导出的文件和输入指纹](export.json) · [首次点按](first/actual.json) · [逐步触控与数值](run/operation.json) · [补充边界](edge/actual.json)

每行可用编号回查原始数据。按 V01、V02、V03 顺序打开隔离副本。每个文件内按表从上至下执行。触控通过 Firefox 的模拟触屏完成，配比和进度条通过控件 input 事件精确赋值。原始操作数组 steps 记录触控动作、坐标框、标题、输入值及实时资源，traceEnd 是该项结束时已记录的操作数。

## 文件映射

|文件|初始资源|名称|主来源及同一文件携带的其他来源|SHA-256|
|---|---|---|---|---|
|V01.html|demos/ions|氯化银沉淀|B1-P61、B1-P58|73746ce334b24068e33c5529ad92e34e050bf0e1797238fd69e5d659886b8d37|
|V02.html|demos/cell|双液铜锌原电池|B3-P14、B3-P24、B3-P25|2e70ddddb3c7bb9f6f64604ee48d6add9f51ae94d7c8ade5688f202e0c8351e6|
|V03.html|demos/cell/electrolysis|电解熔融氯化钠|B3-P24、B3-P14、B3-P25|adb7422a94870ccc1c14d06a2b5cfa8544bd85fd64a0329dbc28bafdf5e52555|

## 首次点击，保留原始观察

|文件|实际资源|操作|预期|检测结果|级别与结论|
|---|---|---|---|---|---|
|V01.html|demos/ions|直接点 page:0:58|在本地展示相应教材原页。|必修一 · 第 58 页 · PDF 第 64 页 复位 旋转，图片 1 张。[截图](first/V01.html.jpg)|P2 通过|
|V02.html|demos/cell/electrolysis|切换到熔融电解，再点 page:2:25|在本地展示相应教材原页。|选择性必修 1 · 第 25 页 · PDF 第 31 页 复位 旋转，图片 1 张。[截图](first/V02.html.jpg)|P2 通过|
|V03.html|demos/cell/electrolysis|直接点 page:2:25|在本地展示相应教材原页。|选择性必修 1 · 第 25 页 · PDF 第 31 页 复位 旋转，图片 1 张。[截图](first/V03.html.jpg)|P2 通过|

## 边界与复现

模型说明中的溶度积提示属于同一主题。跨主题导航的定位提示按文件范围单独记录。跨主题条目只验证定位提示，不代表可离线查看该图。顶栏讲解与当前画面的关系也单列，不参与原页字节比对。

|文件与资源|操作|预期|实际|级别与结论|
|---|---|---|---|---|
|V01.html → demos/ions|precipHelp|同主题说明应提示难溶近似、晶格和速度边界。|离子计数的边界  假定混合后离子积远大于 AgCl 的溶度积，忽略微量残余、络合和光分解。按化学计量近似计数，显示 0 份并不代表真实浓度严格为零。  符号位置用于说明离子重新分布。底部交错排列代表晶格局部，未画水和溶剂化层。移动路径与时间为分步讲解设计，不表示真实的扩散、成核或沉降 [弹窗](edge/ions-help.jpg)|P0 通过|
|V01.html → demos/ions|precipHelp → page:2:120|说明内第 120 页应显示原页和 PDF 第 126 页。|教材定位 选择性必修 1 · 第 120 页 · PDF 第 126 页  这份演示只带入所选主题关联的原页。其他内容请在化学视界的教材库中查看。 [弹窗](edge/ions-help-P120.jpg)|P2 失败|
|V01.html → demos/cell|demoNav:cell → page:2:14|切换到另一课题时，未带入的原页应解释如何查看。|教材定位 选择性必修 1 · 第 14 页 · PDF 第 20 页  这份演示只带入所选主题关联的原页。其他内容请在化学视界的教材库中查看。 [弹窗](edge/other-topic-B3P14.jpg)|P2 通过（范围提示）|
|V01.html → demos/cell/electrolysis|demoNav:cell → cellTab:electrolysis → page:2:25|切换到另一课题时，未带入的原页应解释如何查看。|教材定位 选择性必修 1 · 第 25 页 · PDF 第 31 页  这份演示只带入所选主题关联的原页。其他内容请在化学视界的教材库中查看。 [弹窗](edge/other-topic-B3P25.jpg)|P2 通过（范围提示）|
|V02.html → demos/cell/electrolysis|cellTab:electrolysis → visualGuide|切换后顶栏和讲解卡对应当前装置，或明确说明是原课参考。|教学参考 双液铜锌原电池  切换外电路与盐桥，观察电子和离子的运动方向。  微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。  关联教材 选择性必修 1 · 第 14 页 选择性必修 1 · 第 24 页 选择性必修 1 · 第 25 页  数值、模型或推演的适用范围见演示 [当前画面](run/V02-electrolysis-mode.jpg) [弹窗](edge/electrolysis-from-other-mode.jpg)|P2 失败|
|V02.html → demos/ions|demoNav:ions → page:0:58|切换到另一课题时，未带入的原页应解释如何查看。|教材定位 必修一 · 第 58 页 · PDF 第 64 页  这份演示只带入所选主题关联的原页。其他内容请在化学视界的教材库中查看。 [弹窗](edge/other-topic-B1P58.jpg)|P2 通过（范围提示）|
|V03.html → demos/cell|cellTab:battery → visualGuide|切换后顶栏和讲解卡对应当前装置，或明确说明是原课参考。|教学参考 电解熔融氯化钠  区分导线和熔融电解质中的载流粒子，观察阴极和阳极产物。  微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。  关联教材 选择性必修 1 · 第 24 页 选择性必修 1 · 第 14 页 选择性必修 1 · 第 25 页  数值、模型或推演的适用 [当前画面](run/V03-battery-mode.jpg) [弹窗](edge/battery-from-other-mode.jpg)|P2 失败|

### 原书方向恢复

原页放大、顺时针旋转一次，再点复位。之后继续旋转三次，再旋转一次并关闭原页，最后重新打开。[矩阵与内容指纹](upright/actual.json)保留各次显示尺寸及位置。

|文件与页码|初始正向|复位恢复正向|继续转三次恢复正向|关闭重新打开恢复正向|
|---|---|---|---|---|
|V01.html B1-P61|[初始图](upright/B1-P61-original.jpg)|[P2 失败](upright/B1-P61-reset.jpg)|[P2 通过](upright/B1-P61-cycle.jpg)|[P2 通过](upright/B1-P61-reopen.jpg)|
|V02.html B3-P14|[初始图](upright/B3-P14-original.jpg)|[P2 失败](upright/B3-P14-reset.jpg)|[P2 通过](upright/B3-P14-cycle.jpg)|[P2 通过](upright/B3-P14-reopen.jpg)|
|V03.html B3-P24|[初始图](upright/B3-P24-original.jpg)|[P2 失败](upright/B3-P24-reset.jpg)|[P2 通过](upright/B3-P24-cycle.jpg)|[P2 通过](upright/B3-P24-reopen.jpg)|

## 同文件实际演示与页图

主表每次开窗、关窗、复位分别记录。表内页图角度项只评价原页窗口的复位，独立于是否展示正确教材原图。出现旋转失败仍继续关闭和回到演示。

### V01.html · demos/ions

|编号与级别|实际资源|操作|预期|实际与原始截图|结论|
|---|---|---|---|---|---|
|V01-entry P0|demos/ions|退出上一页后用全新断网上下文打开独立 HTML。|本地 file 路径直接进入目标演示。|{"offline": true, "local": true, "asset": "demos/ions"}|通过|
|V01-ions-play P0|demos/ions|氯化银 → 播放 → 暂停 → 继续 → 暂停。|暂停后进度不变，继续后进度上升。|暂停 6，再次读取 6，继续后 11。|通过|
|V01-ions-mass P0|demos/ions|氯化银，硝酸银 4 份、氯化钠 3 份，滑块至末态。|Ag⁺、NO₃⁻、Na⁺、Cl⁻、AgCl 依次为 1、4、3、0、3 份，白色沉淀。|溶液中剩余份数 Ag⁺ 1 NO₃⁻ 4 Na⁺ 3 Cl⁻ 0 AgCl 固体 3 份。白色沉淀、净离子式和微观示意均有显示。  [浏览器截图](run/V01-ions-mass.jpg)|通过|
|V01-ions-sidebar-B1-P58 P2|demos/ions|氯化银 → 侧栏 → page:0:58 → 放大、旋转、复位（有图时）|B1-P58 对应 PDF 第 64 页，解码图与原书资源字节相同。放大、旋转生效。|B1-P58，必修一 · 第 58 页 · PDF 第 64 页，1449 × 2048，SHA-256 前 12 位 150834c33736 [原页](run/V01-ions-sidebar-B1-P58-decoded.jpg)|通过|
|V01-ions-sidebar-B1-P58-orientation P2|demos/ions|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|初始 429.5 × 607.0，操作后 857.9 × 607.0 CSS px。  [浏览器截图](run/V01-ions-sidebar-B1-P58-orientation.jpg)|失败|
|V01-ions-sidebar-B1-P58-return P1|demos/ions|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 100|通过|
|V01-ions-sources P2|demos/ions|氯化银 → 教学参考。|链接与所导出文件的原书清单一致。|关联 B1-P61、B1-P58。此项只比对文件内图像清单。|通过|
|V01-ions-guide-B1-P61 P2|demos/ions|氯化银 → 教学参考 → source:B1-P61 → 放大、旋转、复位（有图时）|B1-P61 对应 PDF 第 67 页，解码图与原书资源字节相同。放大、旋转生效。|B1-P61，必修一 · 第 61 页 · PDF 第 67 页，1449 × 2048，SHA-256 前 12 位 233b56c1364b|通过|
|V01-ions-guide-B1-P61-orientation P2|demos/ions|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|初始 429.5 × 607.0，操作后 857.9 × 607.0 CSS px。  [浏览器截图](run/V01-ions-guide-B1-P61-orientation.jpg)|失败|
|V01-ions-guide-B1-P61-return P1|demos/ions|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 100|通过|
|V01-ions-guide-B1-P58 P2|demos/ions|氯化银 → 教学参考 → source:B1-P58|B1-P58 对应 PDF 第 64 页，解码图与原书资源字节相同。|B1-P58，必修一 · 第 58 页 · PDF 第 64 页，1449 × 2048，SHA-256 前 12 位 150834c33736|通过|
|V01-ions-guide-B1-P58-return P1|demos/ions|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 100|通过|
|V01-ions-reset P1|demos/ions|实验复原 → 顶栏复位。|实验保留 4∶3 的配比重播，顶栏恢复默认 4∶4。|{"experiment": [4, 3, 0], "initial": [4, 4, 0]}|通过|

### V02.html · demos/cell

|编号与级别|实际资源|操作|预期|实际与原始截图|结论|
|---|---|---|---|---|---|
|V02-entry P0|demos/cell|退出上一页后用全新断网上下文打开独立 HTML。|本地 file 路径直接进入目标演示。|{"offline": true, "local": true, "asset": "demos/cell"}|通过|
|V02-battery-mode P0|demos/cell|打开或切到原电池，检查半反应式、介质、极性、迁移方向。|应显示 阳极·氧化、阴极·还原、微观示意、Zn→Zn²⁺+2e⁻、Cu²⁺+2e⁻→Cu、KCl盐桥、电子从锌极沿导线流向铜极、阴离子移向锌半电池，阳离子移向铜半电池，进度置零。|缺少的用语 []，进度 0。主图与顶栏用语差异见边界表。  [浏览器截图](run/V02-battery-mode.jpg)|通过|
|V02-battery-play P0|demos/cell|原电池 → 播放 → 暂停 → 继续 → 暂停。|暂停后进度不变，继续后进度上升。|暂停 17，再次读取 17，继续后 55。|通过|
|V02-battery-switchCell P0|demos/cell|原电池断开外电路再接通。|断开显示持续电流为零，阻止播放和拖动，恢复后可继续。|外电路断开，持续电流为零。播放与进度禁用 True，恢复可用 True|通过|
|V02-battery-bridge P0|demos/cell|原电池移除盐桥再放回。|断开显示持续电流为零，阻止播放和拖动，恢复后可继续。|盐桥移除，持续电流为零。播放与进度禁用 True，恢复可用 True|通过|
|V02-battery-mass P0|demos/cell|原电池，滑块至 100%。|转移 0.04000 mol 电子，锌减轻 1.308 g，铜增重 1.271 g。|{"text": "转移电子 0.04000 mol 锌极减轻 1.308 g 铜极增重 1.271 g", "status": "本段演示结束"}  [浏览器截图](run/V02-battery-mass.jpg)|通过|
|V02-battery-sidebar-B3-P14 P2|demos/cell|原电池 → 侧栏 → page:2:14 → 放大、旋转、复位（有图时）|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。放大、旋转生效。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页，1449 × 2048，SHA-256 前 12 位 622fdb2ac725 [原页](run/V02-battery-sidebar-B3-P14-decoded.jpg)|通过|
|V02-battery-sidebar-B3-P14-orientation P2|demos/cell|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|初始 429.5 × 607.0，操作后 857.9 × 607.0 CSS px。  [浏览器截图](run/V02-battery-sidebar-B3-P14-orientation.jpg)|失败|
|V02-battery-sidebar-B3-P14-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-battery-sources P2|demos/cell|原电池 → 教学参考。|链接与所导出文件的原书清单一致。|关联 B3-P14、B3-P24、B3-P25。此项只比对文件内图像清单。|通过|
|V02-battery-guide-B3-P14 P2|demos/cell|原电池 → 教学参考 → source:B3-P14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页，1449 × 2048，SHA-256 前 12 位 622fdb2ac725|通过|
|V02-battery-guide-B3-P14-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-battery-guide-B3-P24 P2|demos/cell|原电池 → 教学参考 → source:B3-P24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页，1449 × 2048，SHA-256 前 12 位 3b0bd7c99562|通过|
|V02-battery-guide-B3-P24-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-battery-guide-B3-P25 P2|demos/cell|原电池 → 教学参考 → source:B3-P25|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页，1449 × 2048，SHA-256 前 12 位 9f16cd8b3800|通过|
|V02-battery-guide-B3-P25-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-battery-explain P0|demos/cell|原电池 → 模型说明。|说明时间、数目、尺度和电流效率假设，区分教学示意和操作。|电路与物质变化  按每转移 2 mol 电子计，原电池消耗 1 mol 锌并析出 1 mol 铜。熔盐电解生成 2 mol 钠与 1 mol 氯气。以电流效率 100% 为例，假定反应物足量，锌、铜的摩尔质量分别取 65.38、63.55 g/mol。  粒子符号循环|通过|
|V02-battery-help-B3-P14 P2|demos/cell|原电池 → 模型说明 → page:2:14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页，1449 × 2048，SHA-256 前 12 位 622fdb2ac725|通过|
|V02-battery-help-B3-P14-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-battery-help-B3-P24 P2|demos/cell|原电池 → 模型说明 → page:2:24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页，1449 × 2048，SHA-256 前 12 位 3b0bd7c99562|通过|
|V02-battery-help-B3-P24-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-battery-reset P0|demos/cell|原电池 → 实验复原。|进度、电子与产物恢复至零，保持所选电池。|{"progress": 0, "text": "转移电子 0.00000 mol 锌极减轻 0.000 g 铜极增重 0.000 g"}|通过|
|V02-electrolysis-mode P0|demos/cell/electrolysis|打开或切到熔融电解，检查半反应式、介质、极性、迁移方向。|应显示 阳极·氧化、阴极·还原、微观示意、熔融NaCl、石墨（+）、铁（−）、2Cl⁻→Cl₂↑+2e⁻、2Na⁺+2e⁻→2Na、这里没有水参与，进度置零。|缺少的用语 []，进度 0。主图与顶栏用语差异见边界表。  [浏览器截图](run/V02-electrolysis-mode.jpg)|通过|
|V02-electrolysis-play P0|demos/cell/electrolysis|熔融电解 → 播放 → 暂停 → 继续 → 暂停。|暂停后进度不变，继续后进度上升。|暂停 17，再次读取 17，继续后 43。|通过|
|V02-electrolysis-switchCell P0|demos/cell/electrolysis|熔融电解断开外电路再接通。|断开显示持续电流为零，阻止播放和拖动，恢复后可继续。|外电路断开，持续电流为零。播放与进度禁用 True，恢复可用 True|通过|
|V02-electrolysis-mass P0|demos/cell/electrolysis|熔融电解，滑块至 100%。|转移 0.04000 mol 电子，生成氯气 0.02000 mol、钠 0.04000 mol。|{"text": "转移电子 0.04000 mol 生成 Cl₂ 0.02000 mol 生成 Na 0.04000 mol", "status": "本段演示结束"}  [浏览器截图](run/V02-electrolysis-mass.jpg)|通过|
|V02-electrolysis-sidebar-B3-P24 P2|demos/cell/electrolysis|熔融电解 → 侧栏 → page:2:24 → 放大、旋转、复位（有图时）|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。放大、旋转生效。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页，1449 × 2048，SHA-256 前 12 位 3b0bd7c99562 [原页](run/V02-electrolysis-sidebar-B3-P24-decoded.jpg)|通过|
|V02-electrolysis-sidebar-B3-P24-orientation P2|demos/cell/electrolysis|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|初始 429.5 × 607.0，操作后 857.9 × 607.0 CSS px。  [浏览器截图](run/V02-electrolysis-sidebar-B3-P24-orientation.jpg)|失败|
|V02-electrolysis-sidebar-B3-P24-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-electrolysis-sidebar-B3-P25 P2|demos/cell/electrolysis|熔融电解 → 侧栏 → page:2:25 → 放大、旋转、复位（有图时）|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。放大、旋转生效。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页，1449 × 2048，SHA-256 前 12 位 9f16cd8b3800 [原页](run/V02-electrolysis-sidebar-B3-P25-decoded.jpg)|通过|
|V02-electrolysis-sidebar-B3-P25-orientation P2|demos/cell/electrolysis|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|初始 429.5 × 607.0，操作后 857.9 × 607.0 CSS px。  [浏览器截图](run/V02-electrolysis-sidebar-B3-P25-orientation.jpg)|失败|
|V02-electrolysis-sidebar-B3-P25-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-electrolysis-sources P2|demos/cell/electrolysis|熔融电解 → 教学参考。|链接与所导出文件的原书清单一致。|关联 B3-P14、B3-P24、B3-P25。此项只比对文件内图像清单。|通过|
|V02-electrolysis-guide-B3-P14 P2|demos/cell/electrolysis|熔融电解 → 教学参考 → source:B3-P14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页，1449 × 2048，SHA-256 前 12 位 622fdb2ac725|通过|
|V02-electrolysis-guide-B3-P14-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-electrolysis-guide-B3-P24 P2|demos/cell/electrolysis|熔融电解 → 教学参考 → source:B3-P24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页，1449 × 2048，SHA-256 前 12 位 3b0bd7c99562|通过|
|V02-electrolysis-guide-B3-P24-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-electrolysis-guide-B3-P25 P2|demos/cell/electrolysis|熔融电解 → 教学参考 → source:B3-P25|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页，1449 × 2048，SHA-256 前 12 位 9f16cd8b3800|通过|
|V02-electrolysis-guide-B3-P25-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-electrolysis-explain P0|demos/cell/electrolysis|熔融电解 → 模型说明。|说明时间、数目、尺度和电流效率假设，区分教学示意和操作。|电路与物质变化  按每转移 2 mol 电子计，原电池消耗 1 mol 锌并析出 1 mol 铜。熔盐电解生成 2 mol 钠与 1 mol 氯气。以电流效率 100% 为例，假定反应物足量，锌、铜的摩尔质量分别取 65.38、63.55 g/mol。  粒子符号循环|通过|
|V02-electrolysis-help-B3-P14 P2|demos/cell/electrolysis|熔融电解 → 模型说明 → page:2:14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页，1449 × 2048，SHA-256 前 12 位 622fdb2ac725|通过|
|V02-electrolysis-help-B3-P14-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-electrolysis-help-B3-P24 P2|demos/cell/electrolysis|熔融电解 → 模型说明 → page:2:24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页，1449 × 2048，SHA-256 前 12 位 3b0bd7c99562|通过|
|V02-electrolysis-help-B3-P24-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V02-electrolysis-reset P0|demos/cell/electrolysis|熔融电解 → 实验复原。|进度、电子与产物恢复至零，保持所选电池。|{"progress": 0, "text": "转移电子 0.00000 mol 生成 Cl₂ 0.00000 mol 生成 Na 0.00000 mol"}|通过|
|V02-returned-sidebar-B3-P14 P2|demos/cell|原电池 → 侧栏 → page:2:14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页，1449 × 2048，SHA-256 前 12 位 622fdb2ac725 [原页](run/V02-returned-sidebar-B3-P14-decoded.jpg)|通过|
|V02-returned-sidebar-B3-P14-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 0|通过|
|V02-initial P1|demos/cell|再切换到另一装置，点顶栏复位。|返回初始文件的装置和起始步骤，仍在同一文件。|{"mode": "demos/cell", "progress": 0, "sameFile": true}|通过|

### V03.html · demos/cell/electrolysis

|编号与级别|实际资源|操作|预期|实际与原始截图|结论|
|---|---|---|---|---|---|
|V03-entry P0|demos/cell/electrolysis|退出上一页后用全新断网上下文打开独立 HTML。|本地 file 路径直接进入目标演示。|{"offline": true, "local": true, "asset": "demos/cell/electrolysis"}|通过|
|V03-electrolysis-mode P0|demos/cell/electrolysis|打开或切到熔融电解，检查半反应式、介质、极性、迁移方向。|应显示 阳极·氧化、阴极·还原、微观示意、熔融NaCl、石墨（+）、铁（−）、2Cl⁻→Cl₂↑+2e⁻、2Na⁺+2e⁻→2Na、这里没有水参与，进度置零。|缺少的用语 []，进度 0。主图与顶栏用语差异见边界表。  [浏览器截图](run/V03-electrolysis-mode.jpg)|通过|
|V03-electrolysis-play P0|demos/cell/electrolysis|熔融电解 → 播放 → 暂停 → 继续 → 暂停。|暂停后进度不变，继续后进度上升。|暂停 23，再次读取 23，继续后 42。|通过|
|V03-electrolysis-switchCell P0|demos/cell/electrolysis|熔融电解断开外电路再接通。|断开显示持续电流为零，阻止播放和拖动，恢复后可继续。|外电路断开，持续电流为零。播放与进度禁用 True，恢复可用 True|通过|
|V03-electrolysis-mass P0|demos/cell/electrolysis|熔融电解，滑块至 100%。|转移 0.04000 mol 电子，生成氯气 0.02000 mol、钠 0.04000 mol。|{"text": "转移电子 0.04000 mol 生成 Cl₂ 0.02000 mol 生成 Na 0.04000 mol", "status": "本段演示结束"}  [浏览器截图](run/V03-electrolysis-mass.jpg)|通过|
|V03-electrolysis-sidebar-B3-P24 P2|demos/cell/electrolysis|熔融电解 → 侧栏 → page:2:24 → 放大、旋转、复位（有图时）|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。放大、旋转生效。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页，1449 × 2048，SHA-256 前 12 位 3b0bd7c99562 [原页](run/V03-electrolysis-sidebar-B3-P24-decoded.jpg)|通过|
|V03-electrolysis-sidebar-B3-P24-orientation P2|demos/cell/electrolysis|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|初始 429.5 × 607.0，操作后 857.9 × 607.0 CSS px。  [浏览器截图](run/V03-electrolysis-sidebar-B3-P24-orientation.jpg)|失败|
|V03-electrolysis-sidebar-B3-P24-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-electrolysis-sidebar-B3-P25 P2|demos/cell/electrolysis|熔融电解 → 侧栏 → page:2:25 → 放大、旋转、复位（有图时）|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。放大、旋转生效。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页，1449 × 2048，SHA-256 前 12 位 9f16cd8b3800 [原页](run/V03-electrolysis-sidebar-B3-P25-decoded.jpg)|通过|
|V03-electrolysis-sidebar-B3-P25-orientation P2|demos/cell/electrolysis|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|初始 429.5 × 607.0，操作后 857.9 × 607.0 CSS px。  [浏览器截图](run/V03-electrolysis-sidebar-B3-P25-orientation.jpg)|失败|
|V03-electrolysis-sidebar-B3-P25-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-electrolysis-sources P2|demos/cell/electrolysis|熔融电解 → 教学参考。|链接与所导出文件的原书清单一致。|关联 B3-P24、B3-P14、B3-P25。此项只比对文件内图像清单。|通过|
|V03-electrolysis-guide-B3-P24 P2|demos/cell/electrolysis|熔融电解 → 教学参考 → source:B3-P24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页，1449 × 2048，SHA-256 前 12 位 3b0bd7c99562|通过|
|V03-electrolysis-guide-B3-P24-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-electrolysis-guide-B3-P14 P2|demos/cell/electrolysis|熔融电解 → 教学参考 → source:B3-P14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页，1449 × 2048，SHA-256 前 12 位 622fdb2ac725|通过|
|V03-electrolysis-guide-B3-P14-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-electrolysis-guide-B3-P25 P2|demos/cell/electrolysis|熔融电解 → 教学参考 → source:B3-P25|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页，1449 × 2048，SHA-256 前 12 位 9f16cd8b3800|通过|
|V03-electrolysis-guide-B3-P25-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-electrolysis-explain P0|demos/cell/electrolysis|熔融电解 → 模型说明。|说明时间、数目、尺度和电流效率假设，区分教学示意和操作。|电路与物质变化  按每转移 2 mol 电子计，原电池消耗 1 mol 锌并析出 1 mol 铜。熔盐电解生成 2 mol 钠与 1 mol 氯气。以电流效率 100% 为例，假定反应物足量，锌、铜的摩尔质量分别取 65.38、63.55 g/mol。  粒子符号循环|通过|
|V03-electrolysis-help-B3-P14 P2|demos/cell/electrolysis|熔融电解 → 模型说明 → page:2:14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页，1449 × 2048，SHA-256 前 12 位 622fdb2ac725|通过|
|V03-electrolysis-help-B3-P14-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-electrolysis-help-B3-P24 P2|demos/cell/electrolysis|熔融电解 → 模型说明 → page:2:24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页，1449 × 2048，SHA-256 前 12 位 3b0bd7c99562|通过|
|V03-electrolysis-help-B3-P24-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-electrolysis-reset P0|demos/cell/electrolysis|熔融电解 → 实验复原。|进度、电子与产物恢复至零，保持所选电池。|{"progress": 0, "text": "转移电子 0.00000 mol 生成 Cl₂ 0.00000 mol 生成 Na 0.00000 mol"}|通过|
|V03-battery-mode P0|demos/cell|打开或切到原电池，检查半反应式、介质、极性、迁移方向。|应显示 阳极·氧化、阴极·还原、微观示意、Zn→Zn²⁺+2e⁻、Cu²⁺+2e⁻→Cu、KCl盐桥、电子从锌极沿导线流向铜极、阴离子移向锌半电池，阳离子移向铜半电池，进度置零。|缺少的用语 []，进度 0。主图与顶栏用语差异见边界表。  [浏览器截图](run/V03-battery-mode.jpg)|通过|
|V03-battery-play P0|demos/cell|原电池 → 播放 → 暂停 → 继续 → 暂停。|暂停后进度不变，继续后进度上升。|暂停 34，再次读取 34，继续后 51。|通过|
|V03-battery-switchCell P0|demos/cell|原电池断开外电路再接通。|断开显示持续电流为零，阻止播放和拖动，恢复后可继续。|外电路断开，持续电流为零。播放与进度禁用 True，恢复可用 True|通过|
|V03-battery-bridge P0|demos/cell|原电池移除盐桥再放回。|断开显示持续电流为零，阻止播放和拖动，恢复后可继续。|盐桥移除，持续电流为零。播放与进度禁用 True，恢复可用 True|通过|
|V03-battery-mass P0|demos/cell|原电池，滑块至 100%。|转移 0.04000 mol 电子，锌减轻 1.308 g，铜增重 1.271 g。|{"text": "转移电子 0.04000 mol 锌极减轻 1.308 g 铜极增重 1.271 g", "status": "本段演示结束"}  [浏览器截图](run/V03-battery-mass.jpg)|通过|
|V03-battery-sidebar-B3-P14 P2|demos/cell|原电池 → 侧栏 → page:2:14 → 放大、旋转、复位（有图时）|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。放大、旋转生效。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页，1449 × 2048，SHA-256 前 12 位 622fdb2ac725 [原页](run/V03-battery-sidebar-B3-P14-decoded.jpg)|通过|
|V03-battery-sidebar-B3-P14-orientation P2|demos/cell|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|初始 429.5 × 607.0，操作后 857.9 × 607.0 CSS px。  [浏览器截图](run/V03-battery-sidebar-B3-P14-orientation.jpg)|失败|
|V03-battery-sidebar-B3-P14-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-battery-sources P2|demos/cell|原电池 → 教学参考。|链接与所导出文件的原书清单一致。|关联 B3-P24、B3-P14、B3-P25。此项只比对文件内图像清单。|通过|
|V03-battery-guide-B3-P24 P2|demos/cell|原电池 → 教学参考 → source:B3-P24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页，1449 × 2048，SHA-256 前 12 位 3b0bd7c99562|通过|
|V03-battery-guide-B3-P24-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-battery-guide-B3-P14 P2|demos/cell|原电池 → 教学参考 → source:B3-P14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页，1449 × 2048，SHA-256 前 12 位 622fdb2ac725|通过|
|V03-battery-guide-B3-P14-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-battery-guide-B3-P25 P2|demos/cell|原电池 → 教学参考 → source:B3-P25|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页，1449 × 2048，SHA-256 前 12 位 9f16cd8b3800|通过|
|V03-battery-guide-B3-P25-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-battery-explain P0|demos/cell|原电池 → 模型说明。|说明时间、数目、尺度和电流效率假设，区分教学示意和操作。|电路与物质变化  按每转移 2 mol 电子计，原电池消耗 1 mol 锌并析出 1 mol 铜。熔盐电解生成 2 mol 钠与 1 mol 氯气。以电流效率 100% 为例，假定反应物足量，锌、铜的摩尔质量分别取 65.38、63.55 g/mol。  粒子符号循环|通过|
|V03-battery-help-B3-P14 P2|demos/cell|原电池 → 模型说明 → page:2:14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页，1449 × 2048，SHA-256 前 12 位 622fdb2ac725|通过|
|V03-battery-help-B3-P14-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-battery-help-B3-P24 P2|demos/cell|原电池 → 模型说明 → page:2:24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页，1449 × 2048，SHA-256 前 12 位 3b0bd7c99562|通过|
|V03-battery-help-B3-P24-return P1|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 1000|通过|
|V03-battery-reset P0|demos/cell|原电池 → 实验复原。|进度、电子与产物恢复至零，保持所选电池。|{"progress": 0, "text": "转移电子 0.00000 mol 锌极减轻 0.000 g 铜极增重 0.000 g"}|通过|
|V03-returned-sidebar-B3-P24 P2|demos/cell/electrolysis|熔融电解 → 侧栏 → page:2:24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页，1449 × 2048，SHA-256 前 12 位 3b0bd7c99562 [原页](run/V03-returned-sidebar-B3-P24-decoded.jpg)|通过|
|V03-returned-sidebar-B3-P24-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 0|通过|
|V03-returned-sidebar-B3-P25 P2|demos/cell/electrolysis|熔融电解 → 侧栏 → page:2:25|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页，1449 × 2048，SHA-256 前 12 位 9f16cd8b3800 [原页](run/V03-returned-sidebar-B3-P25-decoded.jpg)|通过|
|V03-returned-sidebar-B3-P25-return P1|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|关闭 True，同装置 True，同文件 True，原进度 0|通过|
|V03-initial P1|demos/cell/electrolysis|再切换到另一装置，点顶栏复位。|返回初始文件的装置和起始步骤，仍在同一文件。|{"mode": "demos/cell/electrolysis", "progress": 0, "sameFile": true}|通过|

### 运行边界

主表直接结果为 103 项通过、8 项失败。原始操作 183 条，外部请求 0 条，脚本异常 0 条。首次点按与边界测试单独列示，不累计成总评分。

真实希沃、物理断网、Windows 和 PowerPoint 原生放映均待实机验证。
