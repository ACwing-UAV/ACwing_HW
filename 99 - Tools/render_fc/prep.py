"""Loads the KiCad GLB once, gives every part a physical look, saves scene.blend"""
import bpy, json
from mathutils import Vector
from cad.blender import load
bpy.ops.wm.read_factory_settings(use_empty=True)
m = load('/tmp/fb/fc.glb'); pos = json.load(open('/tmp/fb/rn/pos.json'))
def look(mat, col, metal=0.0, rough=.45, alpha=1, coat=0, trans=0, emis=None, spec=.5):
    n = mat.node_tree.nodes['Principled BSDF']; i = n.inputs
    for k in ('Base Color', 'Metallic', 'Roughness', 'Alpha'):
        for l in list(i[k].links): mat.node_tree.links.remove(l)
    i['Base Color'].default_value = (*col, 1); i['Metallic'].default_value = metal; i['Roughness'].default_value = rough; i['Alpha'].default_value = alpha
    i['Coat Weight'].default_value = coat; i['Coat Roughness'].default_value = .08; i['Transmission Weight'].default_value = trans; i['Specular IOR Level'].default_value = spec
    if emis: i['Emission Color'].default_value = (*emis, 1); i['Emission Strength'].default_value = 1
def grain(mat, scale, strength):                        # moulding compound texture
    t = mat.node_tree; n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = 2e-5
    c = t.nodes.new('ShaderNodeTexCoord'); t.links.new(c.outputs['Object'], n.inputs['Vector']); t.links.new(n.outputs['Fac'], b.inputs['Height']); t.links.new(b.outputs['Normal'], t.nodes['Principled BSDF'].inputs['Normal'])
TIN, EPOXY = (.78, .77, .74), (.018, .018, .02)
near = lambda a, b: max(abs(x - y) for x, y in zip(a, b)) < .004
for mat in bpy.data.materials:
    n = mat.node_tree and mat.node_tree.nodes.get('Principled BSDF')
    if not n: continue
    c = tuple(n.inputs['Base Color'].default_value)[:3]; k = mat.name
    if k == 'mat_32': look(mat, (.93, .68, .32), 1, .28)                     # ENIG
    elif k == 'mat_33': look(mat, TIN, 1, .22)                              # soldered pads
    elif k in ('mat_34', 'mat_35'): look(mat, (.86, .86, .84), 0, .55)       # legend
    elif k in ('mat_36', 'mat_37'): look(mat, (.001, .022, .20), 0, .34, .74, coat=.4)
    elif k == 'mat_38': look(mat, (.05, .06, .035), 0, .6)
    elif near(c, (.645, .638, .572)): look(mat, TIN, 1, .26)
    elif near(c, (.709, .504, .21)) or near(c, (.85, .68, .25)): look(mat, (.95, .72, .36), 1, .25)
    elif near(c, (.119, .059, .038)): look(mat, (.33, .19, .095), 0, .42)    # MLCC
    elif near(c, (.007, .008, .009)): look(mat, (.012, .012, .014), 0, .25)  # resistor glass
    elif near(c, (.82, .82, .84)) or near(c, (.78, .78, .8)): look(mat, (.8, .8, .8), 1, .27)
    elif near(c, (.95, .95, .92)) or near(c, (.85, .8, .7)): look(mat, (.80, .76, .66), 0, .45)
    elif near(c, (.85, .9, .95)): look(mat, (.95, .95, .9), 0, .12, .35)
    elif near(c, (.095, .42, .167)): look(mat, (.35, .75, .4), 0, .2)
    elif max(c) < .3: look(mat, tuple(max(x, .016) for x in c) if max(c) > .1 else EPOXY, 0, .5); grain(mat, 9000, .25)
    else: look(mat, c, 0, .5)
# bare gold on test pads, buzzer pads and fiducials
pads = [o for o in bpy.data.objects if o.type == 'MESH' and any(s.material.name == 'mat_33' for s in o.material_slots)][0]
gold = bpy.data.materials['mat_32']; pads.data.materials.append(gold); gi = len(pads.data.materials) - 1
spots = [(150 + v[0], -(100 - v[1]), v[3], 1.45 if k in ('TP11', 'TP12') else .95) for k, v in pos.items() if k[:2] in ('TP', 'FI')]; mw = pads.matrix_world; hit = 0
for f in pads.data.polygons:
    q = mw @ f.center * 1000
    for x, y, s, r in spots:
        if abs(q.x - x) < r and abs(q.y - y) < r and (q.z > .5) == (s == 'T'): f.material_index = gi; hit += 1; break
print('gold faces', hit)
def zone_top(ref):
    e = m.objects.get(ref) or bpy.data.objects[ref]; pts = [o.matrix_world @ Vector(c) for o in e.children_recursive if o.type == 'MESH' for c in o.bound_box]; return max(p.z for p in pts)
ink = bpy.data.materials.new('laser'); ink.use_nodes = True; look(ink, (.38, .38, .37), 0, .7)
def mark(ref, lines, size, rot=0):
    u, v = pos[ref][:2]; c = bpy.data.curves.new(ref + '_mark', 'FONT'); c.body = '\n'.join(lines); c.size = size / 1000; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.materials.append(ink); c.extrude = 1e-6
    o = bpy.data.objects.new(ref + '_mark', c); u += 1.3 if ref == 'U13' else 0; o.location = ((150 + u) / 1000, -(100 - v) / 1000, zone_top(ref) + 4e-6); o.rotation_euler.z = rot; bpy.context.scene.collection.objects.link(o)
mark('U4', ['STM32H743', 'VIT6', '', 'ARM'], 1.7); mark('U13', ['STM32WB5M', 'MGH6'], 1.05); mark('U1', ['L7987'], .95); mark('L1', ['100'], 1.7); mark('L2', ['100'], 1.2); mark('Q3', ['3P6F6'], 1.0, 1.5708)
print({r: round(zone_top(r) * 1000, 2) for r in ('U4', 'U13', 'L1', 'J1', 'J5')})
bpy.ops.wm.save_as_mainfile(filepath='/tmp/fb/rn/scene.blend')
