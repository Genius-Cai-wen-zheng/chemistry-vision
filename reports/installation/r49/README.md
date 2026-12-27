# 已安装的 Kimi 入口和 R49 升级

[独立复验与命令](candidate/README.md) · [原始基线](archive/README.md) · [新旧清单](candidate/upgrade/summary.json) · [安装后的接口](candidate/upgrade/clients.json) · [原文逐段审读](candidate/upgrade/original_pages.json) · [触发与检索](../../scope/r49/README.md)

本轮检查从 `1.0.0-cc62538037` 到 `1.0.0-2288ce7ae9` 在同一隔离用户目录的安装和升级。独立验收员先安装旧版，用模拟教师身份建立个人稿、教案和批注，再安装新版。更改了检索、课程范围判断和页码控件，没有改动 438 个三维文件和教材。已发布的单文件课件不随主程序变化。

| 核查 | 结果 |
|---|---|
| 保留个人资料 | 升级前 28 份用户文件全部保留，已选的 8 份个人版本仍被选用。核对 11 个本地入口的目标和空题库说明。 |
| 三个 MCP 启动位置 | Code 本机配置、升级前和升级后两个 Work 本地插件目录均启动新版。每处返回 17 个工具、5 册。另读 B4-P57#1 原图，对照 18 页中的 37 处短片段。 |
| 是否纳入个人版本 | [实际读回](candidate/upgrade/retrieval.json)覆盖三处入口、六份个人演示、三种工具。默认纳入的 54 项和明确排除的 54 项分别符合预期。 |
| Windows 安装入口 | [Wine 10.0 测试](windows/wininst.json)在 Linux 上调用 Windows 程序。安装、Code 检查、Work 检查、Work 桥接、重复安装、解除连接共 6 个命令成功。 |
| 启动脚本防错 | [PowerShell Core](windows/powershell.json)分别对两种 Windows 架构输入正确与错误摘要。两次允许、两次阻止。未在原生 Windows PowerShell 上执行。 |
| 便携包 | [核对记录](windows/win-portable.json)含 17,229 个文件，其中 17,215 个发行资源均按摘要验证。独立插件包 9 个文件。清单、主程序和两个 ZIP 的 SHA-256 均保留。 |

**使用边界。** 本机配置与插件目录可直接运行 stdio MCP。Kimi Work 桌面端仍需要用户登记个人插件，未在此处检验宿主对话、联网推理或界面授权。Kimi Code 客户端的本地对话试验另记在[安装总表](../README.md)。Win32 兼容执行不能代替 Windows 实机、希沃系统策略和实际的 PowerPoint 放映检查。

核对下载的独立记录，可在本目录依次运行。数据保留的是当时测试文件的摘要，复跑请使用独立输出目录。

```bash
(cd archive && sha256sum -c SHA256SUMS)
(cd candidate && sha256sum -c SHA256SUMS)
```
