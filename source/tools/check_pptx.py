"""End-to-end local check of the MCP insertion tool, using a disposable copy of a test deck.

Run from the project root after building the command-line app. The input should be
a trusted ordinary test .pptx of at least six slides. Everything produced here
stays under work/pptxqa. The script is never part of the installed app.
"""
import argparse
import asyncio
import io
import json
import os
import posixpath
import shutil
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path, PureWindowsPath

from lxml import etree as ET
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from PIL import Image

BASE = Path(__file__).resolve().parents[1]
WORK = BASE / "work" / "pptxqa"
NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "am3d": "http://schemas.microsoft.com/office/drawing/2017/model3d",
    "p14": "http://schemas.microsoft.com/office/powerpoint/2010/main",
    "asvg": "http://schemas.microsoft.com/office/drawing/2016/SVG/main",
}
R = "{" + NS["r"] + "}"
P = "{" + NS["p"] + "}"
MODEL_REL = "http://schemas.microsoft.com/office/2017/06/relationships/model3d"
VIDEO_REL = "http://schemas.microsoft.com/office/2007/relationships/media"


def xml(data):
    return ET.fromstring(data, ET.XMLParser(no_network=True, resolve_entities=False))


def relfile(part):
    return posixpath.join(posixpath.dirname(part), "_rels", posixpath.basename(part) + ".rels")


def relations(z, part):
    result = {}
    for r in xml(z.read(relfile(part))):
        assert r.get("Id") not in result
        target = r.get("Target")
        if r.get("TargetMode") != "External":
            target = posixpath.normpath(posixpath.join(posixpath.dirname(part), target)).lstrip("/")
            assert target in z.namelist(), target
        result[r.get("Id")] = (r.get("Type"), target)
    return result


def slides(z):
    part = "ppt/presentation.xml"
    doc = xml(z.read(part))
    links = relations(z, part)
    return [links[s.get(R+"id")][1] for s in doc.find("p:sldIdLst", NS)]


def make_fixture(src, dst):
    # Use the original master, layouts, theme, notes and media. Only the
    # disposable test copy gets an empty canvas for isolated render checks.
    with zipfile.ZipFile(src) as input_zip, zipfile.ZipFile(dst, "x", zipfile.ZIP_DEFLATED) as out:
        order = slides(input_zip)
        assert len(order) >= 6
        for part in input_zip.namelist():
            raw = input_zip.read(part)
            if part == "ppt/presentation.xml":
                doc = xml(raw)
                ids = doc.find("p:sldIdLst", NS)
                notes = doc.find("p:notesMasterIdLst", NS)
                if notes is not None and doc.index(notes) > doc.index(ids):
                    # The old PptxGenJS sample writes these lists in reverse order.
                    doc.remove(notes)
                    doc.insert(doc.index(ids), notes)
                # Deliberately move a slide away from lexical part order.
                ids.insert(1, ids[-1])
                raw = ET.tostring(doc, encoding="UTF-8", xml_declaration=True)
            elif part in order:
                doc = xml(raw)
                tree = doc.find("p:cSld/p:spTree", NS)
                button = False
                for s in list(tree):
                    if (part == order[0] and not button and s.tag == P+"sp" and
                            s.find(".//a:t",NS) is not None and s.find(".//p:ph",NS) is None and
                            s.find(".//a:hlinkClick",NS) is None):
                        s.find("p:nvSpPr/p:cNvPr",NS).set("name","教师跳页对象")
                        button = True
                        continue
                    if s.tag not in {P+"nvGrpSpPr", P+"grpSpPr", P+"extLst"}:
                        tree.remove(s)
                assert part != order[0] or button, "First slide requires an independent text shape"
                for s in list(doc):
                    if s.tag in {P+"timing", P+"transition"}:
                        doc.remove(s)
                raw = ET.tostring(doc, encoding="UTF-8", xml_declaration=True)
            out.writestr(part, raw)
    return len(order)


def projection(glb, model, png, frame):
    """Independent matrix/alpha check of native pose against the exported PNG."""
    assert glb[:4] == b"glTF"
    scene = json.loads(glb[20:20+struct.unpack_from("<I", glb, 12)[0]])
    x, y, z, w = scene["nodes"][0]["rotation"]
    rows = ((1-2*y*y-2*z*z, 2*x*y-2*z*w, 2*x*z+2*y*w),
            (2*x*y+2*z*w, 1-2*x*x-2*z*z, 2*y*z-2*x*w))
    trans = model.find("am3d:trans", NS)
    scale = trans.find("am3d:meterPerModelUnit", NS)
    meter = int(scale.get("n"))/int(scale.get("d"))
    offset = trans.find("am3d:preTrans", NS)
    viewport = int(model.find("am3d:objViewport", NS).get("viewportSz"))
    sz = model.find("am3d:camera/am3d:orthographic/am3d:sz", NS)
    pixels = max(png.size)*int(sz.get("d"))/int(sz.get("n"))
    assert viewport == max(frame[2:]) and png.getbands()[-1] == "A"
    bounds = [[], []]
    for node in scene["nodes"][1:]:
        if not scene["meshes"][node["mesh"]]["name"].startswith("sphere"):
            continue
        radius = node["scale"][0]*meter*pixels
        for i, row in enumerate(rows):
            coord = sum(a*b for a, b in zip(row, node["translation"]))
            shift = int(offset.get(("dx", "dy")[i]))/36000000
            center = png.size[i]/2 + (1-2*i)*(coord*meter + shift)*pixels
            bounds[i].extend((center-radius, center+radius))
    predicted = (min(bounds[0]), min(bounds[1]), max(bounds[0]), max(bounds[1]))
    actual = png.getchannel("A").getbbox()
    delta = max(abs(a-b) for a, b in zip(actual, predicted))
    assert delta < 4, (predicted, actual)
    return delta


def read_frame(elem):
    off, ext = elem.find("a:off", NS), elem.find("a:ext", NS)
    return [int(off.get(k)) for k in ("x", "y")] + [int(ext.get(k)) for k in ("cx", "cy")]


def check_output(template, out, data, request, jumps):
    deltas = []
    with zipfile.ZipFile(template) as original, zipfile.ZipFile(out) as z:
        assert z.testzip() is None and len(set(z.namelist())) == len(z.namelist())
        order = slides(z)
        assert order == slides(original) and len(order) == data["slides"]
        editable = {order[i["slide"]-1] for i in request+jumps}
        editable |= {relfile(p) for p in editable} | {"[Content_Types].xml"}
        for p in original.namelist():
            if p not in editable:
                assert original.read(p) == z.read(p), f"Modified {p}"
        types = xml(z.read("[Content_Types].xml"))
        overrides = {t.get("PartName", "").lstrip("/"):t.get("ContentType") for t in types}
        defaults = {t.get("Extension"):t.get("ContentType") for t in types}
        def check_jump(elem, goal, links):
            click = elem.find("a:hlinkClick",NS)
            assert click.get("action") == "ppaction://hlinksldjump"
            assert links[click.get(R+"id")] == (NS["r"]+"/slide",order[goal-1])
        for jump, result in zip(jumps, data.get("linked",[]),strict=True):
            part=order[jump["slide"]-1]
            old=xml(original.read(part))
            page=xml(z.read(part))
            shape=page.xpath("//p:cNvPr[@name=$name]",name=jump["shapeName"],namespaces=NS)[0]
            assert int(shape.get("id")) == result["shapeId"]
            check_jump(shape,jump["jumpToSlide"],relations(z,part))
            assert old.xpath("//a:t/text()",namespaces=NS)==page.xpath("//a:t/text()",namespaces=NS)
        for page_num in {p["slide"] for p in request if p.get("revealOnClick")}:
            page=xml(z.read(order[page_num-1]))
            group=[str(p["shapeId"]) for p in data["inserted"] if p["slide"]==page_num and p.get("revealOnClick")]
            assert page.xpath("//p:seq//p:cTn[@nodeType='clickEffect']//p:spTgt/@spid",namespaces=NS)==group
            ids=page.xpath("//p:cTn/@id",namespaces=NS)
            assert len(ids)==len(set(ids))
        for pos, result in zip(request, data["inserted"], strict=True):
            file, part = pos["filename"], order[pos["slide"]-1]
            assert file == result["filename"] and pos["slide"] == result["slide"]
            links, page = relations(z, part), xml(z.read(part))
            ident = str(result["shapeId"])
            nodes = page.xpath("//p:cNvPr[@id=$key]", key=ident, namespaces=NS)
            assert len(nodes) == (2 if file.endswith((".glb",".mp4")) else 1)
            nv = nodes[-1]
            if pos.get("jumpToSlide"):
                check_jump(nv,pos["jumpToSlide"],links)
            if "alt" in pos:
                assert nv.get("descr") == pos["alt"]
            pic = nv.getparent().getparent()
            assert pic.tag == P+"pic" and pic.find("p:blipFill/a:srcRect", NS) is None
            frame = read_frame(pic.find("p:spPr/a:xfrm", NS))
            assert frame == result["frameEMU"]
            poster = pic.find("p:blipFill/a:blip", NS).get(R+"embed")
            kind, path = links[poster]
            assert kind == NS["r"]+"/image" and path.endswith(".png")
            raw = z.read(path)
            preview = Image.open(io.BytesIO(raw))
            preview.load()
            if not file.endswith(".mp4"):
                sibling = out.parent / Path(file).with_suffix(".png")
                if sibling.exists():
                    assert raw == sibling.read_bytes()
            dims = data["slideSizeEMU"]
            for axis, key in enumerate(("left","top")):
                start = pos.get(key,0)*dims[axis]/1000
                size = pos[("width","height")[axis]]*dims[axis]/1000
                assert frame[axis+2] <= size+1
                assert abs(frame[axis]+frame[axis+2]/2-start-size/2) < 2
            ratio = (frame[2]*preview.height)/(frame[3]*preview.width)
            assert abs(ratio-1) < .001, (file, ratio)
            if file.endswith(".glb"):
                real = nodes[0].getparent().getparent()
                assert real.tag == P+"graphicFrame"
                assert real.getparent().get("Requires") == "am3d"
                assert read_frame(real.find("p:xfrm",NS)) == frame
                model = real.find("a:graphic/a:graphicData/am3d:model3d", NS)
                assert model.find("am3d:raster/am3d:blip", NS).get(R+"embed") == poster
                kind, target = links[model.get(R+"embed")]
                assert kind == MODEL_REL and overrides.get(target, defaults.get("glb")) == "model/gltf-binary"
                payload = z.read(target)
                assert payload == (out.parent/file).read_bytes()
                delta = projection(payload, model, preview, frame)
                deltas.append(delta)
            elif file.endswith(".html"):
                link = nv.find("a:hlinkClick",NS)
                assert links[link.get(R+"id")] == (NS["r"]+"/hyperlink",file)
            elif file.endswith(".svg"):
                rel = pic.find(".//asvg:svgBlip",NS).get(R+"embed")
                k,target=links[rel]
                assert k==NS["r"]+"/image" and overrides.get(target,defaults.get("svg"))=="image/svg+xml"
                assert z.read(target)==(out.parent/file).read_bytes()
            elif file.endswith(".mp4"):
                nv=nodes[0]
                pic=nv.getparent().getparent()
                assert read_frame(pic.find("p:spPr/a:xfrm", NS))==frame
                assert pic.find("p:blipFill/a:blip",NS).get(R+"embed")==poster
                assert nv.find("a:hlinkClick",NS).get("action") == "ppaction://media"
                k, target = links[pic.find(".//p14:media", NS).get(R+"embed")]
                assert k == VIDEO_REL
                assert links[pic.find(".//a:videoFile", NS).get(R+"link")] == (NS["r"]+"/video",target)
                assert z.read(target) == (out.parent/file).read_bytes()
                assert page.xpath("//p:video//p:spTgt[@spid=$key]", key=ident, namespaces=NS)
    return deltas

def setup(root, args):
    app = BASE/"dist"
    for d in ["data","pages","books"]:
        # The temporary copy of data/ may get a synthetic video for a test.
        def copy_input(src,dst):
            if Path(src).name=="library.json":
                return shutil.copy2(src,dst)
            try:
                return os.link(src,dst)
            except OSError:
                return shutil.copy2(src,dst)
        shutil.copytree(app/d,root/d,copy_function=copy_input)
    (root/"教案").mkdir()
    template = root/"教案"/"老师 课件.pptx"
    count = make_fixture(args.template, template)
    index = root/"data"/"library.json"
    lib = json.loads(index.read_bytes())
    videos = [a for a in lib["assets"] if "mp4" in a["formats"] and
              a["id"] not in ("lab/mol/H2O/CO2","lab/solid/NaCl","demos/ph")]
    if videos:
        clip = videos[0]["id"]
        print("Testing exported movie", clip)
    else:
        sample = next(a for a in lib["assets"] if a["id"]=="lab/mol/NH3")
        clip = sample["id"]
        sample["formats"].append("mp4")
        index.write_text(json.dumps(lib,ensure_ascii=False))
        dest = root/"data"/"media"/(sample["key"]+".mp4")
        subprocess.run(["ffmpeg","-nostdin","-n","-v","error","-f","lavfi","-i",
                        "testsrc2=s=640x360:r=12:d=1","-c:v","libx264","-pix_fmt",
                        "yuv420p","-movflags","+faststart","-an",str(dest)],check=True)
        print("Testing synthetic 640×360 H.264 clip")
    if args.wine:
        exe = root/"chemview.exe"
        shutil.copyfile(args.server,exe)
        cmd = StdioServerParameters(command=shutil.which("wine64"),args=[str(exe),"mcp"],env=dict(os.environ))
    else:
        cmd = StdioServerParameters(command=str(args.server),args=["--root",str(root),"mcp"],env=dict(os.environ))
    return cmd, template, count, clip, lib["assets"]


async def test(args):
    WORK.mkdir(parents=True, exist_ok=True)
    dest = Path(tempfile.mkdtemp(prefix="wine-" if args.wine else "native-",dir=WORK))
    print("Artifacts", dest, flush=True)
    root = dest/"化学测试 程序"
    cmd, template, slides_count, clip, assets = setup(root,args)
    source = template.read_bytes()
    summary = []
    async with stdio_client(cmd) as streams:
        async with ClientSession(*streams) as session:
            await session.initialize()
            tools = {t.name:t.inputSchema for t in (await session.list_tools()).tools}
            schema = tools["insert_pptx"]
            assert set(schema["required"]) == {"template","batch"}
            (dest/"schema.json").write_text(json.dumps(schema,indent=2,ensure_ascii=False))

            async def call(action, fail=False, **kw):
                response = await session.call_tool(action,kw)
                text = response.content[0].text
                assert bool(response.isError) == fail, (action, text[:400])
                if not fail:
                    return json.loads(text)

            async def insert(batch, name, placements, jumps=None):
                kw = dict(batch=batch["folder"],template=template.name,output=name)
                if placements:
                    kw["placements"]=placements
                if jumps:
                    kw["jumps"]=jumps
                result = await call("insert_pptx",**kw)
                assert template.read_bytes()==source
                batch_name = PureWindowsPath(batch["folder"]).name
                path = root/"备课素材"/batch_name/name
                assert PureWindowsPath(result["path"]).name==name and path.is_file()
                deltas = check_output(template,path,result,placements,jumps or [])
                summary.append(dict(result=result,placements=placements,jumps=jumps or [],projectionDelta=deltas,artifact=str(path)))
                print(name,len(placements),"items",len(deltas),"native GLB",
                      "worst projection",round(max(deltas,default=0),2),"px",flush=True)
                (dest/"checks.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False))
                return kw,path

            batch = await call("export_materials",title="结构与极性",figures=["B4-P57#1"],
                               visuals=["lab/mol/H2O/CO2","lab/solid/NaCl",clip,"demos/ph"])
            placements = [dict(filename="V01-1.glb",slide=1,left=30,top=70,width=410,height=860,alt='H₂O & <极性>'),
                          dict(filename="V01-2.glb",slide=1,left=490,top=70,width=480,height=860),
                          dict(filename="V02.glb",slide=2,left=160,top=40,width=680,height=920),
                          dict(filename="F-B4-P57-1.png",slide=3,left=90,top=80,width=820,height=840),
                          dict(filename="V01.html",slide=4,left=50,top=40,width=900,height=920),
                          dict(filename="V03.mp4",slide=5,left=50,top=60,width=900,height=880),
                          dict(filename="V01-1.png",slide=6,left=20,top=90,width=300,height=820),
                          dict(filename="V04.svg",slide=6,left=350,top=80,width=620,height=840)]
            placements[3]["jumpToSlide"]=1
            placements[6]["revealOnClick"]=placements[7]["revealOnClick"]=True
            placements[7]["jumpToSlide"]=2
            jumps=[dict(slide=1,shapeName="教师跳页对象",jumpToSlide=3)]
            request,path = await insert(batch,"课堂 校验.pptx",placements,jumps)
            assert any("LibreOffice" in s for s in summary[-1]["result"].get("warnings",[]))
            await insert(batch,"仅跳转.pptx",[],jumps)
            original = path.read_bytes()
            await call("insert_pptx",fail=True,**request)
            assert path.read_bytes() == original
            await call("insert_pptx",fail=True,**(request|{"batch":"../"+path.parent.name,"output":"越界.pptx"}))
            await call("insert_pptx",fail=True,**(request|{"template":"../"+template.name,"output":"不安全.pptx"}))
            await call("insert_pptx",fail=True,batch=path.parent.name,template=path.name,placements=[placements[-1]])
            next_result=await call("insert_pptx",batch=path.parent.name,template=path.name,placements=[placements[0]])
            assert PureWindowsPath(next_result["path"]).name!=path.name
            assert path.read_bytes()==original
            def grid(files):
                return [dict(filename=name,slide=i//4+1,width=480,height=480,
                             left=10+500*(i%2),top=10+500*((i//2)%2))
                        for i,name in enumerate(files)]
            step_assets=[a for a in assets if a.get("stepCount")]
            first=next((a for a in step_assets if "svg" in a["formats"] and a["stepCount"]>=4),None)
            if first:
                example=next((a for a in step_assets if a["id"]=="explore/x4-pairs"),first)
                nums=[4,3,1]
                batch=await call("export_materials",title="指定步骤",visuals=[example["id"]],visualFormats=["png"],
                                 stepSelection=[{"id":example["id"],"numbers":nums}])
                steps=batch["materials"][0]["steps"]
                assert [s["id"] for s in steps]==[f'{example["id"]}@{n}' for n in nums]
                group=grid([s["files"]["svg" if i!=1 else "png"] for i,s in enumerate(steps)])
                for p in group:
                    p["revealOnClick"]=True
                await insert(batch,"分步校验.pptx",group)
            batch=await call("export_materials",title="独立矢量",visuals=["demos/ph"],visualFormats=["svg"])
            await insert(batch,"矢量校验.pptx",grid(["V01.svg"]))
            size=min(24,slides_count*4)
            for kind,enabled in (("glb",args.all_models),("svg",args.all_vectors),("mp4",args.all_videos)):
                if not enabled:
                    continue
                ids=[a["id"] for a in assets if kind in a["formats"] and not (kind=="glb" and a.get("parts"))]
                for start in range(0,len(ids),size):
                    group=ids[start:start+size]
                    batch=await call("export_materials",title=kind+"批量",visuals=group,visualFormats=[kind,"png"])
                    placements=grid([item["files"][kind] for item in batch["materials"]])
                    assert len(placements)==len(group)
                    await insert(batch,f"{kind}-{start+1:03}.pptx",placements)
            if args.all_steps:
                start=total=0
                while start<len(step_assets):
                    group=[]
                    count=0
                    while start<len(step_assets) and len(group)<16 and count+step_assets[start]["stepCount"]<=200:
                        group.append(step_assets[start]["id"])
                        count+=step_assets[start]["stepCount"]
                        start+=1
                    assert group
                    groups=await call("export_materials",title="全步骤",visuals=group,visualFormats=["steps"])
                    items=[s for m in groups["materials"] for s in m["steps"]]
                    assert len(items)==count
                    for off in range(0,len(items),size):
                        placements=grid([s["files"].get("svg",s["files"]["png"]) for s in items[off:off+size]])
                        for pos in placements:
                            pos["revealOnClick"]=True
                        await insert(groups,f"steps-{total+1:04}.pptx",placements)
                        total+=len(placements)
                assert total==sum(a["stepCount"] for a in step_assets)
    print("MCP insertion checks passed",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template",type=Path,required=True)
    parser.add_argument("--server",type=Path,required=True)
    parser.add_argument("--wine",action="store_true")
    parser.add_argument("--all-models",action="store_true")
    parser.add_argument("--all-vectors",action="store_true")
    parser.add_argument("--all-steps",action="store_true")
    parser.add_argument("--all-videos",action="store_true")
    asyncio.run(test(parser.parse_args()))
