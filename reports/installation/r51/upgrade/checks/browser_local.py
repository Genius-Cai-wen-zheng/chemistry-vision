"""Launch a disposable browser on local-only input, never a signed-in browser."""
from contextlib import contextmanager
from pathlib import Path
import tempfile,shutil,os,subprocess
from urllib.parse import urlsplit,unquote
from playwright.sync_api import sync_playwright,expect

@contextmanager
def local_page(profile,personal=False,firefox=False):
    from isolated import read
    initial_env=os.environ.copy()
    origin=''
    start=''
    service=None
    if personal:
        exe=Path(read(profile.folder/'upgraded.json')['binary'])
        assert exe.resolve().is_relative_to(profile.home)
        service=subprocess.Popen([exe,'serve','--no-open','--personal'],cwd=profile.home,env=profile.env,
                    stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        if service:
            assert '化学视界' in service.stdout.readline()
            start=service.stdout.readline().strip()
            origin=start.split('/#')[0]
            assert origin.startswith('http://127.0.0.1:') and '#' in start
        # Keep this directory short enough for Chromium's local socket.
        with tempfile.TemporaryDirectory(dir=profile.folder.parent.parent,prefix='b') as location:
            os.environ.update(HOME=location,TMPDIR=location,XDG_CONFIG_HOME=location,XDG_CACHE_HOME=location)
            with sync_playwright() as pw:
                chromium=shutil.which('chromium') or shutil.which('chromium-browser')
                if firefox:
                    assert not personal
                    browser=pw.firefox.launch(headless=True,timeout=120000)
                else:browser=pw.chromium.launch(executable_path=chromium,headless=True,timeout=120000,args=['--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE localhost, EXCLUDE 127.0.0.1','--disable-background-networking','--disable-dev-shm-usage','--enable-unsafe-swiftshader','--use-angle=swiftshader'])
                context=browser.new_context(viewport={'width':1500,'height':960},service_workers='block',offline=not personal)
                page=context.new_page()
                page.set_default_timeout(100000)
                denied=[]
                def restrict(route):
                    target=route.request.url
                    if ((origin and target.startswith(origin+'/')) or target.startswith(('data:','blob:'))
                        or (not origin and target.startswith('file:///') and Path(unquote(urlsplit(target).path)).resolve().is_relative_to(profile.home))):
                        route.continue_()
                    else:
                        denied.append(route.request.resource_type)
                        route.abort()
                context.route('**/*',restrict)
                if service:page.goto(start,wait_until='domcontentloaded')
                try:yield page,browser.version,denied
                except Exception:
                    print('Local browser stopped at',page.locator('body').inner_text()[-380:],flush=True)
                    page.screenshot(path=profile.folder/('firefox-error.png' if firefox else 'ui-error.png'))
                    raise
                finally:
                    context.close()
                    browser.close()
    finally:
        os.environ.clear()
        os.environ.update(initial_env)
        if service:
            service.terminate()
            try:service.wait(timeout=10)
            except subprocess.TimeoutExpired:
                service.kill();service.wait()
