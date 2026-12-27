"""Render actual Blender imports with independent cameras, CPU only."""
from pathlib import Path
from math import cos, sin, radians
import sys
import os
import json

import bpy
import numpy as np
from mathutils import Vector
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit_common import arguments, inventory, digest, write_json, require, import_glb

# Yaw and elevation in degrees, in Blender space (+Z up). 0,0 faces the GLB's +Z side.
SUBJECTS = (
    ('pptx', 'lab/mol/H2O',       55,   0),
    ('pptx', 'lab/mol/CH4',      -75,  15),
    ('pptx', 'lab/mol/NH3',      -65, -25),
    ('pptx', 'lab/mol/CCl4',      60,   8),
    ('library', 'lab/mol/C6H6',  20,  31),
    ('library', 'lab/mol/C60',   55,  22),
    ('library', 'lab/solid/NaCl', 65, 22),
    ('library', 'lab/solid/quartz', 75, 30),
)
SIZE = 576
SAMPLES = 72
LIGHTS = (
    ('Key', (-1.1, -1.7, 1.65), 1.00, 104, (1.0, .945, .875)),
    ('Rim', (1.25, .85, 1.45), .95, 120, (.72, .84, 1.0)),
    ('Fill', (1.4, -1.7, -.2), 1.65, 28, (.83, .90, 1.0)),
)


def fixture(scene, source, direction, target):
    obj = bpy.data.objects.new(source.name, source)
    scene.collection.objects.link(obj)
    obj.location = Vector(target) + Vector(direction)
    obj.rotation_euler = (-Vector(direction)).to_track_quat('-Z', 'Y').to_euler()
    return obj


def setup(s, width, center):
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = SAMPLES
    s.cycles.use_denoising = False
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_min_samples = 12
    s.cycles.adaptive_threshold = .025
    s.cycles.max_bounces = 2
    s.cycles.diffuse_bounces = 1
    s.cycles.glossy_bounces = 1
    s.cycles.seed = 73
    s.render.threads_mode = 'FIXED'
    s.render.threads = 1
    s.render.resolution_x = s.render.resolution_y = SIZE
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.render.image_settings.color_depth = '8'
    s.render.image_settings.compression = 18
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('Independent studio')
    w.use_nodes = True
    s.world = w
    nodes, links = w.node_tree.nodes, w.node_tree.links
    bg = nodes['Background']
    bg.inputs['Color'].default_value = (.65, .77, .92, 1)
    bg.inputs['Strength'].default_value = .38
    vis = nodes.new('ShaderNodeBackground')
    vis.inputs['Color'].default_value = (.012, .026, .051, 1)
    mix = nodes.new('ShaderNodeMixShader')
    path = nodes.new('ShaderNodeLightPath')
    links.new(path.outputs['Is Camera Ray'], mix.inputs[0])
    links.new(bg.outputs[0], mix.inputs[1])
    links.new(vis.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes['World Output'].inputs[0])
    for name, loc, size, e, col in LIGHTS:
        l = bpy.data.lights.new(name, 'AREA')
        l.shape = 'DISK'
        l.size = size*width
        l.energy = e*width*width
        l.color = col
        fixture(s, l, np.array(loc)*width, center)


def mesh_state(scene):
    """Read actual vertex positions and transforms without modifying them."""
    cache = {}
    points = []
    state = {}
    for obj in scene.objects:
        if obj.type != 'MESH':
            continue
        m = obj.data
        if m.name not in cache:
            p = np.empty(len(m.vertices)*3, dtype=np.float32)
            m.vertices.foreach_get('co', p)
            cache[m.name] = p.reshape(-1, 3), digest(p.tobytes())
        v, h = cache[m.name]
        w = np.array(obj.matrix_world)
        points.append(v @ w[:3,:3].T + w[:3,3])
        state[obj.name] = (h, w.tolist(), m.name, obj.active_material.name)
    return np.concatenate(points), digest(json.dumps(state, sort_keys=True).encode())


def framing(points, az, el):
    a, e = radians(az), radians(el)
    front = np.array([sin(a)*cos(e), -cos(a)*cos(e), sin(e)])
    right = np.array([cos(a), sin(a), 0])
    axes = np.stack((right, np.cross(front, right), front))
    camera_coords = points @ axes.T
    center = (camera_coords.max(0)+camera_coords.min(0))/2 @ axes
    width = np.ptp(camera_coords, axis=0)[:2].max()
    return front, center, float(width)


def main():
    data, deck, out = arguments()
    tasks, _, models, meta = inventory(data, deck)
    shots = out/'renders'
    shots.mkdir(exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    result = dict(blender=bpy.app.version_string, renderer='Cycles CPU', threads=1, pixels=[SIZE,SIZE],
                  samples_max=SAMPLES, denoising=False, input_sha256=meta['manifests'],
                  lights=LIGHTS, views=[])
    for origin, key, az, el in SUBJECTS:
        row = next(t for t in tasks if t['origin'] == origin and t['id'] == key)
        doc, _ = import_glb(row, data, deck)
        scene = bpy.context.scene
        points, before = mesh_state(scene)
        frames = [framing(points, a, e) for a,e in [(0,0), (az,el)]]
        width = max(f[2] for f in frames)
        center = (points.min(0)+points.max(0))/2
        setup(scene, width, center)
        source = {k:row[k] for k in ('origin','id','file','sha256','slide','embed') if k in row}
        source.update(name=models[key]['name'], formula=models[key]['formula'],
                      glb_rotation_xyzw=doc['nodes'][0].get('rotation', [0,0,0,1]),
                      imported_state_sha256=before, mesh_count=len(doc['nodes'])-1)
        for letter, (a,e), (direction,target,wide) in zip(('A','B'), ((0,0),(az,el)),frames):
            cam = bpy.data.cameras.new('Camera '+letter)
            cam.type = 'ORTHO'
            cam.ortho_scale = width*1.14
            scene.camera = fixture(scene, cam, direction*(5*width), target)
            dest = shots/(key.split('/')[-1]+'-'+letter+'.png')
            scene.render.filepath = str(dest)
            print('RENDER:',dest.name, flush=True)
            require(bpy.ops.render.render(write_still=True) == {'FINISHED'}, 'render failed')
            bpy.context.view_layer.update()
            require(mesh_state(scene)[1] == before, 'source meshes / materials / transforms changed')
            result['views'].append(dict(**source, angle=letter, azimuth=a, elevation=e,
                                        camera_world=np.array(scene.camera.matrix_world).tolist(),
                                        ortho_width=cam.ortho_scale, center=target.tolist(),
                                        relative_coverage=wide/cam.ortho_scale,
                                        png='renders/'+dest.name, png_sha256=digest(dest.read_bytes())))
            write_json(out/'renders.json', result)
    require(len(result['views']) == len({r['png_sha256'] for r in result['views']}) == 16,
            'expected 16 distinct views')
    print('RENDER: all 16 views finished')


if __name__ == '__main__':
    main()
