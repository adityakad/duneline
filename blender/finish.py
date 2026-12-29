"""Bake soft shadows into the model and write it out for the website."""
import json
import math
import os
import time

import bpy
import numpy as np

import assemble as A
import car as C

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = A.P.OUT
NO_BAKE = {'glass', 'lens', 'lamp', 'red', 'fog', 'white', 'cells', 'drive', 'hybrid', 'gas', 'seam'}
# Thin trim that lies on the body would smudge the paint round it
ON_TOP = {'door_badge', 'name_front', 'name_rear'}
SEE_THROUGH = {'glass', 'lens', 'lamp', 'red', 'fog', 'white', 'cells', 'drive', 'hybrid', 'gas', 'seam'}


def cycles(samples):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.samples = samples
    s.cycles.use_denoising = False
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for kind in ('OPTIX', 'CUDA'):
        try:
            prefs.compute_device_type = kind
            prefs.get_devices()
            found = [d for d in prefs.devices if d.type == kind]
            for d in prefs.devices:
                d.use = d.type == kind
            if found:
                s.cycles.device = 'GPU'
                print('baking on', found[0].name)
                return
        except TypeError:
            continue
    print('baking on the processor')


def material_of(ob):
    return ob.data.materials[0].name


def bake(ob):
    me = ob.data
    att = me.color_attributes.new('shade', 'FLOAT_COLOR', 'POINT')
    me.color_attributes.active_color = att
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')


def lift(ob, low):
    """Keep some light everywhere, so shadows look soft and not dirty."""
    a = ob.data.color_attributes['shade']
    c = np.empty(len(a.data) * 4, np.float32)
    a.data.foreach_get('color', c)
    c = c.reshape(-1, 4)
    c[:, :3] = low + (1 - low) * np.clip(c[:, :1], 0, 1) ** 0.8
    c[:, 3] = 1
    a.data.foreach_set('color', c.ravel())


def white(ob):
    a = ob.data.color_attributes.new('shade', 'FLOAT_COLOR', 'POINT')
    a.data.foreach_set('color', np.ones(len(a.data) * 4, np.float32))
    ob.data.color_attributes.active_color = a


def ground_shadow(path):
    """The dark patch under the car, as a small picture."""
    me = bpy.data.meshes.new('shadow')
    me.from_pydata([(-3, -2, 0), (3, -2, 0), (3, 2, 0), (-3, 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name='uv')
    uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1])
    ob = bpy.data.objects.new('shadow', me)
    bpy.context.collection.objects.link(ob)
    mat = bpy.data.materials.new('shadow')
    me.materials.append(mat)
    img = bpy.data.images.new('shadow', 384, 256)
    node = mat.node_tree.nodes.new('ShaderNodeTexImage')
    node.image = img
    mat.node_tree.nodes.active = node
    bpy.ops.object.select_all(action='DESELECT')
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.context.scene.cycles.samples = 256
    bpy.context.scene.world.light_settings.distance = 1.4
    bpy.ops.object.bake(type='AO', target='IMAGE_TEXTURES', margin=0)
    img.filepath_raw, img.file_format = path, 'PNG'
    img.save()
    bpy.data.objects.remove(ob)


def export(obs):
    t = time.time()
    scene = bpy.context.scene
    scene.world = bpy.data.worlds.new('w')
    scene.world.light_settings.distance = 0.55
    cycles(40)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    wheel = [o for o in meshes if o.name in A.WHEEL_KIND]
    car = [o for o in meshes if o not in wheel]
    for o in meshes:
        o.hide_render = o in wheel or o.name in ON_TOP or material_of(o) in SEE_THROUGH
    for o in car:
        if material_of(o) in NO_BAKE or o.name in ON_TOP:
            white(o)
        else:
            bake(o)
            lift(o, 0.10 if material_of(o) not in ('paint', 'roof') else 0.22)
    print('car baked', round(time.time() - t, 1), 's')
    for o in car:
        o.hide_render = True
    for o in wheel:
        for w in wheel:
            w.hide_render = w is not o
        bake(o)
        lift(o, 0.18)
    print('wheels baked', round(time.time() - t, 1), 's')

    for o in car:
        o.hide_render = material_of(o) in SEE_THROUGH
    A.place_wheels(obs)
    ground_shadow(os.path.join(BUILD, 'shadow.png'))
    for o in list(bpy.data.objects):
        if o.name.split('_-')[0].split('_1.')[0] in A.WHEEL_KIND and o not in wheel:
            bpy.data.objects.remove(o)
    print('shadow baked', round(time.time() - t, 1), 's')

    with open(os.path.join(BUILD, 'budget.json'), 'w') as f:
        json.dump({n: A.LOOK[n][1] for n in A.SMOOTH | A.SHINY if n in A.LOOK}, f)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, A.P.CAR + '.blend'), compress=True)
    bpy.ops.export_scene.gltf(
        filepath=os.path.join(BUILD, 'car.glb'), export_format='GLB', export_yup=True, export_normals=True,
        export_texcoords=False, export_materials='EXPORT', export_vertex_color='ACTIVE',
        export_all_vertex_colors=False, export_apply=False, export_animations=False)
    print('exported', round(os.path.getsize(os.path.join(BUILD, 'car.glb')) / 1e6, 1), 'MB', round(time.time() - t, 1), 's')
