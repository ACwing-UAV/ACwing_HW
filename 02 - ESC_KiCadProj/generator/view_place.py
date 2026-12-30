"""Picture of placement.json: view_place.py <png>"""
import json, sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon, Circle
import design as d
from geom import pads
pos = json.load(open('placement.json')); fig, ax = plt.subplots(1, 2, figsize=(24, 11)); poly = [(-18, -20), (18, -20), (23, -15), (23, 15), (18, 20), (-18, 20), (-23, 15), (-23, -15)]
for a, s in zip(ax, 'FB'):
    a.add_patch(Polygon(poly, fc='#f4f4f4', ec='k'))
    for h in (-15.25, 15.25):
        for g in (-15.25, 15.25): a.add_patch(Circle((h, g), 3.4, fc='none', ec='r')); a.add_patch(Circle((h, g), 2, fc='w', ec='k'))
    for r, p in pos.items():
        if p[3] != s or r[0] == 'H': continue
        q = pads(r, p); x0 = min(z[1] - z[3] / 2 for z in q); x1 = max(z[1] + z[3] / 2 for z in q); y0 = min(z[2] - z[4] / 2 for z in q); y1 = max(z[2] + z[4] / 2 for z in q)
        c = {'Q': '#889', 'U': '#36c', 'C': '#b85', 'R': '#494', 'J': '#da2'}.get(r[0], '#777'); a.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc='none', ec=c, lw=1.5))
        for z in q: a.add_patch(Rectangle((z[1] - z[3] / 2, z[2] - z[4] / 2), z[3], z[4], fc=c, alpha=.45))
        a.text(p[0], p[1], r, ha='center', va='center', fontsize=6)
    a.set_xlim(-23.5, 23.5); a.set_ylim(-20.5, 20.5); a.set_aspect('equal'); a.set_title({'F': 'top', 'B': 'bottom, seen from the top'}[s])
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=75)
