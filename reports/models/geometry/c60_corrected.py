from touch import *
from capture import sig
def check(mode,p,out):
    br=Browser(p,mode);br.page.set_default_timeout(60000)
    page=br.page
    br.go('C60');page.context.set_offline(True)
    br.act('mv:measure')
    x0,y0,w,h=br.rect();W=round(w);H=round(h)
    a,b,R=geometry('C60');a,b=transform(a,b,R)
    eye,extent=view(a);s=.447*min(W,H)/extent
    uv=project(a,eye)
    pix=uv*[s,-s]+[W/2,H/2];sphere,cyl=rays(uv,eye,a,b)
    front=(sphere.argmin(1)==np.arange(len(a)))&(sphere.min(1)<cyl.min(1))
    assert int(cyl[57].argmin())==39 and not front[57]
    idx=next(i for i in range(len(a)) if front[i] and np.linalg.norm(pix[i]-pix[57])>90)
    br.act('mv:labels')
    raw=page.locator('#scene0 .overlay').evaluate('c=>c.toDataURL("image/png").split(",")[1]')
    img=Image.open(io.BytesIO(base64.b64decode(raw))).convert('RGBA')
    img.save(out/f'overlay-{mode}.png')
    alpha=np.asarray(img)[...,3]
    def count(i):
        px,py=np.rint(pix[i]).astype(int)
        return int((alpha[py-7:py+8,px-6:px+7]>0).sum())
    hidden,visible=count(57),count(idx)
    br.act('mv:labels')
    # Clicking a visible bond over the rear atom should leave the measurement empty.
    def click(k):
        x,y=pix[k]+[x0,y0];page.mouse.click(x,y);br.tick()
        return dict(point=[x,y],clear=page.locator('[data-act="clearPick"]').count(),text=page.locator('#measured').text_content(),atom=k+1)
    bad=click(57)
    if bad['clear']:br.act('clearPick')
    good=click(idx)
    # Spot-check rear atom 58 where a small exposed part of it remains visible.
    grid=np.array([[u,v] for u in range(-20,21) for v in range(-20,21)])
    pp,qq=rays(uv[57]+grid/s,eye,a,b)
    inside=((pp.argmin(1)==57)&(pp.min(1)<qq.min(1))).reshape((41,41))
    from scipy.ndimage import distance_transform_edt
    edt=distance_transform_edt(inside)
    d=grid[int(edt.argmax())]
    exposed=None
    if edt.max()>=2:
        if good['clear']:br.act('clearPick')
        pix[57]+=d*[1,-1]
        exposed=click(57)
    record=dict(app_sha256=br.sha256,mode=mode,pipeline=br.pipeline,browser=br.b.version,renderer=br.renderer(),hiddenSymbolPixels=hidden,visibleSymbolPixels=visible,visibleAtom=idx+1,blockedClick=bad,frontClick=good,exposedClick=exposed,errors=br.errors,external=br.blocked)
    record['pass']=bool(not bad['clear'] and '#58' not in bad['text'] and f'#{idx+1}' in good['text'] and not hidden and visible>0 and (not exposed or '#58'in exposed['text']) and not br.errors)
    br.close();print(record,flush=True);return record
if __name__=='__main__':
    before=sig();out=OUT/('fixed-'+before['dist/app.js'][:12]);out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        observed=[]
        for mode in ('software','gpu'):
            observed.append(check(mode,p,out))
            (out/'observations.json').write_text(json.dumps(dict(start=before,end=sig(),checks=observed),ensure_ascii=False,indent=2))
        assert all(c['pass'] for c in observed)
