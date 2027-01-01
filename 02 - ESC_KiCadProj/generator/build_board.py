"""Creates the board (outline, stack-up, rules, net classes), imports the netlist and applies placement.json.

usage: cad run build_board.py <project dir> <rev A project dir> <netlist>
"""
import json, os, re, sys
from copy import deepcopy
OUT, FCB, NET = sys.argv[1:4]
B = os.path.join(OUT, 'ACwing_ESC.kicad_pcb')
t = open(os.path.join(FCB, 'ACwing_FC_B.kicad_pcb')).read()
head = t[:t.index('\n\t(footprint ')]
head = re.sub(r'aux_axis_origin [^)]*', 'aux_axis_origin 127 122', head); head = re.sub(r'grid_origin [^)]*', 'grid_origin 127 122', head)
head = head.replace('(6 "In2.Cu" signal)', '(6 "In2.Cu" signal)\n\t\t(8 "In3.Cu" signal)\n\t\t(10 "In4.Cu" signal)')
CU = lambda n: '\t\t\t(layer "%s"\n\t\t\t\t(type "copper")\n\t\t\t\t(thickness %g)\n\t\t\t)\n' % (n, .061 if n[:2] == 'In' else .07)
DI = lambda n, kind, t, m: '\t\t\t(layer "dielectric %d"\n\t\t\t\t(type "%s")\n\t\t\t\t(thickness %g)\n\t\t\t\t(material "%s")\n\t\t\t\t(epsilon_r 4.4)\n\t\t\t\t(loss_tangent 0.02)\n\t\t\t)\n' % (n, kind, t, m)
a, z = head.index('\t\t\t(layer "F.Cu"'), head.index('\t\t\t(layer "B.Mask"')      # 6 layers, 2 oz outside and inside, 1.6 mm: JLCPCB must confirm it
head = head[:a] + CU('F.Cu') + DI(1, 'prepreg', .1375, '2 x 1080') + CU('In1.Cu') + DI(2, 'core', .35, 'FR4') + CU('In2.Cu') + DI(3, 'prepreg', .325, '1080 + 7628 + 1080') + CU('In3.Cu') + DI(4, 'core', .35, 'FR4') + CU('In4.Cu') + DI(5, 'prepreg', .1375, '2 x 1080') + CU('B.Cu') + head[z:]
head = re.sub(r'(\(general\s*\(thickness )[^)]*', r'\g<1>1.6', head)
X0, Y0, HX, HY, R_ = 150, 100, 23, 22, 3.5; K_ = R_ * (1 - 2 ** -.5)                      # 46 x 44 mm, corner radius as on the FC
line = lambda a, b: '\n\t(gr_line (start %g %g) (end %g %g) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))' % (X0 + a[0], Y0 - a[1], X0 + b[0], Y0 - b[1])
arc = lambda a, m, b: '\n\t(gr_arc (start %.4f %.4f) (mid %.4f %.4f) (end %.4f %.4f) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))' % (X0 + a[0], Y0 - a[1], X0 + m[0], Y0 - m[1], X0 + b[0], Y0 - b[1])
edge = ''.join(line((-HX + R_, s * HY), (HX - R_, s * HY)) + line((s * HX, -HY + R_), (s * HX, HY - R_)) for s in (1, -1))
for a, b in ((1, 1), (-1, -1)):                                                             # clockwise on the board file for both diagonals
    edge += arc((a * (HX - R_), b * HY), (a * (HX - K_), b * (HY - K_)), (a * HX, b * (HY - R_)))
for a, b in ((-1, 1), (1, -1)): edge += arc((a * HX, b * (HY - R_)), (a * (HX - K_), b * (HY - K_)), (a * (HX - R_), b * HY))
open(B, 'w').write(head + edge + '\n)\n')

pro = json.load(open(os.path.join(FCB, 'ACwing_FC_B.kicad_pro')))
pro['meta']['filename'] = 'ACwing_ESC.kicad_pro'
base = {c['name']: c for c in pro['net_settings']['classes']}
def cls(name, prio, **kw):
    c = dict(base['Default'], name=name, priority=prio); c.update(kw); return c
pro['net_settings']['classes'] = [dict(base['Default'], track_width=0.15, clearance=0.15), cls('Power', 0, clearance=0.15, track_width=0.4), cls('Phase', 1, clearance=0.15, track_width=0.25), cls('Gate', 2, clearance=0.15, track_width=0.25)]
P = [('Power', n) for n in ('VBAT', 'VBAT_*', 'SW_*')] + [('Phase', 'M?%s' % x) for x in 'ABC'] + [('Gate', n) for n in ('GH*', 'GL*', 'DH*', 'DL*', 'BS*', 'CB_*')]
pro['net_settings']['netclass_patterns'] = [{'netclass': c, 'pattern': n} for c, n in P]
pro['net_settings']['netclass_assignments'] = {}
pro['board']['design_settings']['rules']['min_resolved_spokes'] = 1                       # every small ground pad has its own track and via as well
pro['board']['design_settings']['rules']['min_through_hole_diameter'] = 0.3; pro['board']['design_settings']['rules']['min_via_annular_width'] = 0.075; pro['board']['design_settings']['rules']['min_hole_to_hole'] = 0.2; pro['board']['design_settings']['rules']['min_hole_clearance'] = 0.2                    # JLCPCB: 0.20 mm round a via hole on the inner layers and to outer tracks
open(B.replace('.kicad_pcb', '.kicad_dru'), 'w').write('(version 1)\n(rule "inner layers 2 oz: gap" (layer inner) (constraint clearance (min 0.2mm)))\n(rule "inner layers 2 oz: track" (layer inner) (constraint track_width (min 0.16mm)))\n(rule "outer layers 2 oz: gap" (layer outer) (constraint clearance (min 0.15mm)))\n(rule "outer layers 2 oz: track" (layer outer) (constraint track_width (min 0.15mm)))\n')
for key in ('sheets', 'boards'): pro.pop(key, None)
json.dump(pro, open(B.replace('.kicad_pcb', '.kicad_pro'), 'w'), indent=2)

from cad import kicad_pcb
from kicode.board_types import Zone
from kicode.geometry import Angle, Vector2
with kicad_pcb.edit(B) as b:
    print(b.import_netlist(NET))
pos = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json')))
with kicad_pcb.edit(B) as b:
    fps = {f.reference_field.text.value: f for f in b.get_footprints()}
    back = [fps[r] for r, p in pos.items() if p[3] == 'B']
    b.flip_items(back)
with kicad_pcb.edit(B) as b:
    fps = {f.reference_field.text.value: f for f in b.get_footprints()}
    for r, (u, v, rot, side) in pos.items():
        f = fps[r]; zones = [i for i in f.definition.items if isinstance(i, Zone)]; ol = [deepcopy(z.proto.outline) for z in zones]
        f.position = Vector2.from_xy_mm(150 + u, 100 - v); f.orientation = Angle.from_degrees(rot)
        for z, o in zip(zones, ol): z.proto.outline.CopyFrom(o)
        f.reference_field.visible = False; f.value_field.visible = False
    b.update_items(list(fps.values()))
