"""Read-only, single-lane rerun of the project's existing independent commands."""
from pathlib import Path
import argparse,shlex,json,hashlib,sys,os,datetime,subprocess,time
home=Path.cwd()
sys.path.insert(0,str(home/'acceptance'))
from run import SUITES,result_name,stamp
from evidence import sha,read,dump,AUDIT,DIST,HOST
expected={'version':'1.0.0','build':'69350c6f0f146867','sceneVersion':'75ca6398b267311f'}
primary={
 'local':['launchers','scope_boundary','lesson_files','step_references'],
 'native':['launchers','scope_boundary','step_references'],
 'media':['media'],
 'classroom':list(SUITES['classroom']),
 'slides':['lesson_layout','lesson_offline',*SUITES['annotation']],
 'export':[k for k in SUITES['export'] if k!='step_references'],
 'source':[*SUITES['sources'],'organic_entry'],
 'links':['review_sources','step_pages','printed_pages','organic_entry'],
 'layouts':[*SUITES['layouts'],'overlay_replay'],
 'playback':list(SUITES['playback']),
 'stability':[*SUITES['stability'],'cold_recheck','service_speed']
}
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def run():
    ap=argparse.ArgumentParser();ap.add_argument('batch',choices=list(primary)+['explicit']);ap.add_argument('--out',required=True,type=Path);ap.add_argument('--case',action='append');ap.add_argument('--name');opts=ap.parse_args()
    folder=opts.out.resolve()
    assert folder.is_relative_to(AUDIT) and folder!=AUDIT and folder.name not in ('r40','r41','r42','r43','science48')
    top=folder.parent if folder.name=='low' else folder
    native=(top/'runtime/dist').resolve()
    assert DIST==native
    assert sha(HOST)==read(top/'control/fixture.json')['runtime']['linux-amd64']
    assert stamp()==expected and sha(DIST/'app.js').startswith('ebcf1110')
    assert (opts.batch=='explicit')==bool(opts.case)
    cmds=primary[opts.batch] if opts.batch!='explicit' else opts.case
    raw=folder/'raw';ctrl=folder/'control';raw.mkdir(exist_ok=True,parents=True);ctrl.mkdir(exist_ok=True)
    out=ctrl/((opts.name or opts.batch)+'.json')
    assert not out.exists()
    seq=[]
    info=dict(start=now(),version=stamp(),distApp=sha(DIST/'app.js'),host=sha(HOST),affinity=sorted(os.sched_getaffinity(0)),nice=os.nice(0),commands=seq)
    for cmd in cmds:
        args=shlex.split(cmd); script=home/'acceptance'/(args[0]+'.py')
        assert script.is_file() and script.parent==home/'acceptance'
        name=result_name(cmd);rep=raw/(name+'.json');log=raw/(name+'.log')
        assert not rep.exists() and not log.exists() and stamp()==expected
        command=['python','-B','-u','acceptance/'+script.name,'--out',str(raw.relative_to(home)),*args[1:]]
        env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',GOMAXPROCS='1',PYTHONDONTWRITEBYTECODE='1')
        print(now(),name,flush=True)
        t=time.monotonic()
        with log.open('x') as f:
            r=subprocess.run(command,stdout=f,stderr=subprocess.STDOUT,env=env)
        item=dict(name=name,command=shlex.join(command),runSeconds=round(time.monotonic()-t,2),ended=now(),exitCode=r.returncode,load=os.getloadavg())
        if rep.is_file():
            data=read(rep)
            item.update(counts=data['counts'],sha256=sha(rep))
            assert data['versionAtStart']==data['versionAtFinish']==expected
        seq.append(item);dump(out,info);print(item,flush=True)
        if r.returncode or not rep.exists() or item.get('counts',{}).get('失败'):
            print('Review',name,flush=True)
        if stamp()!=expected:raise RuntimeError('Build drift')
    info.update(end=now());dump(out,info)
    return int(any(it['exitCode'] or 'counts'not in it or it['counts'].get('失败') for it in seq))
if __name__=='__main__':sys.exit(run())
