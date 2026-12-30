"""Quick picture of the placement. usage: view.py out.png"""
import json, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import design as d
from geom import court, pads
pos = json.load(open('placement.json')); fig, ax = plt.subplots(1, 2, figsize=(22, 11.3))
for a, s in zip(ax, 'TB'):
    a.add_patch(Rectangle((-27.5, -27.5), 55, 55, fc='#20407a'))
    for r, p in pos.items():
        if r[0] == 'H': a.add_patch(Circle(p[:2], 2, fc='w')); a.add_patch(Circle(p[:2], 3.9, fc='none', ec='w', ls=':')); continue
        if p[3] != s: continue
        x0, y0, x1, y1 = court(r, p); a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='#00000040', ec='w', lw=.6))
        for k, u, v, w, h, _ in pads(r, p): a.add_patch(Rectangle((u - w / 2, v - h / 2), w, h, fc='#d9a441'))
        a.text((x0 + x1) / 2, (y0 + y1) / 2, r, color='w', ha='center', va='center', fontsize=6.5 if r[0] in 'RC' else 9)
    a.set_xlim((-28, 28) if s == 'T' else (28, -28)); a.set_ylim(-28, 28); a.set_aspect('equal'); a.axis('off')
fig.tight_layout(); fig.savefig(sys.argv[1], dpi=75)
