# 化学视界 1.0.0 验收记录

**[R52 数据库和接口交付记录](update/r52/README.md)**　[发布差异](update/r52/delta.json)

**R51 历史资料**　[全库三维核对册](models/distance/Measure-Review.html) · [操作图解](classroom/r51/guide/Teacher-3D.pdf) · [修复前后的课件实测](models/distance/README.md) · [版本与复跑](update/r51/README.md) · [安装记录](installation/r51/README.md) · [浏览器性能](performance/r51/README.md)

下表和各分目录保留早期版本的归档。请以与文件摘要对应的版本阅读各项结论。

**目前可以离线试讲，希沃教室现场尚未验收。** 先看[更新记录及复验范围](update/README.md)，到校后带上[双面打印单](Seewo-field-sheet.pdf)和[操作说明](independent/SEEWOCHECK.md)。所有试验在授权范围内使用，截图、表单和原页不得公开转发。

| 需要核对的内容 | 记录 | 如何查看 |
| --- | --- | --- |
| 安装与课程判断 | [R49 升级](installation/r49/README.md) · [按教材检索](scope/r49/README.md) · [三位页码](update/reader/README.md) | 安装标识 `1.0.0-2288ce7ae9`，完整清单的 SHA-256 见[版本记录](update/README.md)。 |
| R49 独立复验 | [范围和结论](update/suite49/README.md) · [原检查组](update/suite49/groups.csv) · [逐页操作](update/suite49/controls.html) | 945 项直接复测通过。6,292 项沿用相同文件的旧证据，3,987 项保留 R48 结论。 |
| R48 独立复验 | [报告](update/suite48/README.md) · [逐项记录](update/suite48/index.html) · [15 分钟现场单](update/suite48/SEEWOCHECK.md) | 此轮原判据 11,224 项全部符合，附加计时中 8 项未达建议。现场 8 项仍缺设备证据。 |
| 教材与科学数据 | [科学验收](update/science48/README.md) · [数值与判据](update/science48/NUMBERS.md) · [按编号查证](update/science48/index.html) | R48 的实际内容 4,113 项检查与 38 个人工构造输入分开统计。 |
| 三维教学 | [拖动和点取](models/rotation/r48/REPORT.md) · [网格和视频逐帧对照](models/rotation/README.md) · [读取课件中已有的三维对象](models/inspection/README.md) | 先看[短录屏](models/inspection/Native-Objects.mp4)，再从[核对页](models/rotation/index.html)下载本机 GLB、原始坐标和逐帧记录。 |
| 前版独立复验 | [报告](independent/REPORT.md) · [逐项记录](independent/index.html) · [逐资产来源](independent/assets.csv) | 在本机保留整个目录，打开 index.html。可用资源编号、页码和严重程度筛选，核对预期、实际、复现步骤和证据。 |
| 初次发现的问题 | [原始报告](stage1/REPORT.md) · [复验对照](independent/unchanged.json) | 按快照复算历史结果，后续变动请看[更新记录](update/README.md)。 |
| 三维资产 | [模型与核验](models/README.md) · [Blender 独立导入](models/blender-audit/results/report.md) · [遮挡与点取](models/geometry/REPORT.md) | 核对真实网格、内嵌模型、三维坐标与双视角渲染。 |
| 课程覆盖 | [可检索总表](coverage/index.html) · [按主题](coverage/topics.csv) · [按步骤](coverage/steps.csv) · [按图表](coverage/figures.csv) | 5 册、15 章、65 课目，753 个主题，1,369 个课堂资源，3,535 个可定位状态。 |
| 教材审读 | [必修两册](books/reading12.md) · [反应原理](books/reading3.md) · [结构与有机](books/reading45.md) | 按教材章节查看示范内容、适用条件、表述限制和出处。 |
| 动态演示 | [十项演示的原片与分帧](motion/README.md) · [200 个有机反应示意](organic/README.md) | 结合对应的模型、方程式、反应条件和步骤复查，避免以元素守恒替代化学可行性。 |
| 教师入口 | [随堂包与离线试用](classroom/README.md) | 直接打开样课，比较 PPTX 中的模型与网页版可做的操作。 |
| 早期 Kimi 使用范围 | [触发与跳过](scope/README.md) · [安装及检索独立复验](../source/acceptance/installer/results/741d29b7e8/README.md) | 两套样本有交集，340 条来自版本库，独立去重后合计 347 条。 |
| 安装与连接 | [Kimi Code 默认识别、Work 插件宿主和 Windows 兼容测试](installation/README.md) · [干净重建](build/README.md) | 区分真实客户端、本机固定工具请求和待验证的桌面宿主。 |
| 在课件中使用 | [PowerPoint 逐对象](pptx/README.md) · [单文件交互、教学步和批注](sessions/README.md) | 可按模型编号核对 PPTX 内部对象与出处。 |
| 现场准备 | [74 秒操作录屏](classroom/Classroom-tour.mp4) · [浏览器帧间隔](performance/README.md) | 保留未达标的长帧、测试条件与真实设备待测项。 |

## 如何读前版的数字

- 依据提供的规格独立重写了 38 个检测器样例，其中 17 个应接受、21 个应拒绝。38 项都符合预期。另有 11 个故障注入。没有拿到 Siri 的程序，历史成绩没有并入项目。
- 独立代理在项目上共记录 11,224 项内容和功能检查，在该范围内没有遗留的已知 P0 或 P1。每份资源可以有多项检查。覆盖和抽检的区别见[科学核查范围](independent/REPORT.md)。不能据此推断每行教材、每种构象和所有可能输入均经人工逐项认证。
- Linux 浏览器的 24 项性能观察中有 19 项未达到项目建议值，保留为 P2。真实希沃教室另有 3 项 P0、4 项 P1、1 项 P2 待验证。Windows PowerPoint、学校策略、实际触控延迟与末排可读性均须现场试用。未测项目不得记为通过。

## 复跑 741d29b7e8 历史记录

核对 `distribution.json` 的 SHA-256 为 `741d29b7e84d9ccf7ec264757a7cb5ff02da133832893ecd753564e26bf9338e`。网页构建 `fb37c21bd6369d8c`，场景 `75ca6398b267311f`。在 `reports/independent` 内运行 `sha256sum -c SHA256SUMS.txt`，原始记录保留生成时的文件名和测试路径。详见[源码构建](../source/README.md)、[独立测试命令](../source/acceptance/README.md)和[版本差异](independent/native-retest.json)。
