# 从源码核对发行版

[重建记录](clean.log) · [跨平台程序摘要](host-builds.json) · [逐目标核对](hostcheck.log) · [开发说明](../../source/README.md)

在独立 Linux 工作目录中，从发行副本的源码和 49 个分卷还原了 17,215 个资源，使用 Python 3.12.14、Node.js 24.22.3 与 Go 1.26.12 重建。本轮先检查网页、资源与数据库，再运行服务端的 Go 测试及 `verify`。导出的 438 个模型共核对 78,393 个原子对距离，差异超限为零。每个分卷及其中每个资源均按 `distribution.json` 的 SHA-256 核对。

对 Windows、Linux、macOS 的 x64 与 ARM64 分别交叉编译。六个本机程序、六个 Work 桥接程序、两份平台描述与发行清单中的摘要均相同。交叉编译未覆盖各系统的安装向导和原生运行条件。Linux 调试程序与去除符号的 Linux 发行程序的哈希不同。

`clean.sh` 与 `hostcheck.py` 记录测试当时的目录安排和断言。前者假定发行目录在 `work/repo`，后者从同级的 `work/clean-source` 运行，使用 `../ver44` 放置输出。日志将构建机的工作目录改写为相对路径。使用 GitHub 副本时，直接参考[干净环境步骤](../../source/README.md)。报告、录屏与独立校验程序可以后续增补，发行资源以相同的分卷摘要为准。
