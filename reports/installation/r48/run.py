"""Replay an upgrade in a new temporary profile, or check the saved JSON evidence."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from isolated import OLD, NEW, HOST, sha, read, save

STEPS=('baseline','seed','upgrade','control','inspect_upgrade','restore','consistency','html_pages','disconnect','preserve')
RESULTS={'control':'control','inspect_upgrade':'upgrade','restore':'restore','consistency':'consistency',
         'html_pages':'html_pages','disconnect':'disconnect','preserve':'preserve'}
HERE=Path(__file__).resolve().parent

def collect(folder):
    data={k:read(folder/(k+'.json')) for k in RESULTS.values()}
    assert all(r['ok'] for r in data.values())
    u,d,r,h,x,c=[data[k] for k in ('upgrade','consistency','restore','html_pages','disconnect','control')]
    assert c['before']==u['before']==d['old']==OLD and c['after']==u['after']==d['new']==NEW
    assert all(z['manifest']==NEW for z in (r,h,x))
    affected={'demos/ions','demos/cell','demos/cell/electrolysis','demos/balance','table','demos/ph'}
    proof=data['preserve']
    assert proof['before']==OLD and proof['after']==NEW
    assert proof['mcpSettingsMatch'] and proof['numericValuesPreserved']
    assert (proof['originalMcpSha256']==proof['afterMcpSha256'])==x['mcpByteIdentical']
    assert len(proof['originalFiles'])==28 and all(i['old']==i['afterDisconnect'] for i in proof['originalFiles'])
    privacy=proof['personalExport']
    assert privacy['teacherHtmlMatchesPublicJson'] and privacy['privateFieldsAbsent']
    assert privacy['includedPages']==['B4-P16'] and privacy['privateTextMarkersNotFound']==3
    assert len(proof['guideDiff'])==4 and all(t['addedLines']>0 and not t['removedLines'] for t in proof['guideDiff'])
    assert len(proof['controlPages'])==4 and all(i['pdfTextMatch'] and i['dbMatch'] and i['mcpMatch'] and i['libraryMatch'] for i in proof['controlPages'])
    assert len(proof['tableTool'])==2 and all(i['formats']==['html','png'] and i['stepOneRejected'] for i in proof['tableTool'])
    assert {v['base'] for v in proof['versionComparison']}==affected
    assert all(v['equalContent'] and v['equalEvidence'] and v['equalPreviews'] and v['differentBaseHash']
        and v['previousScientificHash']!=v['currentScientificHash'] for v in proof['versionComparison'])
    first,last=c['observations']
    assert first['stageTrimmedSha256']!=last['stageTrimmedSha256']
    assert first['unchangedDemoMetadataSha256']==last['unchangedDemoMetadataSha256']
    assert first['textbookJsSha256']==last['textbookJsSha256']
    assert c['preUpgradeRecords']==8 and c['independentControl']['base']=='B3-P14'
    assert len(first['readings'])==len(last['readings'])==8
    assert all(z['inDefault'] and z['status']=='已选用' for z in first['readings'])
    assert {z['base'] for z in last['readings'] if z['inDefault']}=={None,'B3-P14'}
    assert {z['base'] for z in last['readings'] if z['status']=='底稿有更新'}==affected
    for a,b in zip(first['readings'],last['readings'],strict=True):
        assert all(a[k]==b[k] for k in ('base','previewSha256','immutableBaseHash'))
    assert u['workspaceReused'] and u['normalShellInstall'] and u['planReadable'] and u['configPreserved']
    assert u['launchersUpdated']==11 and u['bankInitiallyEmpty'] and u['bankAfterUpgrade']==['说明.md']
    assert u['userFilesPreserved']=={'教案':2,'个人资料':25,'备课素材':1}
    assert len(u['bindings'])==5 and all(z['tools']==17 and z['application'].endswith(NEW[:10]) for z in u['bindings'])
    assert u['directReuseOfStaleBlocked'] and u['directReuseRejections']==6
    assert {z['base'] for z in u['personal'] if z['after']=='底稿有更新'}==affected
    documentation=u['installedGuides']
    assert documentation['guideDirectory']=='app/1.0.0-'+NEW[:10]+'/guides'
    assert documentation['skillFilesCompared']==7 and len(documentation['files'])==4
    for doc in documentation['files']:
        assert doc['priorSha256']!=doc['currentSha256']
        if 'existingTeacherPath' in doc:
            assert doc['keptOldUserFile'] and not doc['newEntryLabelInPreservedFile']
        else:
            assert doc['codeUpdated'] and doc['newWorkMatches'] and doc['oldWorkStillHistorical']
    assert len(u['staleExportRejections'])==6 and {z['base'] for z in u['staleExportRejections']}==affected
    assert all(z['noFileCreated'] and '尚未选用' in z['error'] for z in u['staleExportRejections'])
    approved=r['selectedExport']
    assert approved['newVersionExported'] and approved['base']=='table' and approved['privateReviewOmitted']
    assert set(approved['oldExportsRejectedAfterSelection'])==affected
    families=r['selectedFamilies']
    assert len(families)==6 and {z['base'] for z in families}==affected
    for z in families:
        assert z['entryLabel']=='核对并另存新版' and z['editorOpened'] and z['noStaleChoosePlayCartExportOrStyle']
        assert z['draftExportRejected']
        assert z['parentRetained'] and z['parentStatus']=='底稿有更新' and z['childStatus']=='已选用'
        assert z['immutableParentHash']!=z['currentHash'] and z['depth']==2
        assert z['sameContentAndEvidence'] and z['draftAbsentFromDefault']
        assert z['identicalPreviewSha256']==next(a for a in first['readings'] if a['base']==z['base'])['previewSha256']
        assert len(z['previewedBeforeSave'])==len(z['previewedBeforeSelection'])==(4 if z['base']=='demos/ions' else 3)
    retrieval=r['defaultRetrieval']
    assert [(z['kind'],z['build'].split('-')[-1]) for z in retrieval]==[
        ('Code',NEW[:10]),('Work',OLD[:10]),('Work',NEW[:10])]
    checks=[j for z in retrieval for j in z['checks']]
    for z in retrieval:
        assert z['activeCount']==8 and z['allCount']==14
        assert {(m['base'],m['tool']) for m in z['checks']}=={
            (b,t) for b in affected for t in ['search_chemistry','prepare_lesson','get_lesson']}
    assert len(checks)==54 and all(j['defaultFoundChild'] and j['defaultSkippedAllStale'] and j['excludedEmpty'] for j in checks)
    assert d['installedFilesVerifiedPerBuild']==17215 and d['referenceSetsChecked']==1369
    assert d['correctAccepted']==16 and d['incorrectRejected']==2
    assert len(d['sourceChecks'])==16 and all(z['pdfTextMatch'] and z['mcpMatch'] and z['libraryMatch'] and z['databaseMatch'] for z in d['sourceChecks'])
    assert {(a['visual'],a['source']) for a in d['visualSourcesAdded']}=={
        ('demos/cell','B3-P25'),('demos/cell/electrolysis','B3-P25'),('demos/ions','B1-P58'),
        ('demos/ions','B3-P120'),('demos/balance','B3-P85'),('table','B2-P14')}
    assert h['offlineInMemory'] and h['externalRequests']==h['pageErrors']==r['externalRequests']==0
    assert h['additionalRoutesChecked']==5 and len(h['exports'])==5 and len(h['referenceImages'])==16
    assert [z['export'] for z in u['bindings']]==[z['visual'] for z in h['exports']]
    pages=[j for z in h['exports'] for j in z['opened']]
    assert len(pages)==h['imagesOpened']==19 and all(j['imageDecoded'] and j['exactImageMatch'] and j['zoom'] for j in pages)
    switches=[z['switchCheck'] for z in h['exports'] if z['switchCheck']]
    assert len(switches)==2 and all(z['guideHeadingMatches'] and z['originalGuideHeadingMatches'] for z in switches)
    assert len(x['hookChecks'])==9 and all(i['expected']==i['contextEmitted'] for i in x['hookChecks'])
    assert sum(i['contextEmitted'] for i in x['hookChecks'])==3
    assert set(x['rejectedBases'])==affected
    assert all(x[k] for k in ['styleOnlyBlocked','styleColorsAndLayoutEqual','reviewSnapshotsByteIdentical',
        'mcpSettingsRestored','originalTomlByteIdentical','originalSkillByteIdentical','secondDisconnectIdempotent',
        'workIndependentAfterDisconnect','codeReconnected','recoveredVersionFoundAfterReconnect'])
    for file in ('before-review.png','after-review.png'):
        assert (folder/file).read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
    return dict(fromManifest=OLD,toManifest=NEW,environment='Linux x86_64, isolated HOME, CLI installers, local MCP stdio, Chromium',
        syntheticData=True,stages=list(STEPS),resourcesPerRelease=d['installedFilesVerifiedPerBuild'],
        originalUserFiles=sum(u['userFilesPreserved'].values()),emptyBankRecreatedGuideOnly=True,
        originalSelectionsBeforeUpgrade=8,bothPageControlsPreparedOnOriginalRelease=True,
        versionedGuideDirectory=documentation['guideDirectory'],oldGuideCopiesPreserved=True,
        codeAndCurrentWorkSkillFiles=documentation['skillFilesCompared'],historicalWorkKeptPriorSkill=True,
        actionableReviewButtons=len(families),staleExportsRefusedBeforeRecheck=len(u['staleExportRejections']),
        draftsRefused=len(families),staleExportsRefusedAfterRecheck=len(approved['oldExportsRejectedAfterSelection']),
        approvedPersonalExport=approved['base'],
        affectedSamples=sorted(affected),retainedSelections=[None,'B3-P14'],
        tableStepOneRejectedInBothBuilds=True,oldEngineAndNewEngineDiffer=True,unchangedDemoAlsoRequiresReview=True,
        childVersionsSelected=len(families),originalsRetained=True,reviewedScreens=sum(
            len(z['previewedBeforeSave'])+len(z['previewedBeforeSelection']) for z in families),
        defaultRetrievalChecks=len(checks),explicitOptOutChecks=len(checks),
        referenceAdditions=len(d['visualSourcesAdded']),uniquePages=len(h['referenceImages']),
        offlineExports=len(h['exports']),initialGuideImagesOpened=len(pages),pairedCellSwitches=len(switches),additionalRoutesChecked=h['additionalRoutesChecked'],
        promptHookChecks=len(x['hookChecks']),disconnects=x['disconnectChecks'],mcpSettingsMatch=x['mcpSettingsRestored'],mcpRawBytesMatch=x['mcpByteIdentical'],
        largestSampledProfileBytes=max(u['bytesAtCheck'],r['bytesAfter'],x['bytesAtCheck']),
        excluded=['live Kimi clients and online models','physical classroom hardware','Windows/macOS',
                  'all other demo state combinations'],ok=True)

def replay(old,repo,out):
    if sys.platform!='linux' or os.uname().machine not in ('x86_64','amd64'):
        raise SystemExit('This replay needs Linux x86_64.')
    if out.exists() or out.is_symlink():
        raise SystemExit('Use a new output directory.')
    for root,expected in [(old,OLD),(repo,NEW)]:
        assert not out.is_relative_to(root) and not root.is_relative_to(out)
        assert sha(root/'distribution.json')==expected
        assert os.access(root/'runtime'/HOST/'chemview',os.X_OK)
    out.mkdir(mode=0o700,parents=True)
    with tempfile.TemporaryDirectory(prefix='u-',dir=out) as tmp:
        profile=Path(tmp)/'test'
        for name in STEPS:
            command=[sys.executable,'-B',str(HERE/(name+'.py')),'--session',str(profile)]
            if name=='baseline':command+=['--old',str(old)]
            if name=='upgrade':command+=['--repo',str(repo)]
            if name in RESULTS:command+=['--out',str(out/(RESULTS[name]+'.json'))]
            print('Running',name,flush=True)
            subprocess.run(command,cwd=tmp,check=True)
            if name=='restore':
                for file in ('before-review.png','after-review.png'):
                    shutil.copyfile(profile/file,out/file)
        save(out/'summary.json',collect(out))
    print('Verified and removed the temporary installation.',flush=True)

def main():
    if not __debug__:raise SystemExit('Run with Python assertions enabled.')
    cli=argparse.ArgumentParser(description=__doc__)
    commands=cli.add_subparsers(dest='action',required=True)
    run=commands.add_parser('run')
    for name in ('--old','--repo','--out'):run.add_argument(name,type=Path,required=True)
    verify=commands.add_parser('check')
    verify.add_argument('folder',type=Path)
    args=cli.parse_args()
    if args.action=='check':
        assert read(args.folder/'summary.json')==collect(args.folder)
        print('Saved evidence is consistent. No installation was started.')
    else:
        if args.out.is_symlink():raise SystemExit('Output must be a new directory.')
        replay(args.old.resolve(),args.repo.resolve(),args.out.resolve())

if __name__=='__main__':main()
