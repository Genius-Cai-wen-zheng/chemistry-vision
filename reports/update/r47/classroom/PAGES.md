# 随堂包对应的原页实点

对应发布根 reports/classroom/ChemistryVision-Classroom.zip。SHA-256 为 b43ef807583cf677f53dea712c1230bd942c632d2cf4cb42fe8db6d0972cea8a。

[ZIP 与独立服务导出比对](delta.json) · [实际逐按钮记录](pages/actual.json) · [全部教材图与 PDF 校验](images.json) · [服务输入与输出](materials/export.json) · [原有课堂验收范围](b43ef807/DETAIL.md)

解压出的五个演示文件和七个配套文件直接从本地路径打开。互动课件的十份内嵌数据用播放器的模板及原始字节还原，七份与上述配套文件逐字节相同，另三份以还原件单独检查。下表按不重复资源列出。只评价所列主题打开后的现有按钮，不外推至从任意一个文件进入其他课题。

每个资源应从教学参考打开所有已有引文。用相同的按钮另查主画面及能打开的说明、全部页数、依据等对话框。逐次比对纸书和 PDF 页、img 解码图与实际发布源图的 SHA-256，关闭后须保留原资源与原文件。定位提示不替代这里应有的图。真实大屏、PowerPoint 放映与 Windows 策略待实机验证。

|路径或内嵌编号|资源|教学参考图数|原页实际点按数|证据|级别与结论|
|---|---|---|---|---|---|
|演示/01-氯化银沉淀.html|demos/ions|3|5|[引用清单](pages/01-guide.jpg)|P2 通过|
|演示/02-乙醇氧化.html|demos/organic/2|9|24|[引用清单](pages/02-guide.jpg)|P2 通过|
|演示/03-分子碰撞.html|demos/motion|2|3|[引用清单](pages/03-guide.jpg)|P2 通过|
|演示/04-强酸强碱滴定.html|demos/ph|1|3|[引用清单](pages/04-guide.jpg)|P2 通过|
|演示/06-溴乙烷消去.html|demos/organic/56|6|12|[引用清单](pages/05-guide.jpg)|P2 通过|
|课件/V01.html|lab/mol/H2O/CO2|5|9|[引用清单](pages/06-guide.jpg)|P2 通过|
|课件/V02.html|lab/mol/CH4|1|3|[引用清单](pages/07-guide.jpg)|P2 通过|
|课件/V03.html|lab/mol/CH4/NH3|5|9|[引用清单](pages/08-guide.jpg)|P2 通过|
|课件/V04.html|lab/mol/H2O/NH3|5|9|[引用清单](pages/09-guide.jpg)|P2 通过|
|课件/V05.html|lab/mol/CCl4|2|4|[引用清单](pages/10-guide.jpg)|P2 通过|
|课件/V09.html|explore/x4-vectors|1|2|[引用清单](pages/11-guide.jpg)|P2 通过|
|课件/V10.html|explore/x4-pairs|6|7|[引用清单](pages/12-guide.jpg)|P2 通过|
|课件/互动课件.html 内嵌 6|lab/mol/H2O|4|6|[引用清单](pages/13-guide.jpg)|P2 通过|
|课件/互动课件.html 内嵌 8|lab/mol/CO2|1|3|[引用清单](pages/14-guide.jpg)|P2 通过|
|课件/互动课件.html 内嵌 11|explore/x4-centers|2|4|[引用清单](pages/15-guide.jpg)|P2 通过|

## 逐入口复现

|资源|入口|控件|预期原页|实际和解码图摘要前 12 位|级别与结论|
|---|---|---|---|---|---|
|demos/ions|侧栏|page:0:58|B1-P58|必修一 · 第 58 页 · PDF 第 64 页，150834c33736，返回原处 True|P2 通过|
|demos/ions|教学参考|source:B1-P61|B1-P61|必修一 · 第 61 页 · PDF 第 67 页，233b56c1364b，返回原处 True [截图](pages/01-教学参考-B1-P61.jpg)|P2 通过|
|demos/ions|教学参考|source:B1-P58|B1-P58|必修一 · 第 58 页 · PDF 第 64 页，150834c33736，返回原处 True|P2 通过|
|demos/ions|教学参考|source:B3-P120|B3-P120|选择性必修 1 · 第 120 页 · PDF 第 126 页，583f266f04a4，返回原处 True|P2 通过|
|demos/ions|模型说明|page:2:120|B3-P120|选择性必修 1 · 第 120 页 · PDF 第 126 页，583f266f04a4，返回原处 True [截图](pages/01-模型说明-B3-P120.jpg)|P2 通过|
|demos/organic/2|侧栏|page:1:110|B2-P110|必修二 · 第 110 页 · PDF 第 117 页，802905913f27，返回原处 True|P2 通过|
|demos/organic/2|侧栏|page:4:48|B5-P48|选择性必修 3 · 第 48 页 · PDF 第 55 页，0b966a267733，返回原处 True|P2 通过|
|demos/organic/2|侧栏|page:4:64|B5-P64|选择性必修 3 · 第 64 页 · PDF 第 71 页，9e7d1945ffc6，返回原处 True|P2 通过|
|demos/organic/2|教学参考|source:B2-P110|B2-P110|必修二 · 第 110 页 · PDF 第 117 页，802905913f27，返回原处 True [截图](pages/02-教学参考-B2-P110.jpg)|P2 通过|
|demos/organic/2|教学参考|source:B5-P48|B5-P48|选择性必修 3 · 第 48 页 · PDF 第 55 页，0b966a267733，返回原处 True|P2 通过|
|demos/organic/2|教学参考|source:B5-P64|B5-P64|选择性必修 3 · 第 64 页 · PDF 第 71 页，9e7d1945ffc6，返回原处 True|P2 通过|
|demos/organic/2|教学参考|source:B5-P117|B5-P117|选择性必修 3 · 第 117 页 · PDF 第 124 页，94001563e753，返回原处 True|P2 通过|
|demos/organic/2|教学参考|source:B5-P70|B5-P70|选择性必修 3 · 第 70 页 · PDF 第 77 页，47803660077a，返回原处 True|P2 通过|
|demos/organic/2|教学参考|source:B5-P130|B5-P130|选择性必修 3 · 第 130 页 · PDF 第 137 页，83b36d3d98b9，返回原处 True|P2 通过|
|demos/organic/2|教学参考|source:B4-P53|B4-P53|选择性必修 2 · 第 53 页 · PDF 第 59 页，faa29ec3cf8d，返回原处 True|P2 通过|
|demos/organic/2|教学参考|source:B4-P39|B4-P39|选择性必修 2 · 第 39 页 · PDF 第 45 页，3cecc62c23ed，返回原处 True|P2 通过|
|demos/organic/2|教学参考|source:B4-P57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|demos/organic/2|教材依据|page:1:110|B2-P110|必修二 · 第 110 页 · PDF 第 117 页，802905913f27，返回原处 True|P2 通过|
|demos/organic/2|教材依据|page:4:48|B5-P48|选择性必修 3 · 第 48 页 · PDF 第 55 页，0b966a267733，返回原处 True|P2 通过|
|demos/organic/2|教材依据|page:4:64|B5-P64|选择性必修 3 · 第 64 页 · PDF 第 71 页，9e7d1945ffc6，返回原处 True|P2 通过|
|demos/organic/2|教材依据|page:4:117|B5-P117|选择性必修 3 · 第 117 页 · PDF 第 124 页，94001563e753，返回原处 True|P2 通过|
|demos/organic/2|教材依据|page:4:70|B5-P70|选择性必修 3 · 第 70 页 · PDF 第 77 页，47803660077a，返回原处 True|P2 通过|
|demos/organic/2|教材依据|page:4:130|B5-P130|选择性必修 3 · 第 130 页 · PDF 第 137 页，83b36d3d98b9，返回原处 True|P2 通过|
|demos/organic/2|读图说明|page:1:110|B2-P110|必修二 · 第 110 页 · PDF 第 117 页，802905913f27，返回原处 True|P2 通过|
|demos/organic/2|读图说明|page:4:48|B5-P48|选择性必修 3 · 第 48 页 · PDF 第 55 页，0b966a267733，返回原处 True|P2 通过|
|demos/organic/2|读图说明|page:4:64|B5-P64|选择性必修 3 · 第 64 页 · PDF 第 71 页，9e7d1945ffc6，返回原处 True|P2 通过|
|demos/organic/2|读图说明|page:4:117|B5-P117|选择性必修 3 · 第 117 页 · PDF 第 124 页，94001563e753，返回原处 True|P2 通过|
|demos/organic/2|读图说明|page:4:70|B5-P70|选择性必修 3 · 第 70 页 · PDF 第 77 页，47803660077a，返回原处 True|P2 通过|
|demos/organic/2|读图说明|page:4:130|B5-P130|选择性必修 3 · 第 130 页 · PDF 第 137 页，83b36d3d98b9，返回原处 True|P2 通过|
|demos/motion|侧栏|page:2:78|B3-P78|选择性必修 1 · 第 78 页 · PDF 第 84 页，e64ccc404095，返回原处 True|P2 通过|
|demos/motion|教学参考|source:B3-P78|B3-P78|选择性必修 1 · 第 78 页 · PDF 第 84 页，e64ccc404095，返回原处 True [截图](pages/03-教学参考-B3-P78.jpg)|P2 通过|
|demos/motion|教学参考|source:B3-P79|B3-P79|选择性必修 1 · 第 79 页 · PDF 第 85 页，33ab7d9be48a，返回原处 True|P2 通过|
|demos/ph|侧栏|page:2:135|B3-P135|选择性必修 1 · 第 135 页 · PDF 第 141 页，09bcf424ef99，返回原处 True|P2 通过|
|demos/ph|教学参考|source:B3-P135|B3-P135|选择性必修 1 · 第 135 页 · PDF 第 141 页，09bcf424ef99，返回原处 True [截图](pages/04-教学参考-B3-P135.jpg)|P2 通过|
|demos/ph|滴定说明|page:2:135|B3-P135|选择性必修 1 · 第 135 页 · PDF 第 141 页，09bcf424ef99，返回原处 True|P2 通过|
|demos/organic/56|侧栏|page:4:117|B5-P117|选择性必修 3 · 第 117 页 · PDF 第 124 页，94001563e753，返回原处 True|P2 通过|
|demos/organic/56|侧栏|page:4:52|B5-P52|选择性必修 3 · 第 52 页 · PDF 第 59 页，6df394b34086，返回原处 True|P2 通过|
|demos/organic/56|侧栏|page:4:56|B5-P56|选择性必修 3 · 第 56 页 · PDF 第 63 页，8e7a45bb81c6，返回原处 True|P2 通过|
|demos/organic/56|教学参考|source:B5-P117|B5-P117|选择性必修 3 · 第 117 页 · PDF 第 124 页，94001563e753，返回原处 True [截图](pages/05-教学参考-B5-P117.jpg)|P2 通过|
|demos/organic/56|教学参考|source:B5-P52|B5-P52|选择性必修 3 · 第 52 页 · PDF 第 59 页，6df394b34086，返回原处 True|P2 通过|
|demos/organic/56|教学参考|source:B5-P56|B5-P56|选择性必修 3 · 第 56 页 · PDF 第 63 页，8e7a45bb81c6，返回原处 True|P2 通过|
|demos/organic/56|教学参考|source:B5-P54|B5-P54|选择性必修 3 · 第 54 页 · PDF 第 61 页，36dea2cc4649，返回原处 True|P2 通过|
|demos/organic/56|教学参考|source:B4-P50|B4-P50|选择性必修 2 · 第 50 页 · PDF 第 56 页，cf0c9c2646b7，返回原处 True|P2 通过|
|demos/organic/56|教学参考|source:B4-P57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|demos/organic/56|读图说明|page:4:117|B5-P117|选择性必修 3 · 第 117 页 · PDF 第 124 页，94001563e753，返回原处 True|P2 通过|
|demos/organic/56|读图说明|page:4:52|B5-P52|选择性必修 3 · 第 52 页 · PDF 第 59 页，6df394b34086，返回原处 True|P2 通过|
|demos/organic/56|读图说明|page:4:56|B5-P56|选择性必修 3 · 第 56 页 · PDF 第 63 页，8e7a45bb81c6，返回原处 True|P2 通过|
|lab/mol/H2O/CO2|侧栏|page:3:57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|lab/mol/H2O/CO2|侧栏|page:3:58|B4-P58|选择性必修 2 · 第 58 页 · PDF 第 64 页，dd78afb1aba7，返回原处 True|P2 通过|
|lab/mol/H2O/CO2|教学参考|source:B4-P58|B4-P58|选择性必修 2 · 第 58 页 · PDF 第 64 页，dd78afb1aba7，返回原处 True|P2 通过|
|lab/mol/H2O/CO2|教学参考|source:B4-P44|B4-P44|选择性必修 2 · 第 44 页 · PDF 第 50 页，a78578f1467e，返回原处 True|P2 通过|
|lab/mol/H2O/CO2|教学参考|source:B4-P57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|lab/mol/H2O/CO2|教学参考|source:B4-P53|B4-P53|选择性必修 2 · 第 53 页 · PDF 第 59 页，faa29ec3cf8d，返回原处 True|P2 通过|
|lab/mol/H2O/CO2|教学参考|source:B4-P54|B4-P54|选择性必修 2 · 第 54 页 · PDF 第 60 页，f73532b37b01，返回原处 True|P2 通过|
|lab/mol/H2O/CO2|模型说明|page:3:57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|lab/mol/H2O/CO2|模型说明|page:3:58|B4-P58|选择性必修 2 · 第 58 页 · PDF 第 64 页，dd78afb1aba7，返回原处 True|P2 通过|
|lab/mol/CH4|侧栏|page:3:49|B4-P49|选择性必修 2 · 第 49 页 · PDF 第 55 页，7bb09164e6b1，返回原处 True|P2 通过|
|lab/mol/CH4|教学参考|source:B4-P49|B4-P49|选择性必修 2 · 第 49 页 · PDF 第 55 页，7bb09164e6b1，返回原处 True|P2 通过|
|lab/mol/CH4|模型说明|page:3:49|B4-P49|选择性必修 2 · 第 49 页 · PDF 第 55 页，7bb09164e6b1，返回原处 True|P2 通过|
|lab/mol/CH4/NH3|侧栏|page:3:49|B4-P49|选择性必修 2 · 第 49 页 · PDF 第 55 页，7bb09164e6b1，返回原处 True|P2 通过|
|lab/mol/CH4/NH3|侧栏|page:3:51|B4-P51|选择性必修 2 · 第 51 页 · PDF 第 57 页，176ea703c634，返回原处 True|P2 通过|
|lab/mol/CH4/NH3|教学参考|source:B4-P51|B4-P51|选择性必修 2 · 第 51 页 · PDF 第 57 页，176ea703c634，返回原处 True|P2 通过|
|lab/mol/CH4/NH3|教学参考|source:B4-P49|B4-P49|选择性必修 2 · 第 49 页 · PDF 第 55 页，7bb09164e6b1，返回原处 True|P2 通过|
|lab/mol/CH4/NH3|教学参考|source:B4-P44|B4-P44|选择性必修 2 · 第 44 页 · PDF 第 50 页，a78578f1467e，返回原处 True|P2 通过|
|lab/mol/CH4/NH3|教学参考|source:B4-P53|B4-P53|选择性必修 2 · 第 53 页 · PDF 第 59 页，faa29ec3cf8d，返回原处 True|P2 通过|
|lab/mol/CH4/NH3|教学参考|source:B4-P54|B4-P54|选择性必修 2 · 第 54 页 · PDF 第 60 页，f73532b37b01，返回原处 True|P2 通过|
|lab/mol/CH4/NH3|模型说明|page:3:49|B4-P49|选择性必修 2 · 第 49 页 · PDF 第 55 页，7bb09164e6b1，返回原处 True|P2 通过|
|lab/mol/CH4/NH3|模型说明|page:3:51|B4-P51|选择性必修 2 · 第 51 页 · PDF 第 57 页，176ea703c634，返回原处 True|P2 通过|
|lab/mol/H2O/NH3|侧栏|page:3:57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|lab/mol/H2O/NH3|侧栏|page:3:51|B4-P51|选择性必修 2 · 第 51 页 · PDF 第 57 页，176ea703c634，返回原处 True|P2 通过|
|lab/mol/H2O/NH3|教学参考|source:B4-P44|B4-P44|选择性必修 2 · 第 44 页 · PDF 第 50 页，a78578f1467e，返回原处 True|P2 通过|
|lab/mol/H2O/NH3|教学参考|source:B4-P57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|lab/mol/H2O/NH3|教学参考|source:B4-P51|B4-P51|选择性必修 2 · 第 51 页 · PDF 第 57 页，176ea703c634，返回原处 True|P2 通过|
|lab/mol/H2O/NH3|教学参考|source:B4-P53|B4-P53|选择性必修 2 · 第 53 页 · PDF 第 59 页，faa29ec3cf8d，返回原处 True|P2 通过|
|lab/mol/H2O/NH3|教学参考|source:B4-P54|B4-P54|选择性必修 2 · 第 54 页 · PDF 第 60 页，f73532b37b01，返回原处 True|P2 通过|
|lab/mol/H2O/NH3|模型说明|page:3:57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|lab/mol/H2O/NH3|模型说明|page:3:51|B4-P51|选择性必修 2 · 第 51 页 · PDF 第 57 页，176ea703c634，返回原处 True|P2 通过|
|lab/mol/CCl4|侧栏|page:3:57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|lab/mol/CCl4|教学参考|source:B4-P57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|lab/mol/CCl4|教学参考|source:B4-P53|B4-P53|选择性必修 2 · 第 53 页 · PDF 第 59 页，faa29ec3cf8d，返回原处 True|P2 通过|
|lab/mol/CCl4|模型说明|page:3:57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|explore/x4-vectors|侧栏|page:3:58|B4-P58|选择性必修 2 · 第 58 页 · PDF 第 64 页，dd78afb1aba7，返回原处 True|P2 通过|
|explore/x4-vectors|教学参考|source:B4-P58|B4-P58|选择性必修 2 · 第 58 页 · PDF 第 64 页，dd78afb1aba7，返回原处 True|P2 通过|
|explore/x4-pairs|侧栏|page:3:53|B4-P53|选择性必修 2 · 第 53 页 · PDF 第 59 页，faa29ec3cf8d，返回原处 True|P2 通过|
|explore/x4-pairs|教学参考|source:B4-P53|B4-P53|选择性必修 2 · 第 53 页 · PDF 第 59 页，faa29ec3cf8d，返回原处 True|P2 通过|
|explore/x4-pairs|教学参考|source:B4-P44|B4-P44|选择性必修 2 · 第 44 页 · PDF 第 50 页，a78578f1467e，返回原处 True|P2 通过|
|explore/x4-pairs|教学参考|source:B4-P49|B4-P49|选择性必修 2 · 第 49 页 · PDF 第 55 页，7bb09164e6b1，返回原处 True|P2 通过|
|explore/x4-pairs|教学参考|source:B4-P51|B4-P51|选择性必修 2 · 第 51 页 · PDF 第 57 页，176ea703c634，返回原处 True|P2 通过|
|explore/x4-pairs|教学参考|source:B4-P52|B4-P52|选择性必修 2 · 第 52 页 · PDF 第 58 页，99f271cf603e，返回原处 True|P2 通过|
|explore/x4-pairs|教学参考|source:B4-P54|B4-P54|选择性必修 2 · 第 54 页 · PDF 第 60 页，f73532b37b01，返回原处 True|P2 通过|
|lab/mol/H2O|侧栏|page:3:57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|lab/mol/H2O|教学参考|source:B4-P57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|lab/mol/H2O|教学参考|source:B4-P44|B4-P44|选择性必修 2 · 第 44 页 · PDF 第 50 页，a78578f1467e，返回原处 True|P2 通过|
|lab/mol/H2O|教学参考|source:B4-P53|B4-P53|选择性必修 2 · 第 53 页 · PDF 第 59 页，faa29ec3cf8d，返回原处 True|P2 通过|
|lab/mol/H2O|教学参考|source:B4-P54|B4-P54|选择性必修 2 · 第 54 页 · PDF 第 60 页，f73532b37b01，返回原处 True|P2 通过|
|lab/mol/H2O|模型说明|page:3:57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
|lab/mol/CO2|侧栏|page:3:58|B4-P58|选择性必修 2 · 第 58 页 · PDF 第 64 页，dd78afb1aba7，返回原处 True|P2 通过|
|lab/mol/CO2|教学参考|source:B4-P58|B4-P58|选择性必修 2 · 第 58 页 · PDF 第 64 页，dd78afb1aba7，返回原处 True|P2 通过|
|lab/mol/CO2|模型说明|page:3:58|B4-P58|选择性必修 2 · 第 58 页 · PDF 第 64 页，dd78afb1aba7，返回原处 True|P2 通过|
|explore/x4-centers|侧栏|page:3:58|B4-P58|选择性必修 2 · 第 58 页 · PDF 第 64 页，dd78afb1aba7，返回原处 True|P2 通过|
|explore/x4-centers|侧栏|page:3:58|B4-P58|选择性必修 2 · 第 58 页 · PDF 第 64 页，dd78afb1aba7，返回原处 True|P2 通过|
|explore/x4-centers|教学参考|source:B4-P58|B4-P58|选择性必修 2 · 第 58 页 · PDF 第 64 页，dd78afb1aba7，返回原处 True|P2 通过|
|explore/x4-centers|教学参考|source:B4-P57|B4-P57|选择性必修 2 · 第 57 页 · PDF 第 63 页，4a2a6c287191，返回原处 True|P2 通过|
