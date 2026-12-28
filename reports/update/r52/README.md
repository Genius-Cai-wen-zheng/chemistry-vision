# R52 · 高中化学资料库

本机发行标识 `1.0.0-28afb1b3a0`。以[根目录清单](../../../distribution.json)为准。[安装方法](../../../AGENTS.md) · [程序与插件摘要](../../../SHA256SUMS) · [改动清单](delta.json)

## 功能边界

化学视界只负责教材和素材、科学依据、检索与文件交接。Kimi Code 和 Kimi Work 决定何时调用，演示文稿制作、排版与风格交给 Kimi 自带的 Skill 和 PPT 插件。默认由 export_materials 输出真实文件与出处。已有对象插入和网页内嵌接口保留为兼容工具。教师无需复制备课任务或进入网页填表。

## 这次直接核对的内容

- 版本比较。R51 的 17,215 项分发资源中 11 项发生变化，涉及本地界面、说明和插件描述。另有 6 个平台的本机服务更新。[数据与媒体](../../coverage/summary.json)覆盖 5 册、15 章、65 课、778 页、4,874 个图表区域和 1,369 项素材。教材、模型、媒体、页面、数据库均沿用上次相同字节。见[打包记录](package.log)和[界面目录检查](coverage-qa-v2.log)。
- 检索。原程序把“选必二第57页”误排至必修一，还曾在“只看我传的文件”时提供本机摘录。现先处理资料范围和明确书目定位，覆盖纸书页、PDF 顺序页、章节与不同连字符的图号。参见[回归用例](../../../source/server/locator_test.go)和[定向测试](targeted.log)。
- 个人版本。在两个隔离进程同时提交同一系列不同稿的测试中，原程序回了两次成功。现在在更改选用记录前取得系统文件锁并重查状态。这次只有一项选用生效，第三个进程读回该版，原件与旧稿保持。两次均使用模拟资料。[原记录](race-01.json) · [修正后](guarded.json)
- 历史依据。独立复核的 [R51 科学记录](../science51/README.md)涵盖 4,113 项实际检查，另列 38 个检测器样例。可在历史提交 `3df2cc3e74` 查看对应版本。当次未完成的设备和浏览器组没有结论。没有为本次接口更新重做全量科学或性能测试。

## 最小复验

在源码目录准备好 Go 依赖和 dist 后，可在 server 下执行以下命令。

```sh
go test -run 'TestDirectReference|TestChemistryBoundaries|TestScope|TestConversationChoice' -count=1 .
```

在 Linux 上使用真实 Kimi Code 客户端及本机固定工具请求，按[脚本](../../../source/tools/kimi_smoke.py)设置 TEST_REPO、KIMI_TEST_CLI 和 PYTHONPATH。在 source 下运行 `python -B tools/kimi_smoke.py --installed --autodetect --materials`，或用 `--plugin --materials` 检查 Work 格式的插件。它只读取所需素材，不发起付费模型请求。测试中插件宿主为 Kimi Code，不能代替登录后的 Work 桌面。其他 MCP 客户端、原生 Windows、希沃教室和 Office 放映仍需实机确认。

本机插件实际取材见[运行记录](work-host.log)。初次检查将 PNG 文件头误写成带反斜线的文本，修正检查表达式后，使用同一安装清单复测，导出图片文件头和摘要一致。
