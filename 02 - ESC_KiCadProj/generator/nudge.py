"""Closes the last small gaps of the channel pattern: moves vias by up to 0.25 mm and joins them to their tracks with a short piece at 0/45/90 degrees. usage: nudge.py <work dir>   (rewrites best.routes)"""
import collections, itertools, json, math, sys
import design as d, place as pl, plan, rt
from geom import pads
from shapely.geometry import LineString, Point, box
W = sys.argv[1]; pos = json.load(open(pl.HERE + '/placement.json')); R = json.load(open(W + '/best.routes')); R = {n: [q for q in z if len(q) == 3 or math.dist(q[1:3], q[3:5]) > 1e-6] for n, z in R.items()}; COMMON = ('GND', '3V3', 'V10', 'CUR', 'VSNS', 'TLM'); IN = tuple(l for l in rt.ALL if l >= 2)
def name(n, k): return n if n in COMMON else 'M%d' % k if n == 'M4' else 'M%d%s' % (k, n[2]) if n[0] == 'M' else n[:-1] + str(k)
FIXED = collections.defaultdict(list)
for ref, p in pos.items():
    if -19 < p[0] < 2 and abs(p[1]) < 10 and ref[0] != 'H':
        for z in pads(ref, p): FIXED[1 if p[3] == 'B' else 0].append((d.PARTS[ref]['pins'].get(z[0]) or ref + z[0], 'pad', box(z[1] - z[3] / 2, z[2] - z[4] / 2, z[1] + z[3] / 2, z[2] + z[4] / 2)))
for n, u, v, s, dr in plan.VIAS:
    if -19 < u < 2 and abs(v) < 8: [FIXED[l].append((n, 'via', Point(u, v).buffer(s / 2 if l < 2 or n == 'GND' or n[0] == 'M' and l == 3 else dr / 2, 16))) for l in rt.ALL]
def shapes(n, rows, k):
    out = []
    for i, q in enumerate(rows):
        z = [pl.image(k, (q[j], q[j + 1], 0, 'F'))[:2] for j in range(1, len(q), 2)]
        if len(q) == 3:
            fl = rt.touched(rows, q); out += [(l, name(n, k), 'via', Point(z[0]).buffer(.225 if l < 2 or l in fl or n == 'GND' else .1, 16), i) for l in rt.ALL]
        else: out.append((q[0], name(n, k), 'seg', LineString(z).buffer(rt.width(n, q[0]) / 2, 8), i))
    return out
def need(l, a, b): return .2 if l >= 2 else max(rt.clr(a), rt.clr(b)) - .005
def bad(R):
    A = collections.defaultdict(list); out = []
    for l in FIXED: A[l] += [(*x, None) for x in FIXED[l]]
    base = []
    for n, rows in R.items():
        for k in (4, 3, 2, 1):
            for s in shapes(n, rows, k):
                x0, y0, x1, y1 = s[3].bounds
                if x1 < -19 or x0 > 2: continue
                A[s[0]].append((s[1], s[2], s[3], (n, s[4]))); k == 4 and base.append((s[0], s[1], s[2], s[3], (n, s[4])))
    from shapely.strtree import STRtree
    for l in A:
        t = STRtree([x[2] for x in A[l]])
        for b in base:
            if b[0] != l: continue
            for j in t.query(b[3].buffer(.21)):
                o = A[l][j]; vp = o[1] == 'pad' and b[2] == 'via'
                if o[0] == b[1] and not vp: continue
                g = b[3].distance(o[2]); w = .106 if vp and o[0] == b[1] else need(l, b[1], o[0])
                if g < w - .001: out.append((round(w - g, 3), l, b[4], b[2], o[0], o[1], o[3]))
    return out
def cost(x): return sum(.02 + a[0] for a in x)
B = bad(R); print('gaps too small', len(B), 'cost %.3f' % cost(B)); [print('  ', b) for b in B[:14]]
OFF = [(i * s, j * s) for s in (.05, .1, .15, .2, .25, .3, .35, .4, .45) for i, j in itertools.product((-1, 0, 1), repeat=2) if i or j]
for rnd in range(6):
    if not B: break
    c0 = cost(B)
    for n, i in sorted({x for b in B for x, t in ((b[2], b[3]), (b[6], b[5])) if x and t == 'via'}, key=str):
        rows = R[n]; q = rows[i]
        if len(q) != 3: continue
        lay = {z[0] for z in rows if len(z) == 5 and min(math.dist(z[1:3], q[1:]), math.dist(z[3:5], q[1:])) < .01}; best = (c0, None)
        for dx, dy in OFF:
            new = list(rows); p = [round(q[1] + dx, 4), round(q[2] + dy, 4)]; new[i] = [q[0], *p]; new += [[l, q[1], q[2], *p] for l in lay]; c = cost(bad({**R, n: new}))
            if c < best[0] - 1e-6: best = (c, new)
        if best[1]: R[n] = best[1]; c0 = best[0]; print('moved via', n, i, 'cost %.3f' % c0, flush=True)
    for n, i in sorted({x for b in B for x, t in ((b[2], b[3]), (b[6], b[5])) if x and t == 'seg'}, key=str):          # a track steps aside, with 45 degree ends
        rows = R[n]; q = rows[i]; L = math.dist(q[1:3], q[3:5]); best = (c0, None)
        if L < .06: continue
        dx, dy = (q[3] - q[1]) / L, (q[4] - q[2]) / L; f = 1 if min(abs(dx), abs(dy)) < 1e-6 else math.sqrt(2)
        for t in (.02, .03, .05, .07, .1, .15, .2):
            for sg in (1, -1):
                if L < 2 * t: continue
                a = [round(q[1] + t * (dx - sg * dy), 4), round(q[2] + t * (dy + sg * dx), 4)]; e = [round(q[3] + t * (-dx - sg * dy), 4), round(q[4] + t * (-dy + sg * dx), 4)]
                new = list(rows); new[i] = [q[0], *a, *e]; new += [[q[0], q[1], q[2], *a], [q[0], *e, q[3], q[4]]]; c = cost(bad({**R, n: new}))
                if c < best[0] - 1e-6: best = (c, new)
        if best[1]: R[n] = best[1]; c0 = best[0]; print('moved track', n, i, 'cost %.3f' % c0, flush=True)
    B = bad(R)
print('left', len(B), B[:10]); json.dump(R, open(W + '/best.routes', 'w')); sys.exit(bool(B))
