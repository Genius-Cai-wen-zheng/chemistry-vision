"""Recompute both direct citation rubrics without modifying either test run."""
import argparse,base64,collections,csv,gzip,json
from pathlib import Path
from pack_capture import NEW,sha,sha_bytes,read,dumps
def compare(home):
    f=home/'fixtures'
    focus=read(f/'focus.json')
    keys=read(f/'independent.json')
    also=read(f/'cross-volume-key.json')['alsoDirect']
    me=read(home/'raw/after.json')
    data=gzip.decompress((home/'assembly/after.json.gz').read_bytes())
    assert NEW==focus['manifest']==sha_bytes(data)
    manifest=json.loads(data)
    assert sha(f/'independent.json')==me['fixtureSha256']['independent']==focus['testsSha256']
    assert me['input']['work/chemview']==focus['binary']==manifest['binaries']['linux-amd64']
    for k,v in me['input'].items():
        if k.startswith('data/'): assert v==focus['indexDigests'][k]==manifest['files'][k],k
    installer={x['id']:x for x in focus['results']}
    replay={x['id']:x for x in me['cases'] if x['set']=='independent'}
    assert len(keys)==len(installer)==len(replay)==61
    rows=[]
    for ref in keys:
        key=ref['id'];a=installer[key];b=replay[key]
        assert ref['question']==b['question'] and ref['expected']==a['expected']==b['expected'],key
        assert a['pages']==b['actual']['candidates'],key
        primary=ref.get('primary')or[]
        extra=also.get(key,[])
        assert primary==b['primary']
        def rank(valid):
            return next((i for i,p in enumerate(a['pages'],1)if p in valid),0)
        rows.append(dict(id=key,question=ref['question'],primary=' '.join(primary),alsoDirect=' '.join(extra),
                    installer=' '.join(a['pages']),independent=' '.join(b['actual']['candidates']),
                    primaryRank=rank(primary),directRank=rank(primary+extra)))
    positive=[x for x in rows if x['primary']]
    changed=[r['id']for r in rows if r['primaryRank']!=r['directRank']]
    def summary(k):return {str(i):[x['id']for x in positive if x[k]==i] for i in [1,2,3,0]}
    metrics=dict(script=sha(Path(__file__)),manifest=NEW,host=focus['binary'],questions=sha(f/'independent.json'),
      installer=sha(f/'focus.json'),replay=sha(home/'raw/after.json'),alsoDirect=sha(f/'cross-volume-key.json'),
      identicalPageOrders=len(rows),positive=len(positive),primary=summary('primaryRank'),direct=summary('directRank'),changed=changed)
    return rows,metrics
def main(o):
    out=o.out;home=Path(__file__).resolve().parent
    rows,metrics=compare(home)
    manifest=json.loads(gzip.decompress((home/'assembly/after.json.gz').read_bytes()))
    out.mkdir(parents=True,exist_ok=False)
    pages=read(o.science/'page-bytes.json')['pages'];refs=[]
    for paper,pdf in [(44,50),(126,132)]:
        key='4/'+str(pdf);file='pages/'+key+'.js'
        s=o.dist/file
        blob=base64.b64decode(s.read_bytes().split(b'base64,',1)[1].split(b'"',1)[0],validate=True)
        assert sha(s)==pages[key]['js']==manifest['files'][file]
        assert sha_bytes(blob)==pages[key]['decoded']
        name='B4-P%d.webp'%paper
        (out/name).write_bytes(blob)
        refs.append(dict(id=name[:-5],file=name,source=file,sha256=sha_bytes(blob),sourceSha256=sha(s)))
    metrics['references']=refs
    with (out/'ratings.csv').open('x',newline='',encoding='utf-8-sig')as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    dumps(out/'comparison.json',metrics)
    print({k:{i:len(v)for i,v in metrics[k].items()}for k in ['primary','direct']},metrics['changed'])
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ['science','dist','out']:ap.add_argument('--'+k,type=Path,required=True)
    main(ap.parse_args())
