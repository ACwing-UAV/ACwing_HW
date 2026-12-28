"""Routes the board with router.c and writes tracks and vias into the file. usage: negotiate.py <board with the hand-planned copper>"""
import json, math, os, re, subprocess, sys, uuid
from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree
import design as d
from boardfile import *
from route_plan import STEPS
assert TR and VI, 'save the board with KiCad first (refill.py)'
NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0a004'); H = 0.05; uv = lambda p: (p[0] - 150, 100 - p[1]); LY = {'F.Cu': 0, 'B.Cu': 1}
src = open(HERE + '/prelayout.py').read(); ns = {'box': lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'ALL': []}
for name in ('SENS', 'CARD_KO', 'MOAT', 'ARTWORK', 'LOGO_BACK'): exec(re.search(r'^%s = .*' % name, src, re.M)[0], ns)
ns['ZONES'] = [(a, b, c, [tuple(q) for q in p]) for a, b, c, p in json.load(open(HERE + '/zones.json'))]; ZONES = [z for z in ns['ZONES'] if z[0] != 'GND']
HV = {'VBAT', 'VBAT_IN', 'VBAT_F', 'VBAT_SW', 'VBAT_DMP', 'BUCK_LX', 'BUCK_BOOT', 'BUCK_VCC'}
def clr(n): return .205 if n in HV else .155 if n.startswith('USB_') and 'CC' not in n else .135 if n.startswith(('IMU1', 'IMU2', 'SENS', 'MAG_C')) else .112
QUIET_NETS = {'SENS_SDA', 'SENS_SCL', 'BARO_INT', 'MAG_DRDY', 'MAG_C1', '3V3_S'}; CALM = QUIET_NETS | {'BOOT0', 'NRST', 'VREF', '3V3_A', 'HSE_IN', 'HSE_OUT', 'VCAP'}

# ---- nets in priority order; the first entry of a net sets width and layers
plan = {}
for _, st in STEPS:
    for e in st:
        if 'pads' not in e and e['net'] not in plan: plan[e['net']] = e
WIDTH = {'5V_BUCK': .4, '3V3_D': .3, '+5V': .3, 'VBAT': .3, 'VBAT_IN': .6, 'VBAT_F': .6, 'VBAT_SW': .6, 'VBUS': .25}      # pours widen them later
ids = {n: i + 1 for i, n in enumerate(plan)}; extra = {}
def nid(n):
    if n in ids: return ids[n]
    return extra.setdefault(n, len(ids) + 1 + len(extra))
combos, net_line, out = [], [], []
def cls(hw, c, via=0):
    if (hw, c, via) not in combos: combos.append((hw, c, via))
    return combos.index((hw, c, via))
P = lambda *a: out.append(' '.join(str(round(x, 4)) if isinstance(x, float) else str(x) for x in a))

# ---- inner signal layer (INNER=free: whole layer, for the comparison with 6 layers; INNER=split: only where In2 is ground)
INNER = os.environ.get('INNER', ''); LL = (0, 1, 2) if INNER else (0, 1)
SLOW = re.compile('USB|IMU|SD_|SENS|MAG|BARO|HSE|VCAP|VREF|3V3|5V|VBAT|VBUS|BUCK|B33|VLED|BUZZ_N|QUIET')
# ---- obstacles
for (r, k), qs in PAD.items():
    n = d.PARTS[r]['pins'].get(k) if k else None; n = n or '%s-%s' % (r, k)
    for u, v, w, h, ls in qs:
        b = (u - w / 2, v - h / 2, u + w / 2, v + h / 2)
        if r[0] == 'H':
            for l in LL: P('K', l, 2, 0, u, v, u, v, 3.9)      # screw head and washer
            continue
        if r[:3] == 'FID':
            l = 0 if 0 in list(ls) else 1; P('K', l, 2, 0, u, v, u, v, w / 2 + .66); continue
        if r[:2] == 'TP' and w < 1.9: l = 0 if 0 in list(ls) else 1; P('O', l, nid(n), 0, u, v, u, v, w / 2, .205); P('K', l, 1, 0, u, v, u, v, w / 2 + .11); continue
        if len(list(ls)) == 1:
            l = 0 if 0 in list(ls) else 1; P('O', l, nid(n), 1, *b, 0.0, clr(n))
            if not (r == 'U1' and w > 2): P('K', l, 1, 1, *b, .11)
        else:
            for l in LL: P('O', l, nid(n), 1, *b, 0.0, .2)
for a, c, w, l, n in TR:
    if l in (0, 3): P('O', l // 3, nid(n), 0, *uv(a), *uv(c), w / 2, clr(n))
for p, n in VI:
    for l in LL: P('O', l, nid(n), 0, *uv(p), *uv(p), .225, max(clr(n), .13))
for m in ns['MOAT']:
    for l in LL: P('K', l, 2, 1, *m[0], *m[2], 0.0)
for x0, y0, x1, y1 in ns['CARD_KO']: P('K', 1, 2, 1, x0, y0, x1, y1, 0.0)
for r, hu, hv in ns['SENS']:
    u, v = pos[r][:2]; imu = r in ('U5', 'U6'); a, b = (.85, .6) if imu else (.55, .55); bu, bv = (1.5, 1.25) if imu else (1., 1.); sl = 0 if pos[r][3] == 'T' else 1
    if round(pos[r][2]) % 180 == 90: a, b, bu, bv = b, a, bv, bu
    P('K', sl, 1, 1, u - bu, v - bv, u + bu, v + bv, 0.0); P('K', sl, 2, 1, u - a, v - b, u + a, v + b, 0.0)
    if not imu: P('K', 1, 2, 1, u - bu, v - bv, u + bu, v + bv, 0.0)
    for l in LL: P('M', l, u, v, u, v, {'U8': 9.0, 'U7': 6.0}.get(r, 3.2), {'U8': 3.0, 'U7': 2.5}.get(r, 1.8))
E, R = 23.0, 3.5; ring = []
for cx, cy, a0 in ((E - R, E - R, 0), (R - E, E - R, 90), (R - E, R - E, 180), (E - R, R - E, 270)): ring += [(cx + R * math.cos(math.radians(a0 + i * 10)), cy + R * math.sin(math.radians(a0 + i * 10))) for i in range(10)]
for a, c in zip(ring, ring[1:] + ring[:1]):
    for l in LL: P('K', l, 2, 0, *a, *c, .32)
for l in LL: P('K', l, 2, 1, -23.0, -1.8, -20.4, 8.6, 0.0)                       # antenna
P('K', 0, 2, 1, .05, -22.9, 9.45, -16.95, 0.0)                                         # no copper under the USB shell
INK = {(round(x / .1), round(y / .1)) for q in json.load(open(HERE + '/ink.json') if os.path.exists(HERE + '/ink.json') else __import__('io').StringIO('{}')).values() for p in q if len(p) > 3 for g in [Polygon(p).buffer(.03)] for x0, y0, x1, y1 in [g.bounds]
       for x in [x0 + i * .1 for i in range(int((x1 - x0) / .1) + 2)] for y in [y0 + j * .1 for j in range(int((y1 - y0) / .1) + 2)] if g.contains(Point(x, y))}
for i, j in sorted(INK): P('K', 0, 1, 0, i * .1, j * .1, i * .1, j * .1, -.125)         # no via drill through logo, names, frame or gold, both sides (ink.json from silk.py)
P('Q', -22.8, -22.8, -16.4, -18.6); P('Q', -22.8, -18.6, -19.2, -13.0)                # compass corner: sensor nets only
for n, ly, _, poly in ZONES:
    if ly == 'In2.Cu':                                                              # crossing a split of the reference plane costs extra
        for a, c in zip(poly, poly[1:] + poly[:1]): P('M', 1, *a, *c, .2, 3.0)
        if n == '+5V':                                                              # no foreign via in the narrow 5 V ring
            g = Polygon(poly).buffer(-.1); x0, y0, x1, y1 = g.bounds; cell = [(x0 + i * .25, y0 + j * .25) for i in range(int((x1 - x0) * 4) + 1) for j in range(int((y1 - y0) * 4) + 1)]
            for q in cell:
                if g.contains(Point(q)): P('V', 0, nid(n), *q, .15)
    else:
        g = Polygon(poly); x0, y0, x1, y1 = g.bounds
        for i in range(int((x1 - x0) / .4) + 1):
            for j in range(int((y1 - y0) / .4) + 1):
                if g.contains(Point(x0 + i * .4, y0 + j * .4)): P('M', 0 if ly == 'F.Cu' else 1, x0 + i * .4, y0 + j * .4, x0 + i * .4, y0 + j * .4, .3, 8.0 if n in ('BUCK_LX', 'B33_SW') else 4.0)

if INNER == 'split':
    for n, ly, _, poly in ZONES:
        if ly != 'In2.Cu': continue
        g = Polygon(poly); x0, y0, x1, y1 = g.bounds
        for i in range(int((x1 - x0) * 5) + 1):
            for j in range(int((y1 - y0) * 5) + 1):
                if g.contains(Point(x0 + i * .2, y0 + j * .2)): P('K', 2, 0, 0, x0 + i * .2, y0 + j * .2, x0 + i * .2, y0 + j * .2, .2)
# ---- terminals: copper already joined is one group
for n, e in plan.items():
    items = [(l // 3 if l != 3 else 1, box(u - w / 2, v - h / 2, u + w / 2, v + h / 2), ('b', u, v, *((w, h) if r[:2] != 'TP' or w > 1.9 else (.9, .9)))) for (r, k), qs in PAD.items() if d.PARTS[r]['pins'].get(k) == n for u, v, w, h, ls in qs for l in ([0] if 0 in list(ls) else [3])]
    items += [(l // 3, LineString([uv(a), uv(c)]).buffer(w / 2), ('s', *uv(a), *uv(c))) for a, c, w, l, m in TR if m == n and l in (0, 3)]
    items += [(l, Point(uv(p)).buffer(.225), ('s', *uv(p), *uv(p))) for p, m in VI if m == n for l in LL]
    par = list(range(len(items)))
    def f(i):
        while par[i] != i: i = par[i]
        return i
    for i, a in enumerate(items):
        for j in range(i):
            c = items[j]
            if (a[0] == c[0] and a[1].intersects(c[1])) or (a[2][0] == c[2][0] == 's' and a[2] == c[2]): par[f(i)] = f(j)
    pads_same = {}
    for z, ly, _, poly in ZONES:
        if z != n: continue
        g = Polygon(poly).buffer(-.3 if ly == 'In2.Cu' else -.1)
        hit = [i for i, a in enumerate(items) if (a[2][0] == 's' and a[2][1:3] == a[2][3:5] and g.contains(Point(a[2][1:3])) if ly == 'In2.Cu' else a[0] == (0 if ly == 'F.Cu' else 1) and g.intersects(a[1]))]
        for i in hit[1:]: par[f(i)] = f(hit[0])
    groups = {}
    for i, a in enumerate(items): groups.setdefault(f(i), []).append(a)
    w = WIDTH.get(n, e.get('width', .125)); L = e['layers']; lc = [L.get(x, 99) if isinstance(L, dict) else 1 if x in L else 99 for x in ('F.Cu', 'B.Cu')] + [99 if INNER == 'split' and SLOW.search(n) else 1.1 if INNER else 99]
    q = ['NET %d %s %d %d %g %g %g %g %g %g %d %d %d %d' % (ids[n], n, cls(w / 2, clr(n)), cls(.225, max(clr(n), .13), 1), w, clr(n), *lc, 1.4, e.get('vias', 99), n in QUIET_NETS, n not in CALM, len(groups))]
    for g in groups.values():
        q.append(str(len(g)))
        for l, _, s in g:
            if s[0] == 'b': a, b = max(s[3] / 2 - w / 2, .03), max(s[4] / 2 - w / 2, .03); q.append('%d 1 %.4f %.4f %.4f %.4f' % (l, s[1] - a, s[2] - b, s[1] + a, s[2] + b))
            else: q.append('%d 0 %.4f %.4f %.4f %.4f' % (l, *s[1:]))
    net_line += q
head = ['%d %d %g %g %g %d %d' % (921, 921, H, -23.0, -23.0, len(combos), len(plan))] + ['%g %g %d' % c for c in combos]
open('/tmp/fcm_build/router.in', 'w').write('\n'.join(head + out + net_line + ['END\n']))
r = subprocess.run(['/tmp/fcm_build/router'], stdin=open('/tmp/fcm_build/router.in'), stdout=subprocess.PIPE, stderr=open('/tmp/fcm_build/router.log', 'w'), text=True); assert r.returncode == 0, r.returncode

# ---- polylines to tracks and vias
name = {i: n for n, i in ids.items()}; txt, cur, count = [], [], [0, 0]
def flush(k):
    n = name[k]; w = WIDTH.get(n, plan[n].get('width', .125)); i = 0
    while i + 1 < len(cur):
        a, b = cur[i], cur[i + 1]
        if a[0] != b[0]: count[1] += 1; txt.append('\t(via\n\t\t(at %.4f %.4f)\n\t\t(size 0.45)\n\t\t(drill 0.2)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)' % (150 + a[1], 100 - a[2], n, uuid.uuid5(NS, str(len(txt))))); i += 1; continue
        j = i + 1; dx, dy = b[1] - a[1], b[2] - a[2]
        while j + 1 < len(cur) and cur[j + 1][0] == a[0] and abs(cur[j + 1][1] - cur[j][1] - dx) < 1e-6 and abs(cur[j + 1][2] - cur[j][2] - dy) < 1e-6: j += 1
        c = cur[j]; count[0] += 1; txt.append('\t(segment\n\t\t(start %.4f %.4f)\n\t\t(end %.4f %.4f)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)' % (150 + a[1], 100 - a[2], 150 + c[1], 100 - c[2], w, ('F.Cu', 'B.Cu')[a[0]], n, uuid.uuid5(NS, str(len(txt))))); i = j
for ln in r.stdout.split('\n'):
    if not ln: continue
    k, l, x, y = ln.split()
    if l == '-1': flush(int(k)); cur = []
    else: cur.append((int(l), round(float(x), 4), round(float(y), 4)))
i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
open(sys.argv[1], 'w').write(T[:i] + '\n' + '\n'.join(txt) + T[i:]); print('routed: tracks', count[0], 'vias', count[1])
