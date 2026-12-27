"""Seed the disposable profile through the real local application and isolated MCP."""
from mcp_local import *
from urllib.request import build_opener,ProxyHandler,Request
from urllib.error import HTTPError
import argparse,signal

PLAN='高一 备课 专用.md'
TEXT='# 高一探究课\n用氯化钠溶液与硝酸银溶液的反应，比较混合前后的离子种类。\n校内标记 CV-UPGRADE-45\n'
NOTES=[
    dict(style={},content=dict(title='甲班的原电池观察记录',group='测试班',lessons=['312'],
        summary='盐桥中的阴离子向锌所在的半电池迁移。',scope='限于教材所列双液铜锌原电池。'),
        reason='隔离验收专用记录',verified='已对照原书第十四页核查两种离子的移动方向。',
        evidence=[dict(ref='B3-P14',locator='双液电池盐桥段落',finding='盐桥中的阴离子进入硫酸锌溶液。')]),
    dict(base='demos/ions',style={},content=dict(title='甲班的氯化银沉淀记录',group='测试班',lessons=['122'],
        summary='氯化钠溶液与硝酸银溶液混合，银离子与氯离子结合生成白色沉淀。',scope='限于两种离子浓度足以产生明显沉淀时。'),
        reason='隔离验收专用记录',verified='已核对教材讨论的试剂与氯离子检验中出现的白色沉淀。',
        evidence=[dict(ref='B1-P61',locator='离子反应的应用',finding='硝酸银溶液与含氯离子的溶液反应生成氯化银沉淀。'),
                  dict(ref='B1-P58',locator='交流研讨第四组',finding='教材要求分析氯化钠溶液与硝酸银溶液混合后的变化。')]),
]

@contextmanager
def synthetic_review(profile,app):
    # Exercise the existing local review interface solely on these two fictitious records.
    # This has no connection to any real account or teacher workspace.
    assert app.resolve().is_relative_to(profile.home)
    proc=subprocess.Popen([app/'chemview','serve','--no-open','--personal'],cwd=profile.home,env=profile.env,
                          stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        assert '化学视界' in proc.stdout.readline()
        url=proc.stdout.readline().strip().split('/#')[0]
        assert url.startswith('http://127.0.0.1:')
        local=build_opener(ProxyHandler({})).open
        with local(url+'/api/status',timeout=25) as resp:key=json.load(resp)['nonce']
        def action(name,**values):
            assert name in {'read','choose','evidence','preflight'}
            req=Request(url+'/api/personal/'+name,json.dumps(values,ensure_ascii=False).encode(),
                        {'Origin':url,'X-Chemview-Session':key,'Content-Type':'application/json'})
            try:
                with local(req,timeout=60) as resp:return json.load(resp)
            except HTTPError as err:
                raise RuntimeError(name+' '+err.read().decode()[:250]) from err
        yield action
    finally:
        proc.terminate()
        try:proc.wait(timeout=10)
        except subprocess.TimeoutExpired: proc.kill();proc.wait()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--session',type=Path,required=True)
    profile=Profile(parser.parse_args().session)
    box=profile.folder
    old=read(box/'old.json')
    app=Path(old['app'])
    assert sha(app/'distribution.json')==OLD
    assert read(profile.area/'current.json')['build']==app.name
    assert not (box/'seed.json').exists()
    path=profile.area/'教案'/PLAN
    put(path,TEXT)
    put(profile.area/'备课素材'/'自定格式.txt','保留学校的排版与配色。')
    bank=profile.area/'题库'
    # Move only the default guide in the disposable profile to test a physically empty bank.
    if (bank/'说明.md').exists():
        assert sha(bank/'说明.md')==sha(app/'guides/题库.md')
        (bank/'说明.md').rename(box/'bank-guide.md')
    assert bank.is_dir() and not any(bank.iterdir())
    data=read(box/'drafts.json') if (box/'drafts.json').exists() else []
    with interface(profile) as client,synthetic_review(profile,app) as review:
        body=client.call('read_plan',name=PLAN)
        assert 'CV-UPGRADE-45' in body['text']
        for i,spec in enumerate(NOTES):
            if i>=len(data):
                for item in spec['evidence']:
                    client.call('read_chemistry_page',source=item['ref'],image=True)
                if spec.get('base'):
                    client.call('read_visual',id=spec['base'],image=True,geometry=True)
                draft=client.call('save_personal_material',**spec)
                assert draft['status']=='草稿'
                data.append(dict(id=draft['id'],base=spec.get('base'),approved=False))
                save(box/'drafts.json',data)
            item=data[i]
            doc=review('read',id=item['id'])
            assert doc['revision']['input']['content']['title']==spec['content']['title']
            if not item['approved']:
                for ref in [v['ref'] for v in spec['evidence']]+([spec['base']] if spec.get('base') else []):
                    assert review('evidence',ref=ref)['preview']
                assert review('read',id=item['id'],image=True)['preview']
                assert review('choose',id=item['id'],digest=doc['digest'],use=True,note='隔离合成资料的升级验收。')['use']
                item['approved']=True
                save(box/'drafts.json',data)
            reply=client.call('read_personal_material',id=item['id'],image=True)
            item['previewSha256']=hashlib.sha256(client.last_image).hexdigest()
            print('verified synthetic record',i+1,item['base'],item['approved'],flush=True)
        active=client.call('search_personal_materials')
        assert {v['id'] for v in active['items']}=={item['id'] for item in data}
    paths={'教案':tree(profile.area/'教案'),'个人资料':tree(profile.area/'个人资料'),'备课素材':tree(profile.area/'备课素材')}
    save(box/'seed.json',dict(bankEmpty=True,bankGuide=sha(box/'bank-guide.md'),personal=data,documents=paths,oldConfig=tree(profile.cfg)))
    print('TEACHER PROFILE READY',sum(map(len,paths.values())),profile.cap(),flush=True)
if __name__=='__main__':
    signal.alarm(300)
    main()
