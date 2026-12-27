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
    plan=c.call('read_plan',name=PLAN)
    assert 'CV-UPGRADE-49' in plan['text']
    print('Checked route',kind,build,app.name,'water',round(theta,3),flush=True)
    return dict(kind=kind,build=build,application=app.name,tools=len(c.tools),books=len(overview['books']),
        planFound=True,searchCandidates=pages,figure=dict(code=fig['code'],caption=fig['caption'],image=fig_image),
        water=dict(source=xyz['source'],coordinates=coords,angle=round(theta,4),image=pic))

def test(p,out):
    old,app,data=setup(p)
    expect={row['id']:row for row in data['personal']}
    assert len(expect)==8
    routes=[]
    for kind,build in [('Code',app.name),('Work',app.name),('Work',old.name)]:
        with interface(p,kind,build) as c:
            entry=check_route(p,app,c,kind,build)
            active=c.call('search_personal_materials')['items']
            allitems=c.call('search_personal_materials',allVersions=True)['items']
            assert {x['id'] for x in active}=={x['id'] for x in allitems}==set(expect)
            entry['active']=len(active)
            if kind=='Code':
                records=[]
                for who,note in expect.items():
                    rec=c.call('read_personal_material',id=who,image=True)
                    assert rec['summary']['status']=='已选用'
                    assert rec['revision']['input'].get('base')==note['base']
                    assert hashlib.sha256(c.last_image).hexdigest()==note['previewSha256']
                    records.append(dict(base=note['base'],status='已选用',previewSha256=note['previewSha256'],inDefault=True))
                entry['records']=records
            routes.append(entry)
    for field in ['searchCandidates','figure','water']:
        assert routes[0][field]==routes[1][field]==routes[2][field]
    assert retained(p,data)
    save(out,dict(previous=OLD,current=NEW,routes=routes,physicalClients=False))
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--session',type=Path,required=True)
    cli.add_argument('--out',type=Path,required=True)
    a=cli.parse_args()
    test(Profile(a.session),a.out)
