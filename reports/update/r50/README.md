# R50 历史版本复验

[查看 R51](../r51/README.md) · [R50 课堂与科学验收](../suite50/README.md) · [R50 科学数据](../science50/README.md) · [本版模型操作报告](../../models/angles/README.md)

R50 记录了第一次加入「正视、侧视、转回」的版本。这个目录保留复现实验需要的旧版输入，供开发与审查使用。上课请选根目录的新版或[新版随堂包](../../classroom/ChemistryVision-Classroom.zip)。

| 标识 | 数值 |
|---|---|
| 发行清单 | `5cf1a4efa0e6f078f8b86cb4f0248256bcaa4818b181c3edfc4f84152219439e` |
| 网页 / 场景 | `69350c6f0f146867` / `75ca6398b267311f` |
| 独立原定项目 | 11,224 项直接检查通过，含 4,113 项科学检查 |
| 额外提示和视角 | 134 项中 29 项失败。14 个双原子、12 个单粒子晶体状态、3 个只显示两粒子的晶体状态需要修正 |
| 其他 | 同一版本的 38 项独立基准另列。模拟时间指标和待验证真机项目见[独立复验](../suite50/README.md) |

上述提示问题不改变已测得的两点间距。它会引导老师继续选取不存在的第三个点。详见[核查记录](../suite50/focus.csv)。另一次修复草稿出现三项晶体分类错误，已在发布前撤换。见[失败原件与同条件复查](../../models/distance/before/README.md)。

## 如何重建原来的测试环境

R50 和 R51 的源码、数据和录屏证据始终按版本区分。本目录的 [distribution.json](distribution.json) 和 [release.SHA256SUMS](release.SHA256SUMS) 是 R50 的发行信息。[delta.json](delta.json) 比较的是 R49 与 R50。[edition.sha](edition.sha) 记录原测试目录内全部 72 个文件。这里的 [SHA256SUMS](SHA256SUMS) 只用于校验本目录的证据。

为了复测旧版，无需重存五册原书和原图。只保留 [7 个已变动的文件](test-inputs.zip)。[恢复脚本](replay_version.py) 使用这些输入和 R51 未变的文件重组五个分包，逐个核对旧版摘要。脚本不会运行安装器。请在有教材权限的隔离电脑中使用。开发环境采用 Python 3.12.14、zlib 1.3.2。不同压缩器可能产生不同字节，摘要不一致时停止。完整检出 R51 后，在仓库根目录运行以下命令。

```bash
python -B reports/update/r50/replay_version.py
```

[此次复算的结果](replayed.json)记录所有摘要的核对。若要执行旧版浏览器复验，可增加 `--out` 参数，指定当前检出目录外**尚不存在**的路径。先按[源码说明](../../../source/README.md)安装测试依赖。请在全新检出且尚未运行构建的 R51 私有仓库根目录执行下列命令。脚本只生成供测试的副本，请勿覆盖实际工作区或用它升级老师的安装。

```bash
dest="$(mktemp -d)"
python -B reports/update/r50/replay_version.py --out "$dest/r50"
cp -R source "$dest/test-source"
cp reports/update/r50/scene-version.json "$dest/"
cd "$dest/test-source"
source env.sh
python -B tools/restore.py --from ../r50
cp ../scene-version.json work/build/scene-version.json
ENTRY_LOG=chromium-r50 python -Bu tools/entryqa.py --open-pages --all --release ../r50
ENTRY_LOG=firefox-r50 python -Bu tools/entryqa.py --open-pages --all --firefox-file --release ../r50
python -B tools/entry_evidence.py work/step-entry/{chromium,firefox}-r50.json --repo ../r50 --dist dist --out work/entry.json
```

此次额外的浏览器入口对比只跑了部分条目，不计入完整验收。上面的命令供按需复跑。

[计算几何测试](math.log) · [程序测试](tests.log) · [后续版本](../r51/README.md)
