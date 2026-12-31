"""Planned copper, router for the other nets, ground stitching. usage: copper.py <board> plan|route|apply|stitch   (apply: saved routes as they are, no router)"""
import json, math, os, re, subprocess, sys, uuid
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
import design as d
import plan as pl
from boardfile import *
BOARD, STEP = sys.argv[1:3]; NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0e0%02d' % {'plan': 0, 'route': 1, 'apply': 1, 'stitch': 2}[STEP]); W = '/tmp/esc4'
uv = lambda p: (p[0] - 150, 100 - p[1]); new = []; uid = lambda: str(uuid.uuid5(NS, str(len(new))))
def seg(n, a, b, w, l): new.append('\t(segment (start %.4f %.4f) (end %.4f %.4f) (width %g) (layer "%s") (net "%s") (uuid "%s"))' % (150 + a[0], 100 - a[1], 150 + b[0], 100 - b[1], w, l, n, uid()))
def via(u, v, n='GND'): new.append('\t(via (at %.4f %.4f) (size 0.45) (drill 0.2) (layers "F.Cu" "B.Cu") (remove_unused_layers yes) (keep_end_layers yes) (net "%s") (uuid "%s"))' % (150 + u, 100 - v, n, uid()))
def save():
    i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i; t = '\n'.join(new)
    t = re.sub(r'\t\((segment|via) (.*)\)$', lambda m: '\t(%s\n%s\n\t)' % (m[1], '\n'.join('\t\t' + x for x in re.findall(r'\((?:[^()]|\([^()]*\))*\)', m[2]))), t, flags=re.M); open(BOARD, 'w').write(T[:i] + '\n' + t + T[i:])
net_of = lambda k: d.PARTS[k[0]]['pins'].get(k[1]) or ''
xy = lambda p: ' '.join('(xy %.4f %.4f)' % (150 + x, 100 - y) for x, y in p)
def keepout(name, layers, p): new.append('\t(zone (net "") (layers %s) (uuid "%s") (name "%s") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.15) (keepout (tracks allowed) (vias allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (polygon (pts %s)))' % (' '.join('"%s"' % l for l in layers), uid(), name, xy(p)))

if STEP == 'plan':
    for n, layers, prio, poly in pl.AREAS:
        for l in layers:
            solid = prio > 0; new.append('\t(zone (net "%s") (layer "%s") (uuid "%s") (name "%s_%s") (hatch edge 0.5) (priority %d) (connect_pads %s(clearance %g)) (min_thickness 0.15) (fill yes (thermal_gap 0.15) (thermal_bridge_width 0.25) (island_removal_mode %d)) (polygon (pts %s)))' % (
                n, l, uid(), n, l.split('.')[0], prio, 'yes ' if solid else '', .2 if l[:2] == 'In' else .15, 0, xy(poly)))
    x0, y0, x1, y1 = pl.ANTENNA; keepout('FC_ANTENNA', LAY, pl.box(x0, y0, x1, y1)); keepout('SHUNT_BODY', ['F.Cu'], pl.box(19.8, 9.62, 27.2, 12.58))
    u, v = pl.TAP['VBAT']; keepout('KELVIN', list(pl.CORE), pl.box(u - .5, v - .5, u + .5, v + .5)); keepout('KELVIN_B', ['B.Cu'], pl.box(u - .6, v - .6, u + 1.2, v + .5))
    for n, u, v in pl.VIAS: via(u, v, n)
    for n, (u, v) in pl.TAP.items(): via(u, v, n)
    for n, l, a, b in pl.KELVIN: seg(n, a, b, .2, l)
    for n, w, a, b in pl.SEGS: seg(n, a, b, w, 'F.Cu')
    save(); print('planned items', len(new)); sys.exit()

S = {0: 0, 7: 1}; LN = ('F.Cu', 'B.Cu', 'In6.Cu', 'In4.Cu')
WIDTH = {**{n: .15 for p in d.PARTS.values() for n in p['pins'].values() if n and re.match(r'(M\d[ABC]|3V3)$', n)}, 'GND': .25, 'VBAT': .2, 'BUCK_LX': .4, 'VBAT_FC': .5, **{x + str(k): .2 for k in range(1, 5) for x in ('VG', 'BT', 'CP', 'CN')}, 'SNS_P': .2, 'SNS_N': .2}
for n in {n for p in d.PARTS.values() for n in p['pins'].values() if n}:
    if re.match(r'G[HL]', n): WIDTH[n] = .2
power = lambda n: n.startswith(('VBAT', 'BUCK_LX')) or re.match(r'M\d[ABC]$', n)
def clr(n): return .15 if n.startswith(('VBAT', 'BUCK_LX')) else .13 if re.match(r'(M\d[ABC]|G[HL]|BT|CP|CN|VG|3V3|GND)', n) else .12
if STEP == 'apply':
    for n, rows in json.load(open(sys.argv[3])).items(): [via(q[1], q[2], n) if len(q) == 3 else seg(n, q[1:3], q[3:5], max(WIDTH.get(n, .13), .15 if q[0] >= 2 else 0), LN[q[0]]) for q in rows]
    save(); print('routed items', len(new)); sys.exit()
if STEP == 'route':
    nets = sorted({n for p in d.PARTS.values() for n in p['pins'].values() if n} - {'VBAT_IN'}); PLANE = ('GND', 'VBAT', '3V3')
    rank = lambda n: (0 if n.startswith(('GH', 'GL')) else 1 if re.match(r'(BT|CP|CN|VG)', n) else 2 if re.match(r'M\d[ABC]$', n) else 3 if n in ('BUCK_LX', 'VBAT_FC') else 4 if n in PLANE else 5 if n.startswith('B') else 6 if n != '3V3' else 7, n)
    FIXED = {n: q for n, q in json.load(open(sys.argv[3])).items() if not re.match(sys.argv[4], n)} if os.environ.get('ROUTER_FIX') else {}; nets = [n for n in nets if not FIXED or re.match(sys.argv[4], n)]        # only the named nets, the others stand as they are
    nets.sort(key=rank); ids = {n: i + 1 for i, n in enumerate(nets)}; extra = {}; nid = lambda n: ids.get(n) or extra.setdefault(n, len(ids) + 1 + len(extra)); combos, out, lines = [], [], []
    def cls(*c):
        if c not in combos: combos.append(c)
        return combos.index(c)
    P = lambda *a: out.append(' '.join(str(round(x, 4)) if isinstance(x, float) else str(x) for x in a))
    for (r, k), qs in PAD.items():
        n = net_of((r, k)) or '%s-%s' % (r, k)
        for u, v, w, h, ls in qs:
            b = (u - w / 2, v - h / 2, u + w / 2, v + h / 2)
            if r[0] == 'H': [P('K', l, 2, 0, u, v, u, v, 3.9) for l in (0, 1, 2, 3)]; continue
            l = S[list(ls)[0]]
            if r[:3] == 'FID': P('K', l, 2, 0, u, v, u, v, 1.2); continue
            P('O', l, nid(n), 1, *b, 0.0, clr(n)); P('K', l, 1, 1, *b, .11)
    for n, u, v in pl.VIAS + [(n, *p) for n, p in pl.TAP.items()]: [P('O', l, nid(n), 0, u, v, u, v, .225, .2 if l >= 2 else max(clr(n), .13)) for l in (0, 1, 2, 3)]
    for n, w, a, b in pl.SEGS: P('O', 0, nid(n), 0, *a, *b, w / 2, clr(n))
    for n, rows in FIXED.items():
        for q in rows:
            if len(q) == 3: [P('O', l, nid(n), 0, q[1], q[2], q[1], q[2], .225, .2 if l >= 2 else max(clr(n), .13)) for l in (0, 1, 2, 3)]
            else: P('O', q[0], nid(n), 0, *map(float, q[1:]), max(WIDTH.get(n, .13), .15 if q[0] >= 2 else 0) / 2, .2 if q[0] >= 2 else clr(n))
    for n, l, a, b in pl.KELVIN: P('O', LN.index(l), nid('K' + n), 0, *map(float, a), *map(float, b), .1, .15)
    for n, layers, prio, poly in pl.AREAS:                                              # power areas belong to their net
        if prio < 3: continue
        xs, ys = zip(*poly); bs = [(min(xs), min(ys), max(xs), max(ys))]
        if len(poly) == 6: (a, b), (c, _), (_, e), (f, _), (_, g), _ = poly; bs = [(min(a, c), min(b, g), max(a, c), max(b, g)), (min(f, c), min(g, e), max(f, c), max(g, e))]
        for l in layers:
            if l in LN[:2]: [P('O', LN.index(l), nid(n), 1, *map(float, q), 0.0, .15) for q in bs]
    P('K', 0, 2, 1, 19.8, 9.6, 27.2, 12.6, 0.0); P('K', 1, 1, 1, 19.8, 9.0, 27.2, 14.6, 0.0)                                       # under the shunts
    for l in (0, 1): P('K', l, 2, 1, *map(float, pl.ANTENNA), 0.0)
    for s, cols in pl.CH.values(): [P('K', 0, 2, 1, s * u - 1.4, min(s * a, s * b), s * u + 2.2 if s > 0 else s * u + 1.4, max(s * a, s * b), 0.0) for u in cols for a, b in ((13.0, 13.7), (20.6, 21.4))]      # no signal below the MOSFETs
    for b in ((-27.6, 15.3, 27.6, 27.6), (-27.6, -27.6, 27.6, -15.3), (18.9, -15.4, 27.6, 15.4), (-27.6, 6.8, -18.3, 27.6), (-27.6, -27.6, -18.3, -6.8)): [P('K', l, 0, 1, *map(float, b), 0.0) for l in (2, 3)]          # In6 stays a ground plane outside the centre band
    for s in (-1, 1): [P('M', 2, -18.0, s * (7.2 + .5 * i), 18.0, s * (7.2 + .5 * i), .3, 2.0) for i in range(17)]; [P('M', l, -27.0, s * v, 27.0, s * v, .6, 6.0) for l in (0, 1) for v in (15.0, 16.0, 17.0, 18.0, 19.0, 20.0, 21.0, 22.0, 23.0, 24.0, 25.0, 26.0, 27.0)]
    for b in NOVIA if (NOVIA := json.load(open(HERE + '/novia.json'))) else []: P('K', 0, 1, 1, *map(float, b), 0.0)
    if os.path.exists(HERE + '/ink.json'):
        INK = {(round(x / .1), round(y / .1)) for q in json.load(open(HERE + '/ink.json')).values() for p in q if len(p) > 3 for g in [Polygon(p).buffer(.03)] for x0, y0, x1, y1 in [g.bounds]
               for x in [x0 + i * .1 for i in range(int((x1 - x0) / .1) + 2)] for y in [y0 + j * .1 for j in range(int((y1 - y0) / .1) + 2)] if g.contains(Point(x, y))}
        for i, j in sorted(INK): P('K', 0, 1, 0, i * .1, j * .1, i * .1, j * .1, -.125)
    E, R0 = 27.5, 3.5; ring = []
    for cx, cy, a0 in ((E - R0, E - R0, 0), (R0 - E, E - R0, 90), (R0 - E, R0 - E, 180), (E - R0, R0 - E, 270)): ring += [(cx + R0 * math.cos(math.radians(a0 + i * 10)), cy + R0 * math.sin(math.radians(a0 + i * 10))) for i in range(10)]
    for a, c in zip(ring, ring[1:] + ring[:1]): [P('K', l, 2, 0, *a, *c, .35) for l in (0, 1, 2, 3)]
    P('K', 0, 1, 1, 24.0, -16.6, 24.01, -16.59, 0.0)
    zone = {}
    for n, layers, prio, poly in pl.AREAS:
        if prio >= 3: zone.setdefault(n, []).append((layers, Polygon(poly)))
    for n in nets:
        w = WIDTH.get(n, .13); items = []
        for (r, k), qs in PAD.items():
            if net_of((r, k)) != n or (r, k) in pl.READY | {('R3', '1'), ('R4', '1')}: continue                            # Kelvin taps are planned copper
            for u, v, x, h, ls in qs:
                if r[:2] == 'TP': x = h = .72 * x                                       # round pads
                l = list(ls)[0]; g = box(u - x / 2, v - h / 2, u + x / 2, v + h / 2); inside = any(LAY[l] in ly and p.intersection(g).area > .5 * g.area for ly, p in zone.get(n, []))
                items.append((S[l], (u, v, x, h), 'Z' if inside else None))
        joined = [i for i in items if i[2]]
        groups = [[i] for i in items if not i[2] and i[1][2] < 4]; vias = [(l, (u, v)) for m, u, v in pl.VIAS if m == n for l in ((0, 1) if n in PLANE else (0, 1, 2, 3))]
        groups += [[(0, (u, v))] for m, u, v in pl.ENDS if m == n]
        if n in PLANE: groups.insert(0, vias)                                                   # copper that exists already
        elif joined or vias: groups.insert(0, joined + vias)
        q = ['NET %d %s %d %d %g %g %g %g %g %g %g %d %d %d %d %d' % (ids[n], n, cls(w / 2, clr(n), 0), cls(.225, max(clr(n), .13), 1), w, clr(n), 1, 1.05, 99 if re.match(r'(VBAT|GND|BUCK|SNS|3V3)', n) else 1.0 if re.match(r'M\d[ABC]', n) else 1.15, 99 if re.match(r'(VBAT|GND|BUCK|SNS|3V3)', n) else 1.3, 1.4 if n not in PLANE else .6, 99, 0, 0, int(n in PLANE), len(groups))]
        for g in groups:
            q.append(str(len(g)))
            for it in g:
                if len(it) == 2: q.append('%d 0 %.4f %.4f %.4f %.4f' % (it[0], *it[1], *it[1]))
                else: l, (u, v, x, h), _ = it; a, b = max(x / 2 - w / 2, .03), max(h / 2 - w / 2, .03); q.append('%d 1 %.4f %.4f %.4f %.4f' % (l, u - a, v - b, u + a, v + b))
        lines += q
    if len(sys.argv) > 3 and not FIXED:                                                               # start from the saved routes, except the nets named in the fourth argument
        skip = re.compile(sys.argv[4]) if len(sys.argv) > 4 else None
        for n, rows in json.load(open(sys.argv[3])).items():
            if n not in ids or skip and skip.match(n): continue
            for q in rows:
                a, b = (q[1], q[2]), (q[3], q[4]) if len(q) > 3 else (q[1], q[2]); m = max(abs(round((b[0] - a[0]) / .05)), abs(round((b[1] - a[1]) / .05)))
                lines += ['I %d %d %.4f %.4f' % (ids[n], q[0], a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(m + 1)] if m else ['I %d %d %.4f %.4f' % (ids[n], l, *a) for l in (0, 1)]
                lines.append('I %d -1 0 0' % ids[n])
    open(W + '/router.in', 'w').write('\n'.join(['1101 1101 0.05 -27.525 -27.525 %d %d' % (len(combos), len(nets))] + ['%g %g %d' % c for c in combos] + out + lines + ['END\n']))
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
R = .225; obs = [box(*pl.ANTENNA).buffer(R)] + [box(*b).buffer(R) for b in json.load(open(HERE + '/novia.json'))]
if os.path.exists(HERE + '/ink.json'): obs += [Polygon(p).buffer(0).buffer(R + .11) for q in json.load(open(HERE + '/ink.json')).values() for p in q if len(p) > 3]
for k, qs in PAD.items():
    for u, v, w, h, ls in qs: obs.append(box(u - w / 2, v - h / 2, u + w / 2, v + h / 2).buffer(R + (3.2 if k[0][0] == 'H' else .7 if k[0][:3] == 'FID' else .125 if net_of(k) == 'GND' else .2)))
for a, c, w, l, n in TR: obs.append(LineString([uv(a), uv(c)]).buffer(R + w / 2 + (.11 if n == 'GND' else .18)))
for p, n in VI: obs.append(Point(uv(p)).buffer(2 * R + (.13 if n == 'GND' else .18)))
for n, layers, prio, poly in pl.AREAS:
    if n != 'GND' and prio >= 1 and not (n == 'VBAT' and prio == 1): obs.append(Polygon(poly).buffer(R + .16))
gnd = [unary_union([Polygon([uv(q) for q in p]).buffer(0) for n, k, p in FILL if n == 'GND' and k == l]) for l in (0, 7)]
free = gnd[0].buffer(-.24).union(gnd[1].buffer(-.24)).difference(unary_union(obs)); have = [uv(p) for p, n in VI if n == 'GND']; step = .25
for i in range(-108, 109):
    for j in range(-108, 109):
        q = (i * step, j * step)
        if min((math.dist(q, h) for h in have), default=9) > 1.8 and free.contains(Point(q)): via(*q); have.append(q)
save(); print('stitching vias', len(new))
