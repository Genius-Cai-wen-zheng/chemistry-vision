"""Replay an isolated Linux upgrade or validate archived JSON, without credentials or live clients."""
from isolated import *
import argparse,tempfile,platform
HERE=Path(__file__).resolve().parent
STEPS=['baseline','seed','upgrade','state','clients','original_pages','restore','retrieval','attachments','offline','firefox_pages','tabs','entries','disconnect']
ROUTES=[('Code',NEW[:10]),('Work',NEW[:10]),('Work',OLD[:10])]

def collect(folder):
    results={k:read(folder/(k+'.json')) for k in STEPS[3:]}
    state=results['state']
    assert (state['before'],state['after'])==(OLD,NEW)
    assert state['delta']=={'files':CHANGED,'payload':SHARDS,'binaries':[]}
    assert state['installedFilesVerifiedPerBuild']==17215 and state['noCrossBuildResourceHardLinks']
    assert state['emptyQuestionBankRestoredGuideOnly'] and state['launchers']==11
    assert len(state['bookSha256'])==5 and state['unchangedGlb']==438
    assert all(u!=v for u,v in state['changes'].values())
    docs=state['documentation']
    assert docs['userGuideAnnotationPreserved'] and docs['upgradedGuide']['teacherCopyStartsWithOriginal']
    assert docs['codeAndCurrentWorkMatchNew'] and docs['priorWorkStillOriginal'] and docs['allDisplayCountsMatched']
    refs=docs['skillFiles']
    assert len(refs)==7
    for item in refs:
        assert item['originalCode']==item['before']==item['previousWork']
        assert item['currentCode']==item['after']==item['currentWork']==item['repositoryWork']
        assert item['changed']==(item['before']!=item['after'])
    changed=sorted(item['file'] for item in refs if item['changed'])
    assert changed==['references/html.md','references/visuals.md']
    c=results['clients']
    assert c['previous']==OLD and c['current']==NEW and not c['physicalClients']
    for name in ('clients','retrieval','attachments'):
        assert [(v['kind'],v['build'].split('-')[-1]) for v in results[name]['routes']]==ROUTES
        assert all(v['application'].endswith(NEW[:10]) for v in results[name]['routes'])
    for r in c['routes']:
        assert r['tools']==len(r['toolNames'])==17 and r['books']==5 and r['active']==2 and r['all']==9 and r['planFound']
        assert r['figure']['code']=='B4-P57#1' and 'B4-P57' in r['searchCandidates']
        assert abs(r['water']['angle']-104.5)<0.2 and r['pair']['key']==PAIR
    a,b=c['recordsByBinary']
    assert a['all']==b['all']==9 and a['active']==9 and b['active']==2
    for x,y in zip(a['records'],b['records'],strict=True):
        assert all(x[k]==y[k] for k in ('base','previewSha256','documentSha256','baseHash'))
        assert x['status']=='已选用' and y['status']==('已选用' if x['base'] in (None,'B3-P14') else '底稿有更新')
    assert len(c['rejections'])==7
    assert all(x['noExportCreated'] and '尚未选用' in x['export'] and '另存' in x['choose'] and '完整复核' in x['styleOnly'] for x in c['rejections'])
    for name in STEPS[5:]:assert results[name]['manifest']==NEW
    src=results['original_pages']
    assert src['pages']==len(src['sources'])==18 and all(s['allPdfSqliteIndexMcp'] for s in src['sources'])
    assert sum(s['shortQuotes'] for s in src['sources'])==37
    edited=results['restore']
    assert not edited['externalRequests'] and not edited['scriptErrors'] and edited['reviewedImages']==42
    assert edited['originalFilesStable']==state['userFilesPreserved'] and len(edited['records'])==7
    for item in edited['records']:
        assert item['draftExportRejected'] and item['draftAbsentFromDefault'] and item['selected']
        assert item['originalStillBlocked'] and item['evidenceUnchanged']
        assert item['parentDigest']==item['originalDocument']!=item['childDocument']
        assert item['previousBaseHash']!=item['currentBaseHash']
        assert item['contentUnchanged']==(item['previousPreview']==item['currentPreview'])==(item['base']!=WATER)
        if item['base']==WATER:
            assert sha(folder/'original-water.jpg')==item['previousPreview']
            assert sha(folder/'edited-water.jpg')==item['currentPreview']
            assert item['missingReadingDenied'] and item['reusedReadingDenied'] and item['revisedSizePercent']==115
        else:assert item['entryLabel']=='核对并另存新版' and item['noStaleChoosePlayCartExportOrStyle']
    ret=results['retrieval']
    assert len(ret['selectedExports'])==2
    assert sha(folder/'comparison.png')==ret['statusLabel']['screenshotSha256']
    label=ret['statusLabel']
    assert not label['externalRequests'] and sha(folder/'both-in-view.png')==label['comparisonSha256']
    assert label['selectedExport']['publicJsonAndHtmlMatch'] and '已纳入默认检索' in label['footer']
    assert label['lessonId']=='122' and label['title']=='甲班的氯化银沉淀记录'
    for part,record in zip(('original','rechecked'),label['records'],strict=True):
        assert sha(folder/(part+'-ions.json'))==record['draftSha256']
        assert sha(folder/(part+'-review.json'))==record['reviewSha256']
        review=read(folder/(part+'-review.json'))
        assert review['use'] and review['digest']==record['draftSha256']
    parent,child=[read(folder/(phase+'-ions.json')) for phase in ('original','rechecked')]
    assert parent['previewDigests']==child['previewDigests']
    assert parent['input']['content']==child['input']['content'] and parent['input']['evidence']==child['input']['evidence']
    assert parent['scientificHash']!=child['scientificHash'] and child['parentDigest']==label['records'][0]['draftSha256']
    assert len(ret['changeFlags'])==7
    for flag in ret['changeFlags']:
        assert flag['sameContent']==flag['samePreview']==(flag['base']!=WATER)
        assert flag['sameEvidence'] and flag['reportedContentChanged']==(flag['scientificHashBefore']!=flag['scientificHashAfter'])
    for r in ret['selectedExports']:
        assert r['publicJsonAndHtmlMatch'] and r['privateMarkersAbsent']==3 and r['contentAndStyleMatch']
    assert ret['defaultChecks']==ret['excludedChecks']==sum(len(r['checks']) for r in ret['routes'])==63
    for r in ret['routes']:
        assert r['active']==9 and r['all']==16
        assert len(r['checks'])==21 and all(t['visibleByDefault'] and not t['excludedCount'] and t['staleSkipped'] for t in r['checks'])
    att=results['attachments']
    assert att['earlierPersonal']['stage']==att['earlierStandalone']['stage']!=att['revisedPersonal']['stage']
    assert all(len(d['modelLinks'])==7 for d in att['examples'])
    earlier,later=att['examples']
    assert earlier['modelLinks']==later['modelLinks'] and earlier['pptxSha256']==later['pptxSha256']
    assert earlier['companions']==later['companions'] and len(earlier['companions'])==7
    assert earlier['matchedStage']==att['earlierStandalone']['stage']
    assert later['matchedStage']==att['revisedPersonal']['stage']
    assert {k for k in earlier['components'] if earlier['components'][k]!=later['components'][k]}==set(later['companions'])
    for r in att['routes']:
        assert r['models']==att['routes'][0]['models'] and r['pages']==att['routes'][0]['pages']
        assert r['singleMatchesPair'] and r['personalMatchesSource']
        assert len(r['models'])==3 and all(abs(t['fromGeometry']-t['fromGlbSpheres'])<.01 for t in r['models'].values())
        assert all(t['stage']==att['revisedPersonal']['stage'] for t in r['pages'].values())
    example=att['skillExample']
    assert example['files']==21 and set(example['verifiedIds'])=={'422','B4-P57#1','lab/mol/CH4',PAIR,'explore/x4-pairs'}
    assert set(earlier['companions'])=={f'V{i:02}.html' for i in (1,2,3,4,5,9,10)}
    assert earlier['slides']==later['slides']==12
    assert [i['slide'] for i in later['modelLinks']]==[1,4,5,5,6,6,11]
    paths=[att['earlierStandalone'],att['routes'][0]['pages'][WATER],
           att['routes'][0]['pages'][PAIR],att['revisedPersonal']]
    ui=results['offline']
    assert ui['offline'] and not ui['externalRequests'] and not ui['pageErrors']
    assert [r['page'] for r in ui['traces']]==['oldHtml','currentHtml','pairHtml','teacherHtml']
    for n,r in enumerate(ui['traces']):
        assert r['sha256']==paths[n]['sha256'] and r['picks']==[2,1,3] and r['expandedCompact']==(n==2)
        assert '95.8 pm' in r['readings'][1] and '104.5°' in r['readings'][-1]
        assert ('空间角' in r['readings'][-1])==(n!=0)
        assert [s['action'] for s in r['poses']]==(['正视','侧视','转回'] if n else [])
        for s in r['poses']:
            assert '104.5°' in s['readout'] and s['averagePixelChange']>.08
            assert s['projection']==('perspective' if s['action']=='转回' else 'orthographic')
            if s['action']=='转回':assert s['differenceFromStart']<.25
            if 'screen' in s:
                assert s['screen'] in ('front.png','side.png') and sha(folder/s['screen'])==s['screenSha256']
    files=results['firefox_pages']
    assert files['fileNavigation'] and not ui['fileNavigation'] and files['offline']
    assert not files['externalRequests'] and not files['pageErrors']
    for f,t in zip(files['traces'],ui['traces'],strict=True):
        assert f['page']==t['page'] and f['sha256']==t['sha256']
        assert '104.5°' in f['readings'][-1] and f['picks']==t['picks']
        assert f['readings']==t['readings'] and f['expandedCompact']==t['expandedCompact']
        assert len(f['poses'])==len(t['poses'])
        for i,j in zip(f['poses'],t['poses'],strict=True):
            assert i['projection']==j['projection'] and i['action']==j['action'] and '104.5°' in i['readout']
            assert i['averagePixelChange']>.08
            if i['action']=='转回':assert i['differenceFromStart']<.25
            if 'screen' in i:
                assert i['screen'] in ('firefox-front.png','firefox-side.png')
                assert sha(folder/i['screen'])==i['screenSha256']
    tabs=results['tabs']
    assert tabs['sequence']==['版本','两版对照','回到当前版','依据']
    assert tabs['bothPreviewsDecoded'] and tabs['noPersonalChanges'] and not tabs['externalRequests']
    assert tabs['id']==child['id'] and tabs['refs']==[q['ref'] for q in child['input']['evidence']]
    versions,refs=tabs['tabs']
    assert versions['text']==label['versionText'] and all(i in refs['text'] for i in tabs['refs'])
    for panel in tabs['tabs']:
        assert panel['screen'] in ('version-view.png','reference-view.png')
        assert sha(folder/panel['screen'])==panel['screenSha256']
    e=results['entries']
    assert all(c['excludePersonal']==(c['case']=='K05') for c in e['checks'])
    assert all('B1-P70' in c['pages'] for c in e['checks'] if c['emitted'])
    assert len(e['checks'])==15 and all(c['emitted']==(c['case'] in ['K01','K05']) for c in e['checks'])
    assert len(e['doctor'])==2 and all(c['exit']==0 for c in e['doctor'])
    d=results['disconnect']
    assert d['actions']==['05','06','07','07','06','07']
    assert d['selectedStillVisibleInSkillOnly'] and d['hookDisabledInSkillOnly'] and d['workBridgesUnaffected']
    assert d['originalMcpJsonValuesPreserved'] and d['configTomlBytesPreserved'] and d['teacherSkillBytesPreserved']
    assert d['beforeDisconnectFolderDigests']==d['afterDisconnectFolderDigests']
    assert len(d['documents'])==sum(state['userFilesPreserved'].values()) and all(i['original']==i['afterDisconnect'] for i in d['documents'])
    assert d['workOnlyReinstall']['reusedBuild'].endswith(NEW[:10])
    assert all(d['workOnlyReinstall'].values())
    assert d['resourceChecksAfter']==[17215,17215]
    return dict(baseline=OLD,candidate=NEW,mode='Linux x86_64, private HOME, install.sh, local MCP stdio, offline Chromium and Firefox',
        liveKimiClientOrModel=False,physicalOfficePlayback=False,changedResources=CHANGED,skillChanges=changed,
        validatedResourcesPerVersion=17215,noCrossBuildResourceHardLinks=True,
        highestSampledProfileBytes=max(v.get('bytes',0) for v in results.values()),originalDocuments=len(d['documents']),
        originalSelections=9,retainedSelections=2,staleProtected=7,savedViaLocalEditor=6,savedViaWorkMcp=1,
        newSelections=7,allRevisionsAfter=16,reviewImagesOpened=edited['reviewedImages'],launchers=11,
        priorWorkStillHistorical=True,workOnlyReinstallKeptCodeOff=True,doctorModes=2,hookCalls=15,mcpRegistrations=3,
        defaultPersonalRetrieval=ret['defaultChecks'],excludePersonal=ret['excludedChecks'],
        approvedPersonalExports=[x['base'] for x in [*ret['selectedExports'],label['selectedExport']]],
        changedFlagWithSameContent=sum(f['sameContent'] and f['reportedContentChanged'] for f in ret['changeFlags']),
        visibleIonsLabel=label['visibleLabel'],verifiedTabSequence=tabs['sequence'],sourcePages=src['pages'],directFragments=src['fragments'],
        teacherConfigValuesPreserved=True,mcpOriginalBytesPreserved=d['mcpOriginalBytesPreserved'],
        tomlAndExistingSkillBytesPreserved=True,waterAngle=c['routes'][0]['water']['angle'],actions=d['actions'],
        modelChecks=sorted(att['routes'][0]['models']),pptxNativeModelsPerBuild=7,updatedCompanionHtml=len(later['companions']),browser=ui['chromium'],
        actualFileBrowser=files['firefox'],chromiumLoad=ui['documentLoad'],firefoxLoad=files['documentLoad'],
        chromiumEngines=sorted(set(i['engine'] for i in ui['traces'])),firefoxEngines=sorted(set(i['engine'] for i in files['traces'])),
        offlineModelsPerBrowser=len(ui['traces']),offlinePoseSequencesPerBrowser=3,allFilesBeforeDisconnect=sum(d['finalFiles'].values()),ok=True)

def advance(a,profile,start,stop):
    assert sys.platform=='linux' and os.uname().machine=='x86_64'
    repo,old,out,tests=[getattr(a,k).resolve() for k in ('repo','old','out','suite')]
    for root,digest in [(repo,NEW),(old,OLD)]:
        assert os.access(root/'runtime'/HOST/'chemview',os.X_OK)
        assert sha(root/'distribution.json')==digest
        assert not out.is_relative_to(root) and not profile.is_relative_to(root)
    assert not a.out.is_symlink() and not profile.is_relative_to(out) and not out.is_relative_to(profile)
    if start=='baseline':
        assert not out.exists() and not profile.exists()
        out.mkdir(mode=0o700,parents=True)
    else:
        assert Profile(profile).home.is_dir() and out.is_dir()
    print('Host',platform.machine(),sys.version.split()[0],flush=True)
    for step in STEPS[STEPS.index(start):STEPS.index(stop)+1]:
        cmd=[sys.executable,'-B',str(HERE/(step+'.py')),'--session',str(profile)]
        if step=='baseline':cmd.extend(['--old',str(old)])
        if step in ['upgrade','state','disconnect']:cmd.extend(['--repo',str(repo)])
        if step=='original_pages':cmd.extend(['--key',str(tests/'cross-volume-key.json')])
        if step=='entries':cmd.extend(['--tests',str(tests/'hooks.json')])
        if step in STEPS[3:]:
            assert not (out/(step+'.json')).exists()
            cmd.extend(['--out',str(out/(step+'.json'))])
        print('Running',step,flush=True)
        proc=subprocess.run(cmd,cwd=profile.parent,timeout=1800)
        if proc.returncode:raise SystemExit(f'{step} did not pass, exit {proc.returncode}')
    if stop==STEPS[-1]:
        save(out/'summary.json',collect(out))
        print('Checked all records.',flush=True)

if __name__=='__main__':
    assert __debug__
    parser=argparse.ArgumentParser(description=__doc__)
    options=parser.add_subparsers(dest='action',required=True)
    for name in ('run','advance'):
        go=options.add_parser(name)
        for k in ['--old','--repo','--out']:go.add_argument(k,type=Path,required=True)
        go.add_argument('--suite',type=Path,default=HERE.parent/'suite')
        if name=='run':go.add_argument('--scratch',type=Path,required=True)
        else:
            go.add_argument('--session',type=Path,required=True)
            go.add_argument('--start',choices=STEPS,default=STEPS[0])
            go.add_argument('--stop',choices=STEPS,default=STEPS[-1])
    options.add_parser('check').add_argument('folder',type=Path)
    a=parser.parse_args()
    if a.action=='run':
        for root in [a.repo.resolve(),a.old.resolve()]:assert not a.scratch.resolve().is_relative_to(root)
        with tempfile.TemporaryDirectory(prefix='cv-',dir=a.scratch.resolve()) as tmp:
            advance(a,Path(tmp)/'profile',STEPS[0],STEPS[-1])
        print('Temporary profile removed.',flush=True)
    elif a.action=='advance':
        assert STEPS.index(a.start)<=STEPS.index(a.stop)
        advance(a,a.session.resolve(),a.start,a.stop)
    else:
        assert collect(a.folder)==read(a.folder/'summary.json')
        print('Saved installation results validated.')
