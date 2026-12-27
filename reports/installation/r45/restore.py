"""Recheck a synthetic stale note, save a child and select it through the product UI."""
from inspect_upgrade import *
from browser_local import local_page,expect

def review(page,kind):
    expected=['上版图文','教材依据','教材依据','原始底稿'] if kind=='save' else ['教材依据','教材依据','原始底稿','图文总览']
    seen=[]
    for n,label in enumerate(expected,1):
        meter=page.locator('.auditMeter small')
        expect(meter).to_contain_text(f'{n} / 4',timeout=20000)
        expect(meter).to_contain_text(label)
        advance=page.locator('[data-act="auditNext"]')
        expect(advance).to_be_enabled(timeout=20000)
        img=page.locator('.auditSurface img')
        assert img.evaluate('(img)=>img.complete && img.naturalWidth>100 && img.naturalHeight>100')
        seen.append(dict(kind=label,pixels=img.evaluate('(i)=>[i.naturalWidth,i.naturalHeight]')))
        advance.click()
    return seen

def restore(profile,out):
    previous,active,seed=setup(profile)
    stale=seed['personal'][1]['id']
    assert preserved(profile,seed)
    trace=[]
    with local_page(profile,personal=True) as (page,version,denied):
        def onreply(response):
            if '/api/personal/' in response.url:
                trace.append([response.url.rsplit('/',1)[-1].split('?')[0],response.status])
        page.on('response',onreply)
        def act(key):return page.locator('[data-act="'+key+'"]')
        act('mineScope:all').click()
        act('mineOpen:'+stale).click()
        mark=page.locator('.mineLead .mineMark')
        expect(mark).to_have_text('底稿有更新')
        page.screenshot(path=profile.folder/'before-review.png')
        print('Stale version confirmed through local UI.',flush=True)
        # Use full content review without editing any scientific content or citation.
        act('go:personal:edit:'+stale).click()
        page.locator('#me-reason').fill('升级后重新核查底稿，沿用原内容和外观')
        page.locator('#me-verified').fill('复核教材第58页第四组实验和第61页离子检验，重新核对沉淀示意与适用条件。')
        page.locator('#me-checked').check()
        act('meSave').first.click()
        save_checks=review(page,'save')
        expect(mark).to_have_text('草稿',timeout=20000)
        selected=page.locator('#mineList [data-mine-id].here')
        child=selected.get_attribute('data-mine-id')
        assert child and child!=stale
        put(profile.folder/'new-version.txt',child)
        print('Child draft created through local UI.',flush=True)
        with interface(profile) as test:
            rows=test.call('search_personal_materials')['items']
            assert child not in {r['id'] for r in rows}
        act('mineChoose:on').click()
        use_checks=review(page,'use')
        page.locator('#mineSources').check()
        page.locator('#mineReview').fill('隔离复核，原页、底稿与讲解范围一致。')
        act('mineConfirm').click()
        expect(mark).to_have_text('已选用',timeout=20000)
        page.screenshot(path=profile.folder/'after-review.png')
        print('Child selected through actual local UI.',flush=True)
        assert ['save',200] in trace and ['choose',200] in trace
        assert not denied,denied
    preserved(profile,seed)
    outcomes=[]
    for kind,build in [('Code',active.name),('Work',previous.name),('Work',active.name)]:
        with interface(profile,kind,build) as c:
            all_rows=c.call('search_personal_materials',allVersions=True)['items']
            assert len(all_rows)==3
            new=c.call('read_personal_material',id=child,image=True)
            parent=c.call('read_personal_material',id=stale,image=True)
            assert new['summary']['status']=='已选用' and parent['summary']['status']=='底稿有更新'
            assert new['revision']['family']==parent['revision']['family']
            assert new['revision']['input']['parent']==stale and new['revision']['depth']==2
            assert new['revision']['input']['content']==parent['revision']['input']['content']
            assert new['revision']['input']['evidence']==parent['revision']['input']['evidence']
            assert new['revision']['baseHash']!=parent['revision']['baseHash']
            assert hashlib.sha256(c.last_image).hexdigest()==seed['personal'][1]['previewSha256']
            assert {r['id'] for r in c.call('search_personal_materials')['items']}=={seed['personal'][0]['id'],child}
            checks=[]
            for tool,args in [('search_chemistry',dict(query='氯化银沉淀')),('prepare_lesson',dict(segments=['氯化银沉淀'])),('get_lesson',dict(id='122'))]:
                def ids(result):
                    block=result['segments'][0] if tool=='prepare_lesson' else result
                    return [v['id'] for v in block['personal'] or []]
                normal=ids(c.call(tool,**args))
                excluded=ids(c.call(tool,excludePersonal=True,**args))
                print(kind,tool,'selected new version',child in normal,'stale absent',stale not in normal,'opt-out',not excluded,flush=True)
                assert child in normal and stale not in normal and not excluded
                checks.append(dict(tool=tool,defaultFoundChild=True,defaultSkippedStale=True,excludedEmpty=True))
            outcomes.append(dict(kind=kind,build=build,checks=checks))
    save(out,dict(manifest=NEW,using='isolated synthetic local interface',browser=version,externalRequests=len(denied),
        originalRetained=True,originalImageUnchanged=True,oldState='底稿有更新',childState='已选用',
        parentLink=True,updatedBaseHash=True,contentUnchanged=True,evidenceUnchanged=True,depth=2,
        previewedBeforeSave=save_checks,previewedBeforeSelection=use_checks,draftAbsentFromDefault=True,
        defaultRetrieval=outcomes,bytesAfter=profile.cap(),ok=True))
if __name__=='__main__':
    signal.alarm(260)
    restore(*get_options())
