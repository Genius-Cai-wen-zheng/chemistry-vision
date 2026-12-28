# 化学视界 R49 升级至 R51

老师升级后要留意两处。Kimi Work 的旧桥接程序能访问新版资料，原登记目录里的 Skill 仍可能停留在旧版。绑定内置演示的个人稿也可能显示「底稿有更新」。在本轮隔离样本中，原稿和复核记录仍在，使用新播放器继续备课需要另存并复核。

## 从哪个目录读新版说明

在 Linux x86-64 的临时用户目录中装入 R49，准备样例资料后在同一目录用 R51 的 `install.sh` 升级。两次均采用默认参数。下表路径从用户主目录起算。

| 入口 | 这次实际读到的内容 |
| --- | --- |
| `.kimi-code/skills/high-school-chemistry/` | 七个文件与 R51 一致。 |
| `ChemistryVision/Kimi-Work/1.0.0-86a52e5994/` | 新插件源携带 R51 的七个 Skill 文件和本机桥接程序。 |
| `ChemistryVision/Kimi-Work/1.0.0-2288ce7ae9/` | 旧目录的七个 Skill 文件保留 R49 内容。用它的桥接命令启动服务，返回的应用目录已指向 R51。 |
| `ChemistryVision/使用指南.txt` | 原指南和模拟教师加写的批注保留。新版在 `ChemistryVision/app/1.0.0-86a52e5994/guides/使用指南.md`。 |

在 Work 端，请从新构建目录更新个人插件，检查 `references/html.md` 中的「演示空间角和投影」和 `references/visuals.md` 中的「把视角变化用在课堂上」。这两篇是本轮有变化的文件。只看 `library_overview` 返回的目录，无法判断已登记的 Skill 是否更新。两版资源差异和各副本摘要见[安装状态](evidence/state.json)。

从 Code 配置、新旧 Work 插件清单分别启动本地 stdio MCP。三个入口都返回五册教材和 17 个工具。查「分子极性」并限第四册，能找到 B4-P57。`B4-P57#1` 返回图 2-2-17，左侧为四氯化碳，右侧为水，可直接对照液流。水的预览呈角形，双模型预览左边是水，右边是氨。按接口给出的水分子三维坐标独立复算 H—O—H 约为 104.4798°。详见[三条本地入口](evidence/clients.json)。

## 个人稿怎样保留

两版各有 17,215 个资源，逐项独立安装并校验，未合并两个安装目录中的相同文件。八个文件发生变化，其中包括共享播放器 `data/stage.html`。五份 PDF、JSON 教材索引、SQLite 和 438 份 GLB 的摘要均未变。升级后 11 个入口指向新应用，空题库仅恢复说明。原有教案 2 个文件、个人资料 28 个文件和备课素材 15 个文件均保留，包括在 R49 通过旧 Work 命令导出的 14 个课堂附件。

旧版选用的 9 份合成稿在升级后都能读取，预览与原件逐字节相同。仅引用教材的讲解稿和以 B3-P14 为底稿的页码对照仍为「已选用」。其余 7 份绑定演示，状态变为「底稿有更新」。同一批文件交给旧版程序读取，仍显示 9 份均已选用。新版对这 7 份的正式导出、直接重新选用、仅修改外观三种请求逐一拒绝，未生成额外导出文件。

这种变化与播放器更新有关。程序在 `source/server/personal_integrity.go` 的 `materialCheck.fingerprint` 中校验演示使用的播放器摘要。即使模型数据和讲解文字未动，已选用的个人稿也可能需要复核。进入「个人资料 → 所有版本」，选择旧稿并点「核对并另存新版」。[过期稿的实测界面](evidence/before-review.png)展示了按钮、原图和依据。

通过新版 Work 插件清单的本机命令另存水分子稿。第一次没有查看上版、底稿和教材依据，保存请求被拒绝。依次重读上版、B4-P57、B4-P44 和带几何数据的水分子后，成功生成草稿。再用同一批查阅记录保存也被拒绝。对比[原稿](evidence/original-water.jpg)与[新稿](evidence/edited-water.jpg)，模型从左移到右，字号设为 115%，讲解增加了关于正视与侧视的问题。教师的原文和预览都保留在上版。

其余六份在本地应用中逐份点「核对并另存新版」，沿用原有正文和依据。七份新稿在草稿状态下都不能正式导出，也不会进入默认检索。测试在本地应用共打开 42 次复核画面，依次检查图片已解码，再为这批模拟稿件完成选用。选用后[水分子稿的第一版和第二版](evidence/after-review.png)仍可分别查看。七份旧演示稿仍无法直接导出。详见[各版对应关系和复核步骤](evidence/restore.json)。

### 「内容有改动」指什么

以课目 122《电解质的电离　离子反应》中的合成稿「甲班的氯化银沉淀记录」为例。在「个人资料 → 所有版本」里打开已复核的第二版，点「版本」。[版本页](evidence/version-view.png)的标题旁同时显示「已选用」和「内容有改动」，底部显示「已纳入默认检索，可供 Kimi 引用。」点[两版对照](evidence/both-in-view.png)，左边第一版提示「底稿有更新」，右边第二版标为「已选用」。点「回到当前版」，再点[依据](evidence/reference-view.png)，可以对照第一册的第 61 页和第 58 页。按安装说明重新操作，屏幕文字和截图见[页面复查](evidence/tabs.json)。

两版的 `input.content`、`input.evidence` 和预览摘要相同。排版色值仅有十六进制字母大小写的区别。第二版记录了新的改动说明和复核意见。程序比较的 `scientificHash` 包括底稿摘要，播放器更新也会使它变化。因此，这条提示本身不足以判断讲稿是否改写。本例选用、检索和导出都通过。需要确定具体变化时，可逐项看讲稿、依据和预览。

| 合成版本 | 记录原件 | 选用记录 |
| --- | --- | --- |
| 第一版，升级前选用 | [原稿](evidence/original-ions.json) | [原复核记录](evidence/original-review.json) |
| 第二版，升级后重新核对 | [另存稿](evidence/rechecked-ions.json) | [新复核记录](evidence/rechecked-review.json) |

六份只重新核对底稿的讲稿均返回 `contentChanged=true`，正文、依据和预览与上版一致。水分子稿也返回相同标记，但它的讲解和版面确实变了。[数据对照](evidence/retrieval.json)中的 `statusLabel` 保存界面用语、课目、时间和选用记录摘要，附[点击版本时的第一张原屏](evidence/comparison.png)。`changeFlags` 列出七组逐项比较。

### 检索和成品核对

- 从三个本地入口分别调用 `search_chemistry`、`prepare_lesson` 和 `get_lesson`。七份演示稿共 63 组默认检索，都包含目标新稿并跳过过期稿。逐组使用 `excludePersonal=true` 再查，63 组的个人结果均为空。每路都能查到 16 个历史版本，其中 9 份已选用。
- 导出氯化银、周期表和水分子新稿。三份均有 HTML、JSON、PNG 和 SVG。网页中的公开版本对象与单独的 JSON 一致，公开正文和外观与已选用稿一致。20 个成品文件均未检出抽查的改动说明、核查记录和教师意见原串或 Unicode 转义形式。这是对指定字段和文本的检查。
- [原页核对](evidence/original_pages.json)使用 18 页教材的 37 处短片段。逐条对照已安装 PDF 文字层、SQLite、JSON 索引及 MCP 正文，均可定位。题目来源与文字规范化规则见[取样说明](suite/README.md)。

## 已有课件怎么更新

新版样课包里 12 页的 PPTX 和原有 PPTX 逐字节相同。按页序核对三维对象引用，第 1、4、5、6、11 页共引用 7 个原生三维对象，每个对象的 GLB 都与安装目录内对应的模型相同。压缩包里变动的是 V01 至 V05、V09、V10 七份配套网页。它们嵌入的数据相同，播放器已更新。请整包解压并保持网页与演示文稿的相对位置。以前自行导出的课堂附件如需新控件，可另行导出，保留原件。

按 Code 中已安装的 `references/visuals.md` 给出的「键角与分子构型」请求实际导出，得到 21 个文件，包含课目 422《共价键与分子的空间结构》、教材图 B4-P57#1、水与氨的对照、甲烷和「孤电子对与分子形状」。另从三个本地入口分别导出模型，核对每组模型的 GLB、JSON 和网页。单独导出的水、双模型中拆出的水、旧课件原件和新稿中的配套水模型，其 PNG、GLB 和 JSON 的摘要分别相同。

分别从本地几何数据与 GLB 中取编号为 2、1、3 的原子，计算以第 1 号原子为顶点的夹角。表中保留五位小数以便对比计算结果。坐标来源标为 NIST CCCBDB，本次未联网复核该来源。原始数值、文件摘要和幻灯片中的对应关系见[附件核验记录](evidence/attachments.json)。

| 模型 | 接口坐标 | GLB 球心 |
| --- | --- | --- |
| 水 | 104.47984° | 104.47984° |
| 氨 | 106.67315° | 106.67315° |
| 甲烷 | 109.47122° | 109.47122° |

### 在断网浏览器里测量

Firefox 直接打开四份导出的本地网页。按模型坐标落点，依次点第 2 号氢、第 1 号氧和第 3 号氢，四次都先读到 95.8 pm，随后测得 104.5°。R49 的单模型页仍可测量，缺少新增视角按钮。R51 的单模型页、水与氨对照页、教师新稿都能切换视角。双模型页先从精简视图进入完整实验室，再测左侧的水。

[正视](evidence/firefox-front.png)时能看到两个氢原子分开，[侧视](evidence/firefox-side.png)时投影重合，空间角读数始终为 104.5°。两次都使用正交投影。「转回」恢复到透视投影，测量区回到切换前的画面。[Firefox 原始记录](evidence/firefox_pages.json)含每次操作后的投影类型、读数、画面摘要和平均像素变化量。

[Chromium 的正视](evidence/front.png)和[侧视](evidence/side.png)也呈现相同的投影变化。两款浏览器在这台 Linux 主机上都使用 Canvas，离线运行时未观察到页面脚本报错或外部请求。三份新版网页在「转回」后，测量区与切换前的画面逐像素相同。两个浏览器的载入方式不同，详情见下文和[Chromium 原始记录](evidence/offline.json)。

## 能否只用 Work，或暂时关掉自动提示

用已安装的 Code 配置和两份 Work 插件清单各运行 5 次 `UserPromptSubmit`。高锰酸钾相关的两题都提示了 B1-P70。限定只读原书的一题还提示 `excludePersonal=true`。两道只读附件的请求和一道面向儿童的科普请求均无提示。默认 `doctor` 与 `doctor --work-only` 都正常退出。后者仍明确要求在桌面端确认是否已安装个人插件。见[实际命令的输出摘要](evidence/entries.json)。

依次调用已安装的 05、06、07、07、06、07 入口。05 关闭本库的自动提示后，Code 保留了 MCP 和 Skill，仍能查到重新选用的氯化银稿。连续两次 07 断开 Code 后，两份 Work 桥接命令仍能查询。06 可接回 Code。最后再次断开，用 `install.sh --work-only` 重装同一版本。安装程序沿用 R51 目录，并保留 R49 目录。Code 保持断开，04 入口改为只检查 Work。详见[断开和重接记录](evidence/disconnect.json)。

断开前后，个人资料 49 个文件、教案 2 个、题库 1 个和备课素材 110 个的摘要分别相同。再次核对两个构建各 17,215 项资源，均与对应发行清单一致。原有的 `config.toml` 和教师自有 Skill 字节不变。原 `mcp.json` 的服务、参数、大整数 9007199254740993 和小数 1.05 均保留。键的顺序和缩进有变化，不能按字节判断这份 JSON 的设置是否还原。

## 复测记录与边界

第一次启动本地复核页时，验收脚本给 Chromium 设置的域名阻断规则同时拦住了 `127.0.0.1`。这一轮已完成安装、三路 MCP 查询、原页核对和水分子改稿。修正[测试浏览器的回环例外](evidence/01-browser-loopback.diff)后，从同一份草稿继续核验。随后五份新稿已选用，切换到强酸强碱滴定旧稿时，验收脚本在默认等待的 5 秒内仍读到前一页的「已选用」。[超时后立即保存的画面](evidence/02-late-render.png)已显示目标标题和「底稿有更新」。改为[先核对目标标题，再核对状态](evidence/02-wait-for-title.diff)，沿用现有隔离工作区。未改选用判据、程序或发行文件。

第三次失败来自本机 Chromium 的文件访问策略。直接打开导出文件时返回 `ERR_BLOCKED_BY_ADMINISTRATOR`，见[失败原屏](evidence/03-blocked-file.png)。保留系统设置，改用[断网文档载入流程](evidence/03-offline-document.diff)，由 Playwright 把导出文件按 UTF-8 完整读入空白页。Firefox 在独立的断网环境中用 `file://` 打开原件，执行记录见 [firefox.log](firefox.log)。两个浏览器使用同一组文件，以每页摘要核对。这台机器上 Chromium 的直接打开路径仍受限。

最后，按更新后的安装说明重新操作版本比较流程。点「回到当前版」时，脚本最初要求页面里用于并排显示的两个元素消失。实际使用浏览器原生对话框，关闭后元素仍在文档中。[超时原屏](evidence/04-closed-dialog.png)已回到第二版。改为[核对对话框和内容已隐藏](evidence/04-check-closed-dialog.diff)，再点「依据」逐项比对两张来源卡片的页码、标题、定位和核对结论。见[复跑记录](tabs.log)。

实测的是 Linux 的本机安装、插件源目录、MCP 标准输入输出和本机应用。没有进入已登录的 Kimi Code 或 Kimi Work 客户端，也没有调用付费模型。Work 个人插件登记、真实会话是否使用相应技能、PowerPoint 现场放映、Windows、macOS 及教室触控硬件另需实测。

### 安装说明也做了复查

安装时根目录 `README.md` 的摘要以 `2d797fce` 开头。复查的是补充样课和个人稿操作说明的 `4a5c95dc` 版。两次的 `distribution.json` 和 `AGENTS.md` 摘要一致。根据复查稿核对了安装参数、三组只读查询、样课更新和「版本」操作步骤。两份指南和七个 Skill 文件均与安装清单吻合。完整摘要和取样见[入口文档对照](evidence/entry-docs.json)。这一步不覆盖首次使用页或其他外部链接的交互。

## 复跑

验收脚本使用两个完整发行目录。两个 `distribution.json` 的 SHA-256 见 [汇总](evidence/summary.json)。脚本按该摘要指定版本，两版内部版本号均为 1.0.0。运行前需确认两个私有发行包的来源，并拥有相应使用权限。

仅核对留存证据时，在本目录运行下列两条命令。校验程序使用 Python 3.11 及以上版本的标准库。

```sh
sha256sum -c SHA256SUMS
python3 -B checks/run_upgrade.py check evidence
```

完整重测需要 Linux x86-64、Python 3.11 或更高版本、Pillow、PyMuPDF、lxml、Playwright、Chromium 和 Playwright 的 Firefox。保持 Python 断言开启。可在 PATH 中提供 chromium 或使用 Playwright 已安装的 Chromium。本次使用 Python 3.12.14、Pillow 13.0.0、PyMuPDF 1.26.6、lxml 6.1.1、Playwright 1.62.0、SQLite 3.53.1、Chromium 156.0.8078.79 和 Firefox 153.0。

把 `OLD_RELEASE` 和 `NEW_RELEASE` 分别设为两个发行目录，`SCRATCH` 设为允许执行本机程序的短路径临时目录，另预留至少 4 GiB。输出目录 `RESULT` 请使用两个发行目录之外的新路径。下列命令会在临时目录新建合成教师账户的文件夹。结束时清除临时安装和浏览器资料，保留输出目录中的记录。登记的命令使用本地标准输入输出，无需接入真实 Kimi 账户。

```sh
nice -n 12 python3 -B checks/run_upgrade.py run \
  --old "$OLD_RELEASE" --repo "$NEW_RELEASE" \
  --scratch "$SCRATCH" --out "$RESULT"
python3 -B checks/run_upgrade.py check "$RESULT"
```

要单独核对根目录说明，可把 `NEW_TREE` 指向包含 `source/pack` 和 `kimi-work` 的完整 R51 仓库。下列命令使用留存数据，不调用安装器。

```sh
python3 -B checks/entry_docs.py --repo "$NEW_TREE" --evidence evidence
```

[题目和判据](suite/README.md)列出抽样来源。安装脚本与查验流程沿用 R49 的本地验收程序，复核界面流程参考 R48。本次各阶段记录的临时教师目录最大占用约 3.20 GiB。临时用户目录名包含中文、空格和英文单引号。实测用 `advance` 分阶段执行，便于停在首次失败处复查现场。主流程见[执行记录](trace.log)。Firefox 和页面复查使用独立浏览器进程，与主流程有部分时间重叠。复跑命令按顺序执行全部阶段。合成版本编号、文件摘要、临时占用、截图与浏览器版本会随重跑变化。
