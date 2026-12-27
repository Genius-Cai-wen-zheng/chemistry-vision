"""Run Chemistry Vision installer acceptance against a trusted local checkout."""
import argparse
import hashlib
import importlib.util
import json
import os
import platform
import re
import secrets
import shutil
import signal
import sqlite3
import subprocess
import sys
from pathlib import Path
from time import monotonic

HERE = Path(__file__).resolve().parent
STAGES = ("check", "scope", "legacy", "modes", "crosspage", "mcpqa", "courseware", "repair")


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def validate():
    parser = argparse.ArgumentParser(description="化学视界安装、检索与课件工具独立复验")
    parser.add_argument("--repo", type=Path, default=Path.cwd(), help="可信、完整的发行仓库根目录")
    parser.add_argument("--out", type=Path, required=True, help="仓库外尚不存在的新测试目录")
    parser.add_argument("--sha256", help="锁定 distribution.json 的完整 SHA-256，可省略")
    args = parser.parse_args()
    repo, output = args.repo.resolve(), args.out.resolve()
    if not __debug__ or sys.version_info < (3, 11):
        parser.error("需要 Python 3.11 及以上版本，不能启用 -O。")
    if platform.system() not in ("Linux", "Darwin") or platform.machine().lower() not in (
        "x86_64", "amd64", "arm64", "aarch64"
    ):
        parser.error("此验收工具使用 POSIX 启动器，需要 Linux 或 macOS 的 x64 或 ARM64 环境。")
    for item in ("distribution.json", "SHA256SUMS", "install.sh", "AGENTS.md", "README.md"):
        if not (repo / item).is_file():
            parser.error(f"缺少仓库文件 {item}")
    if output.exists() or output.is_relative_to(repo) or repo.is_relative_to(output):
        parser.error("请指定仓库外尚不存在的新目录，保留已有文件。")
    if any(c in str(output) for c in (os.pathsep, "\n", "\r")):
        parser.error("测试路径不能包含 PATH 分隔符或换行符。")
    sha = digest(repo / "distribution.json")
    if args.sha256 and args.sha256.lower() != sha:
        parser.error("清单摘要与指定值不一致，未安装。")
    for mod in ("pptx", "PIL", "lxml", "fitz"):
        if importlib.util.find_spec(mod) is None:
            parser.error(f"缺少 {mod}，请检查测试专用 requirements.txt。")
    if sqlite3.sqlite_version_info < (3, 34, 0):
        parser.error("测试需要 SQLite 3.34 或以上版本，包含 FTS5。")
    node = shutil.which("node")
    if not node:
        parser.error("请为验收工具安装 Node.js。")
    return repo, output, sha, str(Path(node).resolve())


def stage(name, environment, output):
    print(f"开始复验 {name}", flush=True)
    start = monotonic()
    with (output / f"{name}.log").open("wb") as log:
        process = subprocess.Popen(
            [sys.executable, "-B", str(HERE / f"{name}.py")],
            cwd=output, env=environment, stdin=subprocess.DEVNULL,
            stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
        )
        try:
            rc = process.wait(timeout=900)
        finally:
            # Stop remaining children if a timeout, interruption or assertion occurred.
            if process.poll() is None or process.returncode:
                try:
                    os.killpg(process.pid, signal.SIGTERM)
                except ProcessLookupError:
                    pass
                process.wait()
    print(("通过 " if rc == 0 else "失败 ") + name, flush=True)
    return dict(stage=name, returnCode=rc, seconds=round(monotonic() - start, 2))


def finish(output, repo, results):
    # All generated assets belong to this run. Keep only small evidence files.
    temp = output / "temp"
    if temp.exists():
        shutil.rmtree(temp)
    if (output / "runner-home").exists():
        shutil.rmtree(output / "runner-home")
    (output / ".test-session").unlink(missing_ok=True)
    for file in sorted(output.iterdir()):
        if not file.is_file() or file.is_symlink():
            continue
        text = file.read_text(encoding="utf-8")
        for path, placeholder in ((HERE, "<SCRIPTS>"), (repo, "<REPO>"), (output, "<OUTPUT>")):
            fragment = str(path)
            if file.suffix == ".json":
                fragment = json.dumps(fragment, ensure_ascii=False)[1:-1]
            text = text.replace(fragment, placeholder)
        file.write_text(text, encoding="utf-8")
    matrix = output / "scope-results.json"
    if matrix.exists():
        items = json.loads(matrix.read_bytes())
        results["intent"] = {
            kind: dict(total=len(rows), correct=sum(row["ok"] for row in rows))
            for kind in ("original", "added", "adjacent")
            if (rows := [row for row in items if row["suite"] == kind])
        }
    results["manifestUnchanged"] = results["manifest"] == digest(repo / "distribution.json")
    results["ok"] = (
        results["manifestUnchanged"]
        and len(results["stages"]) == len(STAGES)
        and all(row["returnCode"] == 0 for row in results["stages"])
    )
    write_json(output / "summary.json", results)
    sums = "".join(f"{digest(f)}  {f.name}\n" for f in sorted(output.iterdir()) if f.is_file())
    (output / "SHA256SUMS").write_text(sums, encoding="utf-8")


def main():
    repo, output, sha, node = validate()
    os.umask(0o077)
    output.mkdir(parents=True, exist_ok=False)
    session = secrets.token_hex(12)
    (output / ".test-session").write_text(session, encoding="utf-8")
    home = output / "runner-home"
    home.mkdir()
    env = {
        "CV_TEST_DIR": str(output), "CV_TEST_REPO": str(repo), "CV_TEST_SESSION": session,
        "CV_TEST_SHA256": sha, "CV_TEST_NODE": node, "HOME": str(home), "TMPDIR": str(home),
        "PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "PYTHONUTF8": "1",
    }
    results = dict(
        manifest=sha,
        system=platform.system(), architecture=platform.machine(), python=platform.python_version(),
        sqlite=sqlite3.sqlite_version,
        suite={f.name: digest(f) for f in sorted(HERE.iterdir()) if f.suffix in (".json", ".py")},
        stages=[],
    )
    try:
        for name in STAGES:
            row = stage(name, env, output)
            results["stages"].append(row)
            if row["returnCode"] and name in ("check", "legacy", "modes"):
                break
    finally:
        finish(output, repo, results)
    print("全部通过" if results["ok"] else "存在失败，请查看对应日志", flush=True)
    return int(not results["ok"])


if __name__ == "__main__":
    raise SystemExit(main())
