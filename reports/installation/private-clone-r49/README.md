# 私有仓库的全新安装检查 · R49

复查对象为 [7049895b](https://github.com/Genius-Cai-wen-zheng/chemistry-vision/commit/7049895b034f21679366f7444bf04fa38be5f812)。从 GitHub 的「主要」分支重新浅克隆，未复用开发目录或已装教材库。工作树有 6,764 个文件，安装清单含 17,215 项资源。[输入及结果](verified.json)记录了提交、树对象、清单摘要、实际工具调用数和日志摘要。

| 实测入口 | 客户端与范围 | 完成的工具调用 |
| --- | --- | ---: |
| [显式连接](remote-installed.log) | Kimi Code 2.11.0，临时用户和已有配置 | 23 |
| [自动识别](remote-autodetect.log) | 清除专用路径覆盖，真实执行 `kimi --version`，自动识别客户端 | 23 |
| [Work 个人插件](remote-plugin.log) | 用真实 Kimi Code 的插件宿主加载相同原生插件，隔离用户设置 | 22 |

[整轮记录](result.log)包含仓库对象校验、校验表、压缩分包、资源字节和各组执行结果。每组结束后检查了 Git 工作树，临时目录回收前还确认没有新建的未跟踪或被忽略文件。

模型回复由本机固定脚本驱动，便于断言实际调用链和返回内容。客户端、工具发现、课程范围判断、技能、MCP 连接、教材原页读图、教案和课件文件处理均在本机实际执行。每组保留了演示文稿的原件，并在输出里检查了两个原生三维对象、原页图片、幻灯片跳转、标题、颜色和备注。本组没有连接付费推理、登录 Kimi Work 桌面端或使用 Windows PowerPoint 放映。

## 重跑这个历史版本

应具备私有仓库读取权限、可执行的 Kimi Code、`strace` 和相应 Python 环境。命令中会设置 `KIMI_TEST_CLI` 和 `TEST_REPO`。下面的命令在 Linux 的独立开发用户目录执行。

```bash
git clone --depth 1 https://github.com/Genius-Cai-wen-zheng/chemistry-vision.git
cd chemistry-vision
git fetch --depth 1 origin 7049895b034f21679366f7444bf04fa38be5f812
git checkout --detach FETCH_HEAD
git fsck --full --no-dangling
sha256sum --quiet -c SHA256SUMS
export TEST_REPO="$PWD"
export KIMI_TEST_CLI="$(command -v kimi)"
test -x "$KIMI_TEST_CLI"
cd source
export PYTHONPATH="$PWD"
export PYTHONDONTWRITEBYTECODE=1
python -Bu tools/kimi_smoke.py --installed --build
python -Bu tools/kimi_smoke.py --installed --autodetect --trace-version --build
python -Bu tools/kimi_smoke.py --plugin --build
git status --porcelain
```

要测当前版本，保留新克隆的默认分支并跳过上述 `fetch` 和 `checkout` 两行。不要将私有教材、教案、配置或认证材料发给第三方服务。
