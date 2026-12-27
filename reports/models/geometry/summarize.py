"""Collect evidence from independent static, browser and axis checks without relying on a single path."""
import collections,json,hashlib
from pathlib import Path
base=Path(__file__).resolve().parent
def read_json(file):return json.loads((base/file).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
glb=read_json('glb-results.json')
assert not glb['issues']
geo=read_json('glb-digests.json')
models=read_json('runtime-snapshot.json')
assert set(geo)==set(models)
report=dict(geometry=glb['totals'],maximumGeometryError=glb['maxerr'],intersections=glb['issues'],captures={})
for mode in ('software','gpu'):
    totals=collections.Counter();frames=0;versions=[]
    for key in ('capture','added'):
        path=f'{key}-{mode}/'
        data=read_json(path+'log.json');results=read_json(path+'scores.json')
        assert not data['blocked'] and not data['errors']
        assert all(u.startswith('http://127.0.0.1:3547/') for u in data['assets'])
        assert results['frames']==len(data['observations'])
        assert all(v['frame']==w['frame'] for v,w in zip(results['frames_detail'],data['observations']))
        if 'app_sha256' not in data:assert data['start']['dist/app.js']==data['end']['dist/app.js']
        versions.append(data.get('app_sha256',data['start']['dist/app.js']))
        totals.update(results['summary']);frames+=results['frames']
    assert frames==88 and not totals['far'] and not totals['wrong_clicks']
    if mode=='software':assert totals['raw']==0
    report['captures'][mode]=dict(bundles=versions,frames=frames,totals=dict(totals))
axes=max((base).glob('axes-*/checks.json'),key=lambda p:p.stat().st_mtime)
results=read_json(axes)
assert len(results['batch'])==2
for row in results['batch']:
    assert row['c60']['pass'] and not row['c60']['external'] and not row['axes']['external'] and not row['axes']['errors']
    assert len(row['axes']['checks'])==2 and all(c['pass'] for c in row['axes']['checks'])
report['axes']=str(axes.relative_to(base))
report['ui_bundles']=list(dict.fromkeys(row[t]['app_sha256'] for row in results['batch'] for t in ('axes','c60')))
report['snapshot_sha256']=digest(base/'runtime-snapshot.json')
(base/'summary.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print(report)
