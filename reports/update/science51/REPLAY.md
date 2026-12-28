# R51 科学核对的复跑方法

本组只使用原始教材、正式发行副本、对应源码和独立验收目录。Linux x86_64、Python 3.12 和项目的验收依赖信息保留在各组的 JSON 文件中。已有证据可在本目录下只读核实。

```bash
python -B verify.py
sha256sum -c SHA256SUMS.txt
node viewer_check.cjs
```

如需从头执行，请使用有权访问教材和同版本构建的工程。在工程根目录配置以下路径。这里假设 `R` 是包含 `distribution.json`、`payload` 与 `runtime` 的发行树，`C` 是对应 `dist`、`src`、`pack`、`work` 和 `output` 的冻结工程，`REF` 提供原始 778 张书页图。命令使用同一文件系统内的硬链接生成完全隔离的验收目录。脚本只读原件，输出均置于独立目录。

```bash
source env.sh
R=work/ver51/edition
C=work/ver51/project
REF=dist
E=work/repo/reports/update/science51
F=work/repo/reports/update/suite51/replay
O="$(mktemp -d work/seewo-audit/repeat51-XXXXXX)"
T="$O/runtime"
J="$O/science"
mkdir -p "$J"
python -B "$F/fixture.py" --repo "$R" --source "$C" --reference "$REF" --out "$O" --manifest 86a52e5994cac2167b516567326029b89a8d2a767c640ba604a87e13da202b49
export CHEM_SRC="$T/src" CHEM_DIST="$T/dist"
python -B "$E/release_check.py" "$J" "$T" "$R/distribution.json" before
python -B "$E/page_bytes.py" "$J" "$T"
python -B -u acceptance/run.py --group baseline --group science --out "$J"
python -B "$E/release_check.py" "$J" "$T" "$R/distribution.json" after
python -B "$E/report.py" "$J" "$T"
```

实际运行覆盖 38 个独立检测器用例和 4,113 份项目检查。仅主日志最后一行把工作目录相对化。压缩包内 `examples/空间结构与极性.docx` 与 `examples/plan.docx` 内容相同，前者从出厂压缩包单独读取。构建戳与清单摘要在检查前后分别确认。本报告只评价文件中的数据与科学表达，不能用来判断手指操作、屏幕可读性或现场响应速度。完整真机检查需另行在现场执行。
