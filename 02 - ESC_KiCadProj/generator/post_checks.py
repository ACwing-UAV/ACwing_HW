"""Angles, mass, heights, commutation loop, free areas for artwork, rim strip. usage: post_checks.py <board>"""
import math, sys
import plan, design as d
from boardfile import *
from shapely.geometry import Point, Polygon, box, LineString
from shapely.ops import unary_union
uv = lambda p: (p[0] - 150, 100 - p[1])
bad = [(n, LAY[l], uv(a), uv(e)) for a, e, w, l, n in TR for x, y in [(abs(e[0] - a[0]), abs(e[1] - a[1]))] if math.hypot(x, y) > .012 and min(x, y, abs(x - y)) > .004]
print('tracks', len(TR), 'vias', len(VS), 'not at 0/45/90 degrees:', len(bad), bad[:5]); print('narrowest track %.3f mm, inner %.3f mm; smallest via %.2f / %.2f mm' % (min(w for *_, w, l, n in TR if l in (0, LAST)), min(w for *_, w, l, n in TR if 0 < l < LAST), min(s for *_, s, dr in VS), min(dr for *_, dr in VS)))
O = Polygon(plan.OUTL); holes = 4 * math.pi * 4; A = O.area - holes; THK = [.035] + [.07] * (len(LAY) - 2) + [.035]
cu = 0
for l in range(len(LAY)):
    g = unary_union([region([uv(q) for q in p]) for n, k, p in FILL if k == l] + [LineString([uv(a), uv(e)]).buffer(w / 2) for a, e, w, k, n in TR if k == l] + [box(u - w / 2, v - h / 2, u + w / 2, v + h / 2) for z in PAD.values() for u, v, w, h, ls in z if l in ls and w < 7]); cu += g.area * THK[l]
fr4 = A * 1.6 - cu; m_board = cu * 8.96e-3 + fr4 * 1.9e-3
W = {'PG-TDSON-8': .10, 'R_Shunt_2512_CSS2H': .13, 'D_SMB': .10, 'C_0805_2012Metric': .018, 'R_0402_1005Metric': .0007, 'TSSOP-8_4.4x3mm_P0.65mm': .04, 'C_0402_1005Metric': .0015, 'SOT-23-6': .015, 'L_Bourns-SRN4018': .10, 'D_SOD-123F': .012, 'JST_SH_SM08B-SRSS-TB_1x08-1MP_P1.00mm_Horizontal': .22, 'QFN-28-1EP_4x4mm_P0.4mm': .04, 'VQFN-24-1EP_4x4mm_P0.5mm': .045, 'C_0603_1608Metric': .006, 'R_Array_Convex_4x0402': .003}
m_parts = sum(W.get(p['fp'], 0) for p in d.PARTS.values()); print('mass: board %.1f g (copper %.1f g), parts %.1f g, solder about 0.6 g: %.1f g without leads and capacitor' % (m_board, cu * 8.96e-3, m_parts, m_board + m_parts + .6))
H = {'PG-TDSON-8': 1.2, 'R_Shunt_2512_CSS2H': 1.3, 'D_SMB': 2.44, 'C_0805_2012Metric': 1.45, 'R_0402_1005Metric': .4, 'TSSOP-8_4.4x3mm_P0.65mm': 1.2, 'C_0402_1005Metric': .6, 'SOT-23-6': 1.1, 'L_Bourns-SRN4018': 1.8, 'D_SOD-123F': 1.2, 'JST_SH_SM08B-SRSS-TB_1x08-1MP_P1.00mm_Horizontal': 2.95, 'QFN-28-1EP_4x4mm_P0.4mm': .8, 'VQFN-24-1EP_4x4mm_P0.5mm': 1.0, 'C_0603_1608Metric': .9, 'R_Array_Convex_4x0402': .45}
for s, t in (('F', 'top'), ('B', 'bottom')):
    q = sorted(((H.get(d.PARTS[r]['fp'], 0), r, p) for r, p in pos.items() if (p[3] == 'B') == (s == 'B') and d.PARTS[r]['fp'] in H), reverse=True); hi = [(h, r, tuple(p[:2])) for h, r, p in q if h > (1.3 if s == 'B' else 1.5)]; print(t, 'highest', q[0][0], 'mm; above the MOSFET level:', hi)
# commutation loop from the geometry: ceramics v 12.65 / 14.55, drain, source v 5.78, phase vias 6.90, ground vias 4.97; return in In1 0.14 mm below the top
mu = 4e-7 * math.pi; w = 4.4e-3; a1 = 6.9e-3 * .5e-3; a2 = 1.8e-3 * 1.4e-3 + 1.0e-3 * .5e-3; a3 = 1.9e-3 * .7e-3 / 2; print('commutation loop: area %.1f + %.1f + %.1f mm2 (top, vias and low side, ceramics), copper loop about %.1f nH, with two packages about %.1f nH' % (a1 * 1e6, a2 * 1e6, a3 * 1e6, mu * (a1 / 5e-3 + a2 / w + a3 / 2.5e-3) * 1e9, mu * (a1 / 5e-3 + a2 / w + a3 / 2.5e-3) * 1e9 + .8))
edge = O.exterior; print('vias with copper in the rim strip (less than 0.55 mm from the edge):', [(n, tuple(round(x, 1) for x in uv(p))) for p, n, s, dr in VS if edge.distance(Point(uv(p))) - s / 2 < .549])
for l, t in ((0, 'top'), (LAST, 'bottom')):
    ob = unary_union([box(u - w / 2, v - h / 2, u + w / 2, v + h / 2).buffer(.15) for z in PAD.values() for u, v, w, h, ls in z if l in ls or w > 3.9] + [Point(uv(p)).buffer(s / 2) for p, n, s, dr in VS]); best = []
    for hh in (3.0, 2.5, 2.0):
        top = (0, None)
        for i in range(-92, 80):
            for j in range(-88, 84):
                x, y = i * .25, j * .25; w = 3.0
                if not O.buffer(-.6).contains(box(x, y, x + w, y + hh)) or ob.intersects(box(x, y, x + w, y + hh)): continue
                while O.buffer(-.6).contains(box(x, y, x + w + .25, y + hh)) and not ob.intersects(box(x, y, x + w + .25, y + hh)): w += .25
                if w > top[0]: top = (w, (x, y))
        best.append('%.2f x %.1f at %s' % (top[0], hh, top[1]))
    print('largest area without vias and pads,', t, best)
