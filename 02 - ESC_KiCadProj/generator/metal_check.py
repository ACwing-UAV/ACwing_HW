"""Bare metal of the MOSFETs against the copper below it (solder mask alone is no insulation) and against the neighbours. usage: metal_check.py <board>
TDSON-8 FL, Infineon Z8B000193699 rev 03. Local axes: leads at +y, tab at -y. Drawn position, and the most unfavourable one of the table with the part centred."""
import sys
import design as d, geom
from boardfile import *
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
uv = lambda p: (p[0] - 150, 100 - p[1])
B4 = lambda x0, y0, x1, y1: box(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
def metal(k):
    """net pin -> metal; k = 0 as drawn, 1 = largest of the table (E1 6.42, L 0.90, E2 4.42, D 5.35 + 2 x 0.23, b 0.54)"""
    toe, L, dr, w, b, bar = ((3.115, .81, 1.067, 5.42, .45, (.81, 1.067)), (3.21, 1.16, 1.47, 5.81, .54, (.68, 1.20)))[k]                   # L: from the longest toe to the inner edge of the shortest part with the longest lead
    return {'1': unary_union([B4(-2.278, toe - L, .861, toe)]), '4': B4(1.905 - b / 2, toe - L, 1.905 + b / 2, toe), '5': unary_union([B4(-2.2, -toe, 2.2, dr), B4(-w / 2, bar[0], w / 2, bar[1])])}
def place(g, p):
    x0 = [geom.tf(x, y, p) for x, y in g.exterior.coords]; return Polygon(x0)
COP = {0: [], LAST: []}
for n, l, p in FILL: l in COP and COP[l].append((n, region([uv(q) for q in p]), 'pour'))
for a, c, w, l, n in TR: l in COP and COP[l].append((n, LineString([uv(a), uv(c)]).buffer(w / 2), 'track'))
for p, n, s, dr in VS: [COP[l].append((n, Point(uv(p)).buffer(s / 2), 'via')) for l in COP]
for (r, k), z in PAD.items():
    for u, v, w, h, ls in z: [COP[l].append((d.PARTS[r]['pins'].get(k) or r, box(u - w / 2, v - h / 2, u + w / 2, v + h / 2), r + '.' + k)) for l in COP if l in ls]
err = 0
for k, name in ((0, 'as drawn'), (1, 'table, worst case')):
    M = {}; low = {}
    for r, p in pos.items():
        if d.PARTS[r]['fp'] == 'PG-TDSON-8':
            for q, g in metal(k).items(): M[r, q] = (d.PARTS[r]['pins'][q], LAST if p[3] == 'B' else 0, place(g, p))
    for (r, q), (n, l, g) in M.items():
        for m, c, what in COP[l]:
            if m != n:
                e = g.distance(c)
                if e < low.get((l, q), (9,))[0]: low[l, q] = (round(e, 3), round(g.intersection(c).area, 3), r, q, n, m, what, tuple(round(x, 2) for x in c.intersection(g.buffer(.3)).centroid.coords[0]) if e < .3 else '')
    pair = sorted((round(M[a][2].distance(M[b][2]), 3), a, b) for a in M for b in M if a < b and M[a][1] == M[b][1] and M[a][0] != M[b][0] and a[0] != b[0] and M[a][2].distance(M[b][2]) < .5)
    print(name); [print('   %s pin %s: other net nearest %s' % ('top' if l == 0 else 'bottom', q, v)) for (l, q), v in sorted(low.items())]; print('   different nets, metal to metal of neighbours:', pair[:2] or 'more than 0.5 mm')
    if k == 0: err = sum(v[0] < .1 for v in low.values()) + sum(x[0] < .1 for x in pair)
print('MOSFET metal over foreign copper or closer than 0.10 mm, as drawn:', err); sys.exit(bool(err))
