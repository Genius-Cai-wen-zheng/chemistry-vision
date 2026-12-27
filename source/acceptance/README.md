# 化学视界独立验收

本次交付核查详见 [发布版复验](RELEASE.md)。教师现场操作见 [SEEWOCHECK.md](SEEWOCHECK.md)，教材条件纠偏见 [CONDITIONS.md](CONDITIONS.md)。随附证据时，解压整目录后用浏览器打开 [evidence/index.html](../../reports/independent/index.html)。可按资源 ID、组别、严重级别、结果或原文检索，在「修复复验」内看旧版与本次观测，在「现场演练」内查看八项缺失证据。

现有课程素材、12 页分子极性课件以及学校授课时使用的启动文件均按实际交付内容检查。独立样例和另行生成的 3 页 PPTX 只在测试中使用。脚本不编译或发布课程，不触发外部通信，可选的 `nist.py`、`pubchem.py` 与 `phase_refs.py` 用于联网更新公开科学数据。教师正常上课无需 Python、Node 或测试工具。

## 环境和输入

从含 `src/`、`books/`、`dist/` 和 `acceptance/` 的项目根目录运行。需要已备齐同一版本的程序与资源，`work/build/scene-version.json` 的程序和场景指纹应同时出现在 `dist/app.js`。检查 SQLite、JSON、页面、字体、预览、视频等是否来自相同构建。目录只有应用包或独立证据包时，不能据此复跑源代码对照检查。

核验环境使用 Debian 13、Python 3.12.14、Node 24.22.3、Go 1.26.12、Chromium 156.0.8078.79、Playwright Firefox 153、FFmpeg / ffprobe 7.1.5、LibreOfficeDev 26.8.0.0.alpha0、Poppler 26.05.0 和本地中文字体。Python 包版本见 [requirements.txt](requirements.txt)，JavaScript 依赖见项目根目录 `package-lock.json`。已有项目环境时仅需 `source env.sh`。新建 Linux 测试环境时可按下列步骤准备，在可联网的备课端进行。若源码镜像没有 `env.sh`，使用系统的可用 Python 与 Go 工具链，跳过该行。

```bash
source env.sh
python -m venv work/seewo-audit/venv
source work/seewo-audit/venv/bin/activate
python -m pip install -r acceptance/requirements.txt
python -m playwright install firefox
npm ci
(cd server && go build -trimpath -buildvcs=false -o ../work/chemview .)
```

安装系统级 Chromium、FFmpeg、LibreOffice 及 Noto Sans CJK SC。若 Chromium 命令路径特殊，可设置环境变量 `CHROMIUM`。Go 生成的 `work/chemview` 是 Linux 上实际调用的 MCP 导出程序，Windows 课堂版本另验。临时测试目录须与项目在同一文件系统，测试导出会在隔离目录以硬链接引用只读教材和输入资源。不要同时修改构建目录或导出程序。

## 一次完整复验

请为每次复跑分配新的工作目录。先独立验证 38 个样例，再核真实数据。`freeze.py --full` 复制并逐文件核对指纹，冻结目录写入 `work/seewo-audit/freeze`，需预留完整媒体库和测试截图的空间。为避免摄入未完成的批量渲染，等素材写入全部结束再执行本节。

```bash
source env.sh
unset CHEM_SRC CHEM_DIST
mkdir -p work/seewo-audit
python -B acceptance/freeze.py release01 --full > work/seewo-audit/release01.env
source work/seewo-audit/release01.env
python -B acceptance/run.py --out work/seewo-audit/release01
python -B acceptance/overlay_replay.py --out work/seewo-audit/release01
python -B acceptance/scope_boundary.py --out work/seewo-audit/release01
python -B acceptance/organic_entry.py --out work/seewo-audit/release01
python -B acceptance/service_speed.py --out work/seewo-audit/release01
python -B acceptance/cold_recheck.py --out work/seewo-audit/release01
python -B acceptance/publish.py --run work/seewo-audit/release01 --dest work/seewo-audit/publish-release01 \
  --native-review work/seewo-audit/release01 work/seewo-audit/freeze/release01/freeze.json
python -B acceptance/viewer_check.py --dest work/seewo-audit/publish-release01 --out work/seewo-audit/viewer-release01
(cd work/seewo-audit/publish-release01 && sha256sum --check SHA256SUMS.txt)
```

每一步请先确认成功。若 `run.py` 已报失败，保留原始报告和现场，查阅对应的 `.log` 与 `.json`。修复后在新目录用同一浏览器、相同视口、相同动作复查原例与相邻正例。`publish.py` 只整理本地记录，缺组、关键脚本或指纹不一致时拒绝完整汇总。若仅为阶段排查，可显式传入 `--interim`，证据页会列明缺项。`--mesh-supplement 另版目录/mesh.json` 只用于尚无自适应网格组的中间版本，补验带另一构建号，单独列示。`--report acceptance/REPORT.md` 只用在与该说明的程序指纹相同的版本。`--dest` 须为 `work/seewo-audit/publish` 开头的新目录。脚本不自行覆盖既有整套记录。

初次复跑若无以前留存的截图，旧案仍含原始数据与图像摘要。`viewer_check.py` 中成对图片检查使用本项目的历史图库，可由 `../reports/independent/images/` 内的 `before-*.png` 提供。按以下示例快速复验某组。

```bash
python -B acceptance/run.py --group baseline --group science --out work/seewo-audit/science01
python -B acceptance/run.py --group classroom --group layouts --out work/seewo-audit/classroom01
python -B acceptance/touch.py --engine WebGL --cycles 20 --out work/seewo-audit/gpu01
python -B acceptance/mesh.py --out work/seewo-audit/mesh01
python -B acceptance/run.py --group export --group sources --out work/seewo-audit/export01
python -B acceptance/run.py --group release --group annotation --out work/seewo-audit/sample01
```

|检查组|真实数据和复核范围|
|---|---|
|baseline|`baseline.py` 与 `checks.py` 仅重建给定坐标和故障。17 个应接受、21 个应拒绝。拒绝原因和守恒差值也须吻合。独立统计。|
|science|`models.py` 跟踪源分子、导出 JSON、GLB 世界坐标、配位和比较组，`crystals.py` 核晶胞与物态，`secondary.py` 核六种立方晶体和石墨，`crystal_pairs.py` 按原始衍射记录复算氧化镁、立方碳化硅、正交晶体碘和黑磷，`material_values.py` 核物态和读数，`textbook_examples.py` 核题图、立体标记与例题，`reactions.py` 核反应条件和高亮，`books.py` 核五册页码与只读数据库，`explore.py` 核分步图中可解析方程式。|
|classroom|`board.py` 在实际核对框提交原式，`conditions.py` 独立注入四个条件反例并回放实际 52–57 号路线，`dynamics.py` 校验平衡、滴定、原电池、电解、粒子、轨迹及轨道采样，`crystal_touch.py` 复核晶体交互，`field_export.py` 验演练表和伪通过拦截，`depth.py`、`mesh.py`、`library.py` 核三维遮挡、球面网格和模型缩略图。晶体测量、双视口和标签另见下方复验顺序。|
|layouts|`layout.py`、`overlays.py` 在小视口、大屏及高 DPR 下查主要按钮命中区、裁切、图例和模型遮挡。|
|playback|`sweep.py` 打开清单全部入口。`panels.py` 按步骤说明在交付程序重放探究控件，对比真实界面的标题、数值、文本、上下标及图中文字。|
|sources|`review_sources.py` 对照讲评原题、顶栏、分步 JSON 与 SQLite。`step_pages.py` 实点标题栏与本步出处，核验同一原图的完整字节、PDF 页和复位。`step_html.py` 经本机服务真实导出，用 Firefox 断网直接打开各独立 HTML 的指定步骤，再查教学参考中的本步原图。范围含全部讲评、所有非主引页状态和每个专题能选出的首个同页样例。|
|release|`launchers.py` 检查 Windows 入口及 Linux 本机服务。`lesson_files.py` 和 `lesson_offline.py` 核验已发放的示范课、配套 PPTX、讲稿与预览，另按文件方式断网播放。`lesson_layout.py` 测多视口与缩放。|
|annotation|`lesson_touch.py` 与 `pen_repeat.py` 实际书写、收笔、切页和复位。`pen_guards.py`、`pen_actions.py` 测快点、拖出、系统取消、多指、键盘、Firefox 本地模式。`pen_noclick.py` 单列两条故障注入，仅在本次测试中拦截按钮的兼容 click，不改课件。|
|stability|`touch.py` 在自动选择、禁用 WebGL 和手动优先 WebGL 三种配置下各模拟 20 轮完整教学往返，保留指针轨迹、画面、复位、性能及内存样本。|
|export|`presentation.py` 经正式 MCP 接口生成本地测试材料、插入 PPTX 并离线静态渲染。`portable.py` 使用其产出的 `presentation/materials.json` 在 Firefox 断网打开本地 HTML 和嵌入容器。`step_references.py` 校验每个分步的实际引用及选步导出。`inline_export.py`、`inline_view.py` 和 `inline_gestures.py` 另验精简三维课堂模式。`app_pen.py` 和 `app_fast.py` 使用同批次 V02 与主课件，分别检查画笔常规操作与快速收笔。|
|media|`media.py` 查每项清单文件、完整解码 MP4，按 2 fps 采样亮度与变化，核步骤图和数据库。`--no-decode` 仅调试封装，不能充当全量解码。`--static-only` 单独输出 static-media.json，只计静态材料。|

### 单独核验测量和嵌入

按顺序运行。自动模式重放 WebGL 定位到的同一组可见触点，两个环境均只用页面接受的手势和按钮。投影坐标仅用于寻找触点。答案来自未投影的核坐标，晶格以 a 为单位的三轴统一乘 a，再以 1 Å = 100 pm 换算。对于碘，第三个点来自另一分子，该读数只是三点几何夹角。

```bash
batch=work/seewo-audit/readings01
python -B acceptance/crystal_measure.py --engine WebGL --out "$batch"
python -B acceptance/crystal_measure.py --engine Auto --out "$batch"
python -B acceptance/readouts.py --engine WebGL --out "$batch"
python -B acceptance/readouts.py --engine Auto --out "$batch"
python -B acceptance/solid_readings.py --engine WebGL --out "$batch"
python -B acceptance/solid_readings.py --engine Auto --out "$batch"
```

`inline_export.py` 在临时个人目录中实际导出 12 个 HTML。甲烷为 V02，非三维反应演示为 V08。测试文件通过相同的导出清单和摘要关联。离线打开 V02.html#model?theme=dark&labels=1 可复查精简视图。

```bash
batch=work/seewo-audit/inline01
python -B acceptance/inline_export.py --out "$batch"
python -B acceptance/inline_view.py --out "$batch"
python -B acceptance/inline_gestures.py --engine Auto --out "$batch"
python -B acceptance/inline_gestures.py --engine Canvas --out "$batch"
python -B acceptance/inline_gestures.py --engine WebGL --out "$batch"
```

## 判断与证据

`run.py` 返回 0 表示所选程序正常完成，1 表示存在失败用例或程序异常，2 表示运行时构建变化。`baseline` 一旦失败会停止后续检测。判定器、真实项目记录、Linux 性能目标及待实机项目分开列示。性能行由 `publish.py` 从实测日志二次计算，程序退出 0 不保证性能达标。P0 含科学或反应错误、授课失败，P1 含触摸未完成或关键文字不可读，P2 含非关键视觉和性能问题。另页八项均须在实际希沃设备上复核后才能判断课堂是否可交付。

本地证据根目录包括 `index.html`、`records.js`、`summary.json`、`raw.zip`、`images/` 和 `SHA256SUMS.txt`。按「检查组 + 资源 ID」定位原始记录，每行含预期、结果、步骤、严重级别和结论。数字和指纹覆盖全部程序记录，图像只收录关键画面和失败画面。查看 `raw.zip` 内同名 JSON 的 `input`、`probeSha256`、`versionAtStart`、`versionAtFinish` 和 `network` 复核输入、脚本和运行版本，独立 38 例见 `baseline.json`。同一资源常被多个检查覆盖，记录数量不等于课件数量。

Chromium 启用离线无痕环境，经回环地址拦截只读装入 `dist` 实际文件，不要求运行额外 HTTP 服务。自动选择时使用新建的空会话。Auto 暴露 SwiftShader，检查软件适配器是否切换至三维光线求交。Canvas 直接禁用 WebGL。WebGL 用 SwiftShader 并预置与教师选择“优先 WebGL 2”相同的浏览器偏好。另由 `browser_modes.py` 在默认启动和 `--disable-gpu` 两种配置下实测选择，由 `renderer.py` 检查首选项界面、刷新保留及不支持 WebGL 时的恢复。Firefox 使用真实 `file://` 和断网环境。浏览器事件、桌面画布与内存样本均限于本次进程。真实触摸延迟、最后一排可读性、系统级取消、Windows 放映及校内播放策略需现场证据。

## 公开参考依据

[references.json](references.json) 保留 NIST CCCBDB 和 PubChem 原始 SDF 的核间距摘要、来源摘要或实验内坐标。第一组 SDF 取自项目 `work/research` 缓存，计算构象不作为气相实测。[public-conformers.json](public-conformers.json) 另从 PubChem PUG 按 16 个公开 CID 一批取得属性及 3D SDF，保留下载地址、整批摘要、逐条分子式和各类原子间距摘要。先去立体标记，再从世界坐标重建立体化学，核对 InChIKey。SDF 文件头可含每次下载的生成时间，跨次比较请核对结构、核间距和标识符。联网更新 NIST、或独立重算摘要时可执行下列步骤。保留旧版，先看差异后再决定是否修订。最后两行需 Gemmi，使用随附原始 CIF 重算 `acceptance/crystals/basis.json` 和 `acceptance/crystals/pair-basis.json`。

```bash
python -B acceptance/nist.py work/seewo-audit/nist
python -B acceptance/public_data.py work/seewo-audit/nist work/research work/seewo-audit/references.json
python -B acceptance/pubchem.py --reference work/seewo-audit/references.json --cache work/seewo-audit/pubchem --output work/seewo-audit/public-conformers.json
python -B acceptance/phase_refs.py --cache work/seewo-audit/phases --output work/seewo-audit/new-phases.json
python -B acceptance/crystal_data.py
python -B acceptance/pair_basis.py
```

[phases.json](phases.json) 保存八种有机物的 NIST Chemistry WebBook 相变温度、原始出处和不确定度。常压冰与水采用 IAPWS-95 及 Ice Ih 方程。晶体原件见 [crystals](crystals)，COD 网址与格点展开方法见 `crystal_data.py`。部分 CIF 取自 [格拉纳达大学的 COD 镜像](https://qiserver.ugr.es/cod/)。石英 COD 9011493 的原点与第 152 号标准设置相差 c/6，逐条验证六个等价操作后，按 CIF 本身的坐标展开。离子采用各自盐晶体内局部结构，不作为游离或水合离子的实测。铜和氯化铯还人工核对了 NBS Circular 539 [第 1 卷 15–16 页](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular539v1.pdf#page=19) 和 [第 2 卷 44 页](https://nvlpubs.nist.gov/nistpubs/Legacy/circ/nbscircular539v2.pdf#page=48)。

现场演练完成后，保留原始报告和附件。复核者可在本地执行以下命令，`--stamp` 指向现场使用构建的版本文件。详细填法在教师操作单末尾。

```bash
python -B acceptance/field.py work/seewo-audit/field/report.json \
  --stamp work/build/scene-version.json --evidence work/seewo-audit/field \
  --output work/seewo-audit/field-audit.json
```

现场检查器返回 1 表示记录格式有误或已有失败项，2 表示缺少现场数据。即便返回 0，也只说明表单与附件线索完备，仍需人工查看实拍、录屏和实物。

## 阶段证据及后续独立检查

每次生成证据时，raw.zip 均收录当期 acceptance 目录中的复测脚本和参考数据，另有 script-sha256.json 可核对当前科学及授课验收脚本。安装流程与个人库独立工作流另行分发。assets.csv 将每个真实资源 ID 与教材页、来源、文件键、适用范围和页面检查结果对应。请以同一次冻结和同一批脚本复跑。独立 HTML 的测试容器 iframe-test.html 与本次导出的 V01.html、V03.html 放在同一目录，在 Firefox 中按按钮往返。比较可见画面像素自行判定暂停或复位，嵌入容器不需读取子页 DOM。

在含冰 Ih 和分步来源的新版本中，以下命令可单独运行。第一组核对冰规则、晶格参数、来源窗口与 GLB 单位，第二组核对查询、选步导出和点击页码后的实际教材图。构建须含齐原始页图、应用、JSON、SQLite、全部步骤图和 GLB。每次使用新目录，命令须按顺序执行。

```bash
python -B acceptance/ice_ih.py --out work/seewo-audit/solid01
python -B acceptance/lattice.py --out work/seewo-audit/solid01
python -B acceptance/units.py --out work/seewo-audit/solid01
python -B acceptance/step_references.py --out work/seewo-audit/links01
python -B acceptance/review_sources.py --out work/seewo-audit/links01
python -B acceptance/step_pages.py --out work/seewo-audit/links01
python -B acceptance/step_html.py --out work/seewo-audit/links01
```

历史主样本 19296d3457a6d700 没有冰 Ih。若保有旧版实测结果，可用当期归档脚本附加三组跨版本数据，不合并结论。追加的 --later-run 后依次传入 d12d2b08a6770eeb、83bd79e8404a1433、ba2263edbfad6069 三个原始结果目录。这一选项只允许在前述主样本使用 --interim 时生效。独立补验目录和复现方法见 supplement-ice-and-references.zip 的 README.md。证据包只附少量关键画面，未复制完整教材 PDF 和教师自备文件。


## 交付版的复核边界

完整交付检查还要有 `dist/chemview.exe`、01、10、11 三个 Windows 启动文件，以及 `dist/examples/` 中的 `polarity.html`、`powerpoint.zip`、`plan.docx` 和 `preview.pdf`。`freeze.py --full` 同时冻结 Linux 服务 `work/chemview` 和当前教学文件，核验过程使用隔离目录。实际的 Windows 运行、PPTX 放映器信任弹窗、原生三维手势以及教室最后一排辨读，留给教师现场记录。

全量复跑时不需要旧版。交付前选取的旧案例保留在 `regressions.json`，按组和原始资源 ID 追踪。如果本次归档含 `raw.zip/before/`，其中包括单独的校验清单、旧版错页及首次批注异常记录。旧程序中的 `source-click.json` 原始运行命令使用 `click.py`；为避免遮蔽 Python 的同名库，等价复跑命令为 `python -B acceptance/source_click.py --out work/seewo-audit/click01`。课程文件始终按指定快照读取。

复核现场数据与课程内容时，用 `assets.csv` 找到资源 ID 和媒体文件键，再查各组同 ID 的记录。讲评题旁的“参看”提供辅助背景，原题页由“原题”按钮指明。教材主引页负责提供专题背景，可能不属于任一选步。在这类课件中，记录中每一步的纸书和 PDF 页号优先于专题主引页。


## 复查本机服务、性能及版本差异

完整复跑应采用同一程序。`service_speed.py` 另用交付的 Linux 服务自启动，在真实的 127.0.0.1 地址操作默认乙醇和指定水，拒绝回环之外的页面请求。它保留真实网络栈和系统网络状态，与断网注入及现场断网的测量分开解释。若先前已冻结全套证据，后来只更新了 Linux 服务和 Windows 播放器，可在另一新目录加验。运行以下命令前，旧目录必须已有 `launchers.json` 和 `scope-boundary.json`，两次冻结都须覆盖全部媒体。若还改了课程文件或样课，按上文重新核验。

```bash
d=work/seewo-audit
unset CHEM_SRC CHEM_DIST
python -B acceptance/freeze.py release02 --full --reuse release01 > "$d/release02.env"
source "$d/release02.env"
python -B acceptance/launchers.py --out "$d/release02"
python -B acceptance/scope_boundary.py --out "$d/release02"
python -B acceptance/organic_entry.py --out "$d/release02"
python -B acceptance/service_speed.py --out "$d/release02"
source "$d/release01.env"
python -B acceptance/publish.py --run "$d/release01" --dest "$d/publish-release02" \
  --native-review "$d/release02" "$d/freeze/release02/freeze.json"
```

`scope_boundary.py` 使用测试目录、虚拟个人占位文件及 Linux inotify。按真实命令送入助手事件，逐条检查匹配词表、两个课程索引和个人目录访问情况。既验证应读取的正例，也验证明确拒绝、保留原书、不得联网、多段输入和无关请求。不会进入教师真实个人目录。`organic_entry.py` 通过实际 MCP 导出第 45、46、47 项，在临时本地宿主中分别验证步骤消息、点按恢复和画面内容。版本比较要求第 46 项与曾超时的目标 HTML 的 SHA-256 相同。课程另行改写后只能另立基准。

`cold_recheck.py` 连续重新启动三个 Chromium 进程，另开一次 Firefox。保留每次从启动到可见、操作后画面变化、拖动与播放时的帧间隔。建议在低负载时单独执行。超出建议值记在「模拟性能」，不抹掉初次记录。功能失败时脚本返回 1。查看 `summary.json` 的“模拟性能”及现场判决，不要只看退出状态。

如需核验本次复用的逐帧数据，请从证据包 `raw.zip` 解出 `before/r40/media.json` 和 `before/r40-control/scripts/media.py`。原始脚本及报告的指纹均在归档中。使用以下命令仅转用名称与字节完全一致并且有完整解码证据的文件。修改过的图片和视频重新解码，所有 SVG、分步来源和数据库逐项重读。此前报告不可得时，直接运行 `python -B acceptance/media.py --out work/seewo-audit/media-fresh`。

```bash
python -B acceptance/media.py --reuse-decoded work/seewo-audit/r40/media.json --out work/seewo-audit/media-compare
```

`--include-previous` 仅用于在原验收工作区附加旧版资料。原始证据已打包，后续复跑不必重新生成历史失败案例。附加的测试不改动教师授课目录，也不模拟 Windows 物理设备。
