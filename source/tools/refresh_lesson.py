"""Rebuild only the 7 offline web companions in the distributed polarity sample.

After examples/polarity/{kit,bundle}.py, run from the source root. Copies of
the PPTX, the input plan, the note and the video must remain byte-identical.
No user presentations or personal directories are searched. This is a
regression tool for this exact teacher sample, not a generic zip transformer.
"""
from pathlib import Path
from zipfile import ZipFile
from tempfile import NamedTemporaryFile
import argparse, hashlib, json, copy


def sha(data):
    return hashlib.sha256(data).hexdigest()


def unwrap(raw):
    a = raw.index(b'id="visual-data"')
    b = raw.index(b'>', a) + 1
    c = raw.index(b'</script>', b)
    return json.loads(raw[b:c])


expected = {
    "V01.html": "lab/mol/H2O/CO2", "V02.html": "lab/mol/CH4",
    "V03.html": "lab/mol/CH4/NH3", "V04.html": "lab/mol/H2O/NH3",
    "V05.html": "lab/mol/CCl4", "V09.html": "explore/x4-vectors",
    "V10.html": "explore/x4-pairs",
}
fixed = {"分子的空间结构与极性.pptx", "上课前请读.txt", "教案原文.docx", "甲烷旋转.mp4"}


def replace(source, batch, dest):
    report = {"input": sha(source.read_bytes()), "retained": {}, "components": {}}
    with ZipFile(source) as zin, ZipFile(dest, "w") as zout:
        assert len(zin.namelist()) == len(expected)+len(fixed)
        assert set(zin.namelist()) == set(expected) | fixed
        for item in zin.infolist():
            name = item.filename
            raw = zin.read(item)
            if name in expected:
                html = (batch / name).read_bytes()
                left, right = unwrap(raw), unwrap(html)
                assert left['asset']['id'] == right['asset']['id'] == expected[name]
                legacy = False
                if left != right and name in {"V01.html", "V03.html", "V04.html"}:
                    # Paired models gained MP4 export after the first example.
                    assert left["asset"]["formats"] == ["html", "png", "glb", "json"]
                    left["asset"]["formats"].append("mp4")
                    legacy = True
                assert left == right, name
                report["components"][name] = dict(
                    id=expected[name], before=sha(raw), after=sha(html),
                    addedFormat="mp4" if legacy else None)
                raw = html
            else:
                report["retained"][name] = sha(raw)
            zout.writestr(copy.copy(item), raw)
    with ZipFile(dest) as zout:
        assert zout.testzip() is None
        for name, digest in report["retained"].items():
            assert sha(zout.read(name)) == digest
        for name in expected:
            assert zout.read(name) == (batch / name).read_bytes()
    report["output"] = sha(dest.read_bytes())
    return report


def store(where, data):
    where.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=where.parent, delete=False) as f:
        f.write(data)
    Path(f.name).replace(where)


if __name__ == "__main__":
    cmd = argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--kit", type=Path, default=Path("work/lesson-demo"))
    cmd.add_argument("--sync", action="store_true", help="also update pack/examples and dist/examples")
    opts = cmd.parse_args()
    batch = Path((opts.kit / "batch.txt").read_text().strip()).resolve()
    assert batch.is_relative_to((opts.kit / "profile").resolve())
    live = Path("output/Polarity-Live.html").read_bytes()
    exp = json.loads((opts.kit / "live-manifest.json").read_bytes())
    assert exp["sha256"] == sha(live)
    output = Path("output/Polarity-PowerPoint.zip")
    with NamedTemporaryFile(dir=output.parent, delete=False) as f:
        tmp = Path(f.name)
    try:
        result = replace(Path("dist/examples/powerpoint.zip"), batch, tmp)
        tmp.replace(output)
    finally:
        tmp.unlink(missing_ok=True)
    if opts.sync:
        for root in ("pack/examples", "dist/examples"):
            store(Path(root, "polarity.html"), live)
            store(Path(root, "powerpoint.zip"), output.read_bytes())
    result["live"] = sha(live)
    store(opts.kit / "lesson-refresh.json", (json.dumps(result, ensure_ascii=False, indent=2)+"\n").encode())
    print(len(result["retained"]), "preserved and", len(result["components"]), "web files checked", result["output"])
