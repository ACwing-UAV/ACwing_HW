"""Picture of placement.json, both sides seen from their own side, and wire length against the 55 mm board. usage: view_place.py <png>"""
import json, sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
import design as d
from geom import pads, court
def wl(f):
    n = {}
    for r, p in json.load(open(f)).items():
        for m, a, b, *_ in pads(r, p):
            t = d.PARTS[r]['pins'].get(m)
            if t not in ('GND', '3V3_D', '+5V', None): n.setdefault(t, []).append((a, b))
    return round(sum(max(x for x, _ in q) - min(x for x, _ in q) + max(y for _, y in q) - min(y for _, y in q) for q in n.values()))
print('wire length', wl('placement.json'), '| 55 mm board', wl('../../05 - FC_B_KiCadProj/generator/placement.json'))
pos = json.load(open('placement.json')); fig, ax = plt.subplots(1, 2, figsize=(22, 11.4))
for A, s in zip(ax, 'TB'):
    A.add_patch(FancyBboxPatch((-20, -20), 40, 40, boxstyle='round,pad=3', fc='#eef2fb', ec='#1f3fa8', lw=2)); A.set_xlim((-24, 24) if s == 'T' else (24, -24)); A.set_ylim(-24, 24); A.set_aspect('equal'); A.set_title('Top' if s == 'T' else 'Bottom')
    for r, p in pos.items():
        if r[0] == 'H': A.add_patch(Circle(p[:2], 3.4, fc='#ddd', ec='#888')); A.add_patch(Circle(p[:2], 2, fc='white', ec='#555')); continue
        if p[3] != s: continue
        c = court(r, p); col = '#f3d08a' if r[0] == 'J' else '#9cc1ea' if r[0] == 'U' else '#d9a5e0' if r[0] in 'LDQ' else '#cfe5cf'
        A.add_patch(Rectangle(c[:2], c[2] - c[0], c[3] - c[1], fc=col, ec='k', lw=.5)); A.text((c[0] + c[2]) / 2, (c[1] + c[3]) / 2, r, ha='center', va='center', fontsize=6.5)
        for q in pads(r, p): A.add_patch(Rectangle((q[1] - q[3] / 2, q[2] - q[4] / 2), q[3], q[4], fc='#c33', alpha=.45))
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=80)
