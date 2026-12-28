# 本次更新与复验

[R51 版本变动与运行证据](r51/README.md) · [R51 独立科学检验](science51/README.md) · [R50 独立科学检验](science50/README.md) · [R51 三维选择与测量](../models/distance/README.md)

**[当前版本 R52 的接口、取材与修复记录](r52/README.md)**

R51 历史安装标识为 `1.0.0-86a52e5994`。 网页构建 `040ff1d015bc538d`，场景 `75ca6398b267311f`。安装前可用根目录的校验表核对分卷与程序。现场演练仍待 Windows 希沃设备。

## R49 历史记录

**R49 安装标识为 `1.0.0-2288ce7ae9`。** 网页构建 `5771071e03461383`，场景 `75ca6398b267311f`。请用根目录 `distribution.json` 的 SHA-256 判断复验范围。独立科学记录、课堂操作记录、安装记录和真机记录分开保存。

[R49 复验证据](suite49/README.md) · [R48 的 11,224 项独立复验](suite48/README.md) · [科学检查与独立基准](science48/README.md) · [五种气相构型实测](science48/NUMBERS.md) · [三维课件与触控](r48/README.md) · [安装升级](../installation/r48/README.md) · [真机待测项](../independent/SEEWOCHECK.md)

### 单独复核 R49

- 发行清单 SHA-256 为 `2288ce7ae999cb87deac0352deb068465ffc45d102c15564c418fe4660b08344`。在发行根目录运行 `sha256sum -c SHA256SUMS` 核对安装入口、主程序和分卷。[逐项对照](../scope/r49/delta.json)显示 17,215 个安装资源中只有 `app.css`、`app.js`、`data/scope.json` 更改。另有六个平台的主程序及 49 卷中的两卷更新。
- [隔离构建](../build/r49/README.md)、[升级核验](../installation/r49/README.md)、[课程范围和排序](../scope/r49/README.md)、[原书页码](reader/README.md)、[GUI 与个人稿](../sessions/app-r49/README.md)、[流畅度](../performance/r49/README.md)使用 R49。浏览器初次打开个人稿曾超过 5 秒，原限时复验通过，保留两次日志。
- 未更改原书、结构数据、GLB、教学动画、离线共用播放器或示例课件。R48 主程序的[独立科学复算](science48/README.md)、[单视图拖动](../models/rotation/r48/REPORT.md)和[样课触控](r48/README.md)注明了各自的构建。随堂包、单文件库和[转动核对页](../models/rotation/index.html)保留实际验收时的版本，不把先前的截图当作另一构建的实测。
- 复现 R48 应单独检出[对应提交](https://github.com/Genius-Cai-wen-zheng/chemistry-vision/commit/6a0a26e72dcbfbef7157720be2cda01ae22dcdc2)，清单 SHA-256 为 `cc62538037120c8681e8c8e237794395d85ba5dc77d09264c1f54ca90417f189`，网页构建 `228b2e9e54286732`。

### 原检查的版本归属

独立验收员对[原 69 组检查](suite49/groups.csv)逐项分类。其中 945 项在 R49 上重新执行并通过，6,292 项的输入原件相同，沿用原证据。其余 3,987 项未按原程序完整复跑，只保留 R48 结论。新增的 106 条提示、页码操作、2,877 步读源和 434 对分步图导出等另列，请勿叠加为新的通过率。首轮 4K 软件模拟截屏超时、复测和「适应页面」判据的纠正均见[独立报告](suite49/README.md)。教师现场项目仍待实机验证。

## 变更对应哪些证据

R45 至 R49 是同一产品的五次验收编号。每次保留当时的失败和对应证据。修订后的结论以重新运行的结果为准。第一次复测时的课件和最新随堂包有差异。

| 发行清单前缀 | 操作和结果 | 记录 |
| --- | --- | --- |
| `741d29b7e8` | 前一版检查了 1,369 项入口、3,535 个可定位状态和 290 次错误步号等输入。在氯化银沉淀、铜锌原电池和熔融氯化钠电解三份导出中，出现了只能看到页码的原页按钮。 | [旧版入口检查](before.json) · [当时的独立报告](../independent/REPORT.md) |
| `df934a09d1`，R45 | 已补必修一第 58 页和选择性必修 1 第 25 页的三个关联。含电解原页的七项抽查曾有一处遗漏，修正后同组通过，再运行全量检查。 | [抽查失败](sample-open-before.json) · [同组复测](sample-open-fixed.json) · [全量数据](pages-strict.json) · [独立复验](r45/README.md) · [差异](delta-r45.json) |
| `358f62f460`，R46 | 补上模型说明中提到的三处原页。切换电解与原电池时切换相应讲解。在已导出的单文件里跨主题浏览，其他主题的侧栏仍有三处未提示只有定位。 | [独立对照](r46/README.md) · [差异](delta-r46.json) |
| `722457fccd`，R47 | 上述定位提示已补。新增按幻灯片顺序查看原始三维网格、保存核对记录和个人旧稿另存复查。独立复查发现 4K 界面的两个 P2 布局问题。 | [三维检查](r47/NATIVE.md) · [独立结论](r47/README.md) · [差异](delta-r47.json) |
| `cc62538037`，R48 | 重新安排核对窗口的按钮和模型区，更新使用指南和 Skill 的素材说明。在模拟视口复测原有 4K 问题。 | [布局前后对照](r48/LAYOUT.md) · [按页取回文件](r48/NATIVE.md) · [独立结论](r48/README.md) · [差异](delta.json) |
| `2288ce7ae9`，R49 | 修复 Chromium 和 Firefox 的三位 PDF 页号裁切、补充跨科目提问判定、改进完整标题和正文片段的定位。 | [复验](../scope/r49/README.md) · [阅读器](reader/README.md) |

### 怎么找到教材依据

`B1`、`B2` 表示必修一、二，`B3` 到 `B5` 依次表示三本选择性必修。P 后为印刷页码。相同原页可同时支持不同演示。主引用和原有附加引用均保留。

| 操作 | 原有主引用 | 本轮增加的原页 | 授课时需区分 |
| --- | --- | --- | --- |
| `demos/ions` | B1-P61 | B1-P58、B3-P120 | 混合溶液讨论、离子方程式、溶度积适用范围 |
| `demos/cell` | B3-P14 | B3-P25 | 原电池切换到熔融电解后的装置与反应 |
| `demos/cell/electrolysis` | B3-P24 | B3-P25 | 电解条件与电极产物 |
| `demos/balance` | B3-P84 | B3-P85 | 合成氨的反应速率和催化剂 |
| `table` | B4-P16 | B2-P14 | 元素排布与周期表原页 |

五册资料的 35 张 SQLite 表均按结构和行内容比较。其中 `visual_sources` 从 2,827 条变为 2,833 条，`metadata` 内的课程索引摘要同步变化。其他 33 张表内容一致。17,215 个交付文件中有 11 个变化，分布在 49 个分卷中的 5 卷。438 个 GLB、663 段 MP4、6 个本机发行程序的字节保持一致。详见[逐文件报告](delta.json)。新增引用不改变纸书与 PDF 的页码差。

### 逐页跳转复查

[Chromium 测试记录](all-pages-r47.json)与[Firefox 断网本地文件](all-pages-r48.json)来自相邻两次构建。[对照表](entry-matched.json)逐件核对两轮 MCP 导出 HTML 与页面清单。1,369 份文件的两组内容摘要相同。每轮运行 3,535 个定位状态、290 个错误输入、4,611 次教材原页打开，涉及 604 张不同的页面图像，未发现缺失。重复引用不重复计为不同页。778 页原书中有些扉页、附录或参考页没有课件直达入口，仍可在阅读器浏览。

[在用程序的八组操作](../sessions/app-r48/README.md)还覆盖批注暂停、双模型测量、个人版本、Kimi 使用说明和素材导出。[检验真实三维与录像](../models/rotation/README.md)另附逐帧记录、错误注入，以及独立验收员对定位时短暂错帧的初复验。

### 试讲时的操作和偶发等待

导出网页会带上选定演示使用的原图。跨到其他主题时，有些入口只能定位页码，原图请回完整版查看。旧课件请保留备份，重新导出后才能使用新版功能。

- 本轮在 [Firefox](author/guide-firefox.json) 和 [Chromium](author/guide-chromium.json) 的模拟触控中各执行 120 项检查，覆盖原页、提示、切换和返回。详见[导出页操作脚本](../../source/tools/guideqa.py)。
- R47 的溴乙烷试讲在 Firefox 曾出现[超时](r47-first/status.json)。留有[原始画面](r47-first/firefox-fail-0.png)、[再次运行](r47-first/retest.json)和[同版触点记录](r47-first/taps.json)。R48 的[触点记录](author/taps.json)和[独立复验](r48/ETHYL.md)另列。没有依据把超时归因于某一种设备。
- R48 互动样课在 Firefox 1366 × 768 第 6 页打开并排测量时，[初次等待超过 7.5 秒](sample-first/firefox-1366.json)，保留[当时画面](sample-first/firefox-1366-error.png)。同一文件、同一等待上限增加被动事件记录后，[再次走完 12 页](sample-recheck/firefox-1366.json)。另有独立验收中 1920 × 1080 的一次取材菜单等待超时，后续复跑通过。原因尚未确定，详见[操作记录](r48/README.md)。请在目标环境关注这几处操作。

## 复跑与适用范围

在[源码目录](../../source/README.md)还原同版资料与测试环境。以下历史命令中的 `reference_delta.py` 用于比较 R48 与早期版本。R49 请从[版本对照与复跑](../scope/r49/README.md)进入。旧版可通过[历史提交](https://github.com/Genius-Cai-wen-zheng/chemistry-vision/commit/252cdad296d014a12b4ced4f7e4d72d19544bd1a)在独立目录检出。发行目录、源码目录和临时输出分开存放。文件比对示例中的旧版路径请换成实际路径。

```bash
source env.sh
python tools/reference_delta.py --before /path/to/previous/chemistry-vision --after .. --out work/reference-delta.json
python tools/guideqa.py
ENTRY_LOG=firefox-release python tools/entryqa.py --open-pages --all --firefox-file --release ..
ENTRY_LOG=chromium-release python tools/entryqa.py --open-pages --all --release ..
```

现场尚缺希沃型号、Windows 版本及缩放、实际放映端、断网冷启动、物理触控反馈、最后一排可读性和长期运行数据。完整的 [A4 双面记录单](../Seewo-field-sheet.pdf)供教师现场使用。
