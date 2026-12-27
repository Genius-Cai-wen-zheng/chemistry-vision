"""Run the release CLI against three checked, read-only indexes in an isolated profile."""
import argparse,hashlib,json,os,shutil,subprocess,sys,zipfile
from pathlib import Path
BASE='cc62538037120c8681e8c8e237794395d85ba5dc77d09264c1f54ca90417f189'
PROG='runtime/linux-amd64/chemview'
FILES=('data/library.json','data/models.json','data/scope.json','workplugin/unix.json')
HERE=Path(__file__).resolve().parent

def sha(b):return hashlib.sha256(b).hexdigest()
def obj(path):return json.loads(path.read_bytes())
def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x',encoding='utf8') as f:json.dump(data,f,ensure_ascii=False,indent=2);f.write('\n')
def provision(repo,home,expected):
    assert __debug__
    repo=repo.resolve()
    assert not home.exists() and not home.is_symlink()
    home=home.resolve()
    assert not home.is_relative_to(repo)
    content=(repo/'distribution.json').read_bytes()
    assert sha(content)==expected
    manifest=json.loads(content)
    raw=(repo/PROG).read_bytes()
    assert sha(raw)==manifest['binaries']['linux-amd64']
    home.mkdir(parents=True)
    (home/'chemview').write_bytes(raw)
    (home/'chemview').chmod(0o700)
    todo=set(FILES)
    for part in manifest['payload']:
        path=(repo/part).resolve()
        assert path.is_relative_to(repo/'payload')
        with zipfile.ZipFile(path) as z:
            for item in todo.intersection(z.namelist()):
                body=z.read(item)
                assert sha(body)==manifest['files'][item]
                (home/item).parent.mkdir(exist_ok=True)
                (home/item).write_bytes(body)
                todo.remove(item)
        if not todo:break
    assert not todo
    work=obj(home/'workplugin/unix.json')['hooks'][0]
    assert work['event']=='UserPromptSubmit'
    metadata=dict(manifest=expected,binary=sha(raw),indexDigests={f:manifest['files'][f] for f in FILES},matcher=sha(work['matcher'].encode()))
    save(home/'probe.json',metadata)
    return metadata

class Local:
    def __init__(self,path):
        self.home=path.resolve()
        self.metadata=obj(self.home/'probe.json')
        assert sha((self.home/'chemview').read_bytes())==self.metadata['binary']
        for f,key in self.metadata['indexDigests'].items():assert sha((self.home/f).read_bytes())==key
        self.hook=obj(self.home/'workplugin/unix.json')['hooks'][0]
        self.env=dict(HOME=str(self.home),TMPDIR=str(self.home),LANG='C.UTF-8',PATH='/usr/bin:/bin',GOMAXPROCS='1',KIMI_CODE_TELEMETRY='false')
        self.prefix=[str(self.home/'chemview'),'--root',str(self.home)]
    def run(self,cmd,request=None):
        data=None if request is None else json.dumps(request,ensure_ascii=False).encode()
        return subprocess.run(cmd,cwd=self.home,env=self.env,input=data,check=True,timeout=90,capture_output=True).stdout
    def prefilter(self,qs):
        script='const [r,qs]=JSON.parse(require("node:fs").readFileSync(0,"utf8"));const re=new RegExp(r,"u");process.stdout.write(JSON.stringify(qs.map(s=>re.test(s))))'
        return json.loads(self.run([shutil.which('node'),'-e',script],[self.hook['matcher'],qs]))
    def hook_reply(self,q,as_array=False):
        message=[dict(type='text',text=q)] if as_array else q
        return self.run(self.prefix+['context'],dict(hook_event_name='UserPromptSubmit',prompt=message))
    def scope(self,q):return json.loads(self.run(self.prefix+['scope',q]))
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--repo',required=True,type=Path)
    args.add_argument('--home',required=True,type=Path)
    args.add_argument('--sha256',required=True)
    a=args.parse_args()
    print(provision(a.repo,a.home,a.sha256))
