"""Join the scientific source inventory to primary evidence IDs, without assigning overall pass marks."""
from pathlib import Path
import csv,hashlib,io,json
from collections import Counter
from page_assess import sha,load
def source_rows(sc):
    with (sc/'assets.csv').open(encoding='utf-8-sig',newline='')as f:
        rows=list(csv.reader(f))
    assert len({r[0] for r in rows[1:]})==len(rows)-1
    return rows
def fields(index):
    includes={'sweep':'逐页打开','media':'媒体检查','models':'模型坐标或组合','semantics':'分子语义','units':'GLB 单位及出处',
      'solid-readings-auto':'自动绘制点测','solid-readings-webgl':'WebGL 点测',
      'explore':'探究图解','step-references':'探究分步出处','panels':'探究回放'}
    return {k:v for k,v in includes.items() if k in index}
def groups_for(k,tag):
    out={'sweep':[k],'media':['media/'+k]}
    if tag in ('mol','solid','compare'):out['models']=[k]
    if tag in ('mol','solid'):out['units']=[k]
    if tag=='mol':out['semantics']=[k]
    if tag=='solid':
        for g in ('solid-readings-auto','solid-readings-webgl'):
            out[g]=[k+'/'+op for op in ('tap','numbers','labels','reset')]
    if tag=='extra':
        out.update(explore=[k],panels=['replay/'+k])
        out['step-references']=[k]
    return out
def render(src,kinds,known,records):
    labels=fields(known)
    rows=[src[0]+['类别代码',*labels.values()]];c=Counter();s=Counter()
    for old in src[1:]:
        k=old[0];tag=kinds[k];queries=groups_for(k,tag)
        cols=[]
        for code in labels:
            keys=queries.get(code)
            if keys is None:
                cols.append('');continue
            c[code]+=1
            notes=[]
            for ident in keys:
                current=records.get((code,ident))
                if current is None:
                    notes.append('未取得结果');continue
                s[code]+=1
                notes.append(str(current['seq'])+'·'+current['conclusion'])
            cols.append(' / '.join(notes))
        rows.append(old+[tag,*cols])
    assert set(kinds)=={r[0]for r in src[1:]}
    f=io.StringIO(newline='');csv.writer(f).writerows(rows)
    data=f.getvalue().encode('utf-8-sig')
    return data,dict(assets=len(rows)-1,kinds=dict(Counter(kinds.values())),groups=dict(labels),assetCount=dict(c),recordsCount=dict(s),
                sha256=hashlib.sha256(data).hexdigest())
def generate(sc,out,groups,records,app=None):
    lib=(app or Path.cwd())/'dist/data/library.json';manifest=load(lib)
    kinds={a['id']:a['kind']for a in manifest['assets']}
    rows=source_rows(sc)
    versions={x[-1]for x in rows[1:]}
    assert versions=={groups['books']['versionAtStart']['build']}
    assert sha(lib)==groups['books']['input']['dist/data/library.json']
    if 'sweep'in groups:
        assert sha(lib)==groups['sweep']['input']['dist/data/library.json']
        assert set(kinds)=={v['id']for v in groups['sweep']['cases']if v['id']!='browser/session'}
    if 'media'in groups:
        assert {'media/'+k for k in kinds}=={v['id']for v in groups['media']['cases']}
    data,details=render(rows,kinds,groups,records)
    details.update(scienceSha256=sha(sc/'assets.csv'),librarySha256=sha(lib))
    assert details['kinds']==groups['books']['inventory']['kinds']
    (out/'assets.csv').write_bytes(data)
    return details
def verify(sc,folder,details,current,science_hash,app):
    assert details['scienceSha256']==science_hash['assets.csv']
    assert details['librarySha256']==load(sc/'books.json')['input']['dist/data/library.json']
    if app:
        assert details['librarySha256']==sha(app/'dist/data/library.json')
    source=source_rows(sc);i=len(source[0])
    kinds={row[0]:row[i]for row in source_rows(folder)[1:]}
    data,stats=render(source,kinds,{k[0]for k in current},current)
    assert data==(folder/'assets.csv').read_bytes()
    assert all(details[k]==v for k,v in stats.items())
    assert stats['kinds']==load(sc/'books.json')['inventory']['kinds']
    return stats
