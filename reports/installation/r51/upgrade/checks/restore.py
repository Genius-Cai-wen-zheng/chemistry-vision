"""Recover each affected family through the full local UI; then query three real stdio entry points."""
from state import *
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
        expect(meter).to_contain_text(f'{n} / {len(expected)}',timeout=90000)
        expect(meter).to_contain_text(label)
        advance=page.locator('[data-act="auditNext"]')
        expect(advance).to_be_enabled(timeout=90000)
        img=page.locator('.auditSurface img')
        assert img.evaluate('(img)=>img.complete && img.naturalWidth>100 && img.naturalHeight>100')
        seen.append(dict(kind=label,pixels=img.evaluate('(i)=>[i.naturalWidth,i.naturalHeight]')))
        advance.click()
    return seen

def run_browser(profile,seed):
    notes=by_base(seed)
    path=profile.folder/'reviews.json'
    events=prepare_water(profile,notes,path)
    def keep():save(path,events)
    def inspect(res):
        if '/api/personal/' in res.url:
            trace.append([res.url.rsplit('/',1)[-1].split('?')[0],res.status])
    # Match the target title before checking its badge, which may briefly
    # still refer to the last selected item on an active browser page.
    expect.set_options(timeout=90000)
    with local_page(profile,personal=True) as (page,version,denied),interface(profile) as test:
        trace=[]
        errors=[]
        page.on("pageerror",lambda err:errors.append(str(err)))
        page.on('response',inspect)
        def act(key):return page.locator('[data-act="'+key+'"]')
        mark=page.locator('.mineLead .mineMark')
        for base in LABELS:
            orig=notes[base]['id']
            item=events.setdefault(base,{})
            if item.get('selected'):continue
            item['saveEntry']='Work local MCP' if base==WATER else 'local personal editor'
            act('mineScope:all').click()
            trace.clear()
            spec=next(n for n in NOTES if n.get('base')==base)
            nrefs=len(spec['evidence'])
            if 'child' not in item:
                act('mineOpen:'+orig).click()
                expect(page.locator('.mineLead h2')).to_have_text(spec['content']['title'])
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
                expect(mark).to_have_text('草稿',timeout=90000)
                selected=page.locator('#mineList [data-mine-id].here')
                child=selected.get_attribute('data-mine-id')
                assert child and child!=orig
                assert ['save',200] in trace
                item.update(child=child,previewedBeforeSave=save_checks)
                keep()
            else:
                child=item['child']
                act('mineOpen:'+child).click()
                expect(page.locator('.mineLead h2')).to_have_text(spec['content']['title'])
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
            expect(mark).to_have_text('已选用',timeout=90000)
            expect(act('mineExport')).to_be_visible()
            expect(act('mineCart')).to_be_visible()
            if base==WATER:page.screenshot(path=profile.folder/'after-review.png')
            assert ['choose',200] in trace
            assert not denied and not errors,(denied,errors)
            item.update(draftAbsentFromDefault=True,selected=True,previewedBeforeSelection=use_checks)
            keep()
            print('Selected via real local UI',base,flush=True)
        assert all(k in events and events[k].get('selected') for k in LABELS)
        return events,version,len(denied)

WATER_EDIT='以氧为顶点，依次选氢、氧、氢。从正视切到侧视，空间键角会变吗？画面会变，空间键角保持不变。'
WATER_REASON='升级后核查水分子，并加入视角变化的课堂追问。'
WATER_REVIEW='用坐标复算水的空间键角，核对分子极性实验出处和键角定义。'

def prepare_water(profile,notes,path):
    old,app,data=setup(profile)
    history=read(path) if path.exists() else {}
    if WATER in history:return history
    before=tree(profile.area/'个人资料')
    original=notes[WATER]['id']
    form=next(n for n in NOTES if n.get('base')==WATER)
    edit=dict(parent=original,reason=WATER_REASON,verified=WATER_REVIEW,style=dict(size=115,layout='left'),
              evidence=form['evidence'],content={**form['content'],'summary':WATER_EDIT})
    with interface(profile,'Work',app.name) as c:
        assert Path(c.call('library_overview')['application'])==app
        c.rejected('save_personal_material','实际查阅',**edit)
        assert tree(profile.area/'个人资料')==before
        prior=c.call('read_personal_material',id=original,image=True)
        assert prior['summary']['status']=='底稿有更新'
        assert prior['revision']['input']['content']==form['content']
        for ref in form['evidence']:
            c.call('read_chemistry_page',source=ref['ref'],image=True)
        xyz=c.call('read_visual',id=WATER,image=True,geometry=True)['geometry'][WATER]
        assert xyz['source']=='NIST CCCBDB' and len(xyz['positions'])==3
        child=c.call('save_personal_material',**edit)
        assert child['status']=='草稿' and child['parent']==original and child['id']!=original
        after=tree(profile.area/'个人资料')
        assert all(after[n]==v for n,v in before.items()) and len(after)==len(before)+2
        c.rejected('save_personal_material','实际查阅',**edit)
        assert tree(profile.area/'个人资料')==after
        draft=c.call('read_personal_material',id=child['id'],image=True)
        assert draft['summary']['status']=='草稿'
        assert draft['revision']['input']['content']['summary']==WATER_EDIT
        assert draft['revision']['input']['style']['size']==115
        assert hashlib.sha256(c.last_image).hexdigest()!=notes[WATER]['previewSha256']
        (profile.folder/'edited-water.jpg').write_bytes(c.last_image)
    history[WATER]=dict(child=child['id'],missingReadingDenied=True,reusedReadingDenied=True,
        readBeforeSave=[v['ref'] for v in edit['evidence']]+[WATER],previewedBeforeSave=[],
        previousRead=True,revisedSummary=WATER_EDIT,revisedSizePercent=115)
    save(path,history)
    print('Work local MCP saved a separate unselected water draft after reading all required sources.',flush=True)
    return history

def restore(p,out):
    old,app,data=setup(p)
    originals=by_base(data)
    assert retained(p,data)
    events,version,denied=run_browser(p,data)
    assert retained(p,data)
    families=[]
    with interface(p) as c:
        for key,event in events.items():
            child=event['child']
            original=originals[key]['id']
            new=c.call('read_personal_material',id=child,image=True)
            after=hashlib.sha256(c.last_image).hexdigest()
            parent=c.call('read_personal_material',id=original,image=True)
            before=hashlib.sha256(c.last_image).hexdigest()
            assert parent['summary']['status']=='底稿有更新' and new['summary']['status']=='已选用'
            assert before==originals[key]['previewSha256']
            n=new['revision'];o=parent['revision']
            assert n['family']==o['family']==original and n['depth']==2 and n['input']['parent']==original
            assert n['parentDigest']==parent['digest']==sha(p.area/'个人资料'/(original+'.json'))
            assert n['baseHash']!=o['baseHash'] and n['scientificHash']!=o['scientificHash']
            assert n['input']['evidence']==o['input']['evidence']
            same=n['input']['content']==o['input']['content']
            assert same==(after==before)==(key!=WATER)
            if key==WATER:
                assert n['input']['content']=={**o['input']['content'],'summary':WATER_EDIT}
                assert n['input']['style']['size']==115 and n['input']['style']['layout']=='left'
            c.rejected('export_materials','尚未选用',personal=[original],title='复核后的过期稿')
            families.append(dict(base=key,parentStatus=parent['summary']['status'],childStatus=new['summary']['status'],
                originalDocument=parent['digest'],childDocument=new['digest'],parentDigest=n['parentDigest'],
                depth=n['depth'],previousBaseHash=o['baseHash'],currentBaseHash=n['baseHash'],
                previousPreview=before,currentPreview=after,contentUnchanged=same,evidenceUnchanged=True,
                originalStillBlocked=True,**{k:v for k,v in event.items() if k!='child'}))
    saved=tree(p.area/'个人资料')
    assert len(saved)==49
    save(out,dict(manifest=NEW,localBrowser=version,externalRequests=denied,scriptErrors=0,records=families,
                  reviewedImages=sum(len(v['previewedBeforeSave'])+len(v['previewedBeforeSelection']) for v in events.values()),
                  originalFilesStable=retained(p,data),personalFilesAfter=len(saved),bytes=p.cap()))
    for name in ('before-review.png','after-review.png','edited-water.jpg'):
        shutil.copyfile(p.folder/name,out.parent/name)
    first=p.area/'个人资料'/(originals[WATER]['id']+'-preview-00.jpg')
    assert sha(first)==originals[WATER]['previewSha256']
    shutil.copyfile(first,out.parent/'original-water.jpg')

if __name__=='__main__':
    signal.alarm(1350)
    restore(*evidence_args())
