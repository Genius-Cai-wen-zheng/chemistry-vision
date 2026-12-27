# 741d29b7e8 独立复验

[本轮总结果](summary.json)覆盖 Linux x64 的八阶段回归与专项核对。[上一版](../513e7abef9/README.md)漏判的两条请求已通过。范围样例只用于复验列出的问题，无法推算任意口语输入的识别率。

## 何时触发

[逐组结果](scope_matrix.json)按输入原文去重。JavaScript 匹配器负责预筛选，发行程序的 `scope` 与 `context` 分别决定分类与提示。两者均与预期相符，加入预筛选后最终行为仍符合预期。

| 样例 | 应提示 | 应跳过 | 符合预期 |
|---|---:|---:|---:|
| 上一版固定样本 | 130 | 150 | 280 / 280 |
| 上一版另拟的独立样本 | 10 | 10 | 20 / 20 |
| 本版新增相邻样本 | 20 | 20 | 40 / 40 |
| 仓库样本小计 | 160 | 180 | 340 / 340 |
| 未收进仓库样本的最小对照 | 7 | 0 | 7 / 7 |
| 去重后合计 | 167 | 180 | 347 / 347 |

前版漏判现对应仓库样本第 281、289 条。第一条排除个人资料但要求只查原书，第二条要求用 HTML 做铜锌原电池互动演示。十条[最小对照](minimal-pairs.json)中有三条已在仓库样本内。八阶段中原有的 158 条和两套 Hook 的 34 对实测均另记，未加入合计。

另抽取 [12 条资料范围要求](source_preferences.json)，按字符串和文本数组两种方式发送。两种输出完全相同。只查原书时，提示包含三个工具的 `excludePersonal=true` 要求和原文原图限定，不附教学提示。禁止联网时不建议联网取材，明确禁止查库时不发教材提示。

## 资料与工具

- [个人资料](exclude_personal.json)使用临时目录内的合成已选记录。三个工具分别开启本地 MCP 进程，依次传入 true、缺省、true、false、true。用 Linux inotify 监听该目录的打开和读取事件，9 次排除均保留教材结果，未观察到打开或读取个人目录或文件，也未返回合成记录。6 次对照均读到合成记录。此结论限于本次测试的工具和输入。
- 三个本地 MCP 入口各列 17 个工具。195 条短引既通过 MCP 核对，也在[原书 PDF 的 195 个对应页](pdf-quotes.json)逐条命中。核对 [488 项材料的 2,877 个步骤](step-sources.json)与数据库来源，包含 68 项材料的 180 个跨页步骤。该项核对页码映射，不评价讲解内容。
- [本机安装](run.json)覆盖首次、重复、切换版本和模式、冲突保护、断开与受损修复。切换 PATH 后快捷入口仍可断开原配置。损坏目录保留和移走时，均可复用已修复的版本。另核对课件里的模型、图片、视频、相对链接和原模板保留。
- [课堂记录单](sheet.json)取自分包内 HTML。Chromium 断网、禁用页面脚本后在内存载入并打印，两页 A4、八项、24 个勾选框，未发现内容重叠。试印与随包 PDF 各页规范化字符频次和 HTML 一致。受管浏览器会阻止本地文件直接导航，未验证双击打开或实体打印。
- [清单比对](compare.json)直接读取两版清单。49 个分包和 17,215 个文件的摘要全部相同。将新清单中的六个程序摘要换回旧值后，两版清单逐字节相同。主回归另核对了分包和程序的实物摘要。[发行摘要](package.json)列出各平台程序。另比对了两个 `scope.go` 快照，本轮未独立重编译。
- 未连接在线模型或教师账户。CLI 版本切换使用模拟程序。未实测 Kimi Work 桌面界面、Windows、macOS、PowerPoint 或希沃现场放映。

## 复跑

从本版完整发行仓库根目录执行。按安装验收说明准备 Python 3.11 或更新版本、测试依赖与 Node.js。补充检查使用 Linux、Playwright 的 Python 包、Chromium 和中文字体。选择仓库外尚不存在的短路径，避免超出 Chromium 套接字的路径限制。测试会自动清理临时安装，日志含可能受限的教材内容，建议仅本地留存。

```sh
suite=source/acceptance/installer
d="$suite/results/741d29b7e8"
sha=741d29b7e84d9ccf7ec264757a7cb5ff02da133832893ecd753564e26bf9338e
out=../qa-741d
mkdir "$out"
python3 -B "$suite/run.py" --repo . --sha256 "$sha" --out "$out/raw"
python3 -B "$suite/extra/verify_quotes.py" --repo . --out "$out/pdf-quotes.json"
python3 -B "$d/check_step_sources.py" --repo . --sha256 "$sha" >"$out/step-sources.json"
python3 -B "$d/scope_matrix.py" --repo . --out "$out/scope_matrix.json"
python3 -B "$d/source_preferences.py" --repo . --out "$out/source_preferences.json"
python3 -B "$d/exclude_personal.py" --repo . --out "$out/exclude_personal.json"
python3 -B "$d/sheet.py" --repo . --out "$out/sheet.json"
python3 -B "$d/compare.py" --repo . --out "$out/compare.json"
python3 -B "$d/collect.py" --raw "$out/raw" --results "$out" --out "$out/summary.json"
```

`compare.py` 默认使用上一版归档的六个程序摘要复核旧清单的 SHA-256。保有旧版时，可附加 `--before` 指向其完整清单，`--previous-scope` 指向其 `server/scope.go`，以重复本轮的直接比较。
