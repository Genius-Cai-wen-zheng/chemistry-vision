# 个人资料离线验收

[验收脚本](personal_materials.py) 在独立临时目录中启动本机 MCP、教师复核服务和浏览器，使用合成的个人稿件。教材和模型只读。临时草稿、选用记录及测试课件会随本轮临时目录清理。脚本不会登录 Kimi、联网上传材料或请求外部数据库。

## 如何复跑

按源码目录说明准备 Linux 环境、Python 3.12、mcp、python-pptx、Playwright 和 Chromium，先还原 `dist/` 资源。需要中文字体。已有本机服务 `work/chemview` 时，在 `source/` 运行以下命令。

```bash
source env.sh
python -B acceptance/personal_materials.py --all --strict
```

要临时编译当前服务和网页，先按构建说明准备 Go、Node.js、esbuild 和本地依赖。可从仓库根目录执行下列命令。脚本能自动定位 `source/`，临时编译会复用已还原的教材、模型、媒体和 `dist/data/stage.html`。

```bash
python -B source/acceptance/personal_materials.py --fresh --all --strict
```

单独运行常规检查时省略 `--all`。只测温标和量纲用 `--units`，只测容易混淆的正反例用 `--adjacent`。目录结构不同可用 `--source`、`--dist`、`--exe`、`--chromium` 和 `--output` 指定位置。严格模式遇到未通过或需要人工判断的检查会返回状态码 1。

## 查看结果

默认输出到 `work/personal-checks/run-*/`。查看 `summary.json` 确认每组 `completed` 为真，`unresolved` 和 `review` 均为空。各组的 `audit.jsonl` 首行记录服务、网页与独立演示引擎的 SHA-256，后续行是每次检查的观察结果。常规检查另附页面截图。日志里含错误示例，截图可能含私有教材画面，只供授权人员在本机核对。

| 组别 | 主要检查 |
|---|---|
| standard | MCP 读取要求、自然语言改稿指令、原件和样式版本、分步图片、教师选用与停用、导出脱敏、PPTX 图像与链接、配图缺失和恢复 |
| units | 教材表 2-2-4 的温度、数值和单位，包括开尔文与摄氏度、L/mol 与 mol/L |
| adjacent | 带空格的单位、共用温标、体积变化、正常电解水条件、无供能反例与否定句 |

此验收检查本机检索、记录、界面与课件文件。它不验证在线数据库实时响应、Kimi 的实际回答或教室设备上的放映效果。教材表值按该表约定核对。反应能否发生、证据能否支持结论，仍须教师结合具体条件复核。

## 本次复验

2026-12-27 在模拟交付目录从仓库根目录运行 `--fresh --all --strict`，常规 55 项、量纲 10 项、相邻正反例 19 项均通过。三组共 84 项检查，均无未决项。这些数字按检查次数统计，包含同一功能的不同输入及重复状态核对。测试时本机服务 SHA-256 前 12 位为 `491ea1ee50da`，网页为 `714160401b25`，演示引擎为 `b0d520f20ddf`。更换构建后请重新运行。
