"""Pictures with more than one board. usage: cad run family.py <folder with the four boards> <family|stack> <width> <samples> <out.png>"""
import math
import os
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402
from scene import MM, material  # noqa: E402

root, what, width, samples, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
THICK = {'fc': 1.0, 'esc': 1.6, 'gps': 1.0, 'flow': 1.0}
STANDOFF = 12.0                                            # mm between ESC and FC, handover to the mechanics


def lay(name, x, y, turn):
    """A board on the table, resting on its lowest part."""
    old = set(bpy.data.objects)
    base = scene.build('%s/%s' % (root, name), THICK[name])
    low = min((o.matrix_world @ Vector(c)).z for o in set(bpy.data.objects) - old if o.type == 'MESH' for c in o.bound_box)
    base.location, base.rotation_euler.z = Vector((x, y, 0)) * MM - Vector((0, 0, low)), math.radians(turn)


def solid(kind, mat, at, size, turn=0., sides=48):
    if kind == 'box':
        bpy.ops.mesh.primitive_cube_add(size=1)
    elif kind == 'ball':
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.5, segments=32, ring_count=16)
    else:
        bpy.ops.mesh.primitive_cylinder_add(radius=.5, depth=1, vertices=sides)
    o = bpy.context.object
    o.location, o.scale, o.rotation_euler.z = Vector(at) * MM, Vector(size) * MM, math.radians(turn)
    if kind != 'ball':
        bevel = o.modifiers.new('edge', 'BEVEL')
        bevel.width, bevel.segments, bevel.limit_method = .18, 2, 'ANGLE'
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bevel.width = .18 * MM
    if kind == 'ball' or sides > 12 and kind != 'box':
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
    o.data.materials.append(mat)
    return o


def wire(points, diameter, mat):
    """Smooth cable through the points."""
    curve = bpy.data.curves.new('wire', 'CURVE')
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution, curve.resolution_u, curve.use_fill_caps = '3D', diameter / 2 * MM, 6, 24, True
    spline = curve.splines.new('NURBS')
    spline.points.add(len(points) - 1)
    for p, c in zip(spline.points, points):
        p.co = (*(Vector(c) * MM), 1)
    spline.order_u, spline.use_endpoint_u = 4, True
    curve.materials.append(mat)
    bpy.context.scene.collection.objects.link(bpy.data.objects.new('wire', curve))


def stack():
    """ESC and FC as they are mounted: standoffs, grommets, cable pin 1 to pin 1, battery leads as the handover asks."""
    scene.build(root + '/esc', THICK['esc'])
    fc, top = scene.build(root + '/fc', THICK['fc']), THICK['esc']
    deck = top + STANDOFF
    fc.location.z = deck * MM
    nylon, rubber, shell = material('nylon', (.022, .022, .024), rough=.42), material('silicone', (.30, .035, .03), rough=.55), material('plug', (.70, .655, .54), rough=.42)
    for x in (-15.25, 15.25):
        for y in (-15.25, 15.25):
            solid('hex', nylon, (x, y, top + (STANDOFF - 1.4) / 2), (5.8, 5.8, STANDOFF - 1.4), 30, 6)
            solid('tube', nylon, (x, y, deck), (2.9, 2.9, 8))
            solid('tube', rubber, (x, y, deck - .7), (6.6, 6.6, 1.3))
            solid('tube', rubber, (x, y, deck + 1.7), (6.6, 6.6, 1.3))
            solid('tube', nylon, (x, y, deck + 3.2), (5.4, 5.4, 1.7))
            solid('hex', nylon, (x, y, -1.2), (5.8, 5.8, 2.3), 30, 6)
    colours = [(.55, .012, .012), (.012, .012, .013), (.62, .60, .55), (.60, .42, .02), (.02, .09, .42), (.02, .22, .06), (.50, .16, .02), (.22, .03, .28)]
    z1, z2 = top + 1.55, deck + THICK['fc'] + 1.55
    solid('box', shell, (24.2, 7.35, z1), (3.4, 9.8, 2.1))
    solid('box', shell, (-5.9, 25.2, z2), (9.8, 3.4, 2.1))
    for i, colour in enumerate(colours):
        a = math.radians(45 * i + 100)
        ring = lambda x, y, z, turn, r=1.15: (x + r * math.cos(a + turn) * .8, y + r * math.cos(a + turn) * -.6, z + r * math.sin(a + turn))
        v, u = 3.85 + i, -2.4 - i
        wire([(25.4, v, z1), (27.6, v, z1), (30.5, v * .6 + 3.6, z1 + .3), ring(34.5, 12, 6.2, 0), ring(34.5, 20, 9, .5), ring(28, 30, 12, 1.0), ring(14, 35.5, 14.5, 1.6), (u * .8 + 1.5, 33.5, z2 + .2), (u, 29.5, z2), (u, 26.4, z2)],
             .82, material('wire%d' % i, colour, rough=.38))
    red, black, tin = material('lead+', (.50, .01, .01), rough=.36), material('lead-', (.012, .012, .013), rough=.36), material('solder', scene.TIN, metal=1, rough=.2)
    turnings = lambda phase: [(35 + 2.0 * k, -6 + 1.5 * math.cos(k * .62 + phase), -1.2 + 1.5 * math.sin(k * .62 + phase)) for k in range(0, 40)]
    # BAT- on the top, BAT+ on the bottom, one above the other
    wire([(19.4, 0, -1.55), (22.5, 0, -1.55), (26.5, -1.2, -1.5), (31, -3.6, -1.0), *turnings(0)], 2.9, red)
    wire([(19.4, -3.45, top + 1.55), (22.5, -3.45, top + 1.55), (26.5, -4.6, top + .9), (31, -7.4, -.6), *turnings(math.pi)], 2.9, black)
    for v, z in ((0, -.3), (-3.45, top + .3)):
        solid('ball', tin, (20.2, v, z), (3.0, 5.6, 2.2))


bpy.ops.wm.read_factory_settings(use_empty=True)
if what == 'family':
    for place in (('gps', -58, 9, 10), ('fc', 0, 0, 0), ('esc', 57, 4, -9), ('flow', 27, -39, 14)):
        lay(*place)
    scene.studio((-.10, -1, 1.02), (0, -.006, .002), .0455, 0., width, .5, samples, out, lens=90, stop=90)
else:
    stack()
    scene.studio((.95, .62, .62), (.007, .005, .004), .037, scene.lowest(), width, .75, samples, out, lens=90, stop=70)
