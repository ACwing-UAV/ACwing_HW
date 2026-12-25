"""Which motors go to ESC A and ESC B? Checks, for each frame, what is left when one whole 4-in-1 ESC stops.

Thrust per motor 0..1. "left" = largest total thrust with zero roll, pitch and yaw torque, as a share of the healthy frame.
"rank" 4 = roll, pitch, yaw and thrust can still be commanded independently round that point.
Authority = largest torque at half of the remaining thrust, relative to the healthy frame at the same share of its thrust.
"""
from itertools import combinations
import numpy as np
from scipy.optimize import linprog

KQ = 0.2    # yaw torque per thrust and arm length, only scales the yaw row


def ring(n, offset, spin=None):
    a = np.radians(offset + np.arange(n) * 360 / n)
    s = spin if spin is not None else [(-1) ** i for i in range(n)]
    return [(np.cos(x), np.sin(x), q) for x, q in zip(a, s)]


def coax(n, offset):    # upper ring first, lower ring turns the other way
    spin = [(-1) ** i for i in range(n)] if n % 2 == 0 else [1] * n
    return ring(n, offset, spin) + ring(n, offset, [-q for q in spin])


FRAMES = {'quad X': ring(4, 45), 'hexa X (flat)': ring(6, 30), 'Y6 (coaxial)': coax(3, 60),
          'octo X (flat)': ring(8, 22.5), 'octo + (flat)': ring(8, 0), 'X8 (coaxial)': coax(4, 45)}


def effect(motors):
    m = np.array(motors)
    return np.array([m[:, 1], m[:, 0], KQ * m[:, 2]])    # roll, pitch, yaw rows


def trim(motors):
    b = effect(motors)
    r = linprog(-np.ones(len(motors)), A_eq=b, b_eq=np.zeros(3), bounds=(0, 1))
    return -r.fun


def authority(motors, share):
    b, n, out = effect(motors), len(motors), []
    for axis in range(3):
        rest = [i for i in range(3) if i != axis]
        r = linprog(-b[axis], A_eq=np.vstack([b[rest], np.ones(n)]), b_eq=[0, 0, share], bounds=(0, 1))
        out.append(-r.fun if r.status == 0 else 0.0)
    return np.array(out)


def rank(motors):
    return np.linalg.matrix_rank(np.vstack([effect(motors), np.ones(len(motors))]), tol=1e-6)


def after_loss(frame, lost):
    rest = [m for i, m in enumerate(frame) if i not in lost]
    left = trim(rest)
    if left < 1e-6 or rank(rest) < 4:
        return left / len(frame), rank(rest), np.zeros(3)
    return left / len(frame), 4, authority(rest, left / 2) / authority(frame, trim(frame) / 2)


for name, frame in FRAMES.items():
    n = len(frame)
    print('==', name, '| motors counted from the front, one direction' + (', upper ring first' if '8 (' in name or 'Y6' in name else ''))
    if n == 4:
        print('   one ESC only: its loss is the loss of the aircraft')
        continue
    best = []
    for size_a in ({6: (3, 4), 8: (4,)}[n]):
        for a in combinations(range(n), size_a):
            b = tuple(i for i in range(n) if i not in a)
            la, lb = after_loss(frame, a), after_loss(frame, b)
            ok = [x[1] == 4 and x[0] > 1e-6 for x in (la, lb)]
            worst = min(min(la[2]), min(lb[2]))
            best.append((sum(ok), min(la[0], lb[0]), round(worst, 3), a, b, la, lb))
    best.sort(key=lambda t: t[:3], reverse=True)
    for good, left, worst, a, b, la, lb in best[:2]:
        print('   A = %s, B = %s: %s' % ([i + 1 for i in a], [i + 1 for i in b], {2: 'controllable after the loss of either ESC', 1: 'controllable after the loss of ONE of the two', 0: 'not controllable'}[good]))
        for tag, x in (('A lost', la), ('B lost', lb)):
            print('      %s: %3.0f %% of the thrust left, rank %d, authority roll/pitch/yaw %s' % (tag, 100 * x[0], x[1], np.round(x[2], 2)))
    print('   splits that survive either loss: %d of %d' % (sum(t[0] == 2 for t in best), len(best)))
    if n == 8:
        for label, a in (('alternate motors', (0, 2, 4, 6)), ('one half of the ring / upper ring', (0, 1, 2, 3)), ('two opposite pairs of neighbours', (0, 1, 4, 5))):
            b = tuple(i for i in range(8) if i not in a)
            print('   %-36s A lost: %s | B lost: %s' % (label, *('%.0f %%, rank %d' % (100 * x[0], x[1]) for x in (after_loss(frame, a), after_loss(frame, b)))))
