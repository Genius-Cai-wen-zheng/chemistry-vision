"""Resolve every bulk PowerPoint placement back to its release media and citation.

Use a completed tools/pptxqa.py --full output and the corresponding release repo.
Media in slides are read from the Open XML relations, not from visible filenames.
The original template, the first four control decks, and negative controls are
audited separately by check_pptx.py. This command covers bulk insertions only.
"""
import argparse, csv, hashlib, io, json, re, zipfile
from collections import Counter
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
from tools.check_pptx import NS, R, slides, xml, relations

def sha(data):
    return hashlib.sha256(data).hexdigest()

def check_picture(source,payload):
    # Go and Pillow have different WebP chroma upsamplers. Test dimensions,
    # full alpha and visible image with independent decoding. Also verify
    # that the exact exported PNG bytes made it into the slide.
    with Image.open(io.BytesIO(source)) as before, Image.open(io.BytesIO(payload)) as after:
        assert before.format=='WEBP' and after.format=='PNG' and before.size==after.size
        a,b=before.convert('RGBA'),after.convert('RGBA')
        assert not ImageChops.difference(a.getchannel('A'),b.getchannel('A')).getbbox()
        def visible(image):
            canvas=Image.new('RGB',image.size,'white')
            canvas.paste(image,mask=image.getchannel('A'))
            canvas.thumbnail((512,512),Image.Resampling.LANCZOS)
            return canvas
        stat=ImageStat.Stat(ImageChops.difference(visible(a),visible(b)))
        return round(sum(stat.mean)/3,5)

def audit(args):
    folder=args.run.resolve()
    repo=args.repo.resolve()
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    summary=folder/'checks.json'
    cases=json.loads(summary.read_bytes())
    manifest=(repo/'distribution.json').read_bytes()
    files=json.loads(manifest)['files']
    library=Path('dist/data/library.json')
    assert files['data/library.json']==sha(library.read_bytes())
    assets={row['id']:row for row in json.loads(library.read_bytes())['assets']}
    def read_media(rel):
        assert re.fullmatch(r'[0-9a-f]+(?:\.s[0-9]+|\.steps)?\.(?:mp4|png|glb|svg|json|webp)',rel)
        key='data/media/'+rel
        raw=(Path('dist')/key).read_bytes()
        assert sha(raw)==files[key],key
        return raw
    seen=set();expected=set();bad=[];rows=[];decks=[];types=Counter();values=[]
    for ident,item in assets.items():
        for code in ('glb','svg','mp4'):
            if code in item['formats'] and not(code=='glb'and item.get('parts')):
                expected.add((code,ident))
        for n in range(item.get('stepCount',0)):
            expected.add(('steps',f'{ident}@{n+1}'))
    for case in cases:
        path=Path(case['artifact'])
        match=re.fullmatch(r'(glb|svg|mp4|steps)-(\d+)\.pptx',path.name)
        if not match:continue
        family=match[1]
        assert path.resolve().is_relative_to(folder)
        mapping={}
        for item in json.loads((path.parent/'materials.json').read_bytes())['materials']:
            ident=item['id']
            asset=assets[ident];key=asset['key']
            assert asset['source']==item['source']
            if family=='steps':
                trace=json.loads(read_media(key+'.steps.json'))
                for idx,(step,ref) in enumerate(zip(item['steps'],trace,strict=True),1):
                    assert step['id']==ident+'@'+str(idx)
                    assert step['source']==(ref.get('source') or asset['source'])
                    name=step['files'].get('svg')or step['files']['png']
                    mapping[name]=(step,key+'.s%02d'%idx)
            else:
                mapping[item['files'][family]]=(item,key)
        with path.open('rb') as fp:
            decks.append(dict(name=path.name,sha256=hashlib.file_digest(fp,'sha256').hexdigest(),
                              placements=len(case['placements'])))
        with zipfile.ZipFile(path) as z:
            parts=slides(z)
            for pos,shape in zip(case['placements'],case['result']['inserted'],strict=True):
                label=pos['filename'];ext=Path(label).suffix[1:]
                item,key=mapping[label]
                ident=item['id'];pair=(family,ident)
                assert pair in expected and pair not in seen,pair
                seen.add(pair)
                part=parts[pos['slide']-1];ids=relations(z,part)
                nodes=xml(z.read(part)).xpath('//p:cNvPr[@id=$id]',id=str(shape['shapeId']),namespaces=NS)
                assert len(nodes)==(2 if ext in ('glb','mp4') else 1)
                shape_root=nodes[0].getparent().getparent()
                tag={'glb':'.//am3d:model3d','mp4':'.//p14:media','svg':'.//asvg:svgBlip','png':'.//a:blip'}[ext]
                link=shape_root.find(tag,NS).get(R+'embed')
                actual=ids[link][1]
                assert actual.endswith('.'+ext)
                payload=z.read(actual)
                assert payload==(path.parent/label).read_bytes()
                media=key+'.'+('webp'if ext=='png'else ext)
                orig=read_media(media)
                mae=None
                if ext=='png':
                    mae=check_picture(orig,payload)
                    if mae>3.5:bad.append((path.name,ident,mae))
                    values.append(mae)
                else:
                    assert payload==orig,(path.name,ident)
                rows.append(dict(deck=path.name,slide=pos['slide'],shape=shape['shapeId'],
                     id=ident,source=item['source'],section=family,kind=ext,embedded=actual,
                     release='data/media/'+media,sourceSHA=sha(orig),embeddedSHA=sha(payload),visibleMAE=mae))
                types[ext]+=1
        if len(decks)%25==0:print(len(decks),len(rows),len(bad),flush=True)
    assert seen==expected,(len(seen),len(expected))
    assert len(decks)==len(set(x['name'] for x in decks))
    target=out/'placements.csv'
    with target.open('w',encoding='utf-8-sig',newline='')as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    s=dict(manifest=sha(manifest),library=sha(library.read_bytes()),index=sha(target.read_bytes()),
           placed=len(rows),expected=len(expected),formats=types,
           stepPositions=sum(v['section']=='steps'for v in rows),
           pngMeanAbsLimit=3.5,pngWorst=max(values),issues=bad,decks=decks)
    (out/'inventory.json').write_text(json.dumps(s,ensure_ascii=False,indent=1)+'\n')
    print('decks',len(decks),'placements',len(rows),'types',dict(types),'worst PNG MAE',max(values),'issues',len(bad))
    assert not bad,bad[:3]
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('run',type=Path)
    p.add_argument('--repo',type=Path,default=Path('..'))
    p.add_argument('--out',type=Path,default=Path('work/pptx-inventory'))
    audit(p.parse_args())
