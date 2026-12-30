"""Planned copper, router for the other nets, ground stitching. usage: copper.py <board> plan|route|apply|stitch   (apply: saved routes as they are, no router)

route [routes.json]  starts from saved routes; ROUTER_FIX=1 + a pattern as 4th argument routes only the named nets, the others stand.
"""
import json, math, os, re, subprocess, sys, uuid
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import design as d
import plan as pl
from boardfile import *
BOARD, STEP = sys.argv[1:3]; NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-61a4f1f0e0%02d' % {'plan': 0, 'route': 1, 'apply': 1, 'stitch': 2}[STEP]); W = '/tmp/escm_build'
uv = lambda p: (p[0] - 150, 100 - p[1]); new = []; uid = lambda: str(uuid.uuid5(NS, str(len(new))))
def seg(n, a, b, w, l): new.append('\t(segment (start %.4f %.4f) (end %.4f %.4f) (width %g) (layer "%s") (net "%s") (uuid "%s"))' % (150 + a[0], 100 - a[1], 150 + b[0], 100 - b[1], w, l, n, uid()))
def via(u, v, n='GND', size=.45, drill=.2): new.append('\t(via (at %.4f %.4f) (size %g) (drill %g) (layers "F.Cu" "B.Cu") (remove_unused_layers yes) (keep_end_layers yes) (net "%s") (uuid "%s"))' % (150 + u, 100 - v, size, drill, n, uid()))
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

LN = ('F.Cu', 'B.Cu', 'In3.Cu', 'In4.Cu'); LI = {l: i for i, l in enumerate(LN)}; S = {0: 0, 5: 1}
WIDTH = {'GND': .25, 'VBAT': .3, 'V10': .25, '3V3': .2, 'SNS_P': .15, 'SNS_N': .15}
for n in {n for p in d.PARTS.values() for n in p['pins'].values() if n}:
    if re.match(r'(G[HL]|D[HL]|BS)[ABC]\d|M\d[ABC]$', n): WIDTH[n] = .22
    if n[:3] == 'SW_': WIDTH[n] = .4
def clr(n): return .15 if re.match(r'(VBAT|SW_|CB_|M\d[ABC]$|G[HL][ABC]|D[HL][ABC]|BS)', n) else .13 if n in ('GND', '3V3', 'V10') else .12
if STEP == 'apply':
    for n, rows in json.load(open(sys.argv[3])).items(): [via(q[1], q[2], n) if len(q) == 3 else seg(n, q[1:3], q[3:5], max(WIDTH.get(n, .13), .15 if q[0] >= 2 else 0), LN[q[0]]) for q in rows]
    save(); print('routed items', len(new)); sys.exit()
def slabs(poly, st=.1):
    """Polygon as horizontal boxes (exact where the sides are upright)."""
    P = Polygon(poly); ys = sorted({y for _, y in poly}); out = []
    for a, b in zip(ys, ys[1:]):
        mid = P.intersection(box(-99, a, 99, b)); up = mid.equals(mid.envelope) if mid.geom_type == 'Polygon' else False; m = 1 if up else max(1, math.ceil((b - a) / st))
        for i in range(m):
            c, e = a + (b - a) * i / m, a + (b - a) * (i + 1) / m; g = P.intersection(LineString([(-99, (c + e) / 2), (99, (c + e) / 2)]))
            for q in getattr(g, 'geoms', [g]):
                if q.length > 0: x0, _, x1, _ = q.bounds; out.append((x0, c, x1, e))
    return out
if STEP == 'route':
    nets = sorted({n for p in d.PARTS.values() for n in p['pins'].values() if n} - {'VBAT_IN'}); PLANE = ('GND', 'VBAT')
    rank = lambda n: (0 if re.match(r'G[HL]|D[HL]|BS', n) else 1 if re.match(r'M\d[ABC]$', n) else 2 if re.match(r'SW_|CB_', n) else 3 if n in PLANE else 4 if n == 'V10' else 5 if re.match(r'B[ABCN]\d', n) else 6 if n != '3V3' else 7, n)
    START = json.load(open(sys.argv[3])) if len(sys.argv) > 3 and os.path.exists(sys.argv[3]) else {}
    FIXED = {n: q for n, q in START.items() if not re.match(sys.argv[4], n)} if os.environ.get('ROUTER_FIX') else {}; nets = [n for n in nets if not FIXED or n not in FIXED]
    nets.sort(key=rank); ids = {n: i + 1 for i, n in enumerate(nets)}; extra = {}; nid = lambda n: ids.get(n) or extra.setdefault(n, len(ids) + 1 + len(extra)); combos, out, lines = [], [], []
    def cls(*c):
        if c not in combos: combos.append(c)
        return combos.index(c)
    P = lambda *a: out.append(' '.join(str(round(x, 4)) if isinstance(x, float) else str(x) for x in a)); ALL = range(4)
    for (r, k), qs in PAD.items():
        n = net_of((r, k)) or '%s-%s' % (r, k)
        for u, v, w, h, ls in qs:
            if r[0] == 'H': [P('K', l, 2, 0, u, v, u, v, 3.45 if l < 2 else 2.35) for l in ALL]; continue
            l = S[list(ls)[0]]
            if r[:3] == 'FID': P('K', l, 2, 0, u, v, u, v, 1.05); continue
            b = (u - w / 2, v - h / 2, u + w / 2, v + h / 2); P('O', l, nid(n), 1, *b, 0.0, clr(n)); P('K', l, 1, 1, *b, .11)
    for n, u, v, s, dr in pl.VIAS: [P('O', l, nid(n), 0, u, v, u, v, s / 2, .2 if l >= 2 else max(clr(n), .13)) for l in ALL]
    for n, l, w, a, b in pl.SEGS: P('O', LI[l], nid(n), 0, *map(float, a), *map(float, b), w / 2, .15)
    for l, p in pl.KEEP: [P('K', LI[x], 2, 1, *map(float, q), 0.0) for x in l for q in slabs(p)]
    for n, rows in FIXED.items():
        for q in rows:
            if len(q) == 3: [P('O', l, nid(n), 0, q[1], q[2], q[1], q[2], .225, .2 if l >= 2 else max(clr(n), .13)) for l in ALL]
            else: P('O', q[0], nid(n), 0, *map(float, q[1:]), max(WIDTH.get(n, .13), .15 if q[0] >= 2 else 0) / 2, .2 if q[0] >= 2 else clr(n))
    zone = {}
    for n, layers, prio, poly in pl.AREAS:                                              # power areas belong to their net
        if prio < 4: continue
        for l in layers:
            if l in LI: zone.setdefault(n, []).append((LI[l], Polygon(poly), poly)); [P('O', LI[l], nid(n), 1, *map(float, q), 0.0, .2) for q in slabs(poly)]
    for s in (1, -1):
        for b in ((-23., 6.2, 16.7, 20.), (-17.0, 6.2, 23., 20.), (17., -6.6, 23., 6.6)): y = sorted((s * b[1], s * b[3])); P('K', 2, 2, 1, float(b[0]), float(y[0]), float(b[2]), float(y[1]), 0.0)          # In3: VBAT outside the centre
        P('K', 3, 2, 1, -17.0, float(min(s * 6.15, s * 20)), 17.0, float(max(s * 6.15, s * 20)), 0.0)
        for l in (0, 1): P('K', l, 2, 1, -17.0, float(min(s * 11.9, s * 20)), 17.0, float(max(s * 11.9, s * 20)), 0.0)
    for a, c in zip(pl.OUTL, pl.OUTL[1:] + pl.OUTL[:1]): [P('K', l, 2, 0, *map(float, a), *map(float, c), .32) for l in ALL]
    for n in nets:
        w = WIDTH.get(n, .13); items = []; ready = 0
        for (r, k), qs in PAD.items():
            if net_of((r, k)) != n or (r, k) in {('R3', '1'), ('R4', '1'), ('R5', '1'), ('R6', '1')}: continue                # Kelvin taps are planned copper
            for u, v, x, h, ls in qs:
                if r[:2] == 'TP': x = h = .72 * x
                l = S[list(ls)[0]]; g = box(u - x / 2, v - h / 2, u + x / 2, v + h / 2)
                if any(m == l and p.intersection(g).area > .5 * g.area for m, p, _ in zone.get(n, [])) or (r[0] == 'U' and k in ('29', '25')): ready += 1; continue
                items.append((l, (u, v, x, h)))
        vias = [(l, (u, v)) for m, u, v, *_ in pl.VIAS if m == n for l in ((0, 1) if n in PLANE else ALL)]
        have = [(l, b) for l, p, poly in zone.get(n, []) if l < 2 for b in slabs(Polygon(poly).buffer(-.12, join_style=2).exterior.coords[:-1], .3)] if n not in PLANE else []
        groups = [[i] for i in items]
        if n in PLANE: groups.insert(0, vias)                                                   # copper that exists already
        elif vias or have: groups.insert(0, vias + [('b', l, b) for l, b in have])
        if len(groups) < 2: continue
        lc = {'VBAT': (1, 1, 99, 99), 'GND': (1, 1, 99, 99), 'SW_G': (9, 1, 99, 99), 'SW_3': (9, 1, 99, 99), 'CB_G': (9, 1, 99, 99), 'CB_3': (9, 1, 99, 99)}.get(n, (1, 1, 1.1, 1.6) if n[0] not in 'GDB' or n[:2] in ('BA', 'BB', 'BC', 'BN') else (1, 1.05, 1.15, 1.8))
        q = ['NET %d %s %d %d %g %g %g %g %g %g %g %d %d %d %d %d' % (ids[n], n, cls(w / 2, clr(n), 0), cls(.225, max(clr(n), .13), 1), w, clr(n), *lc, .6 if n in PLANE else 1.0, 99, 0, 0, int(n in PLANE), len(groups))]
        for g in groups:
            q.append(str(len(g)))
            for it in g:
                if it[0] == 'b': q.append('%d 1 %.4f %.4f %.4f %.4f' % (it[1], *it[2]))
                elif len(it[1]) == 2: q.append('%d 0 %.4f %.4f %.4f %.4f' % (it[0], *it[1], *it[1]))
                else: l, (u, v, x, h) = it; a, b = max(x / 2 - w / 2, .03), max(h / 2 - w / 2, .03); q.append('%d 1 %.4f %.4f %.4f %.4f' % (l, u - a, v - b, u + a, v + b))
        lines += q
    used = {int(x.split()[1]) for x in lines if x[:3] == 'NET'}
    if not FIXED:
        skip = re.compile(sys.argv[4]) if len(sys.argv) > 4 else None
        for n, rows in START.items():
            if n not in ids or ids[n] not in used or skip and skip.match(n): continue
            for q in rows:
                a, b = (q[1], q[2]), (q[3], q[4]) if len(q) > 3 else (q[1], q[2]); m = max(abs(round((b[0] - a[0]) / .05)), abs(round((b[1] - a[1]) / .05)))
                lines += ['I %d %d %.4f %.4f' % (ids[n], q[0], a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(m + 1)] if m else ['I %d %d %.4f %.4f' % (ids[n], l, *a) for l in (0, 1)]
                lines.append('I %d -1 0 0' % ids[n])
    open(W + '/router.in', 'w').write('\n'.join(['923 803 0.05 -23.05 -20.05 %d %d' % (len(combos), len(nets))] + ['%g %g %d' % c for c in combos] + out + lines + ['END\n'])); print('nets', len(used), 'classes', len(combos))
    if os.environ.get('ROUTER_DRY'): sys.exit()
    r = subprocess.run([W + '/router'], stdin=open(W + '/router.in'), stdout=subprocess.PIPE, stderr=open(W + '/router.log', 'w'), text=True); r.stderr = open(W + '/router.log').read(); assert r.returncode == 0, (r.returncode, r.stderr[-600:])
    e = r.stderr.split('\n'); print('\n'.join(x for i, x in enumerate(e) if 'iteration' not in x or i % 10 == 0)); print([x for x in e if 'iteration' in x][-1])
    name = {i: n for n, i in ids.items()}; cur = []; done = set()
    def flush(k):
        i = 0; n = name[k]
        global done
        while i + 1 < len(cur):
            a, b = cur[i], cur[i + 1]
            if a[0] != b[0]:
                if (n, *a[1:]) not in done: via(a[1], a[2], n); done.add((n, *a[1:]))
                i += 1; continue
            j = i + 1; dx, dy = b[1] - a[1], b[2] - a[2]
            while j + 1 < len(cur) and cur[j + 1][0] == a[0] and abs(cur[j + 1][1] - cur[j][1] - dx) < 1e-6 and abs(cur[j + 1][2] - cur[j][2] - dy) < 1e-6: j += 1
            seg(n, a[1:], cur[j][1:], max(WIDTH.get(n, .13), .15 if a[0] >= 2 else 0), LN[a[0]]); i = j
    for ln in r.stdout.split('\n'):
        if not ln: continue
        k, l, x, y = ln.split()
        if l == '-1': flush(int(k)); cur = []
        else: cur.append((int(l), float(x), float(y)))
    save(); print('routed items', len(new)); sys.exit()

# stitching: a ground via wherever the outer pours are free
R = .225; obs = []
for k, qs in PAD.items():
    for u, v, w, h, ls in qs: obs.append(box(u - w / 2, v - h / 2, u + w / 2, v + h / 2).buffer(R + (1.45 if k[0][0] == 'H' else .6 if k[0][:3] == 'FID' else .125 if net_of(k) == 'GND' else .2)))
for a, c, w, l, n in TR: obs.append(LineString([uv(a), uv(c)]).buffer(R + w / 2 + (.11 if n == 'GND' else .2)))
for p, n, s, dr in VS: obs.append(Point(uv(p)).buffer(R + s / 2 + (.13 if n == 'GND' else .2)))
for n, layers, prio, poly in pl.AREAS:
    if n != 'GND' and prio >= 4: obs.append(Polygon(poly).buffer(R + .2))
gnd = [unary_union([Polygon([uv(q) for q in p]).buffer(0) for n, k, p in FILL if n == 'GND' and k == l]) for l in (0, 5)]
free = gnd[0].buffer(-.24).union(gnd[1].buffer(-.24)).difference(unary_union(obs)); have = [uv(p) for p, n in VI if n == 'GND']; step = .25
for i in range(-92, 93):
    for j in range(-80, 81):
        q = (i * step, j * step)
        if min((math.dist(q, h) for h in have), default=9) > 1.5 and free.contains(Point(q)): via(*q); have.append(q)
save(); print('stitching vias', len(new))
