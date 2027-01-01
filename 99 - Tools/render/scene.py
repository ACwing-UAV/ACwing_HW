"""Boards for photorealistic pictures in Blender. Used by shot.py and family.py; needs maps, parts and marks of render.sh."""
import json
import math
import random

import bpy
from cad.blender import load
from mathutils import Vector

MM = .001
TIN, EPOXY, GOLD, COPPER = (.80, .79, .77), (.016, .016, .018), (.95, .70, .34), (.62, .23, .13)


def near(a, b):
    return max(abs(x - y) for x, y in zip(a, b)) < .006


def look(mat, colour, metal=0., rough=.45, coat=0., trans=0., grain=0., scale=9000):
    """Sets the physical look of a material; grain: fine moulded or sintered surface."""
    tree = mat.node_tree
    shader = tree.nodes['Principled BSDF']
    for key in ('Base Color', 'Metallic', 'Roughness', 'Normal'):
        for link in list(shader.inputs[key].links):
            tree.links.remove(link)
    for key, value in (('Base Color', (*colour, 1)), ('Metallic', metal), ('Roughness', rough), ('Coat Weight', coat), ('Coat Roughness', .08), ('Transmission Weight', trans)):
        shader.inputs[key].default_value = value
    if grain:
        noise, bump, where = (tree.nodes.new(n) for n in ('ShaderNodeTexNoise', 'ShaderNodeBump', 'ShaderNodeTexCoord'))
        noise.inputs['Scale'].default_value = scale
        bump.inputs['Strength'].default_value, bump.inputs['Distance'].default_value = grain, 2e-5
        tree.links.new(where.outputs['Object'], noise.inputs['Vector'])
        tree.links.new(noise.outputs['Fac'], bump.inputs['Height'])
        tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])
    return mat


def material(name, *args, **more):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    return look(mat, *args, **more)


# colour of KiCad's models -> look
LOOKS = [((.645, .638, .572), dict(colour=TIN, metal=1, rough=.24)), ((.709, .504, .21), dict(colour=GOLD, metal=1, rough=.26)), ((.85, .68, .25), dict(colour=GOLD, metal=1, rough=.26)),
         ((.692, .42, .051), dict(colour=GOLD, metal=1, rough=.26)), ((.119, .059, .038), dict(colour=(.36, .215, .115), rough=.42, grain=.12, scale=5000)), ((.007, .008, .009), dict(colour=(.012, .012, .014), rough=.22)),
         ((.778, .77, .626), dict(colour=(.82, .81, .78), rough=.5)), ((.776, .768, .624), dict(colour=(.68, .63, .51), rough=.42)), ((.82, .82, .84), dict(colour=(.8, .8, .79), metal=1, rough=.26)),
         ((.78, .78, .8), dict(colour=(.8, .8, .79), metal=1, rough=.26)), ((.95, .95, .92), dict(colour=(.70, .655, .54), rough=.42)), ((.85, .8, .7), dict(colour=(.68, .63, .51), rough=.42)),
         ((.095, .42, .167), dict(colour=(.80, .78, .62), rough=.15, trans=.3)), ((.435, .398, .316), dict(colour=(.30, .30, .29), rough=.6)), ((.434, .397, .314), dict(colour=(.30, .30, .29), rough=.6)),
         ((.061, .061, .061), dict(colour=(.05, .05, .053), rough=.55, grain=.5, scale=6000)), ((.453, .059, .008), dict(colour=(.45, .16, .06), metal=1, rough=.3)), ((.57, .57, .604), dict(colour=(.80, .80, .79), metal=1, rough=.33)),
         ((.604, .448, .233), dict(colour=(.62, .49, .31), rough=.55, grain=.15, scale=3000)), ((.787, .787, .748), dict(colour=(.75, .75, .72), rough=.7)), ((.01, .073, .02), dict(colour=(.01, .05, .02), rough=.4)),
         ((.006, .073, .013), dict(colour=(.01, .05, .02), rough=.4)), ((.55, .65, .75), dict(colour=(.02, .025, .035), rough=.04, coat=1)), ((.15, .3, .15), dict(colour=(.02, .08, .03), rough=.4)),
         ((.92, .92, .9), dict(colour=(.45, .45, .44), rough=.6)), ((.22, .22, .24), dict(colour=(.03, .03, .033), rough=.45, grain=.25)), ((.221, .221, .221), dict(colour=(.05, .05, .053), rough=.5, grain=.25))]


def dress(objects):
    """Gives every part a physical look instead of KiCad's flat colour."""
    for mat in {s.material for o in objects for s in o.material_slots if s.material}:
        shader = mat.node_tree.nodes.get('Principled BSDF')
        colour = tuple(shader.inputs['Base Color'].default_value)[:3]
        how = next((h for c, h in LOOKS if near(c, colour)), None)
        if how:
            look(mat, **how)
        elif max(colour) < .1:
            look(mat, EPOXY, rough=.48, grain=.25)
        else:
            look(mat, colour, rough=.45)


def surface(folder, letter):
    """Material of one side from the maps of maps.py."""
    mat = bpy.data.materials.new('side_' + letter)
    mat.use_nodes = True
    tree = mat.node_tree
    shader = tree.nodes['Principled BSDF']

    def picture(kind, data):
        node = tree.nodes.new('ShaderNodeTexImage')
        node.image = bpy.data.images.load('%s/%s_%s.png' % (folder, letter, kind))
        node.extension = 'EXTEND'
        if data:
            node.image.colorspace_settings.name = 'Non-Color'
        return node.outputs['Color']
    tree.links.new(picture('colour', False), shader.inputs['Base Color'])
    split, bump = tree.nodes.new('ShaderNodeSeparateColor'), tree.nodes.new('ShaderNodeBump')
    tree.links.new(picture('surface', True), split.inputs['Color'])
    tree.links.new(split.outputs['Red'], shader.inputs['Roughness'])
    tree.links.new(split.outputs['Green'], shader.inputs['Metallic'])
    bump.inputs['Distance'].default_value = 150e-6
    bump.inputs['Strength'].default_value = .8
    tree.links.new(picture('height', True), bump.inputs['Height'])
    tree.links.new(bump.outputs['Normal'], shader.inputs['Normal'])
    shader.inputs['Specular IOR Level'].default_value = .55
    return mat


def slab(folder, info, thick):
    """The bare board: outline and holes, both sides with their maps."""
    curve = bpy.data.curves.new('slab', 'CURVE')
    curve.dimensions, curve.fill_mode, curve.extrude = '2D', 'BOTH', thick / 2 * MM

    def ring(points):
        spline = curve.splines.new('POLY')
        spline.points.add(len(points) - 1)
        for p, (x, y) in zip(spline.points, points):
            p.co = (x * MM, y * MM, 0, 1)
        spline.use_cyclic_u = True
    out = info['outline']
    ring(out[:-1] if out[0] == out[-1] else out)
    for d, x1, y1, x2, y2, _ in info['holes']:
        a, long = math.atan2(y2 - y1, x2 - x1), math.dist((x1, y1), (x2, y2)) > .01
        n = 24
        ring([((x2 if long and k <= n else x1) + d / 2 * math.cos(a - math.pi / 2 + math.pi * k / n), (y2 if long and k <= n else y1) + d / 2 * math.sin(a - math.pi / 2 + math.pi * k / n)) for k in range(2 * n + (2 if long else 0))])
    shape = bpy.data.objects.new('slab', curve)
    bpy.context.scene.collection.objects.link(shape)
    bpy.context.view_layer.update()
    mesh = bpy.data.meshes.new_from_object(shape.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(shape)
    board = bpy.data.objects.new('board', mesh)
    board.location.z = thick / 2 * MM
    bpy.context.scene.collection.objects.link(board)
    mesh.materials.clear()
    for mat in (surface(folder, 'F'), surface(folder, 'B'), material('fr4', (.30, .27, .13), rough=.62, grain=.6, scale=2500), material('plating', COPPER, metal=1, rough=.3)):
        mesh.materials.append(mat)
    x0, y0, x1, y1 = info['bounds']
    while mesh.uv_layers:
        mesh.uv_layers.remove(mesh.uv_layers[0])
    uv = mesh.uv_layers.new(name='map')
    for face in mesh.polygons:
        face.use_smooth = False
        c = face.center / MM
        hole = any(p and min(math.dist((c.x, c.y), (a, b)), math.dist((c.x, c.y), (e, f))) < d / 2 + .02 for d, a, b, e, f, p in info['holes'])
        face.material_index = 0 if face.normal.z > .5 else 1 if face.normal.z < -.5 else 3 if hole else 2
        for i in face.loop_indices:
            v = mesh.vertices[mesh.loops[i].vertex_index].co / MM
            uv.data[i].uv = ((v.x - x0) / (x1 - x0), (v.y - y0) / (y1 - y0))
    return board


def marks(folder, objects, thick, ink, dark):
    """Text on the packages, on top of what stands at the place."""
    boxes = []
    for o in objects:
        pts = [o.matrix_world @ Vector(c) / MM for c in o.bound_box]
        boxes.append((min(p.x for p in pts), max(p.x for p in pts), min(p.y for p in pts), max(p.y for p in pts), min(p.z for p in pts), max(p.z for p in pts)))
    out = []
    for x, y, side, turn, lines, size in json.load(open(folder + '/marks.json')):
        here = [b for b in boxes if b[0] < x < b[1] and b[2] < y < b[3] and (b[5] > thick + .05 if side == 'T' else b[4] < -.05)]
        if not here:
            continue
        curve = bpy.data.curves.new('mark', 'FONT')
        curve.body, curve.size, curve.align_x, curve.align_y = '\n'.join(lines), size * MM, 'CENTER', 'CENTER'
        curve.materials.append(dark if lines[0].startswith('TESEO') else ink)          # on a metal shield
        text = bpy.data.objects.new('mark', curve)
        z = max(b[5] for b in here) + .006 if side == 'T' else min(b[4] for b in here) - .006
        text.location = Vector((x, y, z)) * MM
        text.rotation_euler = (0, 0 if side == 'T' else math.pi, math.radians(turn if side == 'T' else -turn))
        bpy.context.scene.collection.objects.link(text)
        out.append(text)
    return out


def build(folder, thick):
    """One board with its parts below one empty: origin = board centre on its lower side, x right, y front."""
    info = json.load(open(folder + '/board.json'))
    model = load(folder + '/parts.glb')
    bpy.context.view_layer.update()
    parts = [o for o in model.root.children_recursive if o.type == 'MESH']
    dress(parts)
    for o in parts:
        o.data.shade_flat() if len(o.data.polygons) < 40 else o.data.shade_smooth_by_angle(angle=math.radians(32)) if hasattr(o.data, 'shade_smooth_by_angle') else o.data.shade_flat()
    board = slab(folder, info, thick)
    ink = bpy.data.materials.get('laser') or material('laser', (.42, .42, .41), rough=.7)
    texts = marks(folder, parts, thick, ink, bpy.data.materials.get('etched') or material('etched', (.10, .10, .11), rough=.6))
    base = bpy.data.objects.new(info['name'], None)
    bpy.context.scene.collection.objects.link(base)
    x0, y0, x1, y1 = info['bounds']
    base.location = Vector(((x0 + x1) / 2, (y0 + y1) / 2, 0)) * MM
    bpy.context.view_layer.update()
    for o in [model.root, board, *texts]:
        o.parent, o.matrix_parent_inverse = base, base.matrix_world.inverted()
    base.location = (0, 0, 0)
    bpy.context.view_layer.update()
    return base


def lowest():
    bpy.context.view_layer.update()
    return min((o.matrix_world @ Vector(c)).z for o in bpy.context.scene.objects if o.type in ('MESH', 'CURVE') for c in o.bound_box)


def studio(view, centre, radius, floor, width, ratio, samples, out, lens=100, stop=0., paper=(.40, .41, .43), exposure=0.):
    """Light grey sweep, three soft boxes, camera; renders the picture. view: direction from the centre to the camera."""
    sc = bpy.context.scene
    centre, d = Vector(centre), Vector(view).normalized()
    aim = bpy.data.objects.new('aim', None)
    aim.location = centre
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))
    for o in (aim, cam):
        sc.collection.objects.link(o)
    cam.data.lens, cam.data.clip_start = lens, .005
    cam.location = centre + d * radius / math.tan(math.atan(18 / lens) * min(1, ratio))
    if abs(d.z) > .999:
        cam.rotation_euler = (0, 0, 0)
    else:
        cam.constraints.new('TRACK_TO').target = aim
    if stop:
        cam.data.dof.use_dof, cam.data.dof.focus_object, cam.data.dof.aperture_fstop = True, aim, stop
    sc.camera = cam
    bpy.ops.mesh.primitive_plane_add(size=8, location=(centre.x, centre.y, floor - 5e-5))
    bpy.context.object.data.materials.append(material('paper', paper, rough=.6))
    az = math.atan2(d.y, d.x) if abs(d.z) < .999 else -math.pi / 2
    s = radius / .035

    def box(turn, up, power, size, colour=(1, 1, 1), far=.32):
        lamp = bpy.data.objects.new('box', bpy.data.lights.new('box', 'AREA'))
        lamp.data.energy, lamp.data.size, lamp.data.color = power * s * s, size * s, colour
        a, e = az + math.radians(turn), math.radians(up)
        lamp.location = centre + far * s * Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
        lamp.constraints.new('TRACK_TO').target = aim
        sc.collection.objects.link(lamp)
    if abs(d.z) > .999:                                    # seen flat: lamps low enough not to mirror in the mask
        box(-125, 40, 2.4, .22)
        box(-35, 36, 1.0, .32, (.92, .96, 1))
        box(90, 34, 1.0, .30, (1, .97, .93))
    else:
        box(-75, 50, 1.7, .20)
        box(65, 42, .55, .32, (.92, .96, 1))
        box(140, 70, 1.0, .20, (1, .97, .93))
    sc.world = bpy.data.worlds.new('sky')
    sky = sc.world.node_tree.nodes['Background'].inputs
    sky['Color'].default_value, sky['Strength'].default_value = (.86, .92, 1, 1), .17
    sc.render.engine, sc.cycles.device, sc.cycles.samples = 'CYCLES', 'CPU', samples
    sc.cycles.use_denoising, sc.cycles.denoiser, sc.cycles.max_bounces = True, 'OPENIMAGEDENOISE', 6
    sc.cycles.use_adaptive_sampling, sc.cycles.adaptive_threshold = True, .02
    sc.render.compositor_device = 'CPU'
    sc.view_settings.view_transform, sc.view_settings.look, sc.view_settings.exposure = 'AgX', 'AgX - Medium High Contrast', exposure
    sc.render.resolution_x, sc.render.resolution_y = width, round(width * ratio)
    sc.render.filepath = out
    bpy.ops.render.render(write_still=True)
