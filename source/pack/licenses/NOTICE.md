# 化学视界 · 来源与许可说明

## 教材与教学用途

本私有版本使用授权用户提供的山东科学技术出版社鲁科版普通高中教科书《化学》必修第一册、必修第二册及选择性必修 1《化学反应原理》、2《物质结构与性质》、3《有机化学基础》。原书文字、插图、照片、版面及相关作品的权利属于各自权利人。页图、局部裁切、检索索引与课件中的原图仍适用原资料的使用范围。仓库读取权限本身不授予再出版、商用或公开分发权利。只向有权限的教师和适当的教学对象提供相应材料。

以原书版权页核对版本。`data/library.json` 中每册书都有 PDF 文件名、摘要和来源字段。图号形如 `B4-P57#1`，表示第四个文件的纸书第 57 页内第一个编目区域，未必等于印刷图号。分子构象、模型测量、教师讲解和计算图示是补充材料，不属于原书的实验原始记录。示范课件由课程资料和本地工具组合而成，供参考，可另行制作其他版式。产品与出版方、Kimi、Microsoft、希沃、NIST 和下述数据库均无官方合作或认证关系。

## 结构与计算资料

- 气相分子几何的参考资料包括 NIST Standard Reference Database 101，Computational Chemistry Comparison and Benchmark Database，R. D. Johnson III 编。[CCCBDB](https://cccbdb.nist.gov/) · [DOI](https://doi.org/10.18434/T47C7Z)。部分热化学数据的补充参考是 [NIST Chemistry WebBook](https://webbook.nist.gov/chemistry/)。逐模型的实际来源、原始记录链接与说明见三维设置、数据导出 JSON 和 `data/models.json`。
- 计算构象与化合物记录来自 [NCBI PubChem](https://pubchem.ncbi.nlm.nih.gov/) 的相应 CID。PubChem 3D 记录表示计算构象。元素数据参考 [PubChem 元素周期表](https://pubchem.ncbi.nlm.nih.gov/periodic-table/)。个别分子采用 [RDKit](https://www.rdkit.org/) 的力场优化或按公布的对称关系重建，来源与局限随模型标出。各公开记录的上游提供方可能有自己的条款。
- 部分晶体数据来自 [Crystallography Open Database](https://www.crystallography.net/cod/) 的晶体学记录，使用晶格和对称性推得原子位置。对应编号、文献和适用相见具体模型。晶胞边线和教学截段并不表示存在孤立分子。
- 碰撞轨迹参考 T. C. Allison、G. C. Lynch、D. G. Truhlar 和 M. S. Gordon，J. Phys. Chem. 1996，100，13575–13587 的 [G3 势能面](https://doi.org/10.1021/jp960781j)。画面是选定初始条件下的经典动力学计算。轨迹与教学时间均不代表实拍过程。
- 液流偏转的补充对照实验见 [Ziaei-Moayyed、Goodman、Williams，J. Chem. Educ. 2000，77，1520](https://doi.org/10.1021/ed077p1520)，与 [1996 年的早期解释](https://doi.org/10.1021/ed073p887) 区别阅读。教材使用的是四氯化碳，补充论文中的非极性液体例子不能移作教材实验原始数据。其他学术来源可从各对应页的教学提示核查。

## 随附软件与字体

- Three.js 和 Lucide（含 Feather 的部分图标）见 `three.txt`、`lucide.txt`。网页演示内保留相关声明。
- Noto Sans CJK SC 字体由 Google 与 Adobe 等提供，适用 SIL Open Font License 1.1，见 `Noto-CJK.txt`。
- InChI 1.07.5 的结构识别模块适用随附的 MIT 许可，见 `InChI.txt`。WebAssembly 版本用于核对结构。InChI 与 InChIKey 为相关权利人的标识。
- 本机服务使用 Go、Go MCP SDK、go-pdfium、wazero 等，版本清单及许可、专利条款和声明见 `go/`。PDF 渲染使用 go-pdfium v1.22.0 自带的 PDFium WebAssembly 构建。`pdfium/` 汇集上游 [PDFium 发布包的许可文件](https://github.com/bblanchon/pdfium-binaries/releases/tag/chromium%2F8193)，包括字体、图像编解码与基础库声明。嵌入模块使用 [go-pdfium 的分支构建](https://github.com/klippa-app/go-pdfium)，与通用发布包的二进制不同。
- 仅供开发、核对和导出准备的编译器、验证器、视频编码器与办公软件由使用者按各自许可另行取得。教师放映无须安装这些开发工具。第三方许可仅对其各自的组成部分有效。
