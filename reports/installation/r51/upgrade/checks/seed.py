"""Seed the disposable profile through the real local application and isolated MCP."""
from mcp_local import *
from urllib.request import build_opener,ProxyHandler,Request
from urllib.error import HTTPError
import argparse,signal

PLAN='高一 备课 专用.md'
TEXT='# 高一探究课\n用氯化钠溶液与硝酸银溶液的反应，比较混合前后的离子种类。\n校内标记 CV-UPGRADE-51\n'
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
    dict(base='demos/cell',style={},content=dict(title='乙班的双液铜锌原电池',group='测试班',lessons=['312'],
        summary='双液原电池工作时，锌片上发生氧化反应，盐桥中的阴离子进入锌盐溶液。',scope='限于课本图示的铜锌原电池。'),
        reason='升级前的原电池底稿样例',verified='已逐项核对盐桥中离子迁移方向和锌片反应。',
        evidence=[dict(ref='B3-P14',locator='双液电池工作原理',finding='工作时锌失去电子，盐桥中的阴离子进入硫酸锌溶液。')]),
    dict(base='demos/cell/electrolysis',style={},content=dict(title='丙班的电解熔融氯化钠',group='测试班',lessons=['313'],
        summary='电解熔融氯化钠时，阴极生成钠，阳极生成氯气。',scope='仅适用于所示熔融体系，不能套用于氯化钠水溶液。'),
        reason='升级前的电解池底稿样例',verified='已逐项核对熔融体系中两种离子的氧化还原反应和两极产物。',
        evidence=[dict(ref='B3-P24',locator='熔融氯化钠的电解反应',finding='钠离子得电子形成钠，氯离子失电子最终生成氯气。')]),
    dict(base='demos/balance',style={},content=dict(title='丁班的工业合成氨',group='测试班',lessons=['324'],
        summary='工业合成氨需综合考虑反应限度和反应速率。',scope='用于比较所示氮气与氢气制氨反应的条件。'),
        reason='升级前的合成氨底稿样例',verified='已核对工业制氨的原料及教材建议考虑的两类因素。',
        evidence=[dict(ref='B3-P84',locator='联想质疑下方的正文',finding='考虑反应限度与反应速率两方面选择反应条件。')]),
    dict(base='table',style={},content=dict(title='戊班的元素周期表',group='测试班',lessons=['412'],
        summary='按能量从低到高排列的能级组与元素周期表中的周期对应。',scope='限于教材解释核外电子排布时采用的近似能级图。'),
        reason='升级前的元素周期表底稿样例',verified='已核对能级组与元素周期表中周期的关系，保留近似模型的适用条件。',
        evidence=[dict(ref='B4-P16',locator='核外电子排布与周期的划分',finding='能量相近的原子轨道构成能级组，对应元素周期表中的周期。')]),
    dict(base='demos/ph',style={},content=dict(title='己班的强酸强碱滴定',group='测试班',lessons=['334'],
        summary='氢氧化钠标准溶液滴定盐酸时，可用酚酞指示溶液颜色的改变。',scope='限于教材所示的氢氧化钠溶液滴定盐酸。'),
        reason='底稿未改的独立对照',verified='已复查指示剂、滴定方向及观察终点标志的方法。',
        evidence=[dict(ref='B3-P135',locator='滴定过程中溶液颜色的变化',finding='用氢氧化钠溶液滴定加入酚酞的盐酸，观察溶液颜色变化。')]),
    dict(base=WATER,style={},content=dict(title='辛班的水分子键角',group='分子模型',lessons=['422'],
        summary='水分子呈角形，量取键角时应以中心氧原子为顶点。',scope='限于所示单个水分子的空间构型。'),
        reason='隔离验收的演示模型改稿',verified='核查水分子模型的原子种类与坐标，对照分子极性实验的出处。',
        evidence=[dict(ref='B4-P57',locator='分子极性实验',finding='教材以水和四氯化碳的实验说明分子极性的差异。'),
                  dict(ref='B4-P44',locator='键角与测定方法',finding='教材介绍了键角及其测定。')]),
    dict(base="B3-P14",style={},content=dict(title='庚班的教材原页记录',group='隔离页码对照',lessons=['312'],
     summary='图中两种装置的检流计指针都发生偏转。',scope='限于第十四页实验所示的两种装置。'),
     reason='单独检验直接绑定教材页的个人稿',verified='核实原书所述现象和适用装置，区分演示与独立教材原页。',
     evidence=[dict(ref="B3-P14",locator='实验讨论下方段落',finding='两套装置的检流计指针均发生了偏转。')]),
]

@contextmanager
def synthetic_review(profile,app):
    # Exercise the existing local review interface solely on these fictitious records.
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
        assert 'CV-UPGRADE-51' in body['text']
        for i,spec in enumerate(NOTES):
            if i>=len(data):
                for item in spec['evidence']:
                    client.call('read_chemistry_page',source=item['ref'],image=True)
                if spec.get('base') and spec['base']!='B3-P14':
                    client.call('read_visual',id=spec['base'],image=True,geometry=True)
                draft=client.call('save_personal_material',**spec)
                assert draft['status']=='草稿'
                data.append(dict(id=draft['id'],base=spec.get('base'),approved=False))
                save(box/'drafts.json',data)
            item=data[i]
            doc=review('read',id=item['id'])
            assert doc['revision']['input']['content']['title']==spec['content']['title']
            if not item['approved']:
                for ref in dict.fromkeys([v['ref'] for v in spec['evidence']]+([spec['base']] if spec.get('base') else [])):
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
    # Keep a classroom export in the previous player's format through the real upgrade.
    with interface(profile,'Work',app.name) as client:
        assert Path(client.call('library_overview')['application'])==app
        who=next(r['id'] for r in data if r['base']==WATER)
        c=client.call('export_materials',title='旧版水分子的课堂附件',visuals=[WATER],personal=[who],
                      visualFormats=['glb','html','json','png'])
        d=Path(c['folder'])
        assert d.resolve().parent==profile.area/'备课素材'
        rows={r['id']:r['files'] for r in read(d/'materials.json')['materials']}
        assert set(rows)=={WATER,who}
        assert {'glb','html','json','png'}<=set(rows[WATER])
        assert {'html','json','png','svg'}<=set(rows[who])
        save(box/'old-attachment.json',dict(folder=d.name,raw=rows[WATER],personal=rows[who],files=tree(d)))
    paths={'教案':tree(profile.area/'教案'),'个人资料':tree(profile.area/'个人资料'),'备课素材':tree(profile.area/'备课素材')}
    assert len(data)==9 and data[-1]['base']=='B3-P14'
    save(box/'paper.json',data[-1])
    save(box/'seed.json',dict(bankEmpty=True,bankGuide=sha(box/'bank-guide.md'),personal=data,documents=paths,oldConfig=tree(profile.cfg)))
    print('TEACHER PROFILE READY',sum(map(len,paths.values())),profile.cap(),flush=True)
if __name__=='__main__':
    signal.alarm(480)
    main()
