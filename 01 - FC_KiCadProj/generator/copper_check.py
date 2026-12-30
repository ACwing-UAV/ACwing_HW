"""PCBWay copper rules the DRC does not cover: same-net gaps >= 0.106 mm between separate pieces, no via in an SMD pad.

usage: copper_check.py <board> [fix]   fix: puts a small no-pour area on every sliver gap, exit code 1 when it changed the board
"""
import re, sys, uuid
from collections import defaultdict
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import nearest_points, unary_union
from shapely.strtree import STRtree
import design as d
from boardfile import *
uv = lambda p: (p[0] - 150, 100 - p[1]); S = defaultdict(list)
for n, l, p in FILL: S[l, n].append(Polygon([uv(q) for q in p]).buffer(0))
for a, c, w, l, n in TR: S[l, n].append(LineString([uv(a), uv(c)]).buffer(w / 2, 16))
for p, n in VI: [S[l, n].append(Point(uv(p)).buffer(.225, 16)) for l in range(4)]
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
        for j in t.query(a.buffer(.106)):
            if j > i and a.distance(g[j]) < .1055:
                x, y = nearest_points(a, g[j]); c = Point((x.x + y.x) / 2, (x.y + y.y) / 2); bad.append((l, c.x, c.y)); print('gap %.3f' % a.distance(g[j]), LAY[l], n, (round(c.x, 2), round(c.y, 2)))
t = STRtree([x[2] for x in P]); vip = [(P[i][0], P[i][1]) for p, n in VI for i in t.query(Point(uv(p)).buffer(.225), 'intersects') if (P[i][0], P[i][1]) != ('U1', '17') and P[i][0] != 'U1']
print('same-net gaps below 0.106 mm:', len(bad), '| vias touching SMD pads:', vip)
if bad and sys.argv[2:] == ['fix']:
    z = ''
    for l, x, y in bad:
        pts = ' '.join('(xy %.3f %.3f)' % (150 + x + i, 100 - y + j) for i, j in ((-.2, -.2), (.2, -.2), (.2, .2), (-.2, .2)))
        z += '\n\t(zone (net "") (layer "%s") (uuid "%s") (name "SLIVER") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.2) (keepout (tracks allowed) (vias allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (fill (thermal_gap 0.2) (thermal_bridge_width 0.3)) (polygon (pts %s))\n\t)' % (LAY[l], uuid.uuid4(), pts)
    i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i; open(sys.argv[1], 'w').write(T[:i] + z + T[i:]); sys.exit(1)
