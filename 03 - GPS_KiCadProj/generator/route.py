"""Planned copper (antenna line), ground pours, router.c for the other nets, ground stitching. usage: route.py <board> plan|route|stitch"""
import json, math, os, re, subprocess, sys, uuid
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import design as d
import silk_areas
from boardfile import *
BOARD, STEP = sys.argv[1:3]; NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0c0%02d' % ('plan', 'route', 'stitch').index(STEP)); W = os.environ.get('W', '/tmp/gpsc'); E, R0 = d.HALF, d.RADIUS
uv = lambda p: (p[0] - 150, 100 - p[1]); new = []; uid = lambda: str(uuid.uuid5(NS, str(len(new)))); LN = {0: 'F.Cu', 1: 'B.Cu', 3: 'B.Cu'}
def seg(n, a, b, w, l=1): new.append('\t(segment (start %.4f %.4f) (end %.4f %.4f) (width %g) (layer "%s") (net "%s") (uuid "%s"))' % (150 + a[0], 100 - a[1], 150 + b[0], 100 - b[1], w, LN[l], n, uid()))
def path(n, p, w, l=1): [seg(n, a, b, w, l) for a, b in zip(p, p[1:])]
def via(u, v, n='GND', s=.45, h=.2): new.append('\t(via (at %.4f %.4f) (size %g) (drill %g) (layers "F.Cu" "B.Cu") (net "%s") (uuid "%s"))' % (150 + u, 100 - v, s, h, n, uid()))
def save():
    i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
    t = '\n'.join(new); t = re.sub(r'\t\((segment|via) (.*)\)$', lambda m: '\t(%s\n%s\n\t)' % (m[1], '\n'.join('\t\t' + x for x in re.findall(r'\((?:[^()]|\([^()]*\))*\)', m[2]))), t, flags=re.M)
    open(BOARD, 'w').write(T[:i] + '\n' + t + T[i:])
at = lambda r, k: PAD[r, k][0][:2]
PIN = at('ANT1', '1')                                                              # antenna pin; no pour within 3.0 mm diameter on the top, 3.5 mm on the bottom (maker)
PATCH, SOLID = 14.3, 16.5                                                                      # half side of the area free of signal vias; of the area free of top tracks: the plane of the antenna stays whole
cu, cv = pos['U3'][:2]; COMPASS = (cu - 1.5, cv - 1.5, cu + 1.5, cv + 1.5)
RF = 1.0; LV = PIN[1]                                                              # line width: 50 ohm with 0.2 mm gaps on 0.91 mm FR-4

# supply from J1 to J2 along the rear edge, as far from the compass as the board allows; the compass hangs on a branch of its own
_p = at('J1', '2'); _half = [_p, (18.0, _p[1]), (18.0, -5.3), (19.6, -6.9), (19.6, 4 - E), (17.3, 1.7 - E)]; _q = at('J2', '2'); TW = .5
TRUNK = _half + [(-u, v) for u, v in _half[:1:-1]] + [(-18.0, _q[1]), _q]
_c = {k: at(k, '1') for k in ('C2', 'C3', 'C4')}; _x = _c['C2'][0]                 # module: from the trunk to C2, C3 (VCC), C4 (VBAT), each capacitor straight at its pin
LOCAL = [[(18.0, -4.6), (_x + .7, -4.6), (_x, -3.9), _c['C2'], (_x, _c['C3'][1] - _c['C3'][0] + _x), _c['C3'], _c['C4']], [_c['C3'], at('U1', '8')], [_c['C4'], at('U1', '6')]]
SUPPLY = [(a, b, TW) for a, b in zip(TRUNK, TRUNK[1:])] + [(a, b, .4) for p in LOCAL for a, b in zip(p, p[1:])]; FED = [('J1', '2'), ('J2', '2'), ('U1', '6'), ('U1', '8'), ('C2', '1'), ('C3', '1'), ('C4', '1')]
if STEP == 'plan':
    path('RF_ANT', [PIN, (at('C10', '1')[0] - .22, LV)], RF); path('RF_IN', [(at('C10', '2')[0] + .22, LV), (at('U1', '11')[0] - .4, LV)], RF)
    [seg('3V3', *s) for s in SUPPLY]
    for r in ('J1', 'J2'): q = at(r, '1'); s = math.copysign(1, q[0]); path('GND', [q, (q[0] + 1.6 * s, q[1])], .3); via(q[0] + 1.6 * s, q[1])      # own ground via for each plug
    a, b, c = (at(k, '2') for k in ('C4', 'C3', 'C2')); y1, y2 = (a[1] + b[1]) / 2, b[1] - 1.07                        # ground of the module capacitors
    path('GND', [a, b, (b[0], y2), (c[0], y2 - c[0] + b[0]), c], .3); via(b[0], y1); via(b[0], y2)
    a, b, c = at('U3', '6'), at('U3', '8'), at('C6', '2'); path('GND', [a, (a[0], c[1])], .2); path('GND', [b, (cu + 1.2, b[1]), (cu + 1.2, c[1])], .15); path('GND', [c, (cu + 1.95, c[1])], .2); via(cu + 1.95, c[1])
    q = at('C7', '2'); path('GND', [q, (q[0] + .75, q[1])], .2); via(q[0] + .75, q[1])
    for u, v in ((2.1, 1.1), (3.6, 1.1), (2.87, -1.35), (4.24, -2.35), (1.5, -2.35)): via(PIN[0] + u, LV + v)   # ground beside the line
    pts = lambda b: ' '.join('(xy %g %g)' % (150 + x, 100 - y) for x, y in ((b[0], b[1]), (b[2], b[1]), (b[2], b[3]), (b[0], b[3])))
    for l in ('F.Cu', 'B.Cu'): new.append('\t(zone (net "GND") (layer "%s") (uuid "%s") (name "GND_%s") (hatch edge 0.5) (connect_pads (clearance 0.2)) (min_thickness 0.2) (fill yes (thermal_gap 0.2) (thermal_bridge_width 0.25) (island_removal_mode 0)) (polygon (pts %s)))' % (l, uid(), l[0], pts((-E, -E, E, E))))
    for l, rad in (('F.Cu', 1.5), ('B.Cu', 1.75)):
        ring = ' '.join('(xy %.4f %.4f)' % (150 + PIN[0] + rad * math.cos(math.radians(a)), 100 - PIN[1] - rad * math.sin(math.radians(a))) for a in range(0, 360, 15))
        new.append('\t(zone (net "") (layer "%s") (uuid "%s") (name "ANT_FEED") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.2) (keepout (tracks allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) (footprints allowed)) (polygon (pts %s)))' % (l, uid(), ring))
    save(); print('planned items', len(new)); sys.exit()

net_of = lambda k: d.PARTS[k[0]]['pins'].get(k[1]) or ''
if STEP == 'route':
    NETS = {'SDA': .15, 'SCL': .15, '3V3': .3, 'MAG_C1': .15, 'GPS_TX': .15, 'GPS_RX': .15, 'PPS': .15, 'RESET_N': .15, 'PRG': .15, 'LED_A': .15}
    ids = {n: i + 1 for i, n in enumerate(NETS)}; extra = {}; nid = lambda n: ids.get(n) or extra.setdefault(n, len(ids) + 1 + len(extra)); combos, out, lines = [], [], []
    def cls(*c):
        if c not in combos: combos.append(c)
        return combos.index(c)
    P = lambda *a: out.append(' '.join(str(round(x, 4)) if isinstance(x, float) else str(x) for x in a))
    clr = lambda n: .3 if n.startswith(('RF', 'LNA')) else .155
    for (r, k), qs in PAD.items():
        n = net_of((r, k)) or '%s-%s' % (r, k)
        for u, v, w, h, ls in qs:
            b = (u - w / 2, v - h / 2, u + w / 2, v + h / 2)
            if r[0] == 'H': [P('K', l, 2, 0, u, v, u, v, d.HEAD) for l in (0, 1)]; continue
            l = 0 if 0 in list(ls) else 1
            if r[:3] == 'FID': P('K', l, 2, 0, u, v, u, v, 1.2); continue
            if r[:2] == 'TP': P('O', l, nid(n), 0, u, v, u, v, w / 2, .15); P('K', l, 1, 0, u, v, u, v, w / 2 + .11)
            else: P('O', l, nid(n), 1, *b, 0.0, clr(n)); P('K', l, 1, 1, *b, .11)
    for a, c, w, l, n in TR: P('O', l // 3, nid(n), 0, *uv(a), *uv(c), w / 2, clr(n))
    for p, n in VI: [P('O', l, nid(n), 0, *uv(p), *uv(p), .225, max(clr(n), .155)) for l in (0, 1)]
    P('K', 0, 2, 1, -SOLID, -SOLID, SOLID, SOLID, 0.0); P('K', 1, 1, 1, -PATCH, -PATCH, PATCH, PATCH, 0.0)   # solid ground plane under and beside the patch
    mu, mv = pos['U1'][:2]; P('K', 1, 2, 1, mu - 3.4, mv - 4.8, mu + 3.4, mv + 4.8, 0.0)                                   # ground only under the GNSS module
    P('K', 0, 2, 1, *COMPASS, 0.0); P('K', 1, 1, 1, *COMPASS, 0.0); P('K', 1, 2, 1, cu - .5, cv - .5, cu + .5, cv + .5, 0.0)      # nothing below the compass
    for l, b in silk_areas.CLEAN: P('K', l, 2, 1, *map(float, b), 0.0)
    for b in silk_areas.AREAS + silk_areas.TEXT: P('K', 0, 1, 1, *map(float, b), 0.0)       # no via in the artwork
    ring = []
    for cx, cy, a0 in ((E - R0, E - R0, 0), (R0 - E, E - R0, 90), (R0 - E, R0 - E, 180), (E - R0, R0 - E, 270)): ring += [(cx + R0 * math.cos(math.radians(a0 + i * 10)), cy + R0 * math.sin(math.radians(a0 + i * 10))) for i in range(10)]
    for a, c in zip(ring, ring[1:] + ring[:1]): [P('K', l, 2, 0, *a, *c, .35) for l in (0, 1)]
    P('M', 0, .5 - E, 0.0, E - .5, 0.0, E - .5, 2.5)                                   # the top is a plane first
    for n, w in NETS.items():
        items = [(0 if 0 in list(ls) else 1, u, v, x, h, r[:2] == 'TP') for (r, k), qs in PAD.items() if net_of((r, k)) == n for u, v, x, h, ls in qs]
        q = ['NET %d %s %d %d %g %g %g %g %g %d %d %d %d' % (ids[n], n, cls(w / 2, .155, 0), cls(.225, .155, 1), w, .155, 1, 1, 1.4, 99, 0, 0, len(items))]
        for l, u, v, x, h, tp in items:
            a, b = max((.9 if tp else x) / 2 - w / 2, .03), max((.9 if tp else h) / 2 - w / 2, .03); q += ['1', '%d 1 %.4f %.4f %.4f %.4f' % (l, u - a, v - b, u + a, v + b)]
        if n == '3V3':                                                                   # the planned supply and its pads are one terminal: the router cannot make a second way
            ends = [i for i, x in enumerate(q) if i % 2 == 0 and i and any(math.dist([(float(a) + float(b)) / 2 for a, b in zip(x.split()[2:4], x.split()[4:6])], at(*k)) < .01 for k in FED)]; assert len(ends) == len(FED)
            grp = [q[i] for i in ends] + ['1 0 %.4f %.4f %.4f %.4f' % (*a, *b) for a, b, _ in SUPPLY]; rest = [x for i in range(2, len(q), 2) if i not in ends for x in ('1', q[i])]
            q = [q[0].rsplit(' ', 1)[0] + ' %d' % (len(items) - len(FED) + 1), str(len(grp)), *grp, *rest]
        lines += q
    open(W + '/router.in', 'w').write('\n'.join(['%d %d 0.05 %.3f %.3f %d %d' % (*[round(2 * E / .05) + 1] * 2, *[-E - .025] * 2, len(combos), len(NETS))] + ['%g %g %d' % c for c in combos] + out + lines + ['END\n']))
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
R = .225; obs = [Point(PIN).buffer(1.75 + R)] + [box(*b).buffer(R) for b in silk_areas.AREAS + silk_areas.TEXT] + [box(*COMPASS).buffer(R)]
for k, qs in PAD.items():
    for u, v, w, h, ls in qs: obs.append(box(u - w / 2, v - h / 2, u + w / 2, v + h / 2).buffer(R + (3.2 if k[0][0] == 'H' else .7 if k[0][:3] == 'FID' else .125 if net_of(k) == 'GND' else .22)))
for a, c, w, l, n in TR: obs.append(LineString([uv(a), uv(c)]).buffer(R + w / 2 + (.11 if n == 'GND' else .22)))
for p, n in VI: obs.append(Point(uv(p)).buffer(2 * R + .25))
gnd = [unary_union([Polygon([uv(q) for q in p]).buffer(0) for n, k, p in FILL if n == 'GND' and k == 0]), box(.5 - E, .5 - E, E - .5, E - .5)]   # the bottom pour drops unconnected islands: the obstacles decide there
free = gnd[0].buffer(-.25).intersection(gnd[1].buffer(-.25)).difference(unary_union(obs)); have = [uv(p) for p, n in VI if n == 'GND']; step = .25; N = round(E / step)
def try_via(q, gap):
    if min((math.dist(q, h) for h in have), default=9) > gap and free.contains(Point(q)): via(*q); have.append(q)
rim = box(R0 - E, R0 - E, E - R0, E - R0).buffer(R0 - .85, 32).exterior; n0 = len(new)                                    # closed row of vias along the edge first
for i in range(int(rim.length / .1)): p = rim.interpolate(i * .1); try_via((round(p.x, 3), round(p.y, 3)), 1.95)
print('vias along the edge', len(new) - n0)
for i in range(-N, N + 1):
    for j in range(-N, N + 1):
        q = (i * step, j * step)
        try_via(q, 2.4)
save(); print('stitching vias', len(new))
