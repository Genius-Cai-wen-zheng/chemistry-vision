"""Reproduce a directory scan as a positive control. Trace only the isolated test child."""
from pathlib import Path
import os,json,shutil,tempfile,sys,subprocess,re
sys.path.insert(0,str(Path('acceptance').resolve()))
from scope_boundary import watch,CASES,HOST,DIST
from evidence import sha,dump,read,AUDIT,cmdline
from run import stamp
def run(folder):
    assert folder.is_relative_to(AUDIT)
    before=read(folder/'raw/scope-boundary.json')
    after=read(folder/'sensor-clean/raw/scope-boundary.json')
    assert before['input']==after['input'] and before['versionAtStart']==after['versionAtStart']==stamp()
    def orig(data):return next(v['actual'] for v in data['cases'] if v['id']=='hook/html-demo')
    initial=orig(before);final=orig(after)
    dirs=[k for k in initial['observed']if k[0].endswith('/')]
    info=dict(command='python -B sensor_check.py --out work/seewo-audit/suite48',version=stamp(),host=sha(HOST),
       first=sha(folder/'raw/scope-boundary.json'),second=sha(folder/'sensor-clean/raw/scope-boundary.json'),
       initial=initial,clean=final,firstDirectoryEvents=dirs)
    with tempfile.TemporaryDirectory(dir=folder)as tmp:
        root=Path(tmp);local=root/'data';local.mkdir()
        for k in ('library.json','models.json','scope.json'):shutil.copyfile(DIST/'data'/k,local/k)
        paths={'data':local}
        for k in ('个人资料','教案','题库'):
            v=root/k;v.mkdir();paths[k]=v
            (v/'边界验收.txt').write_text('仅用于检查是否误读的占位文件。')
        with watch(paths)as audit:
            subprocess.run(['du','-sh',str(root)],capture_output=True,check=True)
            events=audit()
            info['control']=dict(command='du -sh temporary_fixture',events=events,matched=dirs==events)
            assert sorted(dirs)==sorted(events)
            inp=json.dumps(dict(hook_event_name='UserPromptSubmit',prompt=initial['prompt']),ensure_ascii=False).encode()
            trace=root/'trace'
            ev=dict(os.environ,HOME=tmp,XDG_CONFIG_HOME=tmp,XDG_DATA_HOME=tmp,GOMAXPROCS='1')
            res=subprocess.run(['strace','-yy','-f','-s','300','-e','trace=openat,open,getdents64','-o',str(trace),str(HOST),'--root',tmp,'context'],
                          input=inp,capture_output=True,cwd=root,env=ev,timeout=120)
            assert res.returncode==0 and not res.stderr,(res.returncode,res.stderr[:100])
            observed=audit();calls=[]
            for line in trace.read_text().splitlines():
                if tmp+'/' in line or 'getdents64(' in line:
                    calls.append(line.replace(tmp,'<fixture>'))
            import hashlib
            assert observed==final['observed'] and [k for k in initial['observed']if k not in dirs]==observed
            assert all(not q[0].endswith('/') and q[0].startswith('data/') for q in observed)
            for line in calls: print(line[:180])
            assert all('/sys/kernel/mm/hugepages' in line for line in calls if 'getdents64(' in line)
            opened=[line for line in calls if '<fixture>/' in line]
            assert len(opened)==3 and all(any('<fixture>/data/'+name in line for name in ('scope.json','library.json','models.json')) for line in opened)
            assert hashlib.sha256(res.stdout).hexdigest()==initial['outputSha256']==final['outputSha256']
            assert hashlib.sha256(inp).hexdigest()==initial['inputSha256']==final['inputSha256']
            assert len(calls)>=3
            info['traced']=dict(only='open, openat in fixture and getdents64',calls=calls,events=observed,
                inputSha256=hashlib.sha256(inp).hexdigest(),outputSha256=hashlib.sha256(res.stdout).hexdigest())
    dump(folder/'control/sensor.json',info);print('目录事件',len(dirs),'对照相同',events==dirs,'夹具中进程打开文件',len(opened),'真实程序复测',after['counts'])
if __name__=='__main__':run(cmdline().parse_args().out.resolve())
