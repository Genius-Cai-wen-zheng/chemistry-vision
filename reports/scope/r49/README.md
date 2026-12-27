# 课堂提问、教材标题和原页

使用清单前缀 `2288ce7ae9`。旧版为 `cc62538037`。比较的是本机 MCP 的实际返回、是否建议查课本和读取过哪些文件。没有发送题目给在线模型。老师的风格与教案指令仍由 Kimi 执行。

## 老师的提问

[逐题复验及升级结果](../../installation/r49/candidate/README.md) · [旧版](../../installation/r49/archive/README.md) · [两版对照](../../installation/r49/candidate/compare.json)

- 347 个既有去重样例两版均符合触发条件。独立验收的 61 个附加样例从 48 个符合增加到 61 个。两者合计 408。另有 [45 个跨主题开发回归测试](after-crossover.json)，[修复前的记录](before-crossover.json)保留失败的提问。这些不同集合分别汇报。
- 31 个备课原问中，按所有可直接支持的原页计，旧版自动提示有 15 个在前三，手工用原问查 MCP 有 25 个在前三。新版两个入口都是第 1 位命中 26 个，第 2 位再命中 5 个。它们是针对现有故障的回归题，不能估计老师将来所有问法的正确率。
- **首位命中还有一个更严格的口径。** D07 问「高中化学教材中，晶体 X 射线衍射可以测定键长和键角吗？」实际候选依次为 B4-P126、B4-P44、B4-P92。只认最初指定的第 44 页时，31 题中有 25 题第一位命中。第 44 页表格上方谈键长，第 2 节小标题下另讲键角。第 126 页首段明确从原子坐标得到两种结构参数。[独立安装核对使用的补充判据](../../installation/r49/candidate/suite/cross-volume-key.json)也接受第 126 页，因此计为 26。两种口径都保留。两套程序并未改变这道题的候选顺序。
- 教师需核对条件。例如乙醇与酸性高锰酸钾溶液褪色的依据优先指向必修二第 110 页。公式、物质和条件共同出现会影响排序。检索信号不能当成化学等价或可行性证明。涉及另外资料时可用网络等来源补充，原书、个人稿、其他证据和推断分开说明。明确限制只用课本、只读附件或不查个人资料时服从该限制。

| 选择性必修 2 · 纸书 44 页 | 选择性必修 2 · 纸书 126 页 |
|---|---|
| [![PDF 50 页](d07/pdf50.png)](d07/pdf50.png) | [![PDF 132 页](d07/pdf132.png)](d07/pdf132.png) |

原页取自本库第 4 册，PDF SHA-256 为 `d933b49ba0a6dc5cd7a9d219fd8039e2e9a980ca18538a66247ff9cf440568d5`。原书截图只供有权限的教师在授权范围内核对。

## 按完整标题检索

实际调用 `search_chemistry` 取前三页、`find_visuals` 取前五项。50 个同名课题项同时传课目编号，保留元素符号大小写。先查 753 个主题，再合并 1,369 个素材条目，按固定随机顺序运行。预期来源与演示由目录事先指定。若一个主题绑定多个演示，命中其中一个即算找到演示。

| 输入 | 首位为标注原页 | 首位为关联演示 | 原页前三且演示前五 |
|---|---:|---:|---:|
| [旧版，带标题的备课请求](before-recall.json) | 1,363 | 1,872 | 1,590 |
| [新版，原样重放](candidate-recall.json) | 2,122 | 2,122 | 2,122 |
| [新版，只提供标题和必要的课目编号](plain.json) | 2,122 | 2,122 | 2,122 |

每行有 2,122 个条目。[重算程序](../../../source/tools/title_results.py)用实际返回的 ID 重新计算名次，并逐一比对输入和程序摘要。[重算结果](title-results.json)包括两种输入模式。新版第一轮直接用候选可执行文件，摘要与发布中的 `runtime/linux-amd64/chemview` 一致。第二轮直接读取发行目录中的程序。保留了[旧版断言失败](before-recall.log)。未经截断的问题不受此处查表结论保证。

## 是否调用课程库

[按目录生成的 4,150 个判定输入](coverage-scope.json)有 2,075 个不同的备课场景和相应的「这次只根据附件」请求。模板重复时去重，所以与上面的 2,122 条目录项数量不同。[旧版](r48-coverage-scope.json)漏了遗传信息、高锰酸钾中的两种角色和从晶体衍射到结构数据库。新版应提示的 2,075 项都提示，只用附件的 2,075 项都跳过。这是范围判定检查。[385 个实际事件](scopeqa.json)另让 340 个既有开发样例和 45 个跨主题样例经过预匹配、命令行判断和 `UserPromptSubmit`。同一问题可能在多个集合出现，不能叠加当独立样本。

## 复跑

在已构建的 `source` 下使用带 MCP 包的 Python 环境、Node.js 和本平台发布程序。生成文件另放新的空目录。

```bash
. ./env.sh
mkdir -p work/recheck
python tools/intent_coverage.py --release .. --out work/recheck/coverage-scope.json
python tools/scopeqa.py server/testdata/scope.json server/testdata/crossover.json --out work/recheck/scopeqa.json
python tools/title_recall.py --release .. --out work/recheck/quoted.json
python tools/title_recall.py --release .. --plain --out work/recheck/plain.json
python tools/title_results.py ../reports/scope/r49 --release ../distribution.json --out work/recheck/ranks.json
python tools/scope_delta.py ../reports/scope/r49/r48-distribution.json ../distribution.json --app dist --out work/recheck/resources.json
```

[版本核对](delta.json)保留 17,215 项摘要和两个分卷的差异。第一次检查误把 208 个双模型演示当成 208 个需要另建的单一模型，[检查中止](initial/delta.log)。按每组两个真实素材编号核对后，438 个 GLB 和 663 个视频均能从目录精确关联，其中 653 个是三维演示，10 个是其他讲解。17,212 个文件与旧版摘要相同。这项复核检查资源一致性，模型空间构型与播放见[三维核查](../../models/README.md)。
