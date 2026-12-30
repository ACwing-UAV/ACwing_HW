"""Creates the board (outline, rules, net classes) with the stack-up of GPS rev B, imports the netlist and applies placement.json.

usage: cad run build_board.py <project dir> <GPS rev A/B project dir> <netlist>
"""
import json, os, re, sys
from copy import deepcopy
from design import HALF, RADIUS
OUT, REVA, NET = sys.argv[1:4]
B = os.path.join(OUT, 'ACwing_GPS_C.kicad_pcb')
t = open(os.path.join(REVA, 'ACwing_GPS_B.kicad_pcb')).read()
head = t[:t.index('\n\t(footprint ')]
head = re.sub(r'aux_axis_origin [^)]*', 'aux_axis_origin %g %g' % (150 - HALF, 100 + HALF) + '', head); head = re.sub(r'grid_origin [^)]*', 'grid_origin %g %g' % (150 - HALF, 100 + HALF) + '', head)

H, r, X0, Y0 = HALF, RADIUS, 150, 100
k = r * (1 - 2 ** -.5)
line = lambda a, b: '\n\t(gr_line (start %g %g) (end %g %g) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))' % (*a, *b)
arc = lambda a, m, b: '\n\t(gr_arc (start %.4f %.4f) (mid %.4f %.4f) (end %.4f %.4f) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))' % (*a, *m, *b)
l, R_, T, Bt = X0 - H, X0 + H, Y0 - H, Y0 + H
edge = (line((l + r, T), (R_ - r, T)) + arc((R_ - r, T), (R_ - k, T + k), (R_, T + r)) + line((R_, T + r), (R_, Bt - r)) + arc((R_, Bt - r), (R_ - k, Bt - k), (R_ - r, Bt))
        + line((R_ - r, Bt), (l + r, Bt)) + arc((l + r, Bt), (l + k, Bt - k), (l, Bt - r)) + line((l, Bt - r), (l, T + r)) + arc((l, T + r), (l + k, T + k), (l + r, T)))
open(B, 'w').write(head + edge + '\n)\n')

pro = json.load(open(os.path.join(REVA, 'ACwing_GPS_B.kicad_pro')))
pro['meta']['filename'] = 'ACwing_GPS_C.kicad_pro'
base = {c['name']: c for c in pro['net_settings']['classes']}
def cls(name, prio, **kw):
    c = dict(base['Default'], name=name, priority=prio); c.update(kw); return c
pro['net_settings']['classes'] = [dict(base['Default'], clearance=0.15, track_width=0.15, via_diameter=0.45, via_drill=0.2), cls('Power', 0, clearance=0.15, track_width=0.3, via_diameter=0.45, via_drill=0.2), cls('RF', 1, clearance=0.15, track_width=1.0, via_diameter=0.45, via_drill=0.2)]
P = [('Power', n) for n in ('GND', '3V3')] + [('RF', n) for n in ('RF_*', 'LNA_*')]
pro['net_settings']['netclass_patterns'] = [{'netclass': c, 'pattern': n} for c, n in P]
pro['board']['design_settings']['rules'].update(min_clearance=0.11, min_track_width=0.13, min_via_diameter=0.45, min_via_annular_width=0.1, min_through_hole_diameter=0.2, min_hole_clearance=0.2, min_copper_edge_clearance=0.3, min_resolved_spokes=1, solder_mask_to_copper_clearance=0.0)
pro['net_settings']['netclass_assignments'] = {}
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
