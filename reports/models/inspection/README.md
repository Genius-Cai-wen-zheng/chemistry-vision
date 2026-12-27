# 核对 PPTX 中的真实三维对象

[实际课件触控录屏](Native-Objects.mp4) · [三维模型与录像](../rotation/README.md) · [逐个查看 438 个模型](index.html) · [核对表](views.csv) · [独立验收](../../update/r48/NATIVE.md)

## 老师怎样试

1. 下载[随堂包](../../classroom/ChemistryVision-Classroom.zip)后完整解压。打开 `00-打开化学视界.html`，选择甲烷。用手指向斜上方拖，观察原本位于碳后方的氢。点「保存与取材 → 查看网格」，可沿任意方向转动三角面。也可用箭头、加减和复位按钮。
2. 点「打开 PPTX 或 GLB」，选 `课件/分子的空间结构与极性.pptx`。完整版可从「三维实验室 → 设置与下载 → 核对 PPTX 或 GLB」进入。文件在本机读取。这个示例共 12 页，应列出 7 次使用，分布在第 1、4、5、6 和 11 页。
3. 选第 1 页的水。按四次向右箭头，每次转 22.5°，近处的氢会挡住远处的氢。切到实体后再复位。转到第 5 页查看氨的三角锥，或选第 11 页的四氯化碳。点「打开模型」可继续测距、测角。
4. 保存核对记录，和自己的课件一起保留。课件里每出现一次对象，就有一条记录。同一模型放在两页会列两次。模型被重新编码或换成个人版本后，请返回原文件核对来源。
5. 在学校的 PowerPoint 打开课件副本。在编辑视图选中模型查看三维工具，拖动后保存副本，再打开确认。放映时另查直接触控、播放、网页跳转和返回。演示软件若只显示预览图，需要交互时请使用同包的 HTML。

**核对的边界。** `same` 说明从幻灯片对应关系中取出的 GLB 与已知原件字节相同。此功能按白名单读取库内模型。`other` 只表示没有匹配，不能推断分子错误。核对页呈现 GLB 内部网格，无法模拟所有 PowerPoint 相机、灯光、幻灯片动画或排版。还须检查周边文字、离子电荷与讲课语义。支持普通未加密的 PPTX，最大 512 MiB，最多 800 页。单个模型超过 6 MiB、内容损坏等情况应回到来源查看。另有解析预算，详见[文件读取实现](../../../source/src/nativeFiles.js)。

## 怎么找证据

打开本地 `inspection/index.html`，输入 `CH4`、`C₆H₆`、名称、资源编号或教材页。左图为初始网格，右图为转动 22.5° 后的实体。两幅均是核验时的静态留样。点「打开三维模型」后，实验室可以连续旋转，需要同级上方保留 `ChemistryVision-3D.html` 及相对路径。GitHub 预览页无法执行这些离线网页。可用[Firefox 测试记录](index-qa/checks.json)核对 7 种宽度、筛选、下载、返回三维页和 876 幅原图解码的结果。

![离线实际核验页](index-qa/1366.png)

## 读回、转动、再次投射

下表使用安装标识 `1.0.0-cc62538037` 对应资源。此流程验证文件传递和显示。独立检查科学几何、分子语义与触控的结果另见[科学复验](../../update/science48/README.md)和[触控复验](../../update/r48/README.md)。

| 过程 | 样本及实测 | 留下的证据 |
| --- | --- | --- |
| 真正插入课件 | 用本机 MCP 的 `export_materials` 和 `insert_pptx` 插入 19 份 9 页测试稿。每份至多 24 个对象。逐件核对页序、原件摘要和模型文件名。438 个对象各出现一次。 | [课件编号、幻灯片与摘要](decks.json) |
| 浏览器重新读取 | Chromium 156.0.8078.79 打开离线库，按页选择对象，切换网格与实体。438 份记录共 6,981 个球体、12,733 个杆段和 20,266,536 个三角面。杆段包括离域标记、虚线和晶格辅助线，数量不能充作化学键数。 | [逐对象和原始画布摘要](chromium/result.json) |
| 独立几何对照 | 从 PPTX 里取出 GLB，由 Trimesh 读取三角网格，再用 Embree 独立求每条视线的首次相交。横纵各每 4 像素抽样一次。876 幅实绘画布共 30,292,080 个采样点，1,805,139 次有相交。1 个轮廓边界差异，物体内部差异 0。 | [逐项视线采样与错误注入](chromium/rays.json) |
| 最前方的材质 | 实体模式比较材质颜色的通道差，计入光照、反射、整数取整和高光饱和。852,941 个可判别点均满足前表面颜色关系。此法不能识别所有同色表面之间的互换。 | [复测代码](../../../source/tools/native_pixels.py) |
| 单点追查 | 2,2-二甲基丁烷的实体图，像素 (369, 221)。从文件读取的六位小数四元数复算时，采样点在三角形内约 0.000035 像素。使用精确的 22.5° 旋转，则在边界外约 0.000001 像素，与原始画布透明度相符。保留原始差异。 | [原图](chromium/object-197-solid.png) · [两次投影和 3 × 3 邻域](native-edges.json) · [复算](../../../source/tools/native_edges.py) |
| 立体构型 | 读取同一批取出的立体信息。用 113 个有明确标记的模型核对构型，70 个涉及四面体中心，44 个涉及双键，其中 1 个同时涉及两种。另有 5 个故障注入。 | [按编号结果](deck-stereo.json) |

### 格式与兼容图

使用 Microsoft Open XML SDK 3.5.1 解析 19 份稿件的原始 XML 和兼容分支。[逐课件日志](office/sdk-summary.log)的 `Raw`、`Office2019` 均读到原生三维关系，`Office2010`、`Office2016` 和 `Microsoft365` 模式均选中了 PNG 回退，验证器未报错。这里列的是 SDK 的兼容性枚举。尤其不能从 `Microsoft365` 一项推断 Microsoft 365 桌面版实际能否读出模型。

LibreOfficeDev 26.8.0.0.alpha0 将九页母稿和 19 份结果分别转换为 PDF。结果共有 171 页，其中 110 页有测试对象。全部 438 个位置有可见变化。每一处都核对了 GLB 关系、PNG 回退位置、原 WebP 与 PNG 的透明度、等比例变换及幻灯片边界。比较区最少有 15.66% 的像素亮度相差至少 12，项目下限为 0.1%。从相机和球体推算的投影轮廓相对预览图最大差为 0.813 像素，上限 4。兼容画面与合成图三通道平均绝对差最大为 9.060，色阶 0 至 255，上限 15。

[438 处记录](office/results.json) · [转换日志](office/libreoffice-pdf.log) · [第一份结果的首页](office/objects-001-slide-1.png) · [最后一份结果的首页](office/objects-433-slide-1.png)

### 异常输入与界面

- [Firefox 153 的 12 个样例](edge-firefox/results.json)和[Chromium 的相同样例](edge-chromium/results.json)包括 12 页真课件、独立模型、损坏数据、外部关系、孤立媒体、重排和空白页。未引用的 GLB 不应被计入幻灯片。不能确认时应提示，并能重新打开正常文件。
- 另有 [Firefox 本地文件](layout/firefox/checks.json)、[Chromium 离线模拟](layout/chromium/checks.json)、[本机服务](layout/installed/checks.json)共 63 个布局状态。320 和 390 CSS 像素宽时仍需要纵向滚动，请留意下方按钮。Chromium 离线测试只放行内存中同一份页面字节。Firefox 直接使用 `file://`。真实希沃机的触摸及缩放仍要验证。
- 两种个人素材、每种三个方向共 6 份测试文件，由另一套流程检查来源坐标和实际网格。镜像、比例错误、缺杆、元素错误、杆偏移和压扁网格的六次错误注入均被拦截。[逐文件数据](personal-mesh/results.json)和[日志](personal-mesh/verify.log)单独统计，不在内置 438 份之内。

[复跑命令和依赖](../../../source/README.md) · [课堂真机记录单](../../Seewo-field-sheet.pdf) · [范围与失败记录](../../update/README.md)

再用老师可下载的离线 ZIP 中的 GLB 复算了 438 个模型的 876 幅画面。共采样 30,292,080 条视线。内部几何偏差为零，852,941 次颜色检查没有错色。剩余一个轮廓边缘差异另用高精度姿态检查。详见[复算数据](replay-rays.json)、[命令输出](replay-rays.log)和[边缘检查](native-edges.json)。

在已构建的 source 目录，用以下命令可以对相同的 PNG 和离线库 GLB 做几何复算。核对页不能重建教师的原稿。复现文件插入和取回的完整环节请先执行 `native_roundtrip.py --all`。

```bash
python tools/native_pixels.py --out ../reports/models/inspection --shelf ../reports/models/ChemistryVision-3D.zip --report work/recheck.json
python tools/native_edges.py --in ../reports/models/inspection/chromium --out work/edge-recheck.json
```

## 看一次真实课件的操作过程

[带字幕的 55.56 秒录屏](Native-Objects.mp4) · [原始 WebM](tour/page@9b600107f67f7f4b05c935cc2caa78d2.webm) · [操作与时间](tour/checks.json) · [逐帧复核](tour/replay.json) · [实际下载的 7 项核对记录](tour/objects.json) · [课件中的水](tour/PPTX-GLB.png)

| 从哪里看 | 操作 |
|---|---|
| 开始 | 斜拖甲烷，留意近侧和远侧四个氢的位置 |
| 6 秒 | 打开 GLB 的三角网格，拖动并切到实体 |
| 15 秒 | 读入随堂包的 12 页 PPTX，按页列出 7 个原生对象 |
| 19 秒 | 旋转到水的侧面，近氢挡住远氢，切换实体并复位 |
| 29 秒 | 第 5 页的氨，转动后观察三角锥 |
| 37 秒 | 第 11 页的四氯化碳，双指放大至 137.5%，转动、复位 |
| 50 秒 | 下载 JSON 核对记录，回到实验室继续旋转同一个模型 |

Linux 上的 Chromium 156 以离线请求拦截接收与下载版完全相同的单文件。仅该页一次请求。触摸由浏览器自动化产生，橙圈标示指针。没有注入模型画面。录制 1440 × 810，成片 1440 × 900，每秒 25 帧。去掉开始的 81 帧浏览器启动画面，仅在下方追加字幕条。复核 1,389 个时间戳与相应原始帧，比较区域为上方 1,440 × 800，降采样至 288 × 160 后逐帧亮度平均绝对误差最大 0.222 级。七段均有实际内容变化，无空白应用帧。按原速保留等待、重绘和指针停顿。它不能说明希沃实机连续帧率或 PowerPoint 播放能力。

### 先前遇到的等待与复查

首次[快速演练](tour/pilot/first.log)在按四氯化碳复位后的[检查](tour/pilot/trace.json)读到旧缩放值 1.375。两个事件记录相隔 210 毫秒。当时检查只等到没在拖动，不能确认已完成下一次绘制。[当时的屏幕](tour/pilot/error.png)和错误已保留。应用代码和课件不变，在检查器中增加只读观察，等待画布实际写入复位后的姿态与缩放，再核对全部预期值。未改播放速度。

- [第二次快速演练](tour/pilot/retry.json)两次复位均读回初始姿态，点击到页面写入为 122.1、22.3 毫秒。
- [首次完整操作](tour/first/Native-Objects.mp4)并行任务较多，拖动较慢，时长 79 秒。[观测](tour/first/checks.json)为 14.8、12.8 毫秒。[全部 1,975 帧核对结果](tour/first/replay.json)与[原片](tour/first/page@96eb4c0a21eafdc71beae316ac799f48.webm)保留。
- 本页第二次完整操作使用相同浏览器、课件、测试动作和观察方法。两次记录为 17.2、17.9 毫秒。这些时间只覆盖网页 click 至写入 DOM，不能作为手指到实屏反馈的成绩。

从源目录复核本页成片，可将下列命令的输出写到独立工作目录。重新录屏时等待时间取决于本机，切掉的开头帧数应以新录屏为准。

```bash
python tools/classroom_tour_qa.py --raw-dir ../reports/models/inspection/tour --movie ../reports/models/inspection/Native-Objects.mp4 --out work/replay-inspection.json
```
