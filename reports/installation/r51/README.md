# R51 安装检查

[安装入口](../../../README.md) · [发行清单](../../../distribution.json) · [源码重建说明](../../build/r51/README.md) · [安装脚本](../../../AGENTS.md)

本版发行清单 SHA-256 为 `86a52e5994cac2167b516567326029b89a8d2a767c640ba604a87e13da202b49`。主应用构建 `040ff1d015bc538d`。较之前的 R49，17,215 个资源中有 8 项变化。课程页、检索库、三维资产和六个主程序保持相同。变化包括三维测量、离线播放器、示例课件和两份 Kimi Skill 参考文档，详见[逐文件差异](../../update/r51/delta.json)。

## 兼容环境与原机的区别

| 项目 | 实际执行 | 证据 |
|---|---|---|
| Windows 安装与断开 | 在 Linux x86-64 的 Wine 10.0 运行 CMD。首次安装、Code 诊断、Work 专用诊断、Work 桥接核验、再次安装、断开共六步，退出码均为 0。核对 11 个入口、全量文件及原设置保留 | [安装记录](wininst.json) |
| PowerShell 文件校验 | 在 Linux PowerShell Core 执行启动脚本校验表达式。amd64 和 arm64 各输入一次正确和错误摘要。两次正常放行，两次拒绝 | [四个样例](powershell.json) |
| 便携包 | 核对 Windows x64 压缩包的 17,229 个文件，其中 17,215 个发行资源。另验独立 Kimi Work 个人插件包 9 个文件。运行本机资料核查，读取 5 册、778 页、65 课、195 条引文、4,874 个图表索引、1,369 个演示入口 | [版本与文件摘要](win-portable.json) |

本次未运行 Windows 原生 PowerShell、希沃硬件或 Kimi Work 桌面端。老师使用 Kimi Work 时，需要在「插件 → 个人」登记本机插件。无需向这个资料库提供 API Key。Kimi 客户端的账号、模型权限与联网功能按老师自己的配置执行。请在教室填[现场检查表](../../Seewo-field-sheet.pdf)。

## 复跑

在隔离的 Linux 测试账户按[开发说明](../../../source/README.md)准备源代码。只执行自己信任的发行文件，给 Wine 使用单独的配置目录。上面三类检查分别由 `tools/win_install_qa.py`、同一脚本的 PowerShell 入口和 `tools/portableqa.py` 执行。输出中的 `nativeWindows` 与 `windowsPowerShellValidated` 保留为 false。便携包和教材只供有读取权限的本地用户使用。

已初始化并验证隔离 Wine 前缀、已安装 PowerShell Core、源代码和 ZIP 均对应同一份清单时，在 `source` 目录执行以下命令。便携测试会向临时目录解压，请预留空间。

```bash
source env.sh
python -B tools/win_install_qa.py --repo .. --wine --out work/windows-replay/wine.json
python -B tools/win_install_qa.py --repo .. --pwsh "$(command -v pwsh)" --out work/windows-replay/ps.json
python -B tools/portableqa.py --repo .. --wine
```
