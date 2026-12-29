"""Step 2, inside Blender: assemble the parts, simplify, shade, bake soft shadows, export.

    blender --background --python blender/assemble.py -- preview <folder> [view,view]
    blender --background --python blender/assemble.py -- export
"""
import math
import os
import sys
import time

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import car as C
import parts as P
import sdf

ARGS = sys.argv[sys.argv.index('--') + 1:]
T0 = time.time()

# ---------- materials: colour, metallic, roughness, extras ----------
MATS = {
    'paint': ((0.42, 0.035, 0.018), 0.35, 0.32, {'coat': 1.0}),
    'roof': ((0.42, 0.035, 0.018), 0.35, 0.32, {'coat': 1.0}),
    'plastic': ((0.028, 0.029, 0.032), 0.0, 0.62, {}),
    'gloss': ((0.006, 0.006, 0.008), 0.0, 0.10, {'coat': 1.0}),
    'silver': ((0.50, 0.51, 0.53), 0.9, 0.36, {}),
    'glass': ((0.02, 0.025, 0.03), 0.0, 0.03, {'alpha': 0.42}),
    'lamp': ((1.0, 0.95, 0.86), 0.0, 0.3, {'emit': 6.0}),
    'cells': ((0.75, 0.78, 0.82), 0.9, 0.18, {'emit': 0.35}),
    'lens': ((0.9, 0.95, 1.0), 0.0, 0.02, {'alpha': 0.10}),
    'fog': ((1.0, 0.86, 0.62), 0.1, 0.25, {'emit': 0.6}),
    'red': ((1.0, 0.03, 0.02), 0.0, 0.3, {'emit': 4.0}),
    'white': ((0.85, 0.87, 0.9), 0.0, 0.3, {'emit': 0.5}),
    'seam': ((0.004, 0.004, 0.005), 0.0, 0.8, {}),
    'plate': ((0.82, 0.82, 0.80), 0.0, 0.5, {}),
    'rubber': ((0.018, 0.018, 0.019), 0.0, 0.78, {}),
    'steel_black': ((0.022, 0.022, 0.024), 0.3, 0.45, {}),
    'alloy': ((0.56, 0.57, 0.60), 0.95, 0.28, {}),
    'alloy_dark': ((0.045, 0.043, 0.045), 0.9, 0.24, {}),
    'disc': ((0.40, 0.41, 0.43), 0.95, 0.35, {}),
    'lining': ((0.030, 0.030, 0.034), 0.0, 0.9, {}),
    'seat': ((0.055, 0.055, 0.062), 0.0, 0.72, {}),
    'dash': ((0.035, 0.035, 0.040), 0.0, 0.6, {}),
    'drive': ((0.40, 0.42, 0.45), 0.8, 0.4, {}),
    'hybrid': ((0.10, 0.55, 0.52), 0.3, 0.4, {}),
    'gas': ((0.62, 0.42, 0.08), 0.3, 0.4, {}),
    'accent': ((0.55, 0.56, 0.58), 0.95, 0.28, {}),
    'seat_mid': ((0.030, 0.030, 0.034), 0.0, 0.8, {}),
    'mask': ((0.004, 0.004, 0.005), 0.0, 0.35, {}),
    'rail': ((0.50, 0.51, 0.53), 0.9, 0.36, {}),
}

# part: (material, triangles to keep)
LOOK = {
    'body_paint': ('paint', 30000), 'bonnet': ('paint', 9000), 'cowl': ('plastic', 700), 'lamp_cover': ('lens', 1200), 'stop_lamp': ('red', 200), 'roof_paint': ('roof', 7000), 'cladding': ('plastic', 15000),
    'frame_black': ('gloss', 4500), 'well_liner': ('lining', 1600), 'seams': ('seam', 9999), 'glass_side': ('glass', 1800), 'glass_front': ('glass', 1400),
    'sunroof_front': ('gloss', 1200), 'sunroof_rear': ('gloss', 1200), 'liner': ('lining', 6000),
    'lamp_panel': ('gloss', 5500), 'drl': ('lamp', 1400), 'lamp_cells': ('cells', 2200),
    'grille_teeth': ('gloss', 4500), 'name_front': ('silver', 2600), 'under_panel': ('gloss', 1600),
    'bumper_frame': ('silver', 5000), 'lower_grille': ('plastic', 13000), 'vents': ('gloss', 6500),
    'fog_lamps': ('fog', 700), 'fog_back': ('gloss', 500), 'plate_front': ('plate', 200), 'plate_rear': ('plate', 200),
    'gate_paint': ('paint', 6500), 'gate_inner': ('lining', 900), 'gate_rim': ('gloss', 1600), 'gate_band': ('gloss', 1800),
    'gate_recess': ('plastic', 500), 'door_grips': ('gloss', 500), 'gate_glass': ('glass', 700),
    'light_bar': ('red', 600), 'name_rear': ('silver', 1800), 'spoiler': ('roof', 9000), 'fins': ('gloss', 7000), 'under_spoiler': ('gloss', 1500), 'rear_tread': ('plastic', 6000), 'bumper_ribs': ('plastic', 6000), 'mudflaps': ('plastic', 900),
    'lamp_trim': ('accent', 1200), 'grip_pocket': ('mask', 400),
    'tail_housing': ('gloss', 3000), 'tail_lamps': ('red', 1800), 'tail_white': ('white', 2000),
    'rear_frame': ('silver', 3600), 'reflectors': ('red', 300), 'door_badge': ('gloss', 700),
    'rails': ('plastic', 3400), 'mirror': ('paint', 4200), 'mirror_lower': ('gloss', 3600),
    'mirror_glass': ('alloy', 200), 'mirror_lamp': ('silver', 900), 'handles': ('paint', 1500), 'handle_cups': ('gloss', 300), 'fin': ('gloss', 600),
    'wiper_a': ('plastic', 700), 'wiper_b': ('plastic', 700), 'rear_wiper': ('plastic', 700),
    'seats_front': ('seat', 7500), 'seats_rear': ('seat', 4500), 'dash': ('dash', 4500), 'cabin_floor': ('lining', 900),
    'steering': ('dash', 3000), 'engine': ('drive', 7500), 'motor': ('hybrid', 2200), 'battery': ('hybrid', 2200),
    'cable': ('hybrid', 1000), 'tyre17': ('rubber', 7000), 'tyre18': ('rubber', 7000),
    'wheel_steel17': ('steel_black', 12000), 'wheel_alloy17': ('alloy', 8000), 'wheel_alloy18': ('alloy_dark', 11000),
    'wheel_facets18': ('alloy', 3600), 'brake': ('disc', 1400), 'caliper': ('drive', 700),
}

GATE = ('gate_paint', 'gate_inner', 'gate_rim', 'gate_trim', 'gate_band', 'gate_recess', 'gate_glass', 'light_bar', 'name_rear', 'spoiler', 'fins', 'under_spoiler', 'stop_lamp', 'rear_wiper', 'plate_rear')
WHEEL_KIND = ('tyre17', 'tyre18', 'wheel_steel17', 'wheel_alloy17', 'wheel_alloy18', 'wheel_facets18', 'brake', 'caliper')
PIVOTS = {
    'tailgate': (1.665, 0.0, 1.572),
    'mirror_r': (-0.625, 0.862, 1.13), 'mirror_l': (-0.625, -0.862, 1.13),
    'wiper_a_pivot': (-0.985, -0.56, 1.170), 'wiper_b_pivot': (-0.985, 0.02, 1.170),
}

SHOWN, HIDDEN = ('tyre18', 'wheel_alloy18'), ('engine', 'motor', 'battery', 'cable')
LOOK.update(P.EXTRA)
if P.other:
    WHEEL_KIND, SHOWN, HIDDEN, PIVOTS = P.other.WHEELS, P.other.SHOWN, P.other.HIDDEN, P.other.PIVOTS
    GATE = getattr(P.other, 'GATE', GATE)
GATE = (*GATE, 'gate_frit')
WHEEL_KIND = (*WHEEL_KIND, 'wheel_nuts')


def principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def make_materials():
    out = {}
    for name, (col, metal, rough, ex) in MATS.items():
        m = bpy.data.materials.new(name)
        b = principled(m)
        b.inputs['Base Color'].default_value = (*col, 1)
        b.inputs['Metallic'].default_value = metal
        b.inputs['Roughness'].default_value = rough
        if 'coat' in ex:
            b.inputs['Coat Weight'].default_value = ex['coat']
            b.inputs['Coat Roughness'].default_value = 0.04
        if 'alpha' in ex:
            b.inputs['Alpha'].default_value = ex['alpha']
        if 'emit' in ex:
            b.inputs['Emission Color'].default_value = (*col, 1)
            b.inputs['Emission Strength'].default_value = ex['emit']
        out[name] = m
    return out


def settle(corners, nor):
    """Corners that share a vertex and face nearly the same way get one shared normal, so files stay small."""
    order = np.argsort(corners, kind='stable')
    c, n = corners[order], nor[order]
    total = n.copy()
    for step in range(1, 24):
        same = np.nonzero(c[step:] == c[:-step])[0]
        if not len(same):
            break
        close = same[np.sum(n[same] * n[same + step], axis=1) > 0.90]
        np.add.at(total, close, n[close + step])
        np.add.at(total, close + step, n[close])
    out = np.empty_like(nor)
    out[order] = sdf._unit(total)
    return out


def shade(mesh, f, offset=(0, 0, 0), flip=False):
    """Set exact corner normals from the shape itself."""
    n = len(mesh.vertices)
    v = np.empty(n * 3, np.float32)
    mesh.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3).astype(float) + offset
    if flip:
        v[:, 1] *= -1
    tri = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get('vertex_index', tri)
    tri = tri.reshape(-1, 3)
    centres = np.repeat(v[tri].mean(1), 3, axis=0)
    nor = sdf.corner_normals(f, v, tri.ravel(), centres, mesh.name.split('.')[0].removesuffix('_l') in SHINY)
    a, b, c = v[tri[:, 0]], v[tri[:, 1]], v[tri[:, 2]]
    face = np.cross(b - a, c - a)
    face /= np.linalg.norm(face, axis=1, keepdims=True) + 1e-12
    if flip:
        face = -face
    face = np.repeat(face, 3, axis=0)
    # where the shape's slope is unreliable (thin slivers), fall back to the flat face
    odd = np.sum(nor * face, axis=1) < 0.35
    nor[odd] = face[odd]
    flat = getattr(C, 'FLAT', {}).get(mesh.name.split('.')[0])
    if flat:
        up = sdf._unit(sdf.gradient(flat, centres))
        level = np.sum(up * face, axis=1) > 0.45
        nor[level] = up[level]
    nor = settle(tri.ravel(), nor)
    if flip:
        nor[:, 1] *= -1
    mesh.polygons.foreach_set('use_smooth', np.ones(len(mesh.polygons), bool))
    mesh.normals_split_custom_set(nor.tolist())


# Big shiny panels, read over a wider step so that nothing smaller than a fingertip shows in the reflections
SMOOTH = {'body_paint', 'bonnet', 'roof_paint', 'gate_paint', 'glass_front', 'glass_side', 'gate_glass', 'frame_black', 'fins', 'door_front', 'door_rear', 'fuel_flap'}
# Shiny trim, left five times too fine for the same reason
SHINY = {'spoiler', 'under_spoiler', 'spoiler_under', 'mirror', 'mirror_lower', 'bumper_frame', 'rear_frame', 'rails', 'lamp_panel', 'handles', 'gate_rim', 'gate_band', 'cladding'}


def panel(mesh, name):
    """Give a cut-out panel a folded edge, and exact normals from the skin."""
    depth = P.PANELS[name][5]
    f = P.surface_of(name)
    v = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get('co', v)
    v = v.reshape(-1, 3).astype(float)
    t = np.empty(len(mesh.loops), np.int32)
    mesh.loops.foreach_get('vertex_index', t)
    t = t.reshape(-1, 3)
    n = sdf._unit(sdf.gradient(f, v, 0.006 if name in SMOOTH else 0.002))
    if name in P.shared.INNER:
        n = -n
    verts, faces, normals = v, [t], [n[t.ravel()]]
    if depth:
        e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
        key = np.sort(e, axis=1)
        _, first, count = np.unique(key, axis=0, return_index=True, return_counts=True)
        rim = e[first[count == 1]]
        rim = rim[~((np.abs(v[rim[:, 0], 1]) < 1e-6) & (np.abs(v[rim[:, 1], 1]) < 1e-6))]
        ids = np.unique(rim)
        deep = np.full(len(ids), depth)
        if name in ('body_paint', 'roof_paint', 'gate_paint'):
            near = np.abs(C.gate(v[ids, 0], v[ids, 1], v[ids, 2])) < 0.012
            deep[near] = 0.030
        low = np.zeros(len(v), np.int64)
        low[ids] = np.arange(len(ids)) + len(v)
        verts = np.concatenate([v, v[ids] - n[ids] * deep[:, None]])
        a, b = rim[:, 0], rim[:, 1]
        out = sdf._unit(np.cross(v[b] - v[a], n[a]))
        for tri in (np.stack([b, a, low[a]], 1), np.stack([b, low[a], low[b]], 1)):
            faces.append(tri)
            normals.append(np.repeat(out, 3, axis=0))
    faces, normals = np.concatenate(faces), np.concatenate(normals)
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts.tolist(), [], faces.tolist())
    m.polygons.foreach_set('use_smooth', np.ones(len(m.polygons), bool))
    m.materials.append(mesh.materials[0])
    m.normals_split_custom_set(settle(faces.ravel(), normals).tolist())
    return m


def make_part(name, mats, scale=1.0):
    d = np.load(os.path.join(P.OUT, name + '.npz'))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(d['v'].tolist(), [], d['q'].tolist())
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    material, keep = LOOK[name]
    mesh.materials.append(mats[material])
    bpy.context.view_layer.objects.active = ob
    mod = ob.modifiers.new('fewer', 'DECIMATE')
    # the big panels are thinned later, in pack-model.mjs, where their shading counts too
    mod.ratio = 1.0 if name in SMOOTH else min(1.0, keep * (5 if name in SHINY else 1) * scale / (len(d['q']) * (d['q'].shape[1] - 2)))
    mod.use_collapse_triangulate = True
    tri = ob.modifiers.new('tri', 'TRIANGULATE')
    tri.quad_method = 'BEAUTY'
    dg = bpy.context.evaluated_depsgraph_get()
    small = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    ob.data = small
    bpy.data.meshes.remove(mesh)
    small.name = name
    if name in P.PANELS:
        small = panel(small, name)
        ob.data = small
    elif name in P.PARTS:
        shade(small, P.PARTS[name][0])
    return ob


def pivot(name, children):
    at = Vector(PIVOTS[name])
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    e.location = at
    for ob in children:
        ob.parent = e
        ob.data.transform(__import__('mathutils').Matrix.Translation(-at))
    return e


def reflect(ob, name, f, offset=(0, 0, 0)):
    m = ob.data.copy()
    m.name = name
    co = np.empty(len(m.vertices) * 3, np.float32)
    m.vertices.foreach_get('co', co)
    co[1::3] *= -1
    m.vertices.foreach_set('co', co)
    m.flip_normals()
    new = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(new)
    shade(m, f, flip=True)
    return new


def assemble(names=None, scale=1.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mats = make_materials()
    obs = {n: make_part(n, mats, scale) for n in (names or LOOK) if (n in P.PARTS or n in P.PANELS or n == 'seams') and os.path.exists(os.path.join(P.OUT, n + '.npz'))}
    if 'mirror' in obs:
        both = [n for n in ('mirror', 'mirror_lower', 'mirror_glass', 'mirror_lamp') if n in obs]
        left = [reflect(obs[n], n + '_l', P.PARTS[n][0]) for n in both]
        obs['mirror_r'] = pivot('mirror_r', [obs[n] for n in both])
        obs['mirror_l'] = pivot('mirror_l', left)
    gate = [obs[n] for n in GATE if n in obs]
    if gate:
        obs['tailgate'] = pivot('tailgate', gate)
    for k in ('a', 'b'):
        if f'wiper_{k}' in obs:
            pivot(f'wiper_{k}_pivot', [obs[f'wiper_{k}']])
    print('assembled', round(time.time() - T0, 1), 's', sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH'), 'tris')
    return obs


def place_wheels(obs):
    """Four copies for a render. The website places its own."""
    for ax in (C.AXLE_F, C.AXLE_R):
        for s in (1, -1):
            for n in (*SHOWN, 'brake', 'caliper', 'wheel_nuts'):
                o = bpy.data.objects.new(f'{n}_{ax}_{s}', obs[n].data)
                bpy.context.collection.objects.link(o)
                o.location = (ax, s * C.WHEEL_Y, C.HUB_Z)
                o.rotation_euler = (0, 0, 0 if s > 0 else math.pi)
    for n in WHEEL_KIND:
        obs[n].hide_render = True


def look_at(cam, at):
    cam.rotation_euler = (Vector(at) - cam.location).to_track_quat('-Z', 'Y').to_euler()


VIEWS = {
    'front34': ((-5.6, 3.9, 1.75), (-0.1, 0.05, 0.72), 50),
    'rear34': ((5.3, 4.4, 1.9), (0.15, 0, 0.75), 50),
    'side': ((0.0, 9.5, 0.95), (0.0, 0, 0.80), 70),
    'front': ((-8.5, 0, 0.95), (0, 0, 0.80), 95),
    'rear': ((8.5, 0, 1.05), (0, 0, 0.85), 95),
    'top': ((-4.6, 1.2, 4.6), (-0.6, 0, 0.8), 50),
    'nose': ((-4.3, 1.9, 1.0), (-1.9, 0.35, 0.68), 70),
    'tail': ((4.4, 2.2, 1.3), (1.9, 0.35, 0.95), 70),
    'fin': ((3.6, 2.6, 2.3), (1.75, 0.45, 1.42), 85),
    'roof': ((-3.4, 2.2, 3.4), (-0.75, 0.1, 1.2), 60),
    'wheel': ((-2.6, 3.2, 0.75), (-1.33, 0.8, 0.38), 85),
    'lamp': ((-3.7, 1.75, 1.05), (-1.98, 0.62, 0.86), 105),
    'bonnet': ((-4.6, 0.7, 3.1), (-1.5, 0.0, 1.0), 75),
    'mirror': ((-2.4, 2.6, 1.5), (-0.62, 0.95, 1.16), 110),
}


def studio():
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    grad = nt.nodes.new('ShaderNodeTexGradient')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0, math.radians(90), 0)
    ramp = nt.nodes.new('ShaderNodeValToRGB')
    e = ramp.color_ramp.elements
    e[0].position, e[0].color = 0.0, (0.10, 0.10, 0.11, 1)
    e[1].position, e[1].color = 1.0, (0.85, 0.88, 0.95, 1)
    m = e.new(0.5)
    m.color = (0.55, 0.55, 0.57, 1)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], grad.inputs['Vector'])
    nt.links.new(grad.outputs['Color'], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 0.8
    for loc, size, power in (((-3, 5, 5), 4, 420), ((4, -4, 5), 4, 260), ((0, 0, 6), 5, 260)):
        l = bpy.data.lights.new('l', 'AREA')
        l.size, l.energy = size, power
        o = bpy.data.objects.new('l', l)
        o.location = loc
        look_at(o, (0, 0, 0.5))
        bpy.context.collection.objects.link(o)
    me = bpy.data.meshes.new('ground')
    me.from_pydata([(-30, -30, 0), (30, -30, 0), (30, 30, 0), (-30, 30, 0)], [], [(0, 1, 2, 3)])
    g = bpy.data.objects.new('ground', me)
    mat = bpy.data.materials.new('ground')
    mat.use_nodes = True
    principled(mat).inputs['Base Color'].default_value = (0.45, 0.45, 0.46, 1)
    me.materials.append(mat)
    bpy.context.collection.objects.link(g)


def render(folder, views, size=(760, 480)):
    os.makedirs(folder, exist_ok=True)
    s = bpy.context.scene
    s.render.engine = 'BLENDER_EEVEE'
    s.eevee.taa_render_samples = 24
    s.render.resolution_x, s.render.resolution_y = size
    s.view_settings.view_transform = 'AgX'
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    bpy.context.collection.objects.link(cam)
    s.camera = cam
    for v in views:
        loc, at, lens = VIEWS[v]
        cam.location, cam.data.lens = loc, lens
        look_at(cam, at)
        s.render.filepath = os.path.join(folder, v + '.png')
        bpy.ops.render.render(write_still=True)
    print('rendered', len(views), round(time.time() - T0, 1), 's')


if __name__ == '__main__':
    if ARGS[0] == 'preview':
        o = assemble()
        for n in HIDDEN:
            o[n].hide_render = True
        place_wheels(o)
        studio()
        render(ARGS[1], ARGS[2].split(',') if len(ARGS) > 2 else ['front34', 'rear34', 'side', 'front', 'rear', 'top'])
    elif ARGS[0] == 'export':
        import finish
        finish.export(assemble())
