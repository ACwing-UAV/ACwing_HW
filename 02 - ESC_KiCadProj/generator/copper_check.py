"""Copper rules the DRC does not cover: same-net gaps >= 0.15 mm (limit of JLCPCB for 2 oz) (inner layers, 2 oz: 0.20 mm) between separate pieces, no via in an SMD pad.

usage: copper_check.py <board> [fix]   fix: puts a small no-pour area on every sliver gap, exit code 1 when it changed the board
"""
import math, re, sys, uuid
from collections import defaultdict
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
import design as d
from boardfile import *
uv = lambda p: (p[0] - 150, 100 - p[1]); S, V = defaultdict(list), []
for n, l, p in FILL: S[l, n].append(region([uv(q) for q in p]))
for a, c, w, l, n in TR: S[l, n].append(LineString([uv(a), uv(c)]).buffer(w / 2, 16))
for p, n, vs, vd in VS:
    q = Point(uv(p))
    for l in range(len(LAY)):
        if l in (0, LAST) or any(x.distance(q) < .1 for x in S[l, n]): V.append((l, n, q.buffer(vs / 2, 16)))               # unused rings are removed on the inner layers
for l, n, q in V: S[l, n].append(q)
P = []
for (r, k), qs in PAD.items():
    n = d.PARTS[r]['pins'].get(k) or '%s-%s' % (r, k)
    for u, v, w, h, ls in qs:
        b = box(u - w / 2, v - h / 2, u + w / 2, v + h / 2) if r[:2] != 'TP' or w > 1.9 else Point(u, v).buffer(w / 2, 32); [S[l, n].append(b) for l in ls]
        if len(list(ls)) == 1: P.append((r, k, b))
bad = []
for (l, n), g in sorted(S.items()):
    u = unary_union([x.buffer(1e-4) for x in g]); g = list(getattr(u, 'geoms', [u])); t = STRtree(g)
    for i, a in enumerate(g):
        m = .1995 if 0 < l < LAST else .1495
        for j in t.query(a.buffer(m)):
            if j > i and a.distance(g[j]) < m:
                c = a.buffer(m + .001).intersection(g[j]).centroid; bad.append((l, c.x, c.y)); print('gap %.3f' % a.distance(g[j]), LAY[l], n, (round(c.x, 2), round(c.y, 2)))
t = STRtree([x[2] for x in P]); vip = [(P[i][0], P[i][1]) for p, n, vs, vd in VS for i in t.query(Point(uv(p)).buffer(vs / 2), 'intersects') if not (P[i][0][0] == 'U' and (P[i][0][-1], P[i][1]) in (('1', '29'), ('2', '25')))]
print('same-net gaps too small:', len(bad), '| vias touching SMD pads:', vip)
# gold artwork: every mask opening drawn on the board must lie on the ground pour, clear of other nets and of vias
gold = 0
for t in T.split('(gr_poly')[1:]:
    t = t[:t.index('(uuid')]; m = re.search(r'\(layer "([FB])\.Mask"', t)
    if not m: continue
    g = Polygon([uv(tuple(map(float, q))) for q in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', t)]); l = 0 if m[1] == 'F' else LAST; gold += 1
    other = [x for (k, n), q in S.items() if k == l and n != 'GND' for x in q if x.distance(g) < .3]; hole = [p for p, n in VI if Point(uv(p)).distance(g) < .225 + .1]
    if other or hole or not unary_union(S[l, 'GND']).buffer(.01).contains(g): print('GOLD PROBLEM', m[1], tuple(round(z, 1) for z in g.centroid.coords[0]), 'other nets', len(other), 'vias', hole)
print('gold openings checked:', gold)
if bad and sys.argv[2:] == ['fix']:
    z = ''
    for l, x, y in bad:
        g = .2 + .1 * sum(math.hypot(float(p) - 150 - x, 100 - float(q) - y) < .8 for p, q in re.findall(r'"SLIVER"\).*?\(xy ([-\d.]+) ([-\d.]+)\)', T, re.S))       # larger where an earlier one was not enough
        pts = ' '.join('(xy %.3f %.3f)' % (150 + x + i, 100 - y + j) for i, j in ((-g, -g), (g, -g), (g, g), (-g, g)))
        z += '\n\t(zone (net "") (layer "%s") (uuid "%s") (name "SLIVER") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.2) (keepout (tracks allowed) (vias allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.2) (thermal_bridge_width 0.3)) (polygon (pts %s))\n\t)' % (LAY[l], uuid.uuid4(), pts)
    i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i; open(sys.argv[1], 'w').write(T[:i] + z + T[i:]); sys.exit(1)
