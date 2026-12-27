"""Independently verify distribution payloads, all embedded members and the supplied test tree."""
from pathlib import Path,PurePosixPath
import argparse,datetime,hashlib,zipfile,json,collections,gzip,lzma,csv,io,sys,os
OLD='cc62538037120c8681e8c8e237794395d85ba5dc77d09264c1f54ca90417f189'
NEW='2288ce7ae999cb87deac0352deb068465ffc45d102c15564c418fe4660b08344'
def sha_bytes(b):return hashlib.sha256(b).hexdigest()
def sha(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def utc():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(p):return json.loads(p.read_text())
def dumps(p,v):
    with p.open('x')as f:json.dump(v,f,ensure_ascii=False,indent=1)
def checked(path):
    assert not ('..'in PurePosixPath(path).parts or path.startswith('/') or chr(92)in path or ':'in path)
    return path
def delta(old,new):
    return {k:dict(before=old.get(k),after=new.get(k))for k in sorted(set(old)|set(new)) if old.get(k)!=new.get(k)}
def capture(o):
    out=o.out.resolve();src=o.source.resolve();old=o.old.resolve();new=o.new.resolve();sc=o.science.resolve()
    assert out.is_relative_to(Path('work/seewo-audit').resolve()) and not out.exists()
    out.mkdir(parents=True)
    record=dict(start=utc(),python=sys.version.split()[0],script=sha(Path(__file__)),affinity=sorted(os.sched_getaffinity(0)))
    before,after=[r/'distribution.json'for r in (old,new)]
    assert sha(before)==OLD and sha(after)==NEW
    a=read(before);b=read(after)
    prior={r[66:]:r[:64]for r in lzma.open(sc/'dist.sha256.xz','rt').read().splitlines()}
    assert a['files']==prior
    record.update(old=OLD,new=NEW,science=sha(sc/'dist.sha256.xz'),stamp=read(src/'work/build/scene-version.json'),
        changes={k:delta(a[k],b[k])for k in ('files','payload','binaries')},files=len(b['files']))
    for label,p in [('before',before),('after',after)]:
        (out/(label+'.json.gz')).write_bytes(gzip.compress(p.read_bytes(),compresslevel=2,mtime=0))
    manifest=new/'SHA256SUMS';sums={x[66:]:x[:64] for x in manifest.read_text().splitlines()}
    assert len(sums)==len(manifest.read_text().splitlines())
    for key,digest in sums.items():assert sha(new/checked(key))==digest,key
    (out/'assembly-checksums.txt').write_bytes(manifest.read_bytes())
    record.update(assemblySha256=sha(manifest),assemblyEntries=len(sums),binaries={})
    for arch,digest in b['binaries'].items():
        name='runtime/'+arch+'/chemview'+('.exe'if arch.startswith('windows-')else'')
        assert sums[name]==sha(new/checked(name))==digest
        record['binaries'][arch]=digest
    for key,p in [('linux-amd64',src/'work/chemview'),('windows-amd64',src/'dist/chemview.exe')]:
        assert sha(p)==b['binaries'][key],key
    print('runtimes',len(record['binaries']),'assembly',len(sums),'delta',list(record['changes']['files']),flush=True)
    stream=io.StringIO(newline='');w=csv.writer(stream)
    columns=['发行文件','压缩包','包内字节数','CRC32','包内文件 SHA-256','实测树 SHA-256','同上一轮内容']
    w.writerow(columns)
    seen=set();seenfold=set();payload=[];groups=collections.Counter();same=collections.Counter()
    for i,(key,digest)in enumerate(b['payload'].items(),1):
        file=new/checked(key)
        assert sha(file)==digest
        total=0
        with zipfile.ZipFile(file)as z:
            for f in z.infolist():
                k=checked(f.filename)
                assert not f.is_dir() and k not in seen and k.casefold()not in seenfold,k
                seen.add(k);seenfold.add(k.casefold())
                total+=f.file_size
                h=hashlib.sha256()
                with z.open(f)as fp:
                    while block:=fp.read(1048576):h.update(block)
                val=h.hexdigest()
                local=src/'dist'/k
                original=sha(local)
                assert val==original==b['files'][k] and local.stat().st_size==f.file_size,k
                kind='data/media/'+Path(k).suffix if k.startswith('data/media/')else k.split('/')[0]
                groups[kind]+=1
                if val==a['files'].get(k):same[kind]+=1
                w.writerow([k,key,f.file_size,format(f.CRC,'08x'),val,original,'相同'if val==a['files'].get(k)else'有变化'])
            payload.append(dict(file=key,sha256=digest,members=len(z.infolist()),total=total,bytes=file.stat().st_size))
        if i%5==0 or i==len(b['payload']):print(i,'packages',len(seen),'files',flush=True)
    assert seen==set(b['files'])
    assert set(p.relative_to(new).as_posix()for p in (new/'payload').glob('*.zip'))==set(b['payload'])
    assert sha(after)==NEW and sha(before)==OLD and sha(manifest)==record['assemblySha256']
    assert record['stamp']==read(src/'work/build/scene-version.json')
    table=out/'contents.csv.gz';table.write_bytes(gzip.compress(stream.getvalue().encode('utf-8-sig'),compresslevel=2,mtime=0))
    record.update(end=utc(),payload=payload,allGroups=groups,sameByGroup=same,unchanged=sum(same.values()),tableSha256=sha(table),
       zipped=sum(x['bytes']for x in payload),expanded=sum(x['total']for x in payload))
    dumps(out/'result.json',record)
    print('files',len(seen),'same',sum(same.values()),'changed',list(record['changes']['files']),'sha256',sha(out/'result.json'))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for key in ('old','new','source','science','out'):parser.add_argument('--'+key,type=Path,required=True)
    capture(parser.parse_args())
