# 化学视界

把鲁科版五册高中化学教材带进课堂。老师能在 Windows 触摸大屏上旋转分子、实测模型键角、回看教材原页，也能把教案交给 Kimi Code 或 Kimi Work，让它按自己的教学思路做课件。软件可完全离线授课，学生无需设备。

**这是私有教学资料库。** 每位老师需有本仓库的读取权限和相应教材使用权限。请勿公开镜像、公开课件中的教材内容或分享个人配置。

## 把这一段发给 Kimi

> 请在我现在使用的电脑上安装 https://github.com/Genius-Cai-wen-zheng/chemistry-vision ，先读仓库根目录 AGENTS.md。为我的用户连接化学视界的 MCP 和高中化学 Skill，保留现有配置。实际验证教材检索、读图和水分子模型，再告诉我怎么打开。若当前是 Kimi Work，除非我要求同时配置 Code，请用 `--work-only`，再按安装器给出的本地个人插件目录接入 Plugin Builder。

要能操作当前电脑、读取私有仓库的客户端才能完成安装。已有 Kimi Code 的老师通常只需一次安装和一次新会话。Kimi Work 需要桌面端登记个人插件，按提示在「插件 → 个人」点 ＋ 安装。具体流程见 [给 Kimi 的安装说明](AGENTS.md)。本库不收取或保存 API Key，Kimi 提供模型和联网能力，用老师自己的账户。

## 不安装，先试讲

[下载随堂包（46.5 MiB）](reports/classroom/ChemistryVision-Classroom.zip)　·　[使用说明和复验记录](reports/classroom/README.md)

在 GitHub 文件页下载原文件，完整解压，双击 `00-打开化学视界.html`。点「甲烷」拖动模型，再点「开始授课」试讲 12 页样课。也可用「用 PPT 上课」打开带原生三维对象的课件。复制到教室电脑时保留整个文件夹。

随堂包包含 438 个三维模型、样课、覆盖五册的 6 个课堂演示入口和课程总表。需要查原书、备课、接入 Kimi 或使用全部 1,369 项素材时，请按下方步骤安装完整版。

## 先试三维模型

[单文件离线模型库](reports/models/ChemistryVision-3D.html) · [438 个三维文件和模型库](reports/models/ChemistryVision-3D.zip) · [可检索的课程总表](reports/coverage/index.html)

用 GitHub 文件页的下载按钮取得原文件。打开 HTML 后点「全部」，输入水或 H2O。点「测量」，依次点氢、氧、氢。拖动后仍能看到相同的空间键角。点「对比」选氨，随后在「保存与取材」中保存这一组互动网页。课堂需要断网时，先在学校电脑打开文件试用。

![从实际三维模型库导出的水和氨对比页](reports/models/shelf/webgl-1920-saved.png)

[三维格式与独立检测](reports/models/README.md)记录从 Blender 重读全部模型、从 PPTX 取出原生三维文件、绘制多个视角和复核坐标的结果。现场希沃和 Windows PowerPoint 放映仍需验证。

## 老师自己安装

1. 用有权限的 GitHub 账号下载并完整解压仓库，或用 Git 浅克隆默认分支。保留 `payload` 和 `runtime` 目录。建议为仓库、本机安装和临时文件预留至少 5 GB。
2. Windows 双击 `install.cmd`。macOS 或 Linux 在目录里运行 `sh install.sh`。提供 x64 和 ARM64 的本机程序，无需安装 Node、Python、Go 或数据库服务。安装脚本核对本机程序和资源；请先确认仓库来源可信。
3. 打开主目录下的 `ChemistryVision`。Windows 在资源管理器地址栏输入 `%USERPROFILE%\ChemistryVision`。双击 `01` 打开三维实验室，`03` 进入备课资料，`10` 进行希沃课堂演练，`11` 试讲示例。保留本机服务窗口。退出时关闭窗口或按 Ctrl+C。某些学校有程序运行策略，请遵守设备管理要求。

| 使用情形 | Windows 命令 | macOS / Linux 命令 |
| --- | --- | --- |
| 教师备课与授课 | `install.cmd` | `sh install.sh` |
| 只装离线教学工具 | `install.cmd --offline-only` | `sh install.sh --offline-only` |
| 只接入 Kimi Work | `install.cmd --work-only` | `sh install.sh --work-only` |
| Code 使用 Skill 和 MCP，关闭每次提交时的自动提示 | `install.cmd --skill-only` | `sh install.sh --skill-only` |

### 先讲一节课

「备课资料 → Kimi 备课」里提供《分子的空间结构与极性》原教案、12 页互动网页、PPT 预览和带配套网页的 PPT 包。也可直接运行入口 11。第 4 页依次点 H、C、另一个 H，比较从不同角度读出的 H—C—H 键角。第 8 页在水分子上画箭头。隐藏批注后可以旋转，再恢复批注会回到刚才的视角。

**给 Kimi 的备课示例**

> 请读「教案」里的《空间结构与极性.docx》。按我的教案先让学生观察液流，把氨和水的两套键角数据分开，补上来源页码。用我的原模板做 PPT，插入原生三维对象和对应的测量网页，另做一份能在大屏直接拖动的 HTML 课件。

保留老师指定的模板、风格与授课节奏。Kimi 负责写作、编排、生成成品和校对。化学视界负责给出上下文、原图、可直接使用的素材，以及向已有演示文稿插入素材的能力。教材是私有参考源之一，Kimi 可以结合权威公开资料独立核实。需要限制资料范围时可以明确说“只根据附件”“这次不要用本机库”或“不要联网”。

### 选用哪种演示

| 授课目标 | 形式与限制 |
| --- | --- |
| 直接转动、捏合、测距测角、切换结构与反应参数 | 本机应用或离线 HTML。三维模型可嵌入网页幻灯片，教学演示可按步号定位。 |
| 在熟悉的演示文稿中授课 | PPTX 可放入原生 GLB、MP4、矢量图、分步图，支持单击揭示与跳转。编辑视图中能否选中三维对象、放映中能否播放和操作，取决于 PowerPoint 版本。 |
| PPT 放映途中做测量或参数实验 | 用配套按钮打开同目录的独立 HTML，完成后返回。必须完整复制文件夹。学校限制外部链接时可手动打开 HTML。 |
| 网络或显卡条件有限 | 网页使用本地脚本与数据。硬件三维不可用时可直接对球面和圆柱面做三维光线求交。另有离线 PNG、SVG、MP4 可用。 |

## 从五册教材定位一份素材

在本仓库下载并双击 [离线索引](reports/coverage/index.html)。浏览器里选择“课堂素材”，检索 `C6H6` 或 `C₆H₆`。选择“原图与表”并搜索 `B4-P57#1` 可定位分子极性实验。点“交给 Kimi 取材”即可编辑并复制一段具体要求。索引只在本机生成文字。三维互动、原书和图件请在化学视界中打开，或让 Kimi 调取。

[课目与素材对照表](reports/coverage/topics.csv) · [素材清单](reports/coverage/assets.csv) · [分步出处](reports/coverage/steps.csv) · [图表编号表](reports/coverage/figures.csv)

## 资料范围

| 资料 | 内容 |
| --- | --- |
| 五册原书 | 必修第一、二册和选择性必修 1、2、3。共 778 个 PDF 页面，含卷首及附录。15 章、65 个课目和 753 个主题定位。 |
| 教材素材 | 4,874 个可定位的图、表、公式、局部等编目区域。可按原页和图号核对、放大与裁取，并非每个区域都有独立印刷图号。 |
| 三维 | 414 个分子条目、24 个晶体或结构截段、208 组双模型对照、7 个轨道或电子云视图。438 个单体 GLB 在课件中可复用。双模型按两个对象提供。 |
| 演示 | 488 个主题图解、210 个动态或反应演示，共 3,535 个可定位的分步状态。17 个常用板书范例和周期表。合计 1,369 项可检索课堂资源。 |
| 教师工具 | 课程知识图谱、原文与原图溯源、智能黑板、个人资料版本管理、素材夹与批量导出。题库仅预留入口，见 [后续计划](ROADMAP.md)。 |

课内教学演示围绕各册主题组织，课后习题仍可按教材页查阅。图示和专题讲解不等同于给每道习题配了独立动画。真实三维使用球体、有限圆柱、空间坐标、相机、深度与遮挡关系计算。分子数据区分气相实验参考、计算构象、理想化模型与晶体局部。示意动画不提供实测速率。智能黑板校验守恒与配平，不能代替化学可行性判断。

## 安装后管理

- 示例教案在「教案」，导出的图表和课件材料在「备课素材」。按自然语言改稿或新建内容时，Kimi 需查阅证据、保存独立草稿。老师在「个人资料」核对图像和条件后决定是否选用。原始教材与历史版本保留。
- 02 启动已安装在 PATH 上的 Kimi Code。04 检查当前版本和文件。已安装版 05、06 切换自动提示，07 断开当前用户的 Code 连接，08 打开个人资料，09 静态浏览。Work 的个人插件由 Work 独立管理。便携版的编号见其「使用前请读」。
- 已选用的个人资料默认可作为备课参考。要求“只看教材原文与原图，不读个人资料”时，三个相关查询可跳过个人库。本机自动提示只判断当前输入。希望会话全程不自动附加教材提示时，用已安装版 05 或 `--skill-only`，并重启 Kimi Code。彻底暂停访问需同时停用对应 Skill、MCP 与 Work 插件。
- 通过 Kimi 使用的摘录和图片可能随会话发送给模型服务。仅使用已获授权的材料，先去掉学生个人信息。不要把教案、教材或令牌作为公开搜索词。授课本身不依赖联网。导出文件请检查授权范围。
- 更新时重新取得私有仓库，在正常退出旧版本后再次运行安装器。程序按构建分目录安装，个人资料单独保留，老师自定义文件不会被替换。移除前先断开 Code、在 Work 卸载个人插件，再备份个人资料、教案和备课素材。

## 进一步阅读

[使用指南](source/pack/guides/使用指南.md) · [Kimi Skill](kimi-work/skills/high-school-chemistry/SKILL.md) · [只读数据库](kimi-work/skills/high-school-chemistry/references/database.md) · [个人版本规范](kimi-work/skills/high-school-chemistry/references/extension.md) · [PPT 插入](kimi-work/skills/high-school-chemistry/references/pptx.md) · [HTML 嵌入](kimi-work/skills/high-school-chemistry/references/html.md) · [来源和许可](source/pack/licenses/NOTICE.md) · [开发说明](source/README.md)

独立科学与交互复验见 [本版报告](reports/README.md) 和 [验收说明](source/acceptance/README.md)。[希沃现场清单](source/acceptance/SEEWOCHECK.md) 需在真实教室执行。可下载 [A4 双面记录单](reports/Seewo-field-sheet.pdf) 现场填写。自动化、模拟触控、文件结构检查和软件渲染均不能代替 Windows PowerPoint 与设备现场放映。当前仍需真机验证。
