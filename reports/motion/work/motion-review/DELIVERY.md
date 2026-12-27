# 发布、审查与复跑材料

## 教师端

由现有 tools/release.py 按最新 dist/data/library.json 收集。十组新录制或新生成的文件均在 dist/data/media，精确列表见 [media.sha256](media.sha256)，含 MP4 10 段、steps.json 10 份、WebP 分步 58 张、原生 SVG 分步 30 张。沿用项目中已有的封面、缩略图、静态图、最新 app.js、app.css、data/stage.html、素材库索引、字体和服务端程序。教师端不依赖 work/ 中的测试代码、日志、编译器、Python、Go 或原生势能库。保持教师工作区与测试导出目录隔离。

## 审查附件

motion-evidence.zip 内含 [原片与原图索引](EVIDENCE.md)、[报告](REPORT.md)、本次 108 个资源、70 张原尺寸 PNG、逐帧记录、关键代码、对照原片、复跑脚本和哈希清单。解包后可直接查看原片和图片。review-files.txt 与 review.sha256 的路径均以项目根目录为基准。解包至独立目录后在解包根目录运行以下命令。

```bash
sha256sum --check work/motion-review/review.sha256
(cd dist/data/media && sha256sum --check ../../../work/motion-review/media.sha256)
```

## 工程归档

- 关联工程主要涉及 tools/films.py、tools/motion_steps.py、tools/screens.py、tools/illustrate.js、tools/motion.py 和 src 下的路径数据、演示、三维渲染及 study.js。完整前端、服务端、字体、构建脚本及教材依赖由项目原工程管理。本附件供核查和补充归档，不能单独构建整个软件。请在完整工程的副本中复跑，勿把附件内的源码覆盖到更新后的开发分支。
- 请保留 work/films/ 下与 10 个资源键对应的逐帧 JSON，以及 work/motion-review/ 下 review-files.txt 列出的 QA 脚本、*.seeks.json、original/ 和 qa-server/motion_export_test.go。隔离测试工程可由 `mkdir -p work/motion-review/qa-server work/motion-review/export && cp -a server/. work/motion-review/qa-server/` 创建或更新，测试文件保留在隔离目录中。之后按 REPORT.md 的命令复跑。完整临时导出与中间构建产物可再生，无需打包。
- 本次在 Linux 下使用 Python、NumPy 2.3.5、SciPy 1.17.0、Pillow 13.0.0、Playwright 1.62.0、Chromium 156、FFmpeg 7.1.5、Node.js 24 和 Go 1.26.12。先切到项目根目录并载入 env.sh。本地 dist 站点默认使用 http://127.0.0.1:3547/ 。重录需启用 WebGL 和已安装的中文字体，跨机器渲染器与字体差异会反映在像素结果中。
- 仅独立 G3 复算依赖 work/potential/clh2.so。可在内部开发环境留存该库及来源说明，也可用本地授权的 ChemPotPy 1.0.7 中 chempotpy/ClH2/ClH2_LEPS_ALTG1_1996.f 和 GNU Fortran 重新编译。审查附件未捆绑第三方编译器、二进制库或参考 Fortran 源码。rebuild_reference.py 核对原始文件 SHA-256，按原作者说明恢复仅调用一次 PREPOT 的保护，保留静态局部变量与双精度。GNU Fortran 对旧式 COMMON 块有两条长度警告，工作站上从源代码重建后 5 组复算统计与原库逐字节相同。重编译不改动原库。

```bash
source env.sh
python work/motion-review/rebuild_reference.py work/potential/chempotpy/ClH2/ClH2_LEPS_ALTG1_1996.f
export G3_REFERENCE=work/motion-review/native/clh2.so
OPENBLAS_NUM_THREADS=1 python work/motion-review/check_g3.py
```
