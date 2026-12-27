"""Prove that only the helper binaries changed. Preserve both probe sets explicitly."""
from collections import Counter
from checks import require
from evidence import read,sha,THIS,DIST,dump

NATIVE=('launchers','scope-boundary','organic-entry','service-speed')
EXE={'work/chemview','dist/chemview.exe'}
def proof(report,manifest):
    r=read(report)
    require(r['versionAtStart']==r['versionAtFinish']==manifest['version'],'服务版本不符 '+report.name)
    require(r['cases'] and Counter(c['conclusion']for c in r['cases'])==r['counts'],'本机复验计数不符')
    require(r['input']['work/chemview']==manifest['files']['work/chemview'],'程序指纹不符')
    for k,v in r['input'].items():require(v==manifest['files'].get(k) and v,'本机验收输入不符 '+k)
    for k,v in r['probeSha256'].items():require(sha(THIS/k)==v,'复验脚本不符 '+k)
    return r

def verify(source,after,snapshot,data,target):
    earlier=DIST.parent/'freeze.json';old=read(earlier);new=read(snapshot)
    require(old['scope']==new['scope']=='full' and old['version']==new['version'],'需同一课程版本的两套完整清单')
    require(set(old['files'])==set(new['files']),'待复测文件增加或删除')
    diffs={k:{'before':v,'after':new['files'][k]}for k,v in old['files'].items() if v!=new['files'][k]}
    require(set(diffs)==EXE or (not diffs and source==after),'除本机工具外仍有改动或历史记录与当前版不是同次执行')
    for k in EXE:
        require(sha(snapshot.parent/k)==new['files'][k] and sha(earlier.parent/k)==old['files'][k],'本机文件与清单不符 '+k)
    prior={};tested={}
    for name in NATIVE:
        file=after/(name+'.json');r=proof(file,new);data[name]=r;tested[name]=sha(file)
        if name not in NATIVE[:2]:continue
        f=source/(name+'.json');prior[name]=proof(f,old)
        require(r['probeSha256']==prior[name]['probeSha256'],'前后验收方法不同')
    before={c['id']:c for c in prior['scope-boundary']['cases']};history=[]
    current={c['id']:c for c in data['scope-boundary']['cases']}
    require(before.keys()==current.keys() and len(current)>=20,'边界用例覆盖不完整')
    for k,c in current.items():
        x=before[k]
        require(x['actual']['inputSha256']==c['actual']['inputSha256']and x['expected']==c['expected'],'边界样例不同 '+k)
        if not diffs or x['conclusion']!='失败':continue
        history.append(dict(title='助手限定资料范围',severity=x['severity'],probe='scope-boundary',id=k,
            former=x['conclusion'],record='r42/scope-boundary.json',recordHash=sha(source/'scope-boundary.json'),
            files=prior['scope-boundary']['input'],priorVersion=old['version']['build'],observed=x['actual'],
            defect='修订前的 Linux 可执行文件 '+old['files']['work/chemview'][:12]+' 在此输入上触发以下问题。'+'、'.join(x['actual']['issues'])))
    organic=data['organic-entry']
    ref='2436d0fdaca78a4386521dd5f1b68914157d26e7df58062239c92e395f07a19b'
    require(organic['files']['demos/organic/46']['sha256']==ref and organic['sameAsIncident'],'第 46 项并非同一份演示 HTML')
    result=dict(version=new['version'],manifestFiles=len(old['files']),changed=diffs,unchanged=len(old['files'])-len(diffs),
        beforeManifestSha256=sha(earlier),afterManifestSha256=sha(snapshot),scope='完整清单覆盖 dist、浏览器来源及 Linux 服务。仅 Linux 服务执行了命令，Windows 入口限文件、脚本和 PE 类型核对。独立导出的第 46 项 HTML 与曾超时样件逐字节相同。其余备课导出如实保留此前程序的输入指纹。',before={k:{'sha256':sha(source/(k+'.json')),'counts':v['counts']}for k,v in prior.items()},
        latest={n:dict(sha256=v,counts=data[n]['counts'])for n,v in tested.items()},samePromptInputs=len(current),previousFailures=len(history))
    file=target/'native-retest.json';dump(file,result)
    supplement=dict(file=file.name,label='本机服务版本与边界复测',sha256=sha(file),version=new['version'],changed=diffs,
                    unchanged=result['unchanged'],previousFailures=len(history))
    return history,supplement

def archive(pack,source,after,snapshot):
    pack.write(snapshot,'final/freeze.json')
    if source!=after:
        for name in NATIVE[:2]:pack.write(source/(name+'.json'),'before/r42/'+name+'.json')
    for name in NATIVE[2:]:
        for shot in sorted((after/name).glob('*.png')):
            pack.write(shot,shot.relative_to(after).as_posix())
