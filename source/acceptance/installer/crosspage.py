"""Trace directed searches, conditions, raw PDF sources and image metadata."""
from mcpqa import *


def trace(c):
    results = []
    for q, sub, prod, condition in [('溴乙烷 水解 乙醇', '溴乙烷', '乙醇', '氢氧化钠水溶液'), ('溴乙烷→乙醇', '溴乙烷', '乙醇', '氢氧化钠水溶液'), ('溴乙烷制乙醇', '溴乙烷', '乙醇', '氢氧化钠水溶液'), ('溴乙烷 消去 乙烯', '溴乙烷', '乙烯', '氢氧化钾的乙醇溶液'), ('溴乙烷制乙烯', '溴乙烷', '乙烯', '氢氧化钾的乙醇溶液')]:
        candidates = c.call('search_chemistry', dict(query=q, book=5, limit=5))['pages']
        pages = [x.get('source', x.get('id')) for x in candidates]
        visual = c.call('find_visuals', dict(query=q, limit=4))[0]
        rx = visual['reaction']
        assert any((item['name'] == sub for item in rx['reactants']))
        assert any((item['name'] == prod for item in rx['products']))
        assert condition in rx['conditions'] and '加热' in rx['conditions']
        assert 'B5-P117' in rx['sources']
        if prod == '乙醇':
            assert {'B5-P55', 'B5-P57'}.issubset(rx['sources'])
        else:
            assert 'B5-P56' in rx['sources']
        out('Search', q, pages, visual['id'], rx['conditions'], rx['sources'])
        results.append(dict(query=q, rankedPages=pages, topVisual=visual['id'], reaction=rx))
    save(W / 'direction.json', results)
    assert all((row['rankedPages'][0] == 'B5-P117' for row in results))
    figures = c.call('find_figures', dict(book=5, query='图3-1-4'))
    assert 'B5-P117#1' in str(figures)
    records = []
    good = [dict(source='B5-P117', figure='B5-P117#1'), dict(source='B5-P57', figure='B5-P57#1')]
    wrong = [dict(source='B5-P55', figure='B5-P117#1'), dict(source='B5-P117', figure='B5-P57#1'), dict(source='B5-P55', quote='1-溴乙烷的取代反应')]
    quotes = {55: '1-溴丙烷的取代反应', 56: '发生消去反应，生成丙烯', 57: '卤代烃的制备与性质', 117: '官能团之间的相互转化示例'}
    with fitz.open(next((app / 'books').glob('*-05.pdf'))) as pdf:
        for page, excerpt in quotes.items():
            source = 'B5-P' + str(page)
            file = f'organic-{page}.jpg'
            data = c.call('read_chemistry_page', dict(source=source, image=True), imgfile=file)
            assert data['paper'] == page and data['book'] == 5 and (data['pdf'] == page + 7)
            assert norm(excerpt) in norm(data['text']) and norm(excerpt) in norm(pdf[data['pdf'] - 1].get_text())
            good.append(dict(source=source, quote=excerpt))
            records.append(dict(page=page, pdf=data['pdf'], source=source, imageSha256=sha(temp / 'images' / file), directPdfMatch=True))
        for f in good[:2]:
            r = c.call('read_chemistry_page', dict(**f, image=True), imgfile=f['source'] + '-fig.jpg')
            out('Figure', r['figure']['name'], r['figure']['code'], r['location'])
            assert r['figure']['code'] == f['figure']
    pos = c.call('check_citations', dict(citations=good))
    neg = c.call('check_citations', dict(citations=wrong))
    assert pos['ok'] and all((item['ok'] for item in pos['checked']))
    assert not neg['ok'] and all((not item['ok'] for item in neg['checked']))
    save(W / 'crosspage.json', dict(records=records, correct=pos, rejected=neg))
    out('Checked', len(good), 'valid page/figure/quote records and rejected', len(wrong), 'mismatches')
    out('CROSS-PAGE PASS')
if __name__ == '__main__':
    entry = read(W / 'code_mcp.json')['mcpServers']['chemview']
    with contextlib.closing(Session(entry, home, 'Code')) as c:
        trace(c)
