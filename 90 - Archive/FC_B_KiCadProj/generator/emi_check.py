"""Interference check at the sensors. usage: cad run emi_check.py <board>

Magnetometer U8: Biot-Savart of every routed segment of the current-carrying nets, magnitudes added and the return
current ignored (upper bound), dipole estimate for the inductors. Also: copper under the sensors and fast nets nearby.
"""
import math, sys
from collections import defaultdict
from cad import kicad_pcb
b = kicad_pcb.read(sys.argv[1])
I = {'VBAT_IN': .9, 'VBAT': .9, 'BUCK_LX': 1.2, '5V_BUCK': 1.0, '+5V': 1.0, 'B33_SW': .8, '3V3_D': .6, 'VBUS': .5, 'VLED': .14, 'QWA_3V3': .15, 'QWB_3V3': .15, '3V3_S': .01, '5V_S': .01, 'BUZZ_N': .1}
Z = {'F.Cu': 0.0, 'In1.Cu': -.23, 'In2.Cu': -.71, 'B.Cu': -.94}
def field(p, h, a, c, z, i):
    """uT of a straight segment a-c at height z, seen from p at height h (mm)."""
    ax, ay, az = a[0] - p[0], a[1] - p[1], z - h; cx, cy, cz = c[0] - p[0], c[1] - p[1], z - h
    L = math.dist(a, c)
    if L < 1e-6: return 0
    ux, uy = (c[0] - a[0]) / L, (c[1] - a[1]) / L; ta, tc = ax * ux + ay * uy, cx * ux + cy * uy
    d = math.sqrt(max((ax * uy - ay * ux) ** 2 + az * az, 1e-4))
    return 100 * i / d * abs(tc / math.hypot(tc, d) - ta / math.hypot(ta, d))
m = b.part('U8').at; by, img = defaultdict(float), defaultdict(float); near = {}
for t in b.tracks:
    n = (t.net or '').lstrip('/')
    for a, c in zip(t.points, t.points[1:]):
        k = max(1, int(math.dist(a, c)))
        dmin = min(math.dist(m, (a[0] + (c[0] - a[0]) * i / k, a[1] + (c[1] - a[1]) * i / k)) for i in range(k + 1))
        if n in I:
            g = {'F.Cu': 'In1.Cu', 'In2.Cu': 'In1.Cu', 'B.Cu': 'In2.Cu'}.get(t.layer, 'In1.Cu'); im = 2 * Z[g] - Z[t.layer]
            by[n] += field(m, .5, a, c, Z[t.layer], I[n]); img[n] += abs(field(m, .5, a, c, Z[t.layer], I[n]) - field(m, .5, a, c, im, I[n])); near[n] = min(near.get(n, 99), dmin)
print('Magnetometer, tracks: net: (no return, with plane return, nearest) uT:', {k: (round(v, 2), round(img[k], 2), '%.1f mm' % near[k]) for k, v in sorted(by.items(), key=lambda x: -x[1])}, 'sum', round(sum(by.values()), 2), round(sum(img.values()), 2))
for l, i in (('L1', .8), ('L2', .5)):
    r = math.dist(m, b.part(l).at); mom = 12 * math.pi * 1.5e-3 ** 2 * i * .05
    print('  %s at %.1f mm: shielded inductor dipole about %.3f uT' % (l, r, 2e-7 * mom / (r * 1e-3) ** 3 * 1e6))
fast = ('M', 'SD_', 'USB', 'LED', 'B33', 'BUCK', 'QW', 'RC_', 'AUX', 'BLE', 'IMU', 'VLED', '+5V', '3V3_D')
for s, half in (('U5', (1.5, 1.25)), ('U6', (1.5, 1.25)), ('U7', (1.0, 1.0)), ('U8', (1.0, 1.0))):
    c = b.part(s).at; own = {(p.net or '').lstrip('/') for p in b.part(s).pads}; inside, close = defaultdict(set), defaultdict(float)
    for t in b.tracks:
        n = (t.net or '').lstrip('/')
        for a, e in zip(t.points, t.points[1:]):
            k = max(1, int(math.dist(a, e) / .1))
            for i in range(k + 1):
                x, y = a[0] + (e[0] - a[0]) * i / k - c[0], a[1] + (e[1] - a[1]) * i / k - c[1]
                if abs(x) < half[0] - .6 and abs(y) < half[1] - .6: inside[t.layer].add(n)
                r = math.hypot(x, y)
                if n not in own and n.startswith(fast) and r < 4: close[n, t.layer] = min(close.get((n, t.layer), 9), r)
    v = [(q.net or '').lstrip('/') for q in b.vias if abs(q.at[0] - c[0]) < half[0] and abs(q.at[1] - c[1]) < half[1]]
    print(s, 'tracks under package:', dict(inside), 'vias under package:', v, 'foreign fast nets < 4 mm:', {k: round(x, 1) for k, x in close.items()})
