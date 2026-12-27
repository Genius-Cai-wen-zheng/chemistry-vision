"""Keep only independently measured results whose full inputs are unchanged.
The old HTML example, executable launches, authoring service, new offline exports
and performance tests must always run again. No result contents are rewritten.
"""
import argparse,shutil
from pathlib import Path
from evidence import AUDIT,BASE,DIST,THIS,sha,read,dump
from checks import require
from run import fields
EXCLUDED={'dist/chemview.exe','work/chemview','dist/examples/polarity.html'}
ALLOW={'classroom','layouts','playback','science'}
def compare(old,latest):
    a,b=read(old),read(latest)
    require(a['version']==b['version']and a['scope']==b['scope']=='full','必须是同一课程构建的两个完整快照')
    diff={k:dict(before=a['files'].get(k),after=b['files'].get(k))for k in sorted(set(a['files'])|set(b['files']))if a['files'].get(k)!=b['files'].get(k)}
    require(set(diff)==EXCLUDED and set(a['files'])==set(b['files']),'授课程序、数据、教材或其他资产有任何变化均需全量重测')
    return dict(version=a['version'],changed=diff,unchanged=len(a['files'])-len(diff),files=len(b['files']),
                beforeSnapshotSha256=sha(old),afterSnapshotSha256=sha(latest),reports={})
def transfer(o):
    source=AUDIT/o.source;target=AUDIT/o.target
    require(source.parent==target.parent==AUDIT and source!=target and source.is_dir()and target.is_dir(),'请使用两个已经创建的工作目录')
    former=AUDIT/'freeze'/o.snapshot/'freeze.json';current=DIST.parent/'freeze.json'
    require(former.resolve().is_relative_to(AUDIT/'freeze')and former!=current,'旧快照位置错误')
    summary=compare(former,current);known=read(current)['files']
    allow={n for n,g in fields().items()if g in ALLOW or n in ('review-sources','step-pages')}
    allow.discard('diagram-labels')  # The imported step selector was independently expanded.
    for name in sorted(allow):
        src=source/(name+'.json');r=read(src)
        require(summary['version']==r['versionAtStart']==r['versionAtFinish'],'不同版本 '+name)
        require('build-changed'not in {v['id']for v in r['cases']},'运行内版本改变 '+name)
        require(not (EXCLUDED & set(r['input'])),'测试依赖已变化 '+name)
        for key,digest in r['input'].items():
            require(key not in EXCLUDED,'原输入不同 '+key)
            if not digest:continue
            if key in known:require(known[key]==digest,'快照输入摘要错误 '+key)
            else:require(sha(BASE/key)==digest,'独立佐证或原始课本摘要不同 '+key)
        for file,digest in r['probeSha256'].items():require(sha(THIS/file)==digest,'独立检测器已变化 '+file)
        for file,digest in r.get('network',{}).get('localFiles',{}).items():
            require('dist/'+file not in EXCLUDED and known.get('dist/'+file)==digest,'浏览器加载过不同资源 '+file)
        summary['reports'][name]=dict(sha256=sha(src),started=r['started'],finished=r['finished'],counts=r['counts'])
    for name in sorted(allow):
        item=source/(name+'.json')
        for file in [item]+[f for f in (source/name).rglob('*') if f.is_file() and f.suffix in ('.png','.json')]:
            dst=target/file.relative_to(source)
            if dst.exists():require(sha(dst)==sha(file),'已有其他复测原件 '+name)
            else:
                dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(file,dst)
            require(sha(dst)==sha(file),'复测原件复制不完整 '+name)
    summary['scope']='同一主课件和场景，原始记录、脚本与输入摘要均核对。示范课、授课启动、全部本机服务依赖及稳定性另行实测。'
    dump(target/'unchanged.json',summary)
    print('records',len(summary['reports']),'identical files',summary['unchanged'],'new inputs',list(summary['changed']))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for s in ('source','target','snapshot'):p.add_argument('--'+s,required=True)
    transfer(p.parse_args())
