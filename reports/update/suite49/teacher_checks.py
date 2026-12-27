"""Reconstruct the additional desktop evidence using the standard library only."""
from pathlib import Path
from collections import Counter
import argparse,zipfile,gzip,json,re,io,csv,hashlib
from pack_capture import sha,sha_bytes,dumps,read,checked,NEW
from comparisons import write
from inputs import SAMPLES,GROUPS
from page_assess import compare
def release(root,sc):
    post=read(root/'inputs.json');raw=gzip.decompress((root/'assembly/after.json.gz').read_bytes())
    assert post['manifest']==sha_bytes(raw)==NEW and post['probe']==sha(root/'inputs.py')
    manifest=json.loads(raw);m=manifest['files'];fixture=read(root/'replica.json')
    assert post['stamp']==fixture['stamp']and post['entries']==len(m)
    assert post['totalBytes']==read(root/'assembly/result.json')['expanded']
    assert post['pairs']==sha_bytes(''.join(v+'  '+k+'\n'for k,v in sorted(m.items())).encode())
    assert post['localImages']==778 and post['sourcePages']==sha(sc/'page-bytes.json')
    assert post['application']['work/chemview']==manifest['binaries']['linux-amd64']
    assert post['application']['dist/chemview.exe']==manifest['binaries']['windows-amd64']
    for k,h in fixture['routeSha256'].items():assert post['application']['dist/'+k]==h
    assert post['distFiles']==len(set(m)|{'pages/'+k+'.webp'for k in read(sc/'page-bytes.json')['pages']}|
                                  set(fixture['routeSha256'])|{'chemview.exe'})
    assert post['zipSha256']==sha(root/'fixture.zip')
    with zipfile.ZipFile(root/'fixture.zip')as z:
        assert set(z.namelist())==set(SAMPLES)==set(post['selection']) and len(z.namelist())==len(SAMPLES)
        for k in SAMPLES:assert sha_bytes(z.read(k))==post['selection'][k]==post['exports']['presentation/'+k]['sha256']
    return post,m
def edge_checks(root,sc,m,stamp):
    first=read(root/'edges/results.json')
    assert first['version']==stamp and first['script']==sha(root/'edges.py')
    group=read(root/'fit/results.json');assert group['version']==stamp
    assert group['script']==sha(root/'fit.py') and group['probe']==first['probe']==sha(root/'page_number.py')
    assert group['source']==first['source']
    for k,v in group['source'].items():assert m[k]==v
    pages=read(sc/'page-bytes.json')['pages']
    sequence=[('初入',114),('1',1),('0',1),('-1',1),('',1),('1.5',1),('152',152),('153',152),('999',152),('114',114)]
    actions=['rzoom:1','rzoom:-1','rotPage','rzoom:1','resetPage','rotPage','rotPage','rotPage','maskPage','maskPage','togglePage','togglePage']
    def check(v,n):
        assert v['hash']==pages['1/'+str(n)]['decoded']and v['value']==str(n)
        assert v['href']=='books/26-Chemistry-01.pdf#page='+str(n)and v['disabled']==[n==1,n==152]
        assert all(min(w,h)>=44 and hit for _,w,h,hit in v['targets'])
        assert v['mode']=='numeric'and v['limits']==['1','152']and v['scroll']<=v['client']
    rows=[]
    for d in first['sessions']:
        assert d['env']['size']==[1024,600]and d['result']=='失败'and d['exception']=='AssertionError'
        assert [(v['text'],v['expected'])for v in d['items']]==sequence
        for v in d['items']:check(v['observed'],v['expected'])
        assert [a['action']for a in d['actions']]==['rzoom:1','rzoom:-1','rotPage','resetPage']
        rotated,actual=[a['observed']for a in d['actions'][-2:]]
        assert rotated['transform']==actual['transform']and 'rotate(90deg)'in actual['transform']
        assert actual['size']==rotated['size']and actual['size']!=d['items'][-1]['observed']['size']
        for v in d['shots'].values():assert sha(root/'edges'/checked(v['file']))==v['sha256']
    for d in group['sessions']:
        assert d['env']['size']==[1024,600]and d['env']['dpr']==1 and not d['env']['online']
        assert not any(d[k]for k in ('external','failed','errors'))and d['result']=='通过'
        assert [(v['text'],v['expected'])for v in d['items']]==sequence and [v['action']for v in d['actions']]==actions
        for f in d['shots'].values():assert sha(root/'fit'/checked(f['file']))==f['sha256']
        for v in d['items']:
            if 'typed'in v:assert v['typed']==v['text']
            check(v['observed'],v['expected'])
        initial=d['items'][0]['observed']
        for i,a in enumerate(d['actions']):
            if i==10:
                assert a['disabled']and '原图'in a['text']and '角标'in a['text']
                continue
            v=a['observed'];check(v,114)
            if i==0:assert v['size'][0]>1.2*initial['size'][0]
            if i==2:assert 'rotate(90deg)'in v['transform']
            if i in [1,7,11]:assert v['size']==initial['size']and v['transform']==initial['transform']
            if i in [8,9]:assert v['mask']==(i==8)
            if i==3:assert v['size'][0]>1.2*d['actions'][2]['observed']['size'][0]
            if i==4:
                assert v['fitLabel']=='适应页面'and v['size']==d['actions'][2]['observed']['size']
                x,y,w,h=v['bounds'];l,t,W,H=v['frame']
                assert x>=l-1 and y>=t-1 and x+w<=l+W+1 and y+h<=t+H+1
                assert abs((x+w/2)-(l+W/2))<=1 and abs((y+h/2)-(t+H/2))<=1 and min(abs(w-W),abs(h-H))<=1
            if i in (4,5,6,7):assert 'rotate('+str([90,180,270,0][i-4])+'deg)' in v['transform']
        assert d['header']==d['returned']and '108'in d['header']
        rows.append(dict(engine=d['engine'],input=len(sequence)-1,actions=len(actions),pages=[r['expected']for r in d['items']]))
    assert {r['engine']for r in rows}=={'chromium','firefox'}
    return rows
def rendering(root,m,stamp):
    blocks={}
    for name,script,desired in [('retry','page_retry.py',1),('narrow','narrow.py',4)]:
        folder=root/('page-'+name);raw=read(folder/'pages.json')
        assert raw['wrapper']==sha(root/script)
        assert raw['stamp']==stamp and all(m[k]==v for k,v in raw['files'].items())
        checked=compare(folder,root/'page_number.py')
        assert checked==read(root/('pages-'+name+'.json'))
        assert len(checked['cases'])==desired
        blocks[name]=dict(counts=checked['counts'],results=[{'id':r['id'],'status':r['conclusion'],
            'hits':len(s['numbers']),'minSize':min((min(q[1:3])for x in s['numbers'].values()for q in x['targets']),default=None),
            'problem':r.get('cause')}for r,s in zip(checked['cases'],raw['sessions'])])
    return blocks
def archive(root,prior,sc,project=None):
    post,m=release(root,sc)
    docs={};exports=post['exports']
    actualFiles={**{'dist/'+k:v for k,v in m.items()},**post['application'],**post['inputs']}
    sources=post['probeSha256']
    if project:
        for k,v in sources.items():assert sha(project/'acceptance'/k)==v,k
        for k,v in post['inputs'].items():assert sha(project/k)==v,k
    stats={};rows=[];files=[];ink=Counter()
    with zipfile.ZipFile(prior/'raw.zip')as z:
        old={name:json.loads(z.read('raw/'+name+'.json'))for name in GROUPS}
    for name in GROUPS:
        doc=docs[name]=read(root/'raw'/(name+'.json'))
        assert doc['versionAtStart']==doc['versionAtFinish']==post['stamp']
        assert doc['probeSha256']==old[name]['probeSha256']
        assert all(sources[k]==v for k,v in doc['probeSha256'].items())
        assert [r['id']for r in doc['cases']]==[r['id']for r in old[name]['cases']]
        assert len({r['id']for r in doc['cases']})==len(doc['cases'])
        for k,v in doc['input'].items():
            if k=='V02.html':assert v==exports['inline-export/V02.html']['sha256']
            elif '/raw/'in k:
                f=k.rsplit('/raw/',1)[1];assert exports[f]['sha256']==v,f
            else:assert actualFiles[k]==v,k
        for r in doc['cases']:
            f=checked(r['evidence']);data=r['actual']
            if f in exports:
                h=exports[f]['sha256']
                if (root/'raw'/f).is_file():assert sha(root/'raw'/f)==h
            else:h=sha(root/'raw'/f)
            rows.append({'组别':name,'编号':r['id'],'严重性':r['severity'],'预期':r['expected'],'操作':r['steps'],
                         '本轮判断':r['conclusion'],'实际记录':'raw/'+name+'.json','原旁证或再导出文件':f,'SHA-256':h})
            if name in ('app-pen','app-fast')and 'final'in data:
                final=data['final'];assert not final['open'] and not final.get('locked') and not final['online']
                assert final['id']=='lab/mol/CH4'
                ev=[v['name']for v in data['events']if v['target']=='inkTool:end' and v['trusted']]
                assert 'pointerdown'in ev and 'pointerup'in ev
                ink[name+'/'+r['id'].split('/')[0]]+=1
        net=doc.get('network')
        if net:
            assert not any(net[k]for k in ('external','failed','pageErrors'))
            for k,v in net['localFiles'].items():
                if k in ('V02.html','V04.html'):assert exports['inline-export/'+k]['sha256']==v
                else:assert m[k]==v,k
        assert doc['counts']==dict(Counter(x['conclusion']for x in doc['cases']))
        stats[name]=doc['counts']
    for key in ['review-sources','step-pages']:
        net=read(root/'raw'/(key+'.json'))['network']
        assert not any(net[k]for k in ('external','failed','pageErrors'))
        for k,v in net['localFiles'].items():assert m[k]==v,k
    for name in ['portable','inline-export','presentation']:
        for a,b in zip(old[name]['cases'],docs[name]['cases']):
            k=b['id'];val=b['actual']
            if name=='portable':
                f=val.get('file','')
                if f and re.fullmatch(r'V\d\d\.html',f):
                    assert val['protocol']=='file:'and not val['online']and min(val['originalSize'])>0
                    dest='presentation/'+f
                    before,now=[next(v for key,v in x[name]['input'].items()if key.endswith('/'+dest)) for x in (old,docs)]
                else:continue
            else:
                if name=='presentation' and not k.startswith('PPTX/'):continue
                dest=('inline-export/'if name=='inline-export'else'presentation/')+val['file']
                before=a['actual']['sha256'];now=val['sha256']
            assert now==exports[dest]['sha256']
            files.append({'组别':name,'课件或插入对象':k,'文件':dest,'R48 SHA-256':before,'R49 SHA-256':now,
                          '两版字节':'一致' if before==now else '有变化','字节数':exports[dest]['bytes']})
    assert len(files)==24
    assert docs['presentation']['deckHash']==post['selection']['集成验证.pptx']
    for doc in [docs['browser-modes']]:
        for r in doc['cases']:
            v=r['actual'];assert v['initial']['hash']!=v['dragged']['hash']and v['initial']['hash']==v['reset']['hash']
            assert not any(v[k]for k in ('network','loadsFailed','errors'))
            assert all(m[k]==h for k,h in v['inputs'].items())
    trips=next(x['actual']['trips']for x in docs['portable']['cases']if x['id']=='HTML/iframe')
    assert len(trips)==3 and all(t['movedPixels']>1000 and t['returnedDiff']<150 and t['pausedChange350ms']<150 for t in trips)
    for p,expected in [('unconfirmed','待实机验证'),('synthetic-failure','失败')]:
        doc=read(root/('raw/field-export/'+p+'.json'))
        assert all(doc[k]==post['stamp'][k]for k in post['stamp'])
        assert not doc['hardwareConfirmed']and doc['screenResponseMs']is None and doc['offlineColdStartMs']is None
        assert len(doc['cases'])==8 and doc['conclusion']==expected
        assert [x['id']for x in doc['cases']if x['conclusion']!='待实机验证']==([]if p=='unconfirmed'else['TOUCH'])
    metrics=dict(counts=stats,samples=len(rows),files=len(files),unchanged=sum(x['两版字节']=='一致'for x in files),gestures=dict(ink),
        extraPages=rendering(root,m,post['stamp']),edges=edge_checks(root,sc,m,post['stamp']))
    return rows,files,metrics
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ['root','prior','science']:ap.add_argument('--'+k,type=Path,required=True)
    ap.add_argument('--project',type=Path)
    o=ap.parse_args();rows,files,data=archive(o.root,o.prior,o.science,o.project)
    write(rows,o.root/'teaching.csv');write(files,o.root/'exported.csv');dumps(o.root/'teaching.json',data)
    print('teaching rows',len(rows),'applications',data['counts'],'files',data['unchanged'],'of',len(files),'pen',data['gestures'])
    print(data['extraPages'],data['edges'])
