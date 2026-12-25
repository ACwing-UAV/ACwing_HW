"""usage: cad run shot.py <view> <width> <samples> <out>"""
import bpy, math, sys
from mathutils import Vector
view, W, S, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
bpy.ops.wm.open_mainfile(filepath='/tmp/fb/rn/scene.blend'); sc = bpy.context.scene
C = Vector((.150, -.100, .001)); bottom = view.startswith('bottom')
V = dict(hero=((-.62, -1, .80), 100, .219, (0, 0, 0), .72, 40), top=((0, -.0001, 1), 100, .178, (0, 0, 0), 1.0, 0), bottom=((.45, -1, 1.0), 100, .219, (0, 0, 0), .72, 40),
         macro=((-.15, -1, .62), 100, .100, (.004, -.002, .001), .66, 25), sensors=((-.9, -1, .75), 100, .085, (-.0165, -.012, 0), .66, 25), power=((-1, .55, .62), 100, .098, (-.012, .012, .001), .66, 25))
d, lens, dist, off, ratio, stop = V[view]
if bottom:                                              # turn the board over about the front-rear axis
    piv = bpy.data.objects.new('piv', None); piv.location = C - Vector((0, 0, .0005)); sc.collection.objects.link(piv); bpy.context.view_layer.update()
    for o in [o for o in sc.objects if o.parent is None and o is not piv]: w = o.matrix_world.copy(); o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted(); o.matrix_world = w
    piv.rotation_euler.y = math.pi; bpy.context.view_layer.update()
aim = bpy.data.objects.new('aim', None); aim.location = C + Vector(off); sc.collection.objects.link(aim)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.lens = lens; cam.location = aim.location + dist * Vector(d).normalized(); cam.data.clip_start = .001
if view != 'top': cam.constraints.new('TRACK_TO').target = aim
else: cam.rotation_euler = (0, 0, 0); cam.location = aim.location + Vector((0, 0, dist))
if stop: cam.data.dof.use_dof = True; cam.data.dof.focus_object = aim; cam.data.dof.aperture_fstop = stop
sc.camera = cam
zs = [(o.matrix_world @ Vector(c)).z for o in sc.objects if o.type == 'MESH' for c in o.bound_box]; floor = min(zs)
mat = bpy.data.materials.new('floor'); mat.use_nodes = True; p = mat.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (.03, .033, .04, 1); p.inputs['Roughness'].default_value = .38
bpy.ops.mesh.primitive_plane_add(size=6, location=(C.x, C.y, floor)); bpy.context.object.data.materials.append(mat)
def area(n, dr, w, size, r=.32, col=(1, 1, 1)):
    l = bpy.data.objects.new(n, bpy.data.lights.new(n, 'AREA')); l.data.energy = w; l.data.size = size; l.data.color = col; l.location = C + r * Vector(dr).normalized(); l.constraints.new('TRACK_TO').target = aim; sc.collection.objects.link(l)
az = math.atan2(d[1], d[0]); P = lambda a, e: (math.cos(az + math.radians(a)) * math.cos(math.radians(e)), math.sin(az + math.radians(a)) * math.cos(math.radians(e)), math.sin(math.radians(e)))
if view == 'top': area('key', (-1, .8, .62), 2.6, .20); area('fill', (1, .3, .6), 1.0, .3, col=(.9, .95, 1)); area('low', (.2, -1, .6), .8, .3)
else: area('key', P(-78, 48), 2.6, .16); area('fill', P(62, 38), .8, .3, col=(.88, .94, 1)); area('rim', P(150, 28), 1.1, .10, col=(1, .95, .88)); area('front', P(8, 60), .5, .2)
sc.world = bpy.data.worlds.new('w'); b = sc.world.node_tree.nodes['Background']; b.inputs['Color'].default_value = (.5, .56, .65, 1); b.inputs['Strength'].default_value = .16
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = S; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 12; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .02
sc.render.compositor_device = 'CPU'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.view_settings.exposure = -.15; sc.render.resolution_x = W; sc.render.resolution_y = int(W * ratio); sc.render.filepath = out; bpy.ops.render.render(write_still=True)
