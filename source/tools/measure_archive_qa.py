"""Small mutation tests for the R51 archive reader, separate from the scientific fixtures."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
from base64 import b64decode
import struct
from tools.measure_archive import measure, payload, read, require


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--records', type=Path, default=Path('../reports/models/distance'))
    args = cli.parse_args()
    table = payload((args.records / 'Measure-Review.html').read_bytes(), 'records')
    rows = {v['id']: v for v in table['rows']}
    base = table['base']
    facts = []

    def run(key, reason=None, change=None):
        row, coord = deepcopy(rows[key]), deepcopy(base['geometries'][key])
        original = b64decode(base['catalog'][key]['prefix']) + b64decode(base['mesh'])
        raw = original
        if change:
            size = int.from_bytes(original[12:16], 'little')
            g = read(original[20:20+size])
            change(row, coord, g)
            header = json.dumps(g, ensure_ascii=False, allow_nan=False).encode()
            header += b' ' * ((-len(header)) % 4)
            rest = original[20+size:]
            raw = struct.pack('<4sIII4s', b'glTF', 2, 20+len(header)+len(rest), len(header), b'JSON') + header + rest
        try:
            obj, _, _ = measure(row, coord, raw)
        except ValueError as e:
            require(str(e) == reason, f"expected {reason!r}, got {str(e)!r}")
            facts.append((key, str(e), 'rejected'))
            return
        require(reason is None, 'undetected fault ' + str(reason))
        facts.append((key, 'rigid motion' if change else 'original', 'accepted'))
        return obj

    water = 'lab/mol/H2O'
    w = run(water)
    for key in ('lab/mol/CH4', 'lab/mol/HCl', 'lab/mol/C6H6', 'lab/solid/Mg', 'lab/solid/ice-Ih', 'lab/solid/I2-crystal'):
        run(key)
    def rigid(row, coords, g):
        g['nodes'][0].update(translation=[19.3, -5, 100], rotation=[0, 0, 2**-.5, 2**-.5])
    changed = run(water, change=rigid)
    require(w['worldAngstrom'] != changed['worldAngstrom'], 'no world-space motion')
    require(all(w[k] == changed[k] for k in ('angleDegrees','distancePm')), 'not invariant')
    run(water, 'root is not rigid', lambda r, c, g:g['nodes'][0].update(scale=[1, 1.3, 1]))
    run(water, 'invalid quaternion', lambda r, c, g:g['nodes'][0].update(rotation=[0,0,1,1]))
    run(water, 'deformed sphere', lambda r, c, g:g['nodes'][1].update(scale=[1,2,1]))
    run(water, 'coincident centres', lambda r, c, g:g['nodes'][3].update(translation=g['nodes'][2]['translation']))
    run(water, 'world-space distance mismatch', lambda r, c, g:g['nodes'][1].update(translation=[0,0,1]))
    run(water, 'species or ordinal', lambda r, c, g:g['nodes'][2].update(name='Na 2'))
    run(water, 'image content', lambda r, c, g:g.update(images=[{'uri':'injected.png'}]))
    run(water, 'sample indices', lambda r, c, g:r.update(order=[2,2,3]))
    run(water, 'pm display', lambda r, c, g:r['distancePm'].update(shown=958))
    run(water, 'angle display', lambda r, c, g:r['angleDeg'].update(shown=180))
    run('lab/mol/HCl', 'two sites', lambda r, c, g:r.update(angleDeg={'shown':180}))
    run('lab/solid/Mg', 'unit factor', lambda r, c, g:r.update(pmPerUnit=100))
    print(json.dumps({'ordinary': 7, 'rigid': 1, 'negative': len(facts)-8, 'checks': facts}, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
