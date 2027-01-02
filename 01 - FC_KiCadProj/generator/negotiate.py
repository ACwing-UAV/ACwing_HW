"""Routes the board with router.c and writes tracks and vias into the file. usage: negotiate.py <board with the hand-planned copper>"""
import json, math, os, re, subprocess, sys, uuid
from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree
import design as d
from boardfile import *
from route_plan import STEPS
from size import E, X
assert TR and VI, 'save the board with KiCad first (refill.py)'
NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0a004'); H = float(os.environ.get('GRID', .05)); uv = lambda p: (p[0] - 150, 100 - p[1]); LY = {'F.Cu': 0, 'B.Cu': 1}
src = open(HERE + '/prelayout.py').read(); ns = {'box': lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'ALL': [], 'pos': pos, 'E': E, 'X': X}
for name in ('SENS', 'CARD_KO', 'MOAT'): exec(re.search(r'^%s = .*' % name, src, re.M)[0], ns)
ns['ZONES'] = [(a, b, c, [tuple(q) for q in p]) for a, b, c, p in json.load(open(HERE + '/zones.json'))]; ZONES = [z for z in ns['ZONES'] if z[0] != 'GND']
HV = {'VBAT', 'VBAT_IN', 'VBAT_F', 'VBAT_SW', 'VBAT_DMP', 'BUCK_LX', 'BUCK_BOOT', 'BUCK_VCC'}
CL = .111; W0 = .12
def clr(n): return .205 if n in HV else .155 if n.startswith('USB_') and 'CC' not in n else CL
PLANE = {'GND': 1, '3V3_D': 2, '+5V': 3}; WORK = os.environ.get('FCW', '/tmp/fcm_build')
QUIET_NETS = {'SENS_SDA', 'SENS_SCL', 'BARO_INT', 'MAG_DRDY', 'MAG_C1', '3V3_S'}; CALM = QUIET_NETS | {'BOOT0', 'NRST', 'VREF', '3V3_A', 'HSE_IN', 'HSE_OUT', 'VCAP'}

# ---- nets in priority order; the first entry of a net sets width and layers
plan = {}
for _, st in STEPS:
    for e in st:
        if 'pads' not in e and e['net'] not in plan and e['net'] not in PLANE: plan[e['net']] = e
WIDTH = {'5V_BUCK': .4, '3V3_D': .3, '+5V': .3, 'VBAT': .3, 'VBAT_IN': .4, 'VBAT_F': .3, 'VBAT_SW': .4, 'VBUS': .25}      # pours widen them later
ids = {n: i + 1 for i, n in enumerate(plan)}; extra = {}; objs = []; names = []
def nid(n):
    if n in ids: return ids[n]
    return extra.setdefault(n, len(ids) + 1 + len(extra))
combos, net_line, out = [], [], []
def cls(hw, c, via=0):
    if (hw, c, via) not in combos: combos.append((hw, c, via))
    return combos.index((hw, c, via))
P = lambda *a: out.append(' '.join(str(round(x, 4)) if isinstance(x, float) else str(x) for x in a))

# ---- inner layer: slow nets only, only where In2 is ground
SLOW = {'QWA_EN', 'QWB_EN', 'QWA_FLT', 'QWB_FLT', 'BOOT0', 'NRST', 'WB_NRST', 'WB_BOOT0', 'WB_SWDIO', 'WB_SWCLK', 'SWDIO', 'SWCLK', 'UART6_TX', 'UART6_RX', 'LED_DIN', 'LED_FAULT_A', 'LED_STAT', 'LED_STAT_A', 'LED_PWR_A',
        'BUZZER', 'BUZZ_G', 'RC_RX', 'RC_TX', 'RC_RX_MCU', 'RC_TX_MCU', 'AUX_RX', 'AUX_TX', 'AUX_RX_MCU', 'AUX_TX_MCU', 'BLE_TX', 'BLE_RX', 'BLE_CTS', 'BLE_RTS', 'TLM_A_IN', 'TLM_B_IN', 'SD_DET', 'HS_GATE'} if os.environ.get('INNER', '1') != '0' else set()
if os.environ.get('INNER') == 'all': SLOW = set(plan)
LL = (0, 1, 2)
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
        if r[:2] == 'TP' and w < 1.7: l = 0 if 0 in list(ls) else 1; P('O', l, nid(n), 0, u, v, u, v, w / 2, .205); P('K', l, 1, 0, u, v, u, v, w / 2 + .11); continue
        if len(list(ls)) == 1:
            l = 0 if 0 in list(ls) else 1; P('O', l, nid(n), 1, *b, 0.0, clr(n))
            if not (r == 'U1' and w > 2): P('K', l, 1, 1, *b, .11)
        else:
            for l in LL: P('O', l, nid(n), 1, *b, 0.0, .2); P('K', l, 1, 1, *b, .13)
for a, c, w, l, n in TR:
    if l in (0, 3): P('O', l and 1, nid(n), 0, *uv(a), *uv(c), w / 2, clr(n))
for p, n in VI:
    for l in LL: P('O', l, nid(n), 0, *uv(p), *uv(p), .225, clr(n)); 
    
for p, n in VI: P('W', PLANE.get(n, 0), *uv(p))
for m in ns['MOAT']:
    for l in LL: P('K', l, 2, 1, *m[0], *m[2], 0.0)
for x0, y0, x1, y1 in ns['CARD_KO']: P('K', 1, 2, 1, x0, y0, x1, y1, 0.0)
for r, hu, hv in ns['SENS']:
    u, v = pos[r][:2]; imu = r in ('U5', 'U6'); a, b = (.85, .6) if imu else (.55, .55); bu, bv = (1.5, 1.25) if imu else (1., 1.); sl = 0 if pos[r][3] == 'T' else 1
    if round(pos[r][2]) % 180 == 90: a, b, bu, bv = b, a, bv, bu
    P('K', sl, 1, 1, u - bu, v - bv, u + bu, v + bv, 0.0); P('K', sl, 2, 1, u - a, v - b, u + a, v + b, 0.0)
    if not imu: P('K', 1, 2, 1, u - bu, v - bv, u + bu, v + bv, 0.0)
    for l in LL: P('M', l, u, v, u, v, {'U8': 9.0, 'U7': 6.0}.get(r, 3.2), {'U8': 3.0, 'U7': 2.5}.get(r, 1.8))
R = 3.5; ring = []
for cx, cy, a0 in ((E - R, E - R, 0), (R - E, E - R, 90), (R - E, R - E, 180), (E - R, R - E, 270)): ring += [(cx + R * math.cos(math.radians(a0 + i * 10)), cy + R * math.sin(math.radians(a0 + i * 10))) for i in range(10)]
for a, c in zip(ring, ring[1:] + ring[:1]):
    for l in LL: P('K', l, 2, 0, *a, *c, .32)
for l in LL: P('K', l, 2, 1, -E, -1.8, -20.4 - X, 8.6, 0.0)                       # antenna
P('K', 0, 2, 1, pos['J7'][0] - 4.7, -22.9 - X, pos['J7'][0] + 4.7, -16.95 - X, 0.0)                                         # no copper under the USB shell
P('Q', .2 - E, .2 - E, -16.4 - X, -18.6); P('Q', .2 - E, -18.6, -19.2, -13.0)                # compass corner: sensor nets only
for n, ly, _, poly in ZONES:
    if ly == 'In2.Cu':                                                              # crossing a split of the reference plane costs extra
        for a, c in zip(poly, poly[1:] + poly[:1]): P('M', 1, *a, *c, .2, 2.0)
    else:
        g = Polygon(poly); x0, y0, x1, y1 = g.bounds
        for i in range(int((x1 - x0) / .4) + 1):
            for j in range(int((y1 - y0) / .4) + 1):
                if g.contains(Point(x0 + i * .4, y0 + j * .4)): P('M', 0 if ly == 'F.Cu' else 1, x0 + i * .4, y0 + j * .4, x0 + i * .4, y0 + j * .4, .3, 8.0 if n in ('BUCK_LX', 'B33_SW') else 4.0)

from shapely import contains_xy
from shapely.ops import unary_union
import numpy as np
GN = round(2 * E / H) + 1; AX = np.arange(GN) * H - E; GX, GY = np.meshgrid(AX, AX)
def runs(tag, m):
    for j in range(GN):
        e = np.flatnonzero(np.diff(np.r_[0, m[j].astype(np.int8), 0]))
        for a, b in zip(e[::2], e[1::2]): P(*tag, j, int(a), int(b) - 1)
area = {n: unary_union([Polygon(z[3]) for z in ZONES if z[0] == n and z[1] == 'In2.Cu']) for n in PLANE if n != 'GND'}
runs(('G', 1), np.ones(GX.shape, bool)); reg = {n: g.buffer(-.28) for n, g in area.items()}
for n, g in reg.items(): runs(('G', PLANE[n]), contains_xy(g, GX, GY))
runs(('I',), contains_xy(unary_union(list(area.values()) + [box(-E, -E, -14, -8)]).buffer(.16 + W0 / 2), GX, GY))
# ---- terminals: copper already joined is one group
for n, e in list(plan.items()) + [(n, None) for n in PLANE]:
    items = [(l and 1, box(u - w / 2, v - h / 2, u + w / 2, v + h / 2), ('b', u, v, *((w, h) if r[:2] != 'TP' or w > 1.7 else (.9, .9)), r, k)) for (r, k), qs in PAD.items() if d.PARTS[r]['pins'].get(k) == n for u, v, w, h, ls in qs for l in ([0, 3] if len(list(ls)) > 1 else [0] if 0 in list(ls) else [3])]
    items += [(l and 1, LineString([uv(a), uv(c)]).buffer(w / 2), ('s', *uv(a), *uv(c))) for a, c, w, l, m in TR if m == n and l in (0, 3)]
    items += [(l, Point(uv(p)).buffer(.225), ('s', *uv(p), *uv(p))) for p, m in VI if m == n for l in LL]
    par = list(range(len(items)))
    def f(i):
        while par[i] != i: i = par[i]
        return i
    for i, a in enumerate(items):
        for j in range(i):
            c = items[j]
            if (a[0] == c[0] and a[1].intersects(c[1])) or a[2] == c[2]: par[f(i)] = f(j)
    for z, ly, _, poly in ZONES:
        if z != n: continue
        g = Polygon(poly).buffer(-.3 if ly == 'In2.Cu' else -.1)
        hit = [i for i, a in enumerate(items) if (a[2][0] == 's' and a[2][1:3] == a[2][3:5] and g.contains(Point(a[2][1:3])) if ly == 'In2.Cu' else a[0] == (0 if ly == 'F.Cu' else 1) and g.intersects(a[1]))]
        for i in hit[1:]: par[f(i)] = f(hit[0])
    groups = {}
    for i, a in enumerate(items): groups.setdefault(f(i), []).append(a)
    if e is None:                                                                   # supply pads: one object per piece without a via to its plane
        for g in groups.values():
            t = [q for q in g if q[2][0] == 'b']; thru = {q[2][1:3] for q in t if q[0] == 0} & {q[2][1:3] for q in t if q[0] == 1}
            if (n == 'GND' and thru) or any(q[2][0] == 's' and q[2][1:3] == q[2][3:5] and (n == 'GND' or reg[n].contains(Point(q[2][1:3]))) for q in g): continue
            t = [q for q in t if (q[2][5], q[2][6]) not in (('U13', '84'), ('U1', '17'))]
            if not t: continue
            w = .3 if n == '+5V' and min(min(q[2][3:5]) for q in t) > .45 else .2; k = len(plan) + len(objs) + 1; objs.append((n, w)); r0 = t[0][2]
            nm = '%s:%s.%s' % (n[:4], r0[5], r0[6]); nm += '#%d' % sum(x == nm for x in names); names.append(nm.split('#')[0]); q = ['NET %d %s %d %d %d %d %g %g %g %g %g %g %d %d %d 1' % (k, nm, nid(n), PLANE[n], cls(w / 2, CL), cls(.225, CL, 1), w, CL, 1, 1, 99, .8, 9, n == 'GND', 1), str(len(t))]
            for l, _, z in t: a, b = max(z[3] / 2 - w / 2, .03), max(z[4] / 2 - w / 2, .03); q.append('%d 1 %.4f %.4f %.4f %.4f' % (l, z[1] - a, z[2] - b, z[1] + a, z[2] + b))
            net_line += q
        continue
    w = WIDTH.get(n, e.get('width', W0)); L = e['layers']; lc = [L.get(x, 99) if isinstance(L, dict) else 1 if x in L else 99 for x in ('F.Cu', 'B.Cu')] + [1.6 if n in SLOW else 99]
    q = ['NET %d %s %d 0 %d %d %g %g %g %g %g %g %d %d %d %d' % (ids[n], n, ids[n], cls(w / 2, clr(n)), cls(.225, clr(n), 1), w, clr(n), *lc, 5.0 if n.startswith('USB_') and 'CC' not in n else 12.0 if n == 'SD_CK' else 2.5 if n.startswith(('IMU1_S', 'IMU2_S', 'SD_CK')) else 1.4, e.get('vias', 99), n in QUIET_NETS, n not in CALM, len(groups))]
    for g in groups.values():
        q.append(str(len(g)))
        for l, _, s in g:
            if s[0] == 'b': a, b = max(s[3] / 2 - w / 2, .03), max(s[4] / 2 - w / 2, .03); q.append('%d 1 %.4f %.4f %.4f %.4f' % (l, s[1] - a, s[2] - b, s[1] + a, s[2] + b))
            else: q.append('%d 0 %.4f %.4f %.4f %.4f' % (l, *s[1:]))
    net_line += q
head = ['%d %d %g %g %g %d %d' % (GN, GN, H, -E, -E, len(combos), len(plan) + len(objs))] + ['%g %g %d' % c for c in combos]
open(WORK + '/router.in', 'w').write('\n'.join(head + out + net_line + ['END\n']))
r = subprocess.run([WORK + '/router'], stdin=open(WORK + '/router.in'), stdout=subprocess.PIPE, stderr=open(WORK + '/router.log', 'w'), text=True); assert r.returncode == 0, r.returncode

# ---- polylines to tracks and vias
name = {i: n for n, i in ids.items()} | {len(plan) + 1 + i: o[0] for i, o in enumerate(objs)}; wid = {len(plan) + 1 + i: o[1] for i, o in enumerate(objs)}; put = {(round(uv(p)[0], 3), round(uv(p)[1], 3), n) for p, n in VI}; txt, cur, count = [], [], [0, 0]
def flush(k):
    n = name[k]; w = wid.get(k) or WIDTH.get(n, plan[n].get('width', W0) if n in plan else 0); i = 0
    while i + 1 < len(cur):
        a, b = cur[i], cur[i + 1]
        if a[0] != b[0] and (round(a[1], 3), round(a[2], 3), n) in put: i += 1; continue
        if a[0] != b[0]: put.add((round(a[1], 3), round(a[2], 3), n)); count[1] += 1; txt.append('\t(via\n\t\t(at %.4f %.4f)\n\t\t(size 0.45)\n\t\t(drill 0.2)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)' % (150 + a[1], 100 - a[2], n, uuid.uuid5(NS, str(len(txt))))); i += 1; continue
        j = i + 1; dx, dy = b[1] - a[1], b[2] - a[2]
        while j + 1 < len(cur) and cur[j + 1][0] == a[0] and abs(cur[j + 1][1] - cur[j][1] - dx) < 1e-6 and abs(cur[j + 1][2] - cur[j][2] - dy) < 1e-6: j += 1
        c = cur[j]; count[0] += 1; txt.append('\t(segment\n\t\t(start %.4f %.4f)\n\t\t(end %.4f %.4f)\n\t\t(width %g)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)' % (150 + a[1], 100 - a[2], 150 + c[1], 100 - c[2], w, ('F.Cu', 'B.Cu', 'In2.Cu')[a[0]], n, uuid.uuid5(NS, str(len(txt))))); i = j
for ln in r.stdout.split('\n'):
    if not ln: continue
    k, l, x, y = ln.split()
    if l == '-1': flush(int(k)); cur = []
    else: cur.append((int(l), round(float(x), 4), round(float(y), 4)))
i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
open(sys.argv[1], 'w').write(T[:i] + '\n' + '\n'.join(txt) + T[i:]); print('routed: tracks', count[0], 'vias', count[1])
