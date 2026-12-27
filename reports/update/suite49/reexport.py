"""Send the original release requests to the new Linux binary. Keep byte evidence per output."""
from pathlib import Path
from collections import OrderedDict
from pack_capture import sha,sha_bytes,dumps,read,utc,NEW
import argparse,asyncio,tempfile,os,shutil,gzip,json,zipfile,re
def requests(prior):
    groups={};old={};base={}
    with zipfile.ZipFile(prior/'raw.zip')as z:
        for name in ('step-html','organic-entry'):
            f='raw/'+name+'.json';blob=z.read(f);doc=json.loads(blob);base[f]=sha_bytes(blob)
            items={v['id']:v['actual']for v in doc['cases']if 'request'in v['actual']}if name=='step-html'else doc['files']
            for k,item in items.items():
                key=name+'/'+str(item['batch'])
                if key in groups:assert groups[key]==item['request']
                else:groups[key]=item['request']
                assert item['request']['visualFormats']==['html']and k in item['request']['visuals']and k not in old
                old[k]=dict(file=item['file'],primary=item['primary'],size=item['size'],manifest=item['manifestSha256'],sha256=item['sha256'])
    assert len(groups)==10 and len(old)==110 and sum(len(b['visuals'])for b in groups.values())==110
    return groups,old,base
async def collect(root,prior):
    from mcp import ClientSession,StdioServerParameters
    from mcp.client.stdio import stdio_client
    raw=gzip.decompress((root/'assembly/after.json.gz').read_bytes());assert sha_bytes(raw)==NEW
    m=json.loads(raw);dist=root/'runtime/dist';cpu=root/'runtime/work/chemview'
    records=dict(started=utc(),requestCode=sha(Path(__file__)),manifest=NEW,
        version=read(root/'runtime/work/build/scene-version.json'),binary=sha(cpu),
        input={k:sha(dist/k)for k in ['data/library.json','data/stage.html','app.js','app.css','index.html']},
        groups={},results={})
    assert records['binary']==m['binaries']['linux-amd64']
    assert all(m['files'][k]==v for k,v in records['input'].items())
    groups,old,records['sourceLogs']=requests(prior)
    with tempfile.TemporaryDirectory(dir=root,prefix='derive-')as scratch:
        scratch=Path(scratch).resolve()
        for k in ['books','pages','data','previews']:(scratch/k).symlink_to(dist/k,target_is_directory=True)
        for k in ['app.js','app.css','index.html']:shutil.copyfile(dist/k,scratch/k)
        for k in ['个人资料','题库','教案']:(scratch/k).mkdir()
        call=StdioServerParameters(command=str(cpu),args=['--root',str(scratch),'mcp'],env=dict(os.environ,GOMAXPROCS='1'))
        async with stdio_client(call)as pipes:
            async with ClientSession(*pipes)as client:
                info=await client.initialize()
                records['server']=dict(name=info.serverInfo.name,version=info.serverInfo.version)
                for name,params in groups.items():
                    result=await client.call_tool('export_materials',params)
                    assert not result.isError,result.content[0].text[:180]
                    report=json.loads(result.content[0].text)
                    output=scratch/'备课素材'/Path(report['folder'].replace(chr(92),'/')).name
                    assert output.is_dir()and output.resolve().parent==scratch/'备课素材'
                    itemfile=output/'materials.json';items=read(itemfile)
                    assert [a['id']for a in items['materials']]==params['visuals']
                    records['groups'][name]=dict(request=params,manifest=sha(itemfile))
                    for item in items['materials']:
                        k=item['id'];target=output/item['files']['html']
                        assert target.resolve().parent==output and target.is_file()and k not in records['results']
                        d=dict(file=target.name,primary=item['source'],size=target.stat().st_size,manifest=sha(itemfile),sha256=sha(target))
                        records['results'][k]=dict(group=name,actual=d,previous=old[k],same=old[k]['sha256']==d['sha256'])
                        if not records['results'][k]['same']:
                            different=root/'inspect';different.mkdir(exist_ok=True)
                            shutil.copyfile(target,different/(k.replace('/','-')+'.html'))
                            print('CHANGED',name,k,flush=True)
                    print(name,len(records['results']),'of',len(old),flush=True)
                    shutil.rmtree(output)
    assert set(records['results'])==set(old)
    records['ended']=utc()
    dumps(root/'html-results.json',records)
    assert all(x['same']for x in records['results'].values())
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--root',type=Path,required=True);ap.add_argument('--prior',type=Path,required=True)
    o=ap.parse_args();dst=o.root.resolve();assert dst.is_relative_to(Path('work/seewo-audit').resolve())and not(dst/'html-results.json').exists()
    asyncio.run(collect(dst,o.prior))
