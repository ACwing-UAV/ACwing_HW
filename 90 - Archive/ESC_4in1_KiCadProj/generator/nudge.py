"""Moves routed tracks by a few microns off the router grid until every gap to vias, pads and tracks of other nets is met. usage: nudge.py routes.json

A segment is shifted along its normal; corners follow, so all directions stay multiples of 45 degrees.
"""
import json, math, sys
from shapely.geometry import LineString, Point, box
from shapely.strtree import STRtree
import design as d, plan as pl
from geom import pads
F = sys.argv[1]; R = json.load(open(F)); pos = json.load(open('placement.json')); LAYER = {'F.Cu': 0, 'B.Cu': 1}
import re
WIDTH = lambda n, l: max({'GND': .25, 'VBAT': .2, 'BUCK_LX': .4, 'VBAT_FC': .5, '3V3': .15}.get(n, .2 if re.match(r'(G[HL]|VG|BT|CP|CN|SNS)', n) else .15 if re.match(r'M\d[ABC]$', n) else .13), .15 if l >= 2 else 0)
gate = lambda n: bool(re.match(r'(G[HL]\w\d|M\d[ABC]|EN|3V3|GND|LGC|VG|BT|CP|CN)', n))
need = lambda n, m, l: .2 if l >= 2 else .13 if gate(n) or gate(m) else .1265
fixed = [(n, l, Point(u, v).buffer(.225, 32)) for n, u, v in pl.VIAS for l in range(4)] + [(n, 0, LineString([a, b]).buffer(w / 2, 32)) for n, w, a, b in pl.SEGS]
fixed += [(d.PARTS[r]['pins'].get(k) or r + k, 0 if p[3] == 'T' else 1, box(u - w / 2, v - h / 2, u + w / 2, v + h / 2)) for r, p in pos.items() for k, u, v, w, h, _ in pads(r, p) if r[0] != 'H']
segs = [(n, q) for n, l in R.items() for q in l if len(q) == 5]; fixed += [(n, l, Point(q[1], q[2]).buffer(.225, 32)) for n, x in R.items() for q in x if len(q) == 3 for l in range(4)]
T = STRtree([x[2] for x in fixed])


def worst(n, q):
    """Smallest margin of one segment and the direction away from the item."""
    g = LineString([q[1:3], q[3:5]]); w = WIDTH(n, q[0]) / 2; low = (9, None)
    for j in T.query(g.buffer(w + .21)):
        m, l, h = fixed[j]
        if m != n and l == q[0]: low = min(low, (g.distance(h) - w - need(n, m, l), h.centroid.coords[0]), key=lambda x: x[0])
    for m, o in segs:
        if m != n and o[0] == q[0]:
            h = LineString([o[1:3], o[3:5]]); low = min(low, (g.distance(h) - w - WIDTH(m, o[0]) / 2 - need(n, m, q[0]), h.interpolate(h.project(g.centroid)).coords[0]), key=lambda x: x[0]) if abs(o[1] - q[1]) < 12 and g.distance(h) < .45 else low
    return low


def cross(p, a, q, b):
    k = a[0] * b[1] - a[1] * b[0]; t = ((q[0] - p[0]) * b[1] - (q[1] - p[1]) * b[0]) / k; return [round(p[0] + a[0] * t, 5), round(p[1] + a[1] * t, 5)]


def shift(n, q, e, c):
    dx, dy = q[3] - q[1], q[4] - q[2]; L = math.hypot(dx, dy); nx, ny = -dy / L, dx / L
    if (c[0] - q[1]) * nx + (c[1] - q[2]) * ny > 0: nx, ny = -nx, -ny
    a = [q[1] + nx * e, q[2] + ny * e]; b = [q[3] + nx * e, q[4] + ny * e]
    for i, z in ((1, a), (3, b)):
        old = q[i:i + 2]; end = z; t = [(o, k) for m, o in segs if m == n and o is not q and o[0] == q[0] for k in (1, 3) if math.dist(o[k:k + 2], old) < 1e-4]; par = [o for o, k in t if abs((o[3] - o[1]) * dy - (o[4] - o[2]) * dx) < 1e-6 * L]
        if len(t) == 1 and not par: o, k = t[0]; end = cross(a, (dx, dy), o[1:3], (o[3] - o[1], o[4] - o[2])); o[k:k + 2] = end
        q[i:i + 2] = [round(end[0], 5), round(end[1], 5)]


for it in range(90):
    bad = [(worst(n, q), n, q) for n, q in segs]; bad = [b for b in bad if b[0][0] < -1e-4]
    if not bad: break
    for (m, c), n, q in bad:
        m, c = worst(n, q)
        if m < -1e-4 and math.dist(q[1:3], q[3:5]) > 1e-6: shift(n, q, min(-m * (.6 if it > 8 else 1) + .0004, .012), c)
print('passes', it, 'left', [(n, q, round(w[0], 4)) for w, n, q in bad][:12])
for n in R: R[n] = [q for q in R[n] if len(q) == 3 or math.dist(q[1:3], q[3:5]) > 1e-4]
json.dump(R, open(F, 'w'), separators=(',', ':'))
