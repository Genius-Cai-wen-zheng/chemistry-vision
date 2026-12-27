# 513e7abef9 独立复验

**本次候选版的八项回归通过，新增独立样例有两处漏判。** [汇总](summary.json) 中 `regressionPassed` 只表示八阶段运行结果，`ok` 同时计入新增样例。[程序与分包信息](package.json)和[主回归记录](run.json)保留清单与用例摘要。本轮结果限于下方完整清单摘要所指的版本。

## 课程触发

[固定 280 条](scope_280.json) 经发行包的 JavaScript 预筛选和本机分类、提示命令处理后，最终行为均符合预期。其中 130 条应提示，150 条应跳过。预筛选可以放行由后续分类命令排除的候选。保留了[原样本](fixed_280.json)用于核对。另拟的 [20 条问题](neighbors.json) 与固定样本无重合，[实测通过 18 条](neighbors-result.json)。两条漏判的匹配器均命中，但本地分类命令返回否，提示命令也没有输出。以下为[最小对照](why.json)。

| 序号 | 漏判的请求 | 变更后能触发提示 |
|---|---|---|
| 1 | 不读取个人资料，只查原书里分子的空间结构。 | 去掉“不读取个人资料” |
| 9 | 请做铜锌原电池的 HTML 互动演示，保持模板的版式。 | 将“互动演示”改为“互动课件” |

## 安装、教材与课件

- 主回归使用独立 Linux x64 用户目录。覆盖首次安装、重复安装、原 158 条意图、旧版和新版入口切换、安装模式、配置冲突、断开和损坏修复。原 158 条与固定样本有重合，分开计数。
- 三个本地 MCP 入口各列 17 个工具。195 条引文通过 MCP 核对，又在[原书 195 个不同 PDF 页面](pdf-quotes.json)逐条命中。另对照 [488 项材料的 2,877 个步骤](step-sources.json)及其数据库页码，含跨页 180 步。步骤测试核对引用位置，不判断讲解内容。
- [排除个人资料](exclude_personal.json)使用自建的合成选用记录。每个工具开一个新的 stdio 进程，先后传入 true、缺省、true、false、true。Linux inotify 监听专用测试目录的打开与读取事件。排除时 9 次均未观察到打开或读取，且都有教材结果。6 次对照均读到合成记录。监测范围限于这 3 个工具的调用。
- 课件写入检查了 GLB、PNG、SVG、MP4、网页相对链接和原稿保留。[课堂记录单](sheet.json)在 Chromium 断网并禁用页面脚本的条件下，把包内 HTML 直接载入内存打印。随包 PDF 和试印 PDF 均为两页 A4，各页的规范化字符频次与 HTML 相符。8 项共 24 个勾选框，未见内容重叠。受管浏览器拦截了本地文件直接导航，未验证双击打开或实体打印。
- 未连接模型或教师账户。CLI 版本号由模拟程序提供，未实测 Kimi Work 桌面界面、macOS、Windows、PowerPoint 或希沃现场使用。

## 如何复跑

使用这个历史版本的完整发行仓库。按安装验收说明准备 Python 3.11 或更新版本、测试依赖与 Node.js。补充测试使用 Linux、Playwright 的 Python 包、可执行的 Chromium 和中文字体。选用仓库外尚不存在的短目录名保存结果，避免超过 Chromium 的系统套接字路径限制。命令从仓库根目录运行。

```sh
suite=source/acceptance/installer
d="$suite/results/513e7abef9"
sha=513e7abef9d5895704c940fd5a58cbc7481cf6a30758d18ac3c7faf93802b3db
out=../qa-513e
mkdir "$out"
python3 -B "$suite/run.py" --repo . --sha256 "$sha" --out "$out/raw"
python3 -B "$suite/extra/verify_quotes.py" --repo . --out "$out/pdf-quotes.json"
python3 -B "$d/check_step_sources.py" --repo . --sha256 "$sha" >"$out/step-sources.json"
python3 -B "$d/scope_280.py" --repo . --out "$out/scope_280.json"
python3 -B "$d/exclude_personal.py" --repo . --out "$out/exclude_personal.json"
python3 -B "$d/sheet.py" --repo . --out "$out/sheet.json"
python3 -B "$d/neighbors.py" --repo . --out "$out/neighbors-result.json"
python3 -B "$d/collect.py" --raw "$out/raw" --results "$out" --out "$out/summary.json"
```

复现这两处漏判时，最后两条命令会先保存 JSON，再返回状态码 1。原始测试日志含可能受限的教材内容，建议仅在本机保留。
