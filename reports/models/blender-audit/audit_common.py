"""Independent input enumeration. No courseware code or network access."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile
import json
import os
import posixpath
import re
import struct
import sys


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(b):
    return sha256(b).hexdigest()


def write_json(path, value):
    tmp = path.with_suffix('.new')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    tmp.replace(path)


def arguments():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
    require(len(args) == 3, 'Use run.sh from the project root')
    return [Path(p).resolve() for p in args]


def read_glb(b):
    """Constrain the audit to this library's self-contained, static mesh format."""
    magic, version, total, n, kind = struct.unpack_from('<4sIII4s', b)
    require((magic, version, total, kind) == (b'glTF', 2, len(b), b'JSON') and n % 4 == 0, 'invalid GLB header')
    doc = json.loads(b[20:20+n])
    size, kind = struct.unpack_from('<I4s', b, 20+n)
    binary = memoryview(b)[28+n:]
    require(kind == b'BIN\0' and size == len(binary) and size % 4 == 0, 'invalid binary chunk')
    require(len(doc['buffers']) == 1 and 'uri' not in doc['buffers'][0] and
            0 <= size - doc['buffers'][0]['byteLength'] <= 3, 'expected single embedded binary buffer')
    require(doc['asset']['version'] == '2.0', 'unexpected glTF version')
    for k in ('images', 'textures', 'cameras', 'skins', 'animations', 'extensionsUsed', 'extensionsRequired'):
        require(not doc.get(k), f'unexpected {k}')
    require(doc['scenes'][doc['scene']]['nodes'] == [0], 'expected a single root')
    require(sorted(doc['nodes'][0]['children']) == list(range(1, len(doc['nodes']))), 'disconnected node')
    require(sorted(set(n['mesh'] for n in doc['nodes'][1:])) == list(range(len(doc['meshes']))), 'unused mesh')
    for mesh in doc['meshes']:
        require(len(mesh['primitives']) == 1, 'unexpected mesh primitive count')
        p = mesh['primitives'][0]
        require(p.get('mode', 4) == 4 and set(p['attributes']) == {'POSITION', 'NORMAL'},
                'expected indexed triangles and normals only')
    return doc, binary


AM3D = '{http://schemas.microsoft.com/office/drawing/2017/model3d}'
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
MODEL_REL = 'http://schemas.microsoft.com/office/2017/06/relationships/model3d'
PML = '{http://schemas.openxmlformats.org/presentationml/2006/main}'


def deck_items(deck):
    """Resolve each native embed in presentation order. No wildcard zip extraction."""
    with ZipFile(deck) as z:
        names = set(z.namelist())
        require(len(names) == len(z.namelist()), 'duplicate ZIP entry')
        files = {n for n in names if n.casefold().endswith('.glb')}
        require(len(files) == 7, 'expected seven embedded GLB entries')
        types = {r.get('PartName', '').lstrip('/'): r.get('ContentType')
                 for r in ET.fromstring(z.read('[Content_Types].xml'))}
        rel = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('ppt/_rels/presentation.xml.rels'))}
        slides = ET.fromstring(z.read('ppt/presentation.xml')).find(PML+'sldIdLst')
        found = []
        for number, s in enumerate(slides, 1):
            slide = posixpath.normpath(posixpath.join('ppt', rel[s.get(REL+'id')])).lstrip('/')
            d, base = posixpath.split(slide)
            relationships = {r.get('Id'): r for r in ET.fromstring(z.read(f'{d}/_rels/{base}.rels'))}
            xml = ET.fromstring(z.read(slide))
            for node in xml.iter(AM3D+'model3d'):
                rid = node.get(REL+'embed')
                r = relationships[rid]
                require(r.get('Type') == MODEL_REL and r.get('TargetMode', 'Internal') == 'Internal',
                        'model3d embed must point to an internal model')
                part = posixpath.normpath(posixpath.join(d, r.get('Target'))).lstrip('/')
                require(part in files and re.fullmatch(r'ppt/media/[\w.-]+\.glb', part), f'unexpected target {part}')
                require(types.get(part, types.get('')) == 'model/gltf-binary', f'unexpected content type: {part}')
                cam = node.find(AM3D+'camera')
                require(cam is not None, 'missing camera')
                camera = {c.tag.split('}')[-1]: dict(c.attrib) for c in cam}
                proj = cam.find(AM3D+'orthographic')
                if proj is not None:
                    camera['orthographic'] = dict(proj.find(AM3D+'sz').attrib)
                xf = node.find(AM3D+'trans')
                transform = {c.tag.split('}')[-1]: dict(c.attrib) for c in xf}
                transform['scale'] = {c.tag.split('}')[-1]: dict(c.attrib) for c in xf.find(AM3D+'scale')}
                raster = node.find(AM3D+'raster/'+AM3D+'blip')
                require(raster is not None, 'missing preview')
                image_rel = relationships[raster.get(REL+'embed')]
                preview = posixpath.normpath(posixpath.join(d, image_rel.get('Target'))).lstrip('/')
                require(preview in names and image_rel.get('Type', '').endswith('/image'), 'broken raster reference')
                found.append(dict(slide=number, xml=slide, embed=rid, file=part, preview=preview,
                                  pptx_camera=camera, pptx_transform=transform,
                                  pptx_viewport=dict(node.find(AM3D+'objViewport').attrib)))
        require(Counter(r['file'] for r in found) == Counter(sorted(files)), 'embed/media mismatch')
        for row in found:
            yield row, z.read(row['file'])


def inventory(data, deck):
    library_bytes = (data / 'library.json').read_bytes()
    model_bytes = (data / 'models.json').read_bytes()
    lib = json.loads(library_bytes)['assets']
    models = json.loads(model_bytes)
    advertised = [r for r in lib if 'glb' in r.get('formats', [])]
    single = {r['id']: r for r in advertised if r['kind'] in ('solid', 'mol')}
    groups = [r for r in advertised if r['kind'] == 'compare']
    require(len(single) == 438 and len(single)+len(groups) == len(advertised), 'unexpected GLB inventory')
    require(all(len(g['parts']) >= 2 and set(g['parts']) <= single.keys() for g in groups),
            'incomplete comparison model')
    require(set(single) == {k for k, m in models.items() if 'positions' in m}, 'models.json and library.json disagree')
    require(all(re.fullmatch('[0-9a-f]{18}', r['key']) for r in single.values()), 'unexpected file key')
    paths = {r['key']+'.glb': k for k, r in single.items()}
    require(len(paths) == len(single) and set(paths) == {f.name for f in (data/'media').glob('*.glb')},
            'missing, duplicate, or unlisted GLB')
    mapping = defaultdict(list)
    tasks = []
    for name, key in sorted(paths.items()):
        b = (data/'media'/name).read_bytes()
        sha = digest(b)
        mapping[sha].append(key)
        tasks.append(dict(origin='library', id=key, file='media/'+name, sha256=sha, bytes=len(b)))
    for row, b in deck_items(deck):
        sha = digest(b)
        require(len(mapping[sha]) == 1, 'PPTX item lacks unique byte-for-byte library match')
        tasks.append(dict(origin='pptx', id=mapping[sha][0], sha256=sha, bytes=len(b), **row))
    meta = dict(manifests={'library.json':digest(library_bytes), 'models.json':digest(model_bytes),
                           deck.name:digest(deck.read_bytes())}, library_models=len(single),
                kinds=dict(Counter(v['kind'] for v in single.values())), comparisons=len(groups),
                comparison_references=sum(len(g['parts']) for g in groups),
                non_glb_models=sorted(set(models)-set(single)),
                unique_library_hashes=len(mapping), embedded_files=len(tasks)-len(single),
                unique_embedded_hashes=len({r['sha256'] for r in tasks if r['origin']=='pptx'}))
    return tasks, single, models, meta


def import_glb(row, data, deck):
    """Perform a real Blender import for each entry, including repeated embeds."""
    import bpy
    if row['origin'] == 'library':
        path = data / row['file']
        b = path.read_bytes()
    else:
        with ZipFile(deck) as z:
            b = z.read(row['file'])
        path = Path(os.environ['TMPDIR']) / Path(row['file']).name
        path.write_bytes(b)
    require(digest(b) == row['sha256'], 'input changed during audit')
    doc, binary = read_glb(b)
    # Remove the previous in-memory scene. Never save, modify, or export the source model.
    bpy.data.batch_remove(ids=list(bpy.data.objects))
    bpy.data.orphans_purge(do_recursive=True)
    require(not bpy.data.meshes and not bpy.data.materials, 'leftover data from previous import')
    ok = bpy.ops.import_scene.gltf(filepath=str(path), import_shading='NORMALS', merge_vertices=False)
    require(ok == {'FINISHED'}, f'Blender import returned {ok}')
    bpy.context.view_layer.update()
    require(not [img for img in bpy.data.images if img.type not in ('RENDER_RESULT', 'COMPOSITING')],
            'unexpected image datablock after import')
    return doc, binary

