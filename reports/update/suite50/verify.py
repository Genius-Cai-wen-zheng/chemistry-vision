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
    root=o.at.resolve();sc=(o.science or root.parent/'science50').resolve()
    files=hashes(root);science=hashes(sc)
    report=read(root/'summary.json')
    assert report['manifest']=='5cf1a4efa0e6f078f8b86cb4f0248256bcaa4818b181c3edfc4f84152219439e'==read(sc/'release-after.json')['manifest']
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
            from perf_report import generate as perf_report
            assert (root/'PERFORMANCE.md').read_text()==perf_report(get)
            assert analyze(get)==get('control/frame-observations.json')
            assert get('control/frame-observations.json')['counts']==report['status']['模拟性能']
            assert get('control/full-counts.json')['status']==report['status']
            after=get('control/release-after.json')
            assert after['manifest']==report['manifest'] and after['stamp']==report['version']
            assert after['matched']==after['files']==17215 and not after['missing'] and not after['changed']
            first=read(sc/'release-before.json')
            assert after['inventorySHA']==first['inventorySHA'] and after['entrySHA']==first['entrySHA']
            assert after['stampSHA']==first['stampSHA']
            assert get('control/consistency.json')['stamp']==report['version']
            assert not get('control/consistency.json')['missing']
        sys.path.insert(0,str(root/'replay'))
        import gzip
        from prior import compare as compare_release
        previous=compare_release(gzip.decompress(z.read('control/r49.json.gz')),gzip.decompress(z.read('control/distribution.json.gz')))
        previous['groupsSHA']=original['control/r49-groups.csv']
        assert previous==get('control/r49-delta.json')
        assert len(previous['changed'])==8
        if 'control/web.json' in original:
            from batch_html import combine
            web=get('control/web.json');parts=[get(x['file']) for x in web['batches']]
            assert len(parts)==9 and web['summary']==original['raw/step-html.json'] and combine(parts)==get('raw/step-html.json')
            for entry,loaded in zip(web['batches'],parts):
                assert entry['sha256']==original[entry['file']]
                assert entry['logSha']==original[entry['file'].replace('step-html.json','command.log')]
                assert [x['id']for x in loaded['cases']]==entry['ids']+['html/offline']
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
                    assert verdict==r['conclusion']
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
            if src.startswith('../science50/'):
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
        from prior import build as prior_index
        oldcsv,observations=prior_index(z.read('control/r49-groups.csv'),current)
        assert oldcsv==(root/'r49.csv').read_bytes() and observations==report['priorCoverage']
        if report.get('continuation'):
            from pinch import collect as pinch_read, sheet as pinch_sheet
            result=pinch_read(get)
            assert result['counts']==report['continuation']=={'原触控项目':6,'补测':6,'诊断反例':6}
            assert all(t['version']==report['version']for t in result['rows'])
            for q in ('auto','canvas','webgl'):
                r=get('supplement/pinch-'+q+'.json')
                assert r['scriptSHA']==files['replay/pinch_trial.py']and r['analysisSHA']==files['replay/pinch.py']
                assert r['counts']=={'通过':4}
            assert pinch_sheet(result)==(root/'pinch.csv').read_bytes()
            from guide import generate as guide
            assert (root/'GUIDE.md').read_text()==guide(get,json.loads(gzip.decompress(z.read('control/distribution.json.gz'))))
            from brief import brief
            assert (root/'README.md').read_text()==brief(report,get)
        if report.get('camera'):
            from camera_index import generate,render
            sources=report['camera']['reports']
            scripts=[v for k,v in files.items()if k.startswith('replay/angle')and k.endswith('.py')]
            camera,table=generate(get,z.read,images,sources,report['version'],scripts)
            assert camera==read(root/'camera.json')
            assert table==(root/'camera.csv').read_bytes()
            assert render(camera,table)==(root/'camera.html').read_bytes()
            from focus_index import export as focus_csv
            assert focus_csv(camera['classification'])==(root/'focus.csv').read_bytes()
            from camera_assess import export as decisions_csv
            assert decisions_csv(camera['classification'])==(root/'observations.csv').read_bytes()
            assert all(camera[k]==v for k,v in report['camera'].items())
        if report.get('joinedPageSets'):
            assert report['stepDetails']['sha256']==files['steps.csv']
            with (root/'steps.csv').open(encoding='utf-8-sig',newline='')as st:joined=list(csv.reader(st))[1:]
            assert len(joined)==report['stepDetails']['steps']
            assert len({(r[0],r[1])for r in joined})==len(joined)
            images=read(sc/'page-bytes.json')['pages']
            for r in joined:
                assert r[4]=='B'+r[6]+'-P'+r[7] and r[15]==images[r[6]+'/'+r[8]]['decoded']
                assert r[14].endswith('#page='+r[8])
        if 'media'in report:
            from media_index import build,web
            detail,tab,mp4=build(get,z.read)
            assert detail==read(root/'media.json')==report['media']
            assert tab==(root/'media.csv').read_bytes() and mp4==(root/'streams.csv').read_bytes()
            assert web(detail)==(root/'media.html').read_bytes()
            assert get('control/media-extra.json')['probe']==files['replay/media_support.py']
            assert get('control/flat-page.json')['probe']==files['replay/flat_page.py']
    if report.get('assets'):
        sys.path.insert(0,str(root/'replay'))
        from asset_index import verify as verify_assets
        result=verify_assets(sc,root,report['assets'],current,science,o.project)
        assert result['sha256']==files['assets.csv']
    import re
    for name in ('index.html','pages.html','depth.html','camera.html','media.html'):
        if not (root/name).exists():continue
        for addr in re.findall(r'(?:src|href)="([^"]+)"',(root/name).read_text()):
            if addr.startswith('../science50/'):assert (sc/addr.split('/')[-1]).is_file(),addr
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
