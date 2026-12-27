"""Check two trusted, complete releases for the classroom page update.

Run with --before and --after pointing at two distribution directories. This
is a narrow regression check. A different product change cannot reuse the
pass result. Uses Python 3.12 with FTS5, no installed teacher data or network.
"""
import argparse
import copy
import hashlib
import json
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile

legacy = {
    "demos/ions": ("B1-P61", "B1-P58"),
    "demos/cell": ("B3-P14", "B3-P25"),
    "demos/cell/electrolysis": ("B3-P24", "B3-P25"),
}
current = {
    **legacy,
    "demos/ions": ("B1-P61", "B1-P58", "B3-P120"),
    "demos/balance": ("B3-P84", "B3-P85"),
    "table": ("B4-P16", "B2-P14"),
}
core_files = {"app.js", "data/chemistry.sqlite", "data/library.json"}
new_files = {"data/stage.html", "examples/polarity.html", "examples/powerpoint.zip"}
docs = {"guides/个人资料.md", "guides/使用指南.md", "skill/references/pptx.md",
        "skill/references/extension.md"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(folder, tmp, replaced):
    data = (folder / "distribution.json").read_bytes()
    m = json.loads(data)
    extracted = {}
    for key, digest in m["payload"].items():
        if not key.startswith(("payload/viewer-", "payload/examples-", "payload/guides-", "payload/skill-")):
            continue
        assert Path(key).parent == Path("payload")
        base = folder / key
        assert sha(base.read_bytes()) == digest, key
        with ZipFile(base) as z:
            for f in z.infolist():
                if f.filename not in replaced:
                    continue
                assert f.filename not in extracted and f.file_size < 80 << 20
                body = z.read(f)
                assert sha(body) == m["files"][f.filename]
                extracted[f.filename] = body
    assert set(extracted) == replaced
    tmp.write_bytes(extracted["data/chemistry.sqlite"])
    return sha(data), m, json.loads(extracted["data/library.json"])


def difference(m, n):
    assert set(m) == set(n)
    return {k: [m[k], n[k]] for k in m if m[k] != n[k]}


def db_report(a, b, files_a, files_b, changed):
    tests = {}
    for db in [a, b]:
        assert db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
        assert not db.execute("PRAGMA foreign_key_check").fetchall()
    schema = "SELECT type,name,tbl_name,sql FROM sqlite_master ORDER BY type,name"
    assert a.execute(schema).fetchall() == b.execute(schema).fetchall()
    tables = [n for n, in a.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
    assert {'metadata','visual_sources','fulltext','models','atoms','bonds','angles'} <= set(tables)
    expected = {(k, extra, 0) for k, (_, *extras) in changed.items() for extra in extras}
    without_rowid = {r[1]: r[3] for r in a.execute("PRAGMA table_list") if r[4]}
    for table in tables:
        assert table.replace('_', '').isalnum()
        order = 'rowid'
        if table in without_rowid:
            order = ','.join(str(i+1) for i in range(without_rowid[table]))
        q = 'SELECT * FROM "' + table + '" ORDER BY ' + order
        if table == 'visual_sources':
            left, right = set(a.execute(q)), set(b.execute(q))
            assert right - left == expected and not left - right
            tests[table] = dict(before=len(left), after=len(right), added=sorted(expected))
        elif table == 'metadata':
            left, right = dict(a.execute(q)), dict(b.execute(q))
            delta = difference(left, right)
            assert delta == {'library_sha256': [files_a['data/library.json'], files_b['data/library.json']]}
            tests[table] = delta
        else:
            count = 0
            for left, right in zip(a.execute(q), b.execute(q), strict=True):
                assert left == right, (table, count)
                count += 1
            tests[table] = dict(identicalRows=count)
    return tests


def verify(opt):
    changed = legacy if opt.r3 else current
    replaced = core_files if opt.r3 else core_files | new_files
    if not (opt.r3 or opt.r4):
        replaced = replaced | {"app.css"}
    required = {"payload/viewer-01.zip", "payload/viewer-02.zip"}
    if not (opt.r3 or opt.r4 or opt.r5):
        required |= {"payload/skill-01.zip","payload/guides-01.zip"}
        replaced |= docs
    if not opt.r3:
        required.add("payload/examples-01.zip")
    with tempfile.TemporaryDirectory(prefix="cv-pages-") as folder:
        a, b = [Path(folder, name) for name in ("before.sqlite", "after.sqlite")]
        old, m, left = read(opt.before, a, replaced)
        new, n, right = read(opt.after, b, replaced)
        assert set(difference(m, n)) == {"files", "payload"}
        files = difference(m["files"], n["files"])
        volumes = difference(m["payload"], n["payload"])
        assert set(files) == replaced, set(files)
        assert set(volumes) == required, set(volumes)
        expected = copy.deepcopy(left)
        assets = {r["id"]: r for r in expected["assets"]}
        pages = {r["id"]: r for r in left["pages"]}
        report = {}
        for key, (primary, *extras) in changed.items():
            item = assets[key]
            assert item["source"] == primary
            for extra in extras:
                assert extra not in item["additional"]
                item["additional"].append(extra)
            report[key] = dict(primary=primary, primaryPDF=pages[primary]["pdf"],
                               added=extras, addedPDF=[pages[x]["pdf"] for x in extras])
        assert expected == right
        with closing(sqlite3.connect(a.as_uri() + '?mode=ro', uri=True)) as fa, \
                closing(sqlite3.connect(b.as_uri() + '?mode=ro', uri=True)) as fb:
            db = db_report(fa, fb, m["files"], n["files"], changed)
        return dict(before=old, after=new, files=files, volumes=volumes, sqlite=db,
                    totalFiles=len(m["files"]), totalVolumes=len(m["payload"]),
                    binariesIdentical=len(m["binaries"]), assets=len(assets),
                    movedReferences=0, supplementalPages=report,
                    offlineShell=[x["files"]["data/stage.html"] for x in (m,n)],
                    models=m["files"]["data/models.json"],
                    glbUnchanged=sum(x.endswith(".glb") for x in m["files"]),
                    moviesUnchanged=sum(x.endswith(".mp4") for x in m["files"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--out", type=Path, default=Path("work/references/delta.json"))
    historic = parser.add_mutually_exclusive_group()
    historic.add_argument("--r3", action="store_true", help="compare to the earlier three-page patch")
    historic.add_argument("--r4", action="store_true", help="compare to the intermediate version before native mesh inspection")
    historic.add_argument("--r5", action="store_true", help="compare to the edition before adapting the inspector layout and guides")
    args = parser.parse_args()
    result = verify(args)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding='utf-8')
    print(result["before"][:10], result["after"][:10], len(result["files"]),
          "changed files", len(result["sqlite"]), "tables checked")
