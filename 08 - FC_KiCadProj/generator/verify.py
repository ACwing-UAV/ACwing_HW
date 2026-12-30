"""Independent look at the finished copper: antenna strip, slot, sensor bodies, fast bottom tracks over plane borders, supply pads without via. usage: verify.py <board>"""
import math, re, sys
from collections import Counter, defaultdict
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import design as d
from size import E, X
from boardfile import *
uv = lambda p: (p[0] - 150, 100 - p[1]); FI = [(n, l, Polygon([uv(q) for q in p]).buffer(0)) for n, l, p in FILL]; TK = [(n, l, LineString([uv(a), uv(c)]), w) for a, c, w, l, n in TR]
def inside(name, g, layers=range(4)):
    r = Counter()
    for n, l, p in FI:
        if l in layers and p.intersection(g).area > 1e-3: r['pour ' + n + ' ' + LAY[l]] += 1
    for n, l, s, w in TK:
        if l in layers and s.buffer(w / 2).intersects(g): r['track ' + n + ' ' + LAY[l]] += round(s.intersection(g).length, 2)
    for p, n in VI:
        if Point(uv(p)).buffer(.225).intersects(g): r['via ' + n] += 1
    print(name, dict(r) or 'free')
c = pos['U13'][1]; inside('antenna strip', box(-E, c - 5.2, -E + 2.6, c + 5.2)); inside('slot at the compass', box(-16.3 - X, -E, -15.9 - X, -17.1))
q = box(-E, -E, -16.4 - X, -18.6).union(box(-E, -18.6, -19.2 - X, -13)); inside('compass corner, outer layers', q, (0, 3))
for r, a, b in (('U5', 1.5, 1.25), ('U6', 1.5, 1.25), ('U7', 1, 1), ('U8', 1, 1)):
    u, v, rot, s = pos[r]; a, b = (b, a) if round(rot) % 180 == 90 else (a, b); inside('below %s, own layer' % r, box(u - a + .55, v - b + .55, u + a - .55, v + b - .55), (0 if s == 'T' else 3,))
sup = unary_union([p for n, l, p in FI if l == 2 and n in ('3V3_D', '+5V')]).buffer(.25).buffer(-.25); e = defaultdict(int)
for n, l, s, w in TK:
    if l == 3 and n.startswith(('SD_', 'IMU', 'USB', 'M', 'QW', 'SENS')):
        x = s.intersection(sup.boundary); e[n] += len(getattr(x, 'geoms', [x])) if not x.is_empty else 0
print('bottom tracks over a border of a supply area in In2:', {k: v for k, v in sorted(e.items()) if v})
print('length, vias:', {n: (round(sum(s.length for m, l, s, w in TK if m == n), 1), sum(m == n for p, m in VI)) for n in ('USB_DP', 'USB_DM', 'SD_CK', 'IMU1_SCK_S', 'IMU2_SCK_S', 'HSE_IN', 'HSE_OUT', 'BUCK_BOOT', 'BUCK_FB', 'BUCK_ILIM', 'BUCK_SS', 'BUCK_COMP', 'BUCK_CZ', 'BUCK_CS', 'BUCK_FSW', *['M%d' % i for i in range(1, 9)])})
ant = box(-E, c - 5.2, -E + 2.6, c + 5.2); print('nearest signal to the antenna strip (mm):', sorted((round(s.distance(ant) - w / 2, 2), n, LAY[l]) for n, l, s, w in TK if n != 'GND')[:4], '| nearest motor line', min((round(s.distance(ant), 1), n) for n, l, s, w in TK if n[0] == 'M' and n[1].isdigit()))
gv = [uv(p) for p, n in VI if n == 'GND']; far = sorted(((round(min(math.dist(uv(p), g) for g in gv), 2), n, tuple(round(x, 1) for x in uv(p))) for p, n in VI if n not in ('GND', '3V3_D', '+5V', 'VBUS', '3V3_S') and n[:4] not in ('VBAT', 'BUCK', '5V_B')), reverse=True); print('signal vias', len(far), 'without a ground via within 1.2 mm', sum(x[0] > 1.2 for x in far), 'worst', far[:6])
lx = unary_union([p for n, l, p in FI if n in ('BUCK_LX', 'BUCK_BOOT') and l == 3] + [s.buffer(w / 2) for n, l, s, w in TK if n in ('BUCK_LX', 'BUCK_BOOT') and l == 3]); print('distance to BUCK_LX/BOOT copper on the bottom:', {m: round(min(s.distance(lx) - w / 2 for n, l, s, w in TK if n == m and l == 3), 2) for m in ('BUCK_FB', 'BUCK_ILIM', 'BUCK_FSW', 'CUR_A', 'CUR_B', 'VBAT_SNS')})
print('motor lines: over a supply border on the bottom', sum(v for k, v in e.items() if re.fullmatch(r'M[1-8]', k)), '| layer changes', {n: sum(m == n for p, m in VI) for n in ['M%d' % i for i in range(1, 9)]}, '| ground via at the change (mm)', {n: round(min(math.dist(uv(p), g) for g in gv for p, m in VI if m == n), 2) for n in ['M%d' % i for i in range(1, 9)] if any(m == n for p, m in VI)}, '| bottom length', {n: round(sum(s.length for m, l, s, w in TK if m == n and l == 3), 1) for n in ['M%d' % i for i in range(1, 9)]})
for n in ('VBAT_IN', 'VBAT_F', 'VBAT_SW', 'VBAT', '5V_BUCK', '+5V', '3V3_D', 'VBUS'): print(n, 'vias', sum(m == n for p, m in VI), 'widths', dict(Counter(w for m, l, s, w in TK if m == n)), 'pour mm2', {LAY[l]: round(sum(p.area for m, k, p in FI if m == n and k == l), 1) for l in range(4) if any(m == n and k == l for m, k, p in FI)})
dist = lambda a, b: round(math.dist(pos[a][:2], pos[b][:2]), 1)
print('compass U8 to', {b: dist('U8', b) for b in ('L1', 'L2', 'U1', 'U2', 'F1', 'Q3', 'D1', 'Q1', 'H3', 'J7', 'U15', 'U16')}, '| barometer U7 to', {b: dist('U7', b) for b in ('U1', 'L1', 'U13', 'U15')}, '| IMU', {(a, b): dist(a, b) for a in ('U5', 'U6') for b in ('L1', 'L2')})
