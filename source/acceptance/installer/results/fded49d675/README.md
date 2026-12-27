# 化学视界 1.0.0 独立复验

本轮对应清单 `fded49d675`。在 Linux x64 使用隔离用户目录，八项测试全部通过。详见[本轮结果](fded49d675.json)。

- 首次安装、重复安装、分别配置 Code 与 Work、关闭提示但保留 Skill 和 MCP、断开、配置冲突保护和损坏修复都通过。切换 PATH 后快捷入口仍能断开原配置，损坏目录保留或移走都能复用已修复的安装。
- 158 条课程意图样例均符合预期，包括 11 条旧版误判。两套本地 Hook 对 34 条输入的输出一致。三个本地 MCP 入口各列出 17 个工具。
- 五册共 195 条短引通过 MCP 校验，也在原书 PDF 的 195 个对应页上逐条命中。溴乙烷水解和消去的五种问法均首选教材第 117 页。另核对第 55、56、57 页，六条合法引用通过，三条错配被拒。
- 另用[只读脚本](check_step_sources.py)对照 488 项互动材料的步骤文件与数据库。2,877 个步骤的来源一致，其中 68 项材料有 180 个步骤引用其他页。此项核对页码映射，不评价讲解内容。
- 试写三页课件，核对模型、图片、视频、网页相对链接及原模板保留情况。本轮未登录账户或调用在线模型。CLI 版本切换用模拟程序，未实测桌面界面、Windows、macOS、PowerPoint 或希沃放映。

## 复跑

按安装验收说明准备 Python 3.11 或更新版本、测试依赖和 Node.js。从完整发行仓库根目录执行，指定仓库外尚不存在的结果路径。若移动本说明，将 `report` 指向与本说明同目录的脚本位置。

```sh
suite=source/acceptance/installer
report="$suite/results/fded49d675"
sha=fded49d675f139256c23083c9abf006a3ae4f585c96eef236fb26980afe63e57
python3 -B "$suite/run.py" --repo . --sha256 "$sha" --out ../cv-fded49d675
python3 -B "$suite/extra/verify_quotes.py" --repo . --out ../cv-fded49d675-quotes.json
python3 -B "$report/check_step_sources.py" --repo . --sha256 "$sha"
```
