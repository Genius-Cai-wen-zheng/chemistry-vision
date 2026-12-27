"""Replay an upgrade in a new temporary profile, or check the saved JSON evidence."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from isolated import OLD, NEW, HOST, sha, read, save

STEPS=('baseline','seed','upgrade','inspect_upgrade','restore','consistency','html_pages','disconnect')
RESULTS={'inspect_upgrade':'upgrade','restore':'restore','consistency':'consistency',
         'html_pages':'html_pages','disconnect':'disconnect'}
HERE=Path(__file__).resolve().parent

def collect(folder):
    data={k:read(folder/(k+'.json')) for k in RESULTS.values()}
    assert all(r['ok'] for r in data.values())
    u,d,r,h,x=[data[k] for k in ('upgrade','consistency','restore','html_pages','disconnect')]
    assert u['before']==d['old']==OLD and u['after']==d['new']==NEW
    assert all(z['manifest']==NEW for z in (r,h,x))
    assert u['workspaceReused'] and u['normalShellInstall'] and u['planReadable'] and u['configPreserved']
    assert u['launchersUpdated']==11 and u['bankInitiallyEmpty'] and u['bankAfterUpgrade']==['说明.md']
    assert u['userFilesPreserved']=={'教案':2,'个人资料':7,'备课素材':1}
    assert len(u['bindings'])==3 and all(z['tools']==17 and z['application'].endswith(NEW[:10]) for z in u['bindings'])
    assert [z['after'] for z in u['personal']]==['已选用','底稿有更新'] and u['directReuseOfStaleBlocked']
    assert all(r[k] for k in ['originalRetained','originalImageUnchanged','parentLink','updatedBaseHash',
                             'contentUnchanged','evidenceUnchanged','draftAbsentFromDefault'])
    assert r['childState']=='已选用' and r['oldState']=='底稿有更新'
    assert len(r['previewedBeforeSave'])==len(r['previewedBeforeSelection'])==4
    retrieval=r['defaultRetrieval']
    assert [(z['kind'],z['build'].split('-')[-1]) for z in retrieval]==[
        ('Code',NEW[:10]),('Work',OLD[:10]),('Work',NEW[:10])]
    checks=[j for z in retrieval for j in z['checks']]
    assert len(checks)==9 and all(j['defaultFoundChild'] and j['defaultSkippedStale'] and j['excludedEmpty'] for j in checks)
    assert d['installedFilesVerifiedPerBuild']==17215 and d['referenceSetsChecked']==1369
    assert d['correctAccepted']==5 and d['incorrectRejected']==2
    assert len(d['sourceChecks'])==5 and all(z['pdfTextMatch'] and z['mcpMatch'] and z['libraryMatch'] and z['databaseMatch'] for z in d['sourceChecks'])
    assert [(a['visual'],a['source']) for a in d['visualSourcesAdded']]==[
        ('demos/cell','B3-P25'),('demos/cell/electrolysis','B3-P25'),('demos/ions','B1-P58')]
    assert h['offlineInMemory'] and h['externalRequests']==h['pageErrors']==r['externalRequests']==0
    assert len(h['exports'])==3 and len(h['referenceImages'])==5
    assert [z['export'] for z in u['bindings']]==[z['visual'] for z in h['exports']]
    pages=[j for z in h['exports'] for j in z['opened']]
    assert len(pages)==h['imagesOpened']==8 and all(j['imageDecoded'] and j['exactImageMatch'] and j['zoom'] for j in pages)
    assert all(x[k] for k in ['styleOnlyBlocked','styleColorsAndLayoutEqual','reviewSnapshotsByteIdentical',
        'mcpSettingsRestored','originalTomlByteIdentical','originalSkillByteIdentical','secondDisconnectIdempotent',
        'workIndependentAfterDisconnect','codeReconnected','recoveredVersionFoundAfterReconnect'])
    for file in ('before-review.png','after-review.png'):
        assert (folder/file).read_bytes().startswith(b'\x89PNG\r\n\x1a\n')
    return dict(fromManifest=OLD,toManifest=NEW,environment='Linux x86_64, isolated HOME, CLI installers, local MCP stdio, Chromium',
        syntheticData=True,stages=list(STEPS),resourcesPerRelease=d['installedFilesVerifiedPerBuild'],
        originalUserFiles=sum(u['userFilesPreserved'].values()),emptyBankRecreatedGuideOnly=True,
        affectedExample='demos/ions',previousSelectionAfterUpgrade=r['oldState'],childAfterReview=r['childState'],
        defaultRetrievalChecks=len(checks),explicitOptOutChecks=len(checks),
        referenceAdditions=len(d['visualSourcesAdded']),uniquePages=len(h['referenceImages']),
        offlineExports=len(h['exports']),initialGuideImagesOpened=len(pages),
        disconnects=x['disconnectChecks'],mcpSettingsMatch=x['mcpSettingsRestored'],mcpRawBytesMatch=x['mcpByteIdentical'],
        largestSampledProfileBytes=max(u['bytesAtCheck'],r['bytesAfter'],x['bytesAtCheck']),
        excluded=['live Kimi clients and online models','physical classroom hardware','Windows/macOS',
                  'other demo states and cross-demo navigation'],ok=True)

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
