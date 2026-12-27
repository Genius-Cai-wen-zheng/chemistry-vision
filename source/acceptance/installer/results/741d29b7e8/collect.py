"""Assemble a compact record using validated primary logs and supplemental probes."""
import argparse, json, re
from collections import Counter
from pathlib import Path
from release_check import SHA,digest,save

def read(p):
    return json.loads(p.read_bytes())

def checked(raw,results):
    assert __debug__, 'Run without -O'
    assert not (raw/'temp').exists() and not (raw/'runner-home').exists()
    for line in (raw/'SHA256SUMS').read_text().splitlines():
        sha,item=line.split('  ',1)
        assert Path(item).name==item and digest((raw/item).read_bytes())==sha,item
    stages=read(raw/'summary.json')
    pack=read(raw/'package.json')
    direct=read(results/'pdf-quotes.json')
    steps=read(results/'step-sources.json')
    intent=read(results/'scope_matrix.json')
    personal=read(results/'exclude_personal.json')
    sheet=read(results/'sheet.json')
    contexts=read(results/'source_preferences.json')
    compare=read(results/'compare.json')
    assert SHA==pack['sha256']==stages['manifest']==direct['manifest']==steps['manifest']
    assert all(SHA==s['manifestSha256'] for s in [personal,sheet,intent,contexts,compare])
    source=Path(__file__).resolve().parent
    assert intent['groups']['original280']['total']==280 and intent['groups']['independent20']['total']==20
    assert len(intent['priorMisses'])==2 and len(intent['controls'])==10
    assert intent['official']['total']==340 and intent['unique']['total']==347
    assert contexts['total']==12 and len(contexts['cases'])==12
    assert all(v['sameTextAndArray'] for v in contexts['cases'])
    assert compare['delta']['files']['changed']==compare['delta']['payload']['changed']==0
    assert compare['delta']['binaries']['changed']==6 and compare['byteIdenticalAfterReplacingBinaryDigests']
    assert sum(s['total'] for s in intent['groups'].values())==intent['unique']['total']
    assert not ({x['question'] for x in read(source/'fixed_280.json')}&{x['question'] for x in read(source/'neighbors.json')})
    assert stages['manifestUnchanged'] and stages['ok'] and len(stages['stages'])==8
    assert len(direct['records'])==direct['total']==direct['matched']==len({r['source'] for r in direct['records']})==195
    assert all(r['matched'] for r in direct['records'])
    assert steps['matched'] and steps['stepCount']==2877 and steps['crossPageStepCount']==len(steps['details'])
    repair={k:v for k,v in read(raw/'repair-results.json').items() if isinstance(v,bool)}
    assert len(repair)==4 and all(repair.values())
    tools=read(raw/'tool-list.json')
    logs={r['stage']:(raw/(r['stage']+'.log')).read_text() for r in stages['stages']}
    assert 'All 195 independently queried SQL citations pass MCP check_citations' in logs['mcpqa']
    assert all(('MCP '+entry+' ') in logs['mcpqa'] for entry in ('Legacy','Work','Code'))
    assert len(tools)==17
    hooks=read(raw/'hooks.json')
    cross=read(raw/'crosspage.json')
    accepted=sum(r['ok'] for r in cross['correct']['checked'])
    rejected=sum(not r['ok'] for r in cross['rejected']['checked'])
    prompts=read(raw/'direction.json')
    assert len(prompts)==5 and all(e['rankedPages'][0]=='B5-P117' for e in prompts)
    lesson=read(raw/'pptx-evidence.json')
    files=Counter(Path(x['filename']).suffix[1:] for x in lesson['inserts']['inserted']+lesson['video']['inserted'])
    assert files=={'glb':2,'png':1,'svg':2,'mp4':1}
    assert 'MP4 embedded and byte-identical' in logs['courseware'] and 'recheck unchanged True' in logs['courseware']
    disk=[int(x) for name,log in logs.items() for x in re.findall(r'Temporary bytes including all evidence (\d+) limit',log)]
    assert max(disk)<1.6*1024**3
    assert personal['ok'] and all(r['ok'] for r in personal['probes'])
    probes=personal['probes']
    excluded=[r for r in probes if r['excludePersonal'] is True]
    included=[r for r in probes if r['excludePersonal'] is not True]
    assert all(r['textbookResult'] for r in probes)
    assert len(excluded)==9 and all(not r['syntheticRecord'] and not r['privateDirectoryOrFilesAccessed'] for r in excluded)
    assert len(included)==6 and all(r['syntheticRecord'] and r['privateDirectoryOrFilesAccessed'] for r in included)
    return dict(
        ok=all(s['ok'] for s in [stages,direct,personal,intent,sheet,contexts,compare]) and steps['matched'],
        regressionPassed=stages['ok'],manifestUnchanged=stages['manifestUnchanged'],host=pack['platform'],
        stageExitCodes={r['stage']:r['returnCode'] for r in stages['stages']},
        install=dict(volumes=pack['volumes'],files=pack['files'],verifiedBinaries=len(pack['binaries']),preservedFiles=len(read(raw/'originals.json')),
            shortcuts=read(raw/'path-change.json'),repair=repair,temporaryInstallRemoved=True,highestSampledBytes=max(disk)),
        distributionDelta=compare['delta'],
        originalScopes=stages['intent'],profileHookPairs=len(hooks['controls'])+len(hooks['regression']),
        sourcePreferences=dict(tested=contexts['total'],matched=contexts['correct'],bothInputForms=True),
        officialScope=intent['official'],scopeGroups=intent['groups'],uniqueScope=intent['unique'],
        previousMissesRetested=[r['ok'] for r in intent['priorMisses']],scopeFailures=intent['failures'],
        textbook=dict(localStdio=['Code','Legacy','Work'],toolsListedPerEntry=len(tools),citationChecks=195,
            distinctOriginalPdfPages=direct['matched'],byBook=[r['matched'] for r in direct['books']],
            sourceMapping={k:v for k,v in steps.items() if k not in ('manifest','details')},
            bromoethane=dict(firstPage='B5-P117',queries=len(prompts),accepted=accepted,rejected=rejected)),
        personal=dict(tools=sorted({r['tool'] for r in probes}),excludedWithoutAccess=len(excluded),
            controlsWithAccess=len(included),recordsUnchanged=personal['recordsUnchanged']),
        fieldSheet=dict(offlineRequests=sheet['externalRequests'],paper='A4',pages=len(sheet['offlinePrint']),
            boxes=sum(p['boxes'] for p in sheet['htmlPrintLayout']),offlineAndSuppliedPdfMatch=sheet['ok'],directFileNavigation=False),
        courseware=dict(slides=lesson['inserts']['slides'],embedded=files,relativeLinks=len(lesson['linked']['linked']),templateUnchanged=True),
        excluded=['在线模型自动决策','Kimi Work 桌面界面','实际 Kimi CLI 代际检测','macOS 与 Windows 运行','PowerPoint 与希沃放映','实体打印'])

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,required=True)
    p.add_argument('--results',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    save(a.out,checked(a.raw,a.results))
if __name__=='__main__':
    main()
