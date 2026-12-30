"""Finds places for small parts: coordinate descent on wire length, result written to placement.json. usage: place_opt.py [passes]"""
import json, math, random, sys
import numpy as np
import design as d
from geom import pads, court
pos = {k: list(v) for k, v in json.load(open('placement.json')).items()}
BOTTOM = ('R26 R27 R28 R29 R32 R33 R34 R35 R14 R15 R16 R17 C38 C39 C51 C52 R31 R37 R30 R36 R38 R39 R40 R41 R42 R43 R51 R52 R53 R54 R55 C63 C64 '
          'R57 R58 R59 R60 C32 C34 R12 FB3 C37 C40 R18 R19 R13 R9 C61 R56 R21 R23 FB4 C65 R61 C70 C71 D6 D7 D8 '
          'R62 R63 R64 R65 R66 R67 R68 R69').split()
TOP = 'C28 C55 C56'.split()
SEED = {'Q2': (24, -13), 'D5': (22, -13), 'R59': (24, -13), 'R60': (24, -13), 'FB4': (-4, 16), 'R61': (-1, 12), 'C70': (-1, 14), 'C71': (-4, 12), 'D6': (-1, 15), 'D7': (4, 12), 'D8': (6, 12),
        **{'R%d' % (62 + i): ((-7.5 - i, 17) if i < 4 else (10.5 - i, 17)) for i in range(8)}}
# parts that serve one pin: (part pin, target pin), weight
ANCHOR = {'Q2': ('3', 'TP12', '1'), 'D5': ('2', 'TP12', '1'), 'C72': ('1', 'U15', '5'), 'C73': ('1', 'U16', '5'), 'C57': ('1', 'U15', '1'), 'C58': ('1', 'U16', '1'), 'C53': ('1', 'U9', '6'), 'C54': ('1', 'U9', '4'), 'C55': ('1', 'U11', '6'), 'C56': ('1', 'U11', '4'),
          'C63': ('1', 'J8', '4'), 'C64': ('1', 'J8', '4'), 'C65': ('1', 'FB4', '2'), 'D7': ('3', 'C51', '1'), 'D8': ('3', 'C52', '1'), 'C70': ('1', 'Q3', '3'), 'C71': ('1', 'Q3', '2')}
# areas kept free. Bottom: logo, pin names, sensors, antenna, copper under the 5 V converter, USB, IMUs. Top: pin names, logo, sensor corner
KEEP = {'B': [(-26.5, 1.0, -11.9, 8.3), (16.6, -14.3, 22.5, -9.6), (-8.4, -9.6, 8.4, 7.2), (-12.4, 18.6, 12.4, 27.5), (19.0, -1.8, 27.5, 12.8), (-27.5, -18.4, -11.6, -8.4), (-27.5, -9.0, -24.4, .6), (-20.4, 8.6, -13.6, 15.4), (3.5, -27.5, 15.3, -19.0), (10.6, -13.2, 15.0, -3.0), (15.4, -6.2, 16.6, -5.0)],
        'T': [(23.8, -12.2, 27.5, -4.4), (-12.2, 19.8, 12.2, 27.5), (19.8, 7.9, 27.5, 12.8), (19.8, -1.8, 27.5, 3.1), (-27.5, -18.4, -11.6, -8.4), (-18.6, -21.2, -13.0, -15.6), (-11.9, -14.4, 9.5, -13.0), (-11.9, -13.7, -10.5, -3.2), (-11.0, -4.7, -8.6, -3.0), (-13.2, -27.5, -7.0, -18.9), (-3.8, -27.5, 2.5, -18.9), (10.4, -14.0, 16.0, -2.6)]}
SUPPLY = {'3V3_D', '+5V', 'VBAT', 'VBAT_F', 'QWA_3V3', 'QWB_3V3', 'VBUS', 'VLED', 'RC_5V', 'AUX_5V'}
random.seed(5); P = d.PARTS; MOVE = {**{r: 'B' for r in BOTTOM}, **{r: 'T' for r in TOP}}
assert set(MOVE) <= set(P), set(MOVE) - set(P)
for r, s in MOVE.items():
    u, v = SEED.get(r, pos.get(r, (0, 0))[:2]); pos[r] = [u, v, pos.get(r, (0, 0, 0))[2] if r not in SEED else 0, s]
boxes = {}
for r, p in pos.items():
    if r not in MOVE: boxes[r] = (court(r, p), 'TB' if r[0] == 'H' or r == 'J7' else p[3])
pin = {r: [(P[r]['pins'].get(k), u, v) for k, u, v, *_ in pads(r, p)] for r, p in pos.items()}
STEP = .25; n = int(26 / STEP); X, Y = np.meshgrid(np.arange(-n, n + 1) * STEP, np.arange(-n, n + 1) * STEP, indexing='ij')
def place(r):
    s = MOVE[r]; G = .22 if s == 'B' else .12; boxes.pop(r, None); best = None; obst = KEEP[s] + [b for b, k in boxes.values() if s in k]; others = {}
    for x, l in pin.items():
        if x != r:
            for m, a, b in l: others.setdefault(m, []).append((a, b))
    for rot in (0, 90, 180, 270):
        c = court(r, [0, 0, rot, s]); bad = np.zeros(X.shape, bool)
        for o in obst: bad |= (X + c[0] - G < o[2]) & (X + c[2] + G > o[0]) & (Y + c[1] - G < o[3]) & (Y + c[3] + G > o[1])
        bad |= (np.abs(X) + max(-c[0], c[2]) > 26.7) | (np.abs(Y) + max(-c[1], c[3]) > 26.7); J = np.zeros(X.shape); J[bad] = 1e9; seen = {}
        for k, u, v, *_ in pads(r, [0, 0, rot, s]):
            m = P[r]['pins'].get(k); o = others.get(m, [])
            if r in ANCHOR and ANCHOR[r][0] == k: a, b = [(q[1], q[2]) for q in pads(ANCHOR[r][1], pos[ANCHOR[r][1]]) if q[0] == ANCHOR[r][2]][0]; J += 2 * np.hypot(X + u - a, Y + v - b)
            if m is None or m == 'GND' or not o or m in seen: continue
            seen[m] = 1; near = np.min([np.hypot(X + u - a, Y + v - b) for a, b in o], 0)
            if m in SUPPLY: J += .4 * near
            else:
                a, b = zip(*o); J += .7 * near + .5 * (np.maximum(X + u, max(a)) - np.minimum(X + u, min(a)) + np.maximum(Y + v, max(b)) - np.minimum(Y + v, min(b)))
        i = np.unravel_index(J.argmin(), J.shape)
        if best is None or J[i] < best[0]: best = (J[i], [round(float(X[i]), 3), round(float(Y[i]), 3), rot, s])
    assert best[0] < 1e8, 'no room for ' + r
    pos[r] = best[1]; boxes[r] = (court(r, pos[r]), s); pin[r] = [(P[r]['pins'].get(k), u, v) for k, u, v, *_ in pads(r, pos[r])]; return best[0]
order = list(MOVE)
for it in range(int(sys.argv[1]) if len(sys.argv) > 1 else 6):
    if it: random.shuffle(order)
    if it == 0: print('start')
    print('pass', it, 'cost %.1f' % sum(place(r) for r in order), flush=True)
json.dump(pos, open('placement.json', 'w'), indent=0)
