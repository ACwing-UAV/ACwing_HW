"""Ground vias at the pads, router.c for the signal nets, ground pours and stitching. usage: route.py <board> plan|route|stitch"""
import math, re, subprocess, sys, uuid
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import design as d
import silk_areas as A
from boardfile import *
BOARD, STEP = sys.argv[1:3]; W = '/tmp/fl2'; NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0f1%02d' % ('plan', 'route', 'stitch').index(STEP))
uv = lambda p: (p[0] - 150, 100 - p[1]); new = []; uid = lambda: str(uuid.uuid5(NS, str(len(new)))); LN = {0: 'F.Cu', 1: 'B.Cu'}
net_of = lambda k: d.PARTS[k[0]]['pins'].get(k[1]) or ''
VS, VH, R, C = .45, .2, .225, .13                                                 # via, half via, clearance
def seg(n, a, b, w, l=0): new.append('\t(segment (start %.4f %.4f) (end %.4f %.4f) (width %g) (layer "%s") (net "%s") (uuid "%s"))' % (150 + a[0], 100 - a[1], 150 + b[0], 100 - b[1], w, LN[l], n, uid()))
PLANNED = []
def via(u, v, n='GND'):
    if n == 'GND': PLANNED.append((u, v))
    new.append('\t(via (at %.4f %.4f) (size %g) (drill %g) (layers "F.Cu" "B.Cu") (net "%s") (uuid "%s"))' % (150 + u, 100 - v, VS, VH, n, uid()))
def save():
    i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
    t = re.sub(r'\t\((segment|via) (.*)\)$', lambda m: '\t(%s\n%s\n\t)' % (m[1], '\n'.join('\t\t' + x for x in re.findall(r'\((?:[^()]|\([^()]*\))*\)', m[2]))), '\n'.join(new), flags=re.M)
    open(BOARD, 'w').write(T[:i] + '\n' + t + T[i:])
EDGE = box(-9, -11, 9, 11).buffer(1.5)                                             # board outline
SHAPE = [(k, box(u - w / 2, v - h / 2, u + w / 2, v + h / 2), ls) for k, qs in PAD.items() for u, v, w, h, ls in qs]
BODY = unary_union([box(3.3, 6.0, 9.3, 11.9), box(-9.3, 6.0, -3.3, 11.9)])        # no visible vias are needed there, but they are allowed
ART = unary_union([Polygon([(x, y), (x - 3.1 * s, y), (x, y - 3.1 * t)]) for s in (-1, 1) for t in (-1, 1) for x, y in [(s * 10.5, t * 12.5)]] + [box(*b) for b in A.INK + A.LABELS + A.TOP] + [Point(s * 8, .4).buffer(2.62) for s in (-1, 1)])
def via_obstacles(extra=()):
    """Everything a new ground via must avoid."""
    o = [ART.buffer(R)] + [EDGE.buffer(1).difference(EDGE.buffer(-.62 - R))]
    for k, b, ls in SHAPE: o.append(b.buffer(R + (.7 if k[0][:3] == 'FID' else .12 if net_of(k) == 'GND' else C + .02)))
    for a, c, w, l, n in TR: o.append(LineString([uv(a), uv(c)]).buffer(R + w / 2 + (.11 if n == 'GND' else C + .02)))
    for p, n in VI: o.append(Point(uv(p)).buffer(2 * R + .15))
    return unary_union(o + list(extra))

def pad_vias():
    """A ground via beside every ground pad of the top that has none within 1.1 mm, joined by a short track. Prefers the side away from foreign pads."""
    foreign = unary_union([b for k, b, ls in SHAPE if net_of(k) != 'GND' and 0 in list(ls)] + [LineString([uv(a), uv(c)]).buffer(w / 2) for a, c, w, l, n in TR if n != 'GND' and l == 0] + [Point(uv(p)).buffer(R) for p, n in VI if n != 'GND'])
    top, obs, have, lost = foreign.buffer(.125), via_obstacles([Point(q).buffer(.6) for q in PLANNED]), [uv(p) for p, n in VI if n == 'GND'] + PLANNED, []; fine = foreign.buffer(.62)
    ok = [q for q in ((i * .1, j * .1) for i in range(-101, 102) for j in range(-121, 122)) if not obs.contains(Point(q))]
    for (r, k), qs in sorted(PAD.items()):
        if net_of((r, k)) != 'GND' or r[0] in 'HTF' or (r, k) == ('U1', '29'): continue
        for u, v, w, h, ls in qs:
            if any(math.dist(q, (u, v)) < 1.1 and not LineString([(u, v), q]).buffer(.11).intersects(top) for q in have): continue
            c = sorted((math.dist(q, (u, v)) + .5 * fine.contains(Point(q)), q) for q in ok if math.dist(q, (u, v)) < 1.9 and all(math.dist(q, x) > .6 for x in have + PLANNED))
            for _, q in c:
                if not LineString([(u, v), q]).buffer(.11).intersects(top): via(*q); seg('GND', (u, v), q, .2); break
            else: lost.append((r, k))
    print('ground pads without their own via:', lost); return have, ok, foreign

if STEP == 'plan':
    pts = '(xy 139.5 87.5) (xy 160.5 87.5) (xy 160.5 112.5) (xy 139.5 112.5)'
    for l in LN.values(): new.append('\t(zone (net "GND") (layer "%s") (uuid "%s") (name "GND_%s") (hatch edge 0.5) (connect_pads (clearance 0.15)) (min_thickness 0.15) (fill yes (thermal_gap 0.18) (thermal_bridge_width 0.25) (island_removal_mode 0)) (polygon (pts %s)))' % (l, uid(), l[0], pts))
    u1 = {k: PAD['U1', k][0] for k in ('1', '21', '29')}                           # ground pad of the flow sensor joined to pins 1 and 21 on the top
    seg('GND', u1['1'][:2], (-1.0, u1['1'][1]), .3); seg('GND', (-1.0, u1['1'][1]), (-1.0, -5.4), .3); seg('GND', u1['21'][:2], (1.0, u1['21'][1]), .3); seg('GND', (1.0, u1['21'][1]), (1.0, -5.4), .3)
    for u, v in ((-.6, -7.6), (.6, -7.6)): via(u, v); seg('GND', (u, v), (u, -7.0), .3)
    for c, q in (('C3', (-4.78, -3.5)), ('C5', (-5.5, -5.15)), ('C7', (-5.5, -7.0))): via(*q); seg('GND', PAD[c, '2'][0][:2], q, .2)      # leaves the way to pin 3 free
    a = PAD['U2', '2'][0]; via(a[0] - .65, a[1]); seg('GND', a[:2], (a[0] - .65, a[1]), .2)
    pad_vias(); save(); print('planned items', len(new)); sys.exit()

if STEP == 'route':
    NETS = {'SDA': .15, 'SCL': .15, 'SCK_MCU': .13, 'SPI_SCK': .13, 'PMW_NCS': .13, 'SPI_MISO': .13, 'SPI_MOSI': .13, 'PMW_NRESET': .13, 'TOF_XSHUT': .13, 'PMW_VDD': .25, 'PMW_VREG': .2, '3V3': .25, 'V2V0': .2, 'VADJ': .13, 'NRST': .13,
            'SWDIO': .13, 'SWCLK': .13, 'LED_K': .13, 'LED_DRV': .13}
    ids = {n: i + 1 for i, n in enumerate(NETS)}; extra = {}; nid = lambda n: ids.get(n) or extra.setdefault(n, len(ids) + 1 + len(extra)); combos, out, lines = [], [], []
    def cls(*c):
        if c not in combos: combos.append(c)
        return combos.index(c)
    P = lambda *a: out.append(' '.join(str(round(x, 4)) if isinstance(x, float) else str(x) for x in a))
    for (r, k), qs in PAD.items():
        n = net_of((r, k)) or '%s-%s' % (r, k)
        for u, v, w, h, ls in qs:
            b = (u - w / 2, v - h / 2, u + w / 2, v + h / 2)
            if len(list(ls)) > 1: [P('O', l, nid(n), 0, u, v, u, v, w / 2, .15) for l in (0, 1)]; continue
            l = 0 if 0 in list(ls) else 1
            if r[:3] == 'FID': P('K', l, 2, 0, u, v, u, v, 1.18); continue
            if r[:2] == 'TP': P('O', l, nid(n), 0, u, v, u, v, w / 2, .13); P('K', l, 1, 0, u, v, u, v, w / 2 + .11)
            else: P('O', l, nid(n), 1, *map(float, b), 0.0, .125); P('K', l, 1, 1, *map(float, b), .11)
    for a, c, w, l, n in TR: P('O', l // 3, nid(n), 0, *uv(a), *uv(c), w / 2, .125)
    for p, n in VI: [P('O', l, nid(n), 0, *uv(p), *uv(p), R, .135) for l in (0, 1)]
    for b in A.INK: P('K', 1, 2, 1, *map(float, b), 0.0)                           # clean ground under logo and title
    P('K', 1, 2, 1, -4.5, -8.7, 4.5, -4.4, 0.0)                                    # and under the flow sensor: one piece of ground
    [P('K', l, 2, 1, -3.0, -12.5, 3.0, -9.0, 0.0) for l in (0, 1)]                 # no signal around the rear edge
    P('K', 1, 2, 1, -1.15, 5.95, .35, 7.9, 0.0)                                     # ground of the MCU
    P('K', 1, 2, 1, *map(float, A.LABELS[-1]), 0.0)                                # gold chevron on clean ground
    for b in A.LABELS + A.TOP: P('K', 1, 1, 1, *map(float, b), 0.0)
    [P('K', 0, 1, 0, s * 8., .4, s * 8., .4, 2.62) for s in (-1, 1)]                # no via under the rotors
    [P('K', l, 2, 0, s * 8., .4, s * 8., .4, 2.05) for l in (0, 1) for s in (-1, 1)]     # whole gold ring at the holes
    P('K', 0, 1, 1, -2.7, -.7, 2.7, 2.3, 0.0); P('K', 0, 1, 1, -3.2, -9.4, 3.2, -3.0, 0.0)      # no via under the two sensors
    ring = list(EDGE.exterior.coords)
    for a, c in zip(ring, ring[1:]): [P('K', l, 2, 0, *a, *c, .32) for l in (0, 1)]
    P('M', 1, -10.0, 0.0, 10.0, 0.0, 13.0, 1.8)                                    # the back is a plane first
    for n, w in NETS.items():
        items = [(0 if 0 in list(ls) else 1, u, v, x, h, r[:2] == 'TP') for (r, k), qs in PAD.items() if net_of((r, k)) == n for u, v, x, h, ls in qs]
        q = ['NET %d %s %d %d %g %g %g %g %g %d %d %d %d' % (ids[n], n, cls(w / 2, .125, 0), cls(R, .13, 1), w, .125, 1, 1, 1.4, 99, 0, 0, len(items))]
        for l, u, v, x, h, tp in items:
            a, b = max((.7 if tp else x) / 2 - w / 2, .03), max((.7 if tp else h) / 2 - w / 2, .03); q += ['1', '%d 1 %.4f %.4f %.4f %.4f' % (l, u - a, v - b, u + a, v + b)]
        lines += q
    open(W + '/router.in', 'w').write('\n'.join(['441 521 0.05 -11 -13 %d %d' % (len(combos), len(NETS))] + ['%g %g %d' % c for c in combos] + out + lines + ['END\n']))
    r = subprocess.run([W + '/router'], stdin=open(W + '/router.in'), capture_output=True, text=True); assert r.returncode == 0, (r.returncode, r.stderr[-300:]); print(r.stderr[-700:])
    name = {i: n for n, i in ids.items()}; cur = []
    def flush(k):
        i = 0; n = name[k]
        while i + 1 < len(cur):
            a, b = cur[i], cur[i + 1]
            if a[0] != b[0]: via(a[1], a[2], n); i += 1; continue
            j = i + 1; dx, dy = b[1] - a[1], b[2] - a[2]
            while j + 1 < len(cur) and cur[j + 1][0] == a[0] and abs(cur[j + 1][1] - cur[j][1] - dx) < 1e-6 and abs(cur[j + 1][2] - cur[j][2] - dy) < 1e-6: j += 1
            seg(n, a[1:], cur[j][1:], NETS[n], a[0]); i = j
    for ln in r.stdout.split('\n'):
        if not ln: continue
        k, l, x, y = ln.split()
        if l == '-1': flush(int(k)); cur = []
        else: cur.append((int(l), float(x), float(y)))
    save(); print('routed items', len(new)); sys.exit()

# regular stitching between the two pours
have, ok, foreign = pad_vias()
bot = unary_union([b for k, b, ls in SHAPE if net_of(k) != 'GND' and 1 in list(ls)] + [LineString([uv(a), uv(c)]).buffer(w / 2) for a, c, w, l, n in TR if n != 'GND' and l] + [Point(uv(p)).buffer(R) for p, n in VI if n != 'GND'])
both = Polygon(EDGE.exterior).buffer(-.85).difference(unary_union([foreign, bot]).buffer(.15 + R))
for step in (2.0,):
    for q in ok:
        if min((math.dist(q, x) for x in have), default=9) > step and min((math.dist(q, x) for x in PLANNED), default=9) > step and both.contains(Point(q)): via(*q)
save(); print('ground vias', sum('(via' in x for x in new))
