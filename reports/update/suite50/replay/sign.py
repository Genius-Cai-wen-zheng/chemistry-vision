"""Verify portable path conventions and make the local SHA-256 check list."""
from pathlib import Path
import hashlib,re,unicodedata,sys,zipfile,gzip
from collections import Counter
def sha(f):
    with f.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def check(content,key):
    where=rb'/(?:workspace|home|Users|mnt/data|media/agent|root)/|[a-zA-Z]:[\\/]+Users[\\/]+'
    assert not re.search(where,content),key
def seal(p):
    assert p.is_relative_to(Path('work/seewo-audit').resolve())
    target=p/'SHA256SUMS.txt';assert not target.exists()
    files={};keyset=set();nested=set()
    for f in sorted(p.rglob('*')):
        assert not f.is_symlink()
        if not f.is_file():continue
        rel=f.relative_to(p).as_posix()
        folded=unicodedata.normalize('NFC',rel).casefold()
        assert folded not in keyset and not re.search(r'[:*?"<>|\\]',rel)and '__pycache__'not in rel
        keyset.add(folded)
        assert len(rel)<115,rel
        files[rel]=sha(f)
        if f.suffix in ('.md','.js','.cjs','.json','.csv','.txt','.template','.html','.py','.sh','.log'):
            check(f.read_bytes(),rel)
        if rel=='raw.zip':
            with zipfile.ZipFile(f)as z:
                assert z.testzip()is None
                for n in z.namelist():
                    assert not n.startswith(('.','/')) and '..'not in Path(n).parts and len(n)<135
                    assert n.casefold()not in nested,n
                    nested.add(n.casefold())
                    if n.endswith(('.json','.csv','.log','.txt')):check(z.read(n),n)
    with target.open('x',encoding='utf-8',newline='\n')as out:
        for k,v in files.items():out.write(v+'  '+k+'\n')
    print('files',len(files),'SHA256',sha(target),'max path',max(map(len,files)),'max nested',max(map(len,nested),default=0))
if __name__=='__main__':seal(Path(sys.argv[1]).resolve())
