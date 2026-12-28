"""Use the unmodified --prefix option. One browser and at most twelve temporary exports at a time."""
from pathlib import Path
import sys,argparse,subprocess,json,os,datetime,shlex,collections,gzip
from fixture import read,save,sha,utc,STAMP
from collections import Counter
def main(o):
    root=o.root.resolve();run=root/'runtime';raw=root/'raw';dst=root/'parts';logs=raw/'step-html.log'
    assert not logs.exists()and not(raw/'step-html.json').exists()
    assert Path(os.environ['CHEM_DIST']).resolve()==run/'dist'
    assert Path(os.environ['CHEM_SRC']).resolve()==run/'src'
    assert root.is_relative_to(Path('work/seewo-audit').resolve())
    assert read(run/'work/build/scene-version.json')==STAMP
    published=read(raw/'step-pages.json')
    keys=[r['id']for r in published['cases']if r['id'].startswith('explore/')]
    # The topic set is re-derived from the actual per-step links, not a pass list.
    lib=read(run/'dist/data/library.json')
    wanted=[]
    for item in lib['assets']:
        if item['kind']!='extra':continue
        states=read(run/('dist/data/media/'+item['key']+'.steps.json'))
        if '讲评'in item['name']or any(state['source']!=item['source']for state in states):
            wanted.append(item['id'])
    assert wanted==keys and len(keys)==len(set(keys))==107
    dst.mkdir();pictures=raw/'step-html';pictures.mkdir()
    control=dict(start=utc(),script=sha(Path(__file__)),version=STAMP,requestCount=len(keys),limit=12,batches=[])
    sets=[];errors=0
    for i in range(0,len(keys),12):
        part=dst/('b%02d'%(i//12+1));part.mkdir()
        group=keys[i:i+12];log=part/'command.log'
        cmd=['python','-B','-u','acceptance/step_html.py','--out',str(part.relative_to(Path.cwd())),'--prefix',','.join(group)]
        print('step-html',i+1,'…',i+len(group),flush=True)
        start=utc()
        with log.open('x')as f:
            proc=subprocess.run(cmd,stdout=f,stderr=subprocess.STDOUT,env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'))
        end=utc()
        with logs.open('a')as f:f.write(start+' '+shlex.join(cmd)+'\n'+log.read_text()+'\n')
        path=part/'step-html.json'
        t=dict(start=start,end=end,command=shlex.join(cmd),exitCode=proc.returncode,logSha=sha(log),ids=group)
        control['batches'].append(t)
        assert path.exists(),part.name
        doc=read(path);sets.append(doc)
        assert doc['versionAtStart']==doc['versionAtFinish']==STAMP
        assert [r['id']for r in doc['cases']]==group+['html/offline']
        t.update(sha256=sha(path),counts=doc['counts'],file='parts/'+part.name+'/step-html.json')
        for f in (part/'step-html').glob('*.png'):
            out=pictures/f.name;assert not out.exists()
            os.link(f,out)
        errors+=int(bool(proc.returncode))
        print('completed',len(sets),'batch(es)',t['counts'],'errors',errors,flush=True)
    rollup=combine(sets)
    save(raw/'step-html.json',rollup)
    control.update(finish=utc(),summary=sha(raw/'step-html.json'),inventory=rollup['inventory'],errors=errors)
    save(root/'control/web.json',control)
    print('step-html',rollup['counts'],rollup['inventory'],flush=True)
    return int(bool(errors))
def combine(sets):
    combined={k:v for k,v in sets[0].items()if k not in ('cases','input','finished','counts','command','inventory')}
    combined['command']='python -B batch_html.py --root work/seewo-audit/suite50'
    combined['finished']=sets[-1]['finished']
    items=[];inventory=Counter();inputs={};issues={k:[]for k in ['errors','failed','external']}
    intact=True;final=sets[0]['cases'][-1].copy()
    for section in sets:
        for k in ['browser','scope','versionAtStart','versionAtFinish','probeSha256','packages','platform','python']:
            assert section[k]==combined[k],k
        for k,v in section['input'].items():assert inputs.setdefault(k,v)==v
        inventory.update(section['inventory']);items.extend(section['cases'][:-1])
        check=section['cases'][-1]
        assert check['id']==final['id']=='html/offline'and check['expected']==final['expected']
        intact &= check['conclusion']=='通过'
        for k in issues:issues[k]+=check['actual'][k]
    final.update(actual=issues,conclusion='通过'if intact and not any(issues.values())else'失败',steps=combined['command'])
    items.append(final)
    assert len(set(c['id']for c in items))==len(items)
    combined.update(cases=items,input=inputs,inventory=dict(inventory),counts=dict(Counter(c['conclusion']for c in items)))
    return combined
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True)
    sys.exit(main(ap.parse_args()))
