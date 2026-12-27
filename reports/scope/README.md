# Kimi 的课程范围与个人资料

这些用例使用合成教学提问。每条都经过客户端预匹配表达式、程序自己的课程判断和实际的 UserPromptSubmit 事件。工具只检查是否应给本次对话补充背景。它不能预测在线模型会怎样作答，也没有读取真实教师提示记录。

## 先记录失败

在原程序中，独立审阅找到了 7 种明确不使用本地资料却触发背景的说法，均用原程序复现，见 [7 条原始故障](before.json)。典型句子为“仅限附件，解释分子极性”和“只看网上资料，解释分子极性”。对应 [68 条独立复验问题](followup.json) 同时检查了“不要只看本库”仍应允许参考本库的情形。

## 修复后复验

[第一次复验](after-280.json) 的 280 条里包含上述 7 条，全部符合预期。独立审查继续用[20 条新问法](neighbors.json)检验，发现[第 1、9 条漏判](followup-2.json)。前者只要求排除个人资料，仍要查教材。后者要求用 HTML 做铜锌原电池演示。两条修复后并入固定样本，并增加了 40 条相邻问题。

[本版复验](after.json) 使用新版 Linux 程序，160 条应补充，180 条应跳过，实际事件与判断均符合预期。[独立验证](../../source/acceptance/installer/results/741d29b7e8/README.md) 又加入 7 条去重问题，并单独检查了 3 种工具排除个人资料时的文件访问。

预匹配允许进一步判断，本身并非授权读取。程序先识别明确禁查的表达，再决定是否读取本地词表。输入超长时也先检查尾部的资料范围。检测范围仍是当前事件内的文本。

从仓库 source 目录运行以下命令，需要先按[开发说明](../../source/README.md)还原资源并完成构建。

```bash
source env.sh
(cd server && go test -count=1 -run 'Scope|Hook|Decide|Intent' -v .)
python tools/scopeqa.py server/testdata/scope.json --out work/scopeqa.json
python tools/personalqa.py
```

## 给老师的建议

- 希望日常备课使用多种信息源，可以保持默认。课内事实核对到原页。扩展内容另列公开来源。
- 要求“只看原书，不读个人资料”时，Skill 提示 Kimi 在三种查询上都加 `"excludePersonal":true`。只读教材的任务以原文和原图为依据，查询不会附上个人版本。
- 禁止主动附加提示的整个会话，先在已安装版运行 05，重开 Kimi Code。仅停提示时 Skill 与 MCP 仍可用。若完全不允许当前客户端访问本库，还需在对应客户端暂停相关 Skill、MCP 与 Work 插件。Work 的插件由 Work 自己管理。
