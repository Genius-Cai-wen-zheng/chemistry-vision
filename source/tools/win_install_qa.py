"""Isolated installation checks, not native Windows or PowerPoint tests.

For a trusted, locally verified release. Run in a disposable Linux Wine profile
only. Windows PowerShell is a stub in some Wine packages. The separate --pwsh
run evaluates the launcher's unmodified hash expression in PowerShell Core.
Do not infer success of the Windows PowerShell host from Wine exit status.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse, hashlib, json, os, platform, subprocess, time

def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()

def verify_release(repo):
    expected={}
    for line in (repo/'SHA256SUMS').read_text().splitlines():
        sha,name=line.split('  ',1)
        f=(repo/name).resolve()
        assert f.is_relative_to(repo) and f.is_file() and digest(f)==sha, name
        expected[name]=sha
    meta=json.loads((repo/'distribution.json').read_bytes())
    for a in ('windows-amd64','windows-arm64'):
        assert meta['binaries'][a]==expected['runtime/'+a+'/chemview.exe']
    assert 'install.cmd' in expected
    return meta

def check_ps(repo,host,info,temp):
    command=next(s for s in (repo/'install.cmd').read_text().splitlines() if 'Get-FileHash' in s)
    code=command.split(' -Command "',1)[-1]
    assert code.endswith('"') and 'ConvertFrom-Json'in code and len(code)<1000
    host=host.resolve(strict=True)
    env=dict(os.environ,HOME=str(temp),POWERSHELL_TELEMETRY_OPTOUT='1',POWERSHELL_UPDATECHECK='off')
    info['pwsh']=subprocess.check_output([host,'--version'],env=env,text=True).strip()
    info['expressionSHA']=hashlib.sha256(code[:-1].encode()).hexdigest()
    for arch in ['windows-amd64','windows-arm64']:
        for use in ('match','mismatch'):
            use_arch=arch if use=='match' else ('windows-amd64' if arch.endswith('arm64') else 'windows-arm64')
            path=r'runtime\%s\chemview.exe'%use_arch
            res=subprocess.run([host,'-NoLogo','-NoProfile','-NonInteractive','-Command',code[:-1]],
                env=dict(env,CV_EXE=path,CV_ARCH=arch),cwd=repo,timeout=60,capture_output=True)
            info['checks'].append(dict(test='PowerShell Core',platform=arch,case=use,code=res.returncode))
            assert res.returncode==(0 if use=='match' else 1) and not res.stderr,res.stderr[:220]
    print('PowerShell expression, verified both target architectures and two mismatches',flush=True)

def w(path):
    return 'Z:'+str(path.resolve()).replace('/','\\')

def native_check(repo,meta,info,tmp):
    assert platform.system()=='Linux'
    prefix=Path(os.environ['WINEPREFIX'])
    assert prefix.is_absolute() and prefix.is_dir() and prefix.name!='.wine'
    assert (prefix/'dosdevices/z:').resolve()==Path('/')
    for p in [repo,tmp]:
        assert str(p).isascii() and not set('&()^%!|<>"\n\r').intersection(str(p)),p
    info['wine']=subprocess.check_output(['wine64','--version'],text=True).strip()
    home=tmp/'Example teacher'
    home.mkdir()
    area=home/'ChemistryVision'
    cfg=home/'.kimi-code'
    cfg.mkdir()
    seed=b'# isolated prior setting\ntelemetry = false\n'
    (cfg/'config.toml').write_bytes(seed)
    mcp={"mcpServers":{"keep":{"command":"preserve-me","args":["test"]}}}
    (cfg/'mcp.json').write_text(json.dumps(mcp)+'\n')
    def run(label,line):
        assert '\n'not in line
        prelude=[
            '@echo off','setlocal DisableDelayedExpansion',
            'set "USERPROFILE='+w(home)+'"',
            'set "KIMI_CODE_HOME='+w(cfg)+'"',
            'set "CV_NO_PAUSE=1"',
            'if not "%USERPROFILE%"=="'+w(home)+'" exit /b 71',
            'if not "%KIMI_CODE_HOME%"=="'+w(cfg)+'" exit /b 72',
            line,'exit /b %ERRORLEVEL%']
        script=tmp/'run.cmd'
        script.write_bytes(('\r\n'.join(prelude)+'\r\n').encode('ascii'))
        before=time.monotonic()
        r=subprocess.run(['wine64','cmd.exe','/d','/c',w(script)],cwd=tmp,stdin=subprocess.DEVNULL,
                        timeout=420,capture_output=True)
        info['checks'].append(dict(test=label,code=r.returncode,ms=round((time.monotonic()-before)*1000)))
        print(label,r.returncode,flush=True)
        if r.returncode!=0:
            print((r.stdout+r.stderr).decode('utf8','replace')[-760:])
            raise RuntimeError(label)
        return r.stdout
    run('install.cmd --v2','call "'+w(repo/'install.cmd')+'" --v2')
    apps=list((area/'app').glob('*/chemview.exe'))
    assert len(apps)==1
    app=apps[0].parent
    exe='"'+w(apps[0])+'" '
    assert digest(apps[0])==meta['binaries']['windows-amd64']
    for name,want in meta['files'].items():
        assert digest(app/name)==want,name
    info['verifiedFiles']=len(meta['files'])
    assert all((area/n).is_dir()for n in ['教案','备课素材','个人资料','题库'])
    entries=sorted(area.glob('*.cmd'))
    assert [p.name[:2]for p in entries]==['%02d'%n for n in range(1,12)]
    for p in entries:
        assert app.name in p.read_text()
    info['shortcuts']=[p.name for p in entries]
    servers=json.loads((cfg/'mcp.json').read_bytes())['mcpServers']
    assert servers['keep']==mcp['mcpServers']['keep'] and len(servers)==2
    assert (cfg/'skills/high-school-chemistry/SKILL.md').is_file()
    assert (cfg/'config.toml').read_bytes().startswith(seed)
    run('installed doctor --v2',exe+'doctor --v2')
    run('installed doctor --work-only',exe+'doctor --work-only')
    bridge=area/'Kimi-Work'/app.name/'cv-link.exe'
    assert digest(bridge)==digest(repo/'kimi-work/cv-link.exe')
    run('installed Work bridge verify','"'+w(bridge)+'" verify')
    marks=[area/'教案/教师试稿.docx',area/'个人资料/keep.txt',area/'题库/keep.txt']
    for i,p in enumerate(marks):p.write_text('test %i'%i)
    before={p:digest(p)for p in marks}
    run('install.cmd --v2 repeat','call "'+w(repo/'install.cmd')+'" --v2')
    assert list((area/'app').glob('*/chemview.exe'))==apps
    assert all(digest(p)==v for p,v in before.items())
    run('disconnect --v2',exe+'disconnect --v2')
    assert json.loads((cfg/'mcp.json').read_bytes())==mcp
    assert (cfg/'config.toml').read_text().strip()==seed.decode().strip()
    assert not (cfg/'skills/high-school-chemistry/SKILL.md').exists()
    info['preserved']=True
    print('Installation, local programs, classroom data, repeat installation and preservation checked',flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',type=Path,required=True)
    parser.add_argument('--out',type=Path,default=Path('work/windows-installer/results.json'))
    parser.add_argument('--pwsh',type=Path)
    parser.add_argument('--wine',action='store_true')
    parser.add_argument('--tmpdir',type=Path)
    args=parser.parse_args()
    assert args.wine or args.pwsh
    repo=args.repo.resolve()
    meta=verify_release(repo)
    result=dict(system=platform.system(),platform=platform.machine(),nativeWindows=False,
                windowsPowerShellValidated=False,manifest=digest(repo/'distribution.json'),
                launcher=digest(repo/'install.cmd'),checks=[],complete=False)
    try:
        with TemporaryDirectory(prefix='cv-installer-',dir=args.tmpdir) as tmp:
            temp=Path(tmp).resolve()
            if args.pwsh:check_ps(repo,args.pwsh,result,temp)
            if args.wine:native_check(repo,meta,result,temp)
        result['complete']=True
    finally:
        args.out.parent.mkdir(exist_ok=True,parents=True)
        args.out.write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
