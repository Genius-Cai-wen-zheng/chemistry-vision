"""Recover each affected family through the full local UI; then query three real stdio entry points."""
from inspect_upgrade import *
from browser_local import local_page,expect

AUDITS={
 'demos/ions':'核查两种试剂、氯离子检验和难溶电解质溶度积的适用范围，反应与沉淀示意一致。',
 'demos/cell':'核对铜锌原电池负极材料、电子方向及盐桥中阴离子的去向。',
 'demos/cell/electrolysis':'核对熔融体系阴极产物为钠、阳极产物为氯气，区别于氯化钠水溶液。',
 'demos/balance':'核对合成氨选取工业条件要考虑反应限度和速率两方面。',
 'table':'结合教材核对能级组与周期的对应关系，保留近似能级图的范围。',
 'demos/ph':'复核用氢氧化钠溶液滴定盐酸时指示剂与原书所述相符。'}

def review(page,kind,nrefs):
    expected=['教材依据']*nrefs+['原始底稿']
    if kind=='save':expected.insert(0,'上版图文')
    else:expected.append('图文总览')
    seen=[]
    for n,label in enumerate(expected,1):
        meter=page.locator('.auditMeter small')
        expect(meter).to_contain_text(f'{n} / {len(expected)}',timeout=40000)
        expect(meter).to_contain_text(label)
        advance=page.locator('[data-act="auditNext"]')
        expect(advance).to_be_enabled(timeout=40000)
        img=page.locator('.auditSurface img')
        assert img.evaluate('(img)=>img.complete && img.naturalWidth>100 && img.naturalHeight>100')
        seen.append(dict(kind=label,pixels=img.evaluate('(i)=>[i.naturalWidth,i.naturalHeight]')))
        advance.click()
    return seen

def run_browser(profile,seed):
    notes=by_base(seed)
    path=profile.folder/'reviews.json'
    events=read(path) if path.exists() else {}
    def keep():save(path,events)
    def inspect(res):
        if '/api/personal/' in res.url:
            trace.append([res.url.rsplit('/',1)[-1].split('?')[0],res.status])
    with local_page(profile,personal=True) as (page,version,denied),interface(profile) as test:
        trace=[]
        page.on('response',inspect)
        def act(key):return page.locator('[data-act="'+key+'"]')
        mark=page.locator('.mineLead .mineMark')
        for base in LABELS:
            orig=notes[base]['id']
            item=events.setdefault(base,{})
            if item.get('selected'):continue
            act('mineScope:all').click()
            trace.clear()
            spec=next(n for n in NOTES if n.get('base')==base)
            nrefs=len(spec['evidence'])
            if 'child' not in item:
                act('mineOpen:'+orig).click()
                expect(mark).to_have_text('底稿有更新')
                button=page.locator('#mineSheet .mineBar [data-act="go:personal:edit:'+orig+'"]')
                expect(button).to_have_text('核对并另存新版')
                expect(button).to_be_visible()
                expect(page.locator('#mineSheet .mineBar small')).to_contain_text('旧稿已保留')
                expect(page.locator('#mineSheet .minePicture')).to_contain_text('原稿预览')
                expect(act('mineShowRefs')).to_have_text('查看依据')
                for key in ['mineChoose:on','minePlay','mineExport','mineCart','go:personal:style:'+orig]:
                    expect(act(key)).to_have_count(0)
                if base=='demos/ions':page.screenshot(path=profile.folder/'before-review.png')
                button.click()
                expect(page.locator('#me-reason')).to_be_visible()
                item.update(entryLabel='核对并另存新版',entryAction='go:personal:edit:<原稿编号>',
                            noStaleChoosePlayCartExportOrStyle=True,editorOpened=True)
                print('Entered via named review action',base,flush=True)
                page.locator('#me-reason').fill('升级后重新核查底稿，沿用原内容和外观')
                page.locator('#me-verified').fill(AUDITS[base])
                page.locator('#me-checked').check()
                act('meSave').first.click()
                save_checks=review(page,'save',nrefs)
                expect(mark).to_have_text('草稿',timeout=45000)
                selected=page.locator('#mineList [data-mine-id].here')
                child=selected.get_attribute('data-mine-id')
                assert child and child!=orig
                assert ['save',200] in trace
                item.update(child=child,previewedBeforeSave=save_checks)
                keep()
            else:
                child=item['child']
                act('mineOpen:'+child).click()
                expect(mark).to_have_text('草稿')
            rows=test.call('search_personal_materials')['items']
            assert child not in {r['id'] for r in rows}
            print('Draft absent from default',base,flush=True)
            result=test.rpc('tools/call',dict(name='export_materials',arguments=dict(title='应当拒绝草稿',personal=[child])))
            assert result.get('isError') and '尚未选用' in result['content'][0]['text']
            item.update(draftExportRejected=True)
            act('mineChoose:on').click()
            use_checks=review(page,'use',nrefs)
            page.locator('#mineSources').check()
            page.locator('#mineReview').fill('隔离复核，原页、底稿与讲解范围一致。')
            act('mineConfirm').click()
            expect(mark).to_have_text('已选用',timeout=45000)
            expect(act('mineExport')).to_be_visible()
            expect(act('mineCart')).to_be_visible()
            if base=='demos/ions':page.screenshot(path=profile.folder/'after-review.png')
            assert ['choose',200] in trace
            assert not denied,denied
            item.update(draftAbsentFromDefault=True,selected=True,previewedBeforeSelection=use_checks)
            keep()
            print('Selected via real local UI',base,flush=True)
        assert all(k in events and events[k].get('selected') for k in LABELS)
        return events,version,len(denied)

def restore(profile,out):
    previous,active,seed=setup(profile)
    notes=by_base(seed)
    paper=read(profile.folder/'paper.json')
    assert preserved(profile,seed)
    events,version,denied=run_browser(profile,seed)
    preserved(profile,seed)
    children={k:v['child'] for k,v in events.items()}
    stale={notes[k]['id'] for k in LABELS}
    put(profile.folder/'new-version.txt',children['demos/ions'])
    expected={paper['id'],notes[None]['id'],*children.values()}
    families=[]
    outcomes=[]
    for kind,build in [('Code',active.name),('Work',previous.name),('Work',active.name)]:
        with interface(profile,kind,build) as c:
            assert Path(c.call('library_overview')['application'])==active
            all_rows=c.call('search_personal_materials',allVersions=True)['items']
            assert len(all_rows)==14
            assert {r['id'] for r in c.call('search_personal_materials')['items']}==expected
            if kind=='Code':
                for key,child in children.items():
                    parent_id=notes[key]['id']
                    new=c.call('read_personal_material',id=child,image=True)
                    saved=hashlib.sha256(c.last_image).hexdigest()
                    parent=c.call('read_personal_material',id=parent_id,image=True)
                    assert new['summary']['status']=='已选用' and parent['summary']['status']=='底稿有更新'
                    n=new['revision'];o=parent['revision']
                    assert n['family']==o['family'] and n['input']['parent']==parent_id and n['depth']==2
                    assert n['input']['content']==o['input']['content'] and n['input']['evidence']==o['input']['evidence']
                    assert n['baseHash']!=o['baseHash']
                    assert saved==hashlib.sha256(c.last_image).hexdigest()==notes[key]['previewSha256']
                    families.append(dict(base=key,parentStatus='底稿有更新',childStatus='已选用',depth=2,parentRetained=True,
                        immutableParentHash=o['baseHash'],currentHash=n['baseHash'],sameContentAndEvidence=True,
                        identicalPreviewSha256=saved,**{k:v for k,v in events[key].items() if k!='child'}))
            checks=[]
            for key,child in children.items():
                lesson=next(n for n in NOTES if n.get('base')==key)['content']['lessons'][0]
                query=LABELS[key]
                for tool,args in [('search_chemistry',dict(query=query)),('prepare_lesson',dict(segments=[query])),('get_lesson',dict(id=lesson))]:
                    def ids(result):
                        block=result['segments'][0] if tool=='prepare_lesson' else result
                        return [v['id'] for v in block['personal'] or []]
                    normal=ids(c.call(tool,**args))
                    excluded=ids(c.call(tool,excludePersonal=True,**args))
                    print(kind,build,key,tool,'found',child in normal,'all stale absent',stale.isdisjoint(normal),'opt-out',not excluded,flush=True)
                    assert child in normal and stale.isdisjoint(normal) and not excluded,(key,kind,tool)
                    checks.append(dict(base=key,tool=tool,query=query if tool!='get_lesson' else lesson,
                        defaultFoundChild=True,defaultSkippedAllStale=True,excludedEmpty=True))
            outcomes.append(dict(kind=kind,build=build,activeCount=len(expected),allCount=len(all_rows),checks=checks))
    with interface(profile) as c:
        stale_again=[]
        for key in LABELS:
            old_id=notes[key]['id']
            rejected=c.rpc('tools/call',dict(name='export_materials',arguments=dict(title='复核后旧稿仍应受限',personal=[old_id])))
            assert rejected.get('isError') and '尚未选用' in rejected['content'][0]['text']
            stale_again.append(key)
        key='table'
        selected=children[key]
        publish=c.call('export_materials',title='核对后新版允许导出',personal=[selected])
        folder=Path(publish['folder'])
        assert folder.resolve().parent==profile.area/'备课素材'
        manifest=read(folder/'materials.json')
        row=next(r for r in manifest['materials'] if r['id']==selected)
        files=row['files']
        assert {'html','json','png','svg'}<=set(files)
        for rel in files.values():
            assert (folder/rel).resolve().is_relative_to(folder) and (folder/rel).stat().st_size>50
        public=read(folder/files['json'])
        assert public['id']==selected and public['input']['base']==key
        assert not public['input'].get('reason') and not public['input'].get('verified')
        publish_proof=dict(base=key,formats=sorted(files),newVersionExported=True,privateReviewOmitted=True,
                       sha256={t:sha(folder/name) for t,name in files.items()},oldExportsRejectedAfterSelection=stale_again)
        print('Selected table revision exported; earlier stale versions still refused.',flush=True)
    save(out,dict(manifest=NEW,selectedExport=publish_proof,using='isolated synthetic local interface',browser=version,externalRequests=denied,
        selectedFamilies=families,defaultRetrieval=outcomes,bytesAfter=profile.cap(),ok=True))
if __name__=='__main__':
    signal.alarm(1980)
    restore(*get_options())
