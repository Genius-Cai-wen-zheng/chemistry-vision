"""Re-encode the models with ambiguous sampled silhouettes, outside dist.

This is a renderer reproducibility check. Unlike native_motion and motion_refine,
it intentionally uses the *production* video renderer and original encoder.
Matching files on a second build helps test temporal order. A rebuild on
different hardware or codecs may differ even when the two clips look the same.
"""
from pathlib import Path
import argparse,hashlib,json,platform,tempfile,subprocess,sys,os
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('trace',type=Path)
    ap.add_argument('--out',type=Path,default=Path('work/native-motion/replay.json'))
    args=ap.parse_args()
    orig=Path.cwd()
    archive=json.loads(args.trace.read_bytes())
    cat=orig/'dist/data/library.json'
    assert archive['complete'] and digest(cat)==archive['environment']['catalog']
    ids={a['id']:a for a in archive['assets'] if a['bestSelf']<archive['environment']['frames']}
    assert len(ids)==7
    records={a['id']:a for a in json.loads(cat.read_bytes())['assets']}
    report=dict(source=digest(args.trace),inputs={p:digest(Path(p))for p in [
        'tools/replay_spin.py','tools/spins.py','tools/rayspin.cpp','tools/raystream.js',
        'src/render3d.js','src/solid.js','src/models.json','package-lock.json']},
        platform=platform.machine(),versions={},assets=[])
    for cmd in ('python','g++','ffmpeg','node'):
        report['versions'][cmd]=subprocess.check_output([sys.executable if cmd=='python'else cmd,
            '-version'if cmd=='ffmpeg'else'--version'],text=True).splitlines()[0]
    with tempfile.TemporaryDirectory(prefix='rotation-replay-') as wd:
        d=Path(wd)
        for k in ('tools','src','node_modules'):
            (d/k).symlink_to(orig/k,target_is_directory=True)
        (d/'work').mkdir()
        (d/'dist/data/media').mkdir(parents=True)
        (d/'dist/data/library.json').write_bytes(cat.read_bytes())
        env=dict(os.environ,PYTHONPATH=os.pathsep.join([str(orig),os.getenv('PYTHONPATH','')]),
                 SIZE='960',FPS='24',N='192',CRF='20',PRESET='medium',CXX='g++')
        subprocess.run([sys.executable,'-Bu','tools/spins.py','--ray','--single',*ids],cwd=wd,env=env,check=True)
        for k,v in ids.items():
            file=Path('dist/data/media')/(records[k]['key']+'.mp4')
            assert digest(file)==v['mp4']
            rebuilt=digest(d/file)
            report['assets'].append(dict(id=k,original=v['mp4'],rebuilt=rebuilt,equal=rebuilt==v['mp4']))
        report['identical']=sum(a['equal']for a in report['assets'])
    args.out.parent.mkdir(exist_ok=True,parents=True)
    args.out.write_text(json.dumps(report,indent=1,ensure_ascii=False)+'\n')
    print(report['identical'],'of',len(ids),'byte-identical')
    return 0 if report['identical']==len(ids) else 1
if __name__=='__main__':
    sys.exit(main())
