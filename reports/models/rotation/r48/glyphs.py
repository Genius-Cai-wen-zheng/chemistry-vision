"""Control test of text-edge coverage with fixed versus model-dependent fill colours.
Use an empty offline page with the same browser, no viewer or model script.
"""
import os,shutil,tempfile
from audit import BROWSER_ARGS
from symbols import *
from playwright.sync_api import sync_playwright

COLOUR_REFERENCE=REFERENCE.replace("     ctx.fillText(r.symbol,r.x,r.y);", """     const dark=['H','S','F','Cl','Cl⁻','F⁻','B'].includes(r.symbol);
     ctx.fillStyle=dark?'#23344b':'white';
     ctx.fillText(r.symbol,r.x,r.y);""")

def check(page,rec):
    shape=rec['size']
    labels=prediction(rec['id'],dict(base=geometry(rec['id']),cfg=tuple(rec['cfg'])),rec['step'],*shape)
    actual=(OUT/'axis'/rec['file']).read_bytes()
    assert rhash(actual)==rec['sha256']
    _,pic=decode(base64.b64encode(actual),True)
    raw=page.evaluate(REFERENCE,shape+[labels])
    colour=page.evaluate(COLOUR_REFERENCE,shape+[labels])
    first={k:decode(val)[1]>=128 for k,val in raw.items()}
    reference={k:decode(val)[1]>=128 for k,val in colour.items()}
    rgb=decode(colour['visible'],True)[1]
    assert {k:compact(m.ravel())for k,m in first.items()}==rec['masks']
    changed=(first['visible']!=reference['visible'])
    delta=np.abs(rgb.astype(int)-pic.astype(int))
    mismatch=metrics(pic[:,:,3],reference,labels)
    data=dict(id=rec['id'],file=rec['file'],sha256=rec['sha256'],whiteMaskReplay=True,
              whiteMaskMismatch=rec['stats']['binaryMismatch'],changedByFill=int(changed.sum()),
              wrongAfterFill=mismatch['binaryMismatch'],rgbaMismatchPixels=int(np.any(delta>0,axis=2).sum()),
              maxAlphaError=int(delta[:,:,3].max()),maxChannelError=int(delta.max()),
              masks={k:compact(m.ravel())for k,m in reference.items()},
              differingPixels=[[int(x),int(y),int(pic[y,x,3]),int(rgb[y,x,3])]for y,x in zip(*np.nonzero(changed))])
    print(rec['file'],'first',data['whiteMaskMismatch'],'colour',data['wrongAfterFill'],'rgba',data['rgbaMismatchPixels'],flush=True)
    return data

def main():
    if os.getpriority(os.PRIO_PROCESS,0)<7:os.nice(7-os.getpriority(os.PRIO_PROCESS,0))
    if hasattr(os,'sched_getaffinity'):
        os.sched_setaffinity(0,set(sorted(os.sched_getaffinity(0))[-2:]))
    out=dict(nice=os.getpriority(os.PRIO_PROCESS,0),offline=True,requests=0,records={})
    with tempfile.TemporaryDirectory(dir=OUT,prefix='.font-') as tmp:
        os.environ['TMPDIR']=tmp
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=BROWSER_ARGS,timeout=70000)
            out['browser']=browser.version
            page=browser.new_page(viewport=dict(width=1032,height=710),device_scale_factor=1)
            page.context.set_offline(True)
            def block(r):out['requests']+=1;r.abort()
            page.route('**/*',block)
            page.set_content('<!doctype html><html lang="zh-CN"><meta charset="utf-8"><body></body></html>')
            for mode in ('software','gpu'):
                trial=read(OUT/'axis'/(mode+'.json'))
                assert browser.version==trial['browser'] and trial.get('finished')
                for v in trial['cases']+trial['occlusion']:
                    rec=v.get('symbols')
                    if rec:out['records'][rec['file']]=check(page,rec)
            browser.close()
    assert out['requests']==0
    write(OUT/'glyph-reference.json',out)
if __name__=='__main__':main()
