"""Closes small gaps of the whole board after a change of the rules: moves vias by up to 0.25 mm and lets tracks step aside, all at 0/45/90 degrees. usage: relax.py   (rewrites routes.json; then make.sh, full.sh)"""
import collections, itertools, json, math
import design as d, place as pl, plan, rt
from geom import pads
from shapely.geometry import LineString, Point, box
from shapely.strtree import STRtree
HOLE, H2H = .15, .2; E = .0003; R = json.load(open('routes.json')); pos = json.load(open('placement.json')); IN = [l for l in rt.ALL if l >= 2]
dist = math.dist; FIX = collections.defaultdict(list)                            # layer -> (net, kind, shape, hole centre, owner)
for ref, p in pos.items():
    for z in pads(ref, p):
        for l in ((0, 1) if ref[0] == 'H' else (1 if p[3] == 'B' else 0,)): FIX[l].append((d.PARTS[ref]['pins'].get(z[0]) or ref + z[0], 'pad', Point(z[1], z[2]).buffer(z[3] / 2, 16) if ref[:2] in ('TP', 'FI') or ref[0] == 'H' else box(z[1] - z[3] / 2, z[2] - z[4] / 2, z[1] + z[3] / 2, z[2] + z[4] / 2), None))
for n, u, v, s, dr in plan.VIAS:
    for l in rt.ALL: FIX[l].append((n, 'via', Point(u, v).buffer(s / 2 if l < 2 or n == 'GND' and not (l == 4 and abs(v) < 6.3) or n == 'VBAT' and l in (2, 4) or n[0] == 'M' and l >= 2 and abs(v) > 6.2 else HOLE, 16), (u, v)))
for n, l, w, a, b in plan.SEGS: FIX[l if isinstance(l, int) else rt.LN.index(l)].append((n, 'seg', LineString([a, b]).buffer(w / 2, 8), None))
def shapes(n, rows, idx=None):
    out = []
    for i, q in enumerate(rows):
        if idx is not None and i not in idx: continue
        if len(q) == 3:
            fl = rt.touched(rows, q)
            for l in rt.ALL: out.append((l, n, 'via', Point(q[1:]).buffer(.225 if l < 2 or l in fl or n == 'GND' and not (l == 4 and abs(q[2]) < 6.3) else HOLE, 16), tuple(q[1:]), i))
        else: out.append((q[0], n, 'seg', LineString([q[1:3], q[3:5]]).buffer(rt.width(n, q[0]) / 2, 8), None, i))
    return out
def need(l, a, b): return .2 if l >= 2 else max(rt.clr(a), rt.clr(b))
def gap(l, n, k, g, c, m, k2, g2, c2):
    """Missing distance of two objects of one layer."""
    w = 0
    if n != m:
        w = max(w, need(l, n, m) - g.distance(g2))
        if l < 2 and c: w = max(w, HOLE + .2 - Point(c).distance(g2))
        if l < 2 and c2: w = max(w, HOLE + .2 - Point(c2).distance(g))
    elif {k, k2} == {'via', 'pad'}: w = .106 - g.distance(g2)
    if l == 0 and c and c2 and c != c2: w = max(w, 2 * HOLE + H2H - dist(c, c2))
    return w if w > E else 0
class World:
    def __init__(s):
        s.it = {l: list(FIX[l]) for l in rt.ALL}; s.own = {l: [None] * len(FIX[l]) for l in rt.ALL}
        for n, rows in R.items():
            for l, m, k, g, c, i in shapes(n, rows): s.it[l].append((m, k, g, c)); s.own[l].append((n, i))
        s.t = {l: STRtree([x[2] for x in s.it[l]]) for l in rt.ALL}
    def miss(s, n, objs, skip=()):
        out = []
        for l, m, k, g, c, i in objs:
            for j in s.t[l].query(g.buffer(.24)):
                o = s.own[l][j]
                if o and (o[0] == n and (not skip or o[1] in skip)): continue
                w = gap(l, m, k, g, c, *s.it[l][j])
                if w: out.append((w, l, (n, i), k, o, s.it[l][j][1], s.it[l][j][0]))
        return out
    def inner(s, n, objs):
        """Vias of one net against each other."""
        v = {x[4] for x in objs if x[2] == 'via'}; return sum(max(0, 2 * HOLE + H2H - dist(a, b)) for a, b in itertools.combinations(v, 2) if dist(a, b) < 2 * HOLE + H2H - E)
cost = lambda x: sum(.02 + a[0] for a in x)
OFF = [(i * s, j * s) for s in (.01, .02, .03, .05, .1, .15, .2, .25, .3, .35, .45, .6) for i, j in itertools.product((-1, 0, 1), repeat=2) if i or j]
def moves(rows, i):
    q = rows[i]
    if len(q) == 3:
        lay = {z[0] for z in rows if len(z) == 5 and min(dist(z[1:3], q[1:]), dist(z[3:5], q[1:])) < .01}
        for dx, dy in OFF:
            p = [round(q[1] + dx, 4), round(q[2] + dy, 4)]; new = list(rows); new[i] = [q[0], *p]; yield new + [[l, q[1], q[2], *p] for l in lay]
            # the ends of the tracks follow the via where that keeps the angle
            new = list(rows); new[i] = [q[0], *p]; add = []
            for j, z in enumerate(rows):
                if len(z) == 5:
                    for e in (1, 3):
                        if dist(z[e:e + 2], q[1:]) < .01:
                            o = z[4 - e:6 - e]; a, b = p[0] - o[0], p[1] - o[1]
                            if min(abs(a), abs(b), abs(abs(a) - abs(b))) < 1e-4: y = list(z); y[e:e + 2] = p; new[j] = y
                            else: add.append([z[0], q[1], q[2], *p])
            yield new + add
    else:
        L = dist(q[1:3], q[3:5])
        if L < .05: return
        dx, dy = (q[3] - q[1]) / L, (q[4] - q[2]) / L
        for t in (.01, .02, .03, .05, .07, .1, .15, .2, .25):
            for sg in (1, -1):
                a = [q[1] + t * (dx - sg * dy), q[2] + t * (dy + sg * dx)]; e = [q[3] + t * (-dx - sg * dy), q[4] + t * (-dy + sg * dx)]
                for ends in (3, 1, 2):
                    a_ = a if ends & 1 else [q[1] - sg * t * dy, q[2] + sg * t * dx]; e_ = e if ends & 2 else [q[3] - sg * t * dy, q[4] + sg * t * dx]
                    if L < 2 * t + .01: continue
                    a_, e_ = [round(x, 4) for x in a_], [round(x, 4) for x in e_]; new = list(rows); new[i] = [q[0], *a_, *e_]; yield new + [[q[0], q[1], q[2], *a_], [q[0], *e_, q[3], q[4]]]
def total():
    w = World(); out = []
    for n, rows in R.items(): out += w.miss(n, shapes(n, rows))
    return w, out
def local(W, n, rows):
    """Gaps of the rows that differ from the present ones, and the hole distances of their vias inside the net."""
    old = {tuple(q) for q in R[n]}; idx = {i for i, q in enumerate(rows) if tuple(q) not in old}; o = shapes(n, rows, idx); e = 0
    for i in idx:
        if len(rows[i]) == 3: e += sum(max(0, 2 * HOLE + H2H - E - dist(rows[i][1:], q[1:])) for j, q in enumerate(rows) if len(q) == 3 and j != i)
    return W.miss(n, o), e
def simple():
    for rnd in range(20):
        W, B = total(); print('round', rnd, 'gaps', len(B), 'cost %.3f' % cost(B), flush=True)
        if not B: return
        done = 0; json.dump(R, open('routes.json', 'w'), separators=(',', ':'))
        for n, i in sorted({x for b in B for x in (b[2], b[4]) if x}, key=str):
            if i >= len(R[n]): continue
            rows = R[n]; m = W.miss(n, shapes(n, rows, {i})); c0 = cost(m); best = (c0, None)
            for new in moves(rows, i):
                m, e = local(W, n, new); c = cost(m) + e + 1e-4 * (len(new) - len(rows))
                if c < best[0] - 3e-4: best = (c, new)

            if best[1]: R[n] = best[1]; done += 1; W = World()
        if not done: return
def deep(depth=3, width=16):
    """A move that disturbs a neighbour is kept when the neighbour finds a place too."""
    global R
    def go(R0, W, n, i, left, limit):
        """Lowest total of the gaps around the moved nets; limit = what must be beaten."""
        rows = R0[n]; c = []
        for new in moves(rows, i):
            m, e = local(W, n, new)
            if len([1 for x in m if x[4] is None]) == 0: c.append((cost(m) + e, len(c), new, m))
        c.sort(key=lambda z: z[0])
        for v, _, new, m in c[:width]:
            if v < 1e-9: return {**R0, n: new}
            if left and len({x[4] for x in m}) <= 2:
                global R; keep = R; R = {**R0, n: new}; W2 = World(); ok = R
                for o in sorted({x[4] for x in m}, key=str):
                    r = go(ok, W2, o[0], o[1], left - 1, limit)
                    if r is None: ok = None; break
                    R = ok = r; W2 = World()
                R = keep
                if ok: return ok
        return None
    W, B = total(); base = cost(B); seen = set()
    for b in sorted(B, key=lambda b: b[0]):
        for x in (b[2], b[4]):
            if not x or x in seen or x[1] >= len(R[x[0]]): continue
            seen.add(x); r = go(R, W, *x, depth - 1, 0)
            if r:
                keep = R; R = r; W2, B2 = total()
                if cost(B2) < base - 1e-4: base = cost(B2); W = W2; json.dump(R, open('routes.json', 'w'), separators=(',', ':')); print('  solved', x, 'gaps', len(B2), flush=True); break
                R = keep
simple()
for k in range(3):
    n0 = len(total()[1])
    if n0: deep(); simple()
    if len(total()[1]) in (0, n0): break
W, B = total(); print('left', len(B)); [print('  ', round(b[0], 3), rt.LN[b[1]], b[2], R[b[2][0]][b[2][1]], b[3], '|', b[4], b[5], b[6]) for b in sorted(B, key=lambda b: -b[0])[:40]]
json.dump(R, open('routes.json', 'w'), separators=(',', ':'))
