"""DC check of the power path at full load: voltage drop, loss, current density, field at the magnetometer of the flight controller. usage: dc_check.py <board>

Resistive grid over the eight copper layers of the saved, filled board. Load: 25 A in every motor, in at phase A and out at phase B, 100 A from the battery.
The peak at the edge of a pad is a grid value (feeding cell); wires and solder on the pads are not counted.
Inner layers 70 um (2 oz), outer 35 um. Vias touch only the layers where they have copper.
"""
import json, math, sys
import numpy as np, pyamg, cv2
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components
import design as d
from boardfile import *
THK = [.035] + [.07] * 6 + [.035]; Z = [0, -.1725, -.3925, -.6425, -.8625, -1.1125, -1.3325, -1.505]; RHO = 1.95e-5; SS = 4; I_M = 25.0      # copper at 50 C, ohm mm
MAG = json.load(open(HERE + '/../../05 - FC_B_KiCadProj/generator/placement.json'))['U8'][:2]; GAP_FC = 9.0                                        # sensor of the flight controller above, mm over this board
src = lambda q, i: {(q, k): i / 3 for k in '123'}
LOAD = {'VBAT_IN': {('J2', '1'): -4 * I_M, ('R1', '1'): 2 * I_M, ('R2', '1'): 2 * I_M}, 'VBAT': {('R1', '2'): -2 * I_M, ('R2', '2'): -2 * I_M, **{('Q%d1' % k, '5'): I_M for k in range(1, 5)}},
        'GND': {**{a: b for k in range(1, 5) for a, b in src('Q%d4' % k, -I_M).items()}, ('J3', '1'): 4 * I_M}}
for k in range(1, 5): LOAD['M%dA' % k] = {**src('Q%d1' % k, -I_M), ('J%d1' % k, '1'): I_M}; LOAD['M%dB' % k] = {('J%d2' % k, '1'): -I_M, ('Q%d4' % k, '5'): I_M}


def solve(net, h):
    n = int(56 / h); s = SS / h; o = 122.0; ink = np.zeros((8, n * SS, n * SS), np.uint8)
    px = lambda x, y: (int(round((x - o) * s * 16)), int(round((y - 72.0) * s * 16)))
    for nt, l, p in FILL:
        if nt == net: cv2.fillPoly(ink[l], [np.array([px(*q) for q in p], np.int32)], 1, shift=4)
    for a, c, w, l, nt in TR:
        if nt == net: cv2.line(ink[l], px(*a), px(*c), 1, max(1, int(round(w * s))), shift=4)
    pads_, vias = [(k, q) for k, qs in PAD.items() if d.PARTS[k[0]]['pins'].get(k[1]) == net for q in qs], [p for p, nt in VI if nt == net]
    for k, (u, v, w, hh, ls) in pads_:
        for l in ls: cv2.rectangle(ink[l], px(150 + u - w / 2, 100 - v - hh / 2), px(150 + u + w / 2, 100 - v + hh / 2), 1, -1, shift=4)
    for x, y in vias:
        for l in range(8):
            i, j = px(x, y)
            if l in (0, 7) or ink[l, max(j // 16 - 1, 0):j // 16 + 2, max(i // 16 - 1, 0):i // 16 + 2].any(): cv2.circle(ink[l], (i, j), int(.225 * s * 16), 1, -1, shift=4)
    cov = ink.reshape(8, n, SS, n, SS).mean((2, 4)); on = cov > .1
    for k, (u, v, w, hh, ls) in pads_:                                          # terminals, tabs and solder carry the current across the pad
        if w * hh > 5: cov[list(ls)[0], int((28 - v - hh / 2) / h):int((28 - v + hh / 2) / h) + 1, int((28 + u - w / 2) / h):int((28 + u + w / 2) / h) + 1] *= 6
    idx = -np.ones(on.shape, int); idx[on] = np.arange(on.sum()); N = on.sum(); I, J, C, D = [], [], [], []
    for l in range(8):
        g = THK[l] / RHO
        for ax in (0, 1):
            a = [slice(None)] * 2; c = [slice(None)] * 2; a[ax] = slice(0, -1); c[ax] = slice(1, None); a, c = tuple(a), tuple(c)
            ok = on[l][a] & on[l][c]; ca, cc = cov[l][a][ok], cov[l][c][ok]; I.append(idx[l][a][ok]); J.append(idx[l][c][ok]); C.append(g * 2 * ca * cc / (ca + cc)); D += [(l, ax)] * int(ok.sum())
    cell = lambda x, y: (min(n - 1, max(0, int((y - 72) / h))), min(n - 1, max(0, int((x - 122) / h)))); VE = []
    holes = [(x, y) for x, y in vias] + [(150 + q[0], 100 - q[1]) for k, q in pads_ if len(list(q[4])) == 8]
    for x, y in holes:
        i, j = cell(x, y); ls = [l for l in range(8) if on[l, i, j]]
        for a, c in zip(ls, ls[1:]): I.append([idx[a, i, j]]); J.append([idx[c, i, j]]); C.append([math.pi * .2 * .02 / (RHO * abs(Z[a] - Z[c]))]); D.append((a, 2)); VE.append((x, y, a, c))
    I, J, C = map(np.concatenate, (I, J, C)); I, J = I.astype(int), J.astype(int)
    rhs, where = np.zeros(N), {}
    for k, cur in LOAD[net].items():
        q = PAD[k][0]; l = list(q[4])[0]; ii = [idx[l, a, b] for a in range(cell(0, 100 - q[1] - q[3] / 2)[0], cell(0, 100 - q[1] + q[3] / 2)[0] + 1) for b in range(cell(150 + q[0] - q[2] / 2, 0)[1], cell(150 + q[0] + q[2] / 2, 0)[1] + 1)]
        ii = [i for i in ii if i >= 0]; rhs[ii] -= cur / len(ii); where[k] = ii
    comp = connected_components(csr_matrix((np.ones(len(I)), (I, J)), (N, N)), directed=False)[1]; main = comp[where[next(iter(where))][0]]
    lost = [k for k, ii in where.items() if comp[ii[0]] != main]; keep = comp == main; new = -np.ones(N, int); new[keep] = np.arange(keep.sum()); e = keep[I]; i, j, c = new[I[e]], new[J[e]], C[e]; m = keep.sum()
    A = coo_matrix((np.r_[c, c, -c, -c], (np.r_[i, j, i, j], np.r_[i, j, j, i])), (m, m)).tocsr() + coo_matrix(([1e3], ([0], [0])), (m, m)).tocsr()
    b = rhs[keep]; b -= b.sum() / m; x = pyamg.smoothed_aggregation_solver(A).solve(b, tol=1e-9, accel='cg'); V = np.zeros(N); V[keep] = x
    cur = C * (V[I] - V[J]); cur[~e] = 0
    where_v = {k: V[ii].mean() for k, ii in where.items()}; src = min(LOAD[net], key=LOAD[net].get); drop = {k: round(1e3 * (where_v[src] - v), 1) for k, v in where_v.items()}
    # field at the magnetometer
    yy, xx = np.meshgrid(np.arange(n) * h + 72 + h / 2, np.arange(n) * h + 122 + h / 2, indexing='ij'); P = np.zeros((N, 3)); lz = np.zeros(N)
    for l in range(8): P[idx[l][on[l]]] = np.c_[xx[on[l]], -yy[on[l]], np.full(on[l].sum(), Z[l])]
    mid = (P[I] + P[J]) / 2; dl = P[J] - P[I]; r = np.array([150 + MAG[0], -(100 - MAG[1]), GAP_FC]) - mid; B = 100 * (cur[:, None] * np.cross(dl, r) / (np.linalg.norm(r, axis=1) ** 3)[:, None]).sum(0)   # uT, mm, A
    nh = len(I) - len(VE); vi = np.abs(cur[nh:]); hot = np.argmax(vi) if len(vi) else None
    jd = np.abs(cur[:nh]) / h; lim = np.array([.5 * (THK[l] / .035) for l, _ in D[:nh]]) if nh else 0
    k = np.argmax(jd * np.array([.035 / THK[l] for l, _ in D[:nh]])); q = mid[k]
    loss.append(float((C * (V[I] - V[J]) ** 2)[e].sum())); print('%-8s loss %.2f W  drop %6.1f mV %-12s | peak %.2f A/mm (35 um equiv.) at (%.1f, %.1f) %s | hottest via %.2f A at %s | B %s uT%s' % (net, loss[-1], max(drop.values(), key=abs), max(drop, key=lambda a: abs(drop[a])), jd[k] * .035 / THK[D[k][0]], q[0] - 150, q[1] + 100, LAY[D[k][0]],
          vi[hot] if hot is not None else 0, tuple(round(z, 1) for z in (VE[hot][0] - 150, 100 - VE[hot][1])) if hot is not None else '-', B.round(2), ' LOST ' + str(lost) if lost else ''))
    return B


loss = []; tot = sum(solve(n, .2 if n == 'GND' else .1) for n in LOAD)
print('copper loss at full load %.1f W' % sum(loss))
print('field at the magnetometer of the flight controller, %.0f mm above, while phases A and B of every motor conduct: %.1f uT' % (GAP_FC, np.linalg.norm(tot)))
# A turning motor: every MOSFET carries a third of the current on average, the phases average to zero. This is what the magnetometer reads.
LOAD['VBAT'] = {('R1', '2'): -2 * I_M, ('R2', '2'): -2 * I_M, **{('Q%d%d' % (k, q), '5'): I_M / 3 for k in range(1, 5) for q in (1, 3, 5)}}
LOAD['GND'] = {**{a: b for k in range(1, 5) for q in (2, 4, 6) for a, b in src('Q%d%d' % (k, q), -I_M / 3).items()}, ('J3', '1'): 4 * I_M}
tot = sum(solve(n, .2 if n == 'GND' else .1) for n in ('VBAT_IN', 'VBAT', 'GND')); print('the same, average over a turn: %s = %.1f uT (Earth field 25..65 uT); wires not counted' % (tot.round(1), np.linalg.norm(tot)))
