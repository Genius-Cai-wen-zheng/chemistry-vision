"""Create isolated compact-HTML fixtures using the real, locally built authoring command."""
import asyncio,json,os,shutil,tempfile
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from evidence import DIST,SRC,BASE,Evidence,read,dump,sha,cmdline
from checks import require

TARGETS=['lab/mol/H2O','lab/mol/CH4','lab/mol/C6H6','lab/mol/H2O/NH3','lab/solid/graphite','lab/solid/ice-Ih','lab/cloud/2p_z','demos/organic/56','lab/solid/quartz','lab/solid/SO3-ion','lab/mol/hexene3Z/hexene3E','lab/mol/artemether']
from evidence import HOST as BINARY
async def export(root,out):
    for folder in ('data','books','pages','previews'):(root/folder).symlink_to(DIST/folder,target_is_directory=True)
    for f in ('app.js','app.css','index.html'):shutil.copyfile(DIST/f,root/f)
    for path in ('个人资料','题库','教案'):(root/path).mkdir()
    cmd=StdioServerParameters(command=str(BINARY),args=['--root',str(root),'mcp'],env=dict(os.environ,GOMAXPROCS='2'))
    async with stdio_client(cmd)as pipes:
        async with ClientSession(*pipes)as api:
            info=await api.initialize()
            res=await api.call_tool('export_materials',dict(title='精简三维独立复核',visuals=TARGETS,visualFormats=['html']))
            if res.isError:raise ValueError(res.content[0].text[:350])
            manifest=json.loads(res.content[0].text)
            folder=root/'备课素材'/Path(manifest['folder'].replace(chr(92),'/')).name
            shutil.copyfile(folder/'materials.json',out/'materials.json')
            items=read(out/'materials.json')['materials']
            require([m['id']for m in items]==TARGETS,'导出顺序不同')
            for item in items:
                file=item['files']['html']
                shutil.copyfile(folder/file,out/file)
            return dict(name=info.serverInfo.name,serverVersion=info.serverInfo.version)
def run(o):
    base=DIST/'data';lib=base/'library.json'
    e=Evidence('inline-export',o.out,[BINARY,base/'stage.html',lib,base/'models.json',SRC/'stage.js',SRC/'inline3d.js'])
    out=e.out/e.name;out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=e.out)as temp:e.data.update(asyncio.run(export(Path(temp),out)))
    assets={a['id']:a for a in read(lib)['assets']}
    for i,m in enumerate(read(out/'materials.json')['materials'],1):
        k=m['id'];a=assets[k];name=m['files']['html'];f=out/name
        d=dict(file=name,size=f.stat().st_size,sha256=sha(f),source=m['source'],manifest=sha(out/'materials.json'))
        ok=d['size']>10000 and d['source']==a['source'] and name==f'V{i:02}.html'
        e.record(k,'导出独立 HTML，序号与教材页可定位，甲烷固定为本批 V02.html。',d,ok,'P0',
            '通过本机 export_materials 按 TARGETS 选取指定项，仅导出 HTML。')
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
