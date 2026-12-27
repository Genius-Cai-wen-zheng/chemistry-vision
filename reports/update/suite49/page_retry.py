"""Re-run the exact GUI sequence on selected engines, preserving initial evidence.
Optional alternate flags are explicitly recorded. They affect only this extra observation."""
import argparse,os,shutil
from pathlib import Path
from page_number import sha,date,SIZES,examine,sync_playwright,save
import json
def main(o):
    dist=o.dist.resolve();folder=o.out.resolve()
    assert folder.is_relative_to(Path('work/seewo-audit').resolve()) and not folder.exists()
    folder.mkdir(parents=True)
    stamp=dist.parent/'work/build/scene-version.json'
    signatures=lambda:{k:sha(dist/k)for k in ('app.js','app.css','index.html','pages/1/114.js')}
    flags=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking']
    flags+=(['--disable-gpu'] if o.disable_gpu else ['--enable-webgl','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
    d=dict(started=date(),stamp=json.loads(stamp.read_text())if stamp.exists()else None,files=signatures(),
          script=sha(Path(__file__).parent/'page_number.py'),wrapper=sha(Path(__file__)),chromiumFlags=flags,sessions=[])
    with sync_playwright()as pw:
        for kind in o.engine:
            if kind=='chromium':b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM')or shutil.which('chromium'),headless=True,args=flags)
            else:b=pw.firefox.launch(headless=True)
            try:
                for size in SIZES:
                    if size[0] in o.width:
                        d['sessions'].append(examine(b,kind,size,dist,folder));save(folder/'pages.json',d)
            finally:b.close()
    d.update(finished=date(),unchanged=d['files']==signatures())
    save(folder/'pages.json',d)
    assert d['unchanged'] and d['sessions'] and not any(x.get('error')for x in d['sessions'])
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--dist',type=Path,required=True);ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--engine',choices=['chromium','firefox'],action='append',required=True)
    ap.add_argument('--width',type=int,choices=[s[0]for s in SIZES],action='append',required=True)
    ap.add_argument('--disable-gpu',action='store_true')
    main(ap.parse_args())
