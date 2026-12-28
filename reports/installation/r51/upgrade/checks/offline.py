"""Operate exported offline pages through rendered controls and GLB-derived pointer targets."""
from browser_local import local_page,expect
from attachments import *
from PIL import ImageChops,ImageStat
import time

def centers(path):
    # Independent GLB projection used by the desktop measurement regression test.
    raw=path.read_bytes()
    nodes=json.loads(raw[20:20+int.from_bytes(raw[12:16],'little')])['nodes']
    x,y,z,w=nodes[0]['rotation']
    def point(row):
        u,v,t=row['translation']
        return [(1-2*(y*y+z*z))*u+2*(x*y-z*w)*v+2*(x*z+y*w)*t,
                2*(x*y+z*w)*u+(1-2*(x*x+z*z))*v+2*(y*z-x*w)*t,
                2*(x*z-y*w)*u+2*(y*z+x*w)*v+(1-2*(x*x+y*y))*t,row['scale'][0]]
    return list(map(point,nodes[1:4]))

def target(box,points,i):
    r=max(math.hypot(x,y,z)+rad for x,y,z,rad in points)
    eye=3.65*r
    x,y,z,_=points[i-1]
    scale=.447*min(round(box['width']),round(box['height']))*math.sqrt(1-(r/eye)**2)/r/(1-z/eye)
    return box['x']+box['width']/2+x*scale,box['y']+box['height']/2-y*scale

def stable(page,scene):
    # Wait for two equal captures after the camera action has had time to settle.
    start=time.monotonic()
    previous=None
    for i in range(44):
        page.evaluate("()=>new Promise(f=>requestAnimationFrame(()=>requestAnimationFrame(()=>f())))")
        raw=scene.screenshot()
        if time.monotonic()-start>.9 and raw==previous:return raw
        previous=raw
    raise AssertionError('No settled view')

def change(a,b):
    def decode(raw):return Image.open(io.BytesIO(raw)).convert('RGB')
    diff=ImageChops.difference(decode(a),decode(b))
    return round(sum(ImageStat.Stat(diff).mean)/3,4)

def observe(p,out,firefox=False):
    old,app,seed=setup(p)
    paths={k:Path(v) for k,v in read(p.folder/'paths.json').items()}
    assert all(v.resolve().is_relative_to(p.home) and v.is_file() for v in paths.values())
    points=centers(paths['currentGlb'])
    results=[]
    with local_page(p,firefox=firefox) as (page,version,denied):
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(90000)
        expect.set_options(timeout=90000)
        for kind in ('oldHtml','currentHtml','pairHtml','teacherHtml'):
            fragment='#model' if kind=='pairHtml' else ''
            raw=paths[kind].read_bytes()
            if firefox:
                page.goto(paths[kind].as_uri()+fragment,wait_until='load')
                from urllib.parse import urlsplit,unquote
                location=urlsplit(page.url)
                assert location.scheme=='file' and Path(unquote(location.path))==paths[kind]
            else:
                # This host disallows file:// navigation in Chromium. Keep the
                # policy intact and load the exact UTF-8 HTML in an offline page.
                page.goto('about:blank'+fragment)
                page.set_content(raw.decode('utf-8'),wait_until='load')
            assert page.evaluate('location.hash')==fragment
            if kind=='pairHtml':
                expect(page.locator('[data-act="mv:measure"]')).to_have_count(0)
                openlab=page.locator('[data-act="expandModel"]')
                expect(openlab).to_be_visible()
                openlab.click()
                expect(page.locator('#scene1[data-engine]')).to_be_visible()
            scene=page.locator('#scene0[data-engine]')
            expect(scene).to_be_visible()
            page.locator('[data-act="mv:measure"]').first.click()
            meter=page.locator('#measured')
            expect(meter).to_be_visible()
            assert scene.get_attribute('data-projection')=='perspective'
            canvas=scene.locator('canvas').first
            box=canvas.bounding_box()
            readings=[]
            for atom,label in [(2,'H·#2'),(1,'95.8 pm'),(3,'104.5°')]:
                page.mouse.click(*target(box,points,atom))
                expect(meter).to_contain_text(label)
                readings.append(meter.inner_text())
            item=dict(page=kind,sha256=sha_raw(raw),engine=scene.get_attribute('data-engine'),view=[1500,960],
                      expandedCompact=(kind=='pairHtml'),picks=[2,1,3],readings=readings,poses=[])
            results.append(item)
            if kind=='oldHtml':
                assert not page.locator('button').filter(has_text='正视').count()
                print('Old export still usable, no new pose controls',flush=True)
                continue
            baseline=stable(page,scene)
            previous=baseline
            for action,projection in [('正视','orthographic'),('侧视','orthographic'),('转回','perspective')]:
                control=page.locator('button').filter(has_text=action)
                expect(control).to_have_count(1)
                control.click()
                expect(scene).to_have_attribute('data-projection',projection)
                shot=stable(page,scene)
                expect(meter).to_contain_text('104.5°')
                delta=change(previous,shot)
                restore=change(baseline,shot)
                assert delta>.08,(kind,action,delta)
                if action=='转回':assert restore<.25,(kind,restore)
                previous=shot
                row=dict(action=action,projection=projection,readout=meter.inner_text(),viewSha256=sha_raw(shot),
                         averagePixelChange=delta,differenceFromStart=restore)
                if kind=='currentHtml' and action!='转回':
                    name=('firefox-' if firefox else '')+('front.png' if action=='正视' else 'side.png')
                    f=out.parent/name
                    page.screenshot(path=f)
                    row.update(screen=f.name,screenSha256=sha(f))
                item['poses'].append(row)
            print('Measured standalone model',kind,[s['averagePixelChange'] for s in item['poses']],flush=True)
        assert not errors and not denied,(errors,denied)
    assert retained(p,seed)
    save(out,dict(manifest=NEW,**({'firefox':version} if firefox else {'chromium':version}),offline=True,
        documentLoad="file://" if firefox else "set_content on UTF-8 export",fileNavigation=firefox,externalRequests=denied,pageErrors=errors,
        traces=results,bytes=p.cap()))

if __name__=='__main__':
    signal.alarm(1200)
    observe(*evidence_args())
