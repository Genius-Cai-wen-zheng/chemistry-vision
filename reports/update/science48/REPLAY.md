# 独立复跑说明

在本目录执行只读检查，无须启动课件。此步骤比对原始 JSON、CSV 与检索页的数据、页图记录、文件指纹和文档链接。

```bash
sha256sum --check --quiet SHA256SUMS.txt
python -B verify.py
```

若要重复科学检查，需具备同版源码、完整 dist、五册授权教材、work/build/scene-version.json、acceptance 目录及其参考表和晶体数据。此轮为 Linux x86_64，Python 3.12.14，Node.js 24.22.3，Poppler 26.05.0，IAPWS 1.5.5。其余版本见项目 acceptance/requirements.txt 与[实际运行记录](run-baseline-science.json)。无需打开浏览器、启动模型服务或联网。

在项目根目录执行。将 E 指向当前归档目录，把 RELEASE 指向 cc62538037 开头的完整 distribution.json。已有原始项目环境可先执行 source env.sh。命令使用全新目录，避免改写原始结果。

```bash
source env.sh
unset CHEM_SRC CHEM_DIST
O="$(mktemp -d work/seewo-audit/science-repeat-XXXXXX)"
python -B "$E/verify.py" --project .
python -B "$E/release_check.py" "$O" . "$RELEASE" before
python -B acceptance/run.py --group baseline --group science --out "$O"
python -B "$E/release_check.py" "$O" . "$RELEASE" after
python -B "$E/page_bytes.py" "$O" .
python -B "$E/report.py" "$O" .
```

本轮真实运行命令为 `python -Bu acceptance/run.py --group baseline --group science --out work/seewo-audit/science48`，使用 nice -n 9 降低主机负载。验收模块写入的单项复跑命令默认用 work/seewo-audit/current，复跑时可替换为新的独立目录。主输出日志只将工作目录显示改为相对路径。数值、结论和原始记录保留原值。报告中的所有原始 JSON 仍可分别查看。

开始前和结束后必须核对相同的构建、场景和逐文件指纹。通过本次验收程序只说明相同版本在所列范围内得出了对应结论。实机仍需独立做离线冷启动、手指操作、全屏及后排阅读和 20 次稳定性演练。本轮不评价设备表现。

可选运行 `node viewer_check.cjs` 复核检索页筛选、下标搜索、分页与重置。该脚本仅使用内存中的页面节点模拟操作，没有启动浏览器。
