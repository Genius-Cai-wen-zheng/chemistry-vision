"""Export and independently unpack the app's offline 3D shelf and native objects."""
import base64
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

root = Path(__file__).resolve().parents[1]
work, output, media = root/'work/model-pack', root/'output', root/'dist/data/media'


def sha(b):
    return hashlib.sha256(b).hexdigest()


def description(index):
    build = index['stamp']['build']
    return f"""化学视界  ·  三维模型库    {build}

课堂上
请先完整解压，在新版 Edge、Chrome 或 Firefox 中打开 ChemistryVision-3D.html。
无需启动服务、登录或联网。首次打开是甲烷。点「全部」按化学式或名称选模型。
单指拖动看不同方向，双指或加减按钮缩放。选「微调」可逐步转动，点复位恢复。
点「测量」后，选两个原子看核间距。双原子分子只能测距。有第三个原子时，选它可看以第二点为顶点的空间角。
选水，依次选氢、氧、氢。「正视」显示三点所在平面，「侧视」可看到两个氢前后重合。
比较两个方向的读数，再点「转回」。三点共线时改用「横看」和「沿轴」。
在分子中选「对比」可并排观察两种结构。点「保存与取材」导出从当前组合开始的网页。
导出的互动网页包含整个三维库，只记住模型组合。批注、测量和当前视角不会写入文件。
模型按三维坐标实时渲染。原子轨道用氢原子的概率密度抽样，点的运动不代表电子轨迹。
真实大屏的离线启动、系统手势、放映和后排可读性需要在教室复核。

在 PowerPoint 中
文件夹「01-分子」「02-晶体与离子」按中文名与化学式提供 438 个原生 GLB。
在支持三维模型的桌面版中选「插入 → 3D 模型 → 此设备」。在编辑视图拖动检查。
打开本库，点「保存与取材 → 查看网格」，拖动可查看三维文件里的实际三角面。
点「核对 PPTX 或 GLB」，可在本机查看课件中直接嵌入的模型。点页码切换，保存核对记录。
与原件一致仅指文件相同。经转换、来自别处或自建的模型可能无法匹配，请另行核对。
若授课需选原子、测角、双指操作、轨道点云或对比，可打开互动网页或从课件链接到它。
更换教室电脑后请先试放。放映时能做哪些操作，取决于本机软件版本及安全策略。
演示球半径、连接杆粗细、模型朝向和 PPT 中的尺寸均为显示设置。用结构数据核对科学量。
7 种原子轨道在网页中演示，单独保留抽样规则和说明，没有转成实心表面 GLB。

查来源
模型清单.csv 可用 Excel 阅读。编号与完整版一致，B1 至 B5 顺序为必修第一、二册、
选择性必修 1、2、3。P 后是印刷页码，作为教学关联。实验、计算、理想化构型各有依据。
catalog.json 按编号记录取材路径、教材关联、来源和文件摘要。models.json 保留结构数据、
坐标单位、连接或抽样说明。晶体为局部模型或晶胞，不能把晶胞直接当作独立分子。
具体几何数据看对应模型说明，计算构象只代表一种可能结构。请保留原始文件及出处。
本包只含三维模型功能。需要原页、备课检索或生成课件时请用完整版。仅限获授权范围内使用。
"""
AGENT = """# 使用模型库备课

尊重教师指定的课件风格、教学顺序和资料范围。保留原文件，只在副本上修改。

1. 用 `catalog.json` 的 assets 按分子名、化学式或 ID 选材。按 ID 读取 `models.json`。
   用结构的坐标、单位、键和来源核验相应的科学量，注明理想化、实验或计算条件。
   双原子分子仅测核间距。讲解空间角时，在同一结构中依次点三个不同的原子，第二点是顶点。
   可正视、侧视或转回，三点共线时用横看和沿轴。测得的夹角只有在两边均为相应化学键时才是键角。
   关联教材页只表明主题出处。涉及原书引文、实验条件、公式及图像时须核对原页。
2. 有化学视界 MCP 时，用 `read_visual` 的 `{"id":"lab/mol/CH4","geometry":true}` 取数据，
   用 `read_chemistry_page` 的 `{"source":"B4-P49","image":true}` 核对教材。
   教师允许时可以查找其他可靠来源并分别标注，避免上传私有教材和教师材料。
3. 需要可直接编辑的三维对象时，取 `file` 指定的 GLB 并比对 `sha256`。如要使用
   `insert_pptx`，请通过 `export_materials` 生成对应批次，再按工具的参数写入教师副本。
   不支持三维或需互动时，提供本地网页入口并在目标机试放。避免把链接描述成内嵌交互。
   交付前按真实页序核对内嵌 GLB。用本库的「保存与取材 → 核对 PPTX 或 GLB」可保存 JSON。
   查看 rows 中的 slide、hidden、id、sha256 和 state，按教学要求复核每页及每个模型。
   same 表示与库内原件的摘要一致，other 需要另核来源。不能从匹配数推断课堂放映与表述均正确。
4. HTML 课件可打开 `ChemistryVision-3D.html#lab/mol/H2O/NH3` 或 `#lab/solid/NaCl`。
   也可用完整版导出单项互动文件。移动课件时保留相对目录，教室断网检查。
5. 如需新增素材，查证数据与适用范围，验证构型、单位、立体化学、元素与电荷守恒。
   使用完整版的个人素材工作流保留来源和版本。未经核实的内容请清楚标记待复核。
"""


def make():
    subprocess.run(['node', 'tools/model_pack.mjs'], cwd=root, check=True)
    index = json.loads((work/'catalog.json').read_bytes())
    viewer = index['viewer']
    doc = (output/viewer).read_bytes()
    assert sha(doc) == index['sha256']
    payload = json.loads(doc.split(b'id="native-data">', 1)[1].split(b'</script>', 1)[0])
    common = base64.b64decode(payload['mesh'], validate=True)
    original = (root/'dist/data/models.json').read_bytes()
    assert payload['geometries'] == json.loads(original)
    assert set(payload['geometries']) == set(index['assets']) == set(payload['catalog'])
    contents = {viewer: doc, 'catalog.json': (work/'catalog.json').read_bytes(),
                'models.json': original, 'licenses.txt': (work/'licenses.txt').read_bytes(),
                '使用前请读.txt': description(index).replace('\n', '\r\n').encode('utf-8-sig'),
                'AGENTS.md': AGENT.encode()}
    csv_file = io.StringIO(newline='')
    writer = csv.writer(csv_file)
    writer.writerow('编号 名称 类别 教材关联 相关页 数据来源 说明 原生模型文件 SHA256'.split())
    count = 0
    for ident, entry in index['assets'].items():
        row = payload['catalog'][ident]
        assert {k:v for k, v in row.items() if k != 'prefix'} == {k:v for k,v in entry.items() if k != 'key'}
        if 'file' in row:
            name = row['file']
            assert name not in contents and '..' not in Path(name).parts
            raw = (media/(entry['key']+'.glb')).read_bytes()
            assert sha(raw) == entry['sha256']
            assert base64.b64decode(row['prefix'], validate=True) + common == raw
            contents[name] = raw
            count += 1
        cells = [ident, entry['name'], entry['category'], entry['source'], '、'.join(entry.get('additional', [])),
                 entry.get('origin',''), entry['tip'], entry.get('file',''), entry.get('sha256','')]
        writer.writerow([("'" + s) if s.lstrip().startswith(('=', '+', '-', '@')) else s for s in cells])
    assert count == 438
    contents['模型清单.csv'] = csv_file.getvalue().encode('utf-8-sig')
    contents['SHA256SUMS.txt'] = ''.join(f'{sha(b)}  {k}\n' for k, b in contents.items()).encode()
    target = (output/viewer).with_suffix('.zip')
    with ZipFile(target, 'w', ZIP_DEFLATED, compresslevel=6) as z:
        for key, value in contents.items():
            # Keep all entries byte-reproducible across clean staging folders.
            info = ZipInfo(key, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            z.writestr(info, value, compress_type=ZIP_DEFLATED, compresslevel=6)
    with ZipFile(target) as z:
        assert z.namelist() == list(contents)
        for key, value in contents.items():
            assert z.read(key) == value
    print('ZIP', target.name, len(contents), target.stat().st_size, sha(target.read_bytes()))


if __name__ == '__main__':
    make()
