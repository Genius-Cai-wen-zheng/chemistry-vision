"""Check the portable record from its serialized evidence using Python's standard library."""
from pathlib import Path,PurePosixPath
from collections import Counter
from zipfile import ZipFile
import argparse,csv,hashlib,io,json,sys
from urllib.parse import urlparse

def digest(x):return hashlib.sha256(x).hexdigest()
def sha(p):
    with open(p,'rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.loads(p.read_bytes())
def hashes(path):
    files={q[66:]:q[:64]for q in (path/'SHA256SUMS.txt').read_text().splitlines()}
    actual={f.relative_to(path).as_posix()for f in path.rglob('*')if f.is_file()and f.name!='SHA256SUMS.txt' and '__pycache__'not in f.parts}
    assert actual==set(files),actual.symmetric_difference(files)
    for k,v in files.items():assert sha(path/k)==v,k
    return files
def main(o):
    root=o.at.resolve();sc=(o.science or root.parent/'science48').resolve()
    files=hashes(root);science=hashes(sc)
    report=read(root/'summary.json')
    assert report['manifest']=='cc62538037120c8681e8c8e237794395d85ba5dc77d09264c1f54ca90417f189'==read(sc/'release-after.json')['manifest']
    assert report['version']==read(sc/'release-after.json')['stamp']
    assert files['raw.zip']==report['rawSha256']
    js=(root/'records.js').read_text();prefix='window.recordsArchive=';assert js.startswith(prefix)and js.endswith(';\n')
    display=json.loads(js[len(prefix):-2]);assert display['summary']['version']==report['version']
    with ZipFile(root/'raw.zip')as z:
        assert z.testzip()is None
        assert len(z.namelist())==len(set(z.namelist())) and all('..'not in PurePosixPath(v).parts and not v.startswith('/')and chr(92)not in v for v in z.namelist())
        get=lambda p:json.loads(z.read(p))
        original=get('original-sha256.json')
        for f,v in original.items():assert digest(z.read(f))==v,f
        fixture=get('control/fixture.json')
        assert fixture['distribution']==report['manifest']
        assert fixture['files']==17215 and fixture['evidenceSheets']==778
        if 'control/frame-observations.json' in original:
            sys.path.insert(0,str(root/'replay'))
            from frame_probe import analyze
            assert analyze(get)==get('control/frame-observations.json')
            assert get('control/frame-observations.json')['counts']==report['status']['模拟性能']
            assert get('control/full-counts.json')['status']==report['status']
            after=get('control/release-after.json')
            assert after['manifest']==report['manifest'] and after['stamp']==report['version']
            assert after['matched']==after['files']==17215 and not after['missing'] and not after['changed']
            first=read(sc/'release-before.json')
            assert after['inventorySHA']==first['inventorySHA'] and after['entrySHA']==first['entrySHA']
            assert get('control/preserved-files.json')['inputs']['work/build/scene-version.json']==after['stampSHA']
        if report.get('depth'):
            sys.path.insert(0,str(root/'replay'))
            from depth_index import verify as verify_depth
            assert report['depth']['geometrySha']==files['depth.json'] and report['depth']['pageSha']==files['depth.html']
            verify_depth(report['depth'],get,get('images.json'),root,o.project)
        if report.get('measurements'):
            sys.path.insert(0,str(root/'replay'))
            from measured import check_archive
            check_archive(report['measurements'],root,get,o.project)
        if report.get('extraPageControls'):
            sys.path.insert(0,str(root/'replay'))
            from page_assess import compare
            for name,item in report['extraPageControls'].items():
                remade=compare(root/name,root/'replay/page_number.py')
                assert remade==get('control/'+item['index']) and remade['stamp']==report['version']
                assert remade['source']==item['source']==files[name+'/pages.json']
                assert len(remade['files'])==item['shots']
                assert sum(len(r.get('numbers',{}))for r in remade['cases'])==item['checks']
                assert set(item['cases'])=={r['id']for r in remade['cases']}
                for r in remade['cases']:
                    verdict=item['cases'][r['id']]['verdict']
                    if verdict!=r['conclusion']:
                        assert name=='page-control' and r['id']=='firefox-1920' and r['conclusion']=='需查原图' and verdict=='失败'
                assert all(files[name+'/'+k]==v for k,v in remade['files'].items())
            if 'page-gpuoff'in report['extraPageControls']:
                assert read(root/'page-gpuoff/pages.json')['wrapper']==files['replay/page_retry.py']
        images=get('images.json');pic={p['file']:p['sha256']for p in images.values()}
        assert len(pic)==report['screenshots']['unique'] and len(images)==report['screenshots']['indexed']
        assert all(files[name]==h for name,h in pic.items())
        assert get('control/catalog.json')['keysSha256']==original['control/historical-keys.csv']
        oldrows=list(csv.DictReader(io.StringIO(z.read('control/historical-keys.csv').decode('utf-8-sig'))))
        old={(r['group'],r['id']):r for r in oldrows}
        assert len(oldrows)==len(old)==11224+38+11+24+8
        current={}
        for r in display['records']:
            k=r['group'],r['id'];assert k not in current,k
            current[k]=r
            if k in old:
                assert old[k]['type']==r['type']
                if '/'.join(k)not in report['changedCriteria']:
                    assert r['severity']==old[k]['severity'] and digest(r['expected'].encode())==old[k]['criterion_sha256'],k
            if r.get('image'):assert pic[r['image']]==r['imageSha256'],k
        with (root/'coverage.csv').open(encoding='utf-8-sig',newline='')as f:
            sheet=list(csv.reader(f))[1:]
        assert len(sheet)==len(old) and {(r[0],r[1])for r in sheet}==set(old)
        for g,i,kind,level,result,src,seq,png in sheet:
            k=g,i
            assert kind==old[k]['type'] and level==old[k]['severity']
            if k in current:
                record=current[k]
                assert (result,src,seq,png)==(record['conclusion'],record['source'],str(record['seq']),record.get('image','')),k
            else:assert not src and not seq and not png and result not in ('通过','失败')
        assert {k:dict(Counter(r[4]for r in sheet if r[2]==k))for k in set(row[2]for row in sheet)}==report['status']
        history=get('history.json');assert len(history)==181
        for v in history:
            key=v['group'],v['id']
            if key in current:assert current[key]['history']==v and v['current']==current[key]['conclusion']
        assert dict(Counter(v['current']for v in history))==report['historyResults']
        for g in {k[0]for k in current}:
            rows=[r for (k,_),r in current.items()if k==g];src=rows[0]['source']
            if src.startswith('../science48/'):
                f=src.split('/')[-1];actual=read(sc/f);source= science[f]
            else:
                actual=get(src);source=original[src]
            assert source==report['files'][g],g
            if g=='baseline':orig=actual
            else:orig=actual['cases']
            if g not in ('baseline','on-site','simulation'):
                assert actual['versionAtStart']==actual['versionAtFinish']==report['version'],g
                assert actual['counts']==dict(Counter(r['conclusion']for r in orig))
                if 'work/chemview'in actual.get('input',{}):assert actual['input']['work/chemview']==fixture['runtime']['linux-amd64'],g
            assert len(rows)==len(orig),g
            for r in rows:
                initial=orig[r['seq']-1]
                assert initial['id']==r['id'],(g,r['id'])
                if g=='baseline':
                    assert initial['ok'] and initial['data']==r['actual']['values']
                elif g=='on-site':
                    assert not actual['hardwareConfirmed']and r['conclusion']=='待实机验证'
                else:
                    assert all(initial[f]==r[f]for f in ('conclusion','severity','actual','expected','steps')),(g,r['id'])
        sensor=get('control/sensor.json')
        assert sorted(sensor['firstDirectoryEvents'])==sorted(sensor['control']['events'])
        assert sensor['traced']['events']==sensor['clean']['observed']
        assert original['developer/raw/scope-boundary.json']==sensor['first']
        assert original['sensor-clean/raw/scope-boundary.json']==sensor['second']
        if report.get('joinedPageSets'):
            assert report['stepDetails']['sha256']==files['steps.csv']
            with (root/'steps.csv').open(encoding='utf-8-sig',newline='')as st:joined=list(csv.reader(st))[1:]
            assert len(joined)==report['stepDetails']['steps']
            assert len({(r[0],r[1])for r in joined})==len(joined)
            images=read(sc/'page-bytes.json')['pages']
            for r in joined:
                assert r[4]=='B'+r[6]+'-P'+r[7] and r[15]==images[r[6]+'/'+r[8]]['decoded']
                assert r[14].endswith('#page='+r[8])
        if 'media'in report['files']:
            a=get('raw/media.json');prior=get('control/before-media.json')
            assert a['videoReuse']['priorSha256']==original['control/before-media.json']
            assert not prior.get('videoReuse') and prior['counts']=={'通过':1369}
            def samples(v):
                out={}
                for row in v['cases']:
                    d=row['actual']
                    for key,m in d['media'].items():
                        if key.endswith(('.mp4','.webp')):out[key]=m
                    for part in d['frames']:
                        out[Path(part['preview']).name]=part['thumbnail']
                return out
            parent=samples(prior);present=samples(a)
            stored=Counter()
            for n,item in present.items():
                kind=Path(n).suffix
                if item.get('decodedIn'):
                    clean={k:v for k,v in item.items()if k not in ('decodedIn','fromReport')}
                    assert parent[n]==clean,n
                    stored[kind]+=1
            assert stored==Counter({'.webp':a['videoReuse']['matchedImages'],'.mp4':a['videoReuse']['matched']})
    if report.get('assets'):
        sys.path.insert(0,str(root/'replay'))
        from asset_index import verify as verify_assets
        result=verify_assets(sc,root,report['assets'],current,science,o.project)
        assert result['sha256']==files['assets.csv']
    import re
    for name in ('index.html','pages.html','depth.html'):
        for addr in re.findall(r'(?:src|href)="([^"]+)"',(root/name).read_text()):
            if addr.startswith('../science48/'):assert (sc/addr.split('/')[-1]).is_file(),addr
            elif not addr.startswith(('#','../')):assert addr in files or addr=='SHA256SUMS.txt',(name,addr)
    if o.project:
        for k,v in report['scriptIds'].items():assert sha(o.project/'acceptance'/k)==v,k
    print('逐行核实',len(current),'条，包含当前项目',report['assessedProject'],'条。另列历史未复跑项目',report['remainingProject'],'条。')
    print('归档',len(files),'份文件，保留',len(pic),'张不同截图。核实用例关联、原始台账、图片摘要及判定。')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--at',type=Path,default=Path(__file__).resolve().parent)
    p.add_argument('--science',type=Path);p.add_argument('--project',type=Path)
    main(p.parse_args())
