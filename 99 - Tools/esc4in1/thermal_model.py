"""Continuous current of the ESC 4-in-1 without heat sink: losses and board temperature solved together. Nothing here is measured.

Board as a thin plate on a 1 mm grid: heat spreads in the copper of all layers, leaves through both faces (and the edge of nothing else).
MOSFET loss sits at the real place of each MOSFET, copper loss is spread over the board. All four motors carry the same current.
"""
import json, os
import numpy as np
from scipy.sparse import lil_matrix
from scipy.sparse.linalg import factorized

HERE = os.path.dirname(os.path.abspath(__file__))
PLACE = json.load(open(HERE + '/../../90 - Archive/ESC_4in1_KiCadProj/generator/placement.json'))
SIDE, K_CU, K_FR4, FILL = 55, 390.0, 0.8, 0.75          # mm, W/mK, W/mK in plane, share of each layer covered with copper


def solver(copper_mm, h):
    """Plate solver: returns f(power map in W per cell) -> temperature rise map in K. copper_mm: total copper thickness; h: W/m2K on each face."""
    g = (K_CU * copper_mm * FILL + K_FR4 * 1.0) * 1e-3; a = 2 * h * 1e-6; n = SIDE
    m = lil_matrix((n * n, n * n)); idx = lambda i, j: i * n + j
    for i in range(n):
        for j in range(n):
            nb = [(i + di, j + dj) for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= i + di < n and 0 <= j + dj < n]
            m[idx(i, j), idx(i, j)] = g * len(nb) + a
            for q in nb: m[idx(i, j), idx(*q)] = -g
    f = factorized(m.tocsc())
    return lambda p: f(p.ravel()).reshape(n, n)


def fet_cells():
    out = []
    for k in range(1, 5):
        for q in range(1, 7):
            u, v = PLACE['Q%d%d' % (k, q)][:2]; i, j = int(v + SIDE / 2), int(u + SIDE / 2)
            out.append((slice(max(i - 2, 0), i + 3), slice(max(j - 2, 0), j + 3)))
    return out


CELLS = fet_cells()


def r_hot(t_c): return 1.0 + 0.0045 * (t_c - 25) + 0.6e-5 * max(t_c - 25, 0) ** 2        # on-resistance against 25 C, 1.4 at 105 C, 1.6 at 130 C
def rho(t_c): return (1 + 0.0039 * (t_c - 50))                                          # copper against 50 C


def solve(i, d, board, fet, drive, h, t_air, f):
    """Temperatures (C) at motor current i (phase current at duty d is i, given directly) for one board: hottest place, mean, junction, total loss."""
    vbat = drive['vbat']; t_mean, t_fet = t_air + 40.0, t_air + 60.0
    for _ in range(40):
        r = fet['r'] * 1e-3 * r_hot(t_fet) / fet.get('n', 1)
        cond = 2 * r * i * i
        t_sw = (fet['qgd'] + 0.4 * fet['qgs']) * 1e-9 * fet.get('n', 1)
        sw = 0.0 if d >= 0.999 else drive['fsw'] * (vbat * i * t_sw * (0.5 / drive['ion'] + 0.5 / drive['ioff']) + vbat * (fet['qoss'] * fet.get('n', 1) + fet['qrr']) * 1e-9 + 2 * drive['dead'] * 0.8 * i)
        fets = 4 * (cond + sw); batt = 4 * i * d
        cu = (board['supply'] * 1e-3 + 0.15e-3) * batt ** 2 * rho(t_mean) + 4 * board['phase'] * 1e-3 * i * i * rho(t_mean)
        p = np.full((SIDE, SIDE), (cu + drive.get('house', 0.6)) / SIDE ** 2)
        for c in CELLS: p[c] += fets / 24 / 25
        t = t_air + f(p); new = max(t[c].mean() for c in CELLS); mean = t.mean()
        if new > 400: return dict(hot=999, mean=999, tj=999, loss=fets + cu, fets=fets, cu=cu)
        if abs(new - t_fet) < 0.02: break
        t_fet, t_mean = t_fet + 0.6 * (new - t_fet), t_mean + 0.6 * (mean - t_mean)
    return dict(hot=t.max(), mean=mean, tj=t_fet + fets / 24 * 1.2, loss=fets + cu, fets=fets, cu=cu)


def current(board, fet, drive, h, t_air, t_max):
    """Largest full-throttle motor current with the board below t_max at every throttle (propeller load: phase current ~ duty^2)."""
    f = solver(board['cu'], h); lo, hi = 2.0, 120.0
    for _ in range(18):
        mid = (lo + hi) / 2
        worst = max(solve(mid * d * d, d, board, fet, drive, h, t_air, f)['hot'] for d in (1.0, 0.95, 0.9, 0.85))
        lo, hi = (mid, hi) if worst < t_max else (lo, mid)
    return lo


BOARDS = {'rev A as routed': dict(supply=.59, phase=1.07, cu=.49),                           # copper resistances from dc_check.py on the routed board
          '6L 1 oz (first drawing)': dict(supply=1.06, phase=1.91, cu=0.21), '6L In2+In3 2 oz': dict(supply=.78, phase=1.26, cu=.28), '6L inner 2 oz': dict(supply=.68, phase=1.25, cu=.35),
          '8L inner 2 oz': dict(supply=.54, phase=.92, cu=.49), '8L all 2 oz': dict(supply=.42, phase=.73, cu=.56)}
FETS = {'STL160N6LF7': dict(r=2.5, qgd=14, qgs=12, qoss=64, qrr=40), 'STL270N6LF7': dict(r=1.3, qgd=25, qgs=20, qoss=147, qrr=85),
        'STL320N4LF8 40 V': dict(r=.8, qgd=6.9, qgs=20, qoss=102, qrr=74)}
FIRST = dict(vbat=25.2, fsw=48e3, ion=.45, ioff=.22, dead=310e-9)       # first drawing: STDRIVE101, 10 ohm, only 3 V drive the gate current at turn-off
REV_A = dict(vbat=25.2, fsw=24e3, ion=.5, ioff=1.0, dead=310e-9)        # STDRIVE102H, level 7: 0.5 A source, 1 A sink

if __name__ == '__main__':
    O, B = FETS['STL160N6LF7'], BOARDS
    cases = (('first drawing, 48 kHz', '6L 1 oz (first drawing)', 'STL160N6LF7', FIRST), ('rev A as routed', 'rev A as routed', 'STL270N6LF7', REV_A), ('rev A, prototypes with STL160', 'rev A as routed', 'STL160N6LF7', REV_A),
             ('rev A at 48 kHz', 'rev A as routed', 'STL270N6LF7', {**REV_A, 'fsw': 48e3}), ('rev A with 40 V MOSFETs', 'rev A as routed', 'STL320N4LF8 40 V', REV_A))
    print('A per motor, all four, 6S / 4S. Limit of the hottest place in the air: 85 C in 40 C | 95 C in 35 C | 115 C in 40 C; h 45 (wash), then h 25 (closed stack)')
    for name, b, q, dr in cases:
        print('%-34s' % name, ' || '.join(' | '.join('/'.join('%.0f' % current(B[b], FETS[q], {**dr, 'vbat': v}, h, ta, tm) for v in (25.2, 16.8)) for tm, ta in ((85, 40), (95, 35), (115, 40))) for h in (45, 25)), flush=True)
