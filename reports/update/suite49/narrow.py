"""Check the CSS breakpoint at 800 CSS pixels, using the unchanged page reader probe."""
from pathlib import Path
import argparse,os,shutil
from page_number import sha,date,examine,sync_playwright,save
from pack_capture import read
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True)
    root=ap.parse_args().root.resolve()
    assert root.is_relative_to(Path('work/seewo-audit').resolve())
    folder=root/'page-narrow';folder.mkdir();dist=root/'runtime/dist'
    files=lambda:{k:sha(dist/k)for k in ('app.js','app.css','index.html','pages/1/114.js')}
    flags=['--no-sandbox','--disable-dev-shm-usage','--disable-background-networking','--disable-gpu']
    d=dict(started=date(),stamp=read(root/'runtime/work/build/scene-version.json'),files=files(),
      script=sha(Path(__file__).with_name('page_number.py')),wrapper=sha(Path(__file__)),chromiumFlags=flags,sessions=[])
    with sync_playwright()as pw:
        for kind in ['chromium','firefox']:
            b=(pw.chromium.launch(executable_path=os.environ.get('CHROMIUM')or shutil.which('chromium'),headless=True,args=flags)
               if kind=='chromium'else pw.firefox.launch(headless=True))
            try:
                for width in (800,801):
                    d['sessions'].append(examine(b,kind,(width,600),dist,folder));save(folder/'pages.json',d)
            finally:b.close()
    d.update(finished=date(),unchanged=d['files']==files());save(folder/'pages.json',d)
    assert d['unchanged']and not any(x.get('error')for x in d['sessions'])
