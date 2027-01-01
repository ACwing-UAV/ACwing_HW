"""Router problem from placement and planned copper; whole board or the pattern half (channels 4 and 3, the others are its copy moved by 17.1 mm),
or only channel 4 with its images as neighbours (sym): the common lines then end in a via and are laid on In3 afterwards.

solve(pos, half, sym, start, it) -> dict(routes, score, fails, hot, log).  routes: {net: [[layer, u, v] = via | [layer, u0, v0, u1, v1]]}
"""
from work import WORK
import json, math, os, re, subprocess
from shapely.geometry import LineString, Polygon, box
import design as d
import plan as pl
from geom import pads
LN = ('F.Cu', 'B.Cu', 'In3.Cu', 'In4.Cu') + ('In2.Cu',)                       # In2 last: only the common lines, only in the centre
LI = {l: i for i, l in enumerate(LN)}; ALL = range(len(LN)); PLANE = ('GND', 'VBAT'); H = .05
WIDTH = {'GND': .25, 'VBAT': .3, 'V10': .2, '3V3': .15, 'SNS_P': .15, 'SNS_N': .15}
for _n in {n for p in d.PARTS.values() for n in p['pins'].values() if n}:
    if re.match(r'(G[HL]|D[HL]|BS)[ABC]\d|M\d[ABC]$', _n): WIDTH[_n] = .18
    if _n[:3] == 'SW_': WIDTH[_n] = .3
def width(n, l): return max(WIDTH.get(n, .15), float(os.environ.get('IWID', .16)) if l >= 2 else 0)                 # JLCPCB, 2 oz inside: 0.15 or 0.16 mm, their pages differ
def clr(n): return .15                                                            # JLCPCB, multilayer, 2 oz outside: 0.15 / 0.15 mm
IGAP = float(os.environ.get('IGAP', .217))                                                                      # 0.20 mm gap on the inner layers; tracks are 0.16 mm wide there, the classes count 0.13
EPAD = {('U%d1' % k, '29') for k in range(1, 5)} | {('U%d2' % k, '25') for k in range(1, 5)}
PORT = {'3V3': 1.6, 'V10': -1.6, 'CUR': 2.4, 'VSNS': 2.8, 'TLM': -2.4, 'M4': 3.4, 'M3': -3.4, 'M2': 3.0, 'M1': -3.0}      # In3: where the common lines cross the borders of the halves
XL, XR = -17.1, 0.0
BUS = {'3V3': .4, 'V10': 1.1, 'CUR': 1.7, 'VSNS': 2.2, 'TLM': 2.7, 'MX4': 3.3, 'M4': 3.9}                              # the same for the one-channel pattern; the image runs at -v. MX = line that only passes (M1, M2)
def slabs(poly, st=.1):
    """Polygon as horizontal boxes (exact where the sides are upright)."""
    if getattr(poly, 'geom_type', '') == 'MultiPolygon': return [b for g in poly.geoms for b in slabs(g, st)]
    P = poly if hasattr(poly, 'bounds') else Polygon(poly); ys = sorted({round(y, 4) for _, y in P.exterior.coords}); out = []
    for a, b in zip(ys, ys[1:]):
        mid = P.intersection(box(-99, a, 99, b)); up = mid.geom_type == 'Polygon' and abs(mid.area - mid.envelope.area) < 1e-6; m = 1 if up else max(1, math.ceil((b - a) / st))
        for i in range(m):
            c, e = a + (b - a) * i / m, a + (b - a) * (i + 1) / m; g = P.intersection(LineString([(-99, (c + e) / 2), (99, (c + e) / 2)]))
            for q in getattr(g, 'geoms', [g]):
                if q.length > 0: x0, _, x1, _ = q.bounds; out.append((x0, c, x1, e))
    return out
_AR = [(n, [LI[l] for l in layers if l in LI], prio, Polygon(poly), slabs(poly), [b for b in slabs(Polygon(poly).buffer(-.12, join_style=2), .3)] if prio >= 4 else []) for n, layers, prio, poly in pl.AREAS]


def touched(rows, q):
    """Inner layers on which copper of the net meets the via q: only there it keeps its ring."""
    return {z[0] for z in rows if len(z) == 5 and z[0] >= 2 and min(math.dist(z[1:3], q[1:]), math.dist(z[3:5], q[1:])) < .03}
def solve(pos, half=False, sym=False, start=None, it=60, work=(WORK + '/w'), fixed=None, exe=os.environ.get('ROUTER_EXE') or (WORK + '/router%d') % len(LN), env=None, dry=False, extra_vias=(), pre=None, ready=()):
    half = half or sym; PLANEQ = PLANE + (tuple(BUS) if sym else ()); buses = {}                                 # in the pattern the common lines end in a via, In2 carries them afterwards
    PV = list(pl.VIAS) + [(n, u, v, .45, .2) for n, u, v in extra_vias]
    os.makedirs(work, exist_ok=True); start, fixed, pre = start or {}, fixed or {}, pre or {}
    ox, oy, W, HH = (-17.55, -7.55, 361, 303) if half else (-23.05, -22.05, 923, 883); x1, y1 = ox + (W - 1) * H, oy + (HH - 1) * H
    near = lambda a, b, c, e, m=.7: not half or (c > ox - m and a < x1 + m and e > oy - m and b < y1 + m)
    PAD = {}
    for r, p in pos.items():
        for num, u, v, w, h, typ in pads(r, p):
            if near(u - w / 2, v - h / 2, u + w / 2, v + h / 2, 4.0 if r[0] == 'H' else .7): PAD.setdefault((r, num), []).append((u, v, w, h, 1 if p[3] == 'B' else 0))
    net_of = lambda k: d.PARTS[k[0]]['pins'].get(k[1]) or ''
    mine = lambda n: n not in fixed and (n in PLANEQ or n in BUS or re.search(r'4$', re.sub(r'(?<=^M4)[ABC]$', '', n)) if sym else not half or n in PLANE or n in PORT or re.search(r'[34]$', re.sub(r'(?<=^M[34])[ABC]$', '', n)))
    nets = sorted({n for (r, k) in PAD for n in [net_of((r, k))] if n and n != 'VBAT_IN' and mine(n)} | ({'M1', 'M2'} if half and not sym else {'MX4'} if sym and buses else set()))
    rank = lambda n: (0 if re.match(r'G[HL]|D[HL]|BS', n) else 1 if re.match(r'M\d[ABC]$', n) else 2 if re.match(r'SW_|CB_', n) else 3 if n in PLANE else 4 if n == 'V10' else 5 if re.match(r'B[ABCN]\d', n) else 6 if n != '3V3' else 7, n)
    nets.sort(key=rank); ids = {n: i + 1 for i, n in enumerate(nets)}; extra = {}; nid = lambda n: ids.get(n) or extra.setdefault(n, len(ids) + 1 + len(extra)); combos, out, lines = [(.1, .2, 2)], [], []
    def cls(*c):
        if c not in combos: combos.append(c)
        return combos.index(c)
    P = lambda *a: out.append(' '.join(str(round(x, 4)) if isinstance(x, float) else str(x) for x in a))
    for (r, k), qs in PAD.items():
        n = net_of((r, k)) or '%s-%s' % (r, k)
        for u, v, w, h, l in qs:
            if r[0] == 'H': [P('K', i, 2, 0, u, v, u, v, 3.45 if i < 2 else 2.35) for i in ALL]; continue
            if r[:3] == 'FID': P('K', l, 2, 0, u, v, u, v, 1.05); continue
            b = (u - w / 2, v - h / 2, u + w / 2, v + h / 2); P('O', l, nid(n), 1, *b, 0.0, clr(n)); P('K', l, 1, 1, *b, .11)
    for n, u, v, s, dr in PV:
        if near(u, v, u, v): [P('O', l, nid(n), 0, float(u), float(v), float(u), float(v), s / 2 + (.01 if l >= 2 and n == 'GND' else 0) if l < 2 or n in ('GND', '3V3', 'V10') and not (n == 'GND' and l == 4) or s < .5 and n not in ('VBAT',) or (n[0] == 'M' and l == 3) else dr / 2, IGAP if l >= 2 else clr(n)) for l in ALL]
    if sym:
        for n, u, v, s, dr in PV:
            for o in (17.1, -17.1):
                if (u + o < XL or u + o > XR) and near(u + o, v, u + o, v): m = n if n in PLANE else n + '*'; [P('O', l, nid(m), 0, float(u + o), float(v), float(u + o), float(v), s / 2 if l < 2 or n == 'GND' or (n[0] == 'M' and l == 3) else dr / 2, IGAP if l >= 2 else clr(n)) for l in ALL]
    for n, l, w, a, b in pl.SEGS:
        if near(min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])): P('O', LI[l], nid(n), 0, *map(float, a), *map(float, b), w / 2, .13)
    if not half:
        for l, p in pl.KEEP: [P('K', LI[x], 2, 1, *map(float, q), 0.0) for x in l for q in slabs(p)]
    for n, rows in fixed.items():
        for q in rows:
            if len(q) == 3: fl = touched(rows, q); [P('O', l, nid(n), 0, *map(float, (q[1], q[2], q[1], q[2])), .225 if l < 2 or l in fl or n == 'GND' and l != 4 else .1, IGAP if l >= 2 else clr(n)) for l in ALL]
            else: P('O', q[0], nid(n), 0, *map(float, q[1:]), width(n, q[0]) / 2, IGAP if q[0] >= 2 else clr(n))
    for n, rows in pre.items():                                                             # copper of the common lines inside the channels
        for q in rows:
            if len(q) == 3: [P('O', l, nid(n), 0, *map(float, (q[1], q[2], q[1], q[2])), .1 if l == 4 and n == 'GND' else .225, IGAP if l >= 2 else clr(n)) for l in ALL]
            else: P('O', q[0], nid(n), 0, *map(float, q[1:]), width(n, q[0]) / 2, IGAP if q[0] >= 2 else clr(n))
    zone = {}
    for n, layers, prio, poly, sl, inner in _AR:                                       # power areas belong to their net
        if prio < 4 or not near(*poly.bounds): continue
        for l in layers: zone.setdefault(n, []).append((l, poly, inner)); [P('O', l, nid(n), 1, *map(float, q), 0.0, .2) for q in sl if near(*q)]
    for l, bs in ((2, ((-23., 6.2, 23., 22.), (-17.0, -22., 17.2, -6.2), (17.2, -12., 19.15, -4.15))), (4, ((-23., 6.2, 23., 22.), (-23., -22., 23., -6.2), (-23., -6.3, -17.2, 6.3), (17.0, .1, 23., 6.3), (17.0, -6.3, 23., -3.85))), (3, ((17.1, -14., 23., -.9),) if os.environ.get('GND4') else ())):      # battery areas of In3 and In2
        for b in bs: P('K', l, 0, 1, *b, 0.0)
    for s in (1, -1):
        P('K', 3, 0, 1, -17.0, float(min(s * 6.15, s * 22)), 17.0, float(max(s * 6.15, s * 22)), 0.0)
        for l in (0, 1): P('K', l, 2, 1, -17.0, float(min(s * 11.9, s * 22)), 17.0, float(max(s * 11.9, s * 22)), 0.0)
    for a, c in zip(pl.OUTL, pl.OUTL[1:] + pl.OUTL[:1]): [P('K', l, 2, 0, *map(float, a), *map(float, c), .32) for l in ALL if not half]
    if half and not sym: [P('K', l, 2, 1, x0, -9.0, x2, 9.0, .065) for l in ALL for x0, x2 in ((-30., XL), (XR, 30.))]                      # borders of the pattern; the common lines end 0.2 mm before them
    used = 0
    for n in nets:
        w = WIDTH.get(n, .13); items = []
        for (r, k), qs in PAD.items():
            if net_of((r, k)) != n or (r, k) in pl.READY or (r, k) in ready or (r, k) in {('R3', '1'), ('R4', '1'), ('R5', '1'), ('R6', '1')} or half and not XL < qs[0][0] < XR or sym and not re.match(r'(U|R|C|RN|TP|Q)4', r): continue                # Kelvin taps are planned copper
            for u, v, x, h, l in qs:
                if r[:2] == 'TP': x = h = .72 * x
                g = box(u - x / 2, v - h / 2, u + x / 2, v + h / 2)
                if any(m == l and p.intersection(g).area > .5 * g.area for m, p, _ in zone.get(n, [])) or (r, k) in EPAD: continue
                items.append((l, (u, v, x, h)))
        vias = [(l, (u, v)) for m, u, v, *_ in pl.VIAS if m == n and near(u, v, u, v, -.2) for l in ((0, 1) if n in PLANE else ALL)]
        have = [(l, b) for l, p, bs in zone.get(n, []) if l < 2 for b in bs if near(*b, -.2)] if n not in PLANE else []
        groups = [[i] for i in items] + ([[(l, (q[1], q[2])) for l in ALL] for q in pre.get(n, []) if len(q) == 3] if n not in PLANE else [])
        if n in PLANE: vias += [(l, (q[1], q[2])) for q in pre.get(n, []) if len(q) == 3 for l in (0, 1)]
        ev = [[(l, (float(u), float(v))) for l in ALL] for m, u, v in extra_vias if m == n]
        if n in PLANE: vias += [t for g in ev for t in g if t[0] < 2]
        else: groups += ev
        if half and not sym and n in PORT:
            groups.append([(2, (XL + .2, PORT[n]))])
            if n[0] != 'M' or n in ('M1', 'M2'): groups.append([(2, (XR - .2, PORT[{'M2': 'M4', 'M1': 'M3'}.get(n, n)]))])
        if sym and n in buses: groups += [[(2, (XL, BUS[n]))]] + ([[(2, (XR, BUS[n]))]] if n != 'M4' else [])
        if n in PLANEQ: groups.insert(0, vias)                                                   # copper that exists already
        elif vias or have: groups.insert(0, vias + [('b', l, b) for l, b in have])
        if len(groups) < 2: continue
        if sym: I3 = float(os.environ.get('IN3', 1.1)); lc4 = (1, 1, 99, 99) if n in PLANEQ else (1.2, 1.2, 1.0, 1.0) if n in buses else (1, 1, I3, 1.1) if not re.match(r'G[HL]|D[HL]|BS', n) else (1, 1.05, I3, 1.3)
        lc5 = () if len(LN) == 4 else (99,) if n in PLANE or n[:3] in ('SW_', 'CB_') else (9,) if sym else (float(os.environ.get('IN2', .9)),)           # In2 is kept for the common lines
        lc = {'VBAT': (1, 1, 99, 99), 'GND': (1, 1, 99, 99), 'SW_G': (9, 1, 99, 99), 'SW_3': (9, 1, 99, 99), 'CB_G': (9, 1, 99, 99), 'CB_3': (9, 1, 99, 99)}.get(n, (1, 1, float(os.environ.get('IN3C', 1.0)), float(os.environ.get('IN4C', 1.3))) if not re.match(r'G[HL]|D[HL]|BS', n) else (1, 1.05, 1.1, 1.5)); used += 1
        q = ['NET %d %s %d %d %g %g %s %g %d %d %d %d %d' % (ids[n], n, cls(w / 2, clr(n), 0), cls(.225, clr(n), 1), w, clr(n), ' '.join('%g' % x for x in (*(lc4 if sym else lc), *lc5)), .6 if n in PLANEQ else .8, 99, 0, int(sym and n in buses and n[0] != 'M'), int(n in PLANEQ), len(groups))]
        for g in groups:
            q.append(str(len(g)))
            for t in g:
                if t[0] == 'b': q.append('%d 1 %.4f %.4f %.4f %.4f' % (t[1], *t[2]))
                elif len(t[1]) == 2: q.append('%d 0 %.4f %.4f %.4f %.4f' % (t[0], *t[1], *t[1]))
                else: l, (u, v, x, h) = t; a, b = max(x / 2 - w / 2, .03), max(h / 2 - w / 2, .03); q.append('%d 1 %.4f %.4f %.4f %.4f' % (l, u - a, v - b, u + a, v + b))
        lines += q; g0 = start.get(n, [])
        for q in g0:
            a, b = (q[1], q[2]), (q[3], q[4]) if len(q) > 3 else (q[1], q[2]); m = max(abs(round((b[0] - a[0]) / H)), abs(round((b[1] - a[1]) / H)))
            if m: lines += ['I %d %d %.4f %.4f' % (ids[n], q[0], a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(m + 1)]
            else: ls = (q[0] // 10, q[0] % 10); lines += ['I %d %d %.4f %.4f' % (ids[n], l, *a) for l in ls]
            lines.append('I %d -1 0 0' % ids[n])
    open(work + '/router.in', 'w').write('\n'.join(['%d %d %g %g %g %d %d' % (W, HH, H, ox, oy, len(combos), len(nets))] + ['%g %g %d' % c for c in combos] + out + lines + ['END\n']))
    if dry: return
    r = subprocess.run([exe], stdin=open(work + '/router.in'), stdout=subprocess.PIPE, stderr=open(work + '/router.log', 'w'), text=True, env={**os.environ, 'ROUTER_IT': str(it), **({'ROUTER_SYM': '1'} if sym else {}), **(env or {})}); assert r.returncode == 0, r.returncode
    log = open(work + '/router.log').read(); name = {i: n for n, i in ids.items()}; routes, cur, done = {}, [], set(); hot = []
    def flush(k):
        i = 0; n = name[k]
        while i + 1 < len(cur):
            a, b = cur[i], cur[i + 1]
            if a[0] != b[0]:
                if (n, *a[1:]) not in done: routes.setdefault(n, []).append([10 * min(a[0], b[0]) + max(a[0], b[0]), a[1], a[2]]); done.add((n, *a[1:]))
                i += 1; continue
            j = i + 1; dx, dy = b[1] - a[1], b[2] - a[2]
            while j + 1 < len(cur) and cur[j + 1][0] == a[0] and abs(cur[j + 1][1] - cur[j][1] - dx) < 1e-6 and abs(cur[j + 1][2] - cur[j][2] - dy) < 1e-6: j += 1
            routes.setdefault(n, []).append([a[0], *a[1:], *cur[j][1:]]); i = j
    for ln in r.stdout.split('\n'):
        if not ln: continue
        k, l, x, y = ln.split()
        if l == '-1': flush(int(k)); cur = []
        else: cur.append((int(l), float(x), float(y)))
    for ln in log.split('\n'):
        if ln[:5] == 'HOT ': pass
        if ln.startswith('HOT '): _, n, l, x, y = ln.split(); hot.append((n, int(l), float(x), float(y)))
    m = re.search(r'FINAL cells (\d+) fail (\d+)', log); return dict(routes=routes, cells=int(m[1]), fails=int(m[2]), score=int(m[1]) + 60 * int(m[2]), hot=hot, log=log)
if __name__ == '__main__':
    import sys, time
    pos = json.load(open(pl.HERE + '/placement.json')); half = sys.argv[1] == 'half'; sym = sys.argv[1] == 'sym'; t = time.time(); s = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
    r = solve(pos, half, sym, s, int(sys.argv[2])); print('score', r['score'], 'cells', r['cells'], 'fails', r['fails'], '%.0f s' % (time.time() - t), flush=True); json.dump(r['routes'], open((WORK + '/%s.routes') % sys.argv[1], 'w'))
    if os.environ.get('SHORT'): sys.exit()
    import collections; print(collections.Counter(h[0] for h in r['hot']).most_common(30)); print(collections.Counter((h[1], round(h[2]), round(h[3])) for h in r['hot']).most_common(16)); print(sorted({x[:60] for x in r['log'].split('\n') if x[:4] == 'FAIL'})[:12])
