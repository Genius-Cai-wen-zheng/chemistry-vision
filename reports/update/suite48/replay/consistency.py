"""Final joins on one release including the Linux binary and fresh browser outputs."""
import argparse,os,tempfile,datetime,sys
from pathlib import Path
from relay import expected
from evidence import AUDIT,DIST,HOST,THIS,read,sha,dump
from publish import collect
from run import fields
from collections import Counter
def check(root,sc,out,config=None):
    assert root.is_relative_to(AUDIT) and out.resolve().is_relative_to(root)
    assert DIST==root/'runtime/dist'
    fixture=read(root/'control/fixture.json')
    assert sha(HOST)==fixture['runtime']['linux-amd64']
    config=config or {}
    if (root/'control/catalog.json').is_file():
        groups=read(root/'control/catalog.json')['groups']
        take_sc={k for k,v in groups.items()if v['batch']=='science48'}
    else:take_sc={k for k,v in fields().items()if v in ('science','baseline')}
    files={}
    with tempfile.TemporaryDirectory(dir=root)as f:
        temp=Path(f)
        for key in [*fields().keys(),'cold-recheck','overlay-replay']:
            if key in take_sc:folder=sc
            else:folder=root/config.get(key,'')/'raw'
            file=folder/(key+'.json')
            assert file.is_file(),key
            os.link(file,temp/file.name);files[key]=sha(file)
        (temp/'field-export').mkdir()
        os.link(root/'raw/field-export/unconfirmed.json',temp/'field-export/unconfirmed.json')
        groups,missing,v=collect(temp,False)
        assert not missing and v==expected
    model_ids={r['id']for r in groups['models']['cases'] if r['id']!='models/index'}
    statuses={};assets=read(DIST/'data/library.json')['assets']
    bykind=lambda *tags:{a['id']for a in assets if a['kind']in tags}
    assert model_ids==bykind('mol','compare','solid')
    assert bykind('mol')=={c['id']for c in groups['semantics']['cases']}
    assert {'replay/'+k for k in bykind('extra')}=={c['id']for c in groups['panels']['cases']if c['id']!='panels/browser'}
    assert bykind('extra')=={c['id']for c in groups['step-references']['cases']if c['id'].startswith('explore/')}
    compact=groups['inline-export']['cases']
    for name in ['touch-auto','touch-canvas','touch-webgl']:
        row=next(r for r in groups[name]['cases']if r['id']=='STABILITY/lab-motion-lab')
        statuses[name]=dict(turns=len(row['actual']['turns']),conclusion=row['conclusion'])
    result=dict(stamp=v,finished=datetime.datetime.now(datetime.timezone.utc).isoformat(),
      documents=files,binaries=fixture['runtime'],probes={k:sha(THIS/k)for k in ('publish.py','run.py')},
      missing=missing,groups=len(files),assets=len(assets),models=len(model_ids),units=len(groups['units']['cases']),
      semantics=len(bykind('mol')),solids=len(bykind('solid')),panels=len(bykind('extra')),inlineFiles=len(compact),stability=statuses,
      purpose='同版课程清单、浏览过的编号、媒体、分子语义、双模型、晶体、点测、面板及导出 HTML 等输入交叉校验。易受并发影响的计时由专用低负载批次提取。')
    assert not out.exists();dump(out,result)
    print({k:v for k,v in result.items() if k not in ('documents','probes')})
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--science',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True);p.add_argument('--override',type=Path)
    o=p.parse_args();check(o.root.resolve(),o.science.resolve(),o.out,read(o.override)if o.override else {})
