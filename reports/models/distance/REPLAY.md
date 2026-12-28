# 复算与重放

## 只读三维核验

在私有仓库的 `source` 目录运行以下命令。只需要 Python 3.10 以上版本的标准库，无需先安装整套教材。读取器将课堂模型库和核对册里的 GLB 与独立验收表进行逐件比对，检查原子标签、根节点、三维间距和测角，以及两个浏览器留存的实际读数。它只读文件，不执行 HTML。第三条命令的输出路径须为空。

```bash
python -B tools/measure_archive.py
python -B tools/measure_archive.py --id lab/mol/H2O
python -B tools/measure_archive.py --out work/verify/centres.json
```

已有 `dist` 的开发者可加 `--dist dist`，再比较 438 份 GLB 原件、索引和模型数据。已有的[全库 JSON](source/world.json)采用这个选项生成。`worldAngstrom` 每行首列是粒子标签，接下来是 GLB 世界坐标换算为 Å 的 x、y、z，编号从 1 起。球节点自身的半径不乘进球心平移量。以晶格常数 a 为单位的模型已经是笛卡尔坐标，乘同一个 a 即可恢复长度。镁和冰的六方晶胞不能再次施加晶胞基矢变换。

```bash
source env.sh
python -B tools/measure_archive_qa.py
python -B tools/measure_archive.py --dist dist --out work/verify/from-install.json
```

[对照测试](source/archive-mutations.json)包括 7 个原件、1 个刚体变换和 12 个故障注入，涵盖单轴放大、无效四元数、球面变形、粒子重合、位置和标签错误、图像替代、重复选点、错误单位及不当读数。它们用于验证这个读取器的判断能力。另有独立验收组的 38 个合成基准。两组均与真实资产统计分开。

## 复跑已有记录

先按[源代码说明](../../../source/README.md)还原 `dist`、准备 Node 和浏览器依赖。用 Linux Bash，在 `source` 中执行。运行归档时使用 Python 3.12.14、Node 24.22.3、Playwright 1.62.0、Chromium 156.0.8078.79、Firefox 153.0。图像与射线复核另需 FFmpeg、ffprobe、NumPy 2.3.5、Pillow 13.0.0、SciPy 1.17.0、trimesh 5.2.6、embreex 4.4.0.post1。NumPy、SciPy 与 Embree 属于验收环境，授课端不使用这些依赖。

```bash
set -eo pipefail
source env.sh
D="$PWD/../reports/models/distance"
(cd "$D" && sha256sum --quiet -c SHA256SUMS)
(cd "$D/independent" && sha256sum --quiet -c evidence.sha256)
python -B tools/measure_report.py --evidence "$D/measure" --page "$D/../ChemistryVision-3D.html" --out work/r51-summary
diff -r "$D/measure/report" work/r51-summary
python -B tools/classroom_tour_qa.py --raw-dir "$D/recording" --movie "$D/GLB-Live.mp4" --out work/r51-film.json
```

## 从三维原件重新构建

每次复验请用新的源代码工作区。下面会重新生成 `work` 下的临时结果及 `output` 下的网页，不会写入 `reports`。输入和输出出现差异时应保留现场。

```bash
set -eo pipefail
source env.sh
D="$PWD/../reports/models/distance"
python -B tools/model_pack.py
cmp "$D/../ChemistryVision-3D.html" output/ChemistryVision-3D.html
python -B tools/measure_atlas.py --audit "$D/independent"
cmp "$D/Measure-Review.html" output/Measure-Review.html
python -B tools/atlas_trace.py --folder "$D/recording" --movie "$D/GLB-Live.mp4" --out work/r51-ray.json
python -B tools/measure_atlas_qa.py --engines chromium firefox --all --photos
node tools/measure_views.cjs
python -B tools/measure_view_qa.py
python -B tools/measure_report.py
python -B tools/diatomic_qa.py --photos
node tools/filtered_sites.cjs
python -B tools/filtered_qa.py --photos
python -B tools/measure_clear_qa.py
python -B tools/measure_interrupt_qa.py
bash "$D/independent/replay/rerun.sh" "$PWD" "$PWD/output/ChemistryVision-3D.html" "$PWD/work/independent-new"
```

归档 `independent/inputs.sha256` 中第一行记录了原开发机上的工作区相对路径。重建时保留原表，逐行换算输入位置，只改第一行路径。

```bash
sed '1s|  .*|  output/ChemistryVision-3D.html|' "$D/independent/inputs.sha256" | sha256sum --quiet -c -
```

若需重新录制，可先运行 `python -B tools/atlas_tour.py --capture`。根据新 `work/atlas-tour/trace.json` 和原片首个可用帧确定剪切时间，再运行 `python -B tools/atlas_tour.py --encode --start=秒数`。本轮取 5.28 秒，重新采集时不固定使用这个值。录制后将以上视频检查命令的两个输入分别替换为 `work/atlas-tour` 和 `output/GLB-Live.mp4`，另指定空输出路径。浏览器版本、硬件和负载会影响事件间隔和帧内容，复跑时应保存版本与失败条目。
