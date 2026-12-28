"""Re-evaluate all four offline classroom runs, then compare textbook-page behavior by ID.

In the checkout run this from source using the reproduction steps in README.md.
Requires the authorized R51 data and the Python dependencies of tools/entry_evidence.py.
"""
from collections import Counter
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE=Path(__file__).resolve().parent
TARGETS={'r50':'69350c6f0f146867','r51':'040ff1d015bc538d'}
ENGINES={'chromium':'chromium-loopback','firefox':'firefox-file-offline'}


def sha(f):
    return sha256(f.read_bytes()).hexdigest()


def archive(folder,source):
    for script,expected in [('entry_evidence','e0975e719191c4ab7de2fb1620717f70fa22321ee85f19a736551ea5365cc038'),
                           ('entryqa','03a6491a93119ba5471dcc557284bdc29b8763a10a2ff264745ae30a5a24d8c7')]:
        assert sha(source/'tools'/(script+'.py'))==expected
    reports={}
    for release,build in TARGETS.items():
        here=folder/release
        inputs=[here/'entry'/f'{engine}-{release}.json' for engine in ENGINES]
        indexed=here/'entry'/'entry.json'
        with TemporaryDirectory()as temporary:
            # Old and new versions have the same SQL, page images and library
            # index. Read all three against EACH version's frozen manifest.
            t=Path(temporary)
            (t/'distribution.json').write_bytes((here/'distribution.json').read_bytes())
            (t/'SHA256SUMS').write_bytes((here/'release.SHA256SUMS').read_bytes())
            subprocess.run([sys.executable,'-B',str(source/'tools/entry_evidence.py'),*map(str,inputs),
                '--dist',str(source/'dist'),'--repo',str(t),'--out',str(t/'entry.json')],check=True)
            assert (t/'entry.json').read_bytes()==indexed.read_bytes()
        info=json.loads(indexed.read_bytes())
        assert info['release']==sha(here/'distribution.json') and info['htmlCount']==1369
        for f,(engine,transport) in zip(inputs,ENGINES.items()):
            r=json.loads(f.read_bytes())
            assert r['snapshot']['build']==build and r['transport']==transport
            assert r['resources']==1369 and r['steps']==3535 and r['injections']==290
            assert r['snapshot']['sceneVersion']=='75ca6398b267311f'
        reports[release]=dict(manifest=info['release'],summary=sha(indexed),htmlSet=info['htmlSetDigest'],
            browsers=info['evidence'],checks={q['id']:q for q in json.loads(inputs[0].read_bytes())['checks']})
    return reports


def compare(before,after,document):
    fields=('length','confirmed','images','buttons','opened')
    same=Counter()
    total=Counter()
    rows=io.StringIO(newline='')
    csvfile=csv.writer(rows,quoting=csv.QUOTE_ALL)
    csvfile.writerow(('素材 ID','名称','关联课目','主参考页','补充参考页','步骤数','参考图数','直接入口数','实际打开图次数（每浏览器）',
                      '跨版原图和跳转核对','R50 导出文件 SHA-256','R51 导出文件 SHA-256'))
    def cell(s):
        return "'"+s if s.startswith(('=','+','-','@')) else s
    assets=document['assets']
    assert len(assets)==len(before)==len(after)==1369
    assert set(before)==set(after)=={m['id'] for m in assets}
    for asset in assets:
        k=asset['id']
        a,b=before[k],after[k]
        for field in fields:
            assert a[field]==b[field],(k,field)
        def events(row):
            return Counter((tag,n) for tag,n,_ in row['events'])
        assert events(a)==events(b),(k,'events')
        expected=[asset['source'],*asset.get('additional',[])]
        assert set(expected)==set(b['images'])
        n=b['length']
        assert a['confirmed']==b['confirmed']==n==asset.get('stepCount',0)
        same[asset['kind']]+=1
        total.update(dict(opened=len(b['opened']),images=len(expected),buttons=len(b['buttons']),
            directStates=sum(map(len,b['buttons'].values())),steps=n,changedHTML=int(a['sha256']!=b['sha256'])))
        csvfile.writerow([cell(str(q)) for q in (k,asset['name'],' '.join(asset['lessons']),expected[0],' '.join(expected[1:]),
            n,len(expected),len(b['buttons']),len(b['opened']),'一致',a['sha256'],b['sha256'])])
    assert total['images']==2833 and total['steps']==3535 and total['opened']==4611
    return dict(assets=sum(same.values()),byKind=dict(same),perBrowser=dict(total)),rows.getvalue().encode('utf-8-sig')


def verify_faults(traces,document):
    from copy import deepcopy
    key=next(k for k,b in traces.items() if b['length']>=2 and b['buttons'])
    def mutate(q,kind):
        if kind=='title':next(iter(q['opened'].values()))['title']='错页'
        elif kind=='digest':q['images'][next(iter(q['images']))]='0'*64
        elif kind=='button':q['buttons'].pop(next(iter(q['buttons'])))
        elif kind=='events':q['events'].pop()
        elif kind=='count':q['confirmed']-=1
    results=[]
    for kind in ['title','digest','button','events','count']:
        sample=dict(traces)
        sample[key]=deepcopy(traces[key])
        mutate(sample[key],kind)
        try:compare(traces,sample,document)
        except AssertionError as exc:
            assert exc.args and exc.args[0][0]==key,(kind,exc)
            results.append([key,kind,'rejected'])
        else:raise AssertionError(('accepted injected error',key,kind))
    return results


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--source',type=Path,default=Path.cwd())
    ap.add_argument('--out',type=Path,default=Path('work/entry-crosscheck'))
    opt=ap.parse_args()
    assert __debug__ and not opt.out.exists(),'choose a fresh output directory and run without -O'
    folder=HERE.parent
    document=json.loads((opt.source/'dist/data/library.json').read_bytes())
    versions=archive(folder,opt.source.resolve())
    early,current=[v.pop('checks') for v in versions.values()]
    data,csv_bytes=compare(early,current,document)
    data['faults']=verify_faults(current,document)
    data['versions']=versions
    data['sha256']=sha256(csv_bytes).hexdigest()
    opt.out.mkdir(parents=True)
    (opt.out/'entries.csv').write_bytes(csv_bytes)
    (opt.out/'entries.json').write_text(json.dumps(data,ensure_ascii=False,indent=1)+'\n',encoding='utf-8')
    print(data['assets'],data['perBrowser'],len(data['faults']),'detector controls rejected')


if __name__=='__main__':main()
