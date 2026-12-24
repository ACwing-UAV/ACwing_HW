"""DC check of the power nets: voltage drop, current density, field at the magnetometer. usage: dc_check.py <board>

Resistive grid over the four copper layers of the saved, filled board. The GND net carries the real return current,
so the field at U8 includes supply and return paths (inductors and board-to-board cables excluded).
"""
import math
import cv2, numpy as np, pyamg
from scipy.sparse import coo_matrix, csr_matrix
from scipy.sparse.csgraph import connected_components
import design as d
from boardfile import *
THK = [.035, .0152, .0152, .035]; Z = [0, -.228, -.708, -.934]; RHO = 1.75e-5; SS = 4
# ---- worst realistic load of a mini-UAV on 2S (A): net: {(ref, pad): current out of the net (+) or into it (-)}
VSS = [k for k, n in d.PARTS['U4']['pins'].items() if n == 'GND']; VDD = [k for k, n in d.PARTS['U4']['pins'].items() if n == '3V3_D']
def gnd(r): return [(r, k) for k, n in d.PARTS[r]['pins'].items() if n == 'GND'][:1]
LOAD = {'VBAT_IN': {('J1', '1'): -.93, ('F1', '1'): .93}, 'VBAT_F': {('F1', '2'): -.93, ('Q3', '3'): .93}, 'VBAT_SW': {('Q3', '2'): -.93, ('FB1', '1'): .93}, 'VBAT': {('FB1', '2'): -.93, ('U1', '2'): .465, ('U1', '3'): .465},
        '5V_BUCK': {('L1', '2'): -1.24, ('Q1', '3'): 1.24},
        '+5V': {('Q1', '2'): -1.24, ('U2', '4'): .3, ('U15', '5'): .15, ('U16', '5'): .1, ('FB4', '1'): .24, ('FB2', '1'): .03, ('U9', '6'): .15, ('U11', '6'): .15},
        '3V3_D': {('L2', '2'): -.41, **{('U4', k): .28 / len(VDD) for k in VDD}, ('U13', '17'): .02, ('J8', '4'): .1, ('FB3', '1'): .01}, 'RC_5V': {('U15', '1'): -.15, ('J5', '2'): .15}, 'AUX_5V': {('U16', '1'): -.1, ('J6', '2'): .1},
        'QWA_3V3': {('U9', '4'): -.15, ('J3', '2'): .15}, 'QWB_3V3': {('U11', '4'): -.15, ('J4', '2'): .15}, 'VLED': {('FB4', '2'): -.24, **{('LED%d' % i, '4'): .06 for i in (1, 2, 3, 4)}}}
G = {('J1', '2'): .93, ('U1', '17'): .31, **{('U4', k): -.28 / len(VSS) for k in VSS}, ('J5', '1'): -.15, ('J6', '1'): -.1}
for r, i in (('U2', .11), ('LED1', -.06), ('LED2', -.06), ('LED3', -.06), ('LED4', -.06), ('U13', -.02), ('J8', -.1), ('J3', -.15), ('J4', -.15), ('U3', -.03), ('C33', -.01)): G[gnd(r)[0]] = i
G[('U1', '17')] -= sum(G.values()); LOAD['GND'] = G   # sources: load returns, sinks: battery and converter returns


def solve(net, h):
    n = int(56 / h); s = SS / h; o = 122.0; ink = np.zeros((4, n * SS, n * SS), np.uint8)
    px = lambda x, y: (int(round((x - o) * s * 16)), int(round((y - 72.0) * s * 16)))
    for nt, l, p in FILL:
        if nt == net: cv2.fillPoly(ink[l], [np.array([px(*q) for q in p], np.int32)], 1, shift=4)
    for a, c, w, l, nt in TR:
        if nt == net: cv2.line(ink[l], px(*a), px(*c), 1, max(1, int(round(w * s))), shift=4)
    pads_, vias = [(k, q) for k, qs in PAD.items() if d.PARTS[k[0]]['pins'].get(k[1]) == net for q in qs], [p for p, nt in VI if nt == net]
    for k, (u, v, w, hh, ls) in pads_:
        for l in ls: cv2.rectangle(ink[l], px(150 + u - w / 2, 100 - v - hh / 2), px(150 + u + w / 2, 100 - v + hh / 2), 1, -1, shift=4)
    for x, y in vias:
        for l in range(4): cv2.circle(ink[l], px(x, y), int(.225 * s * 16), 1, -1, shift=4)
    cov = ink.reshape(4, n, SS, n, SS).mean((2, 4)); on = cov > .1; idx = -np.ones(on.shape, int); idx[on] = np.arange(on.sum()); N = on.sum(); I, J, C, D = [], [], [], []
    for l in range(4):
        g = THK[l] / RHO
        for ax in (0, 1):
            a = [slice(None)] * 2; c = [slice(None)] * 2; a[ax] = slice(0, -1); c[ax] = slice(1, None); a, c = tuple(a), tuple(c)
            ok = on[l][a] & on[l][c]; ca, cc = cov[l][a][ok], cov[l][c][ok]; I.append(idx[l][a][ok]); J.append(idx[l][c][ok]); C.append(g * 2 * ca * cc / (ca + cc)); D += [(l, ax)] * int(ok.sum())
    cell = lambda x, y: (min(n - 1, max(0, int((y - 72) / h))), min(n - 1, max(0, int((x - 122) / h)))); VE = []
    holes = [(x, y) for x, y in vias] + [(150 + q[0], 100 - q[1]) for k, q in pads_ if len(list(q[4])) == 4]
    for x, y in holes:
        i, j = cell(x, y); ls = [l for l in range(4) if on[l, i, j]]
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
    # field at U8, 0.5 mm above the board
    yy, xx = np.meshgrid(np.arange(n) * h + 72 + h / 2, np.arange(n) * h + 122 + h / 2, indexing='ij'); P = np.zeros((N, 3)); lz = np.zeros(N)
    for l in range(4): P[idx[l][on[l]]] = np.c_[xx[on[l]], -yy[on[l]], np.full(on[l].sum(), Z[l])]
    mid = (P[I] + P[J]) / 2; dl = P[J] - P[I]; r = np.array([150 + pos['U8'][0], -(100 - pos['U8'][1]), .5]) - mid; B = 100 * (cur[:, None] * np.cross(dl, r) / (np.linalg.norm(r, axis=1) ** 3)[:, None]).sum(0)   # uT, mm, A
    nh = len(I) - len(VE); vi = np.abs(cur[nh:]); hot = np.argmax(vi) if len(vi) else None
    jd = np.abs(cur[:nh]) / h; lim = np.array([.5 * (THK[l] / .035) for l, _ in D[:nh]]) if nh else 0
    k = np.argmax(jd * np.array([.035 / THK[l] for l, _ in D[:nh]])); q = mid[k]
    print('%-8s max drop %6.1f mV %-12s | peak %.2f A/mm (35 um equiv.) at (%.1f, %.1f) %s | hottest via %.2f A at %s | B %s uT%s' % (net, max(drop.values(), key=abs), max(drop, key=lambda a: abs(drop[a])), jd[k] * .035 / THK[D[k][0]], q[0] - 150, q[1] + 100, LAY[D[k][0]],
          vi[hot] if hot is not None else 0, tuple(round(z, 1) for z in (VE[hot][0] - 150, 100 - VE[hot][1])) if hot is not None else '-', B.round(2), ' LOST ' + str(lost) if lost else ''))
    return B


tot = sum(solve(n, .2 if n == 'GND' else .1) for n in LOAD)
print('field at U8 from supply and return copper: %s = %.2f uT (Earth field 25..65 uT)' % (tot.round(2), np.linalg.norm(tot)))
