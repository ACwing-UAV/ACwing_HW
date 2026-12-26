"""Creates the board (outline, stack-up, rules, net classes), imports the netlist and applies placement.json.

usage: cad run build_board.py <project dir> <rev A project dir> <netlist>
"""
import json, os, re, sys
from copy import deepcopy
OUT, FCB, NET = sys.argv[1:4]
B = os.path.join(OUT, 'ACwing_ESC4in1_A.kicad_pcb')
t = open(os.path.join(FCB, 'ACwing_FC_B.kicad_pcb')).read()
head = t[:t.index('\n\t(footprint ')]
head = re.sub(r'aux_axis_origin [^)]*', 'aux_axis_origin 122.5 127.5', head); head = re.sub(r'grid_origin [^)]*', 'grid_origin 122.5 127.5', head)
head = head.replace('(6 "In2.Cu" signal)', '(6 "In2.Cu" signal)\n\t\t(8 "In3.Cu" signal)\n\t\t(10 "In4.Cu" signal)')
CU = lambda n: '\t\t\t(layer "%s"\n\t\t\t\t(type "copper")\n\t\t\t\t(thickness 0.035)\n\t\t\t)\n' % n
DI = lambda n, kind, t, m: '\t\t\t(layer "dielectric %d"\n\t\t\t\t(type "%s")\n\t\t\t\t(thickness %g)\n\t\t\t\t(material "%s")\n\t\t\t\t(epsilon_r 4.4)\n\t\t\t\t(loss_tangent 0.02)\n\t\t\t)\n' % (n, kind, t, m)
a, z = head.index('\t\t\t(layer "F.Cu"'), head.index('\t\t\t(layer "B.Mask"')      # 6 layers, 1 oz, 1.0 mm: to be confirmed by PCBWay
head = head[:a] + CU('F.Cu') + DI(1, 'prepreg', .11, '2116') + CU('In1.Cu') + DI(2, 'core', .2, 'FR4') + CU('In2.Cu') + DI(3, 'prepreg', .15, '2116') + CU('In3.Cu') + DI(4, 'core', .2, 'FR4') + CU('In4.Cu') + DI(5, 'prepreg', .11, '2116') + CU('B.Cu') + head[z:]
H, r, X0, Y0 = 27.5, 3.5, 150, 100
k = r * (1 - 2 ** -.5)
line = lambda a, b: '\n\t(gr_line (start %g %g) (end %g %g) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))' % (*a, *b)
arc = lambda a, m, b: '\n\t(gr_arc (start %.4f %.4f) (mid %.4f %.4f) (end %.4f %.4f) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))' % (*a, *m, *b)
l, R_, T, Bt = X0 - H, X0 + H, Y0 - H, Y0 + H
edge = (line((l + r, T), (R_ - r, T)) + arc((R_ - r, T), (R_ - k, T + k), (R_, T + r)) + line((R_, T + r), (R_, Bt - r)) + arc((R_, Bt - r), (R_ - k, Bt - k), (R_ - r, Bt))
        + line((R_ - r, Bt), (l + r, Bt)) + arc((l + r, Bt), (l + k, Bt - k), (l, Bt - r)) + line((l, Bt - r), (l, T + r)) + arc((l, T + r), (l + k, T + k), (l + r, T)))
open(B, 'w').write(head + edge + '\n)\n')

pro = json.load(open(os.path.join(FCB, 'ACwing_FC_B.kicad_pro')))
pro['meta']['filename'] = 'ACwing_ESC4in1_A.kicad_pro'
base = {c['name']: c for c in pro['net_settings']['classes']}
def cls(name, prio, **kw):
    c = dict(base['Default'], name=name, priority=prio); c.update(kw); return c
pro['net_settings']['classes'] = [dict(base['Default'], track_width=0.13), cls('Power', 0, clearance=0.13, track_width=0.4), cls('Phase', 1, clearance=0.13, track_width=0.25), cls('Gate', 2, clearance=0.13, track_width=0.25)]
P = [('Power', n) for n in ('GND', 'VBAT', 'VBAT_*', 'BUCK_LX')] + [('Phase', 'M?%s' % x) for x in 'ABC'] + [('Gate', n) for n in ('GH*', 'GL*', 'BOOT*', 'VG?', '3V3')]
pro['net_settings']['netclass_patterns'] = [{'netclass': c, 'pattern': n} for c, n in P]
pro['net_settings']['netclass_assignments'] = {}
pro['board']['design_settings']['rules']['min_resolved_spokes'] = 1                       # every small ground pad has its own track and via as well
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
