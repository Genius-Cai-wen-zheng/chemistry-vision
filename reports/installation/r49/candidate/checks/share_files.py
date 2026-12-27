"""Use equal, verified immutable resources as shared files in this temporary Linux profile only."""
import zipfile,signal,time
from isolated import *

def run_upgrade(profile,repo):
    area=profile.area
    old=Path(read(profile.folder/'old.json')['app'])
    versions=area/'app'
    assert old.parent==versions and versions.resolve().is_relative_to(profile.folder)
    assert sha(old/'distribution.json')==OLD and sha(repo/'distribution.json')==NEW
    before=read(old/'distribution.json')
    manifest=read(repo/'distribution.json')
    name=manifest['version']+'-'+NEW[:10]
    target=versions/name
    assert not target.exists() and not list(versions.glob('.install-*'))
    expected=manifest['files']
    changed=sorted({k for k in before['files'] if before['files'][k]!=expected.get(k)})
    assert changed==['app.css','app.js','data/scope.json']
    sequence=[]
    for path in sorted(manifest['payload']):
        with zipfile.ZipFile(repo/path) as z:
            for info in z.infolist():
                assert not Path(info.filename).is_absolute() and '..' not in Path(info.filename).parts
                sequence.append((info.filename,info.file_size))
    assert len(sequence)==len(set(k for k,_ in sequence))==len(expected)
    normal=['/bin/sh',repo/'install.sh']
    progress=idx=links=shared=0
    sizes=[profile.cap()]
    details=[]
    def merge(folder):
        nonlocal idx,links,shared
        assert folder.parent==versions and folder.is_dir() and not folder.is_symlink()
        prev=idx
        while idx<len(sequence):
            key,length=sequence[idx]
            oldfile=old/key
            newfile=folder/key
            if not newfile.is_file() or newfile.stat().st_size!=length:break
            assert not oldfile.is_symlink() and not newfile.is_symlink()
            assert sha(newfile)==expected[key],key
            assert sha(oldfile)==before['files'][key],key
            if key not in changed:
                assert expected[key]==before['files'][key]
                temp=profile.folder/'.same-bytes'
                assert not temp.exists()
                os.link(newfile,temp)
                os.replace(temp,oldfile)
                assert oldfile.samefile(newfile)
                shared+=length
                links+=1
            idx+=1
        details.append(dict(checkedFiles=idx,newlyChecked=idx-prev,hardLinks=links,sharedBytes=shared))
        print('Deduplicated',idx,'of',len(sequence),'shared bytes',shared,flush=True)
    proc=subprocess.Popen(normal,env=profile.env,cwd=profile.folder,stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    start=time.monotonic()
    try:
        while proc.poll() is None:
            assert time.monotonic()-start<1500,'Timed out during isolated upgrade'
            try:
                written=int(next(s.split()[1] for s in Path('/proc',str(proc.pid),'io').read_text().splitlines() if s.startswith('wchar:')))
            except (FileNotFoundError,ProcessLookupError):break
            if written-progress<(48<<20):
                try:proc.wait(timeout=0.065)
                except subprocess.TimeoutExpired:pass
                continue
            proc.send_signal(signal.SIGSTOP)
            try:
                for _ in range(100):
                    if proc.poll() is not None:break
                    state=Path('/proc',str(proc.pid),'status').read_text()
                    if 'State:\tT' in state:break
                    try:proc.wait(timeout=0.01)
                    except subprocess.TimeoutExpired:pass
                if proc.poll() is not None:break
                assert 'State:\tT' in state
                folders=list(versions.glob('.install-*'))
                if target.is_dir():folders=[target]
                assert len(folders)==1
                sizes.append(profile.cap())
                merge(folders[0])
                progress=written
            finally:
                if proc.poll() is None:proc.send_signal(signal.SIGCONT)
        stdout,stderr=proc.communicate(timeout=120)
        assert proc.returncode==0,(stdout[-250:],stderr[-250:])
        sizes.append(profile.cap())
        merge(target)
        assert idx==len(sequence) and links==len(sequence)-len(changed)
        assert not any((old/k).samefile(target/k) for k in changed+['chemview','distribution.json'])
        assert sha(old/'distribution.json')==OLD and sha(target/'distribution.json')==NEW
        save(profile.folder/'sharing.json',dict(old=OLD,new=NEW,changed=changed,paired=idx,
             bytesShared=shared,filesShared=links,fullInitialInstall=True,normalUpgradeCommand=True,
             teacherFilesShared=False,highestSampledBytes=max(sizes),afterBytes=profile.cap(),samples=details))
        return stdout
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
