"""Picture of a routing trial on the pattern half, conflicts in red: view_rt.py <iterations> <png> [routes]"""
from work import WORK
import json, sys, collections, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
import design as d, plan as pl, rt
from geom import pads
pos = json.load(open('placement.json')); s = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None; import place3, os; V = place3.spread(json.load(open('vias.json'))) if os.environ.get('V') else (); SY = bool(os.environ.get('SYM')); r = rt.solve(pos, not SY, SY, s, int(sys.argv[1]), extra_vias=V, work=(WORK + '/v')); print(r['score'], r['cells'], r['fails']); print(collections.Counter(h[0] for h in r['hot']).most_common(24))

if SY:
    import place as P0
    R0 = r['routes']; R = {n: list(q) for n, q in R0.items()}
    for n, q in R0.items():
        for z in q: a = [P0.image(3, (z[i], z[i + 1], 0, 'F'))[:2] for i in range(1, len(z), 2)]; R.setdefault(n + "'", []).append([z[0]] + sum(a, []))
    r['routes'] = R
fig, ax = plt.subplots(2, 2, figsize=(26, 17)); C = plt.cm.tab20.colors; ids = {n: i for i, n in enumerate(sorted(r['routes']))}
for l, a in enumerate(ax.flat):
    if l < 2:
        for q, p in pos.items():
            if (p[3] == 'B') == (l == 1) and -18 < p[0] < 1 and abs(p[1]) < 9:
                for z in pads(q, p): a.add_patch(Rectangle((z[1] - z[3] / 2, z[2] - z[4] / 2), z[3], z[4], fc='#bbb')); n = d.PARTS[q]['pins'].get(z[0]); z[3] * z[4] < 1 and a.text(z[1], z[2], n or '', fontsize=5, ha='center', va='center')
                a.text(p[0], p[1], q, fontsize=7, color='b', ha='center')
    for n, u, v, z, dr in pl.VIAS:
        if -18 < u < 1 and abs(v) < 7.5: a.add_patch(Circle((u, v), z / 2 if l < 2 or n == 'GND' else dr / 2, fc='#7a7' if n == 'GND' else '#c96'))
    for n, u, v in V: a.add_patch(Circle((u, v), .225, fc='#fd5' if n not in ('GND',) else '#7a7', ec='k')); a.text(u, v, n, fontsize=5, ha='center', va='center')
    for n, rows in r['routes'].items():
        c = C[ids[n] % 20]
        for q in rows:
            if len(q) == 3: a.add_patch(Circle(q[1:], .225 if l < 2 or l in (q[0] // 10, q[0] % 10) else .1, fc=c, ec='k', lw=.4))
            elif q[0] == l: a.plot((q[1], q[3]), (q[2], q[4]), color=c, lw=rt.width(n.strip("'"), l) * 52, solid_capstyle='round')
    for h in r['hot']:
        if h[1] == l: a.plot(h[2], h[3], 'r.', ms=5)
    a.set_xlim(-17.6, .5); a.set_ylim(-6.2, 6.2); a.set_aspect('equal'); a.set_title(rt.LN[l])
plt.tight_layout(); plt.savefig(sys.argv[2], dpi=62); json.dump(R0 if SY else r['routes'], open((WORK + '/view.routes'), 'w'))
