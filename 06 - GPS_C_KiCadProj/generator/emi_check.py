"""Mass, line impedance, compass distances and field of the supply current. usage: emi_check.py <board>"""
import json, math, sys
from scipy.special import ellipk
from shapely.geometry import Polygon
from boardfile import *
from design import HALF, RADIUS
uv = lambda p: (p[0] - 150, 100 - p[1]); K = lambda k: ellipk(k * k); kp = lambda k: math.sqrt(1 - k * k)
def cpwg(w, s, h, er):
    k = w / (w + 2 * s); k1 = math.tanh(math.pi * w / 4 / h) / math.tanh(math.pi * (w + 2 * s) / 4 / h); r = K(kp(k)) / K(k) * K(k1) / K(kp(k1)); e = (1 + er * r) / (1 + r)
    return 60 * math.pi / math.sqrt(e) / (K(k) / K(kp(k)) + K(k1) / K(kp(k1)))
print('antenna line 1.0 mm, 0.2 mm gaps, 0.91 mm core: %.1f ohm (er 4.2..4.6: %.1f..%.1f)' % (cpwg(1, .2, .91, 4.4), cpwg(1, .2, .91, 4.2), cpwg(1, .2, .91, 4.6)))
area = 4 * HALF ** 2 - (4 - math.pi) * RADIUS ** 2 - 4 * math.pi * 1.6 ** 2; cu = sum(Polygon([uv(q) for q in p]).buffer(0).area for n, k, p in FILL)
m = {'laminate 0.91 mm': area * .91 * 1.85e-3, 'copper 35 um': cu * .035 * 8.96e-3, 'mask and legend': area * 2 * .02 * 1.4e-3, 'antenna (maker)': 18.0, 'GNSS module': .6, 'connectors, small parts, solder': .7}
print('mass [g]:', {k: round(v, 1) for k, v in m.items()}, 'total %.1f' % sum(m.values()))
c = pos['U3']; print('compass to:', {r: round(math.dist(c[:2], pos[r][:2]), 1) for r in ('H1', 'H2', 'H3', 'H4', 'J1', 'J2', 'U1', 'ANT1')})
B = [0.0] * 3; I = .3; h = -.95                                                 # 0.3 A through the supply tracks, return ignored: worst case
for a, e, w, l, n in TR:
    if n != '3V3': continue
    (x0, y0), (x1, y1) = uv(a), uv(e); N = 20
    if min(math.dist((x0, y0), c[:2]), math.dist((x1, y1), c[:2])) < 10: continue    # branch of the compass itself: microampere
    for i in range(N):
        x, y = x0 + (x1 - x0) * (i + .5) / N, y0 + (y1 - y0) * (i + .5) / N; dx, dy = (x1 - x0) / N, (y1 - y0) / N; rx, ry = c[0] - x, c[1] - y; r = math.hypot(rx, ry) * 1e-3
        B[2] += 1e-7 * I * abs(dx * ry - dy * rx) * 1e-6 / r ** 3
print('field of 0.3 A in the supply tracks at the compass, no return, all segments adding: < %.1f uT' % (B[2] * 1e6))
