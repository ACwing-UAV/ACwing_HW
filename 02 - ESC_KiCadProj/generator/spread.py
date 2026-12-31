"""Exact spacing of the inner tracks: shifts tracks sideways (directions kept, vias stay) by the few hundredths the 0.05 mm grid cannot give. usage: spread.py <routes in> <routes out> [push]   push: a via closer than that much below the gap still moves the track (default 0.02 mm)
Linear programme, repeated: smallest movement so that all gaps on the inner layers reach 0.20 mm with 0.16 mm tracks."""
import collections, json, math, sys
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
import plan, rt
R = json.load(open(sys.argv[1])); NEED, AIM, PUSH = .2, .2015, float(sys.argv[3]) if len(sys.argv) > 3 else .02; key = lambda n, l, p: (n, l, round(p[0], 3), round(p[1], 3)); L = {i for i, x in enumerate(rt.LN) if x[:2] == 'In'}
for n, rows in R.items():                                                       # split tracks where another end or a via of the net meets them
    out = []
    for q in rows:
        if len(q) != 5 or q[0] not in L: out.append(q); continue
        a, b = np.array(q[1:3]), np.array(q[3:5]); e = b - a; m = np.hypot(*e); cut = {0., m}
        for z in rows:
            for p in ([z[1:3]] if len(z) == 3 else [z[1:3], z[3:5]] if z[0] == q[0] else []):
                t = np.dot(np.array(p) - a, e) / m if m else 0
                if .001 < t < m - .001 and np.hypot(*(a + e * t / m - p)) < .002: cut.add(float(t))
        c = sorted(cut); out += [[q[0], *(a + e * s / m), *(a + e * t / m)] for s, t in zip(c, c[1:]) if t - s > 1e-6]
    R[n] = out
P, FIX = {}, set(); SEG, VIAS = [], []
for n, rows in R.items():
    for i, q in enumerate(rows):
        if len(q) == 3: VIAS.append((n, q[1:], .225, {k // 1 for k in L}, rows, q)); FIX |= {key(n, l, q[1:]) for l in L}
        elif q[0] in L: a, b = key(n, q[0], q[1:3]), key(n, q[0], q[3:5]); P.setdefault(a, np.array(q[1:3], float)); P.setdefault(b, np.array(q[3:5], float)); SEG.append((n, q[0], a, b, i))
end = collections.Counter(k for s in SEG for k in s[2:4])
for n, u, v, s, dr in plan.VIAS: FIX |= {k for l in L for k in P if k[0] == n and k[1] == l and math.dist(P[k], (u, v)) < .05}
FIX |= {k for k, c in end.items() if c == 1}                                    # free ends sit on pads, stubs or planned copper
idx = {k: i for i, k in enumerate(k for k in P if k not in FIX)}; N = len(idx); W = .16
ring = lambda n, l, u, v: l == 'In2.Cu' and n[:4] == 'VBAT' or l == 'In3.Cu' and (n == 'VBAT' and (u < 19.3 or v > 6) or n == 'GND' or n[0] == 'M') or l == 'In4.Cu' and n[0] in 'GM'          # vias keep their ring only where the layer carries their net
def obstacles(l):
    o = [(n, Point(p), .225 if l in rt.touched(rows, q) or n == 'GND' and rt.LN[l] != 'In2.Cu' else .1) for n, p, _, _, rows, q in VIAS]
    return o + [(n, Point(u, v), s / 2 if ring(n, rt.LN[l], u, v) else dr / 2) for n, u, v, s, dr in plan.VIAS]
OB = {l: obstacles(l) for l in L}
for rnd in range(8):
    A, B, short = [], [], []
    def at(k, t, c, row):
        if k in idx and abs(t) > 1e-12: row[2 * idx[k]] = row.get(2 * idx[k], 0) + t * c[0]; row[2 * idx[k] + 1] = row.get(2 * idx[k] + 1, 0) + t * c[1]
    for l in L:
        S = [s for s in SEG if s[1] == l]; G = [LineString([P[s[2]], P[s[3]]]) for s in S]; T = STRtree(G)
        def pair(i, q, other, rad):                                             # q: point on segment i, other: (segment j or None, point there)
            a, b = P[S[i][2]], P[S[i][3]]; e = b - a; t = np.clip(np.dot(q - a, e) / max(e @ e, 1e-12), 0, 1); pt = a + t * e; j, r = other; w = pt - r; g = np.hypot(*w); w = w / g; row = {}
            at(S[i][2], 1 - t, w, row); at(S[i][3], t, w, row)
            if j is not None: c, d = P[S[j][2]], P[S[j][3]]; f = d - c; u = np.clip(np.dot(r - c, f) / max(f @ f, 1e-12), 0, 1); at(S[j][2], -(1 - u), w, row); at(S[j][3], -u, w, row)
            gap = g - W / 2 - rad; short.append((round(float(NEED - gap), 4), S[i][0], l, tuple(map(float, pt.round(2))))) if gap < NEED - .0005 else None
            need = AIM if j is not None or gap >= NEED - PUSH else gap
            if row: A.append(({k: -v for k, v in row.items()}, gap - need))
        near = lambda g, p: np.array(g.interpolate(g.project(Point(p))).coords[0])
        for i, g in enumerate(G):
            for j in T.query(g.buffer(.45)):
                if S[j][0] == S[i][0] or j <= i or g.distance(G[j]) > .42: continue
                for p in list(g.coords): r = near(G[j], p); np.hypot(*(r - p)) < .45 and pair(i, np.array(p), (j, r), W / 2)
                for r in list(G[j].coords): p = near(g, r); np.hypot(*(r - p)) < .45 and pair(i, p, (j, np.array(r)), W / 2)
            for n, c, rad in OB[l]:
                if n != S[i][0] and g.distance(c) < .55: pair(i, near(g, c.coords[0]), (None, np.array(c.coords[0])), rad)
    if rnd == 0 or not short: print('round', rnd, 'gaps too small', len(short), 'worst', sorted(short, reverse=True)[:6])
    if not short: break
    E, Z = [], []
    for n, l, a, b, _ in SEG:
        e = P[b] - P[a]; m = np.hypot(*e)
        if m < 1e-6: continue
        k = round(math.degrees(math.atan2(e[1], e[0])) / 45); e = np.array([round(math.cos(math.radians(45 * k)), 9), round(math.sin(math.radians(45 * k)), 9)]); q = np.array([-e[1], e[0]]); row = {}; at(b, 1, q, row); at(a, -1, q, row); off = (P[b] - P[a]) @ q
        if row and abs(off) < .003: E.append((row, -off))
        row = {}; at(b, -1, e, row); at(a, 1, e, row)
        if row: A.append((row, max(m - .02, 0)))
    def mat(rows, extra=0): I = [(i, k, v) for i, (r, _) in enumerate(rows) for k, v in r.items()]; return coo_matrix(([v for *_, v in I], ([i for i, *_ in I], [k for _, k, _ in I])), (len(rows), 4 * N + extra))
    ab = [({**{k: s for k, s in ((i, g),)}, 2 * N + i: -1}, 0) for i in range(2 * N) for g in (1, -1)]; nA = len(A); slack = nA
    M = mat(A + ab, nA).tolil(); [M.__setitem__((i, 4 * N + i), -1) for i in range(nA)]; c = np.r_[np.zeros(2 * N), np.ones(2 * N), np.full(nA, 1e3)]
    r = linprog(c, A_ub=M.tocsr(), b_ub=[b for _, b in A + ab], A_eq=mat(E, nA).tocsr(), b_eq=[b for _, b in E], bounds=[(-.08, .08)] * (2 * N) + [(0, None)] * (2 * N + nA), method='highs')
    assert r.status == 0, r.message; x = r.x[:2 * N].reshape(-1, 2); print('  moved %d ends, at most %.3f mm, not reachable %.4f' % ((np.abs(x).max(1) > 1e-6).sum(), np.abs(x).max(), r.x[4 * N:].max()))
    for k, i in idx.items(): P[k] = P[k] + x[i]
print('left', len(short), sorted(short, reverse=True)[:8])
for n, l, a, b, i in SEG: R[n][i] = [l, *(round(float(z), 4) for z in (*P[a], *P[b]))]
json.dump({n: [q for q in rows if len(q) == 3 or math.dist(q[1:3], q[3:5]) > 1e-3] for n, rows in R.items()}, open(sys.argv[2], 'w'), separators=(',', ':')); sys.exit(bool(short))
