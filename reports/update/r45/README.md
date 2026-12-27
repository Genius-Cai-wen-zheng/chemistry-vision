# R45 断网原页与随堂包独立复验

**本轮结论。** 候选完整版的三个目标入口都能从独立 HTML 查看对应的原书页，32 次实际打开、关闭与返回全部通过。旧版 27 次中 4 次只显示定位。完整走查未发现新的 P0 或 P1。仍有三个 P2 问题，分别涉及第 120 页缺图、切换装置后的教学提示、原页复位方向。Windows、希沃大屏、PowerPoint 实际放映均待实机验证，不能据此签发课堂交付结论。

[旧版逐项表](old/DETAIL.md) · [候选逐项表](new/DETAIL.md) · [随堂包原有 79 项和现场清单](classroom/ba912344/DETAIL.md) · [复跑方法](REPLAY.md) · [证据摘要清单](SHA256SUMS.txt)

本目录只记录本轮检查。已锁定的首轮截图、原始导出文件、操作、源文件摘要、原书对照、工具和候选结果相互独立。保留两版归档供私有库复查，含教材页图与来源，限授权使用。

## 版本与范围

|对象|构建或文件|SHA-256|
|---|---|---|
|原始完整版发行清单|[fb37c21bd6369d8c](old/distribution.json.gz)|741d29b7e84d9ccf7ec264757a7cb5ff02da133832893ecd753564e26bf9338e|
|候选完整版发行清单|[d628440b6f6aef3d](new/distribution.json.gz)|df934a09d14b40f64604d77e9913c5d0da6258a94c3233122be15480d64c3676|
|随堂包上次补页版|4ea90def27a734c3，ChemistryVision-Classroom-r2.zip|fc4b7641e986b2864df22c87819a1d5412160d5d78e117960a0b285e9cf3e11b|
|随堂包本次候选|d628440b6f6aef3d，发布根下 reports/classroom/ChemistryVision-Classroom.zip|ba912344efbdcbcd635b6ae3f2cd7d4534bf1519e869670173ab085fbcb4b4b8|

均为 1.0.0，场景 75ca6398b267311f。清单指纹基于解压后的 distribution.json。随堂包比较基线 4ea90def 已带第 58 页，与完整版旧基线 fb37c21b 有区别。

[发行清单及分卷对照](manifest-comparison.json)显示，17,215 个文件中仅 app.js、data/library.json 和 data/chemistry.sqlite 变动。49 个分卷中仅 viewer-01 和 viewer-02 两个变化，6 个平台程序的声明摘要均相同。两边各实读 viewer-01、viewer-02、media-json-01、pages-1-01、pages-3-01，逐卷核对指纹，抽取应用脚本和样式、独立演示外壳、三份步骤、资料库、索引和五张原页，与实际导出输入核对。其余分卷只比清单。索引资产只多了以下三个 additional 条目。独立单文件除 additional 和 images，播放程序、原有图片、教学数据与各五步状态均相同。

本机分别从 [原版记录](old/export.json)和[候选记录](new/export.json)中的项目服务导出，再由[候选发行程序](new/linux-runtime.json)独立重复一遍。后者是 runtime/linux-amd64/chemview，摘要以 f0044711 开头，项目工作副本以 cccdc329 开头。三份 HTML 的全文件摘要逐一相同。没有以 Linux 结果推断 Windows 程序。

## 先复现旧问题，再复查修订版

下表均为 P2。各次均从新建离线上下文的本地单文件打开，期望出现能解码的原书图，印刷页和 PDF 页都正确。完整过程另从非零进度复测并关闭回到原步骤。

|资源和操作|原始完整版|候选完整版|
|---|---|---|
|V01.html，demos/ions，直接点必修一第 58 页|[仅定位，0 图](old/first/V01.html.jpg)，失败|[第 58 页，PDF 64](new/first/V01.html.jpg)，通过|
|V02.html，demos/cell，点熔融 NaCl 电解再点第 25 页|[仅定位，0 图](old/first/V02.html.jpg)，失败|[第 25 页，PDF 31](new/first/V02.html.jpg)，通过|
|V03.html，demos/cell/electrolysis，直接点第 25 页|[仅定位，0 图](old/first/V03.html.jpg)，失败|[第 25 页，PDF 31](new/first/V03.html.jpg)，通过|
|V03.html，切到铜锌原电池再切回熔融 NaCl 电解，重新点第 25 页|[仍只有定位](old/run/V03-returned-sidebar-B3-P25.jpg)，失败|[返回后仍有原图](new/run/V03-returned-sidebar-B3-P25-decoded.jpg)，通过|

[原书材料、解码图摘要、正文锚点和脚本比较](origins.json)来自 books/26-Chemistry-01.pdf 与 books/28-Chemistry-03.pdf。页图的 SHA-256 与实际发布分卷解码图逐字节一致。为避免同一张错图在几处复用，再按纸书页加六定位原件，核对原文和整页灰度。两图等比例来源，统一转成 256 × 356 亮度网格作数值比较，记录每像素绝对差的平均值。阈值 6/255 是本次检测规则。P120 没有内嵌图，单独核对原文。

|来源|纸书 / PDF|实际打开次数，旧 → 新|候选平均差，满量程 255|教学条件和判读|
|---|---|---|---|---|
|B1-P58|58 / 64|1 → 2|1.15363|NaCl 与 AgNO₃ 两种溶液混合，是离子反应讨论的第 4 组。|
|B1-P61|61 / 67|1 → 1|1.14242|白色沉淀、Ag⁺ + Cl⁻ → AgCl↓。|
|B3-P14|14 / 20|11 → 11|0.95955|图 1-2-2 双液装置，锌负极失电子，铜正极析铜，盐桥提供离子通路。|
|B3-P24|24 / 30|11 → 11|1.14070|直流电、熔融氯化钠，石墨阳极氧化氯离子，铁阴极还原钠离子。|
|B3-P25|25 / 31|3 → 7|1.15139|上半页比较两种电池，下半页另讲饱和食盐水。熔盐演示明确写了“这里没有水参与”。|

次数只计[完整版旧版](old/run/operation.json)与[完整版候选](new/run/operation.json)主流程的逐次打开，包含直接入口、教学参考、模型说明和切回后的重访。首次观察和独立边界试验另列。旧版 23 次有图，4 次只有定位。候选 10 次侧栏、14 次教学参考、8 次电池模型说明共 32 次有图，无外部请求或脚本异常。播放、暂停、继续、复原、开闭电路、盐桥拆装和原页返回均已实际操作。控制配比和指定精确进度使用 input 事件，其余操作使用浏览器模拟触屏点按。

- [氯化银计量](new/run/V01-ions-mass.jpg)按 4 份硝酸银与 3 份氯化钠检查，溶液中 Ag⁺、NO₃⁻、Na⁺、Cl⁻ 分别余 1、4、3、0 份，白色 AgCl 固体 3 份。模型说明界定了溶度积和近似计数。
- [双液原电池](new/run/V02-battery-mass.jpg)转移 0.04000 mol 电子，锌减轻 1.308 g，铜增重 1.271 g。锌、铜的摩尔质量取 65.38 和 63.55 g/mol，反应物足量。
- [熔融电解](new/run/V02-electrolysis-mass.jpg)以 100% 电流效率为例，转移 0.04000 mol 电子，得到 Cl₂ 0.02000 mol 和 Na 0.04000 mol。反应图标注微观示意，迁移符号不表示实测速率和轨迹。

## 尚存 P2，建议单独复核

|范围与复现|预期|实际证据与暂用方式|
|---|---|---|
|V01.html，氯化银 → 模型说明 → 第 120 页。随堂包演示/01-氯化银沉淀.html 的原始字节相同。|同一主题的溶度积补充说明应显示 B3-P120 原图。|[模型说明](new/edge/ions-help.jpg)有按钮。[点击后](new/edge/ions-help-P120.jpg)仅定位 PDF 第 126 页，图像 0 张，[原版](old/edge/ions-help-P120.jpg)也如此。可在完整版教材库另查本页。|
|V02.html 切为熔融电解，再点教学参考。V03.html 反向操作。|顶栏与讲解跟随当前装置，或明确标为仅供原课参考。|切换后的[电解主图](new/run/V02-electrolysis-mode.jpg)显示电源和熔盐，[参考](new/edge/electrolysis-from-other-mode.jpg)仍讲双液原电池和盐桥。[反向主图](new/run/V03-battery-mode.jpg)已出现盐桥，[参考](new/edge/battery-from-other-mode.jpg)仍讲熔盐。主图、实时侧栏和两极反应正确。可从目标文件直接打开。|
|五个目标原页面，放大 → 旋转一次 → 复位。|按通常完整复位含义应恢复正向。|“复位”恢复缩放与居中，仍横向，旧版复现 5 次，候选 8 次。候选第 61、14、24 页均可继续转三次或关闭重开[恢复原方向](new/upright/actual.json)。这是操作标签的歧义，未影响模型自身复原。|

跨主题导航另有归档边界。V01 顶部切到电化学再查 [14 页](new/edge/other-topic-B3P14.jpg)或 [25 页](new/edge/other-topic-B3P25.jpg)，以及 V02 跨到离子沉淀查 [58 页](new/edge/other-topic-B1P58.jpg)，都只展示定位及去教材库查看的提示。独立单文件只携带本次所选课题的图。课堂需要两个主题时需准备相应的单文件，不能把在 V02、V03 的通过结论套用到 V01 的跨主题导航。完整操作与主图文字见[原始边界记录](new/edge/actual.json)。

主流程旧版 98 项中 89 通过，9 次 P2 失败来自 4 次缺图和 5 次旋转后复位。候选 111 项中 103 通过，8 次 P2 失败均来自旋转后复位。候选的 31 项 P0、35 项 P1 均通过。后两版点击次数随可见按钮数量不同。第 120 页与教学参考两项在额外边界表按入口判定，独立于主流程，不重复合计。

## 随堂 ZIP 的改动与实点

[逐文件对照](classroom/delta.json)覆盖两包全部 471 个成员。463 个成员内容相同，含全部 438 个 GLB、六个演示文件和课件目录。八项变化覆盖两个 SHA256SUMS、首页、三维入口、三维目录与说明、课堂索引和课程总表。[深层比对和实际点击](classroom/catalog/comparison.json)确认前七项是构建号及其相关摘要，课程总表只更新版本戳和两个电池资源的 additional。演示目录的氯化银单文件在两版都和本次候选 V01 完全相同，SHA-256 始于 73746ce3。随堂包没有另附 V02、V03 两个独立电池演示文件。

离线打开 ZIP 中的课程总表.html，选“课堂素材”，按资源 ID 检索。依次点击“回查教材”的各个页号，核对纸书号、PDF 号、页面资源 ID、返回后的原主题。以下各项 P2 通过。总表链接进入目录，完整单文件的实际教材图另见上表。

|入口|上次补页版|候选版|
|---|---|---|
|demos/ions|[61、58](classroom/catalog/fc4b7641-0-links.jpg)|[61、58](classroom/catalog/ba912344-0-links.jpg) · [第 58 页目录](classroom/catalog/ba912344-0-B1-P58.jpg)|
|demos/cell|[14、24](classroom/catalog/fc4b7641-1-links.jpg)|[14、24、25](classroom/catalog/ba912344-1-links.jpg) · [第 25 页目录](classroom/catalog/ba912344-1-B3-P25.jpg)|
|demos/cell/electrolysis|[24、14](classroom/catalog/fc4b7641-2-links.jpg)|[24、14、25](classroom/catalog/ba912344-2-links.jpg) · [第 25 页目录](classroom/catalog/ba912344-2-B3-P25.jpg)|

[原有随堂包验证范围](classroom/ba912344/DETAIL.md)独立重跑 79 项均通过，覆盖首页四个分子、六项入口、12 页教学内容、幻灯片结构及七个配套网页。新增的边界探查在上述 79 项以外。PowerPoint 原生放映及真实希沃大屏操作均待实机验证。没有进行压力、课堂耗时或帧率测试，也没有并入以往评分。
