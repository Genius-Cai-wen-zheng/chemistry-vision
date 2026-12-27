# 单文件实测明细

[R46 实测](old/cross/operation.json) · [R47 主流程](new/run/operation.json) · [R47 扩展流程](new/cross/operation.json) · [R47 两种宽度](new/markers/actual.json) · [原书复算](origins.json)

## 原 P2 对照

保持相同的五个初始文件、操作脚本与浏览器模拟条件，复核跨专题后，未嵌入图片的侧栏按钮是否提前提示定位。位置提示应在原页按钮上，不能等点进去后才知道。R46 日志为当时的原始观测，未重新跑出或覆盖。R47 文件使用新模板，解压与重跑方式见 REPLAY.md。

|文件与资源|操作|预期|R46|R47|
|---|---|---|---|---|
|V01-toBattery-direct-label demos/cell|回查该入口点按前的可见文字。|跨题纯定位按钮预先标明定位，避免误认为自带原图。|P2 失败。点按前显示“选择性必修 1 · 第 14 页”，点按后弹出定位。 [点按前](old/cross/V01-toBattery-heading.jpg)|P2 通过。点按前显示“选择性必修 1 · 第 14 页 定位”，点按后弹出定位。 [点按前](new/cross/V01-toBattery-heading.jpg)|
|V01-toElectrolysis-direct-label demos/cell/electrolysis|回查该入口点按前的可见文字。|跨题纯定位按钮预先标明定位，避免误认为自带原图。|P2 失败。点按前显示“选择性必修 1 · 第 25 页”，点按后弹出定位。 [点按前](old/cross/V01-toElectrolysis-heading.jpg)|P2 通过。点按前显示“选择性必修 1 · 第 25 页 定位”，点按后弹出定位。 [点按前](new/cross/V01-toElectrolysis-heading.jpg)|
|V02-toIons-direct-label demos/ions|回查该入口点按前的可见文字。|跨题纯定位按钮预先标明定位，避免误认为自带原图。|P2 失败。点按前显示“必修一 · 第 58 页”，点按后弹出定位。 [点按前](old/cross/V02-toIons-heading.jpg)|P2 通过。点按前显示“必修一 · 第 58 页 定位”，点按后弹出定位。 [点按前](new/cross/V02-toIons-heading.jpg)|

## 切换宽度、原图和定位提示

按 steps 中的控件编号顺次点按。每种宽度重新打开同一批本地文件，在原课、跨课及隐藏说明弹窗中检查实际状态，关闭并复位。控件不小于 44 × 44 CSS 像素是项目建议。定位字样是按钮的一部分，不是单独的点击区。

|编号与文件|当前主题与动作|预期|点按前及控件宽高|实际窗口与复位|级别与结论|
|---|---|---|---|---|---|
|1024-01 V01.html|demos/ions page:0:58|B1-P58 原图，无定位标签|必修一 · 第 58 页 164.3×44.0 [点按前](new/markers/1024-01-before.jpg)|必修一 · 第 58 页 · PDF 第 64 页，图像 1，复位 True|P2 通过|
|1024-02 V01.html|demos/ions precipHelp → page:2:120|B3-P120 原图，无定位标签|选择性必修 1 · 第 120 页 211.3×44.0 [点按前](new/markers/1024-02-before.jpg)|选择性必修 1 · 第 120 页 · PDF 第 126 页，图像 1，复位 True|P2 通过|
|1024-03 V01.html|demos/cell demoNav:cell → page:2:14|B3-P14 仅定位，预先标明|选择性必修 1 · 第 14 页 定位 242.2×44.0 [点按前](new/markers/1024-03-before.jpg)|教材定位，图像 0，复位 True [截图](new/markers/1024-03-after.jpg)|P2 通过|
|1024-04 V01.html|demos/cell demoNav:cell → cellExplain → page:2:24|B3-P24 仅定位，预先标明|选择性必修 1 · 第 24 页 定位 242.2×44.0 [点按前](new/markers/1024-04-before.jpg)|教材定位，图像 0，复位 True|P2 通过|
|1024-05 V01.html|demos/cell/electrolysis demoNav:cell → cellTab:electrolysis → page:2:25|B3-P25 仅定位，预先标明|选择性必修 1 · 第 25 页 定位 242.2×44.0 [点按前](new/markers/1024-05-before.jpg)|教材定位，图像 0，复位 True [截图](new/markers/1024-05-after.jpg)|P2 通过|
|1024-06 V02.html|demos/cell/electrolysis cellTab:electrolysis → page:2:25|B3-P25 原图，无定位标签|选择性必修 1 · 第 25 页 203.2×44.0 [点按前](new/markers/1024-06-before.jpg)|选择性必修 1 · 第 25 页 · PDF 第 31 页，图像 1，复位 True|P2 通过|
|1024-07 V02.html|demos/ions demoNav:ions → page:0:58|B1-P58 仅定位，预先标明|必修一 · 第 58 页 定位 203.3×44.0 [点按前](new/markers/1024-07-before.jpg)|教材定位，图像 0，复位 True [截图](new/markers/1024-07-after.jpg)|P2 通过|
|1024-08 V02.html|demos/ions demoNav:ions → precipHelp → page:2:120|B3-P120 仅定位，预先标明|选择性必修 1 · 第 120 页 定位 250.3×44.0 [点按前](new/markers/1024-08-before.jpg)|教材定位，图像 0，复位 True|P2 通过|
|1024-09 V02.html|demos/balance demoNav:balance → eqNote → page:2:85|B3-P85 仅定位，预先标明|选择性必修 1 · 第 85 页 定位 242.2×44.0 [点按前](new/markers/1024-09-before.jpg)|教材定位，图像 0，复位 True|P2 通过|
|1024-10 V03.html|demos/cell cellTab:battery → page:2:14|B3-P14 原图，无定位标签|选择性必修 1 · 第 14 页 203.2×44.0 [点按前](new/markers/1024-10-before.jpg)|选择性必修 1 · 第 14 页 · PDF 第 20 页，图像 1，复位 True|P2 通过|
|1024-11 V04.html|demos/balance eqNote → page:2:85|B3-P85 原图，无定位标签|选择性必修 1 · 第 85 页 203.2×44.0 [点按前](new/markers/1024-11-before.jpg)|选择性必修 1 · 第 85 页 · PDF 第 91 页，图像 1，复位 True|P2 通过|
|1024-12 V05.html|table eInfo → page:1:14|B2-P14 原图，无定位标签|必修二 · 第 14 页 164.3×44.0 [点按前](new/markers/1024-12-before.jpg)|必修二 · 第 14 页 · PDF 第 21 页，图像 1，复位 True|P2 通过|
|1366-01 V01.html|demos/ions page:0:58|B1-P58 原图，无定位标签|必修一 · 第 58 页 168.9×44.0 见日志|必修一 · 第 58 页 · PDF 第 64 页，图像 1，复位 True|P2 通过|
|1366-02 V01.html|demos/ions precipHelp → page:2:120|B3-P120 原图，无定位标签|选择性必修 1 · 第 120 页 217.3×44.4 见日志|选择性必修 1 · 第 120 页 · PDF 第 126 页，图像 1，复位 True|P2 通过|
|1366-03 V01.html|demos/cell demoNav:cell → page:2:14|B3-P14 仅定位，预先标明|选择性必修 1 · 第 14 页 定位 249.0×44.0 [点按前](new/markers/1366-03-before.jpg)|教材定位，图像 0，复位 True [截图](new/markers/1366-03-after.jpg)|P2 通过|
|1366-04 V01.html|demos/cell demoNav:cell → cellExplain → page:2:24|B3-P24 仅定位，预先标明|选择性必修 1 · 第 24 页 定位 249.0×44.4 [点按前](new/markers/1366-04-before.jpg)|教材定位，图像 0，复位 True|P2 通过|
|1366-05 V01.html|demos/cell/electrolysis demoNav:cell → cellTab:electrolysis → page:2:25|B3-P25 仅定位，预先标明|选择性必修 1 · 第 25 页 定位 249.0×44.0 [点按前](new/markers/1366-05-before.jpg)|教材定位，图像 0，复位 True [截图](new/markers/1366-05-after.jpg)|P2 通过|
|1366-06 V02.html|demos/cell/electrolysis cellTab:electrolysis → page:2:25|B3-P25 原图，无定位标签|选择性必修 1 · 第 25 页 208.9×44.0 见日志|选择性必修 1 · 第 25 页 · PDF 第 31 页，图像 1，复位 True|P2 通过|
|1366-07 V02.html|demos/ions demoNav:ions → page:0:58|B1-P58 仅定位，预先标明|必修一 · 第 58 页 定位 209.0×44.0 [点按前](new/markers/1366-07-before.jpg)|教材定位，图像 0，复位 True [截图](new/markers/1366-07-after.jpg)|P2 通过|
|1366-08 V02.html|demos/ions demoNav:ions → precipHelp → page:2:120|B3-P120 仅定位，预先标明|选择性必修 1 · 第 120 页 定位 257.4×44.4 [点按前](new/markers/1366-08-before.jpg)|教材定位，图像 0，复位 True|P2 通过|
|1366-09 V02.html|demos/balance demoNav:balance → eqNote → page:2:85|B3-P85 仅定位，预先标明|选择性必修 1 · 第 85 页 定位 249.0×44.4 [点按前](new/markers/1366-09-before.jpg)|教材定位，图像 0，复位 True|P2 通过|
|1366-10 V03.html|demos/cell cellTab:battery → page:2:14|B3-P14 原图，无定位标签|选择性必修 1 · 第 14 页 208.9×44.0 见日志|选择性必修 1 · 第 14 页 · PDF 第 20 页，图像 1，复位 True|P2 通过|
|1366-11 V04.html|demos/balance eqNote → page:2:85|B3-P85 原图，无定位标签|选择性必修 1 · 第 85 页 208.9×44.4 见日志|选择性必修 1 · 第 85 页 · PDF 第 91 页，图像 1，复位 True|P2 通过|
|1366-12 V05.html|table eInfo → page:1:14|B2-P14 原图，无定位标签|必修二 · 第 14 页 168.9×44.4 见日志|必修二 · 第 14 页 · PDF 第 21 页，图像 1，复位 True|P2 通过|

每个文件在下表按顺序操作。浏览器 tap 模拟触摸，准确设定比例、进度时向对应控件派发 input 事件。日志 steps 数组中的位置、动作和当前资源可按每条 case 的 traceEnd 回查。图像窗口的“复位”通过变换矩阵和实际边框判断。主流程内的参考来源集合与当前文件核对，扩展流程进一步核对标题、主来源顺序及讲解。

## 原有演示和邻项复验

113 个检查项，113 通过，0 失败。外部请求 0，脚本异常 0。

### V01.html · demos/ions

SHA-256 为 8a316868e9e213128b333aa797b867e869655cb1b69df908c313492a43df26c0。

|检查项|实时资源|操作|预期|实际|级别与结论|
|---|---|---|---|---|---|
|V01-entry|demos/ions|退出上一页后用全新断网上下文打开独立 HTML。|本地 file 路径直接进入目标演示。|{"offline": true, "local": true, "asset": "demos/ions"}|P0 通过|
|V01-ions-play|demos/ions|氯化银 → 播放 → 暂停 → 继续 → 暂停。|暂停后进度不变，继续后进度上升。|暂停 13，保持 13，继续后 27。|P0 通过|
|V01-ions-mass|demos/ions|氯化银，硝酸银 4 份、氯化钠 3 份，滑块至末态。|Ag⁺、NO₃⁻、Na⁺、Cl⁻、AgCl 依次为 1、4、3、0、3 份，白色沉淀。|{"tally": "溶液中剩余份数 Ag⁺ 1 NO₃⁻ 4 Na⁺ 3 Cl⁻ 0 AgCl 固体 3 份", "formula": true, "illustration": true, "white": true} [截图](new/run/V01-ions-mass.jpg)|P0 通过|
|V01-ions-sidebar-B1-P58|demos/ions|氯化银 → 侧栏 → page:0:58 → 放大、旋转、复位（有图时）|B1-P58 对应 PDF 第 64 页，解码图与原书资源字节相同。放大、旋转生效。|B1-P58，必修一 · 第 58 页 · PDF 第 64 页。图像摘要前 12 位 150834c33736 [原图](new/run/V01-ions-sidebar-B1-P58-decoded.jpg)|P2 通过|
|V01-ions-sidebar-B1-P58-orientation|demos/ions|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|原图 429.5×607，复位后 429.5×607 CSS px。变换矩阵相同。 [截图](new/run/V01-ions-sidebar-B1-P58-orientation.jpg)|P2 通过|
|V01-ions-sidebar-B1-P58-return|demos/ions|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 100|P1 通过|
|V01-ions-sources|demos/ions|氯化银 → 教学参考。|链接与所导出文件的原书清单一致。|教学参考 氯化银沉淀 改变混合比例，隐藏旁观离子，核对净离子反应中的配比。 微观示意 · 演示计量关系与晶格，运动路径及时间仅供讲解。 关联教材 必修一 · 第 61 页 必修一 · 第 58 页 选择性必修 1 · 第 120 页 数值、模型或推演的适用范围见。页码 B1-P61、B1-P58、B3-P120|P2 通过|
|V01-ions-guide-B1-P61|demos/ions|氯化银 → 教学参考 → source:B1-P61 → 放大、旋转、复位（有图时）|B1-P61 对应 PDF 第 67 页，解码图与原书资源字节相同。放大、旋转生效。|B1-P61，必修一 · 第 61 页 · PDF 第 67 页。图像摘要前 12 位 233b56c1364b|P2 通过|
|V01-ions-guide-B1-P61-orientation|demos/ions|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|原图 429.5×607，复位后 429.5×607 CSS px。变换矩阵相同。 [截图](new/run/V01-ions-guide-B1-P61-orientation.jpg)|P2 通过|
|V01-ions-guide-B1-P61-return|demos/ions|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 100|P1 通过|
|V01-ions-guide-B1-P58|demos/ions|氯化银 → 教学参考 → source:B1-P58|B1-P58 对应 PDF 第 64 页，解码图与原书资源字节相同。|B1-P58，必修一 · 第 58 页 · PDF 第 64 页。图像摘要前 12 位 150834c33736|P2 通过|
|V01-ions-guide-B1-P58-return|demos/ions|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 100|P1 通过|
|V01-ions-guide-B3-P120|demos/ions|氯化银 → 教学参考 → source:B3-P120|B3-P120 对应 PDF 第 126 页，解码图与原书资源字节相同。|B3-P120，选择性必修 1 · 第 120 页 · PDF 第 126 页。图像摘要前 12 位 583f266f04a4|P2 通过|
|V01-ions-guide-B3-P120-return|demos/ions|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 100|P1 通过|
|V01-ions-reset|demos/ions|实验复原 → 顶栏复位。|实验保留 4∶3 的配比重播，顶栏恢复默认 4∶4。|{"experiment": [4, 3, 0], "initial": [4, 4, 0]}|P1 通过|

### V02.html · demos/cell

SHA-256 为 e7dfa78469b5447faff219567831fa78f54c8cb1638e223ca9f14960af3826e2。

|检查项|实时资源|操作|预期|实际|级别与结论|
|---|---|---|---|---|---|
|V02-entry|demos/cell|退出上一页后用全新断网上下文打开独立 HTML。|本地 file 路径直接进入目标演示。|{"offline": true, "local": true, "asset": "demos/cell"}|P0 通过|
|V02-battery-mode|demos/cell|打开或切到原电池，检查半反应式、介质、极性、迁移方向。|应显示 阳极·氧化、阴极·还原、微观示意、Zn→Zn²⁺+2e⁻、Cu²⁺+2e⁻→Cu、KCl盐桥、电子从锌极沿导线流向铜极、阴离子移向锌半电池，阳离子移向铜半电池，进度置零。|缺失词组 []，进度 0。 [截图](new/run/V02-battery-mode.jpg)|P0 通过|
|V02-battery-play|demos/cell|原电池 → 播放 → 暂停 → 继续 → 暂停。|暂停后进度不变，继续后进度上升。|暂停 41，保持 41，继续后 76。|P0 通过|
|V02-battery-switchCell|demos/cell|原电池断开外电路再接通。|断开显示持续电流为零，阻止播放和拖动，恢复后可继续。|外电路断开，持续电流为零。按钮和进度条禁用 True，已恢复 True|P0 通过|
|V02-battery-bridge|demos/cell|原电池移除盐桥再放回。|断开显示持续电流为零，阻止播放和拖动，恢复后可继续。|盐桥移除，持续电流为零。按钮和进度条禁用 True，已恢复 True|P0 通过|
|V02-battery-mass|demos/cell|原电池，滑块至 100%。|转移 0.04000 mol 电子，锌减轻 1.308 g，铜增重 1.271 g。|{"text": "转移电子 0.04000 mol 锌极减轻 1.308 g 铜极增重 1.271 g", "status": "本段演示结束"} [截图](new/run/V02-battery-mass.jpg)|P0 通过|
|V02-battery-sidebar-B3-P14|demos/cell|原电池 → 侧栏 → page:2:14 → 放大、旋转、复位（有图时）|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。放大、旋转生效。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725 [原图](new/run/V02-battery-sidebar-B3-P14-decoded.jpg)|P2 通过|
|V02-battery-sidebar-B3-P14-orientation|demos/cell|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|原图 429.5×607，复位后 429.5×607 CSS px。变换矩阵相同。 [截图](new/run/V02-battery-sidebar-B3-P14-orientation.jpg)|P2 通过|
|V02-battery-sidebar-B3-P14-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-battery-sources|demos/cell|原电池 → 教学参考。|链接与所导出文件的原书清单一致。|教学参考 双液铜锌原电池 切换外电路与盐桥，观察电子和离子的运动方向。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 14 页 选择性必修 1 · 第 24 页 选择性必修 1 · 第 25 页 数值、模型或推演的。页码 B3-P14、B3-P24、B3-P25|P2 通过|
|V02-battery-guide-B3-P14|demos/cell|原电池 → 教学参考 → source:B3-P14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725|P2 通过|
|V02-battery-guide-B3-P14-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-battery-guide-B3-P24|demos/cell|原电池 → 教学参考 → source:B3-P24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页。图像摘要前 12 位 3b0bd7c99562|P2 通过|
|V02-battery-guide-B3-P24-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-battery-guide-B3-P25|demos/cell|原电池 → 教学参考 → source:B3-P25|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页。图像摘要前 12 位 9f16cd8b3800|P2 通过|
|V02-battery-guide-B3-P25-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-battery-explain|demos/cell|原电池 → 模型说明。|说明时间、数目、尺度和电流效率假设，区分教学示意和操作。|电路与物质变化 按每转移 2 mol 电子计，原电池消耗 1 mol 锌并析出 1 mol 铜。熔盐电解生成 2 mol 钠与 1 mol 氯气。以电流效率 100% 为例，假定反应物足量，锌、铜的摩尔质量分别取 65.38、63.55 g/mol。 粒子符号循环标记迁移方向，未|P0 通过|
|V02-battery-help-B3-P14|demos/cell|原电池 → 模型说明 → page:2:14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725|P2 通过|
|V02-battery-help-B3-P14-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-battery-help-B3-P24|demos/cell|原电池 → 模型说明 → page:2:24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页。图像摘要前 12 位 3b0bd7c99562|P2 通过|
|V02-battery-help-B3-P24-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-battery-reset|demos/cell|原电池 → 实验复原。|进度、电子与产物恢复至零，保持所选电池。|{"progress": 0, "text": "转移电子 0.00000 mol 锌极减轻 0.000 g 铜极增重 0.000 g"}|P0 通过|
|V02-electrolysis-mode|demos/cell/electrolysis|打开或切到熔融电解，检查半反应式、介质、极性、迁移方向。|应显示 阳极·氧化、阴极·还原、微观示意、熔融NaCl、石墨（+）、铁（−）、2Cl⁻→Cl₂↑+2e⁻、2Na⁺+2e⁻→2Na、这里没有水参与，进度置零。|缺失词组 []，进度 0。 [截图](new/run/V02-electrolysis-mode.jpg)|P0 通过|
|V02-electrolysis-play|demos/cell/electrolysis|熔融电解 → 播放 → 暂停 → 继续 → 暂停。|暂停后进度不变，继续后进度上升。|暂停 33，保持 33，继续后 69。|P0 通过|
|V02-electrolysis-switchCell|demos/cell/electrolysis|熔融电解断开外电路再接通。|断开显示持续电流为零，阻止播放和拖动，恢复后可继续。|外电路断开，持续电流为零。按钮和进度条禁用 True，已恢复 True|P0 通过|
|V02-electrolysis-mass|demos/cell/electrolysis|熔融电解，滑块至 100%。|转移 0.04000 mol 电子，生成氯气 0.02000 mol、钠 0.04000 mol。|{"text": "转移电子 0.04000 mol 生成 Cl₂ 0.02000 mol 生成 Na 0.04000 mol", "status": "本段演示结束"} [截图](new/run/V02-electrolysis-mass.jpg)|P0 通过|
|V02-electrolysis-sidebar-B3-P24|demos/cell/electrolysis|熔融电解 → 侧栏 → page:2:24 → 放大、旋转、复位（有图时）|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。放大、旋转生效。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页。图像摘要前 12 位 3b0bd7c99562 [原图](new/run/V02-electrolysis-sidebar-B3-P24-decoded.jpg)|P2 通过|
|V02-electrolysis-sidebar-B3-P24-orientation|demos/cell/electrolysis|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|原图 429.5×607，复位后 429.5×607 CSS px。变换矩阵相同。|P2 通过|
|V02-electrolysis-sidebar-B3-P24-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-electrolysis-sidebar-B3-P25|demos/cell/electrolysis|熔融电解 → 侧栏 → page:2:25 → 放大、旋转、复位（有图时）|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。放大、旋转生效。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页。图像摘要前 12 位 9f16cd8b3800 [原图](new/run/V02-electrolysis-sidebar-B3-P25-decoded.jpg)|P2 通过|
|V02-electrolysis-sidebar-B3-P25-orientation|demos/cell/electrolysis|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|原图 429.5×607，复位后 429.5×607 CSS px。变换矩阵相同。|P2 通过|
|V02-electrolysis-sidebar-B3-P25-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-electrolysis-sources|demos/cell/electrolysis|熔融电解 → 教学参考。|链接与所导出文件的原书清单一致。|教学参考 电解熔融氯化钠 区分导线和熔融电解质中的载流粒子，观察阴极和阳极产物。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 24 页 选择性必修 1 · 第 14 页 选择性必修 1 · 第 25 页 数值、模。页码 B3-P24、B3-P14、B3-P25|P2 通过|
|V02-electrolysis-guide-B3-P24|demos/cell/electrolysis|熔融电解 → 教学参考 → source:B3-P24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页。图像摘要前 12 位 3b0bd7c99562|P2 通过|
|V02-electrolysis-guide-B3-P24-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-electrolysis-guide-B3-P14|demos/cell/electrolysis|熔融电解 → 教学参考 → source:B3-P14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725|P2 通过|
|V02-electrolysis-guide-B3-P14-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-electrolysis-guide-B3-P25|demos/cell/electrolysis|熔融电解 → 教学参考 → source:B3-P25|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页。图像摘要前 12 位 9f16cd8b3800|P2 通过|
|V02-electrolysis-guide-B3-P25-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-electrolysis-explain|demos/cell/electrolysis|熔融电解 → 模型说明。|说明时间、数目、尺度和电流效率假设，区分教学示意和操作。|电路与物质变化 按每转移 2 mol 电子计，原电池消耗 1 mol 锌并析出 1 mol 铜。熔盐电解生成 2 mol 钠与 1 mol 氯气。以电流效率 100% 为例，假定反应物足量，锌、铜的摩尔质量分别取 65.38、63.55 g/mol。 粒子符号循环标记迁移方向，未|P0 通过|
|V02-electrolysis-help-B3-P14|demos/cell/electrolysis|熔融电解 → 模型说明 → page:2:14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725|P2 通过|
|V02-electrolysis-help-B3-P14-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-electrolysis-help-B3-P24|demos/cell/electrolysis|熔融电解 → 模型说明 → page:2:24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页。图像摘要前 12 位 3b0bd7c99562|P2 通过|
|V02-electrolysis-help-B3-P24-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V02-electrolysis-reset|demos/cell/electrolysis|熔融电解 → 实验复原。|进度、电子与产物恢复至零，保持所选电池。|{"progress": 0, "text": "转移电子 0.00000 mol 生成 Cl₂ 0.00000 mol 生成 Na 0.00000 mol"}|P0 通过|
|V02-returned-sidebar-B3-P14|demos/cell|原电池 → 侧栏 → page:2:14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725 [原图](new/run/V02-returned-sidebar-B3-P14-decoded.jpg)|P2 通过|
|V02-returned-sidebar-B3-P14-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 0|P1 通过|
|V02-initial|demos/cell|再切换到另一装置，点顶栏复位。|返回初始文件的装置和起始步骤，仍在同一文件。|{"mode": "demos/cell", "progress": 0, "sameFile": true}|P1 通过|

### V03.html · demos/cell/electrolysis

SHA-256 为 3d59fa41c492fc24cae153bc2630b910fcbf7f99998c37c4b16d71a50dd6ebc1。

|检查项|实时资源|操作|预期|实际|级别与结论|
|---|---|---|---|---|---|
|V03-entry|demos/cell/electrolysis|退出上一页后用全新断网上下文打开独立 HTML。|本地 file 路径直接进入目标演示。|{"offline": true, "local": true, "asset": "demos/cell/electrolysis"}|P0 通过|
|V03-electrolysis-mode|demos/cell/electrolysis|打开或切到熔融电解，检查半反应式、介质、极性、迁移方向。|应显示 阳极·氧化、阴极·还原、微观示意、熔融NaCl、石墨（+）、铁（−）、2Cl⁻→Cl₂↑+2e⁻、2Na⁺+2e⁻→2Na、这里没有水参与，进度置零。|缺失词组 []，进度 0。 [截图](new/run/V03-electrolysis-mode.jpg)|P0 通过|
|V03-electrolysis-play|demos/cell/electrolysis|熔融电解 → 播放 → 暂停 → 继续 → 暂停。|暂停后进度不变，继续后进度上升。|暂停 37，保持 37，继续后 57。|P0 通过|
|V03-electrolysis-switchCell|demos/cell/electrolysis|熔融电解断开外电路再接通。|断开显示持续电流为零，阻止播放和拖动，恢复后可继续。|外电路断开，持续电流为零。按钮和进度条禁用 True，已恢复 True|P0 通过|
|V03-electrolysis-mass|demos/cell/electrolysis|熔融电解，滑块至 100%。|转移 0.04000 mol 电子，生成氯气 0.02000 mol、钠 0.04000 mol。|{"text": "转移电子 0.04000 mol 生成 Cl₂ 0.02000 mol 生成 Na 0.04000 mol", "status": "本段演示结束"} [截图](new/run/V03-electrolysis-mass.jpg)|P0 通过|
|V03-electrolysis-sidebar-B3-P24|demos/cell/electrolysis|熔融电解 → 侧栏 → page:2:24 → 放大、旋转、复位（有图时）|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。放大、旋转生效。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页。图像摘要前 12 位 3b0bd7c99562 [原图](new/run/V03-electrolysis-sidebar-B3-P24-decoded.jpg)|P2 通过|
|V03-electrolysis-sidebar-B3-P24-orientation|demos/cell/electrolysis|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|原图 429.5×607，复位后 429.5×607 CSS px。变换矩阵相同。|P2 通过|
|V03-electrolysis-sidebar-B3-P24-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-electrolysis-sidebar-B3-P25|demos/cell/electrolysis|熔融电解 → 侧栏 → page:2:25 → 放大、旋转、复位（有图时）|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。放大、旋转生效。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页。图像摘要前 12 位 9f16cd8b3800 [原图](new/run/V03-electrolysis-sidebar-B3-P25-decoded.jpg)|P2 通过|
|V03-electrolysis-sidebar-B3-P25-orientation|demos/cell/electrolysis|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|原图 429.5×607，复位后 429.5×607 CSS px。变换矩阵相同。|P2 通过|
|V03-electrolysis-sidebar-B3-P25-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-electrolysis-sources|demos/cell/electrolysis|熔融电解 → 教学参考。|链接与所导出文件的原书清单一致。|教学参考 电解熔融氯化钠 区分导线和熔融电解质中的载流粒子，观察阴极和阳极产物。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 24 页 选择性必修 1 · 第 14 页 选择性必修 1 · 第 25 页 数值、模。页码 B3-P24、B3-P14、B3-P25|P2 通过|
|V03-electrolysis-guide-B3-P24|demos/cell/electrolysis|熔融电解 → 教学参考 → source:B3-P24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页。图像摘要前 12 位 3b0bd7c99562|P2 通过|
|V03-electrolysis-guide-B3-P24-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-electrolysis-guide-B3-P14|demos/cell/electrolysis|熔融电解 → 教学参考 → source:B3-P14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725|P2 通过|
|V03-electrolysis-guide-B3-P14-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-electrolysis-guide-B3-P25|demos/cell/electrolysis|熔融电解 → 教学参考 → source:B3-P25|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页。图像摘要前 12 位 9f16cd8b3800|P2 通过|
|V03-electrolysis-guide-B3-P25-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-electrolysis-explain|demos/cell/electrolysis|熔融电解 → 模型说明。|说明时间、数目、尺度和电流效率假设，区分教学示意和操作。|电路与物质变化 按每转移 2 mol 电子计，原电池消耗 1 mol 锌并析出 1 mol 铜。熔盐电解生成 2 mol 钠与 1 mol 氯气。以电流效率 100% 为例，假定反应物足量，锌、铜的摩尔质量分别取 65.38、63.55 g/mol。 粒子符号循环标记迁移方向，未|P0 通过|
|V03-electrolysis-help-B3-P14|demos/cell/electrolysis|熔融电解 → 模型说明 → page:2:14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725|P2 通过|
|V03-electrolysis-help-B3-P14-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-electrolysis-help-B3-P24|demos/cell/electrolysis|熔融电解 → 模型说明 → page:2:24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页。图像摘要前 12 位 3b0bd7c99562|P2 通过|
|V03-electrolysis-help-B3-P24-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-electrolysis-reset|demos/cell/electrolysis|熔融电解 → 实验复原。|进度、电子与产物恢复至零，保持所选电池。|{"progress": 0, "text": "转移电子 0.00000 mol 生成 Cl₂ 0.00000 mol 生成 Na 0.00000 mol"}|P0 通过|
|V03-battery-mode|demos/cell|打开或切到原电池，检查半反应式、介质、极性、迁移方向。|应显示 阳极·氧化、阴极·还原、微观示意、Zn→Zn²⁺+2e⁻、Cu²⁺+2e⁻→Cu、KCl盐桥、电子从锌极沿导线流向铜极、阴离子移向锌半电池，阳离子移向铜半电池，进度置零。|缺失词组 []，进度 0。 [截图](new/run/V03-battery-mode.jpg)|P0 通过|
|V03-battery-play|demos/cell|原电池 → 播放 → 暂停 → 继续 → 暂停。|暂停后进度不变，继续后进度上升。|暂停 56，保持 56，继续后 91。|P0 通过|
|V03-battery-switchCell|demos/cell|原电池断开外电路再接通。|断开显示持续电流为零，阻止播放和拖动，恢复后可继续。|外电路断开，持续电流为零。按钮和进度条禁用 True，已恢复 True|P0 通过|
|V03-battery-bridge|demos/cell|原电池移除盐桥再放回。|断开显示持续电流为零，阻止播放和拖动，恢复后可继续。|盐桥移除，持续电流为零。按钮和进度条禁用 True，已恢复 True|P0 通过|
|V03-battery-mass|demos/cell|原电池，滑块至 100%。|转移 0.04000 mol 电子，锌减轻 1.308 g，铜增重 1.271 g。|{"text": "转移电子 0.04000 mol 锌极减轻 1.308 g 铜极增重 1.271 g", "status": "本段演示结束"} [截图](new/run/V03-battery-mass.jpg)|P0 通过|
|V03-battery-sidebar-B3-P14|demos/cell|原电池 → 侧栏 → page:2:14 → 放大、旋转、复位（有图时）|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。放大、旋转生效。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725 [原图](new/run/V03-battery-sidebar-B3-P14-decoded.jpg)|P2 通过|
|V03-battery-sidebar-B3-P14-orientation|demos/cell|放大、旋转一次，然后在原书窗口点复位。|按“复位”通常含义，页面恢复到初始正向。|原图 429.5×607，复位后 429.5×607 CSS px。变换矩阵相同。 [截图](new/run/V03-battery-sidebar-B3-P14-orientation.jpg)|P2 通过|
|V03-battery-sidebar-B3-P14-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-battery-sources|demos/cell|原电池 → 教学参考。|链接与所导出文件的原书清单一致。|教学参考 双液铜锌原电池 切换外电路与盐桥，观察电子和离子的运动方向。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 14 页 选择性必修 1 · 第 24 页 选择性必修 1 · 第 25 页 数值、模型或推演的。页码 B3-P14、B3-P24、B3-P25|P2 通过|
|V03-battery-guide-B3-P14|demos/cell|原电池 → 教学参考 → source:B3-P14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725|P2 通过|
|V03-battery-guide-B3-P14-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-battery-guide-B3-P24|demos/cell|原电池 → 教学参考 → source:B3-P24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页。图像摘要前 12 位 3b0bd7c99562|P2 通过|
|V03-battery-guide-B3-P24-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-battery-guide-B3-P25|demos/cell|原电池 → 教学参考 → source:B3-P25|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页。图像摘要前 12 位 9f16cd8b3800|P2 通过|
|V03-battery-guide-B3-P25-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-battery-explain|demos/cell|原电池 → 模型说明。|说明时间、数目、尺度和电流效率假设，区分教学示意和操作。|电路与物质变化 按每转移 2 mol 电子计，原电池消耗 1 mol 锌并析出 1 mol 铜。熔盐电解生成 2 mol 钠与 1 mol 氯气。以电流效率 100% 为例，假定反应物足量，锌、铜的摩尔质量分别取 65.38、63.55 g/mol。 粒子符号循环标记迁移方向，未|P0 通过|
|V03-battery-help-B3-P14|demos/cell|原电池 → 模型说明 → page:2:14|B3-P14 对应 PDF 第 20 页，解码图与原书资源字节相同。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725|P2 通过|
|V03-battery-help-B3-P14-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-battery-help-B3-P24|demos/cell|原电池 → 模型说明 → page:2:24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页。图像摘要前 12 位 3b0bd7c99562|P2 通过|
|V03-battery-help-B3-P24-return|demos/cell|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 1000|P1 通过|
|V03-battery-reset|demos/cell|原电池 → 实验复原。|进度、电子与产物恢复至零，保持所选电池。|{"progress": 0, "text": "转移电子 0.00000 mol 锌极减轻 0.000 g 铜极增重 0.000 g"}|P0 通过|
|V03-returned-sidebar-B3-P24|demos/cell/electrolysis|熔融电解 → 侧栏 → page:2:24|B3-P24 对应 PDF 第 30 页，解码图与原书资源字节相同。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页。图像摘要前 12 位 3b0bd7c99562 [原图](new/run/V03-returned-sidebar-B3-P24-decoded.jpg)|P2 通过|
|V03-returned-sidebar-B3-P24-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 0|P1 通过|
|V03-returned-sidebar-B3-P25|demos/cell/electrolysis|熔融电解 → 侧栏 → page:2:25|B3-P25 对应 PDF 第 31 页，解码图与原书资源字节相同。|B3-P25，选择性必修 1 · 第 25 页 · PDF 第 31 页。图像摘要前 12 位 9f16cd8b3800 [原图](new/run/V03-returned-sidebar-B3-P25-decoded.jpg)|P2 通过|
|V03-returned-sidebar-B3-P25-return|demos/cell/electrolysis|关闭原页，继续当前演示。|不跳页、不换装置、不改进度。|弹窗已关闭 True，同一装置 True，同一文件 True，进度 0|P1 通过|
|V03-initial|demos/cell/electrolysis|再切换到另一装置，点顶栏复位。|返回初始文件的装置和起始步骤，仍在同一文件。|{"mode": "demos/cell/electrolysis", "progress": 0, "sameFile": true}|P1 通过|

## 补充弹窗、跨专题、返回和相邻科学条件

109 个检查项，109 通过，0 失败。外部请求 0，脚本异常 0。

### V01.html · demos/ions

SHA-256 为 8a316868e9e213128b333aa797b867e869655cb1b69df908c313492a43df26c0。

|检查项|实时资源|操作|预期|实际|级别与结论|
|---|---|---|---|---|---|
|V01-initial-heading|demos/ions|查看当前主图、浏览器标题和返回按钮。|正确显示“氯化银沉淀”，复位按钮可见。|氯化银沉淀 · 化学视界，顶栏 复位 氯化银沉淀 教学参考 批注|P2 通过|
|V01-initial-guide|demos/ions|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为氯化银沉淀，先显示B1-P61。未内嵌的引用须预先写明定位。|教学参考 氯化银沉淀 改变混合比例，隐藏旁观离子，核对净离子反应中的配比。 微观示意 · 演示计量关系与晶格，运动路径及时间仅供讲解。 关联教材 必修一 · 第 61 页 必修一 · 第 58 页 选择性必修 1 · 第 120 页 数值、模型或推演的适用范围见。页码 B1-P61、B1-P58、B3-P120|P2 通过|
|V01-ions-help-B3-P120|demos/ions|precipHelp 弹窗 → page:2:120|实际显示B3-P120，字节与原页一致。|B3-P120，选择性必修 1 · 第 120 页 · PDF 第 126 页。图像摘要前 12 位 583f266f04a4 [截图](new/cross/V01-ions-help-B3-P120.jpg)|P2 通过|
|V01-ions-help-B3-P120-rotation|demos/ions|放大→旋转一次→复位。|旋转前后矩阵改变，复位恢复初始转角、适配缩放与位置。|原图 429.5×607，复位后 429.5×607 CSS px。变换矩阵相同。|P2 通过|
|V01-ions-help-B3-P120-back|demos/ions|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V01-toBattery-heading|demos/cell|查看当前主图、浏览器标题和返回按钮。|正确显示“双液铜锌原电池”，回到演示按钮可见。|双液铜锌原电池 · 化学视界，顶栏 回到演示 双液铜锌原电池 教学参考 批注 [截图](new/cross/V01-toBattery-heading.jpg)|P2 通过|
|V01-toBattery-guide|demos/cell|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为双液铜锌原电池，先显示B3-P14。未内嵌的引用须预先写明定位。|教学参考 双液铜锌原电池 切换外电路与盐桥，观察电子和离子的运动方向。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 14 页 · 定位 选择性必修 1 · 第 24 页 · 定位 选择性必修 1 · 第 25 页 。页码 B3-P14、B3-P24、B3-P25 [截图](new/cross/V01-toBattery-guide.jpg)|P2 通过|
|V01-toBattery-orig|demos/cell|点原课参考。|明确标注原课及返回方式，主来源回到 B1-P61。|原课参考 氯化银沉淀 以下内容对应导出时选定的演示。按「回到演示」可返回原主题。 改变混合比例，隐藏旁观离子，核对净离子反应中的配比。 微观示意 · 演示计量关系与晶格，运动路径及时间仅供讲解。 关联教材 必修一 · 第 61 页 必修一 · 第 58 页 选择。页码 B1-P61、B1-P58、B3-P120 [截图](new/cross/V01-toBattery-orig.jpg)|P2 通过|
|V01-toBattery-origlink|demos/cell|原课参考的主来源 → source:B1-P61|实际显示B1-P61，字节与原页一致。|B1-P61，必修一 · 第 61 页 · PDF 第 67 页。图像摘要前 12 位 233b56c1364b|P2 通过|
|V01-toBattery-origlink-back|demos/cell|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V01-toBattery-locator|demos/cell|教学参考的定位按钮 → source:B3-P14|跨题未打包时明确显示教材定位和 PDF 页号。|选择性必修 1 · 第 14 页 · 定位，点击后 教材定位，0 张图片。 [截图](new/cross/V01-toBattery-locator.jpg)|P2 通过|
|V01-toBattery-locator-back|demos/cell|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V01-toBattery-direct|demos/cell|切换到另一主题后的侧栏 → page:2:14|跨题未打包时明确显示教材定位和 PDF 页号。|选择性必修 1 · 第 14 页 定位，点击后 教材定位，0 张图片。 [截图](new/cross/V01-toBattery-direct.jpg)|P2 通过|
|V01-toBattery-direct-label|demos/cell|回查该入口点按前的可见文字。|跨题纯定位按钮预先标明定位，避免误认为自带原图。|点按前显示“选择性必修 1 · 第 14 页 定位”，点按后弹出定位。 [点按前](new/cross/V01-toBattery-heading.jpg)|P2 通过|
|V01-toBattery-direct-back|demos/cell|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V01-toBattery-returned-heading|demos/ions|查看当前主图、浏览器标题和返回按钮。|正确显示“氯化银沉淀”，复位按钮可见。|氯化银沉淀 · 化学视界，顶栏 复位 氯化银沉淀 教学参考 批注|P2 通过|
|V01-toBattery-returned-guide|demos/ions|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为氯化银沉淀，先显示B1-P61。未内嵌的引用须预先写明定位。|教学参考 氯化银沉淀 改变混合比例，隐藏旁观离子，核对净离子反应中的配比。 微观示意 · 演示计量关系与晶格，运动路径及时间仅供讲解。 关联教材 必修一 · 第 61 页 必修一 · 第 58 页 选择性必修 1 · 第 120 页 数值、模型或推演的适用范围见。页码 B1-P61、B1-P58、B3-P120|P2 通过|
|V01-toElectrolysis-heading|demos/cell/electrolysis|查看当前主图、浏览器标题和返回按钮。|正确显示“电解熔融氯化钠”，回到演示按钮可见。|电解熔融氯化钠 · 化学视界，顶栏 回到演示 电解熔融氯化钠 教学参考 批注 [截图](new/cross/V01-toElectrolysis-heading.jpg)|P2 通过|
|V01-toElectrolysis-guide|demos/cell/electrolysis|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为电解熔融氯化钠，先显示B3-P24。未内嵌的引用须预先写明定位。|教学参考 电解熔融氯化钠 区分导线和熔融电解质中的载流粒子，观察阴极和阳极产物。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 24 页 · 定位 选择性必修 1 · 第 14 页 · 定位 选择性必修 1 · 第 。页码 B3-P24、B3-P14、B3-P25 [截图](new/cross/V01-toElectrolysis-guide.jpg)|P2 通过|
|V01-toElectrolysis-orig|demos/cell/electrolysis|点原课参考。|明确标注原课及返回方式，主来源回到 B1-P61。|原课参考 氯化银沉淀 以下内容对应导出时选定的演示。按「回到演示」可返回原主题。 改变混合比例，隐藏旁观离子，核对净离子反应中的配比。 微观示意 · 演示计量关系与晶格，运动路径及时间仅供讲解。 关联教材 必修一 · 第 61 页 必修一 · 第 58 页 选择。页码 B1-P61、B1-P58、B3-P120 [截图](new/cross/V01-toElectrolysis-orig.jpg)|P2 通过|
|V01-toElectrolysis-origlink|demos/cell/electrolysis|原课参考的主来源 → source:B1-P61|实际显示B1-P61，字节与原页一致。|B1-P61，必修一 · 第 61 页 · PDF 第 67 页。图像摘要前 12 位 233b56c1364b|P2 通过|
|V01-toElectrolysis-origlink-back|demos/cell/electrolysis|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V01-toElectrolysis-locator|demos/cell/electrolysis|教学参考的定位按钮 → source:B3-P25|跨题未打包时明确显示教材定位和 PDF 页号。|选择性必修 1 · 第 25 页 · 定位，点击后 教材定位，0 张图片。 [截图](new/cross/V01-toElectrolysis-locator.jpg)|P2 通过|
|V01-toElectrolysis-locator-back|demos/cell/electrolysis|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V01-toElectrolysis-direct|demos/cell/electrolysis|切换到另一主题后的侧栏 → page:2:25|跨题未打包时明确显示教材定位和 PDF 页号。|选择性必修 1 · 第 25 页 定位，点击后 教材定位，0 张图片。 [截图](new/cross/V01-toElectrolysis-direct.jpg)|P2 通过|
|V01-toElectrolysis-direct-label|demos/cell/electrolysis|回查该入口点按前的可见文字。|跨题纯定位按钮预先标明定位，避免误认为自带原图。|点按前显示“选择性必修 1 · 第 25 页 定位”，点按后弹出定位。 [点按前](new/cross/V01-toElectrolysis-heading.jpg)|P2 通过|
|V01-toElectrolysis-direct-back|demos/cell/electrolysis|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V01-toElectrolysis-returned-heading|demos/ions|查看当前主图、浏览器标题和返回按钮。|正确显示“氯化银沉淀”，复位按钮可见。|氯化银沉淀 · 化学视界，顶栏 复位 氯化银沉淀 教学参考 批注|P2 通过|
|V01-toElectrolysis-returned-guide|demos/ions|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为氯化银沉淀，先显示B1-P61。未内嵌的引用须预先写明定位。|教学参考 氯化银沉淀 改变混合比例，隐藏旁观离子，核对净离子反应中的配比。 微观示意 · 演示计量关系与晶格，运动路径及时间仅供讲解。 关联教材 必修一 · 第 61 页 必修一 · 第 58 页 选择性必修 1 · 第 120 页 数值、模型或推演的适用范围见。页码 B1-P61、B1-P58、B3-P120|P2 通过|

### V02.html · demos/cell

SHA-256 为 e7dfa78469b5447faff219567831fa78f54c8cb1638e223ca9f14960af3826e2。

|检查项|实时资源|操作|预期|实际|级别与结论|
|---|---|---|---|---|---|
|V02-initial-heading|demos/cell|查看当前主图、浏览器标题和返回按钮。|正确显示“双液铜锌原电池”，复位按钮可见。|双液铜锌原电池 · 化学视界，顶栏 复位 双液铜锌原电池 教学参考 批注|P2 通过|
|V02-initial-guide|demos/cell|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为双液铜锌原电池，先显示B3-P14。未内嵌的引用须预先写明定位。|教学参考 双液铜锌原电池 切换外电路与盐桥，观察电子和离子的运动方向。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 14 页 选择性必修 1 · 第 24 页 选择性必修 1 · 第 25 页 数值、模型或推演的。页码 B3-P14、B3-P24、B3-P25|P2 通过|
|V02-switched-heading|demos/cell/electrolysis|查看当前主图、浏览器标题和返回按钮。|正确显示“电解熔融氯化钠”，回到演示按钮可见。|电解熔融氯化钠 · 化学视界，顶栏 回到演示 电解熔融氯化钠 教学参考 批注 [截图](new/cross/V02-switched-heading.jpg)|P2 通过|
|V02-switched-guide|demos/cell/electrolysis|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为电解熔融氯化钠，先显示B3-P24。未内嵌的引用须预先写明定位。|教学参考 电解熔融氯化钠 区分导线和熔融电解质中的载流粒子，观察阴极和阳极产物。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 24 页 选择性必修 1 · 第 14 页 选择性必修 1 · 第 25 页 数值、模。页码 B3-P24、B3-P14、B3-P25 [截图](new/cross/V02-switched-guide.jpg)|P2 通过|
|V02-switched-orig|demos/cell/electrolysis|点原课参考。|明确标注原课及返回方式，主来源回到 B3-P14。|原课参考 双液铜锌原电池 以下内容对应导出时选定的演示。按「回到演示」可返回原主题。 切换外电路与盐桥，观察电子和离子的运动方向。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 14 页 选择性必修 1 · 第 2。页码 B3-P14、B3-P24、B3-P25 [截图](new/cross/V02-switched-orig.jpg)|P2 通过|
|V02-switched-origlink|demos/cell/electrolysis|原课参考的主来源 → source:B3-P14|实际显示B3-P14，字节与原页一致。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725|P2 通过|
|V02-switched-origlink-back|demos/cell/electrolysis|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V02-returned-heading|demos/cell|查看当前主图、浏览器标题和返回按钮。|正确显示“双液铜锌原电池”，复位按钮可见。|双液铜锌原电池 · 化学视界，顶栏 复位 双液铜锌原电池 教学参考 批注 [截图](new/cross/V02-returned-heading.jpg)|P2 通过|
|V02-returned-guide|demos/cell|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为双液铜锌原电池，先显示B3-P14。未内嵌的引用须预先写明定位。|教学参考 双液铜锌原电池 切换外电路与盐桥，观察电子和离子的运动方向。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 14 页 选择性必修 1 · 第 24 页 选择性必修 1 · 第 25 页 数值、模型或推演的。页码 B3-P14、B3-P24、B3-P25 [截图](new/cross/V02-returned-guide.jpg)|P2 通过|
|V02-toIons-heading|demos/ions|查看当前主图、浏览器标题和返回按钮。|正确显示“氯化银沉淀”，回到演示按钮可见。|氯化银沉淀 · 化学视界，顶栏 回到演示 氯化银沉淀 教学参考 批注 [截图](new/cross/V02-toIons-heading.jpg)|P2 通过|
|V02-toIons-guide|demos/ions|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为氯化银沉淀，先显示B1-P61。未内嵌的引用须预先写明定位。|教学参考 氯化银沉淀 改变混合比例，隐藏旁观离子，核对净离子反应中的配比。 微观示意 · 演示计量关系与晶格，运动路径及时间仅供讲解。 关联教材 必修一 · 第 61 页 · 定位 必修一 · 第 58 页 · 定位 选择性必修 1 · 第 120 页 · 定位 。页码 B1-P61、B1-P58、B3-P120 [截图](new/cross/V02-toIons-guide.jpg)|P2 通过|
|V02-toIons-orig|demos/ions|点原课参考。|明确标注原课及返回方式，主来源回到 B3-P14。|原课参考 双液铜锌原电池 以下内容对应导出时选定的演示。按「回到演示」可返回原主题。 切换外电路与盐桥，观察电子和离子的运动方向。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 14 页 选择性必修 1 · 第 2。页码 B3-P14、B3-P24、B3-P25 [截图](new/cross/V02-toIons-orig.jpg)|P2 通过|
|V02-toIons-origlink|demos/ions|原课参考的主来源 → source:B3-P14|实际显示B3-P14，字节与原页一致。|B3-P14，选择性必修 1 · 第 14 页 · PDF 第 20 页。图像摘要前 12 位 622fdb2ac725|P2 通过|
|V02-toIons-origlink-back|demos/ions|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V02-toIons-locator|demos/ions|教学参考的定位按钮 → source:B1-P58|跨题未打包时明确显示教材定位和 PDF 页号。|必修一 · 第 58 页 · 定位，点击后 教材定位，0 张图片。 [截图](new/cross/V02-toIons-locator.jpg)|P2 通过|
|V02-toIons-locator-back|demos/ions|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V02-toIons-direct|demos/ions|切换到另一主题后的侧栏 → page:0:58|跨题未打包时明确显示教材定位和 PDF 页号。|必修一 · 第 58 页 定位，点击后 教材定位，0 张图片。 [截图](new/cross/V02-toIons-direct.jpg)|P2 通过|
|V02-toIons-direct-label|demos/ions|回查该入口点按前的可见文字。|跨题纯定位按钮预先标明定位，避免误认为自带原图。|点按前显示“必修一 · 第 58 页 定位”，点按后弹出定位。 [点按前](new/cross/V02-toIons-heading.jpg)|P2 通过|
|V02-toIons-direct-back|demos/ions|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V02-toIons-returned-heading|demos/cell|查看当前主图、浏览器标题和返回按钮。|正确显示“双液铜锌原电池”，复位按钮可见。|双液铜锌原电池 · 化学视界，顶栏 复位 双液铜锌原电池 教学参考 批注|P2 通过|
|V02-toIons-returned-guide|demos/cell|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为双液铜锌原电池，先显示B3-P14。未内嵌的引用须预先写明定位。|教学参考 双液铜锌原电池 切换外电路与盐桥，观察电子和离子的运动方向。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 14 页 选择性必修 1 · 第 24 页 选择性必修 1 · 第 25 页 数值、模型或推演的。页码 B3-P14、B3-P24、B3-P25|P2 通过|

### V03.html · demos/cell/electrolysis

SHA-256 为 3d59fa41c492fc24cae153bc2630b910fcbf7f99998c37c4b16d71a50dd6ebc1。

|检查项|实时资源|操作|预期|实际|级别与结论|
|---|---|---|---|---|---|
|V03-initial-heading|demos/cell/electrolysis|查看当前主图、浏览器标题和返回按钮。|正确显示“电解熔融氯化钠”，复位按钮可见。|电解熔融氯化钠 · 化学视界，顶栏 复位 电解熔融氯化钠 教学参考 批注|P2 通过|
|V03-initial-guide|demos/cell/electrolysis|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为电解熔融氯化钠，先显示B3-P24。未内嵌的引用须预先写明定位。|教学参考 电解熔融氯化钠 区分导线和熔融电解质中的载流粒子，观察阴极和阳极产物。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 24 页 选择性必修 1 · 第 14 页 选择性必修 1 · 第 25 页 数值、模。页码 B3-P24、B3-P14、B3-P25|P2 通过|
|V03-switched-heading|demos/cell|查看当前主图、浏览器标题和返回按钮。|正确显示“双液铜锌原电池”，回到演示按钮可见。|双液铜锌原电池 · 化学视界，顶栏 回到演示 双液铜锌原电池 教学参考 批注 [截图](new/cross/V03-switched-heading.jpg)|P2 通过|
|V03-switched-guide|demos/cell|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为双液铜锌原电池，先显示B3-P14。未内嵌的引用须预先写明定位。|教学参考 双液铜锌原电池 切换外电路与盐桥，观察电子和离子的运动方向。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 14 页 选择性必修 1 · 第 24 页 选择性必修 1 · 第 25 页 数值、模型或推演的。页码 B3-P14、B3-P24、B3-P25 [截图](new/cross/V03-switched-guide.jpg)|P2 通过|
|V03-switched-orig|demos/cell|点原课参考。|明确标注原课及返回方式，主来源回到 B3-P24。|原课参考 电解熔融氯化钠 以下内容对应导出时选定的演示。按「回到演示」可返回原主题。 区分导线和熔融电解质中的载流粒子，观察阴极和阳极产物。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 24 页 选择性必修 1 。页码 B3-P24、B3-P14、B3-P25 [截图](new/cross/V03-switched-orig.jpg)|P2 通过|
|V03-switched-origlink|demos/cell|原课参考的主来源 → source:B3-P24|实际显示B3-P24，字节与原页一致。|B3-P24，选择性必修 1 · 第 24 页 · PDF 第 30 页。图像摘要前 12 位 3b0bd7c99562|P2 通过|
|V03-switched-origlink-back|demos/cell|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V03-returned-heading|demos/cell/electrolysis|查看当前主图、浏览器标题和返回按钮。|正确显示“电解熔融氯化钠”，复位按钮可见。|电解熔融氯化钠 · 化学视界，顶栏 复位 电解熔融氯化钠 教学参考 批注 [截图](new/cross/V03-returned-heading.jpg)|P2 通过|
|V03-returned-guide|demos/cell/electrolysis|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为电解熔融氯化钠，先显示B3-P24。未内嵌的引用须预先写明定位。|教学参考 电解熔融氯化钠 区分导线和熔融电解质中的载流粒子，观察阴极和阳极产物。 微观示意 · 粒子仅标迁移方向，电量与产物按计量关系计算。 关联教材 选择性必修 1 · 第 24 页 选择性必修 1 · 第 14 页 选择性必修 1 · 第 25 页 数值、模。页码 B3-P24、B3-P14、B3-P25 [截图](new/cross/V03-returned-guide.jpg)|P2 通过|

### V04.html · demos/balance

SHA-256 为 18a1a2f5750fe3c8e26bd7264876f4c61ca4d9c83b90eb8c2b371f1704a7cbdd。

|检查项|实时资源|操作|预期|实际|级别与结论|
|---|---|---|---|---|---|
|V04-initial-heading|demos/balance|查看当前主图、浏览器标题和返回按钮。|正确显示“合成氨的动态平衡”，复位按钮可见。|合成氨的动态平衡 · 化学视界，顶栏 复位 合成氨的动态平衡 教学参考 批注|P2 通过|
|V04-initial-guide|demos/balance|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为合成氨的动态平衡，先显示B3-P84。未内嵌的引用须预先写明定位。|教学参考 合成氨的动态平衡 调整温度和压强，比较有无催化剂时达到平衡的快慢与平衡组成。 关联教材 选择性必修 1 · 第 84 页 选择性必修 1 · 第 87 页 选择性必修 1 · 第 88 页 选择性必修 1 · 第 85 页 数值、模型或推演的适用范围见演。页码 B3-P84、B3-P87、B3-P88、B3-P85|P2 通过|
|V04-eq-help-B3-P85|demos/balance|eqNote 弹窗 → page:2:85|实际显示B3-P85，字节与原页一致。|B3-P85，选择性必修 1 · 第 85 页 · PDF 第 91 页。图像摘要前 12 位 a5594b2730b9 [截图](new/cross/V04-eq-help-B3-P85.jpg)|P2 通过|
|V04-eq-help-B3-P85-rotation|demos/balance|放大→旋转一次→复位。|旋转前后矩阵改变，复位恢复初始转角、适配缩放与位置。|原图 429.5×607，复位后 429.5×607 CSS px。变换矩阵相同。|P2 通过|
|V04-eq-help-B3-P85-back|demos/balance|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V04-eq-help-B3-P87|demos/balance|eqNote 弹窗 → page:2:87|实际显示B3-P87，字节与原页一致。|B3-P87，选择性必修 1 · 第 87 页 · PDF 第 93 页。图像摘要前 12 位 311de918bc72|P2 通过|
|V04-eq-help-B3-P87-back|demos/balance|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V04-eq-side-B3-P84|demos/balance|合成氨侧栏 → page:2:84|实际显示B3-P84，字节与原页一致。|B3-P84，选择性必修 1 · 第 84 页 · PDF 第 90 页。图像摘要前 12 位 aec05ed657f7|P2 通过|
|V04-eq-side-B3-P84-back|demos/balance|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V04-eq-guide-B3-P84|demos/balance|合成氨教学参考 → source:B3-P84|实际显示B3-P84，字节与原页一致。|B3-P84，选择性必修 1 · 第 84 页 · PDF 第 90 页。图像摘要前 12 位 aec05ed657f7|P2 通过|
|V04-eq-guide-B3-P84-back|demos/balance|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V04-eq-guide-B3-P85|demos/balance|合成氨教学参考 → source:B3-P85|实际显示B3-P85，字节与原页一致。|B3-P85，选择性必修 1 · 第 85 页 · PDF 第 91 页。图像摘要前 12 位 a5594b2730b9|P2 通过|
|V04-eq-guide-B3-P85-back|demos/balance|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V04-eq-guide-B3-P87|demos/balance|合成氨教学参考 → source:B3-P87|实际显示B3-P87，字节与原页一致。|B3-P87，选择性必修 1 · 第 87 页 · PDF 第 93 页。图像摘要前 12 位 311de918bc72|P2 通过|
|V04-eq-guide-B3-P87-back|demos/balance|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V04-eq-guide-B3-P88|demos/balance|合成氨教学参考 → source:B3-P88|实际显示B3-P88，字节与原页一致。|B3-P88，选择性必修 1 · 第 88 页 · PDF 第 94 页。图像摘要前 12 位 8d2723b0510d|P2 通过|
|V04-eq-guide-B3-P88-back|demos/balance|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V04-eq-goal|demos/balance|无催化剂到平衡→加催化剂→再到平衡。|以页面 K 值按分压独立求解平衡组成，催化剂不改变平衡值。|K = 8.7537e-05，计算值 2.86677%, 2.86677%, 5.57376%。无催化剂 当前氨占比 2.87% 平衡氨占比 2.87% 平衡时氮气转化率 5.57%。加催化剂 当前氨占比 2.87% 平衡氨占比 2.87% 平衡时氮气转化率 5.57% [截图](new/cross/V04-eq-goal.jpg)|P0 通过|
|V04-eq-reset|demos/balance|点实验复原，检查初始物质的量。|700 K、10 bar，氮气 1 mol，氢气 3 mol，氨气 0 mol，无催化剂。|{"text": "当前氨占比 0.00% 平衡氨占比 2.87% 平衡时氮气转化率 5.57%", "amounts": "N₂ 1.000 mol H₂ 3.000 mol NH₃ 0.000 mol", "state": "无催化剂 · 已暂停", "temperature": 700, "pressure": 10, "hydrogen": 3}|P1 通过|

### V05.html · table

SHA-256 为 1e164efd514dde574b0d0a9aa0ee0cca2c3c1db699a0d7dccbd742de362fba89。

|检查项|实时资源|操作|预期|实际|级别与结论|
|---|---|---|---|---|---|
|V05-initial-heading|table|查看当前主图、浏览器标题和返回按钮。|正确显示“元素周期表”，复位按钮可见。|元素周期表 · 化学视界，顶栏 复位 元素周期表 教学参考 批注|P2 通过|
|V05-initial-guide|table|点教学参考，逐项检查标题、讲解、主来源顺序和标记。|本课为元素周期表，先显示B4-P16。未内嵌的引用须预先写明定位。|教学参考 元素周期表 切换着色依据，选中两种元素比较价层排布和元素性质。 关联教材 选择性必修 2 · 第 16 页 选择性必修 2 · 第 18 页 选择性必修 2 · 第 21 页 选择性必修 2 · 第 23 页 选择性必修 2 · 第 26 页 必修二 · 。页码 B4-P16、B4-P18、B4-P21、B4-P23、B4-P26、B2-P14|P2 通过|
|V05-elements-help-B2-P14|table|eInfo 弹窗 → page:1:14|实际显示B2-P14，字节与原页一致。|B2-P14，必修二 · 第 14 页 · PDF 第 21 页。图像摘要前 12 位 a7bf0e96f8c2 [截图](new/cross/V05-elements-help-B2-P14.jpg)|P2 通过|
|V05-elements-help-B2-P14-rotation|table|放大→旋转一次→复位。|旋转前后矩阵改变，复位恢复初始转角、适配缩放与位置。|原图 429.5×607，复位后 429.5×607 CSS px。变换矩阵相同。|P2 通过|
|V05-elements-help-B2-P14-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-elements-help-B4-P21|table|eInfo 弹窗 → page:3:21|实际显示B4-P21，字节与原页一致。|B4-P21，选择性必修 2 · 第 21 页 · PDF 第 27 页。图像摘要前 12 位 a146503e026f|P2 通过|
|V05-elements-help-B4-P21-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-table-guide-B2-P14|table|周期表教学参考 → source:B2-P14|实际显示B2-P14，字节与原页一致。|B2-P14，必修二 · 第 14 页 · PDF 第 21 页。图像摘要前 12 位 a7bf0e96f8c2|P2 通过|
|V05-table-guide-B2-P14-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-table-guide-B4-P16|table|周期表教学参考 → source:B4-P16|实际显示B4-P16，字节与原页一致。|B4-P16，选择性必修 2 · 第 16 页 · PDF 第 22 页。图像摘要前 12 位 3602738bddab|P2 通过|
|V05-table-guide-B4-P16-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-table-guide-B4-P18|table|周期表教学参考 → source:B4-P18|实际显示B4-P18，字节与原页一致。|B4-P18，选择性必修 2 · 第 18 页 · PDF 第 24 页。图像摘要前 12 位 1ca0b551dc74|P2 通过|
|V05-table-guide-B4-P18-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-table-guide-B4-P21|table|周期表教学参考 → source:B4-P21|实际显示B4-P21，字节与原页一致。|B4-P21，选择性必修 2 · 第 21 页 · PDF 第 27 页。图像摘要前 12 位 a146503e026f|P2 通过|
|V05-table-guide-B4-P21-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-table-guide-B4-P23|table|周期表教学参考 → source:B4-P23|实际显示B4-P23，字节与原页一致。|B4-P23，选择性必修 2 · 第 23 页 · PDF 第 29 页。图像摘要前 12 位 985a160697e8|P2 通过|
|V05-table-guide-B4-P23-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-table-guide-B4-P26|table|周期表教学参考 → source:B4-P26|实际显示B4-P26，字节与原页一致。|B4-P26，选择性必修 2 · 第 26 页 · PDF 第 32 页。图像摘要前 12 位 9c7535334069|P2 通过|
|V05-table-guide-B4-P26-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-metric-cat|table|切换周期表着色 cat → page:3:16|实际显示B4-P16，字节与原页一致。|B4-P16，选择性必修 2 · 第 16 页 · PDF 第 22 页。图像摘要前 12 位 3602738bddab|P2 通过|
|V05-metric-cat-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-metric-block|table|切换周期表着色 block → page:3:18|实际显示B4-P18，字节与原页一致。|B4-P18，选择性必修 2 · 第 18 页 · PDF 第 24 页。图像摘要前 12 位 1ca0b551dc74|P2 通过|
|V05-metric-block-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-metric-r|table|切换周期表着色 r → page:3:21|实际显示B4-P21，字节与原页一致。|B4-P21，选择性必修 2 · 第 21 页 · PDF 第 27 页。图像摘要前 12 位 a146503e026f|P2 通过|
|V05-metric-r-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-metric-ie|table|切换周期表着色 ie → page:3:23|实际显示B4-P23，字节与原页一致。|B4-P23，选择性必修 2 · 第 23 页 · PDF 第 29 页。图像摘要前 12 位 985a160697e8|P2 通过|
|V05-metric-ie-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-metric-en|table|切换周期表着色 en → page:3:26|实际显示B4-P26，字节与原页一致。|B4-P26，选择性必修 2 · 第 26 页 · PDF 第 32 页。图像摘要前 12 位 9c7535334069|P2 通过|
|V05-metric-en-back|table|关闭教材窗口。|留在同一文件与装置，弹窗完全关闭。|弹窗已关闭 True，同一装置 True，同一文件 True|P1 通过|
|V05-elements-compare|table|电负性 → 选钠 → 固定钠 → 选氯 → 数据说明。|并排显示 Cl、Na，说明范德华半径、鲍林电负性、第一电离能及缺值。|Cl 氯 17 第 3 周期 第 17 族（ⅦA） 基态电子排布 [Ne] 3s² 3p⁵ 分层电子数 2 / 8 / 7 性质 Cl Na 范德华半径 pm 175 227 电负性 3.16 0.93 第一电离能 kJ·mol⁻¹ 1251.2 495.8 取消对比 · Na 电负性衡量原子吸引成键电子的能力。观察同一主族由上到下的变化。 选择性必修 2 · 第 26。周期表数据说明 元素数据取自 PubChem Periodic Table ↗。第一电离能由 eV 换算至 kJ·mol⁻¹。元素半径采用范德华半径，电负性为鲍林标度。缺值以“—”显示。 类别与分区是两种不同的视图。分区沿 [截图](new/cross/V05-elements-compare.jpg)|P0 通过|
|V05-elements-reset|table|顶栏复位。|恢复默认氧元素、类别和未固定的比较状态。|{"body": "O 氧 8 第 2 周期 第 16 族（ⅥA） 基态电子排布 [He] 2s² 2p⁴ 分层电子数 2 / 6 性质\tO 范德华半径 pm\t152 电负性\t3.44 第一电离能 kJ·mol⁻¹\t1313.9 固定 O 对比 点击元素查看核外排布。按 PubChem 分类，部分边界元素有不同分类习惯。 选择性必修 2 · 第 16 页 相关分子 乙醇 水 二氧化碳 苯酚"} [截图](new/cross/V05-elements-reset.jpg)|P1 通过|

