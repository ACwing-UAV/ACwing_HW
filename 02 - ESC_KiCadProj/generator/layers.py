"""Pictures of all copper layers of the filled board (seen from the top). usage: layers.py <board> <folder>"""
import sys, os
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import PatchCollection
from matplotlib.patches import Polygon as MP, Circle, Rectangle
import plan
from boardfile import *
OUT = sys.argv[2]; uv = lambda p: (p[0] - 150, 100 - p[1]); COL = lambda n: '#c33' if n == 'VBAT' else '#e80' if n == 'VBAT_IN' else '#6a9a6a' if n == 'GND' else '#36c' if re.match(r'M\d[ABC]$', n) else '#b5b' if n == '3V3' else '#a80' if n == 'V10' else '#333'
import design as d
for l, name in enumerate(LAY):
    fig, a = plt.subplots(figsize=(15, 13.2)); a.add_patch(MP(plan.OUTL, fc='#fafafa', ec='k'))
    for n, k, p in FILL:
        if k == l: a.add_patch(MP([uv(q) for q in p], fc=COL(n), ec='none', alpha=.75))
    for s, e, w, k, n in TR:
        if k == l: s, e = uv(s), uv(e); a.plot((s[0], e[0]), (s[1], e[1]), color=COL(n), lw=w * 19, solid_capstyle='round')
    for (r, q), z in PAD.items():
        for u, v, w, h, ls in z:
            if l in ls and r[0] != 'H': a.add_patch(Rectangle((u - w / 2, v - h / 2), w, h, fc=COL(d.PARTS[r]['pins'].get(q) or ''), ec='w', lw=.4))
            if r[0] == 'H': a.add_patch(Circle((u, v), w / 2, fc='w', ec='k'))
    for p, n, s, dr in VS: a.add_patch(Circle(uv(p), s / 2 if l in (0, LAST) else dr / 2, fc=COL(n) if l in (0, LAST) else 'w', ec='w', lw=.3)); a.add_patch(Circle(uv(p), dr / 2, fc='w'))
    a.set_xlim(-23.5, 23.5); a.set_ylim(-20.5, 20.5); a.set_aspect('equal'); a.set_title('%s, seen from the top: red VBAT, orange BAT+, green GND, blue phases, black signals' % name); plt.tight_layout(); plt.savefig('%s/%d_%s.png' % (OUT, l + 1, name.replace('.', '_')), dpi=66); plt.close()
