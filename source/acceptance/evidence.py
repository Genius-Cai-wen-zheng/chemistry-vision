"""Common machine-readable evidence. File hashes keep builds and probe runs distinguishable."""
from pathlib import Path
import json, hashlib, platform, sys, argparse, os, shlex
from collections import Counter
from datetime import datetime, timezone
from importlib.metadata import version,PackageNotFoundError

BASE = Path(__file__).resolve().parents[1]
AUDIT = BASE/'work/seewo-audit'
SRC = Path(os.getenv('CHEM_SRC', BASE/'src')).resolve()
DIST = Path(os.getenv('CHEM_DIST', BASE/'dist')).resolve()
THIS = Path(__file__).parent.resolve()
# A full archive holds its own executable. Use the original in a live run
# or when reproducing a historic, UI-only archive with an external server.
HOST = DIST.parent/'work/chemview'
if not HOST.is_file():HOST=BASE/'work/chemview'
def read(f):
    return json.loads(Path(f).read_text(encoding='utf-8'))
def sha(f):
    with open(f,'rb') as io: return hashlib.file_digest(io,'sha256').hexdigest()
def dump(f,obj):
    f=Path(f); f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(obj, ensure_ascii=False, indent=1, allow_nan=False)+'\n', encoding='utf-8')
def cmdline():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=AUDIT/'current')
    return p

def packages():
    out={}
    for key in ['numpy','rdkit','playwright','lxml','PyMuPDF','python-pptx','pillow','scipy']:
        try: out[key]=version(key)
        except PackageNotFoundError: pass
    return out

class Evidence:
    def __init__(self,name,out,files=()):
        self.name=name
        self.out=out.resolve()
        self.out.mkdir(parents=True,exist_ok=True)
        self.files=[Path(f) for f in files]
        args=sys.argv[1:].copy()
        if '--out' in args:
            j=args.index('--out');del args[j:j+2]
        args=[v for v in args if not v.startswith('--out=')]
        command=shlex.join(['python','-B','acceptance/'+Path(sys.argv[0]).name,'--out','work/seewo-audit/current',*args])
        self.data=dict(started=datetime.now(timezone.utc).isoformat(),platform=platform.platform(),
                       python=sys.version.split()[0],packages=packages(),
                       command=command,
                       input=self.fingerprints(),cases=[])
        stamp=DIST.parent/'work/build/scene-version.json'
        if stamp.is_file():self.data['versionAtStart']=read(stamp)
        # Include only the locally loaded probe sources, with no user or absolute paths.
        self.probes={f.name:sha(f) for f in THIS.glob('*.py')
                     if f.stem in sys.modules or f.name==Path(sys.argv[0]).name}
        self.data['probeSha256']=self.probes

    def fingerprints(self):
        def key(f):
            for p,n in ((DIST,'dist'),(SRC,'src'),(DIST.parent/'work','work'),(BASE,'')):
                if f.is_relative_to(p):return (Path(n)/f.relative_to(p)).as_posix()
            return f.name
        return {key(f):sha(f) if f.is_file() else None for f in self.files}
    def record(self,item,expected,actual,ok=True,level='P0',steps='',evidence=None):
        conclusion='通过' if ok is True else '失败' if ok is False else str(ok)
        self.data['cases'].append(dict(id=item,severity=level,expected=expected,actual=actual,
                                  evidence=evidence or self.name+'.json',steps=steps or self.data['command'],
                                  conclusion=conclusion))
    def save(self,strict=True):
        diff={k:v for k,v in self.fingerprints().items() if v!=self.data['input'][k]}
        for key,initial in self.probes.items():
            if sha(THIS/key)!=initial:diff['acceptance/'+key]=sha(THIS/key)
        stamp=DIST.parent/'work/build/scene-version.json'
        if stamp.is_file():self.data['versionAtFinish']=read(stamp)
        if diff:
            self.record('build-changed','本次输入版本不变',diff,False)
        self.data['counts']=dict(Counter(x['conclusion']for x in self.data['cases']))
        self.data['finished']=datetime.now(timezone.utc).isoformat()
        dump(self.out/(self.name+'.json'),self.data)
        print(self.name, self.data['counts'])
        failures=[x for x in self.data['cases'] if x['conclusion']=='失败']
        for x in failures[:10]: print(x['severity'],x['id'],str(x['actual'])[-190:])
        if strict and failures: raise SystemExit(1)
        return failures
