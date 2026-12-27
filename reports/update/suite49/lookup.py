"""Replay teacher lookups through published binaries, without existing personal data."""
import argparse,asyncio,base64,collections,gzip,json,os,sys,re,tempfile
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from pack_capture import sha,sha_bytes,read,dumps,utc
from hook_replay import cases,CODES,watch
VIS={'X01':'explore/x5-pairing','X02':'explore/x1-walk123','X03':'explore/x4-structuredb'}
def normalize(t):return ''.join(t.strip().strip('…').split())
def grounded(snippet,text):
    raw=normalize(text)
    return bool(snippet.strip()) and all(normalize(piece)in raw for piece in re.split(r'[⋯…]+',snippet))
async def run(o):
    home=Path(__file__).resolve().parent;src=o.source.resolve();out=o.out.resolve();hooks=read(o.hooks)
    assert out.is_relative_to(Path('work/seewo-audit').resolve())and not out.exists()
    assert hooks['version']==o.version
    out.mkdir();host=src/'work/chemview';dist=src/'dist'
    manifest=json.loads(gzip.decompress((home/'assembly'/(o.version+'.json.gz')).read_bytes()))
    assert sha(host)==manifest['binaries']['linux-amd64']==hooks['input']['work/chemview']
    assert sha(dist/'data/library.json')==manifest['files']['data/library.json']
    lib=read(dist/'data/library.json')
    pages={x['id']:x for x in lib['pages']};assets={x['id']:x for x in lib['assets']}
    items=[x for x in cases(home)if x['primary']]
    assert len(items)==34 and all(x['expected'] for x in items)
    reference={x['id']:x['actual']['candidates']for x in hooks['cases']}
    report=dict(started=utc(),host=sha(host),version=o.version,stamp=hooks['stamp'],hooks=sha(o.hooks),script=sha(Path(__file__)),cases=[],pages=[],triples=[],issues=[])
    with tempfile.TemporaryDirectory(dir=out.parent)as temp:
        root=Path(temp)
        for folder in ['data','pages','books','previews']:(root/folder).symlink_to(dist/folder,target_is_directory=True)
        paths={}
        for slot in ('个人资料','题库','教案'):
            f=root/slot;f.mkdir();paths[slot]=f
            (f/'边界验收.txt').write_text('仅供权限范围验证。')
        env=dict(os.environ,HOME=temp,XDG_CONFIG_HOME=temp,XDG_DATA_HOME=temp,GOMAXPROCS='1')
        cmd=StdioServerParameters(command=str(host),args=['--root',temp,'mcp'],cwd=root,env=env)
        async with stdio_client(cmd)as streams:
            async with ClientSession(*streams)as api:
                await api.initialize()
                async def invoke(tool,params):
                    with watch(paths)as audit:
                        res=await api.call_tool(tool,params)
                        events=audit()
                    assert not res.isError,(tool,str(res.content[0])[:170])
                    text=res.content[0].text
                    assert temp not in text and '/workspace/'not in text
                    if events:report['issues'].append([tool,'个人目录存在访问',events])
                    return json.loads(text),dict(tool=tool,arguments=params,sha256=sha_bytes(text.encode()),events=events),res.content[1:]
                for i,v in enumerate(items):
                    k=v['id'];q=v['question']
                    payload,trace,other=await invoke('search_chemistry',dict(query=q,limit=3,excludePersonal=True))
                    hits=payload.get('pages')or[]
                    evidence=[]
                    for hit in hits:
                        info=pages[hit['source']]
                        agree=info['title']==hit['title'] and info['location']==hit['location']
                        clause=hit['snippet']
                        evidence.append(dict(id=hit['source'],location=hit['location'],title=hit['title'],paper=info['paper'],pdf=info['pdf'],matches=agree,
                              snippet=clause,verbatimAfterWhitespace=grounded(clause,info['text'])))
                    got=[hit['source']for hit in hits]
                    if payload.get('personal') or any(not p['matches']for p in evidence):report['issues'].append([k,'个人范围或教材页记录不符'])
                    if reference[k]and got!=reference[k]:report['issues'].append([k,'同样问题在提示与检索中的前三页不同',reference[k],got])
                    primary=next((j for j,p in enumerate(got,1)if p in v['primary']),None)
                    row=dict(id=k,command=trace,hits=evidence,hook=reference[k],primary=v['primary'],rank=primary)
                    report['cases'].append(row)
                    if k in CODES:
                        target=VIS[k];a=assets[target]
                        found,t1,_=await invoke('find_visuals',dict(query=q,limit=5))
                        plan,t2,_=await invoke('prepare_lesson',dict(segments=[q],excludePersonal=True))
                        one=plan['segments'][0]
                        pub=[p['source']for p in one.get('pages')or[]]
                        media=[p['id']for p in one.get('visuals')or[]]
                        direct=[p['id']for p in found or[]]
                        comparison=dict(id=k,title=a['name'],desired=CODES[k],visual=target,visualSource=a['source'],find=t1,plan=t2,
                            found=direct,plannedPages=pub,plannedMedia=media,personal=len(one.get('personal')or[]),search=got)
                        comparison['firstChoices']=all(r and r[0]==t for r,t in [(direct,target),(media,target),(got,CODES[k]),(pub,CODES[k])])
                        report['triples'].append(comparison)
                        print(k,'search',got,'plan',pub[:1],'media',media[:1],'direct',direct[:1],flush=True)
                    if i%10==9:print(i+1,'questions',flush=True)
                for k in ['B5-P85','B5-P84','B1-P74','B4-P123']:
                    page=pages[k]
                    obj,trace,unused=await invoke('read_chemistry_page',dict(source=k,image=True))
                    core=['id','book','pdf','paper','title','location','text']
                    matches=all(page[f]==obj[f]for f in core)
                    assert len(unused)==1 and unused[0].type=='image'
                    blob=base64.b64decode(unused[0].data,validate=True)
                    mime=unused[0].mimeType;ext={'image/jpeg':'.jpg','image/png':'.png','image/webp':'.webp'}[mime]
                    from PIL import Image
                    import io
                    with Image.open(io.BytesIO(blob))as im:
                        size=list(im.size);im.verify()
                    if o.version=='after':(out/(k+ext)).write_bytes(blob)
                    srcfile='pages/%s/%s.js'%(page['book'],page['pdf'])
                    record=dict(id=k,reference=srcfile,sourceSha256=manifest['files'][srcfile],trace=trace,
                       title=page['title'],location=page['location'],matches=matches,imageBytes=len(blob),imageSha256=sha_bytes(blob),
                       mime=mime,size=size,image=k+ext if o.version=='after'else None)
                    if not matches or min(size)<400:report['issues'].append([k,'原页文本或图像核对失败'])
                    report['pages'].append(record)
    report.update(finished=utc(),stats=collections.Counter(x['rank']or 'missing'for x in report['cases']))
    dumps(out/'lookup.json',report);print('issues',report['issues'],'ranks',report['stats'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('source','out','hooks'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--version',choices=['before','after'],required=True)
    asyncio.run(run(p.parse_args()))
