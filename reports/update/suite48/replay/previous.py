"""Grab only historical metadata and the exact original decode record."""
import csv,hashlib,json,zipfile,argparse
from pathlib import Path
from collections import Counter
def prior(old,dst):
    cat=json.loads((dst/'catalog.json').read_text())
    assert hashlib.file_digest((old/'raw.zip').open('rb'),'sha256').hexdigest()==cat['sha256']['raw.zip']
    with (dst/'historical-keys.csv').open(encoding='utf-8-sig',newline='')as f:
        orig={(x['group'],x['id']):x for x in csv.DictReader(f)}
    with zipfile.ZipFile(old/'raw.zip') as z:
        data=json.loads(z.read('history.json'))
        media=z.read('before/r40/media.json')
        assert hashlib.sha256(media).hexdigest()=='2e00db69146a465da70875454044f2934a642daa58bad22c953c53c55993a1a2'
        archived=json.loads(media)
        assert 'videoReuse'not in archived and archived['counts']=={'通过':1369}
        (dst/'before-media.json').write_bytes(media)
    assert len(set((v['probe'],v['id'])for v in data))==len(data)==181
    selected=[]
    for v in data:
        group=v.get('retestedIn',v['probe']);h=orig[group,v['id']]
        assert h['severity'] in ('P0','P1','P2')
        row={k:v[k] for k in ('probe','id','severity','title','defect','priorVersion')}
        row.update(group=group,caseSeverity=h['severity'],category=h['type'],batch=h['batch'])
        selected.append(row)
    print(dict(Counter(r['batch']for r in selected)))
    (dst/'history.json').write_text(json.dumps(selected,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--old',type=Path,required=True);p.add_argument('--control',type=Path,required=True)
    o=p.parse_args();prior(o.old,o.control)
