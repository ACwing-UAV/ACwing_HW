"""Planned copper, router for the other nets, ground stitching. usage: copper.py <board> plan|apply <routes.json>|boost|stitch   (the router itself: rt.py, assemble.py)
"""
from work import WORK
import json, math, os, re, sys, uuid
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import design as d
import plan as pl
from boardfile import *
BOARD, STEP = sys.argv[1:3]; NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-61a4f1f0e0%02d' % {'plan': 0, 'apply': 1, 'stitch': 2, 'boost': 3}[STEP]); W = WORK
uv = lambda p: (p[0] - 150, 100 - p[1]); new = []; uid = lambda: str(uuid.uuid5(NS, str(len(new))))
def seg(n, a, b, w, l): new.append('\t(segment (start %.4f %.4f) (end %.4f %.4f) (width %g) (layer "%s") (net "%s") (uuid "%s"))' % (150 + a[0], 100 - a[1], 150 + b[0], 100 - b[1], w, l, n, uid()))
def via(u, v, n='GND', size=.45, drill=.3): new.append('\t(via (at %.4f %.4f) (size %g) (drill %g) (layers "F.Cu" "B.Cu") (remove_unused_layers yes) (keep_end_layers yes) (net "%s") (uuid "%s"))' % (150 + u, 100 - v, size, drill, n, uid()))
def save():
    i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i; t = '\n'.join(new)
    t = re.sub(r'\t\((segment|via) (.*)\)$', lambda m: '\t(%s\n%s\n\t)' % (m[1], '\n'.join('\t\t' + x for x in re.findall(r'\((?:[^()]|\([^()]*\))*\)', m[2]))), t, flags=re.M); open(BOARD, 'w').write(T[:i] + '\n' + t + T[i:])
net_of = lambda k: d.PARTS[k[0]]['pins'].get(k[1]) or ''
xy = lambda p: ' '.join('(xy %.4f %.4f)' % (150 + x, 100 - y) for x, y in p)
def keepout(name, layers, p, tracks='allowed'): new.append('\t(zone (net "") (layers %s) (uuid "%s") (name "%s") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.15) (keepout (tracks %s) (vias %s) (pads allowed) (copperpour not_allowed) (footprints allowed)) (polygon (pts %s)))' % (' '.join('"%s"' % l for l in layers), uid(), name, tracks, tracks, xy(p)))
HOLES = [(a * 15.25, b * 15.25) for a in (1, -1) for b in (1, -1)]

if STEP == 'plan':
    for n, layers, prio, poly in pl.AREAS:
        for l in layers:
            solid = prio > 0; new.append('\t(zone (net "%s") (layer "%s") (uuid "%s") (name "%s_%s") (hatch edge 0.5) (priority %d) (connect_pads %s(clearance %g)) (min_thickness 0.15) (fill yes (thermal_gap 0.15) (thermal_bridge_width 0.25) (island_removal_mode %d)) (polygon (pts %s)))' % (
                n, l, uid(), n, l.split('.')[0], prio, 'yes ' if solid else '', .2 if solid or l[:2] == 'In' else .15, 0, xy(poly)))
    for i, (u, v) in enumerate(HOLES): keepout('GROMMET_%d' % i, ['F.Cu', 'B.Cu'], [(u + 3.42 * math.cos(math.radians(a)), v + 3.42 * math.sin(math.radians(a))) for a in range(0, 360, 10)], 'not_allowed')
    for i, (layers, p) in enumerate(pl.KEEP): keepout('KELVIN_%d' % i, layers, p)
    for n, u, v, s, dr in pl.VIAS: via(u, v, n, s, dr)
    for n, l, w, a, b in pl.SEGS: seg(n, a, b, w, l)
    save(); print('planned items', len(new)); sys.exit()

import rt
LN = rt.LN
if STEP == 'apply':
    ROUTES = json.load(open(sys.argv[3])); INNER = [i for i, x in enumerate(LN) if x[:2] == 'In']; from shapely.strtree import STRtree
    COP = {l: [(n, LineString([q[1:3], q[3:5]]).buffer(.1)) for n, z in ROUTES.items() for q in z if len(q) == 5 and q[0] == l] + [(n, Point(q[1:]).buffer(.225)) for n, z in ROUTES.items() for q in z if len(q) == 3] + [(n, Point(u, v).buffer(s / 2)) for n, u, v, s, dr in pl.VIAS] for l in INNER}; TREE = {l: STRtree([g for _, g in COP[l]]) for l in INNER}
    def wide(n, q):
        """Inner tracks: 0.20 mm where the room is there, else the 0.16 mm of the rules."""
        w = rt.width(n, q[0])
        if q[0] not in INNER or w >= .2: return w
        g = LineString([q[1:3], q[3:5]]); return w if any(COP[q[0]][j][0] != n and g.distance(COP[q[0]][j][1]) < .3005 for j in TREE[q[0]].query(g.buffer(.31))) else .2
    for n, rows in ROUTES.items(): [via(q[1], q[2], n) if len(q) == 3 else seg(n, q[1:3], q[3:5], wide(n, q), LN[q[0]]) for q in rows]
    save(); print('routed items', len(new)); sys.exit()
def free_for(net, r=.225, gap=.21):
    """Everything a new via of this net must stay away from, as one shape for its centre."""
    o = []
    for k, qs in PAD.items():
        for u, v, w, h, ls in qs: o.append(box(u - w / 2, v - h / 2, u + w / 2, v + h / 2).buffer(r + (1.45 if k[0][0] == 'H' else .6 if k[0][:3] == 'FID' else .115 if net_of(k) == net else gap)))
    o += [LineString([uv(a), uv(e)]).buffer(r + w / 2 + (.11 if n == net else gap)) for a, e, w, l, n in TR] + [Point(uv(p)).buffer(r + s / 2 + (.11 if n == net else gap)) for p, n, s, dr in VS]
    o += [Polygon(poly).buffer(r + gap) for n, layers, prio, poly in pl.AREAS if n != net and prio >= 4] + [Polygon(b).buffer(r + gap) for n, b, _ in pl.BAREA.values() if n != net and n != 'GND']
    return unary_union(o).union(Polygon(pl.OUTL).buffer(5).difference(Polygon(pl.OUTL).buffer(-.78, join_style=2)))
if STEP == 'boost':
    side = {(r, k): 'B.Cu' if pos[r][3] == 'B' else 'F.Cu' for r, k in pl.BAREA}; obs = {n: free_for(n) for n in ('GND', 'VBAT')}; tot = {}
    for (r, k), (n, b, want) in pl.BAREA.items():
        if n != 'GND': new.append('\t(zone (net "%s") (layer "%s") (uuid "%s") (name "BOOST_%s_%s") (hatch edge 0.5) (priority 3) (connect_pads yes (clearance 0.2)) (min_thickness 0.15) (fill yes (thermal_gap 0.15) (thermal_bridge_width 0.25) (island_removal_mode 0)) (polygon (pts %s)))' % (n, side[r, k], uid(), r, k, xy(b)))
        c = Polygon(b).centroid; room = Polygon(b).buffer(-.225).difference(obs[n]); x0, y0, x1, y1 = Polygon(b).bounds; got = 0
        for i, j in sorted(((i, j) for i in range(math.ceil(x0 / .05), int(x1 / .05) + 1) for j in range(math.ceil(y0 / .05), int(y1 / .05) + 1)), key=lambda q: math.dist((q[0] * .05, q[1] * .05), (c.x, c.y))):
            q = Point(i * .05, j * .05)
            if got < want and room.contains(q): via(q.x, q.y, n); got += 1; room = room.difference(q.buffer(.57)); obs = {m: o.union(q.buffer(.57 if m == n else .225 * 2 + .21)) for m, o in obs.items()}
        tot[r + '.' + k] = got
    save(); print('extra vias', tot); sys.exit()
# stitching: a ground via wherever the outer pours are free
R = .225; obs = []
for k, qs in PAD.items():
    for u, v, w, h, ls in qs: obs.append(box(u - w / 2, v - h / 2, u + w / 2, v + h / 2).buffer(R + (1.45 if k[0][0] == 'H' else .6 if k[0][:3] == 'FID' else .125 if net_of(k) == 'GND' else .2)))
for a, c, w, l, n in TR: obs.append(LineString([uv(a), uv(c)]).buffer(R + w / 2 + (.11 if n == 'GND' else .2)))
for p, n, s, dr in VS: obs.append(Point(uv(p)).buffer(R + s / 2 + (.13 if n == 'GND' else .2)))
for n, layers, prio, poly in pl.AREAS:
    if n != 'GND' and prio >= 4: obs.append(Polygon(poly).buffer(R + .2))
gnd = [unary_union([region([uv(q) for q in p]) for n, k, p in FILL if n == 'GND' and k == l]) for l in (0, LAST)]
obs.append(Polygon(pl.OUTL).buffer(5).difference(Polygon(pl.OUTL).buffer(-1.12, join_style=2)))                    # rim strip without vias: gold rim and white echo
obs += [Polygon(pl.OUTL).difference(Polygon(pl.OUTL).buffer(-1.36)).intersection(box(*sorted((sx * 17.5, sx * 23))[:1], *sorted((sy * 16.5, sy * 22))[:1], sorted((sx * 17.5, sx * 23))[1], sorted((sy * 16.5, sy * 22))[1])) for sx in (1, -1) for sy in (1, -1)]      # the echo runs deeper round the corners
obs += [Point(sx * 15.25, sy * 15.25).buffer(4.95).difference(Point(sx * 15.25, sy * 15.25).buffer(3.45)) for sx in (1, -1) for sy in (1, -1)]                  # gold rotor arcs round the holes
free = gnd[0].buffer(-.24).union(gnd[1].buffer(-.24)).difference(unary_union(obs)); have = [uv(p) for p, n in VI if n == 'GND']; step = .25
for i in range(-92, 93):
    for j in range(-88, 89):
        q = (i * step, j * step)
        if min((math.dist(q, h) for h in have), default=9) > 1.5 and free.contains(Point(q)): via(*q); have.append(q)
save(); print('stitching vias', len(new))
