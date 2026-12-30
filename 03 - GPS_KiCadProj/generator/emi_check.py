"""Mass, line impedance, compass distances and field of the supply current. usage: emi_check.py <board>"""
import json, math, sys
import numpy as np
import design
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
# Real currents: resistor network of all 3V3 tracks, 0.3 A from J1 to J2 (next device on the chain) and 0.1 A from J1 to the module; return in the ground plane ignored.
S = [(uv(a), uv(e), w, l) for a, e, w, l, n in TR if n == '3V3']; V = [uv(p) for p, n in VI if n == '3V3']; on = lambda p, a, b: abs(math.dist(p, a) + math.dist(p, b) - math.dist(a, b)) < 2e-3
P3 = {k: q for k, q in PAD.items() if design.PARTS[k[0]]['pins'].get(k[1]) == '3V3'}; node, L = {}, []
def nd(p, l): return node.setdefault((round(p[0], 2), round(p[1], 2), l), len(node))
for a, b, w, l in S:
    cut = [a, b] + [p for c, e, _, m in S if m == l for p in (c, e) if on(p, a, b)] + [p for p in V if on(p, a, b)]
    cut = sorted({(round(x, 2), round(y, 2)) for x, y in cut}, key=lambda p: math.dist(p, a)); L += [(nd(p, l), nd(q, l), math.dist(p, q) / w * .5e-3, p, q, l) for p, q in zip(cut, cut[1:])]
J = [(nd(p, 0), nd(p, 3), 1e-3) for p in V]; at = {}
for k, q in P3.items():
    u, v, w, h, ls = q[0]; at[k] = len(node); node[k] = at[k]
    J += [(at[k], i, 1e-4) for key, i in list(node.items()) if len(key) == 3 and key[2] in list(ls) and abs(key[0] - u) <= w / 2 + .01 and abs(key[1] - v) <= h / 2 + .01]
N = len(node); Gm = np.eye(N) * 1e-9; I = np.zeros(N); I[at['J1', '2']] += .4; I[at['J2', '2']] -= .3; I[at['U1', '8']] -= .1
for i, j, r, *_ in L + J: Gm[i, i] += 1 / r; Gm[j, j] += 1 / r; Gm[i, j] -= 1 / r; Gm[j, i] -= 1 / r
x = np.linalg.solve(Gm, I); vec, tot, near = np.zeros(3), 0.0, 0.0; g = sorted({n[2] for n in node if len(n) == 3})
print('supply drop J1 to J2 at 0.3 A: %.0f mV, to the module %.0f mV' % (1e3 * (x[at['J1', '2']] - x[at['J2', '2']]), 1e3 * (x[at['J1', '2']] - x[at['U1', '8']])))
for i, j, r, p, q, l in L:
    A = (x[i] - x[j]) / r; M = 40; D = (np.array(q) - np.array(p)) / M
    for k in range(M):
        m = np.array(p) + D * (k + .5); R = np.array([c[0] - m[0], c[1] - m[1], -.5 - (0 if l else .95)]) * 1e-3; d_ = np.array([*D, 0]) * 1e-3; b = 1e-7 * A * np.cross(d_, R) / np.linalg.norm(R) ** 3; vec += b; tot += np.linalg.norm(b)
    if min(math.dist(p, c[:2]), math.dist(q, c[:2])) < 10: near = max(near, abs(A))
print('largest supply current in a track within 10 mm of the compass: %.4f A' % near)
print('field at the compass: %.2f uT with signs, < %.2f uT with all segments adding' % (np.linalg.norm(vec) * 1e6, tot * 1e6)); sys.exit(near > .005)
