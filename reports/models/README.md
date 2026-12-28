# 三维模型库与核验

[同一原件自由转动](distance/Measure-Review.html) · [原生 GLB 实录](distance/GLB-Live.mp4) · [测角实录](angles/Measure-3D.mp4) · [独立核对表](distance/independent/全库逐件核对.csv)

**R52 下载中保留了 R51 的模型与测量，已撤去网页备课提示词。** 选点后可点击「正视」「侧视」「转回」。共线时可选「横看」「沿轴」。14 个双原子分子只测距。晶体筛选只剩一两个粒子时按实际数量提示。详见[逐项测量、世界坐标和录像](distance/README.md)、[上轮测角记录](angles/README.md)与[本轮模型库测试](shelf/r51/browser.json)。

[下载离线网页](ChemistryVision-3D.html) · [网页及全部 GLB](ChemistryVision-3D.zip) · [转动核对页](rotation/index.html) · [读取 PPTX](inspection/README.md) · [双机位独立渲染](blender-audit/results/report.md) · [深度与点取](geometry/REPORT.md)

在 GitHub 的文件页点下载原文件。老师可只带一个 HTML 到教室，用新版浏览器离线打开。需要往 PowerPoint 里插入文件时，完整解压 ZIP。正式教学前请在目标电脑试放。

![离线模型库实际打开水和氨的对比组合](shelf/r51/webgl-1920-saved.png)

## 课堂操作

1. 从「全部」输入 H2O，点水。选择「测量」后依次选氢、氧、氢。第二点是角顶。这里的坐标给出约 95.8 pm 和 104.5°。视角只改变投影，不改变读数。
2. 点「对比」，找氨，试试单独拖动和联动旋转。也可用「微调」、加减和复位。透视适合看远近，正交便于对齐。
3. 点「保存与取材」。可把这组模型存成一份重新打开时从这里开始的网页，也可以单独保存原始 GLB 与说明 JSON。网页内含整个模型库。角度标记、临时批注和缩放不会覆盖原模型。
4. 在支持原生三维模型的 PowerPoint 编辑视图中选择「插入 → 3D 模型 → 此设备」。试选一个 GLB 并拖动。需要测角或并排切换时，用 HTML 网页。放映手势、WebView 限制和外部链接遵循学校本机策略。

## 可以复核的三维内容

| 项目 | 方法和证据 |
|---|---|
| 414 个分子与 24 个晶体及相关结构 | 网页从三维坐标、连接与半径构建对象。硬件加速时用三角网格。软件路径把视线与三维球体、有限圆柱求交并比较深度。两者都实时计算旋转、遮挡和选中。另有 7 种氢原子轨道用概率密度抽样的三维点云展示。 |
| 所有独立 GLB 和样课的 7 个嵌入项 | [Blender 逐件导入](blender-audit/results/audit.json)，检查网格、体积、材质、球心与连接。未发现视图贴片。样课在 5 页使用 4 种模型。[8 组两机位原图](blender-audit/results/renders/) 由 Cycles 重新渲染，供独立检查。 |
| 距离与角度 | [导入后的世界坐标汇总](blender-audit/results/summary.json)包含 6,981 个球心、78,393 对距离、6,832 条连接及 10,540 个角。坐标对齐只允许平移和旋转。教学网格保留接缝重复顶点，详见报告，未按 3D 打印要求验收。 |
| 立体化学 | 从[独立文件](native-stereo.json)和[生成的 PPTX](native-stereo-pptx.json)反读。对 113 个明确标有立体信息的模型，使用 RDKit 从坐标、原子和键重建。70 个涉及四面体构型、44 个涉及双键，其中一个两者都有。另有 5 个错误注入。 |
| 在应用里转动和点选 | [两个渲染路径的全量复核](rotation/r48/REPORT.md) · [画布样图](rotation/r48/gallery.html)。438 项各在两个视角下检查，1,752 次点选均为预期的近侧球。保留 WebGL 的 2,029 处边界差异及逐点解释。 |
| 真实模型与原片对齐 | [核对说明](rotation/README.md)和[独立复查](rotation/independent/REVIEW-24073abd.md)覆盖 438 个实际 GLB、84,096 帧、36 个相邻角度疑点。核对页支持手动转动、逐帧跳转，显示原始坐标和适用单位。 |
| 库内动效 | [逐文件解码记录](spin-audit.json)覆盖 653 段转动视频、125,376 帧、79,872 次同步位置比较。视频用于兼容播放，视角与测量交互请用三维页。 |
| 屏幕与点取 | [几何复核](geometry/REPORT.md)记录 C₆₀ 遮挡问题、修复复测和精度边界。22 种样本、176 帧、552,742 个射线采样点，包括网格轮廓差异和端视时的投影重合。 |
| 完整的离线网页 | [浏览器检查](shelf/browser.json)包括 Firefox 真实 file 文件入口、Chromium 精确字节离线拦截，以及软件和 WebGL 视图。实际触摸事件由测试工具生成，断网、测量、缩放、换模型、GLB 和 JSON 下载、保存和复开均有记录。另测 6 种屏幕尺寸的布局及按钮。 |

![用 Blender 将苯、足球烯、氯化钠和石英各渲染两个方向](blender-audit/results/library.png)

数据文件保留每个模型的几何说明、关联教材页与资料来源。资料来源与教学关联的意义不同。计算构象代表一种可能的结构。杆、颜色、辅助圆和晶格线是表达方式，晶体片段没有独立分子的含义。图上球的半径和 GLB 的显示尺寸不能当作核间距。

[取材界面代码与复跑命令](../../source/README.md) · [Blender 验收包](Blender-Audit.zip) · [几何复核包](3D-geometry-audit.zip) · [希沃独立复验](../independent/REPORT.md)
