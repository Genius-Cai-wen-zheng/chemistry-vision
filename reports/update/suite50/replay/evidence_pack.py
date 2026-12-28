"""Create a short-path, immutable report tree. Original teaching files stay in the work area."""
from pathlib import Path
import argparse,collections,datetime,json,zipfile,hashlib,shutil,csv,os,sys,re,html
from coverage import check,H,P,T
from relay import expected
from evidence import sha,read,dump
from publish import TITLES,verify_links
from join_steps import join
from page_index import build as page_index
from media_index import publish as media_index
from camera_index import publish as camera_index
from prior import build as prior_index
from asset_index import generate as asset_index
from measured import audit as measured
from depth_index import publish as depth_index
from collections import Counter
PATH=re.compile(rb'/(?:workspace|home|Users|mnt/data|media/agent|tmp|root)/|[a-zA-Z]:[\\/]+Users[\\/]+')
def safe(b,n):
    for hit in PATH.finditer(b):
        sample=b[max(0,hit.start()-42):hit.end()+48]
        if b'/tmp/' in sample and b'work/seewo-audit' in sample:continue
        raise ValueError((n,sample))
    return b
def text(b):return json.dumps(b,ensure_ascii=False,separators=(',',':'))
def link(a,b):
    try:os.link(a,b)
    except OSError:shutil.copy2(a,b)
def imageproof(g,c,d):
    key=c['evidence'];name=c['id'];parent=None
    if g.startswith('readouts-')and name.startswith('lab/mol/H2O/NH3/')and name.endswith('/labels'):parent=name.removesuffix('/labels')
    if g.startswith('solid-readings-')and name.endswith(('/labels','/numbers'))and key==g+'.json':parent=name.rsplit('/',1)[0]+'/tap'
    if parent:key=next((v['evidence']for v in d['cases']if v['id']==parent),key)
    return key
def build(o):
    src=o.root.resolve();dst=o.out.resolve();sci=o.science.resolve()
    assert dst.is_relative_to(src)and not dst.exists()
    cfg=read(o.override)if o.override else {}
    overview,status,rows,groups=check(src,sci,cfg)
    assert not overview['issues'],overview['issues'][:4]
    cat=read(src/'control/catalog.json');history=read(src/'control/history.json')
    outdir=src/'control'
    if set(('review-sources','step-pages','step-html','step-references'))<=set(groups):
        verify_links(groups);overview['joinedPageSets']=True
    if not o.preview:
        assert overview.get('joinedPageSets')
        assert not overview['supplements']
        assert not overview['changedCriteria'],overview['changedCriteria'][:4]
        assert set(overview['status']['项目'])<={'通过','失败',H}
        assert overview['status']['项目'].get(H,0)==0
    regressions=[]
    for h in history:
        key=h['group'],h['id'];r=rows.get(key)
        old=dict(h,current=status[key])
        if r:
            if h['title']=='微观演示提示'and r['conclusion']=='通过':assert '微观示意'in str(r['actual'])
            r['history']=old
        regressions.append(old)
    assert len(set((k['group'],k['id'])for k in regressions))==181
    overview['historyResults']=dict(Counter(v['current']for v in regressions))
    dst.mkdir();(dst/'images').mkdir();(dst/'replay').mkdir()
    if overview.get('joinedPageSets'):
        overview['stepDetails']=join(groups,read(sci/'page-bytes.json')['pages'],dst/'steps.csv')
    overview['extraPageControls']=page_index(src,dst,trial=o.preview)
    overview['assets']=asset_index(sci,dst,groups,rows,src/'runtime')
    oldcsv,overview['priorCoverage']=prior_index((src/'control/r49-groups.csv').read_bytes(),rows)
    (dst/'r49.csv').write_bytes(oldcsv)
    if 'media'in groups and (src/'control/media-extra.json').exists():overview['media']=media_index(src,dst)
    elif not o.preview:raise RuntimeError('缺媒体旁证')
    overview['measurements']=measured(groups,src/'runtime/dist/data/models.json',dst/'measured.csv',not o.preview)
    snapshots={};source_hash={};omitted=[];preserve=[];picmap={};shot_sizes={}
    include=[src/'raw',src/'low/raw',src/'supplement']
    include.extend(src/k/'raw'for k in sorted(set(cfg.values())))
    for base in dict.fromkeys(include):
        if not base.exists():continue
        for f in sorted(base.rglob('*')):
            rel=f.relative_to(base);name=f.relative_to(src).as_posix()
            if 'office-profile'in rel.parts or any(x.startswith(('tmp','sandbox-'))for x in rel.parts) or not f.is_file()or f.is_symlink():continue
            if f.suffix.lower()in('.json','.log','.txt')and (len(rel.parts)==1 or rel.parts[0]=='field-export'):
                if f.name.endswith('-progress.json'):continue
                preserve.append((f,name));continue
            if f.suffix.lower()=='.png' and (rel.parts[0]!='presentation' or not f.name.startswith('V')):
                digest=sha(f)
                if digest not in snapshots:
                    image='images/i%04d.png'%(len(snapshots)+1);link(f,dst/image);snapshots[digest]=image
                    shot_sizes[image]=f.stat().st_size
                picmap[name]=dict(file=snapshots[digest],sha256=digest)
            else:
                omitted.append((name,f.stat().st_size,sha(f)))
    for f in sorted((src/'control').iterdir()):
        if f.name=='preflight.json'or f.suffix not in ('.json','.csv','.gz','.xz'):continue
        preserve.append((f,'control/'+f.name))
    for part in sorted((src/'parts').glob('b*')):
        preserve.extend((f,f.relative_to(src).as_posix())for f in sorted(part.iterdir())if f.is_file() and f.suffix in ('.json','.log'))
    for log in ('media-extra.log','order-checked.log','lane.log','extend.log','recheck.log','camera.log','pinch-check.log','low-load.log','finaljoin.log'):
        if (src/log).exists():preserve.append((src/log,log))
    for variant in ('low',):
        for f in sorted((src/variant/'control').glob('*.json')):preserve.append((f,variant+'/control/'+f.name))
    with zipfile.ZipFile(dst/'raw.zip','x',zipfile.ZIP_DEFLATED,compresslevel=5)as z:
        for f,n in preserve:
            content=f.read_bytes() if n.endswith(('.gz','.xz')) else safe(f.read_bytes(),n);z.writestr(n,content);source_hash[n]=hashlib.sha256(content).hexdigest()
        z.writestr('images.json',text(picmap));z.writestr('not-redistributed.json',text(omitted))
        z.writestr('original-sha256.json',text(source_hash))
        z.writestr('history.json',text(regressions))
    overview['screenshots']=dict(indexed=len(picmap),unique=len(snapshots),bytes=sum(shot_sizes.values()))
    overview['rawSha256']=sha(dst/'raw.zip')
    if (src/'raw/touch-auto.json').is_file() and (src/'supplement/pinch-auto.json').is_file():
        from pinch import collect as pinch_read, sheet as pinch_sheet
        check_pinch=pinch_read(lambda n:read(src/n))
        (dst/'pinch.csv').write_bytes(pinch_sheet(check_pinch))
        overview['continuation']=check_pinch['counts']
    elif not o.preview:raise ValueError('缺少触点身份检查')
    if (src/'supplement/angles-gpu.json').is_file():overview['camera']=camera_index(src,dst,picmap,expected)
    elif not o.preview:raise RuntimeError('缺视角旁证')
    if all(k in groups for k in ('depth-auto','depth-webgl','depth-canvas','renderer','browser-modes')):
        overview['depth']=depth_index(groups,picmap,dst,src/'runtime')
    overview['excludedGeneratedTeachingFiles']=len(omitted)
    scienceNames={g for g,h in cat['groups'].items()if h['batch']=='science50'}
    for key,r in rows.items():
        g=r['group'];d=groups[g]
        if g=='on-site':
            original=d['cases'][r['seq']-1]
            for k in ('title','minute','resource'):r[k]=original[k]
        proof=imageproof(g,r,d)
        if proof.endswith('.png'):
            name=(Path(r['source']).parent/proof).as_posix()
            assert name in picmap,name
            r.update(image=picmap[name]['file'],imageSha256=picmap[name]['sha256'],evidence=proof)
        if g not in scienceNames:assert r['source']in source_hash,r['source']
    names=[k for k in cat['groups']if k in groups]
    grouped={g:{k:v for k,v in groups[g].items()if k in ('command','description','platform','python','browser','packages','started','finished','scope','versionAtStart','versionAtFinish','flags','input','probeSha256')}for g in names}
    for k in grouped:grouped[k].update(sourceSha256=overview['files'][k])
    detail=overview['status']['项目'];factual=detail.get('通过',0)+detail.get('失败',0)
    pending=detail.get(H,0)
    overview['assessedProject']=factual;overview['remainingProject']=pending
    stat='本版已取得 '+f'{factual:,}'+' 条项目实测。'+('还有 '+str(pending)+' 项未在本轮重测。' if pending else '')+'Linux 桌面模拟无法确认教室希沃上的可用性。'
    stat+='测角、双原子和晶体过滤提示另见“测角与视角”。分组结论只针对记录中的动作和数据。'
    overview.update(statusText=stat,manifest=read(src/'control/fixture.json')['distribution'])
    dump(dst/'summary.json',overview)
    summary=dict(version=expected,interim=False,status=stat,missing=[],inventory=groups['books']['inventory'],supplements=[])
    content=dict(summary=summary,titles=TITLES,metadata=grouped,records=list(rows.values()))
    (dst/'records.js').write_bytes(safe(('window.recordsArchive='+text(content)+';\n').encode(),'records.js'))
    with (dst/'coverage.csv').open('w',encoding='utf-8-sig',newline='')as f:
        w=csv.writer(f);w.writerow(('检查组','原始编号','类别','原级别','本轮判定','证据文件','序号','截图'))
        with (src/'control/historical-keys.csv').open(encoding='utf-8-sig',newline='')as old:
            for r in csv.DictReader(old):
                key=r['group'],r['id'];cur=rows.get(key,{})
                w.writerow((*key,r['type'],r['severity'],status[key],cur.get('source',''),cur.get('seq',''),cur.get('image','')))
    for f in sorted(src.glob('*.py')):
        shutil.copyfile(f,dst/'replay'/f.name)
    for f in sorted([*src.glob('*.sh'),*src.glob('*.cjs')]):shutil.copyfile(f,dst/'replay'/f.name)
    for f in ('SEEWOCHECK.md',):shutil.copyfile(Path('acceptance')/f,dst/f)
    shutil.copyfile(src/'viewer.template',dst/'index.html')
    for f in ('README.md','REPLAY.md','verify.py','LIMITS.md','PERFORMANCE.md'):
        if (src/f).is_file():shutil.copyfile(src/f,dst/f)
    if overview.get('stepDetails') and overview.get('continuation'):
        from brief import brief
        (dst/'README.md').write_text(brief(overview,lambda k:read(src/k)))
    elif not o.preview:raise ValueError('汇总数据不足')
    if (src/'raw/inline-view.json').is_file() and (src/'control/guide-lines.json').is_file():
        import gzip
        from guide import generate as guide
        (dst/'GUIDE.md').write_text(guide(lambda k:read(src/k),json.loads(gzip.decompress((src/'control/distribution.json.gz').read_bytes()))))
    elif not o.preview:raise ValueError('缺少使用说明和控件复核')
    if (src/'control/frame-observations.json').is_file():
        from perf_report import generate as perf_report
        (dst/'PERFORMANCE.md').write_text(perf_report(lambda k:read(src/k)))
    elif not o.preview:raise ValueError('缺少模拟计时报告')
    print('rows',len(rows),'evidence files',len(source_hash),overview['screenshots'])
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','science','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--override',type=Path);p.add_argument('--preview',action='store_true');build(p.parse_args())
