"""Placement: fixed parts by coordinate, small parts by a deterministic greedy search.

Every small part has targets (own pad -> pin it serves); the search minimises the weighted distance
under courtyard, hole, edge, antenna and routing keep-out constraints. Output: placement.json
"""
import json, math, os, sys
import design as d
from geom import pads, court

F = {  # ref: (u, v, rotation, side)
    'U4': (0, 0, 180, 'T'),
    # front: ESC links, orientation LEDs
    'J1': (-7, 24.4, 180, 'T'), 'J2': (7, 24.4, 180, 'T'), 'LED1': (-16.4, 25.2, 0, 'T'), 'LED2': (16.4, 25.2, 0, 'T'),
    # right: expansion chains
    'J3': (24.4, 10, 90, 'T'), 'J4': (24.4, 1, 90, 'T'),
    # rear: receiver, AUX, USB, card (bottom)
    'J5': (-9.3, -24.4, 0, 'T'), 'J6': (-0.9, -24.4, 0, 'T'), 'J7': (9.4, -24.2, 0, 'T'), 'J8': (-4, -18.85, 180, 'B'),
    'LED3': (-16.2, -25.2, 0, 'T'), 'LED4': (16.6, -25.2, 0, 'T'),
    # left: BLE module, antenna edge on the board edge
    'U13': (-21.95, -3, 90, 'T'),
    # quiet rear-left corner
    'U8': (-22.6, -13.6, 0, 'T'), 'U7': (-15.8, -13.8, 0, 'T'),
    # power, front-left
    'U1': (-17, 12, 180, 'T'), 'L1': (-23.8, 12, 180, 'T'), 'D2': (-17.8, 7.0, 0, 'T'), 'C7': (-21.95, 8.35, 90, 'T'), 'C8': (-25.3, 6.6, 270, 'T'), 'C9': (-22.6, 4.8, 270, 'T'), 'Q1': (-19.1, 3.05, 90, 'T'),
    # 3.3 V buck, front-right
    'U2': (13.3, 13.4, 90, 'T'), 'L2': (8.0, 14.6, 180, 'T'), 'C16': (10.95, 13.4, 90, 'T'), 'C15': (14.2, 16.3, 0, 'T'), 'C17': (4.2, 15.6, 270, 'T'), 'C18': (2.1, 15.6, 270, 'T'),
    # sensors beside the MCU
    'U5': (12.8, -10.2, 0, 'T'), 'U6': (12.8, -5.0, 0, 'T'),
    'TP9': (13.9, 19.5, 0, 'T'), 'TP10': (17.0, 19.5, 0, 'T'), 'SW1': (18.6, -15.6, 0, 'T'),
    'H1': (22.5, 22.5, 0, 'T'), 'H2': (-22.5, 22.5, 0, 'T'), 'H3': (-22.5, -22.5, 0, 'T'), 'H4': (22.5, -22.5, 0, 'T'),
}
for i in range(8):
    F['TP%d' % (i + 1)] = (round(-15.95 + 2.03 * (i % 4), 2), 4.0 - 2.05 * (i // 4), 0, 'T')

# (ref, [(own pad, 'REF.pad' or (u, v), weight)], options) in priority order
S = [
    ('C3', [('1', 'U1.2', 3), ('2', 'D2.2', 1)]), ('C1', [('1', 'U1.3', 2), ('2', 'D2.2', 2)]),
    ('C5', [('1', 'U1.4', 3)]), ('C2', [('1', 'U1.3', 2), ('2', 'D2.2', 1)]), ('R2', [('2', 'U1.4', 2), ('1', 'U1.3', 1)]),
    ('C10', [('1', 'U1.1', 2)]), ('R6', [('1', 'U1.9', 3)]), ('R5', [('2', 'U1.9', 3)]), ('C12', [('1', 'U1.8', 2), ('2', 'U1.9', 2)]),
    ('C11', [('2', 'U1.9', 2)]), ('R7', [('2', 'C11.1', 2), ('1', 'U1.8', 1)]), ('C13', [('2', 'U1.9', 2)]), ('R8', [('2', 'C13.1', 2)]),
    ('R3', [('1', 'U1.10', 2)]), ('R4', [('1', 'U1.11', 2)]), ('C6', [('1', 'U1.6', 2)]),
    ('R9', [('1', 'Q1.1', 2)]), ('C14', [('1', 'Q1.2', 2)]),
    ('D1', [('1', 'J1.2', 2)]), ('FB1', [('1', 'D1.1', 2)]), ('R1', [('1', 'C2.1', 1)]), ('C4', [('1', 'R1.2', 2)]),
    ('R10', [('2', 'U2.3', 2)]), ('R11', [('1', 'U2.3', 2)]),
    # MCU decoupling at the pins
    ('C29', [('1', 'U4.48', 4), ('2', 'U4.49', 1)], 'pin'), ('C30', [('1', 'U4.73', 4), ('2', 'U4.74', 1)], 'pin'),
    ('C24', [('1', 'U4.50', 4), ('2', 'U4.49', 2)], 'pin'), ('C25', [('1', 'U4.75', 4), ('2', 'U4.74', 2)], 'pin'),
    ('C26', [('1', 'U4.100', 4), ('2', 'U4.99', 2)], 'pin'), ('C23', [('1', 'U4.27', 4), ('2', 'U4.26', 2)], 'pin'),
    ('C22', [('1', 'U4.11', 4), ('2', 'U4.10', 2)], 'pin'), ('C27', [('1', 'U4.6', 4)], 'pin'),
    ('C33', [('1', 'U4.20', 4), ('2', 'U4.19', 2)], 'pin'), ('C31', [('1', 'U4.21', 4), ('2', 'U4.19', 1)], 'pin'),
    ('Y1', [('1', 'U4.12', 3), ('3', 'U4.13', 3)]), ('C35', [('1', 'Y1.1', 2)]), ('C36', [('1', 'Y1.3', 2)]),
    ('C34', [('1', 'C33.1', 2)]), ('C32', [('1', 'C31.1', 2)]), ('R12', [('2', 'C34.1', 2), ('1', 'C32.1', 2)]), ('FB3', [('2', 'C32.1', 2)]),
    ('C37', [('1', 'U4.14', 1)]), ('R13', [('1', 'U4.94', 2)]), ('C28', [('1', 'U4.50', 1)]),
    # source termination at the MCU
    ('R20', [('1', 'U4.89', 3), ('2', 'U5.13', 0.5)]), ('R22', [('1', 'U4.1', 3), ('2', 'U6.13', 0.5)]), ('R50', [('1', 'U4.80', 3)]),
    ('C41', [('1', 'U5.5', 3), ('2', 'U5.6', 2)]), ('C42', [('1', 'U5.8', 3), ('2', 'U5.7', 2)]),
    ('C43', [('1', 'U6.5', 3), ('2', 'U6.6', 2)]), ('C44', [('1', 'U6.8', 3), ('2', 'U6.7', 2)]),
    ('R21', [('2', 'U5.9', 2)]), ('R23', [('2', 'U6.9', 2)]),
    ('U3', [('5', (18.6, -7.6), 1)]), ('C20', [('1', 'U3.5', 2)]), ('C19', [('1', 'U3.1', 2)]), ('C21', [('1', 'U3.5', 1)]), ('FB2', [('2', 'C19.1', 2)]),
    ('C45', [('1', 'U6.8', 1), ('1', 'U5.8', 1)]),
    # barometer and magnetometer
    ('C49', [('1', 'U8.9', 3), ('2', 'U8.8', 1)]), ('C48', [('1', 'U8.5', 3), ('2', 'U8.6', 1)]), ('C50', [('1', 'U8.10', 1)]),
    ('C46', [('1', 'U7.10', 2), ('2', 'U7.9', 1)], 'baro'), ('C47', [('1', 'U7.1', 1)], 'baro'), ('R24', [('2', (-18.8, -11.5), 1)]), ('R25', [('2', (-18.8, -12.5), 1)]),
    # ESC links
    *[('R%d' % (26 + i), [('1', 'U4.%d' % p, 3)]) for i, p in enumerate((30, 31, 34, 35))],
    *[('R%d' % (32 + i), [('1', 'U4.%d' % p, 3)]) for i, p in enumerate((22, 23, 24, 25))],
    ('C51', [('1', 'U4.32', 2)]), ('C52', [('1', 'U4.33', 2)]), ('R31', [('2', 'C51.1', 1), ('1', 'J1.3', 0.3)]), ('R37', [('2', 'C52.1', 1), ('1', 'J2.3', 0.3)]),
    ('C38', [('1', 'U4.29', 2)]), ('R15', [('1', 'C38.1', 1)]), ('R14', [('2', 'C38.1', 1)]), ('C39', [('1', 'U4.28', 2)]), ('R16', [('2', 'C39.1', 1)]), ('R17', [('1', 'C39.1', 1)]),
    ('R30', [('1', 'J1.4', 1)]), ('R36', [('1', 'J2.4', 1)]),
    # expansion chains: ESD at the connector, switch next to it
    ('U10', [('1', 'J3.3', 2), ('3', 'J3.4', 2)]), ('U12', [('1', 'J4.3', 2), ('3', 'J4.4', 2)]),
    ('C54', [('1', 'J3.2', 2)]), ('C56', [('1', 'J4.2', 2)]), ('U9', [('1', 'C54.1', 2)]), ('U11', [('1', 'C56.1', 2)]),
    ('C53', [('1', 'U9.5', 2)]), ('C55', [('1', 'U11.5', 2)]), ('R38', [('2', 'U10.6', 1)]), ('R39', [('2', 'U10.4', 1)]), ('R41', [('2', 'U12.6', 1)]), ('R42', [('2', 'U12.4', 1)]),
    ('R40', [('1', 'U9.4', 1)]), ('R43', [('1', 'U11.4', 1)]),
    # UARTs
    ('C57', [('1', 'J5.2', 2)]), ('C58', [('1', 'J6.2', 2)]), ('R44', [('1', 'J5.3', 1)]), ('R45', [('2', 'J5.4', 1)]), ('R46', [('1', 'J6.3', 1)]), ('R47', [('2', 'J6.4', 1)]),
    # USB
    ('U14', [('1', 'J7.B7', 2), ('3', 'J7.B6', 2)]), ('R48', [('1', 'J7.A5', 2)]), ('R49', [('1', 'J7.B5', 2)]), ('C62', [('1', 'J7.A9', 2)]), ('D3', [('2', 'J7.A9', 1.5)]),
    ('R18', [('1', 'D3.2', 1)]), ('R19', [('1', 'R18.2', 1)]), ('C40', [('1', 'U4.17', 1)]),
    ('LED5', [('1', (17.5, -20.6), 1)]), ('R57', [('2', 'LED5.2', 1)]), ('LED6', [('1', (17.5, -19.2), 1)]), ('R58', [('2', 'LED6.2', 1)]),
    # BLE module
    ('C60', [('1', 'U13.17', 2)]), ('C59', [('1', 'U13.32', 1)]), ('C61', [('1', 'U13.10', 1)]),
    # card: pull-ups on top near the MCU, supply capacitors at the socket pins
    ('C64', [('1', 'J8.4', 2), ('2', 'J8.6', 1)]), ('C63', [('1', 'J8.4', 1)]),
    *[('R%d' % (51 + i), [('2', t, 1)]) for i, t in enumerate(('J8.3', 'J8.7', 'J8.8', 'J8.1', 'J8.2'))],
    # LEDs
    *[('C%d' % (66 + i), [('1', 'LED%d.4' % (i + 1), 2)]) for i in range(4)], ('R56', [('2', 'LED1.3', 1)]), ('D4', [('2', (-14, 19.5), 1)]), ('C65', [('1', 'D4.2', 1)]),
    ('Q2', [('3', 'TP10.1', 1)]), ('D5', [('2', 'TP10.1', 1), ('1', 'TP9.1', 1)]), ('R59', [('2', 'Q2.1', 1)]), ('R60', [('1', 'Q2.1', 1)]),
]
GAP, EDGE = 0.10, 27.0
RING = 10.4                           # fan-out ring round the MCU: decoupling only
ZONES = [                             # (u0, v0, u1, v1, allowed refs prefix) routing and sensor keep-outs, top side
    (-28, -7.95, -25, -0.35, 'antenna'),
    (10.9, -11.9, 14.7, -8.5, 'imu'), (10.9, -6.7, 14.7, -3.3, 'imu'),
    (-18.6, -16.6, -13.0, -11.0, 'baro'),   # foam cap
]


def overlap(a, b, g=GAP): return a[0] < b[2] + g and b[0] < a[2] + g and a[1] < b[3] + g and b[1] < a[3] + g


def main():
    pos = dict(F); boxes = {'T': {}, 'B': {}}
    def add(r):
        side = pos[r][3]; boxes[side][r] = court(r, pos[r])
        if r[0] == 'H': boxes['B'][r] = boxes['T'][r]
        if r == 'J7': boxes['B'][r] = (4.6, -26.3, 14.3, -20.0)      # shell legs
    for r in F: add(r)
    bad = [(a, b) for s in 'TB' for a in boxes[s] for b in boxes[s] if a < b and overlap(boxes[s][a], boxes[s][b], 0)]
    if bad: print('FIXED OVERLAP', bad)
    for item in S:
        ref, targets = item[0], item[1]; opt = item[2] if len(item) > 2 else ''
        T = []
        for own, t, w in targets:
            if isinstance(t, str):
                r, k = t.split('.'); c = [(p[1], p[2]) for p in pads(r, pos[r]) if p[0] == k]
            else: c = [t]
            T.append((own, c, w))
        cu = sum(c[0][0] * w for _, c, w in T) / sum(w for *_, w in T); cv = sum(c[0][1] * w for _, c, w in T) / sum(w for *_, w in T)
        best = None
        for rad in (4, 8, 14):
            n = int(rad / 0.2)
            for rot in (0, 90, 180, 270):
                off = [(own, [(p[1], p[2]) for p in pads(ref, (0, 0, rot, 'T')) if p[0] == own][0], c, w) for own, c, w in T]; b0 = court(ref, (0, 0, rot, 'T'))
                for i in range(-n, n + 1):
                    for j in range(-n, n + 1):
                        u, v = round((cu + i * 0.2) * 20) / 20, round((cv + j * 0.2) * 20) / 20
                        cost = sum(w * min(math.hypot(u + o[0] - x, v + o[1] - y) for x, y in c) for _, o, c, w in off)
                        if best and cost >= best[0]: continue
                        b = (b0[0] + u, b0[1] + v, b0[2] + u, b0[3] + v)
                        if min(b[0], b[1]) < -EDGE or max(b[2], b[3]) > EDGE: continue
                        if opt != 'pin' and overlap(b, (-RING, -RING, RING, RING), 0): continue
                        if any(overlap(b, z[:4], 0) for z in ZONES if z[4] != opt and not (z[4] == 'imu' and ref in ('C41', 'C42', 'C43', 'C44'))): continue
                        if any(overlap(b, q) for q in boxes['T'].values()): continue
                        best = (cost, u, v, rot)
            if best: break
        if not best: print('NO ROOM', ref); continue
        pos[ref] = (*best[1:], 'T'); add(ref)
    miss = set(d.PARTS) - set(pos)
    if miss: print('NOT PLACED', sorted(miss))
    json.dump(pos, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'), 'w'), indent=0)
    return pos, boxes


if __name__ == '__main__':
    pos, boxes = main()
    dist = lambda a, b: math.hypot(pos[a][0] - pos[b][0], pos[a][1] - pos[b][1])
    for a in ('U8', 'U7', 'U5', 'U6'): print(a, {b: round(dist(a, b), 1) for b in ('L1', 'L2', 'J1', 'U4', 'U13', 'J7', 'J8', 'LED3', 'LED4', 'J5')})
    for item in S:
        if len(item) > 2 or item[0] in ('C1', 'C3', 'Y1', 'C41', 'C42', 'C43', 'C44', 'C46', 'C48', 'C49', 'R20', 'R22', 'R50', 'R26', 'R32', 'U14'):
            r, (own, t, w) = item[0], item[1][0]; tr, tk = t.split('.')
            print(r, own, t, round(min(math.dist(p[1:3], q[1:3]) for p in pads(r, pos[r]) if p[0] == own for q in pads(tr, pos[tr]) if q[0] == tk), 2), end='; ')
    if len(sys.argv) > 1:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle, Circle
        fig, ax = plt.subplots(1, 2, figsize=(24, 13))
        for k, s in enumerate('TB'):
            A = ax[k]; A.add_patch(Rectangle((-27.5, -27.5), 55, 55, fill=False, lw=2)); A.set_xlim(-29, 29) if s == 'T' else A.set_xlim(29, -29); A.set_ylim(-29, 29); A.set_aspect('equal')
            for z in ZONES: A.add_patch(Rectangle(z[:2], z[2] - z[0], z[3] - z[1], fc='#ffe9b0', ec='none', alpha=.6))
            for r, b in boxes[s].items():
                A.add_patch(Rectangle(b[:2], b[2] - b[0], b[3] - b[1], fc='#cfe0f5', ec='k', lw=.5, alpha=.7)); A.text((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, r, ha='center', va='center', fontsize=7)
                if pos[r][3] == s:
                    for p in pads(r, pos[r]): A.add_patch(Rectangle((p[1] - p[3] / 2, p[2] - p[4] / 2), p[3], p[4], fc='#c33', alpha=.5))
        plt.tight_layout(); plt.savefig(sys.argv[1], dpi=75)
