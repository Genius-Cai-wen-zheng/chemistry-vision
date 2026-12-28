"""Offline check of classroom GLB geometry and both archived browser readouts.

Requires only Python 3.10+ standard library. Never executes HTML or downloads
tools. Specific to the indexed sphere/rod GLB subset exported by this project.
Use separately from the browser tests and scientific reference-data suite.
"""
import argparse
from base64 import b64decode
import csv
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import struct
from itertools import combinations
import sys


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(b):
    return sha256(b).hexdigest()


def no_special(v):
    raise ValueError("Nonfinite JSON value " + v)


def read(raw):
    return json.loads(raw, parse_constant=no_special)


def payload(html, key):
    tag = ('<script type="application/json" id="' + key + '">').encode()
    require(html.count(tag) == 1, 'embedded input ' + key)
    return read(html.split(tag, 1)[1].split(b'</script>', 1)[0])


def scalar3(p):
    require(len(p) == 3 and all(type(x) in (int, float) and math.isfinite(x) for x in p), "invalid coordinate")
    return tuple(p)


def root_coordinates(root, v):
    # Rotate each *centre* into world space. The node's own sphere radius does
    # not scale its translation. In this format the root must be a rigid pose.
    require('matrix' not in root and root.get('scale', [1, 1, 1]) == [1, 1, 1], "root is not rigid")
    ox, oy, oz = scalar3(root.get('translation', [0, 0, 0]))
    x, y, z, w = root['rotation']
    require(abs(math.hypot(x, y, z, w) - 1) < 1e-8, "invalid quaternion")
    a, b, c = scalar3(v)
    return scalar3((
        ox + (1-2*y*y-2*z*z)*a + 2*(x*y-z*w)*b + 2*(x*z+y*w)*c,
        oy + 2*(x*y+z*w)*a + (1-2*x*x-2*z*z)*b + 2*(y*z-x*w)*c,
        oz + 2*(x*z-y*w)*a + 2*(y*z+x*w)*b + (1-2*x*x-2*y*y)*c,
    ))


def glb(raw, count):
    magic, version, length, n, kind = struct.unpack_from('<4sIII4s', raw)
    require((magic, version, length, kind) == (b'glTF', 2, len(raw), b'JSON'), 'binary GLB header')
    data = read(raw[20:20+n])
    block, name = struct.unpack_from('<I4s', raw, 20+n)
    require(name == b'BIN\x00' and len(raw) == 28+n+block, 'binary buffer')
    require(len(data['buffers']) == 1 and 'uri' not in data['buffers'][0], 'external buffer')
    require(not data.get('images') and not data.get('textures'), "image content")
    nodes = data['nodes']
    root = nodes[0]
    require(data['scenes'][data.get('scene', 0)]['nodes'] == [0], "root mismatch")
    require(sorted(root['children']) == list(range(1, len(nodes))), "scene topology")
    coords = []
    triangles = 0
    labels = []
    for i, node in enumerate(nodes[1:], 1):
        require(not node.get('children') and 'matrix' not in node, 'unexpected transform')
        mesh = data['meshes'][node['mesh']]
        typ = 'sphere#' if i <= count else 'rod#'
        require(mesh['name'].startswith(typ), "node category")
        for p in mesh['primitives']:
            idx = data['accessors'][p['indices']]
            require(p.get('mode', 4) == 4 and idx['count'] >= 3 and idx['count'] % 3 == 0, "triangles")
            require({'NORMAL', 'POSITION'} <= p['attributes'].keys(), "vertex attributes")
            triangles += idx['count'] // 3
        if i <= count:
            radii = scalar3(node['scale'])
            require(len(set(radii)) == 1 and min(radii) > 0, 'deformed sphere')
            coords.append(root_coordinates(root, node['translation']))
            labels.append(node['name'])
    return coords, labels, [count, len(nodes)-count-1, triangles]


def angle(a, b, c):
    u = [x-y for x, y in zip(a, b)]
    v = [x-y for x, y in zip(c, b)]
    scale = math.hypot(*u) * math.hypot(*v)
    require(scale > 1e-12, 'zero length')
    cosine = math.fsum(x*y for x, y in zip(u, v)) / scale
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


def measure(row, obj, raw):
    points = obj['positions']
    units = obj.get('unit', 'Å')
    require(units in ('Å', '晶格常数 a = 1'), 'unknown unit')
    factor = 1.0
    if units != 'Å':
        # The files already store Cartesian components divided by a.
        # Applying fractional-cell basis vectors a second time is incorrect.
        cell = obj['cell']
        factor = cell['lengths'][0]
        require(cell['lengthUnit'] == 'Å' and 0 < factor < math.inf, 'scale')
    require(abs(100 * factor - row['pmPerUnit']) < 1e-7, 'unit factor')
    world, labels, totals = glb(raw, len(points))
    require(totals[:2] == [row['centres'], row['rods']], 'counts')
    require(labels == [f'{p[0]} {i}' for i, p in enumerate(points, 1)], 'species or ordinal')
    world = [tuple(v*factor for v in p) for p in world]
    max_gap = 0.0
    for i, j in combinations(range(len(points)), 2):
        gap = math.dist(world[i], world[j])
        require(gap > 1e-9, 'coincident centres')
        expect = factor * math.dist(scalar3(points[i][1:]), scalar3(points[j][1:]))
        max_gap = max(max_gap, abs(gap-expect))
    require(max_gap < 1e-6, 'world-space distance mismatch')
    order = row['order']
    require(len(order) == len(set(order)) == min(len(points), 3) and 1 <= min(order) <= max(order) <= len(world), 'sample indices')
    sample = [world[i-1] for i in order]
    pm = 100 * math.dist(*sample[:2])
    require(abs(pm-row['distancePm']['computed']) < 1e-6, 'distance')
    require(abs(pm-row['distancePm']['shown']) <= 0.050001, 'pm display')
    readings = [f"{row['distancePm']['shown']:.1f} pm"]
    degrees = None
    if len(sample) == 3:
        degrees = angle(*sample)
        require(abs(degrees-row['angleDeg']['computed']) < 2e-5, '3D angle')
        require(abs(degrees-row['angleDeg']['shown']) <= 0.05001, 'angle display')
        readings.append(f"{row['angleDeg']['shown']:.1f}°")
    else:
        require(obj['model'] == '分子' and row['angleDeg'] is None, 'two sites')
    sites = [f'{points[i-1][0]} #{i}' for i in order]
    result = dict(id=row['id'], glb=row['file'], sha256=digest(raw),
                  name=obj['name'], formula=obj['formula'], source=obj.get('source'),
                  sourceURL=obj.get('url'), model=obj['model'], usage=obj.get('guide'),
                  note=obj.get('note'), sourceUnits=units, angstromPerGLBUnit=factor,
                  worldAngstrom=[[p[0], *map(lambda x: round(x, 10), q)] for p, q in zip(points, world)],
                  selected=order, distancePm=round(pm, 7),
                  angleDegrees=None if degrees is None else round(degrees, 7),
                  figures=totals, maxPairErrorAngstrom=max_gap)
    return result, readings, sites


def verify(records, dist=None, show=None):
    def load(name):
        return read((records / name).read_bytes())

    library = (records.parent / 'ChemistryVision-3D.html').read_bytes()
    shelf = payload(library, 'native-data')
    atlas = (records / 'Measure-Review.html').read_bytes()
    table = payload(atlas, 'records')
    meta = table['meta']
    data = table['base']
    require(meta['source'] == digest(library) and meta['version'] == shelf['stamp'], 'library version')
    require(shelf['mesh'] == data['mesh'], 'shared GLB buffer')
    raw_table = (records / 'independent/全库逐件核对.csv').read_bytes()
    require(digest(raw_table) == meta['table'], 'observer table')
    seen = list(csv.DictReader(io.StringIO(raw_table.decode('utf-8-sig'))))
    require([r['raw'] for r in table['rows']] == seen, 'observer rows')
    require(table['rows'] == load('source/measurements.json')['rows'], 'machine-readable records')
    require(load('source/metadata.json') == dict(meta, output=digest(atlas)), 'atlas version')
    if dist:
        source = read((dist / 'data/models.json').read_bytes())
        require(shelf['geometries'] == source, 'installed coordinates')
        listed = {e['id']: e for e in read((dist / 'data/library.json').read_bytes())['assets']}
    ids = {r['id'] for r in table['rows']}
    require(len(ids) == len(seen) == 438 and ids == data['catalog'].keys() == data['geometries'].keys(), 'asset list')
    require(ids == {k for k, item in shelf['catalog'].items() if item.get('file')}, 'shelf subset')
    observations = {}
    for mode in ('chromium', 'firefox'):
        d = load('browser/' + mode + '/result.json')
        require(d['engine'] == mode and d['input'] == digest(atlas) and d['library'] == meta['source']
                and d['reference'] == meta['table'], mode + ' inputs')
        require(d['complete'] and not d['errors'] and len(d['models']) == 438, mode + ' sample')
        observations[mode] = {m['id']: m for m in d['models']}
        require(observations[mode].keys() == ids, mode + ' IDs')
    body = b64decode(data['mesh'], validate=True)
    assets = []
    for row in table['rows']:
        key = row['id']
        try:
            obj = data['geometries'][key]
            record = data['catalog'][key]
            require(key == 'lab/' + row['raw']['模型 ID'], 'observer ID')
            require(obj == shelf['geometries'][key] and record == shelf['catalog'][key], 'reference model')
            raw = b64decode(record['prefix'], validate=True) + body
            require(digest(raw) == record['sha256'] == row['raw']['源 SHA-256'], 'GLB digest')
            require(Path(row['file']).name == row['file'] == row['raw']['源 GLB'], 'GLB name')
            if dist:
                require(row['file'] == listed[key]['key'] + '.glb', 'distribution key')
                require(raw == (dist / 'data/media' / row['file']).read_bytes(), 'installed GLB')
            asset, readings, sites = measure(row, obj, raw)
            asset['textbook'] = record['source']
            for mode, results in observations.items():
                v = results[key]
                require(v['engine'] == 'glb-indexed-zbuffer' and not v['busy'] and v['ink'] > 0, mode + ' renderer')
                require(v['figures'] == asset['figures'] and v['triangles'] == asset['figures'][2], mode + ' topology')
                require(v['sites'] == sites and v['readings'] == readings, mode + ' readings')
                require(v['title'] == asset['name'], mode + ' name')
            require(observations['firefox'][key]['formula'] == observations['chromium'][key]['formula'], 'formula mismatch')
            assets.append(asset)
        except Exception as e:
            raise ValueError(key + ': ' + str(e)) from e
    totals = [sum(a['figures'][i] for a in assets) for i in range(3)]
    count = sum(item['angleDegrees'] is not None for item in assets)
    n_pairs = sum(math.comb(len(item['worldAngstrom']), 2) for item in assets)
    require(totals[:2] == [6981, 12733] and count == 424 and n_pairs == 78393, 'totals')
    summary = dict(build=meta['version']['build'], library=meta['source'], atlas=digest(atlas),
                   table=meta['table'], assets=len(assets), angles=count, distances=len(assets),
                   centres=totals[0], segments=totals[1], faces=totals[2], pairs=n_pairs,
                   maxPairErrorAngstrom=max(a['maxPairErrorAngstrom'] for a in assets),
                   archivedReadings={k: len(v) for k, v in observations.items()},
                   installedChecked=bool(dist))
    if show:
        only = [a for a in assets if a['id'] == show]
        require(len(only) == 1, 'example ID: lab/mol/H2O')
        return only[0]
    return dict(summary=summary, conventions={
        "worldAngstrom": "GLB 世界坐标经长度换算，列为粒子标签、x、y、z，单位 Å。坐标的小数位用于复算，不代表实验精度。",
        "selected": "从 1 起编号。间距取第一、二点，空间角以第二点为角顶，双原子仅比间距。",
        "figures": "依次为粒子数、几何杆段数、三角面数。几何杆段可表示晶胞边界和离域符号，不能据此推断化学键。",
        "textbook": "教材关联页，坐标出处另见 source、sourceURL 和 note。",
    }, assets=assets)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--records', type=Path, default=Path('../reports/models/distance'))
    p.add_argument('--dist', type=Path, help='also verify installed data, e.g. dist')
    p.add_argument('--id', help='print one verified set of coordinates by ID')
    p.add_argument('--out', type=Path, help='write JSON to a new file')
    args = p.parse_args()
    result = verify(args.records, args.dist, args.id)
    if args.out:
        args.out.parent.mkdir(exist_ok=True, parents=True)
        with args.out.open('x', encoding='utf-8', newline='\n') as dest:
            json.dump(result, dest, indent=1, ensure_ascii=False, allow_nan=False)
            dest.write('\n')
    print(json.dumps(result.get('summary', result), indent=1, ensure_ascii=False, allow_nan=False))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, TypeError, OSError, IndexError, struct.error) as err:
        sys.exit('Verification failed: ' + str(err))
