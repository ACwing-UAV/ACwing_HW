"""Opens small gaps of the whole board at once: every track corner, via and small part may move, the topology and the 0/45/90 degree directions stay.
One linear program per round: least sum of missing distance, then least movement. usage: compact.py [rounds]   (rewrites routes.json and placement.json; then make.sh, full.sh)"""
import collections, json, math, sys
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
from shapely.geometry import LineString, Point, box
from shapely.ops import nearest_points
from shapely.strtree import STRtree
import design as d, geom, plan, rt
HOLE, H2H, SAME = .15, .2, .152; REACH, STEP, LIMIT = .24, .06, .45
MOVE = lambda r: r[0] in 'RC' and abs(pos[r][0]) < 17.6 and abs(pos[r][1]) < 6.3 or r.startswith('RN') and abs(pos[r][1]) < 6.3 or r[:2] == 'TP' and abs(pos[r][0]) < 17.6 and abs(pos[r][1]) < 6.3         # small parts of the centre
R = json.load(open('routes.json')); pos = json.load(open('placement.json')); P0 = {r: list(p) for r, p in pos.items()}; ALL = rt.ALL; net = lambda r, k: d.PARTS[r]['pins'].get(k) or r + k
ring_in = lambda n, l, v, fl: l in fl or n == 'GND' and not (l == 4 and abs(v) < 6.3)
def build():
    """Nodes (corners and vias of one net that coincide), tracks between nodes, vias."""
    N, seg, via = [], [], []; idx = collections.defaultdict(list)
    def node(n, x, y):
        c = (round(x / .01), round(y / .01))
        for i in range(c[0] - 1, c[0] + 2):
            for j in range(c[1] - 1, c[1] + 2):
                for k in idx[n, i, j]:
                    if math.dist(N[k][1:3], (x, y)) < .0045: return k
        N.append([n, x, y]); idx[n, c[0], c[1]].append(len(N) - 1); return len(N) - 1
    for n, rows in R.items():
        for q in rows:
            if len(q) == 3: via.append((node(n, *q[1:]), q[0]))
        for q in rows:
            if len(q) == 5:
                a, b = node(n, *q[1:3]), node(n, *q[3:5])
                if a != b and (q[0], a, b) not in seg and (q[0], b, a) not in seg: seg.append((q[0], a, b))
    return N, seg, list(dict(via).items())
def one(N, seg, via, final=False):
    nn = len(N); parts = [r for r in pos if MOVE(r)]; pi = {r: nn + i for i, r in enumerate(parts)}; nv = 2 * (nn + len(parts)); X = np.array([q[1:] for q in N])
    eq, eqb, ub, ubb = [], [], [], []; lo = np.full(nv, -STEP); hi = np.full(nv, STEP)
    for r, i in pi.items():
        for a in (0, 1): lo[2 * i + a] = max(-STEP, P0[r][a] - LIMIT - pos[r][a]); hi[2 * i + a] = min(STEP, P0[r][a] + LIMIT - pos[r][a])
    fixed = set(); pv = [(n, u, v) for n, u, v, *_ in plan.VIAS]; ends = collections.defaultdict(list)
    for n, l, w, a, b in plan.SEGS: pv += [(n, *a), (n, *b)]
    for n, u, v in pv: ends[n].append((u, v))
    for i, (n, x, y) in enumerate(N):
        if any(math.dist((x, y), q) < .03 for q in ends[n]) or x > 16.95: fixed.add(i)
    for i in fixed: lo[2 * i:2 * i + 2] = hi[2 * i:2 * i + 2] = 0
    def row(c, b, e=False): (eq if e else ub).append(c); (eqb if e else ubb).append(b)
    dirs = []; deg = collections.Counter()
    for l, a, b in seg:
        v = X[b] - X[a]; t = round(math.atan2(v[1], v[0]) / (math.pi / 4)) * math.pi / 4; u = np.array([math.cos(t), math.sin(t)]); m = np.array([-u[1], u[0]]); dirs.append(u); deg[a] += 1; deg[b] += 1
        if not (a in fixed and b in fixed):
            row([(2 * b, m[0]), (2 * b + 1, m[1]), (2 * a, -m[0]), (2 * a + 1, -m[1])], -m @ v, True); row([(2 * a, u[0]), (2 * a + 1, u[1]), (2 * b, -u[0]), (2 * b + 1, -u[1])], u @ v)
    bynet = collections.defaultdict(list); vn = {i for i, _ in via}
    for k, (l, a, b) in enumerate(seg): bynet[N[a][0], l].append(k)
    lay = collections.defaultdict(set)
    for l, a, b in seg: lay[a].add(l); lay[b].add(l)
    for i, (n, x, y) in enumerate(N):                                              # an end on the middle of another track stays on it
        for l in (ALL if i in vn else lay[i]):
            for k in bynet[n, l]:
                _, a, b = seg[k]
                if i in (a, b): continue
                u = dirs[k]; m = np.array([-u[1], u[0]]); w = X[i] - X[a]; s = w @ u; L = (X[b] - X[a]) @ u
                if abs(w @ m) < .012 and .004 < s < L - .004 and not (i in fixed and a in fixed):
                    row([(2 * i, m[0]), (2 * i + 1, m[1]), (2 * a, -m[0]), (2 * a + 1, -m[1])], -m @ w, True)
                    row([(2 * a, u[0]), (2 * a + 1, u[1]), (2 * i, -u[0]), (2 * i + 1, -u[1])], s); row([(2 * i, u[0]), (2 * i + 1, u[1]), (2 * b, -u[0]), (2 * b + 1, -u[1])], L - s)
    obj = collections.defaultdict(list)                                          # layer -> (net, kind, vertices [(x, y, variable or None)], radius, shape, tag)
    padlist = []
    for r, p in pos.items():
        h = pi.get(r)
        for z in geom.pads(r, p):
            x0, y0, x1, y1 = z[1] - z[3] / 2, z[2] - z[4] / 2, z[1] + z[3] / 2, z[2] + z[4] / 2
            for l in ((0, 1) if r[0] == 'H' else (1 if p[3] == 'B' else 0,)):
                if r[0] == 'H' or r[:2] in ('TP', 'FI'): obj[l].append((net(r, z[0]), 'pad', [(z[1], z[2], h)], z[3] / 2, r))
                else: obj[l].append((net(r, z[0]), 'pad', [(a, b, h) for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], 0, r))
                padlist.append((net(r, z[0]), l, x0, y0, x1, y1, h))
        if r in pi or abs(p[0]) < 19 and abs(p[1]) < 7.5: c = geom.court(r, p); obj['court' + p[3]].append((r, 'court', [(a, b, h) for a, b in ((c[0], c[1]), (c[2], c[1]), (c[2], c[3]), (c[0], c[3]))], 0, r))
    for i, (n, x, y) in enumerate(N):                                              # an end in a pad stays in it and follows the part
        for m, l, x0, y0, x1, y1, h in padlist:
            if m == n and l in lay[i] and i not in vn and x0 - .001 <= x <= x1 + .001 and y0 - .001 <= y <= y1 + .001:
                for a, (c, c0, c1) in enumerate(((x, x0, x1), (y, y0, y1))):
                    g = min(.03, (c1 - c0) / 2 - .001); t = [(2 * i + a, 1)] + ([(2 * h + a, -1)] if h is not None else []); row(t, max(c1 - g - c, 0)); row([(j, -s) for j, s in t], max(c - c0 - g, 0))
                break
        else:
            if deg[i] == 1 and i not in vn: lo[2 * i:2 * i + 2] = np.maximum(lo[2 * i:2 * i + 2], -.02); hi[2 * i:2 * i + 2] = np.minimum(hi[2 * i:2 * i + 2], .02)
    for l, a, b in seg: obj[l].append((N[a][0], 'seg', [(*X[a], a), (*X[b], b)], rt.width(N[a][0], l) / 2, None))
    for i, _ in via:
        n, x, y = N[i]
        for l in ALL: obj[l].append((n, 'via', [(x, y, i)], .225 if l < 2 or ring_in(n, l, y, lay[i]) else 0, None)); obj[l].append((n, 'hole', [(x, y, i)], HOLE, None))
    for n, u, v, s, dr in plan.VIAS:
        for l in ALL: obj[l].append((n, 'via', [(u, v, None)], s / 2 if l < 2 or n == 'GND' and not (l == 4 and abs(v) < 6.3) or n == 'VBAT' and l in (2, 4) or n[0] == 'M' and l >= 2 and abs(v) > 6.2 else 0, None)); obj[l].append((n, 'hole', [(u, v, None)], HOLE, None))
    for n, l, w, a, b in plan.SEGS: obj[l if isinstance(l, int) else rt.LN.index(l)].append((n, 'seg', [(*a, None), (*b, None)], w / 2, None))
    def need(l, n, k, r, m, k2, r2):
        if k == 'court' or k2 == 'court': return .002 if n != m else None
        if k == 'hole' and k2 == 'hole': return H2H if l == 0 else None
        if (k == 'via' and r == 0) or (k2 == 'via' and r2 == 0): return None
        if n == m: return SAME if {k, k2} == {'via', 'pad'} and l < 2 else None
        if 'hole' in (k, k2): return .2
        return .2 if l >= 2 else .15
    sl = 0; slack = []; missing = []
    for l, o in obj.items():
        G = [LineString([v[:2] for v in q[2]]) if len(q[2]) == 2 else Point(q[2][0][:2]) if len(q[2]) == 1 else box(q[2][0][0], q[2][0][1], q[2][2][0], q[2][2][1]) for q in o]; t = STRtree(G)
        for i, q in enumerate(o):
            for j in t.query(G[i].buffer(q[3] + .24 + REACH + .3)):
                if j <= i: continue
                p = o[j]; w = need(l, q[0], q[1], q[3], p[0], p[1], p[3])
                if w is None: continue
                if all(v[2] is None or v[2] in fixed for v in q[2] + p[2]): continue
                dist = G[i].distance(G[j]); g = dist - q[3] - p[3]
                if g > w + REACH: continue
                if dist < 1e-6: missing.append((w + .2, l, q[0], q[1], p[0], p[1], q[2][0][:2])); continue
                if g < w - 5e-4: missing.append((w - g, l, q[0], q[1], p[0], p[1], q[2][0][:2]))
                a, b = nearest_points(G[i], G[j]); u = np.array([(b.x - a.x) / dist, (b.y - a.y) / dist]); best = None; cand = [u]
                for s in (q, p):
                    if s[1] == 'seg': e = np.array([s[2][1][0] - s[2][0][0], s[2][1][1] - s[2][0][1]]); e = e / (np.linalg.norm(e) or 1); cand += [np.array([-e[1], e[0]]), np.array([e[1], -e[0]])]
                    if s[1] in ('pad', 'court'): cand += [np.array(z, float) for z in ((1, 0), (-1, 0), (0, 1), (0, -1))]
                for c in cand:
                    f = min(c @ v[:2] for v in p[2]) - max(c @ v[:2] for v in q[2])
                    if best is None or f > best[0] + 1e-6: best = (f, c)
                u = best[1]; slack.append(5 if l in ('courtF', 'courtB') else 1); sl += 1
                for va in q[2]:
                    for vb in p[2]:
                        h = u @ (np.array(vb[:2]) - va[:2]) - q[3] - p[3]
                        if h > w + 2.9 * STEP: continue
                        row([(2 * va[2] + e, u[e]) for e in (0, 1) if va[2] is not None] + [(2 * vb[2] + e, -u[e]) for e in (0, 1) if vb[2] is not None] + [(-sl, -1)], h - w - 4e-4)
    print('gaps too small %d, sum %.3f' % (len(missing), sum(m[0] for m in missing)), flush=True)
    if final or not missing: return missing
    tot = nv + sl + nv                                                           # moves, missing distances, size of the moves
    def mat(rows, extra=()):
        I, J, V = [], [], []
        for i, r in enumerate(rows):
            for j, v in r: I.append(i); J.append(j if j >= 0 else nv - j - 1); V.append(v)
        return coo_matrix((V, (I, J)), (len(rows), tot)).tocsr()
    for i in range(nv): ub.append([(i, 1), (-(sl + i + 1), -1)]); ubb.append(0); ub.append([(i, -1), (-(sl + i + 1), -1)]); ubb.append(0)
    c = np.concatenate([np.zeros(nv), 100. * np.array(slack), np.full(nv, .02)])
    s = linprog(c, mat(ub), ubb, mat(eq), eqb, list(zip(np.concatenate([np.minimum(lo, hi), np.zeros(sl + nv)]), np.concatenate([hi, np.full(sl + nv, 9.)]))), method='highs')
    if s.status: print('no solution', s.message); return missing
    x = s.x
    for i in range(nn): N[i][1] += x[2 * i]; N[i][2] += x[2 * i + 1]
    for r, i in pi.items(): pos[r][0] += x[2 * i]; pos[r][1] += x[2 * i + 1]
    print('   predicted sum %.3f, largest move %.3f' % (x[nv:nv + sl].sum(), abs(x[:nv]).max()), flush=True); return missing
if __name__ == '__main__':
    for k in range(int(sys.argv[1]) if len(sys.argv) > 1 else 12):
        N, seg, via = build(); m = one(N, seg, via); f4 = lambda x: round(float(x), 4)
        if not m: break
        R = {n: [] for n in R}; [R[N[i][0]].append([c, f4(N[i][1]), f4(N[i][2])]) for i, c in via]; [R[N[a][0]].append([l, f4(N[a][1]), f4(N[a][2]), f4(N[b][1]), f4(N[b][2])]) for l, a, b in seg if math.dist(N[a][1:], N[b][1:]) > 2e-4]
        for r in pos: pos[r][0], pos[r][1] = f4(pos[r][0]), f4(pos[r][1])
        json.dump(R, open('routes.json', 'w'), separators=(',', ':')); json.dump(pos, open('placement.json', 'w'), indent=1)
    N, seg, via = build(); m = one(N, seg, via, True); [print('  %.3f' % q[0], q[1], *q[2:6], [round(float(z), 2) for z in q[6]]) for q in sorted(m, key=lambda q: -q[0])[:60]]
