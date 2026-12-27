"""Make an offline index of verified PPTX read-backs and matching full-resolution captures.

Run after native_roundtrip.py --all, native_pixels.py and model_pack.py. This
only packages evidence. It never generates or modifies a rendering or a deck.
"""
import argparse,csv,hashlib,json,struct,re
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

def sha(data):
    return hashlib.sha256(data).hexdigest()
def load(p):
    return json.loads(p.read_bytes())
def copy_exact(f,to,expected=None):
    assert not f.is_symlink()
    raw=f.read_bytes()
    if expected:assert sha(raw)==expected,(str(f),expected)
    if to.exists():
        assert not to.is_symlink() and to.read_bytes()==raw,'Choose a fresh evidence directory'
    else:
        to.parent.mkdir(exist_ok=True,parents=True)
        to.write_bytes(raw)
    return raw
def check_image(f,to,info):
    raw=copy_exact(f,to,info['sha256'])
    assert raw[:8]==bytes.fromhex('89504e470d0a1a0a')
    assert struct.unpack('>II',raw[16:24])==(info['w'],info['h'])
def plain(value):
    return "'"+value if isinstance(value,str) and value.startswith(('+','-','=','@')) else value

def build(source,target,pilot=False):
    src=source/'chromium'
    dst=target/'chromium'
    catalog=load(Path('work/model-pack/catalog.json'))
    objects={k:a for k,a in catalog['assets'].items() if a.get('file')}
    proofs=load(source/'decks.json')
    data=load(src/'result.json')
    rays_file=src/('pilot.json'if pilot else 'rays.json')
    rays=load(rays_file)
    stamp=data['stamp']
    assert stamp==rays['stamp']==proofs['stamp']
    assert stamp['shelf']==catalog['sha256']
    assert not rays['exceptions'] and not data['errors']
    assert len(objects)==438
    assert data['browser']==rays['browser']
    assert len(data['decks'])==len(proofs['files']) or pilot
    if not pilot:
        assert len(data['decks'])==19 and len(rays['measurements'])==438
    assert 0<len(data['entries'])==len(rays['measurements'])
    copy_exact(Path('output/ChemistryVision-3D.html'),target.parent/'ChemistryVision-3D.html',catalog['sha256'])
    copy_exact(source/'decks.json',target/'decks.json')
    copy_exact(src/'result.json',dst/'result.json')
    copy_exact(rays_file,dst/'rays.json')
    raw={}
    by_name={a['name']:a for a in proofs['files']}
    for item in data['decks']:
        name=item['file']
        assert re.fullmatch(r'objects-\d{3}\.pptx',name)
        record=by_name[name]
        deck=source/'decks'/name
        assert item['sha256']==record['sha256']==sha(deck.read_bytes())
        report=item['report']
        assert report['slides']==9 and report['identical']==report['found']==len(record['rows'])
        with ZipFile(deck)as zp:
            hashes=sorted(sha(zp.read(k))for k in zp.namelist()if k.lower().endswith('.glb'))
            assert hashes==sorted(r['sha256']for r in record['rows'])
        for picked,exported in zip(report['rows'],record['rows'],strict=True):
            key=picked['id']
            assert picked['state']=='same' and not picked['hidden']
            assert all(picked[k]==exported[k]for k in ['id','slide','sha256'])
            assert objects[key]['sha256']==picked['sha256'] and key not in raw
            raw[key]=dict(**exported,deck=name)
    rows=[]
    totals={k:0 for k in rays['totals']}
    for n,(entry,r) in enumerate(zip(data['entries'],rays['measurements'],strict=True)):
        key=entry['id']
        row=raw.pop(key)
        assert n==entry['n'] and all(entry[k]==r[k]==v for k,v in row.items())
        assert entry['grid']['pose']==[0,0,0,1]
        assert entry['solid']['pose']==[0,0.19509,0,0.980785]
        assert entry['grid']['sha256']!=entry['solid']['sha256']
        asset=objects[key]
        record={**row,**{k:asset[k]for k in ['name','source','origin','category','tip','additional']}}
        for tag in ['grid','solid']:
            stats=r[tag]
            info=entry[tag]
            assert info['mode']==tag and info['triangles']==entry['counts'][2] and info['scale']==1
            filename=info['file']
            assert filename==f'object-{n:03d}-{tag}.png'
            assert stats['hits'] and not stats['offColor'] and not stats['interiorOff']
            check_image(src/filename,dst/filename,info)
            record[tag]='chromium/'+filename
            for k in totals:totals[k]+=stats[k]
        for k in totals:
            record[k]=r['grid'][k]+r['solid'][k]
        rows.append(record)
    assert not raw and totals==rays['totals']
    with (target/'views.csv').open('w',encoding='utf-8-sig',newline='')as f:
        writer=csv.writer(f)
        writer.writerow(['ID','名称','教材','几何来源','测试课件','幻灯片','球体','杆段','三角面','抽样视线','击中物体','原始轮廓差异','内部差异','材质检查数','材质不符','原始网格画面','旋转 22.5° 实体画面','GLB SHA-256'])
        for row in rows:
            line=[row[k]for k in ('id','name','source','origin','deck','slide')]+row['counts']
            line.extend(row[k]for k in ('samples','hits','rawOff','interiorOff','surfaceColors','offColor','grid','solid','sha256'))
            writer.writerow([plain(v)for v in line])
    spec=dict(pilot=pilot,build=catalog['stamp']['build'],rows=rows,totals=totals,deckCount=len(data['decks']),
              browser=data['browser'],step=rays['step'],librarySHA=catalog['sha256'])
    encoded=json.dumps(spec,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
    s=Path('tools/native_evidence.html').read_text(encoding='utf-8')
    assert s.count('@@EVIDENCE@@')==1
    (target/'index.html').write_text(s.replace('@@EVIDENCE@@',encoded),encoding='utf-8')
    print('Verified',len(rows),'records',totals,flush=True)
    return [target.parent/'ChemistryVision-3D.html',target/'index.html',target/'decks.json',target/'views.csv',
            dst/'result.json',dst/'rays.json']+[target/row[k] for row in rows for k in ['grid','solid']]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--in',dest='source',type=Path,default=Path('work/native-round'))
    p.add_argument('--target',type=Path,default=Path('work/model-evidence/inspection'))
    p.add_argument('--pilot',action='store_true')
    p.add_argument('--zip',type=Path,help='Separate full archive for offline use. Never written into the installation.')
    o=p.parse_args()
    files=build(o.source,o.target,o.pilot)
    if o.zip:
        o.zip.parent.mkdir(exist_ok=True,parents=True)
        with ZipFile(o.zip,'x',ZIP_DEFLATED,compresslevel=2)as zp:
            items=[]
            for f in files:
                key=f.relative_to(o.target.parent).as_posix()
                items.append(sha(f.read_bytes())+'  '+key)
                zp.write(f,key)
            zp.writestr('SHA256SUMS','\n'.join(items)+'\n')
        with ZipFile(o.zip)as zp:
            for line in zp.read('SHA256SUMS').decode().splitlines():
                digest,key=line.split('  ',1)
                assert sha(zp.read(key))==digest
        print(o.zip,sha(o.zip.read_bytes()))

if __name__=='__main__':main()
