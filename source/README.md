# 化学视界开发与复验

本目录供维护者与审查者阅读。老师安装请看[仓库首页](../README.md)，日常备课请看[高中化学 Skill](pack/skill/SKILL.md)。完整克隆含个人授权使用的教材、原图和演示，请保留在有读取权限的私有环境。测试请在独立检出目录进行，不要把教师的个人资料目录作为测试工作区。

## 在干净环境重建

使用 Linux、Bash、Python 3.12、Node.js 24 与 Go 1.26.12。在仓库的 `source` 目录中执行。留出约 5 GB 供展开与编译，完整浏览器验收和跨平台打包需要更多空间。首次获取 npm 和 Go 依赖需要联网，常规课堂演示无需构建环境。

```bash
source env.sh
python tools/restore.py
npm ci
bash build.sh
python tools/restore.py --verify
bash tools/server.sh
npm test
npm run test:server
work/chemview --root "$PWD/dist" verify
work/chemview --root "$PWD/dist" serve --no-open
```

`restore.py` 使用 Python 标准库，逐卷校验 `../distribution.json` 中的 SHA-256，再校验每个文件的路径、长度上限及摘要。它要求空白的目标位置。`--verify` 对已展开目录重算全部清单文件的摘要，便于确认未改动源码时的重建结果。它不下载资料，也不写 Kimi 配置。校验的一致性以受信任的仓库版本为基础。改动源文件后应检查差异，不能再要求新产物和旧摘要相等。

`build.sh` 以已审核的源数据和媒体为输入，重建网页、独立交互页外壳、GLB、索引和 SQLite。它复用随库交付的教材、切图、字体、静态图和视频。重绘或更换素材需要相应生成工具及重新复核。`tools/server.sh` 编译 Linux 本机服务和 Windows x64 程序。正式发行会另为每个平台编译精简版。可在本机浏览器打开终端输出的回环地址，用 Ctrl+C 结束。

## 直接读取与嵌入

| 用途 | 入口 |
| --- | --- |
| 查询语法、课目 ID、模型 ID | [Skill 与参考](pack/skill/) |
| 只读 SQLite、教学分步、素材与出处 | `dist/data/chemistry.sqlite` 和 [建表及填充逻辑](tools/database.py) |
| 教材页、图表裁切、文字稿与页码 | `dist/data/library.json`、`dist/books/`、`dist/pages/`。公式、键线与上下标需回查原页 |
| 结构数据和来源 | `dist/data/models.json`、[原始分子](src/models.json)、[晶体](src/solid.js)、[局部配位](src/localSites.json) |
| 三维渲染 | [WebGL 网格与场景](src/render3d.js)、[逐射线求交](src/raycast.js)、[点选及标注](src/pickLabels.js)、[GLB 导出](tools/modeldata.js) |
| 读回和核对课件 | [PPTX 关系与文件校验](src/nativeFiles.js)、[三角面解析和绘制](src/nativeMesh.js)、[核对窗口](src/nativeReview.js)、[独立射线对照](tools/native_pixels.py) |
| 课件组装 | [MCP 工具](server/mcp.go)、[原生 3D](server/pptx_model.go)、[视频](server/pptx_media.go)、[分步控制](server/pptx_interaction.go)、[交互页](src/stage.js) |
| 个性化 | [资料版本](server/personal_record.go)、[科学检查](server/personal_science.go)、[来源](server/personal_reading.go)、[扩充规范](pack/skill/references/extension.md) |
| Kimi Code 与 Work | [本机注册](server/user_config.go)、[课程识别](server/scope.go)、[Work 桥](server/cmd/workbridge/)、[安装流程](../AGENTS.md) |
| 题库 | [规划](../ROADMAP.md)。未开放自动出题或导入 |

在浏览器中直接拖拽模型时，球、杆和视点在三维坐标系中实时参与投影与遮挡。GLB 可独立导入兼容的桌面软件。MP4 是为无三维支持的放映端单独输出的固定视角动画，不能拖动或量角。选择 HTML 可保留测量、视角、教学步骤等交互。页面外壳允许教师在课件中选择明暗与布局，化学内容和来源由素材提供。模型和文本的差异需要先核定物相、测量方法与教材近似值。离散教学帧不能用作实验原始数据。

## 运行示范教案

[示例源码](examples/polarity/) 在资源服务之外，演示客户端如何读取 DOCX、分段查询、选择图文和可旋转场景、再把多个 HTML 素材嵌入本地演示。示例对讲课顺序有显式选择，未内置 PPT 风格生成器。Kimi 可以自己设计每节课。示例测试使用隔离的临时教师目录，不需要登录模型。

```bash
source env.sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r acceptance/requirements.txt python-docx
python -m playwright install firefox
cp -R examples/polarity work/lesson-demo
python work/lesson-demo/kit.py
python work/lesson-demo/bundle.py
python work/lesson-demo/liveqa.py
python tools/refresh_lesson.py
```

单文件示例生成在 `output/Polarity-Live.html`。最后一步生成 `output/Polarity-PowerPoint.zip`，用同版导出更新 7 个配套网页，同时逐字节保留示例 PPTX、教案、说明、视频。只有在准备重新构建发行文件时才加 `--sync` 同步两个示例。浏览器脚本使用系统 Chromium，默认路径 `/usr/bin/chromium`。需安装中文字体、FFmpeg 和 ffprobe。完整独立复核还用到 LibreOffice。参考脚本 [tools/session.py](tools/session.py) 只用标准 stdio MCP 调用。不会启动或向在线模型发出请求。

## 验收顺序

1. 按[独立验收说明](acceptance/README.md)冻结本次构建。合成反例、实物数据与教室设备记录分开计数。课堂交付仍需[希沃教师现场检查](acceptance/SEEWOCHECK.md)。
2. 用下列命令复核关键操作。`spinsqa.py` 逐帧解码检查 H.264 旋转视频与双模型时间对齐。其缩小的亮度图只检查视频，几何数据在模型世界坐标上测量。桌面端画面通过只说明该机型、视口和驱动的结果。
3. 教材、示意和分子编辑后，先重算相关模型与派生资源，再生成索引。保留来源和变更前后差异。原始页面、图号、条件或离子电荷不一致时停止发放相关素材，等待修复复验。

```bash
source env.sh
source .venv/bin/activate
python tools/mcpcheck.py --all
python tools/stepqa.py
python tools/entryqa.py --all
python tools/entryqa.py --pages --all
python tools/entryqa.py --open-pages --all
python tools/entryqa.py --open-pages --all --firefox-file --release ..
python tools/guideqa.py
python tools/inlineqa.py
python tools/inkqa.py
python tools/portable3d.py --export
python tools/spinsqa.py
python tools/native_stereo.py
python tools/site_models.py
python tools/organic_index.py
```

`entryqa.py` 用 MCP 实际导出的单文件课件复现指定步骤和父窗口控制。`--release ..` 选择上级发行目录中与当前系统匹配的程序，逐项对照根校验表和发行清单中的程序摘要。展开的 `dist` 仍应先执行 `python tools/restore.py --verify`。`--firefox-file` 将同一份 HTML 写入测试目录并用 Firefox 的离线 `file://` 会话打开。加 `--pages` 会把无分步的单文件也纳入，逐项比对内嵌原图的摘要和当前演示各步能看到的页码按钮。`--strict-pages` 使只有定位提示、缺少当前所指原图的情况返回失败。`--open-pages` 包含严格检查，还在每个演示首次出现相应按钮时通过网页事件打开不同的直接入口和教学参考入口，核对 PDF 页码、图像来源与解码。屏幕触摸与跨演示切换另测。可用 `ENTRY_LOG` 指定输出文件的主文件名。

默认使用本机回环，Chromium 只接收被测课件的原始字节。`--firefox-file` 在断网的 Firefox 上加载本机新建的测试父页及同目录的真实 HTML 文件。`--release ..` 从已信任的发行目录读取清单，验证本机对应程序后直接用它调用 MCP。也可用于 `python tools/mcpcheck.py --all --release ..`。只在可信目录运行，测试不会登录模型账户。`guideqa.py` 另用应用按钮检查标题、图像旋转复位、讲解与模型切换。

另开终端运行 `npm run serve` 供下列纯网页检查，默认只监听 127.0.0.1 的 3547 端口。与教师导出、下载有关的 GUI 测试请改用上方本机服务打印的地址，将其不带井号的根地址赋给环境变量 `URL`。

```bash
source env.sh
source .venv/bin/activate
python tools/measurementqa.py
python tools/angle_controls.py
python tools/frameqa.py --sizes 1366x768 1920x1080 --trials 3
python tools/frameqa.py --sizes 1920x1080 --dpr 2 --out work/frames-dpr2.json
python tools/boardqa.py
python tools/companionqa.py --all
python tools/gallery.py
CPU=1 OUT=galleryCPU python tools/gallery.py
```

在已构建的项目里运行 `python -B acceptance/personal_materials.py --all --strict`，按[个人资料验收说明](acceptance/PERSONAL.md)核对素材引用、改写、量纲、审核状态和原始版本保留。

个人资料测试仅在测试目录工作。联网核验须明确运行 `python tools/personalqa.py --online`，或为 Go 测试设置 `TEST_NIST=yes`、`TEST_PUBCHEM=yes`。这些复核依赖外部数据的可用性。科学准确性仍需要核对具体来源和适用范围。无法联系数据源或缺少真实设备时请记录未核验项目。

### 索引和触控录屏

`python tools/field_sheet.py` 离线生成两页 A4 教师现场空白记录单。使用 Noto Sans CJK SC。检查排版和项目编号后，将 `output/Seewo-field-sheet.pdf` 复制到发行仓库的 `reports/`。便携包 guides 中另有可打印的同版 HTML。

运行 `python tools/coverage_report.py --zip output/Course-index.zip` 从数据库、教材和导出清单生成离线 HTML 目录及四份 CSV。生成过程会逐一核对主题、关联、原书、分步文件、课堂讲评插图上的页码和数据库定位。运行 `python tools/coverageqa.py` 验证浏览器缩放、条目切换与给 Kimi 的取材要求。发布时复制 `work/coverage/` 到仓库的 `reports/coverage/`。

启动本机站点后，`python tools/classroom_tour.py` 录制真实网页操作并在原画面下方附字幕。需要安装 Playwright 的 FFmpeg、带 libass 的系统 FFmpeg 和 Noto Sans CJK SC。脚本使用模拟触摸，拒绝访问本机站点之外的资源。可用 `--gpu` 指定 WebGL，`--quick` 只检验流程。录屏不能替代设备性能实测。可用 `python tools/classroom_tour_qa.py --raw-dir ../reports/classroom/tour --movie ../reports/classroom/Classroom-tour.mp4` 解码复核每帧。`frameqa.py` 的 DPR 是模拟值，记录的是浏览器回调间隔。

### PowerPoint 文件验证

从已构建的源码目录执行 `python tools/pptxqa.py`。脚本先构造带备注和预设对象的九页母稿，再经真实 MCP 插入原生 GLB、图片、矢量图、视频和内部跳转。需要 LibreOffice、FFmpeg、.NET 8 SDK 与 Python 检查依赖。首次运行会通过 NuGet 还原 Open XML SDK。仅在无法使用 SDK 时才传 `--skip-sdk`，并保留该项未验证记录。

`python tools/pptxqa.py --full` 扩大到全部模型、矢量图、视频与分步图，耗时和存储需求显著增加。`--wine` 运行 Windows 构建，`--rerender work/pptxqa/某次输出目录` 复核既有批次。用 `--template` 指定自有且受信任的兼容测试模板。Office 的实际旋转、自动播放和跳转需要在现场放映软件另测。

要逐项核对全量 PowerPoint 插入与发行媒体的关系，执行 `python tools/pptx_inventory.py work/pptxqa/某次输出目录 --repo ..`。需要保留本次输出和匹配的分卷清单、媒体。脚本逐项反查幻灯片关系并给出对象编号、源文件、SHA-256 和变换后图像的比较表。

若要核对导出后的立体化学，用 NumPy 和 RDKit 运行 `python tools/native_stereo.py`。在全量 PPTX 验证后，再运行 `python tools/native_stereo.py --pptx-dir work/pptxqa/某次输出目录 --out work/native-stereo-pptx.json`。这一步解析每页模型对象的实际关系，定位 GLB，检查显示变换，重新根据三维原子中心和配套键表分配立体标记，对照目录中的结构标识，并执行镜像与双键位置错误的负对照。限有明确立体标记的条目。模型球心与化学键表分别来自 GLB 和同版配套数据。

### 导出和复测离线三维模型库

在已完成资源还原和构建的目录运行以下命令。

```bash
source env.sh
python tools/model_pack.py
python tools/model_pack_qa.py
```

第一条构建命令复用实验室与批注组件。它重建并校验每个原始 GLB 的 SHA-256，输出 `output/ChemistryVision-3D.html` 和 `output/ChemistryVision-3D.zip`。压缩包另含按中文命名的 GLB、模型表和原始结构数据。第二条使用 Playwright、Pillow 和浏览器环境。Firefox 直接打开本机文件，Chromium 只响应测试夹具提供的文件字节。结果写到 `work/model-pack/qa/browser.json`。通过 `SHELF_BROWSERS=firefox` 可只跑文件入口。

[Blender 复核脚本](../reports/models/blender-audit/README.md)使用独立的 glTF 导入器验证全部 GLB 和样课里的嵌入对象，不依赖网页渲染器。

### 三维核对册与真实浏览器记录

在 `source` 目录先用 Python 3.12 执行 `python -B tools/measure_archive.py`。给 `--id lab/mol/H2O` 可读取一项的 GLB 世界坐标、单位、教材页和来源。它直接检查下载到本地的课堂网页、核对册、独立选点表和浏览器记录，使用 Python 标准库。加 `--dist dist` 还将所有 GLB 与已展开的文件逐字节对读。

[完整复现步骤](../reports/models/distance/REPLAY.md)包括重新录制、解码比对、按原件独立投射、两种抬指次序和晶体筛选。单独执行 `python -B tools/teacher_3d.py` 可从 R51 截图和课堂包生成 A4 图解及打印检查结果。要重新统计帧间隔，可执行 `python -B tools/frame_summary.py ../reports/performance/r51 --out work/frames-r51`。

```bash
source env.sh
node tools/measure_views.cjs
python -B tools/measure_view_qa.py
python -B tools/measure_report.py
python -B tools/measure_atlas.py --audit ../reports/models/distance/independent
python -B tools/measure_atlas_qa.py --all --photos
```

独立表绑定相应课堂网页的 SHA-256。更改程序、模型或观测版本后，应先用独立重跑脚本采集新的全库选点表，再作为 `--audit` 的输入。历史记录应按原版本保留。

### 从实际 PPTX 读回 GLB

先生成离线模型库。在上面的 Python 环境中安装 `trimesh==5.2.6` 和 `embreex==4.4.0.post1`。以下实测环境为 Linux x86_64。临时课件保存在测试目录。命令只处理自带的示例与临时资料。

```bash
python tools/native_layout.py
python tools/native_roundtrip.py --engines firefox
python tools/native_roundtrip.py --all --engines chromium
python tools/native_pixels.py
python tools/native_stereo.py --pptx-dir work/native-round --out work/deck-stereo.json
python tools/native_evidence.py --zip output/PPTX-roundtrip-audit.zip
python tools/native_evidence_qa.py
python tools/personal_mesh.py
```

- 前两条和第三条的首批检查使用真实 12 页课件、单独的三维文件及专门构造的错误输入。布局测试包括本机服务版本与离线版。另见[独立教学操作验收](../reports/update/r48/README.md)。
- `--all` 另经 17 个工具中的 `export_materials` 和 `insert_pptx` 建立 19 份测试课件，核对 438 个模型。重新执行时可加 `--reuse` 读取同版生成器的文件，画面检查和几何导入仍要运行。每个对象保留初始网格与转动 22.5° 后的实体 PNG。测试包括核对 PPTX 页序、隐藏页、三角数和 GLB 摘要。
- `native_stereo.py` 使用 19 份含课件与编号清单的测试输出。此处的 113 个立体标记对象来自同一批 438 个模型，和旧版测试有重叠。
- `native_pixels.py` 从 PPTX 内提取 GLB，独立使用 Trimesh 和 Embree 光线求交。每次还对空图、平移和交换颜色的故障对照做检测。对已发布的原始画面可用以下命令复算。此方式按摘要使用同一 GLB，未重新生成或打开测试课件。保留首轮的输出文件，重跑时另设结果文件名。
- `native_evidence.py` 逐项匹配课件、声明、记录和画面，生成可检索的离线验收页。`native_evidence_qa.py` 实际解码 876 幅画布截图，再从证据页进入三维库。这些截图只用于验证。个人版本的网格另由 `personal_mesh.py` 验证，使用六个独立导出和故障注入，未并入 438。
- 另运行 `python tools/native_office.py`，用同批临时课件检查兼容图片与原生对象。先按 PowerPoint 文件验证一节执行 `python tools/pptxqa.py` 以准备模板与 SDK 项目。使用系统安装的 .NET 时设置 `CHEM_DOTNET_ROOT` 为包含 `dotnet` 的目录。只做兼容渲染可加 `--no-sdk`。每份课件都有九张幻灯片，另记录有实际插入的页数。详见[检查结果和格式支持范围](../reports/models/inspection/README.md)。
- `python tools/reference_delta.py --before /path/to/old --after .. --out work/reference-delta.json` 用于核对本轮指定的两个发行版本。旧版由[变更报告](../reports/update/README.md)定位。它对文件、分卷和数据库的差异有明确约束，其他版本需要建立相应的比较基线。

```bash
python tools/native_pixels.py --out ../reports/models/inspection --shelf ../reports/models/ChemistryVision-3D.zip --report work/recheck.json
```

### 实时 GLB 与原片逐帧核对

[核对页使用方法、失败与独立复查](../reports/models/rotation/README.md)。输入来自已还原的 `dist/data/media` 和同版本 `library.json`、`models.json`。先构建网页，使 `work/build/brief.json` 可用。使用前面三维验证的 Python 依赖，另需 FFmpeg、FFprobe、g++、libx264、Chromium 和 Playwright Firefox。完整运行包括约 31 亿条射线，耗时取决于 CPU。新检查目录不存在时从头运行，保留中断时的同版文件可用 `--resume`。

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python tools/native_motion.py --release .. --out work/native-motion
trace=work/native-motion/observations.json
python tools/motion_refine.py "$trace"
python tools/motion_tangent.py "$trace"
python tools/motion_neighbors.py "$trace"
python tools/replay_spin.py "$trace"
node tools/rotation_index.mjs --preflight
node tools/rotation_pack.mjs "$trace" output/Rotation-check.html
python tools/rotation_qa.py "$trace" --inventory
python tools/rotation_qa.py "$trace" --fallback
```

- 先对全部单模型记录做多角度比较，后四个脚本对本版发现的七段疑点视频做针对性复核。重编码调用制作端工具，放在临时目录，可能因不同编码器或 CPU 得到不同字节。检测器的失败记录与独立光线复测分开保留。
- `rotation_index.mjs` 从原 MP4 的 H.264 包读取显示次序和解码次序。生成的单页不依赖网络。WebCodecs 与兼容路径向右侧输出录像。左侧通过 `nativeMesh.js` 对原 GLB 做透视和深度比较。仅在收到对应图像后才报告定位完成。
- 想仅重建已发布的同版核对页，可指定 `node tools/rotation_pack.mjs ../reports/models/rotation/analysis/observations.json output/Rotation-check.html`。核对页和随堂包针对 R48 生成。独立复验及录屏都引用当时成品的原始摘要。R49 的程序、清单与课本阅读器有更新，模型、原片和场景数据不变。`native_motion.py` 重跑会记录当时的运行环境与清单，重建后文件摘要可随之改变。应用的安装文件清单与独立证据页分开核算。

### 生成随堂包与操作录屏

先还原并构建资源，运行 `bash tools/server.sh` 和上方的 `python tools/model_pack.py`。确认 `dist/examples` 中包含同版示范课。需要浏览器及 PDF 测试依赖，打印到校记录表时要有中文字体。

```bash
python tools/coverage_report.py
python tools/field_sheet.py
python tools/classroom_pack.py
python tools/classroom_pack_qa.py --pages
python tools/ref_taps.py --rounds 5
```

程序从课程索引、同版模型库和本机 MCP 取材，把五册演示选集与示范课写入 `output/ChemistryVision-Classroom.zip`。测试独立解压、检查每个文件、核对原生 PPTX 关系，使用 Firefox 在离线状态打开本机文件，再用 Chromium 检查 WebGL 路径。记录在 `work/classroom-pack/qa/status.json`。PDF 生成时间可能随环境改变，请按同一包的校验表检查。

本机服务启动后，可用 `URL=http://127.0.0.1:3547/ python tools/classroom_tour.py` 录制主程序操作。端口按实际服务填写。录屏需要 Playwright 录制组件、带 libass 的 FFmpeg、ffprobe 和 Noto Sans CJK SC。输出是 `output/Classroom-tour.mp4` 和 `work/classroom-tour/checks.json`。自动触摸与浏览器录屏不代表希沃面板的触控延迟或实机流畅度。

单独录制 PPTX 三维对象核对演练时，运行以下两条命令。输入是本机模型库和 `dist/examples/powerpoint.zip` 中的示例，不需启动服务。摄制过程中记录触控事件与复位状态。剪去开头空白时，按原片实测时间指定 `--encode --start=秒数`，只允许 1/25 秒的整数倍。帧数、时间戳和字幕以外区域逐帧对比。

```bash
python tools/native_tour.py
python tools/classroom_tour_qa.py --raw-dir work/native-tour --movie output/Native-Objects.mp4 --out work/native-tour/replay.json
```

### 课程范围和从原页取材

下面的用例运行合成提示、实际 MCP 与浏览器。分开记录触发是否合适、原页/素材排序和原文是否逐段相符。检索首位不代表自动核实了化学反应。老师可以限定来源，默认也可以结合公开权威资料复核。需先还原发行文件、安装浏览器和 MCP 依赖。

```bash
source env.sh
mkdir -p work/recheck
python tools/scopeqa.py server/testdata/scope.json server/testdata/crossover.json --out work/recheck/scopeqa.json
python tools/intent_coverage.py --release .. --out work/recheck/scope.json
python tools/title_recall.py --release .. --out work/recheck/quoted.json
python tools/title_recall.py --release .. --plain --out work/recheck/plain.json
python tools/reader_digits.py --app dist --out work/recheck/reader
```

- [R49 专项](../reports/scope/r49/README.md)包含对照表、旧版清单、相同脚本的两次执行、未命中的原始请求和标注方法。`title_results.py` 会按实际排名和命中的资源重新计算历史记录。`scope_delta.py` 只用于核对 R48 至 R49 特定允许列表，其他版本须先核清预期的功能变更。查看[R49 安装升级](../reports/installation/r49/README.md)和[阅读器三位页码](../reports/update/reader/README.md)的证据。
- 本机 Linux 下对 1,369 个演示逐项从指定的发布程序导出并操作，可用以下两个浏览器分别执行。运行时生成的 HTML 带有授权素材，临时用户资料和导出应保存在本机。`entry_evidence.py` 核对运行程序摘要、SQLite 中的 2,833 条关联、原页与导出物摘要和操作记录，不能把历史版本自动记成当前版。

```bash
ENTRY_LOG=chromium-release python tools/entryqa.py --open-pages --all --release ..
ENTRY_LOG=firefox-release python tools/entryqa.py --open-pages --all --firefox-file --release ..
python tools/entry_evidence.py work/step-entry/chromium-release.json work/step-entry/firefox-release.json --repo .. --dist dist --out work/recheck/entry.json
```

### 连接与安装复验

- `python tools/scopeqa.py server/testdata/scope.json` 同时检查宿主正则、实际范围判断和文本或数组两种提示事件。`python tools/personalqa.py` 在隔离用户目录中核对个人版本启用和禁用，检查三种检索都能跳过个人库。
- [独立安装验收](acceptance/installer/README.md) 可从新的发行目录模拟全新配置、跨页资料、代码版或 Work 插件入口、引用校验、插入课件、断开与修复。包含从五册 PDF 复核引文的独立命令。
- 需要在 Linux 验证真实 Kimi Code 2 的工具发现时，先为测试进程指定 `KIMI_TEST_CLI` 为本机官方客户端路径，`TEST_REPO` 为本发行仓库的根目录。运行 `python tools/kimi_smoke.py --installed --build`。验证默认版本识别时用 `python tools/kimi_smoke.py --installed --autodetect --trace-version --build`，会跟踪安装器调用的 `kimi --version`。可以用 `KIMI_TEST_TMPDIR` 指定有数 GB 空间且允许运行程序的临时目录。用 `python tools/kimi_smoke.py --plugin --build` 改走插件宿主，需要 Python 的 pexpect、pyte 和交互终端支持。临时 HOME 和回环模型服务隔离真实用户。测试按固定请求检查接线，不检验云端模型质量或 Work 桌面客户端。
- 生成 Windows 便携包后，可运行 `python tools/portableqa.py`。加 `--wine` 可在独立 WINEPREFIX 中执行已信任的 Windows 程序，Windows 测试机用 `--native`。在其他目录验证时以 `--repo` 指定同版发行根目录。
- 用 `python tools/win_install_qa.py --repo .. --wine` 独立执行 CMD 安装、复装、诊断与断开。要求 Linux 的专用测试用 WINEPREFIX，已安装 `wine64`，仓库及可选的 `--tmpdir` 的绝对路径为 ASCII。只对已验证来源的程序执行。Wine 的 PowerShell 可能仅有占位程序，另执行 `python tools/win_install_qa.py --repo .. --pwsh /path/to/pwsh --out work/windows-installer/expression.json` 验证校验命令。两项均需在真实 Windows 机上复核。

## 生成发行文件

在测试通过后，于干净的源码工作区执行以下命令。在 `work/repo` 生成新的私有分发树，在 `output` 生成 Windows 便携包及 Work 插件包。命令不会推送到 GitHub。更换教学内容后还需同步示例文件和手册，避免新旧版本混用。

```bash
source env.sh
python tools/release.py --portable
python tools/publish_source.py
```

开发脚本还保留 PDF 页面转换、媒体生成、晶体和公开数据整理路径。部分历史研究工具需要另行获取公开数据、结构研究环境或早期人工工作文件，不属于重建发行版所需的输入。教材原文及五册图像仅供有权限的教师与维护人员使用，请勿放入公共网站、公开仓库或错误报告。第三方软件及数据许可见[使用说明](pack/licenses/NOTICE.md)。
