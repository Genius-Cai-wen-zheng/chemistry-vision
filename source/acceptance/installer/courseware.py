"""从 Work 插件的相对入口导出课件材料，保留教师原稿并检查 Office 文件关系。"""
from mcpqa import *
from urllib.parse import unquote
from lxml import html
from pathlib import PurePosixPath
import posixpath
ent = read(work / 'kimi.plugin.json')['mcpServers']['chemview']
with contextlib.closing(Session(ent, work, 'Work')) as c:
    opts, insert = [json.loads(x) for x in re.findall('```json\\n(.*?)\\n```', (app / 'skill/references/pptx.md').read_text(), re.S)]
    exp = c.call('export_materials', opts)
    folder = Path(exp['folder'])
    assert folder.parent == area / '备课素材'
    insert['batch'] = str(folder)
    manifest = read(folder / 'materials.json')
    assert manifest['selection']['visuals'] == opts['visuals'] and (folder / '资料说明.md').is_file()
    out('export', sorted((f.name for f in folder.iterdir())))
    assert any((x.get('source') == 'B4-P57' and '第 57 页' in x['citation'] for x in manifest['materials']))
    checks = tree(folder)
    for n in ('V01-1.glb', 'V01-2.glb', 'V01.html', 'V02-S04.svg', 'V02-S03.svg', 'F-B4-P57-1.png'):
        assert n in checks, n
    for n in ('V01-1.glb', 'V01-2.glb'):
        b = (folder / n).read_bytes()
        assert b[:4] == b'glTF' and int.from_bytes(b[8:12], 'little') == len(b)
    for n in ('V01.html', 'V02.html'):
        data = (folder / n).read_text()
        document = html.fromstring(data)
        external = [s for s in document.xpath('//script/@src | //link[@rel="stylesheet"]/@href | //img/@src | //iframe/@src') if not s.startswith(('data:', 'blob:'))]
        assert not external, external
        assert 'chemistry-vision/v1' in data
        out('Standalone', n, 'bytes', len(data.encode()), 'external dependencies', external)

    def make_template():
        ppt = Presentation()
        for number in range(1, 4):
            slide = ppt.slides.add_slide(ppt.slide_layouts[6])
            heading = slide.shapes.add_textbox(Inches(0.4), Inches(0.3), Inches(4), Inches(0.5))
            heading.text = '教师原稿第' + str(number) + '页'
            if number == 1:
                for i, title in enumerate(('看实验', '旋转分子')):
                    button = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(5 + 2 * i), Inches(0.2), Inches(1.8), Inches(0.7))
                    button.name = title
                    button.text = title
            if number == 2:
                frame = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1), Inches(1), Inches(8), Inches(6))
                frame.name = '实验图框'
        target = area / '教案' / insert['template']
        ppt.save(target)
        return target
    template = make_template()
    saved = sha(template)
    result = c.call('insert_pptx', insert)
    p = Path(result['path'])
    assert sha(template) == saved and p.parent == folder and (p.name == insert['output'])
    assert result['slides'] == 3 and len(result['inserted']) == 5
    c.call('insert_pptx', insert, bad=True)
    out('PPTX example disallows overwrite. Report:', result)
    assert result['inserted'][-1]['revealOnClick']
    assert result['inserted'][2]['jumpToSlide'] == 1
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None
        glb = [s for s in z.namelist() if s.endswith('.glb')]
        assert len(glb) == 2 and {hashlib.sha256(z.read(s)).hexdigest() for s in glb} == {checks['V01-1.glb'], checks['V01-2.glb']}
        assert len([s for s in z.namelist() if s.endswith('.svg')]) == 2
        assert b'timing' in z.read('ppt/slides/slide3.xml')
        for i in range(1, 4):
            slide = z.read(f'ppt/slides/slide{i}.xml').decode()
            assert f'教师原稿第{i}页' in slide
        for n in [s for s in z.namelist() if s.endswith('.rels')]:
            base = posixpath.dirname(posixpath.dirname(n))
            for relation in etree.fromstring(z.read(n)):
                if relation.get('TargetMode') == 'External':
                    continue
                t = posixpath.normpath(posixpath.join(base, unquote(relation.get('Target')))).lstrip('/')
                assert t in z.namelist(), (n, t)
    out('Original template hash', saved, 'recheck unchanged', sha(template) == saved, 'PPT package', sha(p))
    second = dict(batch=str(folder), template=p.name, output='附可旋转网页.pptx', jumps=[dict(slide=1, shapeName='旋转分子', openHTML='V01.html')])
    r2 = c.call('insert_pptx', second)
    with zipfile.ZipFile(r2['path']) as z:
        assert z.testzip() is None
        rels = etree.fromstring(z.read('ppt/slides/_rels/slide1.xml.rels'))
        external = [r.get('Target') for r in rels if r.get('TargetMode') == 'External']
        out('PowerPoint relative HTML target', external)
        assert len(external) == 1 and external[0].removeprefix('./') == 'V01.html'
    movie = next((x for x in exp['materials'] if x['id'] == 'lab/mol/H2O/CO2'))['files']['mp4']
    video_input = dict(batch=str(folder), template=template.name, output='内嵌视频测试.pptx', placements=[dict(slide=1, filename=movie, left=150, top=220, width=700, height=630)])
    vid = c.call('insert_pptx', video_input)
    with zipfile.ZipFile(vid['path']) as z:
        media = [name for name in z.namelist() if name.endswith('.mp4')]
        assert len(media) == 1 and hashlib.sha256(z.read(media[0])).hexdigest() == checks[movie]
        assert b'video' in z.read('ppt/slides/slide1.xml').lower()
    out('MP4 embedded and byte-identical', movie, checks[movie])
    assert sha(template) == saved
    save(W / 'pptx-evidence.json', dict(selection=opts, manifest=exp['materials'], hashes=checks, inserts=result, linked=r2, video=vid))
    cap()
    assert folder.resolve().parent == (area / '备课素材').resolve() and folder.resolve().is_relative_to(temp)
    shutil.rmtree(folder)
    out('PPTX AND HTML PASS')
