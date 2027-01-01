"""Board temperature on the real copper: usage: thermal.py <board>   (dc_check.py must have run: copper loss map). Nothing here is measured.

Plate on a 1 mm grid inside the outline. In-plane conduction = copper really filled on every layer (cell by cell) + FR4; heat leaves through both faces with h (W/m2K). MOSFET loss at the real places,
copper loss from the solved current map, shunts, 0.6 W for controllers and regulators. Same assumptions as 99 - Tools/esc4in1/thermal_model.py, so the figures compare with the specification.
"""
from work import WORK
import json, math, sys
import numpy as np
from scipy.sparse import lil_matrix, identity, diags
from scipy.sparse.linalg import factorized
import plan
from boardfile import *
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
DC = json.load(open((WORK + '/dc.json'))); uv = lambda p: (p[0] - 150, 100 - p[1]); NX, NY = 46, 44; OUT = Polygon(plan.OUTL).difference(unary_union([Point(a * 15.25, b * 15.25).buffer(2) for a in (1, -1) for b in (1, -1)]))
cell = [[box(-23 + i, -22 + j, -22 + i, -21 + j) for i in range(NX)] for j in range(NY)]; THK = [.07] + [.061] * (len(LAY) - 2) + [.07]; cu = np.zeros((NY, NX))
for l in range(len(LAY)):
    g = [region([uv(q) for q in p]) for n, k, p in FILL if k == l]; t = STRtree(g)
    for j in range(NY):
        for i in range(NX): cu[j, i] += THK[l] * min(1, sum(g[k].intersection(cell[j][i]).area for k in t.query(cell[j][i])))
area = np.array([[c.intersection(OUT).area for c in r] for r in cell]); on = area > .3; idx = -np.ones((NY, NX), int); idx[on] = np.arange(on.sum()); N = on.sum()
g = (390 * cu + .8 * 1.1) * 1e-3 * np.minimum(1, area)                                        # W/K between neighbour cells
G = lil_matrix((N, N))
for j in range(NY):
    for i in range(NX):
        for dj, di in ((0, 1), (1, 0)):
            a, b = j + dj, i + di
            if on[j, i] and a < NY and b < NX and on[a, b]: q = 2 * g[j, i] * g[a, b] / (g[j, i] + g[a, b]); p, r = idx[j, i], idx[a, b]; G[p, p] += q; G[r, r] += q; G[p, r] -= q; G[r, p] -= q
G = G.tocsc(); A = area[on] * 1e-6; CAP = (cu * 3.45e-3 + (1.6 - cu).clip(0) * 1.9e-3 * area)[on]                                      # J/K: copper 3.45, FR4 1.9 J/cm3K
fets = [(r, p) for r, p in pos.items() if r[0] == 'Q']; F = np.zeros((NY, NX))
for r, (u, v, *_) in fets:
    q = box(u - 2.4, v - 2.9, u + 2.4, v + 2.9)
    for j in range(NY):
        for i in range(NX): F[j, i] += q.intersection(cell[j][i]).area / q.area / 24
for r, (u, v, *_) in fets: CAP[idx[int(v + 22), int(u + 23)]] += .1 * .5                       # 0.1 g each
CAP0 = CAP.copy()                                                                              # as in the earlier calculations: heat capacity of the shunts (0.13 g each) left out
for r in ('R1', 'R2'):
    for e in (-2, -1, 0, 1, 2): CAP[idx[int(pos[r][1] + 22 + e), int(pos[r][0] + 23)]] += .13 * .39 / 5
S = np.zeros((NY, NX)); [S.__setitem__((int(pos[r][1] + 22 + d), int(pos[r][0] + 23)), .1) for r in ('R1', 'R2') for d in (-2, -1, 0, 1, 2)]
HOUSE = np.where(on & (np.abs(np.arange(NY)[:, None] - 21.5) < 5), 1., 0); HOUSE *= .6 / HOUSE.sum(); H12 = np.zeros((NY, NX)); h56 = np.array(DC['heat']); H12 += h56[6:50, 5:51]      # map of dc_check: 1 mm cells from x -28, v +28 downwards
H12 = np.array(DC['heat'])[::-1][6:50, 5:51] * on; TOTCU = H12.sum()
r_hot = lambda t: 1 + .0045 * (t - 25) + .6e-5 * np.maximum(t - 25, 0) ** 2; rho = lambda t: 1 + .0039 * (t - 50)
FET = {'ISC009N06NM6 (60 V)': dict(r=.74, qgd=20, qgs=28, qoss=137, qrr=66), 'BSC016N06NS (60 V)': dict(r=1.4, qgd=13, qgs=22, qoss=81, qrr=78), 'BSC010N04LS6 (40 V)': dict(r=.95, qgd=7, qgs=17, qoss=88, qrr=60)}
def loss(i, d, f, fsw, tf, tm, T=None):
    """Loss map (W per cell) for motor current i at duty d; the current from the battery is i d."""
    t_sw = (f['qgd'] + .4 * f['qgs']) * 1e-9; sw = 0 if d >= .999 else fsw * (25.2 * i * t_sw * (.5 / .39 + .5 / .50) + 25.2 * (f['qoss'] + f['qrr']) * 1e-9 + 2 * 300e-9 * .8 * i)
    pf = 4 * (2 * f['r'] * 1e-3 * r_hot(tf) * i * i + sw); return pf * F + H12 * (i / DC['I']) ** 2 * rho(tm) + S * .15e-3 * (4 * i * d) ** 2 + HOUSE, pf
def steady(i, d, f, fsw, h, ta, fac):
    tf, tm = ta + 50, ta + 40
    for _ in range(40):
        p, pf = loss(i, d, f, fsw, tf, tm); t = ta + fac(p[on]); m = np.zeros((NY, NX)); m[on] = t; nf = (m * F).sum(); tm = t.mean()
        if nf > 400: return 999, 999, 0
        if abs(nf - tf) < .05: break
        tf += .6 * (nf - tf)
    return t.max(), tf + pf / 24 * .9, p.sum()
def limit(f, fsw, h, ta, tmax):
    fac = factorized((G + diags(2 * h * A)).tocsc()); lo, hi = 1., 60.
    for _ in range(14): m = (lo + hi) / 2; w = max(steady(m * d * d, d, f, fsw, h, ta, fac)[0] for d in (1, .95, .9, .85)); lo, hi = (m, hi) if w < tmax else (lo, m)
    return lo
def seconds(i, f, fsw, h=45, ta=40, t0=40, tmax=110, d=1., cap=None):
    cap = CAP if cap is None else cap; dt = .1; C = diags(cap / dt); fac = factorized((G + diags(2 * h * A) + C).tocsc()); t = np.full(N, float(t0)); s = 0; first = None
    while s < 120:
        m = np.zeros((NY, NX)); m[on] = t; p, _ = loss(i, d, f, fsw, (m * F).sum(), t.mean()); t = fac(p[on] + 2 * h * A * ta + cap / dt * t); s += dt
        m[on] = t; b = (m * F).sum()
        if t.max() > tmax and first is None: first = s
        if b > tmax: return first, s
    return first or 120, 120
if __name__ == '__main__':
    print('copper per layer cell, mean %.3f mm of %.3f; board %.0f mm2' % ((cu * on).sum() / on.sum(), sum(THK), area.sum()))
    for n, f in FET.items():
        for fsw in (24e3, 48e3):
            print('%s, %2.0f kHz, 6S: A per motor, all four, 40 C air' % (n, fsw / 1e3), ' | '.join('%d C: wash %.1f, closed %.1f' % (tm, limit(f, fsw, 45, 40, tm), limit(f, fsw, 25, 40, tm)) for tm in (85, 105)))
        print('   full throttle from 40 to 110 C: ' + ', '.join('%d A %.1f s (MOSFETs %.1f s)' % ((i,) + seconds(i, f, 48e3)) for i in (45, 55, 60)), '| the same without the heat capacity of the shunts: 55 A %.1f s' % seconds(55, f, 48e3, cap=CAP0)[0], '| from 70 C: ' + ', '.join('%d A %.1f s (%.1f s)' % ((i,) + seconds(i, f, 48e3, t0=70)) for i in (45, 55, 60)))
    f = FET['ISC009N06NM6 (60 V)']; fac = factorized((G + diags(2 * 45 * A)).tocsc()); p, _ = loss(12, 1, f, 48e3, 90, 80); m = np.zeros((NY, NX)); m[on] = 40 + fac(p[on]); j, i = np.unravel_index(m.argmax(), m.shape); print('hottest place at 12 A, full throttle: %.0f C at (%.1f, %.1f)' % (m.max(), i - 22.5, j - 21.5))
    f = FET['ISC009N06NM6 (60 V)']; fac = factorized((G + diags(2 * 45 * A)).tocsc())
    for i in (6.9, 8.5): print('Mech B1 %.1f A: hottest place %.0f C, junction %.0f C, loss %.1f W (wash, 40 C air)' % ((i,) + max(steady(i, d, f, 48e3, 45, 40, fac) for d in (1, .95, .9))))
