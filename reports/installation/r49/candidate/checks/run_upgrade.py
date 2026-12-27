"""Replay the isolated Linux upgrade, or validate the compact JSON results without installation."""
from isolated import *
import argparse,tempfile
HERE=Path(__file__).resolve().parent
STEPS=['baseline','seed','upgrade','state','clients','original_pages','retrieval','entries','disconnect']

def collect(folder):
    result={k:read(folder/(k+'.json')) for k in STEPS[3:]}
    state=result['state']
    assert (state['before'],state['after'])==(OLD,NEW)
    share=state['sharing']
    assert share['paired']==17215 and share['filesShared']==17212 and share['highestSampledBytes']<2100000000
    assert share['changed']==['app.css','app.js','data/scope.json']
    assert state['emptyQuestionBankRestoredGuideOnly'] and state['launchers']==11
    assert state['userFilesPreserved']=={'教案':2,'备课素材':1,'个人资料':25}
    docs=state['documentation']
    assert len(docs['unchangedSkillSha256'])==7 and docs['userGuideAnnotationPreserved']
    assert docs['codeAndBothLocalWorkCopiesEqual'] and docs['repositoryWorkSkillEqual'] and docs['allDisplayCountsMatched']
    clients=result['clients']
    assert clients['previous']==OLD and clients['current']==NEW and not clients['physicalClients']
    assert [(v['kind'],v['build'].split('-')[-1]) for v in clients['routes']]==[('Code',NEW[:10]),('Work',NEW[:10]),('Work',OLD[:10])]
    for r in clients['routes']:
        assert r['application'].endswith(NEW[:10]) and r['tools']==17 and r['books']==5 and r['active']==8 and r['planFound']
        assert r['figure']['code']=='B4-P57#1' and 'B4-P57' in r['searchCandidates']
        assert abs(r['water']['angle']-104.5)<0.2
    records=clients['routes'][0]['records']
    assert len(records)==8 and all(r['status']=='已选用' and r['inDefault'] for r in records)
    for name in STEPS[5:]:assert result[name]['manifest']==NEW
    sources=result['original_pages']
    assert sources['pages']==len(sources['sources'])==18 and all(s['allPdfSqliteIndexMcp'] for s in sources['sources'])
    assert sum(s['shortQuotes'] for s in sources['sources'])==37
    ret=result['retrieval']
    assert len(ret['routes'])==3 and len(ret['selectedExport']['formats'])>=4
    assert ret['selectedExport']['publicJsonAndHtmlMatch'] and ret['selectedExport']['privateMarkersAbsent']==3
    for r in ret['routes']:
        assert len(r['checks'])==18 and all(t['visibleByDefault'] and not t['excludedCount'] for t in r['checks'])
    e=result['entries']
    assert len(e['checks'])==15 and all(c['emitted']==(c['case'] in ['K01','K05']) for c in e['checks'])
    assert len(e['doctor'])==2 and all(c['exit']==0 for c in e['doctor'])
    d=result['disconnect']
    assert d['actions']==['05','06','07','07','06','07']
    assert d['selectedStillVisibleInSkillOnly'] and d['hookDisabledInSkillOnly'] and d['workBridgesUnaffected']
    assert d['originalMcpJsonValuesPreserved'] and d['configTomlBytesPreserved'] and d['teacherSkillBytesPreserved']
    assert len(d['documents'])==28 and all(i['original']==i['afterDisconnect'] for i in d['documents'])
    return dict(baseline=OLD,candidate=NEW,mode='Linux x86_64, isolated HOME, shell installation and local MCP registrations',
        liveClientOrModel=False,changedResources=share['changed'],deduplicatedTemporaryFiles=share['filesShared'],
        highestSampledBytes=max(share['highestSampledBytes'],ret['bytes'],d['bytes']),originalDocuments=28,
        retainedSelections=8,launchers=11,skillCopiesVerified=True,doctorModes=2,hookCalls=15,mcpRegistrations=3,
        defaultPersonalRetrieval=54,excludePersonal=54,personalExportApproved=True,sourcePages=18,directFragments=37,
        teacherConfigValuesPreserved=True,mcpOriginalBytesPreserved=d['mcpOriginalBytesPreserved'],
        tomlAndExistingSkillBytesPreserved=True,waterAngle=clients['routes'][0]['water']['angle'],actions=d['actions'],ok=True)

def run(a):
    assert sys.platform=='linux' and os.uname().machine=='x86_64'
    repo,old,out,scratch,tests=[getattr(a,k).resolve() for k in ('repo','old','out','scratch','suite')]
    for root,digest in [(repo,NEW),(old,OLD)]:
        assert os.access(root/'runtime'/HOST/'chemview',os.X_OK)
        assert sha(root/'distribution.json')==digest
        assert not out.is_relative_to(root) and not scratch.is_relative_to(root)
    assert scratch.is_dir() and not out.exists() and not a.out.is_symlink()
    out.mkdir(mode=0o700,parents=True)
    with tempfile.TemporaryDirectory(prefix='local-chem-',dir=scratch) as tmp:
        profile=Path(tmp)/'test'
        for step in STEPS:
            cmd=[sys.executable,'-B',str(HERE/(step+'.py')),'--session',str(profile)]
            if step=='baseline':cmd.extend(['--old',str(old)])
            if step in ['upgrade','state']:cmd.extend(['--repo',str(repo)])
            if step=='original_pages':cmd.extend(['--key',str(tests/'cross-volume-key.json')])
            if step=='entries':cmd.extend(['--tests',str(tests/'independent.json')])
            if step in STEPS[3:]:cmd.extend(['--out',str(out/(step+'.json'))])
            print('Running',step,flush=True)
            subprocess.run(cmd,cwd=tmp,check=True)
        save(out/'summary.json',collect(out))
    print('Results checked, temporary profile removed.',flush=True)

if __name__=='__main__':
    assert __debug__
    parser=argparse.ArgumentParser(description=__doc__)
    options=parser.add_subparsers(dest='action',required=True)
    go=options.add_parser('run')
    for k in ['--old','--repo','--out','--scratch','--suite']:go.add_argument(k,type=Path,required=True)
    options.add_parser('check').add_argument('folder',type=Path)
    a=parser.parse_args()
    if a.action=='run':run(a)
    else:
        assert collect(a.folder)==read(a.folder/'summary.json')
        print('Saved installation results validated.')
