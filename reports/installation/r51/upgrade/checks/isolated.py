"""An isolated teacher profile for local upgrade tests on Linux x64."""
from pathlib import Path
import base64, hashlib, json, os, shutil, subprocess, sys, tomllib

OLD='2288ce7ae999cb87deac0352deb068465ffc45d102c15564c418fe4660b08344'
NEW='86a52e5994cac2167b516567326029b89a8d2a767c640ba604a87e13da202b49'
HOST='linux-amd64'
WATER='lab/mol/H2O'
PAIR=WATER+'/NH3'
SKILL='skills/high-school-chemistry'
CHANGED=['app.css','app.js','data/stage.html','examples/polarity.html','examples/powerpoint.zip',
         'guides/使用指南.md','skill/references/html.md','skill/references/visuals.md']
SHARDS=['payload/'+r for r in ['examples-01.zip','guides-01.zip','skill-01.zip','viewer-01.zip','viewer-02.zip']]
def evidence_args():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--session',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    opt=parser.parse_args()
    assert not opt.out.exists()
    return Profile(opt.session),opt.out
def routes(old,app):
    return [('Code',app.name),('Work',app.name),('Work',old.name)]
def sha(f):
    with f.open('rb') as file:
        return hashlib.file_digest(file,'sha256').hexdigest()
def save(f,obj):
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def read(f):
    return json.loads(f.read_bytes())
def tree(folder):
    return {p.relative_to(folder).as_posix():sha(p) for p in sorted(folder.rglob('*')) if p.is_file()}
def put(f,source):
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(source,encoding='utf8')

class Profile:
    def __init__(self,folder,create=False):
        assert __debug__
        self.folder=folder.resolve()
        self.home=self.folder/"教师 Teacher's 课堂"
        self.area=self.home/'ChemistryVision'
        self.cfg=self.home/'.kimi-code'
        self.tmp=self.home/'tmp'
        tools=self.folder/'commands'
        sign=self.folder/'.upgrade-test'
        if create:
            self.folder.mkdir(parents=True,exist_ok=False)
            self.tmp.mkdir(parents=True)
            tools.mkdir()
            for name in ['dirname','grep','sh','cut','uname','sha256sum','chmod','shasum']:
                path=shutil.which(name,path='/usr/bin:/bin')
                if path:(tools/name).symlink_to(path)
            put(sign,OLD)
        assert sign.is_file() and not sign.is_symlink() and sign.read_text()==OLD
        assert self.home.resolve().is_relative_to(self.folder)
        self.env={'HOME':str(self.home),'TMPDIR':str(self.tmp),'PATH':str(tools),'LANG':'C.UTF-8',
                  'XDG_CACHE_HOME':str(self.tmp/'cache'),'XDG_CONFIG_HOME':str(self.tmp/'config'),
                  'KIMI_CODE_TELEMETRY':'false','GOMAXPROCS':'1'}
        assert not shutil.which('kimi',path=self.env['PATH'])
    def run(self,argv,cwd=None,code=0):
        proc=subprocess.run(argv,cwd=cwd or self.folder,env=self.env,stdin=subprocess.DEVNULL,text=True,
                            capture_output=True,timeout=480)
        if proc.returncode!=code:
            print(proc.stdout,proc.stderr,flush=True)
            raise RuntimeError(f'Unexpected return code {proc.returncode}')
        return proc.stdout
    def install(self,repo,expected,phase):
        repo=repo.resolve()
        assert not self.folder.is_relative_to(repo) and not repo.is_relative_to(self.folder)
        assert sha(repo/'distribution.json')==expected
        manifest=read(repo/'distribution.json')
        assert len(manifest['files'])==17215 and len(manifest['payload'])==49
        exe=repo/'runtime'/HOST/'chemview'
        assert sha(exe)==manifest['binaries'][HOST] and os.access(exe,os.X_OK)
        raw=self.run(['/bin/sh',repo/'install.sh'])
        target=json.loads(raw.strip().splitlines()[-1])
        assert target['workspace']==str(self.area)
        app=Path(target['app'])
        assert app==self.area/'app'/(manifest['version']+'-'+expected[:10])
        assert target['binary']==str(app/'chemview')
        assert sha(app/'distribution.json')==expected==sha(repo/'distribution.json')
        assert sha(app/'chemview')==manifest['binaries'][HOST]
        assert read(self.area/'current.json')['build']==app.name
        assert read(self.cfg/'mcp.json')['mcpServers']['chemview']['command']==target['binary']
        assert len(tomllib.loads((self.cfg/'config.toml').read_text())['hooks'])==2
        save(self.folder/(phase+'.json'),target)
        print('installed',phase,app.name,target['files'],flush=True)
        return app
    def cap(self):
        used=int(subprocess.check_output(['/usr/bin/du','-sk',self.folder]).split()[0])*1024
        print('temporary bytes',used,flush=True)
        assert used<3900000000
        return used
