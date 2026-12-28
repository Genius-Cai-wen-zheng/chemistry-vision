"""Small offline selection of real exports. Build from a verified source checkout.

Use model_pack.py, then this script. No private user directory, external assets,
custom support server, or copied student data are included. The 3D objects and
sample lesson remain the same files as the ones served by the product.
"""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from tools.session import chem
from tools.personalqa import prepare

root=Path(__file__).resolve().parents[1]
build=root/'work/classroom-pack'
output=root/'output'
products=root/'dist/examples'
target=output/'ChemistryVision-Classroom.zip'
title='00-打开化学视界.html'
chosen=[
 ('demos/ions','01-氯化银沉淀.html','必修一','混合两种溶液，观察哪些离子形成沉淀。','FlaskConical'),
 ('demos/organic/2','02-乙醇氧化.html','必修二','找到羟基，比较氧化前后的局部结构。','Atom'),
 ('demos/motion','03-分子碰撞.html','选必 1','改变入射条件，观察断键、成键与散射。','Move3d'),
 ('demos/ph','04-强酸强碱滴定.html','选必 1','调节滴入体积，寻找曲线的突跃区间。','ChartSpline'),
 ('lab/mol/H2O/NH3',None,'选必 2','分别测量 H—O—H 与 H—N—H 键角。','Ruler'),
 ('demos/organic/56','06-溴乙烷消去.html','选必 3','对照试剂与反应条件，判断烯烃的生成。','FlaskRound')
]
guide="""化学视界　随堂包

1. 先在资源管理器中「全部解压」。双击「00-打开化学视界.html」。
   适用较新的 Edge、Chrome 或 Firefox。授课无需联网或登录，也不要求学生使用手机。
2. 直接用网页讲课，可打开「课件/互动课件.html」。触摸模型操作，关闭标签页或返回入口。
   用 PowerPoint 时，在「课件」中双击「分子的空间结构与极性.pptx」。
   保持 PPTX、V01 等网页在同一个目录，不要单独发送 PPTX。
   学校限制外部链接时，请直接打开「课件」中的配套网页。无需更改安全策略。
3. 「三维」内是完整模型库和 GLB 文件。点「三维模型库」即可保存新的模型组合。
   点「保存与取材 → 查看网格」，直接看三维表面。点「核对 PPTX 或 GLB」可读本包的课件。
   选「分子的空间结构与极性.pptx」，可在第 1、4、5、6、11 页找到共 7 个库内原件。
   也可在水分子上点「测量」，依次选氢、氧、氢，比较正视与侧视的遮挡和空间角。
   「演示」内的单项网页由完整版通过 MCP 导出。需要完整教材和原图时请安装完整版。
   切换到文件没附原图的其他主题时，带「定位」的入口提示您到教材或完整版查看。
4. 请在进入教室后先按照「到校检查.pdf」试机。浏览器或放映软件的限制依电脑而异。
   须实测触屏、放映、断网启动和教室后排辨读。本包未在学校希沃真机验收。

仅在教材授权的教学用途内使用。勿公开上传。来源、坐标和许可见模型库与各项说明。
"""

agent="""# 化学视界随堂包

这是化学视界的便携教学选集。默认保留所有原文件，按教师的风格和教学思路制作新副本。

- 先读 `课堂索引.json` 的资源编号和文件路径。分组教学材料在 `课件`，含 12 页可离线播放的互动 HTML、原教案、PPTX 与备注、7 个相对链接的交互页和示例视频。保留相对路径。
- `三维/catalog.json` 的 assets 以完整 ID 作键，`三维/models.json` 用相同编号取结构、单位和来源。遵循 [模型库说明](三维/AGENTS.md)。计算构象、实验几何和教学示意要分清。
- 先查证教材原页和条件再引用。可按教师要求查外部来源，明确区分。此选集没有收录全部原页和课程演示。目录只用于定位。
- 如果本机已经安装化学视界，优先用 MCP 的 `read_visual`、`read_chemistry_page` 核验。需要全套程序时，用已授权账户取得私有库 https://github.com/Genius-Cai-wen-zheng/chemistry-vision 的默认分支，阅读根目录 AGENTS.md 后按教师授权安装。
- 不要用安装包或随堂包保存账户、教师个人资料和学生信息。课堂播放时无需调用在线模型。
"""
def sha(b):
    return hashlib.sha256(b).hexdigest()
def write_json(obj):
    return (json.dumps(obj,ensure_ascii=False,indent=1)+'\n').encode()

async def build_pack():
    os.chdir(root)
    build.mkdir(parents=True,exist_ok=True)
    outer=build/'classroom'
    outer.mkdir(exist_ok=True)
    contents={}
    def add(path,data):
        if path in contents or Path(path).is_absolute() or '..' in Path(path).parts:raise ValueError(path)
        contents[path]=data
    # Mirror the existing PPT folder as a unit, including all relative links.
    with ZipFile(products/'powerpoint.zip')as z:
        for name in z.namelist():add('课件/'+name,z.read(name))
    add('课件/互动课件.html',(products/'polarity.html').read_bytes())
    add('课件/课件预览.pdf',(products/'preview.pdf').read_bytes())
    assert contents['课件/教案原文.docx']==(products/'plan.docx').read_bytes()
    with ZipFile(output/'ChemistryVision-3D.zip')as z:
        for name in z.namelist():add('三维/'+name,z.read(name))
    add('到校检查.pdf',(output/'Seewo-field-sheet.pdf').read_bytes())
    index=root/'work/coverage'
    toc=json.loads((index/'summary.json').read_bytes())
    assert toc['stamp']['librarySHA']==sha((root/'dist/data/library.json').read_bytes())
    assert toc['stamp']['appSHA']==sha((root/'dist/app.js').read_bytes())
    assert sha((index/'index.html').read_bytes())==toc['files']['index.html']
    add('课程总表.html',(index/'index.html').read_bytes())
    catalog=json.loads((root/'dist/data/library.json').read_bytes())
    lib={a['id']:a for a in catalog['assets']}
    stamp=json.loads((root/'work/build/scene-version.json').read_bytes())
    assert json.loads(contents['三维/catalog.json'])['stamp']==stamp
    rows=[]
    with tempfile.TemporaryDirectory(dir=build)as tmp:
        p=Path(tmp)
        prepare(p)
        async with chem(p)as tool:
            raw=await tool('export_materials',title='随堂教学演示',visuals=[entry for entry,name,*_ in chosen if name],visualFormats=['html'])
        folder=Path(raw['folder'])
        files={v['id']:v for v in json.loads((folder/'materials.json').read_bytes())['materials']}
        for ident,name,book,prompt,icon in chosen:
            a=lib[ident]
            if name:
                f=folder/files[ident]['files']['html']
                assert f.resolve().is_relative_to(folder.resolve()) and f.stat().st_size>2000000
                path='演示/'+name
                add(path,f.read_bytes())
            else:path='三维/ChemistryVision-3D.html#'+ident
            rows.append(dict(id=ident,book=book,source=a['source'],pages=a.get('additional',[]),
                             title=a['name'] if name else '水与氨的空间结构',activity=prompt,href=path,icon=icon))
    data=dict(title='分子的空间结构与极性',version=stamp,entries=rows,
              lesson='课件/互动课件.html',pptx='课件/分子的空间结构与极性.pptx',plan='课件/教案原文.docx',
              shelf='三维/ChemistryVision-3D.html',list='课程总表.html',check='到校检查.pdf')
    assert all(data[k]in contents for k in ('lesson','pptx','plan','shelf','list','check'))
    add('课堂索引.json',write_json(data))
    (build/'links.json').write_bytes(write_json(data))
    subprocess.run(['node','tools/classroom_pack.mjs'],check=True)
    add(title,(build/'home.html').read_bytes())
    add('AGENTS.md',agent.encode())
    add('使用说明.txt',guide.replace('\n','\r\n').encode('utf-8-sig'))
    add('SHA256SUMS.txt',''.join(f'{sha(contents[k])}  {k}\n'for k in sorted(contents)).encode())
    with ZipFile(target,'w')as z:
        for key in sorted(contents):
            info=ZipInfo(key,date_time=(1980,1,1,0,0,0))
            info.create_system=3;info.external_attr=0o100644<<16
            z.writestr(info,contents[key],compress_type=ZIP_DEFLATED,compresslevel=6)
    with ZipFile(target)as z:
        assert not z.testzip() and len(z.namelist())==len(set(k.casefold()for k in z.namelist()))
        for k in z.namelist():
            assert contents[k]==z.read(k)
            z.extract(k,outer)
    assert {str(p.relative_to(outer))for p in outer.rglob('*')if p.is_file()}==set(contents)
    summary=dict(version=stamp,zip=target.name,files=len(contents),size=target.stat().st_size,
                 sha256=sha(target.read_bytes()),name=title,homeSHA=sha(contents[title]),
                 manifest=sha(contents['SHA256SUMS.txt']),entries=rows)
    (build/'summary.json').write_bytes(write_json(summary))
    print(target.name,len(contents),summary['size'],summary['sha256'])

if __name__=='__main__':
    asyncio.run(build_pack())
