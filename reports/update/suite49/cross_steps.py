"""Check both fresh button clicks and all exercise sources against the reference sheet.
Read-only analyzer. It does not rely on aggregate outcomes for any row."""
import argparse,csv,gzip,json,io,re,collections
from pathlib import Path
from pack_capture import sha,sha_bytes,read,dumps,OLD,NEW
def connect(root,prior,pagebytes):
    data=gzip.decompress((root/'assembly/after.json.gz').read_bytes())
    assert sha_bytes(data)==NEW
    manifest=json.loads(data)['files']
    olddata=gzip.decompress((root/'assembly/before.json.gz').read_bytes())
    assert sha_bytes(olddata)==OLD
    old=json.loads(olddata)['files']
    paper=read(pagebytes)['pages']
    with prior.open(encoding='utf-8-sig')as src:
        ref={(r['资源编号'],int(r['步骤'])):r for r in csv.DictReader(src)}
    assert len(ref)==434
    def online(name):
        doc=read(root/'raw'/(name+'.json'))
        assert doc['versionAtStart']==doc['versionAtFinish']==read(root/'assembly/result.json')['stamp']
        for k,v in doc['input'].items():assert k.startswith('dist/')and manifest[k[5:]]==v,k
        assert all(r['conclusion']=='通过' for r in doc['cases'])
        return doc
    ex=online('review-sources');app=online('step-pages')
    exercises={}
    for entry in ex['cases']:
        v=entry['actual'];k=entry['id']
        if 'states'not in v:continue
        file='data/media/'+v['stepFile']
        assert manifest[file]==old[file]==v['fileSha256'],k
        assert v['restore'] and not v['misaligned'] and v['reset']['bar']==v['reset']['label']
        for state in v['states']:
            key=k,state['no'];assert key not in exercises
            exercises[key]=state
    rows={};presets=set();changed=set();bookSets=collections.Counter()
    for entry in app['cases']:
        v=entry['actual'];k=entry['id']
        if 'clicked' not in v:continue
        file='data/media/'+v['stepFile']
        assert manifest[file]==old[file]==v['stepsHash']
        assert len(v['initial'])==2 and v['initial']==v['reset'] and v['reset'][0][0]==v['reset'][1][0]
        presets.add(k)
        for state in v['clicked']:
            no=state['sequence'];key=k,no;prev=ref[key];p=state['paper'];pdf=state['pdf']
            assert key not in rows
            assert str(pdf)==prev['PDF 页']and str(p)==prev['纸书页']
            vol=int(prev['教材册次']);bookSets[vol]+=1
            expected=f'B{vol}-P{p}';action=f'page:{vol-1}:{p}'
            assert state['source']==prev['本步原页']==expected and v['primary']==prev['专题主页']
            assert state['name']==prev['步骤名'] and state['action']==action
            if expected!=v['primary']:changed.add(k)
            target=f'{vol}/{pdf}';b=paper[target];js='pages/'+target+'.js'
            assert b['matches']and b['js']==old[js]==manifest[js]
            webp=b['decoded']
            assert state['imageSha256']==webp==prev['三处原图 SHA-256']
            link='books/'+state['book']+'#page='+str(pdf)
            assert link==prev['PDF 链接'] and old['books/'+state['book']]==manifest['books/'+state['book']]
            for place,caption in [('step','图旁按钮'),('header','页顶按钮')]:
                a=state[place]
                assert a['href']==link and a['label']==prev[caption]
                assert a['action']==action and a['pixelHash']==webp
            exercise=''
            if key in exercises:
                b=exercises[key]
                assert b['sqlSource']==b['stepSource']==b['original']==expected
                assert b['sourceButton']==b['barButton']==action and b['imageSha256']==webp and b['pdf']==pdf
                assert prev['题干定位']==b['exercise']
                exercise=b['exercise']
            assert prev['题干定位']==exercise
            rows[key]={'资源编号':k,'步骤':no,'步骤名':state['name'],'主页':v['primary'],'本步':expected,'本文原题':exercise,
                       '图旁':state['step']['label'],'页顶':state['header']['label'],'两处动作':action,'PDF 链接':link,
                       '图旁与页顶 WebP SHA-256':webp,'发行页图 JS SHA-256':manifest[js],
                       '复位至':v['reset'][0][0],'R48 实点对照':'一致'}
    assert set(rows)==set(ref) and set(exercises)<=set(rows)
    assert app['clicks']==dict(step=len(rows),header=len(rows),reset=len(presets),reviews=len(exercises))
    stats=dict(projects=len(presets),otherSourceProjects=len(changed),states=len(rows),stepsByVolume=dict(bookSets),
        cross=sum(r['主页']!=r['本步']for r in rows.values()),buttons=2*len(rows),resets=len(presets),reviews=len({x[0]for x in exercises}),
        exerciseSteps=len(exercises),baseline=sha(prior),pages=sha(pagebytes))
    return list(rows.values()),stats
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ['root','prior','pagebytes','out']:p.add_argument('--'+k,required=True,type=Path)
    a=p.parse_args()
    rows,stats=connect(a.root,a.prior,a.pagebytes)
    with (a.out/'steps.csv').open('x',encoding='utf-8-sig',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    dumps(a.out/'steps.json',stats);print(stats)
