# 独立复验 · 2288ce7ae9

在 Linux x86-64 隔离目录完成 cc62538037 → 2288ce7ae9 本地升级。两个清单的完整 SHA-256 见 upgrade/summary.json。沿用封存题库和原页判据。范围识别 408/408 符合标注。31 道专项课堂问题的前两个自动候选都包含能直接支持答案的原页。手工逐一输入原问调用本机 MCP，结果同样为 31/31。

| 核对项 | 旧版 | 候选版 |
| --- | ---: | ---: |
| 历史触发标签 | 347/347 | 347/347 |
| 专项触发标签 | 48/61 | 61/61 |
| 自动提示首位含直接依据 | 12/31 | 26/31 |
| 自动提示前三含直接依据 | 15/31 | 31/31 |
| 手工以原问查 MCP，首位含直接依据 | 18/31 | 26/31 |
| 手工以原问查 MCP，前三含直接依据 | 25/31 | 31/31 |
| 手工以原问查 MCP，前八含直接依据 | 30/31 | 31/31 |

原先漏触发的 12 题和误触发的儿童科普题已通过。遗传信息 G02、G03、G04、G07 与衍射 D01 的直接页在第 2 位。问乙醇褪色实质，首位已是必修二第 110 页。7 道只看附件或禁用教材库的题均没有提示，实测本地进程未打开三个数据索引。K05 限定原书、不读个人资料，提示明确要求 excludePersonal=true 并限原文原图。

## 安装与升级

- 先运行旧版 install.sh，保留模拟的原有配置，创建教案、空题库、个人版本、教师批注与自定格式。通过本机接口逐一核对并选用 8 份合成个人稿，再由新版 install.sh 升级。17,215 个资源中，变动项仅 app.css、app.js、data/scope.json。共用播放器和教材没变，8 份选用记录保留，预览摘要一致。旧版的 28 份用户文件全部保留，空题库仅恢复说明。11 个桌面入口指向新安装。
- 通过已配置的 Code 命令、新 Work 和旧 Work 两个本地插件目录分别启动 stdio MCP。三路均使用新版程序，均返回 17 个工具及 5 册教材。实看 B4-P57#1 原图可见四氯化碳与水的实验对照，水分子配图为弯折模型。独立从三个原子的坐标复算 H–O–H 为 104.4798°。18 页的 37 处短片段在已安装 PDF 文字层、SQLite、JSON 索引与 MCP 正文中逐一核对。见 upgrade/clients.json 和 upgrade/original_pages.json。
- 在 3 个本地入口中，用 6 份演示稿分别检查 search_chemistry、prepare_lesson、get_lesson。默认 54 次均检出预期个人稿，明确排除的 54 次均不带个人稿。已选周期表稿可以导出，核对了 HTML 与 JSON 一致、私有复核文字未进入成品。两种 doctor 和 15 次已安装提示命令都通过。
- 依次实际运行 05、06、07、07、06、07。仅 Skill 模式仍能检索。反复断开与接回后，教师设置和用户文件均保留。原始 TOML 和教师自备 Skill 字节不变。mcp.json 序列化格式改变，解析后的键值和预置大整数、小数均保持。
- 核对仓库 README 资源数量、AGENTS 安装操作、安装后的指南及个人资料说明。本次两个版本的 Skill 内容一致，7 个文件在 Code、两个本地 Work 副本和仓库 kimi-work 中逐字节相同。已注册的 Work 桌面插件、实际 Kimi 客户端、模型是否采用提示及联网能力不在本轮结论内。source 与 reports 目录由主验收另核，未在此处验证链接完整性。未测 Windows、macOS 和教室真机。

## 复跑与存储

范围测试见 suite/README.md，scope/ 保存原始候选与判定，compare.json 对照封存的 baseline-report.json。下列命令可复算结果及重跑升级。输出路径均应新建。需 Linux x86-64、Python 3.11 以上、Pillow、PyMuPDF、lxml，范围测试另需 Node.js 与 strace。安装目录、旧仓库和新仓库都须允许执行可信的本机程序。

    python3 -B checks/run_upgrade.py check upgrade
    python3 -B suite/assess.py --evidence scope --out "$RECALCULATED_JSON"
    python3 -B suite/compare_runs.py --baseline baseline-report.json --candidate scope/report.json --out "$COMPARISON_JSON"
    python3 -B checks/run_upgrade.py run --old "$OLD_REPO" --repo "$NEW_REPO" --scratch "$TEMP_PARENT" --suite suite --out "$NEW_OUTPUT"

本次仅在临时安装内部将摘要完全相同的 17,212 对只读资源合并为硬链接。为控制占用，安装过程中分批暂停本测试启动的安装进程，核对各文件后原子替换旧临时副本的同内容资源，再继续正常安装。没有改两个发行仓库、教师资料、安装程序或配置路径。临时目录抽样最高 1,748,529,152 字节，复验完成后已清除。该方法检验内容与升级行为，不代表实际双份安装所需空间或安装耗时。
