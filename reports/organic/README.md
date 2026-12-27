# 有机反应的条件、出处和分步图

按 [200 条转化清单](manifest.tsv) 的第一列资源 ID 可定位到每条演示。对应 727 个物种项，必修第二册与选择性必修 3 分别承担 28、172 个主出处。合计关联 99 个不同的印刷页。

## 课堂上容易混淆的条件

| 课件入口 | 原书位置 | 讲解要点 |
|---|---|---|
| `demos/organic/46` | 选择性必修 3 第 36 页 | 甲苯的苯环加氢需适宜的催化和加热条件。完全加氢消耗 3 分子 H₂，形成甲基环己烷。环的离域结构不能解说成单双键在轮换。 |
| `demos/organic/47` | 同册第 38 页第 7 题 | 题目给定常温和镍催化剂。通常先发生侧链碳碳双键的加成，产物为乙苯。避免把这一结论推广到任意温度、压强和催化剂。 |
| [第 53 组](teacher-53.png) | 同册第 56 页 | 1-溴丙烷与 NaOH 的乙醇溶液共热，烯烃产物为丙烯。要和水溶液下的取代反应区分。 |
| [第 54 组](teacher-54.png) | 同册第 58 页第 4 题 | 2-溴丙烷的消去，题中试剂为 KOH 的乙醇溶液，需要加热。 |
| [第 56 组](teacher-56.png) | 同册第 117 页图 3-1-4 | 通式取 X 为 Br，溴乙烷消去得到乙烯。试剂为 KOH 的乙醇溶液，需要加热。 |

原件中选择第 53、54、56 组可查看带气体符号的式子。三个链接是对发行文件中的缩略图进行无损解码后留下的画面。第 54、56 组缩略图在早期清单形成后更新过，已用交付版的 1,200 个实际文件重建[校验清单](media.sha256)，逐项复核。以课件三步中的“反应条件”和纸书为准，课堂图只表述反应物、变化区域与产物。反应式守恒不能推出该条件下的可行性、产率或反应机理。

## 证据与复跑

[文本与计量检查](qachem.log)包含按显示式重新解读、元素和电荷、来源、最初 12 组对照。含聚合系数的例子还用四组 n 值核对。[结构与标记](qa_graph.log)包括从坐标复原 156 种关联模型、28 个有立体信息的分子和 377 次反应部位标记。[立体构型结果](stereo.json)保留构型比对记录。其余物种用式子表示，不能把连接线或示意片段当作全部物种的实验构型。

从已还原并构建的 `source` 目录运行。图检查需要 RDKit，图像清单需要 Pillow。第一版保留的脚本只用作历史对照，不参与运行应用。

```bash
source env.sh
mkdir -p work/organic-routes
cp ../reports/organic/organic.original.js work/organic-routes/organic.original.js
python ../reports/organic/qachem.py
python ../reports/organic/qa_graph.py
python tools/organic_index.py
python tools/organic_manifest.py
cmp work/organic-evidence/manifest.tsv ../reports/organic/manifest.tsv
cmp work/organic-evidence/media.sha256 ../reports/organic/media.sha256
(cd dist/data/media && sha256sum --quiet -c ../../../../reports/organic/media.sha256)
```

另见[独立交叉核对的范围与限制](../independent/REPORT.md)和[反应条件纠偏记录](../../source/acceptance/CONDITIONS.md)。
