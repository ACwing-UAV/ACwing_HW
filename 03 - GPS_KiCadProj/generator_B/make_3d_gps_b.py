# ACwing GPS rev B: STEP models of the parts missing from the KiCad library (cadquery, colours in the STEP).
#   python3 make_3d_gps_b.py <project dir>/3d
# KiCad model frame: origin = footprint origin, X right, Y up (footprint -Y), Z up from the board surface.
import sys, os
import cadquery as cq

OUT = sys.argv[1]
def C(r, g, b): return cq.Color(r, g, b)
METAL, GOLD, PCB = C(.78, .78, .80), C(.85, .68, .25), C(.10, .30, .15)
def box(x, y, z, cx=0, cy=0, z0=0):
    return cq.Workplane('XY').box(x, y, z, centered=(True, True, False)).translate((cx, cy, z0))
def save(name, parts):
    a = cq.Assembly(name=name)
    for shape, col, nm in parts:
        a.add(shape, name=nm, color=col)
    a.save(os.path.join(OUT, name + '.step'), 'STEP')
    print('saved', name)

# ---- Teseo LCC-18: 9.7 x 10.1 mm, module PCB 0.8 mm + shield can, castellated pads (pin 1 top-left), height 2.4 mm
parts = [(box(9.7, 10.1, 0.8), PCB, 'pcb'),
         (box(9.3, 9.7, 1.6, 0, 0, 0.8).edges('|Z').fillet(0.2), METAL, 'shield'),
         (cq.Workplane('XY').circle(0.3).extrude(0.05).translate((-3.9, 4.2, 2.4)), C(.25, .25, .25), 'pin1')]
for k in range(9):
    y = 4.4 - 1.1 * k
    w = 0.7 if k in (0, 8) else 0.8
    parts.append((box(0.6, w, 0.8, -4.6, y, 0), GOLD, 'L%d' % k))
    parts.append((box(0.6, w, 0.8, 4.6, y, 0), GOLD, 'R%d' % k))
save('ST_Teseo_LCC-18', parts)

# ---- 18 x 18 x 4 mm ceramic patch, silver electrode with two truncated corners (RHCP), feed pin at (0, +2.0)
FEED = 2.0
ceramic = box(18, 18, 4).edges('|Z').fillet(0.3)
el = (cq.Workplane('XY').polyline([(-7.2, -6.2), (-6.2, -7.2), (7.2, -7.2), (7.2, 6.2), (6.2, 7.2), (-7.2, 7.2)]).close()
      .extrude(0.03).translate((0, 0, 4.0)))
pin = cq.Workplane('XY').circle(0.45).extrude(5.8).translate((0, FEED, -1.8))
dot = cq.Workplane('XY').circle(0.7).extrude(0.06).translate((0, FEED, 4.0))
save('Patch_18x18x4_Pin', [(ceramic, C(.86, .80, .66), 'ceramic'), (el, C(.86, .86, .88), 'electrode'),
                           (pin, METAL, 'feed_pin'), (dot, METAL, 'feed_solder')])
