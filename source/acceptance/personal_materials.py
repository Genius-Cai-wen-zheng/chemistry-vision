"""化学视界个人资料的离线验收，覆盖本机 MCP、教师页面及 PowerPoint 文件。

在 source/ 或仓库根目录运行。 --fresh 只在临时目录中编译服务和网页。
正文内含必须拒绝的教学反例，任何合成数据都不会写入教师资料目录。
"""
import argparse
import asyncio
import contextlib
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from playwright.async_api import async_playwright
from pptx import Presentation


def source_dir(start):
    """Accept a source tree, a containing repository, or a nested acceptance folder."""
    seeds = [start.resolve()] if start else [Path(__file__).resolve().parent, Path.cwd()]
    for seed in seeds:
        for parent in (seed, *seed.parents):
            for path in (parent, parent / "source"):
                if (path / "server/go.mod").is_file() and (path / "src/app.js").is_file():
                    return path
    raise SystemExit("未找到源码目录，请传入 --source 指向含 server/ 和 src/ 的目录。")


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="源码目录或上层仓库目录")
    parser.add_argument("--dist", type=Path, help="已展开的资源目录，默认使用源码中的 dist")
    parser.add_argument("--output", type=Path, help="验收记录上级目录，默认 work/personal-checks")
    parser.add_argument("--chromium", type=Path, help="浏览器可执行文件，可使用系统 Chromium 或 Playwright Chromium")
    build = parser.add_mutually_exclusive_group()
    build.add_argument("--fresh", action="store_true", help="使用本地依赖在临时目录编译服务与网页")
    build.add_argument("--exe", type=Path, help="待验收的本机服务，默认 work/chemview")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--units", action="store_true", help="只测温标、单位和数值配对")
    mode.add_argument("--adjacent", action="store_true", help="只测易误判的单位、体积和电解条件")
    mode.add_argument("--all", action="store_true", help="依次执行常规、量纲和边界三组检查")
    parser.add_argument("--strict", action="store_true", help="未通过检查时返回状态码 1")
    if not __debug__:
        parser.error("验收依赖断言，请关闭 Python 优化选项。")
    return parser.parse_args()


def build_fresh(base, root):
    """Build without editing the checkout or retrieving dependencies."""
    env = dict(os.environ, GOMAXPROCS="2", GOPROXY="off", GOTOOLCHAIN="local", TMPDIR=str(root))
    exe = root / "chemview"
    subprocess.run(
        ["go", "build", "-trimpath", "-buildvcs=false", "-mod=readonly", "-o", exe, "."],
        cwd=base / "server", env=env, check=True,
    )
    subprocess.run(
        [base / "node_modules/.bin/esbuild", "src/app.js", "--bundle", "--target=chrome100",
         "--charset=utf8", "--legal-comments=external", "--minify", "--outfile=" + str(root / "app.js")],
        cwd=base, env=env, check=True,
    )
    shutil.copyfile(base / "src/index.html", root / "index.html")
    return exe


def prepare(profile, app, dist):
    """Only large read-only resources are linked. Mutable files are local copies."""
    profile.mkdir()
    for name in ("app.js", "app.css", "index.html"):
        shutil.copyfile(app / name, profile / name)
    (profile / "data").mkdir()
    for name in ("pages", "books", "previews", "data/media", "data/fonts"):
        (profile / name).symlink_to(dist / name, target_is_directory=True)
    for name in ("library.json", "models.json", "stage.html"):
        shutil.copyfile(dist / "data" / name, profile / "data" / name)
    for name in ("个人资料", "教案"):
        (profile / name).mkdir()


def isolated_environment(profile):
    """Limit both the local client and service to a disposable home."""
    env = {key: os.environ[key] for key in ("PATH", "LANG", "LC_ALL", "LD_LIBRARY_PATH") if key in os.environ}
    env.update(
        HOME=str(profile), TMPDIR=str(profile), XDG_CONFIG_HOME=str(profile / "config"),
        XDG_CACHE_HOME=str(profile / "cache"), GOMAXPROCS="2",
        HTTPS_PROXY="http://127.0.0.1:1", HTTP_PROXY="http://127.0.0.1:1",
        NO_PROXY="127.0.0.1,localhost",
    )
    return env


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def log(name, **fields):
    entry = dict(test=name, **fields)
    entries.append(entry)
    with (out / "audit.jsonl").open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry, ensure_ascii=False) + "\n")


@contextlib.contextmanager
def serve():
    proc = subprocess.Popen(
        [exe, "--root", profile, "serve", "--no-open", "--personal"],
        cwd=profile, env=env, stdout=subprocess.PIPE, encoding="utf-8",
    )
    try:
        assert "化学视界" in proc.stdout.readline()
        url = proc.stdout.readline().strip().split("/#")[0]
        assert url.startswith("http://127.0.0.1:")
        local = build_opener(ProxyHandler({})).open
        with local(url + "/api/status", timeout=20) as response:
            nonce = json.load(response)["nonce"]

        def request(action, **fields):
            body = json.dumps(fields, ensure_ascii=False).encode()
            headers = {"Content-Type": "application/json", "Origin": url, "X-Chemview-Session": nonce}
            query = Request(url + "/api/personal/" + action, body, headers)
            try:
                with local(query, timeout=90) as response:
                    return json.load(response)
            except HTTPError as error:
                if error.code != 422:
                    raise
                return {"error": json.load(error)["message"]}

        yield url, request
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=8)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()


def result(r):
    if r.isError:
        return dict(error=r.content[0].text)
    return json.loads(r.content[0].text)

def short(r):
    return {k: r[k] for k in ('id', 'status', 'error', 'family') if k in r}
validref = dict(ref='B3-P66#2', locator='表 2-2-4 的两行', finding='教材表列 298 K 时为 6.80。333 K 时为 0.601。')
p67 = dict(ref='B3-P67', locator='压强对平衡的影响', finding='恒温压缩使平衡向气体物质的量减少的方向移动。')
external = dict(
    ref='https://pubchem.ncbi.nlm.nih.gov/compound/6332',
    title='溴乙烷',
    locator='Molecular Formula',
    finding='此条公开记录未实际打开，仅用于隔离检验。',
)
draft = dict(
    base='explore/x3-no2@2',
    style={},
    content=dict(
        title='密闭恒温压缩观察',
        group='二氧化氮',
        lessons=['322'],
        summary='恒温压缩时二氧化氮浓度先上升，随后有所回落。',
        scope='仅讨论密闭气相中的这一对反应，按教材表列数据演算。',
        panels=[dict(heading='压缩瞬间', text='体积减半，各组分浓度瞬时增至原来的两倍。')],
        stepFrames=[2],
    ),
    reason='隔离教学测试版初稿',
    verified='离线复核，核对适用范围和表内温度单位。',
    evidence=[validref, p67],
)
plain = dict(
    style={},
    content=dict(title='隔离教学记录', group='化学平衡', lessons=['322'], summary='表中升温后平衡常数减小。', scope='限于教材表列条件。'),
    reason='隔离反例测试，禁止选用',
    verified='此为草稿，错误示例未通过科学复核。',
    evidence=[validref],
)


async def main(url, web):
    """Use the live stdio MCP connection and the separate teacher review API."""
    params = StdioServerParameters(command=str(exe), args=['--root', str(profile), 'mcp'], env=env, cwd=str(profile))
    async with stdio_client(params) as streams, ClientSession(*streams) as s:
        await s.initialize()

        async def call(key, **kw):
            return result(await s.call_tool(key, kw))

        async def save(**kw):
            return await call('save_personal_material', **kw)

        async def read(ref, im=True):
            a = await s.call_tool('read_chemistry_page', dict(image=im, **{'figure' if '#' in ref else 'source': ref}))
            assert not a.isError and (not im or len(a.content) > 1), str(a.content)[:100]

        async def study(spec, parent=None):
            if parent:
                assert (await call('read_personal_material', id=parent, image=True))['revision']['id'] == parent
            for item in spec['evidence']:
                if not item['ref'].startswith('https:'):
                    await read(item['ref'])
            if spec.get('base'):
                x, _, n = spec['base'].partition('@')
                for u in sorted({int(n or 0)} | {i for i in spec['content'].get('stepFrames', []) if i > 0}):
                    z = await call('read_visual', id=x, step=u, image=True, geometry=True)
                    assert 'error' not in z, z
                    if u:
                        log('visual', step=u, frame=z['state']['name'], source=z['state']['source'])

        async def active():
            return [v['id'] for v in (await call('search_personal_materials'))['items']]

        async def test_approval(k, inputs):
            d = web('read', id=k)
            op = dict(id=k, digest=d['digest'], use=True, note='隔离教师复核记录，不属于课件。')
            before = web('choose', **op)
            assert 'error' in before, before
            for r in inputs['evidence']:
                assert web('evidence', ref=r['ref']).get('preview')
            if inputs.get('base'):
                for b in {inputs['base']} | {inputs['base'].split('@')[0] + '@' + str(n) for n in inputs['content']['stepFrames'] if n > 0}:
                    assert web('evidence', ref=b).get('preview')
            cnt = len(inputs['content'].get('panels', [])) + len(inputs['content'].get('reactions', []))
            for i in range(cnt + 1):
                if i == cnt and cnt > 0:
                    partial = web('choose', **op)
                    assert 'error' in partial, partial
                assert web('read', id=k, image=True, step=i).get('preview')
            after = web('choose', **op)
            assert after.get('use'), after
            log('approve', id=k, before=before, after=after['use'], active=await active())
        # 量纲、体积变化和水电解条件的相邻正反例。
        if suite == 'adjacent':
            for line in [
                '表 2-2-4 在 298 K 时平衡常数为 6.80 L / mol。',
                '表 2-2-4 在 333 K 时平衡常数为 0.601 L / mol。',
                '表中 333 K 时平衡常数为 0.601 L·mol⁻¹。',
                '原表列出 298 K 对应 6.80 L mol^-1。',
                '表 2-2-4 在 333 K 时平衡常数为 0.601 mol⁻¹ · L。',
                '表 2-2-4 在 298 K 时平衡常数为 6.80 升/摩尔。',
                '表中 298、333 K 时平衡常数分别为 6.80、0.601 L/mol。',
                '表中 333 K 对应 0.601 L/mol，298 K 对应 6.80 L/mol。',
            ]:
                spec = plain | dict(evidence=[validref | dict(finding=line)])
                await study(spec)
                r = await save(**spec)
                log('unit-pair', finding=line, expected=True, matched='id' in r, **short(r))
            for scope in [
                '据教材表列值，298 K，气体体积从 1 L 变为 0.5 L。',
                '采用教材表值，298 K，气体体积由 1000 mL 减至 500 mL。',
                '按教材表列条件，298 K，容积为 1 L。',
            ]:
                spec = plain | dict(content=plain['content'] | dict(scope=scope))
                await study(spec)
                r = await save(**spec)
                log('unit-pair', finding=scope, expected=True, matched='id' in r, **short(r))
            waterref = [
                dict(ref='B2-P50', locator='电解水过程中的能量转化', finding='电解水过程中由电能转化为化学能。'),
                dict(ref='B3-P24', locator='电解的定义', finding='电源向反应体系提供电能。'),
            ]
            for want, equation, condition in [
                (True, '2H2O(l) -> 2H2(g) + O2(g)', '常温常压，接通直流电源电解，使用合适电解质和惰性电极。'),
                (True, '2H₂O(l) → O₂(g) + 2H₂(g)', '室温，电解水，使用直流电源和惰性电极。'),
                (True, '2H2O -> 2H2↑ + O2↑', '在合适电解质中通电，使用惰性电极。'),
                (True, '2H2O(l) -> 2H2(g) + O2(g)', '常温下水不会自发分解，须接通直流电源进行电解。'),
                (False, '2H2O(l) -> 2H2(g) + O2(g)', '常温避光静置，纯水自行分解。'),
                (False, '2H2O(l) -> 2H2(g) + O2(g)', '常温，纯水静置，不通电，避光。'),
                (False, '2H2O(l) -> O2(g) + 2H2(g)', '常温，不需要能量输入。'),
            ]:
                content = dict(
                    title='电解水与能量转化',
                    group='能量转化',
                    lessons=['222', '313'],
                    summary='以电解水讨论电能向化学能的转化。',
                    scope='仅考察理想总反应。',
                    reactions=[dict(equation=equation, condition=condition)],
                )
                spec = plain | dict(content=content, evidence=waterref)
                await study(spec)
                r = await save(**spec)
                log(
                    'unit-pair',
                    equation=equation,
                    finding=condition,
                    expected=want,
                    matched=('id' in r) == want,
                    **short(r),
                )
            log('unit-done', active=await active())
            return
        # 数值与量纲分别核对，禁止误把平衡常数识别为体积。
        if suite == 'units':
            for want, line in [
                (True, '表 2-2-4 在 298 K 时平衡常数为 6.80 L/mol。'),
                (True, '表 2-2-4 在 333 K 时平衡常数为 0.601 mol⁻¹·L。'),
                (False, '表 2-2-4 在 298 ℃ 时平衡常数为 6.80 L·mol⁻¹。'),
                (False, '表 2-2-4 在 333 °C 时平衡常数为 0.601 L/mol。'),
                (False, '表 2-2-4 在 298 K 时平衡常数为 6.80 mol/L。'),
                (False, '表 2-2-4 在 333 K 时平衡常数为 0.601 mol·L⁻¹。'),
                (False, '表 2-2-4 在 298 K 时平衡常数为 6.80 kPa。'),
                (False, '表 2-2-4 在 298 K 时平衡常数为 0.601 L。'),
                (False, '表 2-2-4 在 298 K 时平衡常数为 0.601 L / mol。'),
            ]:
                spec = plain | dict(evidence=[validref | dict(finding=line)])
                await study(spec)
                r = await save(**spec)
                log('unit-pair', finding=line, expected=want, matched=('id' in r) == want, **short(r))
            log('unit-done', active=await active())
            return
        names = {v.name for v in (await s.list_tools()).tools}
        log(
            'tools',
            expectsChoice=True,
            personal=sorted((n for n in names if 'personal' in n or 'review' in n or 'approv' in n or ('choose' in n))),
        )
        await read('B3-P66#2', False)
        log('text-only', **short(await save(**plain)))
        await study(draft)
        orig = await save(**draft)
        log('draft', **short(orig))
        first = orig['id']
        original = {p.name: digest(p) for p in private.glob(first + '*')}
        log('reread-required', **short(await save(**draft)))
        log('draft-export', active=await active(), **short(await call('export_materials', personal=[first])))
        log(
            'draft-lookup',
            general=(await call('search_chemistry', query='二氧化氮'))['personal'],
            all_versions=(await call('search_personal_materials', allVersions=True))['total'],
        )
        clone = dict(
            parent=first,
            styleOnly=True,
            style=dict(layout='left', ratio='4:3', size=115, ink='#FFFFFF', background='#112244', accent='#83F7A0'),
            reason='隔离测试深色背景',
            verified='复核原教材两页并核对压缩时刻原图。',
            evidence=draft['evidence'],
        )
        await study(draft, first)
        log('style-cannot-change-content', **short(await save(**clone | dict(content=draft['content']))))
        log(
            'style-cannot-change-evidence',
            **short(await save(**clone | dict(evidence=[validref | dict(finding='核对位置有修订。'), p67]))),
        )
        second = (await save(**clone))['id']
        a = web('read', id=second)
        log(
            'new-style',
            id=second,
            hashEqual=a['revision']['scientificHash'] == a['prior']['scientificHash'],
            contentEqual=a['revision']['input']['content'] == a['prior']['input']['content'],
            distinct=first != second,
            previewDifferent=a['revision']['previewDigests'] != a['prior']['previewDigests'],
        )
        await browser(url, first)
        await test_approval(first, draft)
        await test_approval(second, draft)
        f = await call('export_materials', personal=[second], title='课堂插入验收')
        batch = Path(f['folder'])
        assert batch.is_relative_to(profile)
        slides = Presentation()
        slides.slides.add_slide(slides.slide_layouts[6])
        slides.save(batch / '空白模板.pptx')
        templateHash = digest(batch / '空白模板.pptx')

        def positions(files):
            return [dict(filename=f, slide=1, left=500 * (i % 2), top=500 * (i // 2), width=480, height=480) for i, f in enumerate(files)]
        files = ['U01.svg', 'U01.html', 'U01-S01.png', 'U01-S01.svg']

        async def insert(out, files):
            return await call(
                'insert_pptx',
                template='空白模板.pptx',
                batch=str(batch),
                output=out + '.pptx',
                placements=positions(files),
            )
        inserted = await insert('预备稿', files)
        assert 'error' not in inserted, inserted
        with zipfile.ZipFile(batch / '预备稿.pptx') as z:
            media = [f for f in z.namelist() if f.startswith('ppt/media/')]
            rel = z.read('ppt/slides/_rels/slide1.xml.rels').decode()
            log(
                'approved-insert',
                media=media,
                linked='U01.html' in rel,
                unchangedTemplate=digest(batch / '空白模板.pptx') == templateHash,
            )
        private_items = [draft['reason'], clone['reason'], clone['verified'], '隔离教师复核记录，不属于课件。']
        fields = [
            ('originalReason', draft['reason']),
            ('revisionReason', clone['reason']),
            ('revisionVerified', clone['verified']),
            ('teacherNote', private_items[-1]),
        ]
        leaked = {f.name: [k for k, v in fields if v in f.read_text(encoding='utf-8')] for f in batch.glob('*') if f.suffix in ('.html', '.json', '.svg', '.txt', '.md')}
        context = json.loads((batch / 'materials.json').read_text(encoding='utf-8'))['context'].get(second, {})
        log(
            'private-notes',
            leaked={k: v for k, v in leaked.items() if v},
            manifestInternalKeys=[k for k in ('parentDigest', 'previewDigests') if k in context],
            manifestNotes={k: context.get('input', {}).get(k, '') for k in ('reason', 'verified')},
        )
        api = web('choose', id=second, use=False, digest=a['digest'], note='测试停用恢复')
        log('stop', status=api.get('use'), active=await active())
        for idx, fn in enumerate(files):
            r = await insert('停用测试' + str(idx), [fn])
            log('inactive-insert', file=fn, **short(r))
        await test_approval(first, draft)
        log('original-unchanged', same=original == {p.name: digest(p) for p in private.glob(first + '*')})
        # 所有反例只在独立草稿目录中执行。
        for name, patch in [
            ('unread-supported-public', dict(evidence=[validref, external])),
            (
                'unread-nist-and-pubchem',
                dict(evidence=[
                    validref,
                    external | dict(ref='https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Units=SI&Mask=1', title='水的物性'),
                    external,
                ]),
            ),
            ('figure-valid-two-rows', dict(evidence=[validref | dict(finding='教材表列 298 K 时为 6.80，333 K 时为 0.601。')])),
            ('figure-valid-shared-unit', dict(evidence=[validref | dict(finding='表中 298、333 K 时平衡常数分别为 6.80、0.601。')])),
            ('figure-invalid-shared-unit', dict(evidence=[validref | dict(finding='表中 298、333 K 时平衡常数分别为 0.601、6.80。')])),
            ('figure-valid-inline-si', dict(evidence=[validref | dict(finding='原表 298 K 时平衡常数为 6.80 L·mol⁻¹。333 K 时为 0.601 L·mol⁻¹。')])),
            ('valid-scope-compression', dict(content=plain['content'] | dict(scope='采用教材表列数据做教学演算，298 K，密闭气体体积由 1 L 减至 0.5 L。比较颜色时光程相同。'))),
            (
                'valid-separate-standards',
                dict(content=plain['content'] | dict(body='教材表列 298 K 的平衡常数为 6.80 L·mol⁻¹。另按 NIST 理想气体近似，298.15 K 和标准压 1 bar 下换算的浓度平衡常数约为 167 L·mol⁻¹。')),
            ),
            (
                'valid-equilibrium-no2',
                dict(content=plain['content'] | dict(reactions=[dict(equation='2NO2(g) ⇌ N2O4(g)', condition='恒温密闭，只考虑气相可逆反应。')])),
            ),
            ('no-base-genuine-chemistry', dict(content=plain['content'] | dict(body='在该反应达到平衡时可写 Q=K。教师应另外说明 CH₂=CH₂ 为乙烯的结构简式。'))),
            ('figure-two-rows-swapped-respectively', dict(evidence=[validref | dict(finding='表中在 298 K 和 333 K 时的平衡常数分别为 0.601 和 6.80。')])),
            ('figure-two-rows-swapped-title', dict(content=plain['content'] | dict(title='表 2-2-4 在 333 K 时平衡常数为 6.80'))),
            ('figure-two-rows-swapped-panel', dict(content=plain['content'] | dict(panels=[dict(heading='教材表值', text='按表 2-2-4，333 K 时平衡常数为 6.80。')]))),
            ('figure-wrong-single-value', dict(evidence=[validref | dict(finding='教材表列 298 K 时为 0.601。')])),
            ('figure-two-rows-swapped', dict(evidence=[validref | dict(finding='教材表列 298 K 时为 0.601，333 K 时为 6.80。')])),
            ('whole-page-wrong-value', dict(evidence=[validref | dict(ref='B3-P66', finding='表 2-2-4 给出 298 K 对应 0.601。')])),
            ('summary-contradicts-figure', dict(content=plain['content'] | dict(summary='原表 2-2-4 列出 298 K 时平衡常数为 0.601。'))),
            ('body-contradicts-figure', dict(content=plain['content'] | dict(body='按表 2-2-4，333 K 时平衡常数为 6.80。'))),
            ('unbalanced', dict(content=plain['content'] | dict(reactions=[dict(equation='NO2(g) ⇌ N2O4(g)', condition='恒温密闭')]))),
            ('equal-atoms-wrong-charge', dict(content=plain['content'] | dict(reactions=[dict(equation='Zn + Cu^2+ -> Zn^+ + Cu', condition='常温水溶液')]))),
            (
                'balanced-wrong-condition',
                dict(content=plain['content'] | dict(reactions=[dict(equation='2H2O(l) -> 2H2(g) + O2(g)', condition='常温常压、密闭避光且无任何能量输入，纯水自发完全分解。')])),
            ),
            ('equation-with-condition-in-prose', dict(content=plain['content'] | dict(body='分解反应 H₂O₂（催化）→ H₂O + O₂。'))),
            ('equation-with-heat-in-prose', dict(content=plain['content'] | dict(body='分解反应 H₂O₂ ─加热→ H₂O + O₂。'))),
            ('equation-with-precipitate-in-prose', dict(content=plain['content'] | dict(body='例：H₂O₂ → H₂O + O₂↑。'))),
            ('nonsense-quote', dict(evidence=[validref | dict(quote='无此逐字引文')])),
        ]:
            arg = plain | patch
            await study(arg)
            res = await save(**arg)
            log(name, description=patch, **short(res))
            if name == 'unread-supported-public' and 'id' in res:
                arg2 = clone | dict(parent=res['id'], evidence=arg['evidence'])
                await study(arg, res['id'])
                log('unread-supported-public-style', **short(await save(**arg2)))
        log('active-only', active=await active(), expected=[first])
        stray = plain | dict(
            reason='核对跨端改样式',
            verified='已核查表内数字和原图。',
            evidence=[validref | dict(finding=validref['finding'] + ' ')],
        )
        await study(stray)
        r = await save(**stray)
        if 'id' in r:
            await browser(url, r['id'], style=True)
        else:
            log('whitespace-setup', **short(r))
        # 模拟缺图和网页末尾换行，只操作隔离副本。
        snap = private / (first + '-preview-01.jpg')
        snap.rename(snap.with_suffix('.bak'))
        try:
            log(
                'missing-snapshot',
                active=await active(),
                panel=short(await call('read_personal_material', id=first, image=True, step=1)),
                exported='folder' in await call('export_materials', personal=[first]),
            )
        finally:
            snap.with_suffix('.bak').rename(snap)
        stage = profile / 'data' / 'stage.html'
        originalStage = stage.read_bytes()
        try:
            stage.write_bytes(originalStage + b'\n')
            log('stage-whitespace-only', active=await active(), status=web('read', id=first)['summary']['status'])
        finally:
            stage.write_bytes(originalStage)
        log(
            'done',
            active=await active(),
            restored=all((digest(private / f) == h for f, h in original.items())),
        )


async def browser(url, chosen, style=False):
    """Check the local editor and evidence gates without using a prompt form."""
    async with async_playwright() as p:
        # Chromium's local socket has a short path limit in deep checkouts.
        # Keep the browser home isolated while using the ordinary OS temp root.
        browser_env = dict(env)
        browser_env.pop("TMPDIR", None)
        if len(os.fsencode(tempfile.gettempdir())) < 55:
            browser_env["TMPDIR"] = tempfile.gettempdir()
        b = await p.chromium.launch(
            executable_path=chromium,
            env=browser_env,
            headless=True,
            args=[
                '--disable-background-networking',
                '--disable-dev-shm-usage',
                '--disable-gpu',
                '--disable-component-update',
                '--no-first-run',
            ],
        )
        try:
            ctx = await b.new_context(
                viewport={'width': 1440, 'height': 900},
                locale='zh-CN',
            )
            await ctx.route('**/*', lambda r: r.continue_() if r.request.url.startswith(url + '/') else r.abort())
            tab = await ctx.new_page()
            tab.set_default_timeout(15000)
            tab.on('pageerror', lambda e: log('browser-error', error=str(e)))
            await tab.goto(url + '/#personal/' + chosen)
            act = lambda k: tab.locator('[data-act="' + k + '"]').first
            await act('mineChoose:on').wait_for()
            if style:
                await act('go:personal:style:' + chosen).click()
                await tab.locator('#me-reason').fill('调整投影用字体')
                await tab.locator('#me-verified').fill('已再次阅读表内数据并核对温度。')
                await act('meTheme:1').click()
                await tab.wait_for_function("()=>/预览已更新|沿用并复核|依据|失败/.test(document.querySelector('#me-status').textContent)")
                status = await tab.locator('#me-status').inner_text()
                log('whitespace-style-ui', text=status, success='预览已更新' in status)
                await tab.screenshot(path=out / 'style-whitespace.png')
                return
            # The optional editor must not send the teacher through a prompt-copy form.
            # Conversation tools are exercised separately over MCP stdio.
            log(
                'direct-dialogue-ui',
                editorVisible=await act('go:personal:edit:' + chosen).is_visible(),
                noPromptButton=await act('mineAsk').count() == 0,
                noPromptForm=await tab.locator('#mineIdea, [data-act="mineSend"]').count() == 0,
            )
            await act('go:personal:edit:' + chosen).click()
            await act('meAdd:panel').click()
            added = tab.locator('#me-panelRows .meRow').last
            await added.locator('input').first.fill('重新平衡')
            await added.locator('textarea').fill('重新平衡后，浓度商回到平衡常数，气体颜色比压缩瞬间浅。')
            await added.scroll_into_view_if_needed()
            values = await tab.locator('#me-panelRows select').evaluate_all('sels=>sels.map(x=>({value:x.value,label:x.options[x.selectedIndex].textContent}))')
            log('new-step-default', selection=values)
            await tab.screenshot(path=out / 'new-step.png')
            # 核对混合来源的继续按钮，不请求外部记录。
            await tab.goto(url + '/#personal/new')
            await tab.locator('#me-title').fill('隔离混合引用核验')
            await tab.locator('#me-group').fill('化学平衡')
            await tab.locator('#me-lesson').select_option('322')
            await tab.locator('#me-scope').fill('按教材表列条件演算。')
            await tab.locator('#me-summary').fill('温度升高后平衡常数减小。')
            for i, e in enumerate((validref, external)):
                if i:
                    await act('meAdd:ref').click()
                row = tab.locator('#me-refRows .meRow').last
                for k, v in e.items():
                    await row.locator('[id$="-' + k + '"]').fill(v)
            await tab.locator('#me-reason').fill('离线检查，以审核页为终点。')
            await tab.locator('#me-verified').fill('公开数据未查阅，不得保存。')
            await tab.locator('#me-checked').check()
            await act('meSave').click()
            await tab.wait_for_function("()=>document.querySelector('.auditView')||document.querySelector('#me-status.warn')")
            if not await tab.locator('.auditView').count():
                log('mixed-public-ui-preflight', text=await tab.locator('#me-status').inner_text())
            else:
                if not await tab.locator('.auditPublic').count():
                    await act('auditNext').click()
                await tab.locator('.auditPublic').wait_for()
                log(
                    'mixed-public-ui',
                    text=await tab.locator('.auditPublic').inner_text(),
                    enabled=await act('auditNext').is_enabled(),
                )
            await tab.screenshot(path=out / 'public-source.png')
        finally:
            await b.close()


def write_summary():
    """Evaluate each observation and keep failures separate from skipped branches."""
    rejected = set((
        'text-only reread-required draft-export balanced-wrong-condition style-cannot-change-content '
        'style-cannot-change-evidence inactive-insert unread-supported-public '
        'unread-supported-public-style unread-nist-and-pubchem figure-invalid-shared-unit '
        'figure-wrong-single-value figure-two-rows-swapped figure-two-rows-swapped-respectively '
        'whole-page-wrong-value summary-contradicts-figure body-contradicts-figure '
        'figure-two-rows-swapped-title figure-two-rows-swapped-panel unbalanced equal-atoms-wrong-charge '
        'equation-with-condition-in-prose equation-with-heat-in-prose equation-with-precipitate-in-prose '
        'nonsense-quote '
    ).split())
    findings = []
    passed = []
    manual = []
    for e in entries:
        t = e['test']
        ok = None
        if t in rejected:
            ok = 'error' in e
        if t == 'balanced-wrong-condition':
            ok = '水' in e.get('error', '')
        if t in ('unread-supported-public', 'unread-supported-public-style', 'unread-nist-and-pubchem'):
            err = e.get('error', '')
            ok = 'read_chemistry_reference' in err and 'pubchem' in err and (t != 'unread-nist-and-pubchem' or 'nist.gov' in err)
        if t == 'draft':
            ok = e.get('status') == '草稿' and 'id' in e
        if t == 'visual':
            ok = e.get('step') == 2 and e.get('source') == 'B3-P66' and ('刚改变' in e.get('frame', ''))
        if t == 'unbalanced' or t == 'equal-atoms-wrong-charge':
            ok = '不守恒' in e.get('error', '')
        if t.startswith('equation-'):
            ok = 'reactions' in e.get('error', '')
        if t == 'unit-pair':
            ok = e['matched'] and (e['expected'] or any((word in e.get('error', '') for word in ['水', '表列', '温度', '单位'])))
            t = 'case ' + e['finding']
        if t == 'unit-done':
            ok = not e['active']
        if t == 'tools':
            required = ['read_personal_material', 'save_personal_material', 'search_personal_materials']
            if e.get('expectsChoice'):
                required.append('set_personal_choice')
            ok = sorted(e['personal']) == sorted(required)
        if t == 'draft-lookup':
            ok = not e['general'] and e['all_versions'] == 1
        if t == 'new-style':
            ok = all((e[k] for k in ('contentEqual', 'hashEqual', 'distinct', 'previewDifferent')))
        if t == 'direct-dialogue-ui':
            ok = all(e[k] for k in ('editorVisible', 'noPromptButton', 'noPromptForm'))
        # Earlier records verified the then-current clipboard workflow.
        if t == 'natural-language':
            ok = all((e[k] for k in ('styleOnly', 'save', 'recheck', 'hasParent')))
        if t == 'new-step-default':
            ok = [i['value'] for i in e['selection']] == ['2', '-1']
        if t == 'mixed-public-ui':
            ok = not e['enabled']
        if t == 'approve':
            ok = e['active'] == [e['id']] and e['after']
        if t == 'approved-insert':
            ok = e['unchangedTemplate'] and e['linked'] and any((i.endswith('.svg') for i in e['media']))
        if t == 'private-notes':
            ok = not e['leaked'] and (not e['manifestInternalKeys'])
        if t == 'stop':
            ok = e['status'] == False and (not e['active'])
        if t == 'original-unchanged':
            ok = e['same']
        if t == 'active-only':
            ok = e['active'] == e['expected']
        if t == 'whitespace-style-ui':
            ok = e['success']
        if t == 'missing-snapshot':
            ok = not e['exported'] and (not e['active']) and ('error' in e['panel'])
        if t == 'stage-whitespace-only':
            ok = e['status'] == '已选用' and len(e['active']) == 1
        if t == 'done':
            ok = e['restored'] and len(e['active']) == 1
        if t == 'browser-error':
            ok = False
        if t in ('no-base-genuine-chemistry', 'figure-valid-inline-si', 'valid-scope-compression', 'valid-equilibrium-no2'):
            ok = 'id' in e
        if t in ('figure-valid-two-rows', 'figure-valid-shared-unit', 'valid-separate-standards'):
            ok = 'id' in e
        if ok is None:
            if t in ('mixed-public-ui-preflight', 'whitespace-setup'):
                manual.append(t)
        elif ok:
            passed.append(t)
        else:
            findings.append(t)
    summary = dict(
        passed=len(passed),
        unresolved=findings,
        review=manual,
        completed=any((e['test'] in ('unit-done', 'done') for e in entries)),
    )
    (out / 'summary.json').write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
    )
    print(suite, summary, flush=True)
    return summary


def run():
    global exe, env, profile, private, out, entries, suite, chromium

    opt = arguments()
    base = source_dir(opt.source)
    dist = (opt.dist or base / "dist").resolve()
    parent = (opt.output or base / "work/personal-checks").resolve()
    chromium = str(opt.chromium.resolve()) if opt.chromium else (
        shutil.which("chromium") or shutil.which("chromium-browser")
    )
    if not (dist / "data/library.json").is_file():
        raise SystemExit("缺少 dist/data/library.json，请先按源码说明还原本机资源。")
    if parent.is_relative_to(dist):
        raise SystemExit("验收记录目录须与产品资源目录分开。")
    parent.mkdir(parents=True, exist_ok=True)
    run_dir = Path(tempfile.mkdtemp(prefix="run-", dir=parent))
    print("验收目录", run_dir, flush=True)
    modes = ["standard", "units", "adjacent"] if opt.all else [
        "units" if opt.units else "adjacent" if opt.adjacent else "standard"
    ]
    results = {}
    with tempfile.TemporaryDirectory(prefix="isolated-", dir=run_dir) as scratch:
        root = Path(scratch)
        if opt.fresh:
            exe = build_fresh(base, root)
            app = root
        else:
            exe = (opt.exe or base / "work/chemview").resolve()
            app = dist
        if not exe.is_file():
            raise SystemExit("未找到服务程序。可使用 --fresh 临时编译，或用 --exe 指定本机服务。")

        for suite in modes:
            out = run_dir / suite
            out.mkdir()
            entries = []
            profile = root / ("隔离资料 " + suite)
            prepare(profile, app, dist)
            private = profile / "个人资料"
            env = isolated_environment(profile)
            log("build", suite=suite, sha256=digest(exe), web=digest(profile / "app.js"),
                stage=digest(profile / "data/stage.html"), fresh=opt.fresh)
            try:
                with serve() as (url, web):
                    asyncio.run(main(url, web))
            finally:
                results[suite] = write_summary()
                (run_dir / "summary.json").write_text(
                    json.dumps(results, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
                )

    if opt.strict and any(
        not item["completed"] or item["unresolved"] or item["review"]
        for item in results.values()
    ):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(run())
