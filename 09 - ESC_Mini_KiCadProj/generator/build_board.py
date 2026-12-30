"""Creates the board (outline, stack-up, rules, net classes), imports the netlist and applies placement.json.

usage: cad run build_board.py <project dir> <rev A project dir> <netlist>
"""
import json, os, re, sys
from copy import deepcopy
OUT, FCB, NET = sys.argv[1:4]
B = os.path.join(OUT, 'ACwing_ESC_Mini_A.kicad_pcb')
t = open(os.path.join(FCB, 'ACwing_FC_B.kicad_pcb')).read()
head = t[:t.index('\n\t(footprint ')]
head = re.sub(r'aux_axis_origin [^)]*', 'aux_axis_origin 127 120', head); head = re.sub(r'grid_origin [^)]*', 'grid_origin 127 120', head)
head = head.replace('(6 "In2.Cu" signal)', '(6 "In2.Cu" signal)\n\t\t(8 "In3.Cu" signal)\n\t\t(10 "In4.Cu" signal)\n\t\t(12 "In5.Cu" signal)\n\t\t(14 "In6.Cu" signal)')
CU = lambda n: '\t\t\t(layer "%s"\n\t\t\t\t(type "copper")\n\t\t\t\t(thickness %g)\n\t\t\t)\n' % (n, .07 if n[:2] == 'In' else .035)
DI = lambda n, kind, t, m: '\t\t\t(layer "dielectric %d"\n\t\t\t\t(type "%s")\n\t\t\t\t(thickness %g)\n\t\t\t\t(material "%s")\n\t\t\t\t(epsilon_r 4.4)\n\t\t\t\t(loss_tangent 0.02)\n\t\t\t)\n' % (n, kind, t, m)
a, z = head.index('\t\t\t(layer "F.Cu"'), head.index('\t\t\t(layer "B.Mask"')      # 8 layers, 1 oz outside, 2 oz inside, 1.6 mm: to be confirmed by PCBWay
head = head[:a] + CU('F.Cu') + DI(1, 'prepreg', .12, '2116') + CU('In1.Cu') + DI(2, 'core', .15, 'FR4') + CU('In2.Cu') + DI(3, 'prepreg', .185, '2 x 1080') + CU('In3.Cu') + DI(4, 'core', .15, 'FR4') + CU('In4.Cu') + DI(5, 'prepreg', .185, '2 x 1080') + CU('In5.Cu') + DI(6, 'core', .15, 'FR4') + CU('In6.Cu') + DI(7, 'prepreg', .12, '2116') + CU('B.Cu') + head[z:]
head = re.sub(r'(\(general\s*\(thickness )[^)]*', r'\g<1>1.6', head)
X0, Y0 = 150, 100; OUTL = [(-18, -20), (18, -20), (23, -15), (23, 15), (18, 20), (-18, 20), (-23, 15), (-23, -15)]
line = lambda a, b: '\n\t(gr_line (start %g %g) (end %g %g) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))' % (X0 + a[0], Y0 - a[1], X0 + b[0], Y0 - b[1])
edge = ''.join(line(a, b) for a, b in zip(OUTL, OUTL[1:] + OUTL[:1]))
open(B, 'w').write(head + edge + '\n)\n')

pro = json.load(open(os.path.join(FCB, 'ACwing_FC_B.kicad_pro')))
pro['meta']['filename'] = 'ACwing_ESC_Mini_A.kicad_pro'
base = {c['name']: c for c in pro['net_settings']['classes']}
def cls(name, prio, **kw):
    c = dict(base['Default'], name=name, priority=prio); c.update(kw); return c
pro['net_settings']['classes'] = [dict(base['Default'], track_width=0.13), cls('Power', 0, clearance=0.15, track_width=0.4), cls('Phase', 1, clearance=0.15, track_width=0.25), cls('Gate', 2, clearance=0.15, track_width=0.25)]
P = [('Power', n) for n in ('GND', 'VBAT', 'VBAT_*', 'SW_*')] + [('Phase', 'M?%s' % x) for x in 'ABC'] + [('Gate', n) for n in ('GH*', 'GL*', 'DH*', 'DL*', 'BS*', 'V10', 'CB_*')]
pro['net_settings']['netclass_patterns'] = [{'netclass': c, 'pattern': n} for c, n in P]
pro['net_settings']['netclass_assignments'] = {}
pro['board']['design_settings']['rules']['min_resolved_spokes'] = 1                       # every small ground pad has its own track and via as well
pro['board']['design_settings']['rules']['min_hole_clearance'] = 0.2                    # PCBWay: 9 mil round a hole on the inner layers of an 8-layer board, 8 mil = 0.2 mm is the medium class
open(B.replace('.kicad_pcb', '.kicad_dru'), 'w').write('(version 1)\n(rule "inner layers 2 oz: gap" (layer inner) (constraint clearance (min 0.2mm)))\n(rule "inner layers 2 oz: track" (layer inner) (constraint track_width (min 0.15mm)))\n')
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
