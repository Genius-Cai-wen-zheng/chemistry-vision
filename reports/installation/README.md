# 安装与 Kimi 连接核验

[当前安装方法](../../AGENTS.md) · [R52 接口检查](../update/r52/README.md)

[R51 安装与复现](r51/README.md) · [从私有仓库重新安装 R49](private-clone-r49/verified.json)

[R49 版升级、Windows 兼容检查和三处 MCP 入口](r49/README.md) · [教材检索与个人稿](../scope/r49/README.md)

## 从 GitHub 重新取得首版安装包

从 [70f828b](https://github.com/Genius-Cai-wen-zheng/chemistry-vision/commit/70f828b44ff8f98f55ef3d22a7c172c453b725c6) 的私有仓库默认分支浅克隆，核对远端、干净工作树、`git fsck --full`、`SHA256SUMS`、独立证据清单和分卷。该次检出 1,926 个受版本控制的文件，逐个还原核对 17,215 份安装资源。[版本及检查记录](clone-check.log)。后续增补证据请以发行清单和前端摘要辨别程序版本。

使用官方 Linux Kimi Code 2.11.0 客户端，双方各在空白的临时用户目录运行，工作目录包含中文与空格。模型端是本机回环服务发出的固定工具请求，未登录老师账号、上传教材或调用付费服务。客户端实际加载插件、Skill 和 MCP。此实验没有验证在线模型的自主选材、网页检索能力或 Kimi Work 图形界面。

| 路径 | 宿主与结果 |
| --- | --- |
| [Kimi Code 常规安装](remote-installed.log) | 从安装脚本接入 17 个工具。13 个输入中 8 次附加检索提示，5 次跳过。23 次工具调用涉及 13 种工具。还检查了关闭自动提示后保留手动检索。 |
| [Kimi Code 自动识别](default-kimi.log) | 未指定安装模式，未设置 `KIMI_CODE_HOME`。跟踪并确认脚本调用真实的 `kimi --version`。检查工具发现、检索、写入演示文稿和断开后的配置。 |
| [Work 个人插件](remote-plugin.log) | `--work-only` 只安装插件，宿主为 Kimi Code 的原生插件加载器，未给用户配置全局 Skill 与 MCP。12 个输入中 8 次附加提示，4 次跳过。22 次调用涉及 13 种工具。 |

两条路径都实际读取了 DOCX、教材第 4 册第 57 页图 2-17 和水分子坐标，核对出处，导出素材并写入新 PPTX。回读确认原稿字节不变，标题和颜色、讲稿未改变，课件含页间跳转和水、氨两个原生 GLB，对象文件与导出文件字节相同。这个小模板只用于检验接口。

[独立八阶段安装复验](../../source/acceptance/installer/results/741d29b7e8/README.md)还涵盖现有配置、修复、断开、引文、跨页来源、检索范围和个人库排除。

## 接口与个人库

| 项目 | 证据 |
| --- | --- |
| 两平台 MCP 对照 | [Linux](qa-linux.log) · [Windows 程序经 Wine](qa-win32.log)。分别识别 17 个工具、65 个课目，359 个正常用例及 52 个预期拒绝符合要求。核查图表 ID 共 4,874 个，选取五处实际裁切，并非每张图逐像素复核。 |
| 个人素材 | [公开来源核对和私有版本导出](qa-private.log) · [桌面编辑流程](qa-profile.log) · [独立校验](personal/summary.json)。后者分成 55 个标准、10 个单位、19 个邻近样例。 |
| 个人素材逐项原始记录 | [标准](personal/standard/audit.jsonl) · [单位](personal/units/audit.jsonl) · [邻近输入](personal/adjacent/audit.jsonl) |
| 课堂入口 | [备课弹窗和样课](qa-cue.log) · [下载与搜索](qa-download.log) · [分步与批注](../sessions/README.md) |
| Windows 便携包 | [按文件记录](portable.json) · [运行日志](qa-portable.log)。压缩包含 17,229 个文件。Wine 10 运行解压后的 Windows x64 程序执行 `verify`。另核对 9 个 Windows Work 插件文件。 |

[本轮命令和退出码](serverqa.tsv)保留 Linux 脚本当时的次序。日志中的本机构建路径统一替换为相对路径。命令见[开发与复验说明](../../source/README.md)。个人库在线样例只查公开结构标识，不会对外发送老师教案。

## Windows 校验边界

[PowerShell 复测](powershell.json)直接取 `install.cmd` 中使用的哈希比较命令。Linux PowerShell 7.4.22 分别在 x64、ARM64 两个 Windows 程序上检查正确匹配与故意错配，前两种匹配均返回 0，两次交叉错配均返回 1。Windows PowerShell 5.1 和教师电脑的应用策略仍需现场验证。

### Windows x64 程序在 Wine 中的回归

[逐项记录](wininst.json) · [运行日志](wininst.log) · [独立执行脚本](../../source/tools/win_install_qa.py)

使用上面 GitHub 重新取得的同一份仓库，先以 Python 对照发布清单，再在 Linux Wine 10.0 运行 `install.cmd --v2`，测试用户目录为空且路径带空格。预先写入一份虚拟用户配置以检验保留行为。回读实际安装的 Windows 程序和 17,215 份资源，逐项匹配 SHA-256。11 个中文入口的数量与目标路径已核对。实际运行两种 `doctor`、Work 桥接程序 `verify`、重复安装和断开命令。复装后保留教案、个人文件和题库目录中的测试文件，断开后原有配置仍在。

本次 Wine 里的 Windows PowerShell 是占位程序。传入输出及非零返回值指令时没有输出，返回值为 0。Wine 测试不能证明 Windows PowerShell 执行了安装器的哈希命令，因此另有前述的 PowerShell Core 测试。未启动 Windows PowerPoint 或真实 Kimi Work 桌面客户端。
