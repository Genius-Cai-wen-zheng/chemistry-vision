"""Read actual installed search results and verify the selected classroom files."""
from state import *
from lxml import html
from browser_local import local_page,expect

def verify_personal(p,folder,row,base):
    who=row['id']
    files=row['files']
    assert {'html','json','png','svg'}<=set(files)
    assert all((folder/rel).resolve().is_relative_to(folder) and (folder/rel).stat().st_size>50 for rel in files.values())
    public=read(folder/files['json'])
    assert public['id']==who and public['input']['base']==base
    assert not public['input'].get('reason') and not public['input'].get('verified')
    assert not public.get('parentDigest') and not public.get('previewDigests')
    doc=html.fromstring((folder/files['html']).read_text())
    carrier=json.loads(doc.xpath('//script[@id="visual-data"]/text()')[0])
    private=read(p.area/'个人资料'/(who+'.json'))
    assert carrier['teacher']['revision']==public
    assert set(carrier['images'])=={e['ref'] for e in private['input']['evidence']}
    assert public['input']['content']==private['input']['content']
    assert public['input']['style']==private['input']['style']
    markers=[private['input']['reason'],private['input']['verified'],'隔离复核，原页、底稿与讲解范围一致。']
    for f in folder.rglob('*'):
        if not f.is_file():continue
        raw=f.read_bytes()
        for token in markers:
            assert token.encode() not in raw and json.dumps(token)[1:-1].encode() not in raw
    return dict(base=base,formats=sorted(files),copiedSources=sorted(carrier['images']),reviewFieldsAbsent=True,
        privateMarkersAbsent=len(markers),publicJsonAndHtmlMatch=True,contentAndStyleMatch=True,
        files={k:sha(folder/v) for k,v in files.items()})

def inspect_change_label(p,out,who):
    # All preserved records below were created by this script under the temporary HOME.
    old,app,seed=setup(p)
    parent=by_base(seed)['demos/ions']['id']
    folder=p.area/'个人资料'
    records=[]
    for tag,id_ in [('original',parent),('rechecked',who)]:
        draft=folder/(id_+'.json')
        event,=[f for f in folder.glob('review-*.json') if read(f)['id']==id_]
        paper=read(draft)
        record=read(event)
        assert record['digest']==sha(draft) and record['use'] and record['family']==parent
        assert sha(folder/(id_+'-preview-00.jpg'))==paper['previewDigests'][0]
        if tag=='original':
            assert all(sha(f)==seed['documents']['个人资料'][f.name] for f in (draft,event))
        for src,suffix in [(draft,'ions'),(event,'review')]:
            shutil.copyfile(src,out.parent/(tag+'-'+suffix+'.json'))
        records.append(dict(phase=tag,draftSha256=sha(draft),reviewSha256=sha(event),
                        previewSha256=paper['previewDigests'][0],reviewed=record['reviewed'],
                        approved=record['use'],note=record['note']))
    before,after=[read(out.parent/(k+'-ions.json')) for k in ('original','rechecked')]
    assert before['input']['content']==after['input']['content']
    assert before['input']['evidence']==after['input']['evidence']
    assert before['previewDigests']==after['previewDigests']
    assert after['parentDigest']==records[0]['draftSha256']
    assert before['baseHash']!=after['baseHash'] and before['scientificHash']!=after['scientificHash']
    subject=after['input']['content']
    assert subject['lessons']==['122']
    lesson=next(x for x in read(app/'data/library.json')['lessons'] if x['id']=='122')
    expect.set_options(timeout=90000)
    with local_page(p,personal=True) as (page,version,denied):
        page.locator('[data-act="mineScope:all"]').click()
        page.locator('[data-act="mineOpen:'+who+'"]').click()
        expect(page.locator('.mineLead h2')).to_have_text(subject['title'],timeout=90000)
        expect(page.locator('.mineLead .mineMark')).to_have_text('已选用',timeout=90000)
        mark=page.locator('.mineLead .mineChange')
        expect(mark).to_be_visible()
        label=mark.inner_text()
        footer=page.locator('#mineSheet .mineBar small').inner_text()
        assert '已纳入默认检索' in footer
        expect(page.locator('[data-act="mineExport"]')).to_be_enabled()
        page.locator('[data-act="mineTab:diff"]').click()
        expect(page.locator('#mineInfo')).to_contain_text(records[1]['note'],timeout=60000)
        header=page.locator('.mineLead').inner_text()
        versionText=page.locator('#mineInfo').inner_text()
        picture=out.parent/'comparison.png'
        page.screenshot(path=picture)
        page.locator('[data-act="mineCompare"]').click()
        panels=page.locator('.mineCompare section')
        expect(panels).to_have_count(2,timeout=60000)
        assert all(subject['summary'] in txt for txt in panels.all_inner_texts())
        for im in page.locator('.mineCompare img').all():
            im.evaluate('(el)=>el.decode()')
        side=out.parent/'both-in-view.png'
        page.screenshot(path=side)
        assert not denied
    print('Approved ions draft status label',label,flush=True)
    return dict(base='demos/ions',browser=version,stage='已核对另存，复核选用第二版，打开个人资料的版本页',
                title=subject['title'],lessonId=lesson['id'],lessonTitle=lesson['title'],
                visibleLabel=label,header=header,footer=footer,versionText=versionText,
                screenshot=picture.name,screenshotSha256=sha(picture),
                comparison=side.name,comparisonSha256=sha(side),externalRequests=denied,records=records)

def audit(p,out):
    old,app,data=setup(p)
    notes=by_base(data)
    current={k:v['child'] for k,v in read(p.folder/'reviews.json').items()}
    stale={notes[k]['id'] for k in LABELS}
    expected={notes[None]['id'],notes['B3-P14']['id'],*current.values()}
    hosts=[]
    change_flags=[]
    caption=inspect_change_label(p,out,current['demos/ions'])
    for kind,build in routes(old,app):
        with interface(p,kind,build) as c:
            assert Path(c.call('library_overview')['application'])==app
            items=c.call('search_personal_materials',allVersions=True,limit=60)['items']
            approved=c.call('search_personal_materials')['items']
            assert {r['id'] for r in items}==expected|stale
            assert {r['id'] for r in approved}==expected
            observations=[]
            for base,query in LABELS.items():
                who=current[base]
                if kind=='Code':
                    info=c.call('read_personal_material',id=who)
                    prior=read(p.area/'个人资料'/(notes[base]['id']+'.json'))
                    revised=info['revision']
                    changed=info['contentChanged']
                    assert changed==(prior['scientificHash']!=revised['scientificHash'])
                    change_flags.append(dict(base=base,reportedContentChanged=changed,
                        scientificHashBefore=prior['scientificHash'],scientificHashAfter=revised['scientificHash'],
                        sameContent=prior['input']['content']==revised['input']['content'],
                        sameEvidence=prior['input']['evidence']==revised['input']['evidence'],
                        samePreview=prior['previewDigests']==revised['previewDigests']))
                lesson=next(t for t in NOTES if t.get('base')==base)['content']['lessons'][0]
                for name,args in [('search_chemistry',dict(query=query)),('prepare_lesson',dict(segments=[query])),('get_lesson',dict(id=lesson))]:
                    def find(payload):
                        block=payload['segments'][0] if name=='prepare_lesson' else payload
                        assert not any(k.get('review') for k in (block['personal'] or []))
                        return [k['id'] for k in block['personal'] or []]
                    normal=find(c.call(name,**args))
                    excluded=find(c.call(name,excludePersonal=True,**args))
                    assert who in normal and set(normal)<=expected and not excluded,(base,kind,name,len(normal),len(excluded))
                    observations.append(dict(base=base,tool=name,arguments=args,visibleByDefault=True,
                        currentRank=normal.index(who)+1,staleSkipped=True,returnedCount=len(normal),excludedCount=len(excluded)))
                print(kind,build,base,'3 defaults + 3 explicit exclusions',flush=True)
            hosts.append(dict(kind=kind,build=build,application=app.name,checks=observations,all=len(items),active=len(approved)))
    assert sum(len(r['checks']) for r in hosts)==63
    with interface(p) as c:
        pub=c.call('export_materials',title='复核后选用的课堂稿',personal=[current['table'],current[WATER],current['demos/ions']])
    directory=Path(pub['folder'])
    assert directory.resolve().parent==p.area/'备课素材'
    rows={v['id']:v for v in read(directory/'materials.json')['materials']}
    assert set(rows)=={current['table'],current[WATER],current['demos/ions']}
    ions=verify_personal(p,directory,rows[current['demos/ions']],'demos/ions')
    caption['selectedExport']=ions
    checks=[verify_personal(p,directory,rows[current[k]],k) for k in ('table',WATER)]
    row=rows[current[WATER]]
    orig=next(r for r in row['parts'] if r['id']==WATER)
    assert {'glb','png','json'}<=set(orig['files'])
    save(p.folder/'new-attachment.json',dict(folder=directory.name,personal=row['files'],model=orig['files']))
    assert retained(p,data)
    save(out,dict(manifest=NEW,routes=hosts,defaultChecks=63,excludedChecks=63,selectedExports=checks,
                  statusLabel=caption,changeFlags=change_flags,
                  exportFiles=len(tree(directory)),bytes=p.cap()))

if __name__=='__main__':
    signal.alarm(680)
    audit(*evidence_args())
