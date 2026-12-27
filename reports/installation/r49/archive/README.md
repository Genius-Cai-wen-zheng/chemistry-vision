# 本地课程范围与教材检索复验

这组脚本可让授权教师在 Linux x86-64 上独立复跑。只需要一套完整的只读发行目录，Python 3.10 以上、Node.js 和允许跟踪本人子进程的 strace。只运行可信的发行包，校验用的清单 SHA-256 应来自已有记录。请关闭 Python 优化模式，以保留断言。

## 复跑

在本目录打开终端，先把三个环境变量分别设为本机发行目录、该版本的完整清单摘要和发行目录之外的新输出目录。建议在本地具备执行权限的文件系统上留 40 MiB 以上。命令不会修改已有输出。

    python3 -B run_suite.py --repo "$REPO" --sha256 "$MANIFEST_SHA256" --out "$NEW_OUTPUT"

默认逐项运行。有充足资源时可加 --workers 2。命令从发行目录校验并提取一个 Linux 程序、三个本机索引及 Work 插件配置。程序只在临时 HOME 下运行，结束时自动清理。此流程不安装 Kimi，不登录、不调用模型，不启动线上服务。跟踪的是本脚本直接启动的独立 context 子进程。

已持有原始证据时可离线重新计算，无需发行包或客户端。这里的 NEW_REPORT 为尚不存在的文件。

    python3 -B assess.py --evidence "$EVIDENCE" --out "$NEW_REPORT"

命令正常退出代表取证流程完整。产品表现须看 report.json 中的 missed、wronglyTriggered、pipelineDisagreements、automatic、manual 和 indexAudit。为保留较早版本的失败原貌，这些字段出现失败时脚本仍会写出报告。

## 怎样读结果

- original-347.json 保留旧 340 题及此前 10 个最小对照题中未重复的 7 题，167 正、180 负。provenance.json 记录源文件摘要和合并方法。既有 280 题和 20 道独立题已经包含在 340 题内，不重复计数。历史题只评测触发。
- independent.json 共 61 题，31 正、30 负，均与这 347 题不同。每题都预先标注了范围、首选原文页和裁决条件。正例有遗传信息、晶体衍射、结构数据库、高锰酸钾四类。负例含日常科普、生物、物理、计算机、用药及限定资料来源六类。
- historical.json 和 focus.json 分开记录 Work 配置内的 JavaScript 正则、实际 scope 返回、实际 context 输出和有效触发结果。对所有题都直接调用本地 context，以测出预筛选和实现的偏差。有效触发要求正则命中且提示非空。历史题交替传入字符串、文本块数组。新增题两种格式都调用并验证原始输出一致。未实测客户端超时、桌面授权或模型是否遵循提示。
- 独立调用本机 MCP 只使用 31 道正例的完整原问，工具为 search_chemistry，参数 excludePersonal=true，不传 book、lesson 或 limit。mcp.json 列出默认至多 8 页。即便 hook 漏报，也单独补测同一正例。负例一概不发 MCP 查询。keywords.json 是观察完基线后另做的五题短语补查，只用于诊断。各项 .jsonl.gz 文件保留 scope 结果和 hook 原始输出，或 MCP 返回的原始文本及实参。
- 直接依据须能回答这个问题的具体提问。只出现术语、相邻实验页或教学摘要，不能代替正文。page-key.json 是首次正文核对，cross-volume-key.json 补齐跨册同义依据。用 read_chemistry_page 与本机发行索引逐字比对，再查找 18 页中的 37 个短片段。各片段的位置按去除空白后的 Unicode 字符索引，从 0 起算。originalRank 用最初清单，rank 接受补充同义页，从 1 起算。null 表示该候选序列没有直接页。计数使用 rank。数字只评价给出的页面和文字，不评价模型回答、图像识别或 PDF 原页真伪。
- opens.json 以 Linux strace 记录指定测试子进程打开索引的调用，只保留去掉进程号与临时目录的相关行。A01 至 A07 明示仅附件或禁库。K03 是正常获取索引的正对照，K05 要求只查原书兼不读个人资料，N03 为儿童科普反例。scope.json 是范围词表，library.json 是教材正文索引。仅能据此判定这些子进程是否尝试打开指定索引。

两版均完成后，可用同一组标注比较。目标文件须尚未存在。

    python3 -B compare_runs.py --baseline "$OLD_REPORT" --candidate "$NEW_REPORT" --out "$DIFF"
