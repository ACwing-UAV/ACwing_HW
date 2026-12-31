"""Pictures of the finished copper, one per layer, seen from the top (bottom layer too). usage: view_copper.py <board> <folder>"""
import sys
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection, PolyCollection, EllipseCollection
from size import E
import design as d
from boardfile import *
uv = lambda p: (p[0] - 150, 100 - p[1]); NAME = ['1_top', '2_In1', '3_In2', '4_bottom']; COL = {'GND': '#c9d2dc', '3V3_D': '#f2b8b0', '+5V': '#f6d78b', '5V_BUCK': '#f0b45a', 'VBUS': '#e6c86a', '3V3_S': '#e39ad0'}
c = lambda n: COL.get(n, '#e0705a' if n.startswith('VBAT') else '#3a6ea5')
for l in range(4):
    f, a = plt.subplots(figsize=(15, 15)); a.set_xlim(-E - .5, E + .5); a.set_ylim(-E - .5, E + .5); a.set_aspect('equal'); a.set_title(NAME[l] + ' (seen from the top)'); a.set_facecolor('#20262d')
    z = [(n, [uv(q) for q in p]) for n, k, p in FILL if k == l]; a.add_collection(PolyCollection([p for n, p in z], facecolors=[c(n) for n, p in z], edgecolors='none'))
    t = [(uv(p), uv(q), w, n) for p, q, w, k, n in TR if k == l]; k = 15 * 72 * .775 / (2 * E + 1); a.add_collection(LineCollection([(p, q) for p, q, w, n in t], linewidths=[w * k for p, q, w, n in t], colors=[c(n) if n != 'GND' else '#9fb0c2' for p, q, w, n in t], capstyle='round'))
    for (r, m), qs in PAD.items():
        for u, v, w, h, ls in qs:
            if l in ls: a.add_patch(plt.Rectangle((u - w / 2, v - h / 2), w, h, fc='#b03030', alpha=.75))
    a.add_collection(EllipseCollection([.46] * len(VI), [.46] * len(VI), [0] * len(VI), units='x', offsets=[uv(p) for p, n in VI], transOffset=a.transData, facecolors=['#6c7a88' if n == 'GND' else '#1d7a3a' for p, n in VI]))
    plt.tight_layout(); plt.savefig('%s/copper_%s.png' % (sys.argv[2], NAME[l]), dpi=90); plt.close()
