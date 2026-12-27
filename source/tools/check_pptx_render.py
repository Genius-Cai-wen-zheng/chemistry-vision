"""Check test decks from check_pptx.py with Microsoft Open XML SDK and LibreOffice.

This QA helper only accepts local artifacts inside work/pptxqa. The app itself
does not depend on Python, the SDK or LibreOffice.
"""
import argparse
import io
import json
import os
import re
import subprocess
import zipfile
from pathlib import Path

import pymupdf as fitz
from PIL import Image, ImageChops, ImageStat

from check_pptx import WORK, xml


def run_sdk(folder, files, results):
    dotnet = Path(os.environ.get('CHEM_DOTNET_ROOT',WORK/'bin'/'dotnet'))
    dll = WORK/"checks"/"bin"/"Debug"/"net8.0"/"sdk.dll"
    env = dict(os.environ, DOTNET_ROOT=str(dotnet), DOTNET_CLI_HOME=str(WORK/"dot-home"),
               NUGET_PACKAGES=str(WORK/"nuget"), DOTNET_CLI_TELEMETRY_OPTOUT="1",
               DOTNET_NOLOGO="1", TMPDIR=str(WORK/"tmp"))
    if not dll.exists() or (WORK/"checks"/"Program.cs").stat().st_mtime > dll.stat().st_mtime:
        subprocess.run([dotnet/"dotnet","build","--no-restore",WORK/"checks"/"sdk.csproj","--nologo"],
                       cwd=WORK,env=env,check=True)
    log = folder/"sdk.log"
    with log.open("w") as out:
        for i in range(0,len(files),24):
            subprocess.run([dotnet/"dotnet",dll,*files[i:i+24]],cwd=WORK,env=env,
                           stdout=out,stderr=subprocess.STDOUT,check=True)
    modes = {}
    raw = {}
    for line in log.read_text().splitlines():
        m = re.match(r"File=(.+) fmt=(\S+) slides=(\d+) model3d=(\d+) png=(\d+) media=(\d+) svg=(\d+) errors=(\d+)$",line)
        assert m and int(m[8])==0, line
        file,fmt=Path(m[1]),m[2]
        modes[fmt]=modes.get(fmt,0)+1
        if fmt=="Raw":
            raw[file]={"glb":int(m[4]),"mp4":int(m[6]),"svg":int(m[7])}
    assert len(modes)==5 and set(modes.values()) == {len(files)},modes
    for item in results:
        actual=raw[Path(item["artifact"])]
        for kind,count in actual.items():
            wanted=sum(p["filename"].endswith("."+kind) for p in item["placements"])
            assert count==wanted, (item["artifact"],kind,count,wanted)
    print("Open XML SDK",modes,"all typed relationships and validators passed",flush=True)


def convert(folder, files, suffix):
    target=folder/"render"
    target.mkdir(exist_ok=True)
    profile=(folder/"lo-qa").as_uri()
    with (folder/("libreoffice-"+suffix+".log")).open("w") as out:
        for i in range(0,len(files),16):
            subprocess.run(["soffice","--headless","-env:UserInstallation="+profile,
                            "--convert-to",suffix,"--outdir",target,*files[i:i+16]],
                           stdout=out,stderr=subprocess.STDOUT,check=True)
    result = [target/f.with_suffix("."+suffix).name for f in files]
    for f,source in zip(result,files):
        assert f.exists() and f.stat().st_mtime >= source.stat().st_mtime, f
    return result


def pixels(page, scale=.75):
    pix=page.get_pixmap(matrix=fitz.Matrix(scale,scale),colorspace=fitz.csRGB,alpha=False)
    return Image.frombytes("RGB",(pix.width,pix.height),pix.samples)


def render(folder,template,results):
    source = [Path(x["artifact"]) for x in results]
    baseline,*converted=convert(folder,[template,*source],"pdf")
    with fitz.open(baseline) as doc:
        pages=[pixels(p) for p in doc]
    checks=[]
    for item,file in zip(results,converted,strict=True):
        meta=item["result"]
        sx,sy=meta["slideSizeEMU"]
        with fitz.open(file) as doc:
            assert len(doc)==len(pages)
            images={}
            for placement, inserted in zip(item["placements"],meta["inserted"],strict=True):
                num=placement["slide"]
                if num not in images:
                    images[num]=pixels(doc[num-1])
                canvas=images[num]
                x,y,w,h=inserted["frameEMU"]
                area=(round(x*canvas.width/sx),round(y*canvas.height/sy),
                      round((x+w)*canvas.width/sx),round((y+h)*canvas.height/sy))
                part=canvas.crop(area)
                base=pages[num-1].crop(area)
                diff=ImageChops.difference(part,base).convert("L")
                changed=sum(diff.histogram()[12:])/(part.width*part.height)
                assert changed>.001, (file,num,placement,"blank")
                p=Path(item["artifact"]).parent/placement["filename"]
                check=dict(deck=file.name,page=num,name=p.name,changedFraction=changed)
                if p.suffix==".glb":
                    src=Image.open(p.with_suffix(".png")).convert("RGBA")
                    src=src.resize(base.size,Image.Resampling.LANCZOS)
                    base.paste(src,(0,0),src)
                    mean=sum(ImageStat.Stat(ImageChops.difference(part,base)).mean)/3
                    check["meanAbsError"]=mean
                    assert mean<15,(p,mean)
                checks.append(check)
    (folder/"render.json").write_text(json.dumps(checks,indent=2,ensure_ascii=False))
    errors=[c["meanAbsError"] for c in checks if "meanAbsError" in c]
    print("LibreOffice",len(converted),"decks,",len(checks),"visible placements,",
          len(errors),"fallback previews, max RGB error",round(max(errors,default=0),3),flush=True)


def effects(folder, item):
    source=Path(item["artifact"])
    odp, = convert(folder,[source],"odp")
    with zipfile.ZipFile(odp) as z:
        doc=xml(z.read("content.xml"))
    shows=doc.xpath('//*[local-name()="set" and @*[local-name()="attributeName"]="visibility" and @*[local-name()="to"]="visible"]')
    links=doc.xpath('//*[local-name()="event-listener"]/@*[local-name()="href"]')
    goto=[s for s in links if s.startswith("#")]
    wanted=len(item["jumps"])+sum(bool(i.get("jumpToSlide")) for i in item["placements"])
    assert len(goto)==wanted, (goto,wanted)
    assert len(shows)==sum(bool(i.get("revealOnClick")) for i in item["placements"])
    # Impress 26.8 may use an internal slide filename's digits instead of
    # the presentation ordinal. Each target's actual OPC path was checked
    # independently on the PPTX and the caller must receive a warning.
    print("Impress imported",len(shows),"appear effects and",len(goto),
          "internal links. Imported ODP paths",goto,flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--all-render",action="store_true")
    parser.add_argument("--skip-sdk",action="store_true")
    args=parser.parse_args()
    folder=args.folder.resolve(strict=True)
    assert folder.is_relative_to(WORK.resolve())
    results=json.loads((folder/"checks.json").read_bytes())
    template=next(folder.glob("*/教案/老师 课件.pptx"))
    files=[template]+[Path(r["artifact"]) for r in results]
    for path in files:
        assert path.resolve(strict=True).is_relative_to(folder) and path.suffix==".pptx"
    if not args.skip_sdk:
        run_sdk(folder,files,results)
    render(folder,template,results if args.all_render else results[:4])
    effects(folder,results[0])


if __name__=="__main__":
    main()
