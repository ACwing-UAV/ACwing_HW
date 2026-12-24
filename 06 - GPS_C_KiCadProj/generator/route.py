"""Planned copper (antenna line, ground), ground pours, router.c for the other nets, ground stitching. usage: route.py <board> plan|route|stitch"""
import math, re, subprocess, sys, uuid
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import design as d
from boardfile import *
BOARD, STEP = sys.argv[1:3]; NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0c0%02d' % ('plan', 'route', 'stitch').index(STEP)); W = '/tmp/gpsc'
uv = lambda p: (p[0] - 150, 100 - p[1]); new = []; uid = lambda: str(uuid.uuid5(NS, str(len(new)))); LN = {0: 'F.Cu', 1: 'B.Cu', 3: 'B.Cu'}
def seg(n, a, b, w, l=1): new.append('\t(segment (start %.4f %.4f) (end %.4f %.4f) (width %g) (layer "%s") (net "%s") (uuid "%s"))' % (150 + a[0], 100 - a[1], 150 + b[0], 100 - b[1], w, LN[l], n, uid()))
def path(n, p, w, l=1): [seg(n, a, b, w, l) for a, b in zip(p, p[1:])]
def via(u, v, n='GND', s=.45, h=.2): new.append('\t(via (at %.4f %.4f) (size %g) (drill %g) (layers "F.Cu" "B.Cu") (net "%s") (uuid "%s"))' % (150 + u, 100 - v, s, h, n, uid()))
def save():
    i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
    t = '\n'.join(new); t = re.sub(r'\t\((segment|via) (.*)\)$', lambda m: '\t(%s\n%s\n\t)' % (m[1], '\n'.join('\t\t' + x for x in re.findall(r'\((?:[^()]|\([^()]*\))*\)', m[2]))), t, flags=re.M)
    open(BOARD, 'w').write(T[:i] + '\n' + t + T[i:])
at = lambda r, k: PAD[r, k][0][:2]
FEED = (-1.75, -14.05, 1.75, -11.05)                                              # no top copper round the feed pad (maker: 3.5 x 3 mm)
PATCH = 14.3                                                                      # half side of the area kept free of top signals
RF = 1.0; LV = at('C10', '1')[1]                                                  # line width: 50 ohm with 0.2 mm gaps on 0.91 mm FR-4

if STEP == 'plan':
    path('RF_ANT', [at('ANT1', '1'), (0, LV)], RF, 0); via(0, LV, 'RF_ANT', .6, .3); path('RF_ANT', [(0, LV), (at('C10', '1')[0] + .22, LV)], RF)     # wide line ends inside the pad
    path('RF_LNA', [at('C10', '2'), at('L1', '1')], .6); path('LNA_IN', [at('L1', '2'), at('U2', '5')], .25)
    path('LNA_OUT', [at('U2', '3'), at('FL1', '1')], .25)
    a, c1, c2, p = at('FL1', '4'), at('C11', '1'), at('C11', '2'), at('U1', '11')
    path('RF_SAW', [a, (c1[0] + 1.2, a[1])], .25); path('RF_SAW', [(c1[0] + .55, a[1] + .1), (c1[0], a[1] + .65), (c1[0], c1[1] - .22)], RF)
    path('RF_SAW', [(c1[0] + 1.2, a[1]), (c1[0] + .55, a[1] + .1)], .3)
    path('RF_IN', [(c2[0], c2[1] + .22), (c2[0], p[1] - 1.2), (c2[0] + 1.2, p[1]), (p[0] - .5, p[1])], RF)
    g, v2, p6, c14 = at('U2', '1'), at('U2', '2'), at('U2', '6'), at('C14', '1')  # LNA supply and ground
    path('VLNA', [v2, (-6.75, v2[1]), (-6.75, c14[1])], .2); path('VLNA', [p6, (-5.65, p6[1] - .15), (-5.65, -16.5), (-6.05, -16.9), c14], .15); path('VLNA', [c14, at('C13', '1'), at('FB1', '2')], .3)
    path('GND', [g, (g[0], -16.0)], .2); via(g[0], -16.05); q = at('U2', '4'); path('GND', [q, (q[0], -13.95)], .2); via(q[0], -13.95)
    path('GND', [at('FL1', '5'), (-7.85, -13.6)], .2); via(-7.85, -13.55)
    for k in ('2', '3'): path('GND', [at('FL1', k), (at('FL1', k)[0], -15.5)], .2)
    path('GND', [(-8.35, -15.5), (-7.85, -15.5)], .2); via(-8.1, -15.75)
    q = at('C7', '2'); path('GND', [q, (q[0] + .75, q[1])], .2); via(q[0] + .75, q[1])
    u = c2[0]                                                                     # fence along the line
    for v in (-13.3, -5.0): via(u - 1.1, v); via(u + 1.1, v)                          # only between the antenna pads
    for x in (-3.6, -2.2): via(x, -13.95)
    via(1.2, LV + .4)
    for x in (-2.3, -3.4, 1.2): via(x, LV - 1.1)
    pts = lambda b: ' '.join('(xy %g %g)' % (150 + x, 100 - y) for x, y in ((b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])))
    for l in ('F.Cu', 'B.Cu'): new.append('\t(zone (net "GND") (layer "%s") (uuid "%s") (name "GND_%s") (hatch edge 0.5) (connect_pads (clearance 0.2)) (min_thickness 0.2) (fill yes (thermal_gap 0.2) (thermal_bridge_width 0.25) (island_removal_mode 0)) (polygon (pts %s)))' % (l, uid(), l[0], pts((-27.5, -27.5, 27.5, 27.5))))
    new.append('\t(zone (net "") (layer "F.Cu") (uuid "%s") (name "ANT_FEED") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.2) (keepout (tracks allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (polygon (pts %s)))' % (uid(), pts(FEED)))
    save(); print('planned items', len(new)); sys.exit()

net_of = lambda k: d.PARTS[k[0]]['pins'].get(k[1]) or ''
if STEP == 'route':
    NETS = {'SDA': .15, 'SCL': .15, '3V3': .3, 'MAG_C1': .15, 'VIO': .2, 'ANTOFF': .15, 'GPS_TX': .15, 'GPS_RX': .15, 'PPS': .15, 'RESET_N': .15, 'PRG': .15, 'LED_A': .15}
    ids = {n: i + 1 for i, n in enumerate(NETS)}; extra = {}; nid = lambda n: ids.get(n) or extra.setdefault(n, len(ids) + 1 + len(extra)); combos, out, lines = [], [], []
    def cls(*c):
        if c not in combos: combos.append(c)
        return combos.index(c)
    P = lambda *a: out.append(' '.join(str(round(x, 4)) if isinstance(x, float) else str(x) for x in a))
    clr = lambda n: .3 if n.startswith(('RF', 'LNA')) else .135
    for (r, k), qs in PAD.items():
        n = net_of((r, k)) or '%s-%s' % (r, k)
        for u, v, w, h, ls in qs:
            b = (u - w / 2, v - h / 2, u + w / 2, v + h / 2)
            if r[0] == 'H': [P('K', l, 2, 0, u, v, u, v, 3.9) for l in (0, 1)]; continue
            l = 0 if 0 in list(ls) else 1
            if r[:3] == 'FID': P('K', l, 2, 0, u, v, u, v, 1.2); continue
            if r[:2] == 'TP': P('O', l, nid(n), 0, u, v, u, v, w / 2, .15); P('K', l, 1, 0, u, v, u, v, w / 2 + .11)
            else: P('O', l, nid(n), 1, *b, 0.0, clr(n)); P('K', l, 1, 1, *b, .11)
    for a, c, w, l, n in TR: P('O', l // 3, nid(n), 0, *uv(a), *uv(c), w / 2, clr(n))
    for p, n in VI: [P('O', l, nid(n), 0, *uv(p), *uv(p), .3 if n == 'RF_ANT' else .225, max(clr(n), .135)) for l in (0, 1)]
    P('K', 0, 2, 1, -PATCH, -PATCH - 1.5, PATCH, PATCH, 0.0); P('K', 1, 1, 1, -PATCH, -PATCH - 1.5, PATCH, PATCH, 0.0)   # solid ground plane under and beside the patch
    P('K', 1, 2, 1, -4.9, -4.8, 1.9, 4.8, 0.0)                                    # ground only under the GNSS module
    E, R0 = 27.5, 3.5; ring = []
    for cx, cy, a0 in ((E - R0, E - R0, 0), (R0 - E, E - R0, 90), (R0 - E, R0 - E, 180), (E - R0, R0 - E, 270)): ring += [(cx + R0 * math.cos(math.radians(a0 + i * 10)), cy + R0 * math.sin(math.radians(a0 + i * 10))) for i in range(10)]
    for a, c in zip(ring, ring[1:] + ring[:1]): [P('K', l, 2, 0, *a, *c, .35) for l in (0, 1)]
    P('M', 0, -27.0, 0.0, 27.0, 0.0, 27.0, 2.5)                                   # the top is a plane first
    for n, w in NETS.items():
        items = [(0 if 0 in list(ls) else 1, u, v, x, h, r[:2] == 'TP') for (r, k), qs in PAD.items() if net_of((r, k)) == n for u, v, x, h, ls in qs]
        q = ['NET %d %s %d %d %g %g %g %g %g %d %d %d %d' % (ids[n], n, cls(w / 2, .135, 0), cls(.225, .135, 1), w, .135, 1, 1, 1.4, 99, 0, 0, len(items))]
        for l, u, v, x, h, tp in items:
            a, b = max((.9 if tp else x) / 2 - w / 2, .03), max((.9 if tp else h) / 2 - w / 2, .03); q += ['1', '%d 1 %.4f %.4f %.4f %.4f' % (l, u - a, v - b, u + a, v + b)]
        lines += q
    open(W + '/router.in', 'w').write('\n'.join(['1101 1101 0.05 -27.525 -27.525 %d %d' % (len(combos), len(NETS))] + ['%g %g %d' % c for c in combos] + out + lines + ['END\n']))
    r = subprocess.run([W + '/router'], stdin=open(W + '/router.in'), capture_output=True, text=True); assert r.returncode == 0, (r.returncode, r.stderr[-300:]); print(r.stderr[-500:])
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

# stitching: a ground via wherever both pours are free, never in a pad, in the artwork or in the antenna window
R = .225; obs = [box(*FEED).buffer(R), LineString([(0, -12), (0, LV)]).buffer(.5 + .3 + R)] + [box(*b).buffer(R) for b in __import__('silk_areas').AREAS]
for k, qs in PAD.items():
    for u, v, w, h, ls in qs: obs.append(box(u - w / 2, v - h / 2, u + w / 2, v + h / 2).buffer(R + (3.2 if k[0][0] == 'H' else .7 if k[0][:3] == 'FID' else .125 if net_of(k) == 'GND' else .22)))
for a, c, w, l, n in TR: obs.append(LineString([uv(a), uv(c)]).buffer(R + w / 2 + (.11 if n == 'GND' else .22)))
for p, n in VI: obs.append(Point(uv(p)).buffer(2 * R + .25))
gnd = [unary_union([Polygon([uv(q) for q in p]).buffer(0) for n, k, p in FILL if n == 'GND' and k == 0]), box(-27, -27, 27, 27)]   # the bottom pour drops unconnected islands: the obstacles decide there
free = gnd[0].buffer(-.25).intersection(gnd[1].buffer(-.25)).difference(unary_union(obs)); have = [uv(p) for p, n in VI if n == 'GND']; step = .25
for i in range(-108, 109):
    for j in range(-108, 109):
        q = (i * step, j * step)
        if min((math.dist(q, h) for h in have), default=9) > 2.4 and free.contains(Point(q)): via(*q); have.append(q)
save(); print('stitching vias', len(new))
