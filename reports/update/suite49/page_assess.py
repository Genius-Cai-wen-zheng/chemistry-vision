"""Verify unmodified browser evidence for a supplementary PDF-page control check."""
import json,hashlib,sys,argparse
from collections import Counter
from pathlib import Path
def sha(f):
    with f.open('rb')as x:return hashlib.file_digest(x,'sha256').hexdigest()
def load(f):return json.loads(f.read_text())
def compare(folder,script,proofs=False):
    src=load(folder/'pages.json')
    assert src['finished'] and src['unchanged'] and src['script']==sha(script)
    cases=[];files={}
    for s in src['sessions']:
        width,height=s['size'];name=s['engine']+'-'+str(width)
        actual=s['numbers']
        for pic in [*s['screens'].values(),*actual.values()]:
            p=folder/pic['file']; assert p.parent==folder and sha(p)==pic['sha256']
            assert p.name not in files
            files[p.name]=pic['sha256']
        if s.get('error') is not None:
            cases.append(dict(id=name,conclusion='未完成',cause=s['error'],evidence=s['screens']))
            continue
        assert not s['errors'] and not s['external'] and s['online'] is False
        assert s['source']==s['returned'] and '108' in s['source']
        assert list(actual)==['114','113','114b','14','99','100','152']
        observed={}
        # Firefox draws a native spinner. Exclude only ink preserved identically across every number.
        marks=[g for g in actual['114']['ink']['runs'] if g['left']>0.5*actual['114']['ink']['width'] and
               all(g in item['ink']['runs'] for item in actual.values())]
        for label,x in actual.items():
            n=label.rstrip('b')
            assert x['value']==n and x['image']>0 and x['href']=='books/26-Chemistry-01.pdf#page='+n
            assert not x['active'] and all(size[-1] for size in x['targets'])
            assert [t[0] for t in x['targets']]==['pv:-1','pgNum','pv:1']
            if n=='114':
                assert '108' in x['header'] and '108' in x['status']
            if proofs:
                from page_number import ink
                assert ink(folder/x['file'])==x['ink']
            runs=[g for g in x['ink']['runs'] if g not in marks]
            glyph=runs[len(n)-1] if len(runs)>=len(n) else None
            observed[label]=dict(overflow=x['scroll']-x['client'],glyph=glyph,file=x['file'])
        focus=observed['114'];control=observed['14'];last=focus['glyph'];base=control['glyph']
        overflow=[k for k,v in observed.items() if v['overflow']>0]
        if last is not None and base is not None:
            ratios=[round(last[k]/base[k],3) for k in ('width','height','pixels')]
            if ('114'in overflow and '114b'in overflow and '14'not in overflow and max(ratios[0:2])<0.80):
                verdict='失败'
            elif not overflow and min(ratios[0:2])>=0.80:
                verdict='通过'
            else:verdict='需查原图'
        elif last is None and base is not None and '114'in overflow and '114b'in overflow and '14'not in overflow:
            verdict='失败';ratios=[0,0,0]
        else:ratios=None;verdict='需查原图'
        cases.append(dict(id=name,engine=s['engine'],version=s['version'],size=[width,height],
            cssWidth=actual['114']['width'],client=actual['114']['client'],scroll=actual['114']['scroll'],overflow=overflow,
            invariantMarks=marks,inkRatios114vs14=ratios,numbers=observed,conclusion=verdict))
    assert len(set(x['id']for x in cases))==len(cases)
    assert set(files)=={p.name for p in folder.glob('*.png')}
    return dict(id='explore/x1-walk132/#pgNum',severity='P2',expected='114 及相邻三位数在页码框中完整可辨，翻页、输入和关闭正确。',stamp=src['stamp'],
        input=src['files'],source=sha(folder/'pages.json'),files=files,cases=cases,counts=dict(Counter(x['conclusion']for x in cases)))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--pages',type=Path,required=True)
    ap.add_argument('--proofs',action='store_true')
    ap.add_argument('--out',type=Path,required=True)
    o=ap.parse_args();result=compare(o.pages,Path(__file__).parent/'page_number.py',o.proofs)
    with o.out.open('x')as f:json.dump(result,f,ensure_ascii=False,indent=1)
    print(result['counts'])
    for c in result['cases']:print(c['id'],c.get('overflow'),c.get('inkRatios114vs14'),c['conclusion'])
