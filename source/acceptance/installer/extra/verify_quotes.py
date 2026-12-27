"""Read all textbook quotations directly from the corresponding packaged PDFs."""
import argparse
import hashlib
import json
from pathlib import Path
import sqlite3
import unicodedata
import zipfile
from contextlib import closing

import fitz


def normalize(value):
    return "".join(unicodedata.normalize("NFKC", value).split())


def read_files(repo, certificate):
    """Locate the original five PDFs and the read-only index; never extract to disk."""
    files = certificate["files"]
    wanted = {k for k in files if k.startswith("books/") and k.endswith(".pdf")}
    if len(wanted) != 5:
        raise ValueError("应有五册原始 PDF")
    wanted.add("data/chemistry.sqlite")
    volumes = {}
    for name in certificate["payload"]:
        volume = (repo / name).resolve(strict=True)
        if not volume.is_relative_to(repo / "payload"):
            raise ValueError("分包路径异常")
        with zipfile.ZipFile(volume) as z:
            for item in z.infolist():
                if item.filename in wanted:
                    if item.filename in volumes or item.file_size > 120 * 1024 * 1024:
                        raise ValueError("档案重复或大小异常")
                    volumes[item.filename] = volume
    if wanted != volumes.keys():
        raise ValueError("分包中缺少原书或数据库")

    def fetch(name):
        with zipfile.ZipFile(volumes[name]) as archive:
            raw = archive.read(name)
        if hashlib.sha256(raw).hexdigest() != files[name]:
            raise ValueError(f"原文件校验失败 {name}")
        return raw

    return fetch


def validate(repo):
    raw = (repo / "distribution.json").read_bytes()
    fingerprint = hashlib.sha256(raw).hexdigest()
    if f"{fingerprint}  distribution.json" not in (repo / "SHA256SUMS").read_text().splitlines():
        raise ValueError("清单摘要与校验表不符")
    manifest = json.loads(raw)
    fetch = read_files(repo, manifest)
    report = {
        "manifest": fingerprint,
        "method": "PyMuPDF 直接读取原 PDF 文字，按纸书至 PDF 的页码偏移逐条定位。比较前统一 Unicode NFKC 并去除空白。",
        "books": [],
        "records": [],
    }
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(fetch("data/chemistry.sqlite"))
        db.execute("PRAGMA query_only=ON")
        books = db.execute("SELECT book,file,sha256,pages,printed_offset FROM books ORDER BY book").fetchall()
        if len(books) != 5:
            raise ValueError("书目表中的原书数量异常")
        for book, filename, expected, pages, offset in books:
            if manifest["files"][filename] != expected:
                raise ValueError("数据库指向了另一版本的原书")
            rows = db.execute("""
                SELECT step.lesson, step.seq, step.source, p.paper, p.pdf, step.evidence
                FROM lesson_steps step JOIN pages p ON p.source=step.source
                WHERE p.book=? ORDER BY step.lesson,step.seq
            """, (book,)).fetchall()
            with fitz.open(stream=fetch(filename), filetype="pdf") as pdf:
                if len(pdf) != pages:
                    raise ValueError("PDF 页数与书目表不符")
                cache = {}
                matched = 0
                for lesson, seq, source, paper, number, quote in rows:
                    if source != f"B{book}-P{paper}" or number != paper + offset or not 1 <= number <= pages:
                        raise ValueError(f"纸书与 PDF 页码不对应 {source}")
                    if number not in cache:
                        cache[number] = normalize(pdf[number - 1].get_text())
                    needle = normalize(quote)
                    ok = bool(needle) and needle in cache[number]
                    matched += int(ok)
                    report["records"].append({
                        "lesson": lesson, "step": seq, "source": source, "pdf": number,
                        "quoteSha256": hashlib.sha256(needle.encode()).hexdigest(), "matched": ok,
                    })
            report["books"].append({
                "book": book, "pdfSha256": expected, "pageCount": pages,
                "citedPages": len(cache), "quotes": len(rows), "matched": matched,
            })
        total = db.execute("SELECT count(*) FROM lesson_steps").fetchone()[0]
        report["total"] = total
        report["matched"] = sum(item["matched"] for item in report["books"])
        report["ok"] = total == len(report["records"]) == report["matched"] == 195
    return report


def main():
    parser = argparse.ArgumentParser(description="将课目短引直接与五册原书文字层比对")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path, help="可选的新 JSON 文件，保留逐条页码与摘要")
    args = parser.parse_args()
    if not hasattr(sqlite3.Connection, "deserialize"):
        parser.error("请使用支持 sqlite3.Connection.deserialize 的 Python 3.11 或更高版本。")
    if args.out and args.out.exists():
        parser.error("输出文件已存在，请另取文件名。")
    report = validate(args.repo.resolve(strict=True))
    if args.out:
        with args.out.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    print(f"共 {report['total']} 条，原 PDF 匹配 {report['matched']} 条")
    return int(not report["ok"])


if __name__ == "__main__":
    raise SystemExit(main())
