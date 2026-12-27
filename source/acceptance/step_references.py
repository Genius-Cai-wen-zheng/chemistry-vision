"""Verify selected page references through the real MCP stdio boundary and emitted materials."""
import asyncio,os,json,sqlite3,tempfile,shutil,hashlib,re
from pathlib import Path
from collections import Counter
from PIL import Image,ImageChops
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from checks import require
from evidence import DIST,BASE,AUDIT,Evidence,read,sha,cmdline,dump

FIELDS=('source','question','name','caption','explanation','parameters','stats')
def compact(d):return {k:d[k] for k in FIELDS if d.get(k)}
def fingerprint(t):
    return hashlib.sha256(json.dumps(t,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def step_id(k,n):return k+'@'+str(n)
async def probe(e,temp,binary,o):
    base=DIST/'data'
    library=read(base/'library.json');books=library['books'];pages={p['id']:p for p in library['pages']}
    assets={a['id']:a for a in library['assets']if a['kind']=='extra'}
    def page_ref(key):
        p=pages[key];b=books[p['book']-1]
        require(p['pdf']==b['offset']+p['paper']and key=='B%d-P%d'%(p['book'],p['paper']),'书页或纸书偏移有误')
        return '山东科学技术出版社《'+b['title']+'》第 '+str(p['paper'])+' 页'
    with sqlite3.connect((base/'chemistry.sqlite').as_uri()+'?mode=ro',uri=True)as db:
        rows={(k,n):[name,src,question,caption,exp,json.loads(params),json.loads(stats),webp,svg]
            for k,n,name,src,question,caption,exp,params,stats,webp,svg in db.execute(
            "select visual,seq,name,source,question,caption,explanation,parameters,observations,preview,svg from states where visual like 'explore/%'")}
    # Root contains no teacher files. Only read-only resource inputs are reused.
    for folder in ('data','books','pages','previews'):(temp/folder).symlink_to(DIST/folder,target_is_directory=True)
    for x in ('app.js','app.css','index.html'):shutil.copyfile(DIST/x,temp/x)
    for x in ('个人资料','题库','教案'):(temp/x).mkdir()
    cmd=StdioServerParameters(command=str(binary),args=['--root',str(temp),'mcp'],env=dict(os.environ,GOMAXPROCS='2'))
    source={};checks=Counter();wanted={}
    async with stdio_client(cmd) as pipes:
        async with ClientSession(*pipes)as api:
            init=await api.initialize();e.data['server']=dict(name=init.serverInfo.name,version=init.serverInfo.version)
            async def call(name,params):
                result=await api.call_tool(name,params)
                if result.isError:raise ValueError(name+' '+result.content[0].text[:300])
                return json.loads(result.content[0].text)
            for idx,(k,a)in enumerate(assets.items()):
                path=base/'media'/(a['key']+'.steps.json')
                note=dict(file=path.name,primary=a['source'],sourceSha256=sha(path),steps=[])
                try:
                    series=read(path);off=[]
                    require(len(series)==a['stepCount']>0,'步骤计数错误')
                    for n,row in enumerate(series,1):
                        src=row['source'];sid=step_id(k,n)
                        require(src in [a['source'],*a['additional']]and src in pages,'步骤没有可靠的关联教材页')
                        if src!=a['source']:off.append(n);checks['otherPage']+=1
                        require(all(str(s).strip() for s in (row['name'],row['caption'],row['explanation'])),'步骤名称、题注或讲解缺失')
                        reference=page_ref(src);p=pages[src];response=await call('read_visual',dict(id=k,step=n))
                        r=response['state'];step=compact(row);source[sid]=step
                        detail=dict(step=n,id=sid,name=row['name'],source=src,pdf=p['pdf'],reference=response.get('stateReference'),
                             question=row.get('question'),stateSha256=fingerprint(r),questionSha256=fingerprint(row.get('question','')))
                        note['steps'].append(detail)
                        require(step==r,'read_visual 返回的序号、标题、讲解、提问、出处或参数不符')
                        require(response['stateReference']==reference and response['stateLocation']==p['location'],'引用文字仍指向主引页或其他页')
                        stem='data/media/'+a['key']+f'.s{n:02}'
                        require(rows[k,n]==[row['name'],src,row.get('question')or None,row['caption'],row['explanation'],
                               row['parameters'],row['stats'],stem+'.webp',stem+'.svg'],'SQL 的步骤出处、图片位置或正文不同')
                        checks['states']+=1
                    if off or '讲评'in a['name']:
                        # Include an unaltered primary-reference example next to the changed pages.
                        home=[n for n in range(1,len(series)+1)if n not in off]
                        wanted[k]=list(reversed(off))+(home if '讲评'in a['name']else home[:1])
                    ok=True
                except Exception as err:ok=False;note['error']=str(err)[:350]
                e.record(k,'逐步检查课程 JSON、SQLite、read_visual 的名称、题注、问题和出处及双页码。',note,ok,'P0',
                   '按列出的 1 起步骤号调用 read_visual，查 state.source、stateReference、stateLocation 和对应的纸书页。')
                if idx%80==0:print('read',idx,len(assets),dict(checks),flush=True)
            keys=list(wanted);chunks=[]
            while keys:
                group=[]
                while keys and len(group)<12 and sum(len(wanted[k])for k in group+[keys[0]])<=80:
                    group.append(keys.pop(0))
                require(group,'单一图解的步骤过多，需分开导出')
                chunks.append(group)
            for batch,group in enumerate(chunks,1):
                params=dict(title='独立核查步骤出处'+str(batch),visuals=group,visualFormats=['svg'],
                    stepSelection=[dict(id=k,numbers=wanted[k])for k in group])
                exported=await call('export_materials',params)
                work=temp/'备课素材'/Path(exported['folder'].replace(chr(92),'/')).name
                manifest=read(work/'materials.json')
                require([m['id']for m in manifest['materials']]==group,'选步顺序与导出清单不同')
                manifestDigest=sha(work/'materials.json')
                for item in manifest['materials']:
                    k=item['id'];a=assets[k];detail=dict(primary=a['source'],selection=wanted[k],steps=[],batch=batch,manifestDigest=manifestDigest)
                    try:
                        require(item['source']==a['source']and item['citation']==page_ref(a['source']),'主引页被错误复写')
                        require([x['id']for x in item['steps']]==[step_id(k,n)for n in wanted[k]],'导出的步骤顺序错误')
                        for n,v in zip(wanted[k],item['steps']):
                            sid=step_id(k,n);expected=source[sid];ref=expected['source'];p=pages[ref]
                            checks['exported']+=1
                            note=dict(id=sid,primary=a['source'],source=v['source'],citation=v['citation'],location=v['location'],file=v['files'])
                            detail['steps'].append(note)
                            require(expected==manifest['context'][sid],'导出讲解、提问、条件或出处不符')
                            require(v['name']==expected['name']and v['citation']==page_ref(ref)and v['location']==p['location']and v['source']==ref,'导出引用未随步骤切换')
                            folder=base/'media';stem=a['key']+f'.s{n:02}'
                            vec=work/v['files']['svg'];png=work/v['files']['png']
                            note.update(svgSha256=sha(vec),pngSha256=sha(png),rawImageSha256=sha(folder/(stem+'.webp')))
                            require(note['svgSha256']==sha(folder/(stem+'.svg')),'导出的分步 SVG 序号不一致')
                            with Image.open(png)as pic,Image.open(folder/(stem+'.webp'))as orig:
                                require(pic.size==orig.size==(v['width'],v['height']),'输出图像分辨率与记录不同')
                                diff=ImageChops.difference(pic.convert('RGB'),orig.convert('RGB'))
                                extrema=diff.getextrema();note['maxDecoderDelta']=max(t[1]for t in extrema)
                                # WebP decoders can differ at textured edges. Limit colour variation.
                                hist=diff.histogram();note['meanDecoderDelta']=round(sum((i%256)*cnt for i,cnt in enumerate(hist))/(3*pic.width*pic.height),4)
                                require(note['meanDecoderDelta']<2.5,'导出 PNG 内容不符')
                            if ref!=a['source']:checks['exportedOtherPage']+=1
                            else:checks['exportedPrimary']+=1
                        ok=True
                    except Exception as err:ok=False;detail['error']=str(err)[:350]
                    e.record('export/'+k,'选步 PNG、SVG、导出清单与讲解上下文都引用本步原页。相邻主引页仍用原始出处。',detail,ok,'P0',
                       'export_materials 指定 visuals 和 stepSelection，按 selection 顺序导出，核对 materials.json、PNG 和 SVG。')
                print('export',batch,len(chunks),dict(checks),flush=True)
                shutil.rmtree(work)
    e.data['inventory']=dict(assets=len(assets),pagesChecked=len(rows),selectedAssets=len(wanted),**checks)
    e.record('steps/coverage','全体图解步骤已读取。每个跨页引用均以真实导出文件验过。',e.data['inventory'],
        checks['states']==len(rows)>0 and checks['otherPage']==checks['exportedOtherPage']>0)

def run(o):
    from evidence import HOST
    out=o.out.resolve();binary=HOST
    e=Evidence('step-references',out,[DIST/'data/library.json',DIST/'data/chemistry.sqlite',binary])
    e.data['scope']='对所有探究步骤实调本地 MCP 工具。通过每组反向选取跨页项并追加一个同页项，检验输出的 PNG、SVG、纸书页与 PDF 页。临时输出不保留教材文件。'
    with tempfile.TemporaryDirectory(dir=out)as folder:asyncio.run(probe(e,Path(folder),binary,o))
    e.save()
if __name__=='__main__':run(cmdline().parse_args())
