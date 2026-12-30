"""Creates the board (outline, stack-up, rules, net classes), imports the netlist and applies placement.json.

usage: cad run build_board.py <project dir> <rev A project dir> <netlist>
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from size import E
from copy import deepcopy
OUT, REVA, NET = sys.argv[1:4]
B = os.path.join(OUT, 'ACwing_FC_Mini_A.kicad_pcb')
t = open(os.path.join(REVA, 'ACwing_FC_A.kicad_pcb')).read()
head = t[:t.index('\n\t(footprint ')]
head = re.sub(r'aux_axis_origin [^)]*', 'aux_axis_origin %g %g' % (150 - E, 100 + E) + '', head); head = re.sub(r'grid_origin [^)]*', 'grid_origin %g %g' % (150 - E, 100 + E) + '', head)
head = head.replace('../00 - Docs/00 - FC_Docs/', '')
H, r, X0, Y0 = E, 3.5, 150, 100
k = r * (1 - 2 ** -.5)
line = lambda a, b: '\n\t(gr_line (start %g %g) (end %g %g) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))' % (*a, *b)
arc = lambda a, m, b: '\n\t(gr_arc (start %.4f %.4f) (mid %.4f %.4f) (end %.4f %.4f) (stroke (width 0.1) (type solid)) (layer "Edge.Cuts"))' % (*a, *m, *b)
l, R_, T, Bt = X0 - H, X0 + H, Y0 - H, Y0 + H
edge = (line((l + r, T), (R_ - r, T)) + arc((R_ - r, T), (R_ - k, T + k), (R_, T + r)) + line((R_, T + r), (R_, Bt - r)) + arc((R_, Bt - r), (R_ - k, Bt - k), (R_ - r, Bt))
        + line((R_ - r, Bt), (l + r, Bt)) + arc((l + r, Bt), (l + k, Bt - k), (l, Bt - r)) + line((l, Bt - r), (l, T + r)) + arc((l, T + r), (l + k, T + k), (l + r, T)))
open(B, 'w').write(head + edge + '\n)\n')

pro = json.load(open(os.path.join(REVA, 'ACwing_FC_A.kicad_pro')))
pro['meta']['filename'] = 'ACwing_FC_Mini_A.kicad_pro'
base = {c['name']: c for c in pro['net_settings']['classes']}
def cls(name, prio, **kw):
    c = dict(base['Default'], name=name, priority=prio); c.update(kw); return c
pro['net_settings']['classes'] = [dict(base['Default'], track_width=0.12), cls('HV', 0, clearance=0.2, track_width=0.4), cls('Power', 1, track_width=0.3),
                                  cls('USB', 2, clearance=0.15, track_width=0.2, diff_pair_width=0.2, diff_pair_gap=0.15), cls('Sensor', 3, clearance=0.11, track_width=0.12)]
P = [('HV', n) for n in ('VBAT', 'VBAT_IN', 'VBAT_F', 'VBAT_SW', 'VBAT_DMP', 'BUCK_LX', 'BUCK_BOOT', 'BUCK_VCC')] + [('Power', n) for n in ('GND', '+5V', '5V_BUCK', '3V3_D', 'VBUS', 'B33_SW', 'QW?_3V3', 'RC_5V', 'AUX_5V')]
P += [('USB', n) for n in ('USB_DP', 'USB_DM', 'USB_C_DP', 'USB_C_DM')] + [('Sensor', n) for n in ('IMU1_*', 'IMU2_*', 'SENS_*', 'MAG_C1')]
pro['net_settings']['netclass_patterns'] = [{'netclass': c, 'pattern': n} for c, n in P]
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
