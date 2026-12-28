"""本地 stdio 客户端，核对检索结果、原 PDF、模型角度与短引。"""
from check import *
import sqlite3, contextlib, base64, io, math, itertools, unicodedata, signal
from PIL import Image
import fitz
from lxml import etree
from pptx import Presentation
from pptx.util import Inches
from pptx.enum.shapes import MSO_SHAPE
app, binary, work = details()
signal.alarm(300)


class Session:

    def __init__(self, ent, cwd, label):
        self.n = 0
        self.label = label
        self.p = subprocess.Popen([ent['command'], *ent['args']], cwd=cwd, env=env(), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.header = self.rpc('initialize', {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'independent-recheck', 'version': '1.0'}})
        self.rpc('notifications/initialized', None)
        self.tools = [t['name'] for t in self.rpc('tools/list', {})['tools']]
        out('MCP', label, self.header['serverInfo'], self.header['protocolVersion'], len(self.tools), self.tools)
        assert self.header['serverInfo']['name'] == 'chemview' and '公开文献' in self.header['instructions'] and ('老师' in self.header['instructions'])

    def rpc(self, method, args):
        p = self.p
        self.n += 1
        req = {'jsonrpc': '2.0', 'method': method}
        if args is not None:
            req.update(id=self.n, params=args)
        p.stdin.write(json.dumps(req, ensure_ascii=False) + '\n')
        p.stdin.flush()
        if args is None:
            return
        while (line := p.stdout.readline()):
            msg = json.loads(line)
            if msg.get('id') == self.n:
                assert not msg.get('error'), msg
                return msg['result']
        raise ValueError(p.stderr.read())

    def call(self, name, args=None, bad=False, imgfile=None):
        assert name in self.tools
        msg = self.rpc('tools/call', {'name': name, 'arguments': args or {}})
        values = msg['content']
        if bad:
            assert msg.get('isError'), msg
            out('Correct rejection', name, values[0]['text'][:125])
            return
        assert not msg.get('isError'), msg
        assert values[0]['type'] == 'text'
        value = json.loads(values[0]['text'])
        if args and args.get('image'):
            assert len(values) == 2 and values[1]['type'] == 'image'
            raw = base64.b64decode(values[1]['data'], validate=True)
            with Image.open(io.BytesIO(raw)) as image:
                dims = image.size
                image.verify()
            assert min(dims) > 32 and values[1]['mimeType'] == 'image/jpeg'
            out('Read image', name, args, 'size', dims, 'sha256', hashlib.sha256(raw).hexdigest())
            if imgfile:
                put(temp / 'images' / imgfile, raw)
        return value

    def close(self):
        self.p.stdin.close()
        exitcode = self.p.wait(timeout=15)
        assert exitcode == 0, (exitcode, self.p.stderr.read())


def overview(c):
    o = c.call('library_overview')
    assert len(c.tools) == 19 and {'read_visual', 'check_citations', 'insert_pptx', 'export_materials', 'assemble_html', 'set_personal_choice'}.issubset(c.tools)
    assert len(o['books']) == 5 and o['pages'] == 778 and (o['lessonCount'] == 65)
    assert sum(o['figures'].values()) == 4874 and sum(o['visuals'].values()) == 1369
    assert Path(o['application']) == app and Path(o['workspace']) == area
    assert all((Path(o[k]).is_file() for k in ['catalog', 'models', 'database']))
    out('overview', o['pages'], o['lessonCount'], o['visuals'], o['figures'])
    water = c.call('read_visual', {'id': 'lab/mol/H2O', 'geometry': True})['geometry']['lab/mol/H2O']
    assert water['source'] == 'NIST CCCBDB' and 104 < water['angles'][0][3] < 105
    hits = c.call('search_chemistry', {'query': '铜锌原电池 盐桥', 'limit': 6})['pages']
    assert 'B3-P14' in [hit.get('source', hit.get('id')) for hit in hits]
    out('Cross-host water geometry', water['angles'], 'salt bridge pages', [hit.get('source', hit.get('id')) for hit in hits])
    return o


def sqlcheck(o, c):
    f = Path(o['database'])
    initial = sha(f)
    db = sqlite3.connect(f.resolve().as_uri() + '?mode=ro', uri=True)
    db.execute('PRAGMA query_only=ON')
    assert db.execute('PRAGMA quick_check').fetchall() == [('ok',)]
    sql = re.search('```sql\\n(.*?)\\n```', (app / 'skill/references/database.md').read_text(), re.S).group(1)
    for statement in sql.split(';'):
        if not statement.strip():
            continue
        rows = db.execute(statement).fetchall()
        assert rows, statement
        out('SQL', statement.strip().splitlines()[0], len(rows), 'rows, example', str(rows[0])[:135])
    allquotes = [dict(source=s, quote=q) for s, q in db.execute('select source,evidence from lesson_steps order by source').fetchall()]
    assert len(allquotes) == 195
    for offset in range(0, len(allquotes), 75):
        r = c.call('check_citations', {'citations': allquotes[offset:offset + 75]})
        assert r['ok'] and all((x['ok'] for x in r['checked']))
    out('All', len(allquotes), 'independently queried SQL citations pass MCP check_citations')
    db.close()
    assert sha(f) == initial


def norm(s):
    return ''.join(unicodedata.normalize('NFKC', s).split())


def retrieval(c, o):
    assert '35 分钟' in str(c.call('read_plan', {'name': '空间结构与极性.docx'}))
    assert '教师文件 原内容' in str(c.call('read_plan', {'name': '本周 课件.txt'}))
    c.call('read_plan', {'name': '没有这个文件.docx'}, bad=True)
    topics = ['物质的量浓度 容量瓶', '布赫纳 发酵', '铜锌原电池 盐桥', '带电橡胶棒 液流偏转', '溴乙烷 水解 乙醇']
    hits = {}
    for b, q in enumerate(topics, 1):
        r = c.call('search_chemistry', dict(book=b, query=q, limit=5))
        assert r['pages'] and 'B' + str(b) + '-P' in str(r['pages'])
        hits[b] = [x['source'] if 'source' in x else x['id'] for x in r['pages']]
        out('MCP search', b, q, hits[b])
    assert hits[5][0] == 'B5-P117' and 'B2-P126' in hits[2] and ('B4-P57' in hits[4]) and ('B3-P14' in hits[3])
    save(W / 'query-results.json', hits)
    for b, book in enumerate(o['books'], 1):
        path = next((app / 'books').glob(f'*-0{b}.pdf'))
        assert sha(path) == book['sha256']
        with fitz.open(path) as pdf:
            assert len(pdf) == book['pages']
            pg = c.call('read_chemistry_page', {'source': hits[b][0], 'image': True}, imgfile=f'book{b}.jpg')
            assert pg['book'] == b and pg['paper'] == int(pg['id'].split('P')[1])
            plain = norm(pdf[pg['pdf'] - 1].get_text())
            index = norm(pg['text'])
            fragments = sorted(set(re.findall('[\\u4e00-\\u9fff]{5,}', index)), key=len, reverse=True)
            matches = [x for x in fragments if x in plain]
            assert matches, (b, pg['pdf'], pg['id'])
            quote = matches[0][:12]
            match = c.call('check_citations', {'citations': [dict(source=pg['id'], quote=quote)]})
            assert match['ok']
            out('Independent PDF text hit', book['short'], pg['id'], 'PDF', pg['pdf'], 'len', len(quote), 'fragment SHA-256', hashlib.sha256(quote.encode()).hexdigest()[:14])
    assert '422' in str(c.call('get_lesson', {'id': '422'}))
    assert '334' in str(c.call('trace_chemistry', {'from': '122', 'to': '334'}))
    fig = c.call('find_figures', {'query': '图2-2-17', 'book': 4})
    assert 'B4-P57#1' in str(fig)
    f = c.call('read_chemistry_page', {'figure': 'B4-P57#1', 'image': True}, imgfile='figure.jpg')
    out('Figure', f['figure']['code'], f['figure']['name'], f['location'])
    good = json.loads(re.search('`check_citations` 可使用 `([^\\n`]+)`', (app / 'skill/references/retrieval.md').read_text()).group(1))
    pos = c.call('check_citations', good)
    assert pos['ok'] and len(pos['checked']) == 2
    neg = c.call('check_citations', {'citations': [dict(source='B4-P56', figure='B4-P57#1'), dict(source='B4-P57', quote='教师确认这是一句测试用的虚假引文'), dict(source='B8-P88')]})
    assert not neg['ok'] and all((not x['ok'] for x in neg['checked']))
    out('Valid source results', [(x['ok'], x['credit']) for x in pos['checked']])
    out('Invalid source results', [(x['ok'], x['issue']) for x in neg['checked']])
    save(W / 'citations.json', dict(valid=pos, invalid=neg))
    segments = ['带电橡胶棒 液流偏转 四氯化碳', '水和二氧化碳 分子极性', '氨和水 键角 孤电子对', '极性键 电荷重心']
    prep = c.call('prepare_lesson', dict(segments=segments))
    assert [x['segment'] for x in prep['segments']] == segments
    for entry in prep['segments']:
        out('Teaching segment', entry['segment'], 'pages', len(entry['pages']), 'visuals', len(entry['visuals']), 'figures', len(entry['figures']))
        assert entry['pages'] and entry['visuals'] and ('B4-P' in str(entry))
    assert 'lab/mol/H2O/NH3' in str(c.call('find_visuals', {'query': '氨分子和水分子的键角'}))
    geo = c.call('read_visual', {'id': 'lab/mol/H2O/NH3', 'geometry': True, 'image': True}, imgfile='models.jpg')['geometry']
    assert sorted(geo) == ['lab/mol/H2O', 'lab/mol/NH3']
    for key, m in geo.items():
        a, b, d, ang = m['angles'][0]
        coords = [row[1:] for row in m['positions']]
        u = [x - y for x, y in zip(coords[a - 1], coords[b - 1])]
        v = [x - y for x, y in zip(coords[d - 1], coords[b - 1])]
        measured = math.degrees(math.acos(sum((x * y for x, y in zip(u, v))) / math.hypot(*u) / math.hypot(*v)))
        out('Recomputed angle', key, round(measured, 6), 'reported', ang, 'origin', m['source'], m['url'])
        assert abs(measured - ang) < 0.001
    for q in ['溴乙烷制乙醇', '溴乙烷制乙烯']:
        ans = c.call('find_visuals', dict(query=q, limit=4))
        reaction = ans[0]['reaction']
        assert q.split('制')[1] in str(reaction['products'])
        out('Reaction', q, ans[0]['id'], reaction['conditions'], reaction['sources'])
    demo = c.call('read_visual', dict(id='explore/x4-pairs', step=3, image=True), imgfile='pairs.jpg')
    assert demo['state']['source'] and demo['stateReference'] and ('linkedModels' in demo['visual'])
    out('Step', demo['state']['name'], demo['stateReference'])


def main():
    entries = [('Work', read(work / 'kimi.plugin.json')['mcpServers']['chemview'], work), ('Legacy', read(W / 'legacy-mcp.json')['mcpServers']['chemview'], home), ('Code', read(W / 'code_mcp.json')['mcpServers']['chemview'], home)]
    for label, ent, cwd in entries:
        with contextlib.closing(Session(ent, cwd, label)) as c:
            o = overview(c)
            if label == 'Code':
                save(W / 'overview.json', o)
                save(W / 'tool-list.json', c.tools)
                sqlcheck(o, c)
                retrieval(c, o)
    cap()
    out('MCP QUERY TESTS PASS')
if __name__ == '__main__':
    main()
