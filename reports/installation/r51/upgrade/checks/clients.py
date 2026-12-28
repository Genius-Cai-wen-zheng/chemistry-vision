"""Check three local registration paths and repeat the documented textbook, figure and water probes."""
from state import *
import math

def check_route(p,app,c,kind,build):
    overview=c.call('library_overview')
    assert Path(overview['application'])==app and Path(overview['workspace'])==p.area
    assert len(overview['books'])==5 and len(c.tools)==17
    result=c.call('search_chemistry',query='分子极性',book=4)
    pages=[v['source'] for v in result['pages']]
    assert all(k.startswith('B4-P') for k in pages) and 'B4-P57' in pages
    figure=c.call('read_chemistry_page',figure='B4-P57#1',image=True)
    fig=figure['figure']
    assert fig['code']=='B4-P57#1' and fig['source']=='B4-P57' and fig['caption']=='分子极性实验'
    image=c.last_image
    fig_image=dict(sha256=hashlib.sha256(image).hexdigest(),size=c.image_size)
    if kind=='Code':(p.folder/'figure.jpg').write_bytes(image)
    water=c.call('read_visual',id='lab/mol/H2O',image=True,geometry=True)
    xyz=water['geometry']['lab/mol/H2O']
    assert xyz['source']=='NIST CCCBDB' and water['visual']['source']=='B4-P57'
    coords=xyz['positions']
    assert [q[0] for q in coords]==['O','H','H']
    u,v=([b-a for a,b in zip(coords[0][1:],x[1:])] for x in coords[1:])
    theta=math.degrees(math.acos(sum(a*b for a,b in zip(u,v))/(math.hypot(*u)*math.hypot(*v))))
    assert abs(theta-104.5)<0.2
    pic=dict(sha256=hashlib.sha256(c.last_image).hexdigest(),size=c.image_size)
    if kind=='Code':(p.folder/'water.jpg').write_bytes(c.last_image)
    hits=[r['id'] for r in c.call('find_visuals',query='氨分子和水分子的键角')]
    assert PAIR in hits,hits
    pair=c.call('read_visual',id=PAIR,geometry=True,image=True)
    assert pair['geometry'][WATER]==xyz and 'lab/mol/NH3' in pair['geometry']
    paired=dict(key=PAIR,position=hits.index(PAIR)+1,candidates=hits,previewSha256=hashlib.sha256(c.last_image).hexdigest(),
                parts=sorted(pair['geometry']),waterGeometryMatchesSingle=True)
    if kind=='Code':(p.folder/'pair.jpg').write_bytes(c.last_image)
    plan=c.call('read_plan',name=PLAN)
    assert 'CV-UPGRADE-51' in plan['text']
    print('Checked route',kind,build,app.name,'water',round(theta,3),flush=True)
    return dict(kind=kind,build=build,application=app.name,tools=len(c.tools),books=len(overview['books']),
        toolNames=c.tools,planFound=True,pair=paired,searchCandidates=pages,figure=dict(code=fig['code'],caption=fig['caption'],image=fig_image),
        water=dict(source=xyz['source'],coordinates=coords,angle=round(theta,4),image=pic))


def test(p,out):
    old,app,data=setup(p)
    notes=by_base(data)
    expected={n['id'] for n in notes.values()}
    active={notes[k]['id'] for k in (None,'B3-P14')}
    hosts=[]
    beforeAfter=[]
    for root in (old,app):
        session=Session(p,dict(command=str(root/'chemview'),args=['mcp']),p.home)
        try:
            assert Path(session.call('library_overview')['application'])==root
            listed={r['id'] for r in session.call('search_personal_materials',allVersions=True)['items']}
            current={r['id'] for r in session.call('search_personal_materials')['items']}
            assert listed==expected and current==(expected if root==old else active)
            group=[]
            for key,n in notes.items():
                rec=session.call('read_personal_material',id=n['id'],image=True)
                digest=hashlib.sha256(session.last_image).hexdigest()
                assert digest==n['previewSha256']
                target='已选用' if root==old or key not in LABELS else '底稿有更新'
                assert rec['summary']['status']==target
                assert rec['revision']['input'].get('base')==key
                group.append(dict(base=key,status=target,active=n['id'] in current,previewSha256=digest,
                    baseHash=rec['revision']['baseHash'],documentSha256=rec['digest']))
            beforeAfter.append(dict(build=root.name,records=group,active=len(current),all=len(listed)))
        finally:session.close()
    for a,b in zip(*(x['records'] for x in beforeAfter),strict=True):
        assert all(a[k]==b[k] for k in ('base','previewSha256','baseHash','documentSha256'))
    for kind,build in routes(old,app):
        with interface(p,kind,build) as c:
            entry=check_route(p,app,c,kind,build)
            listed={r['id'] for r in c.call('search_personal_materials',allVersions=True)['items']}
            chosen={r['id'] for r in c.call('search_personal_materials')['items']}
            assert listed==expected and chosen==active
            entry.update(active=len(chosen),all=len(listed))
            hosts.append(entry)
    for field in ['searchCandidates','figure','water','pair','toolNames']:
        assert hosts[0][field]==hosts[1][field]==hosts[2][field]
    print('Same records seen through each binary and all upgraded routes',flush=True)
    rejected=[]
    store=p.area/'备课素材'
    dirs=sorted(f.name for f in store.iterdir())
    original=tree(store)
    with interface(p) as c,synthetic_review(p,app) as review:
        for base in LABELS:
            who=notes[base]['id']
            msg=c.rejected('export_materials','尚未选用',title='应当拒绝过期稿',personal=[who])
            assert who in msg and sorted(f.name for f in store.iterdir())==dirs and tree(store)==original
            prior=review('read',id=who,image=True)
            form=prior['revision']['input']
            for ref in [item['ref'] for item in form['evidence']]+[base]:
                assert review('evidence',ref=ref)['preview']
            try:review('choose',id=who,digest=prior['digest'],use=True,note='合成资料的旧版选用测试。')
            except RuntimeError as err:
                assert '底稿已变动' in str(err) and '另存' in str(err),str(err)
                choose=str(err).replace(who,'<旧稿>')
            else:raise AssertionError('Outdated draft accepted')
            try:review('preflight',parent=who,styleOnly=True,style=form['style'],evidence=form['evidence'],
                       reason='外观版复查',verified='仅测试调整外观的阻止机制。')
            except RuntimeError as err:
                assert '完整复核后另存' in str(err),str(err)
                style=str(err).replace(who,'<旧稿>')
            else:raise AssertionError('Outdated style-only draft accepted')
            rejected.append(dict(base=base,export=msg.replace(who,'<旧稿>'),noExportCreated=True,
                                 choose=choose,styleOnly=style))
            print('Blocked stale export, direct selection and style-only change',base,flush=True)
    assert retained(p,data,initial=True)
    save(out,dict(previous=OLD,current=NEW,routes=hosts,recordsByBinary=beforeAfter,rejections=rejected,
                  physicalClients=False))
if __name__=='__main__':
    signal.alarm(480)
    test(*evidence_args())
