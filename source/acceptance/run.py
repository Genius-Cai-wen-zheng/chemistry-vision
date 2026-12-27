"""Isolated runner. No product writes, release or publishing operations."""
import argparse,os,sys,subprocess,datetime,time,platform,shlex
from pathlib import Path
from collections import Counter
from evidence import THIS,DIST,BASE,SRC,AUDIT,read,sha,dump,packages

SUITES={
 'baseline':('baseline',),
 'science':('models','crystals','secondary','crystal_pairs','material_values','textbook_examples','reactions','books','explore'),
 'classroom':('board','conditions','categories','monomer','diagram_labels','dynamics','crystal_touch','ice_ih','lattice','units','crystal_measure --engine WebGL','crystal_measure --engine Auto','readouts --engine WebGL','readouts --engine Auto','solid_readings --engine WebGL','solid_readings --engine Auto','field_export','browser_modes','renderer','depth --engine Auto','depth --engine Canvas','depth --engine WebGL','mesh','library'),
 'layouts':('layout','overlays'),
 'playback':('sweep','semantics','panels'),
 'sources':('review_sources','step_pages','step_html','printed_pages'),
 'release':('launchers','lesson_files','lesson_layout','lesson_offline'),
 'annotation':('lesson_touch','pen_repeat','pen_guards','pen_actions','pen_noclick'),
 'stability':('touch --engine Auto --cycles 20','touch --engine Canvas --cycles 20','touch --engine WebGL --cycles 20'),
 'export':('presentation','portable','step_references','inline_export','inline_view','inline_gestures --engine Auto','inline_gestures --engine Canvas','inline_gestures --engine WebGL','app_pen','app_fast'),
 'media':('media',)
}
def result_name(command):
    parts=shlex.split(command)
    suffix='-'+parts[parts.index('--engine')+1].lower() if '--engine'in parts else ''
    return ('fragment-touch'if parts[0]=='crystal_measure'else parts[0].replace('_','-'))+suffix
def stamp():
    version=DIST.parent/'work/build/scene-version.json'
    return read(version) if version.is_file() else {}
def pick(groups):
    return [cmd for name,items in SUITES.items()if name in groups for cmd in items]
def fields():
    return {result_name(cmd):group for group,items in SUITES.items() for cmd in items}

def run(o):
    o.out=o.out.resolve()
    if not o.out.is_relative_to(AUDIT):raise ValueError('结果仅写入 '+str(AUDIT))
    if o.out.exists() and not o.out.is_dir():raise FileExistsError(o.out)
    o.out.mkdir(parents=True,exist_ok=True)
    groups=list(SUITES)if not o.group else list(dict.fromkeys(o.group))
    cmds=pick(groups)
    if not o.replace:
        colliding=[result_name(c)for c in cmds if (o.out/(result_name(c)+'.json')).exists()]
        if colliding:raise FileExistsError('请选新结果目录，已有报告 '+str(colliding))
    payload=dict(groups=groups,start=stamp(),platform=platform.platform(),packages=packages(),results=[])
    manifest=o.out/('run-'+'-'.join(groups)+'.json')
    failed=[];totals=Counter()
    for command in cmds:
        args=shlex.split(command);name=result_name(command)
        argv=[sys.executable,'-B','-u','acceptance/'+args[0]+'.py','--out',str(o.out),*args[1:]]
        print('start',name,flush=True)
        start=time.monotonic()
        with open(o.out/(name+'.log'),'w',encoding='utf-8')as f:
            rc=subprocess.run(argv,cwd=BASE,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1'),stdout=f,stderr=subprocess.STDOUT).returncode
        report=o.out/(name+'.json');item=dict(name=name,elapsedSeconds=round(time.monotonic()-start,3),exitCode=rc)
        if report.is_file():
            data=read(report)
            item['sha256']=sha(report)
            if name=='baseline':
                item['fixtureMatched']=sum(r['ok']for r in data)
                item['fixtureCases']=len(data)
            else:
                item['counts']=data['counts'];totals.update(data['counts'])
        print('finish',item,flush=True)
        payload['results'].append(item)
        if rc or not report.is_file():failed.append(name)
        dump(manifest,payload)
        if name=='baseline' and rc:break
    payload.update(end=stamp(),countsWithoutBaseline=dict(totals),failed=failed,device='希沃硬件未连接。所有现场项目待实机验证。')
    dump(manifest,payload)
    print('reports',str(o.out),'failed',failed,flush=True)
    if failed:return 1
    if payload['end']!=payload['start']:
        print('运行时检测到版本变化。结果保留，不能合并为同一版的通过证明。')
        return 2
    return 0

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=AUDIT/'current')
    p.add_argument('--group',action='append',choices=list(SUITES),help='可重复。省略时依次执行所有组。')
    p.add_argument('--replace',action='store_true',help='只允许明确要求后覆盖同名测试输出，不删除旧文件。')
    sys.exit(run(p.parse_args()))
