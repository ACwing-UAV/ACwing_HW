"""Placement in the board frame (mm, u right, v front, origin = board centre): fixed positions of the power parts, search for the small ones.

Channels 2 (front right) and 4 (front left) are placed; 3 (rear left) and 1 (rear right) are the same turned by 180 degrees. usage: place.py [passes]
"""
import json, math, random, sys
import numpy as np
import design as d
from geom import court, pads
P = d.PARTS; COL = (4.0, 9.7, 15.4); pos = {}
TURN = {2: 3, 4: 1}                                                                 # source channel: turned copy


def put(r, u, v, rot=0, side='T'): pos[r] = [round(u, 3), round(v, 3), rot % 360, side]
# ---- shared power path on the right, supply on the left
put('J2', 24.0, 3.8); put('J3', 24.0, -3.8); put('J5', 24.0, -10.9); put('J4', 24.0, -14.6)
put('R1', 21.6, 11.1, 90); put('R2', 25.2, 11.1, 90)
put('D1', -21.75, -16.3, 180); put('U1', 23.4, 3.6, 180, 'B'); put('Q1', 24.7, -11.0, 0, 'B'); put('Q2', 24.7, -5.3, 0, 'B'); put('Q4', 24.7, -1.4, 0, 'B'); put('R3', 22.6, 8.0, 270, 'B'); put('R4', 24.2, 8.0, 270, 'B')
put('J1', -23.0, 12.35, 270); put('Q3', -21.5, 2.85, 270)
put('U2', -21.45, -10.7, 0); put('C5', -24.2, -10.7, 90); put('L1', -21.6, -6.3, 180)
for i, (x, y) in enumerate(((-1, 1), (1, 1), (-1, -1), (1, -1))): put('H%d' % (i + 1), x * 22.5, y * 22.5)
for i, (x, y, s) in enumerate(((0, 14.5, 'T'), (0, -14.5, 'T'), (19.2, -18.0, 'T'), (-25.0, 17.0, 'B'), (25.0, 17.0, 'B'), (25.0, -17.0, 'B'))): put('FID%d' % (i + 1), x, y, 0, s)
for i in range(1, 5): put('TP%d1' % i, -23.4, 7.62 - 2.54 * i, 0, 'B'); put('TP%d2' % i, -20.86, 7.62 - 2.54 * i, 0, 'B')
put('TP1', -23.4, -5.08, 0, 'B'); put('TP2', -20.86, -5.08, 0, 'B')
# ---- power stages and controllers
for k, s in ((2, 1), (4, -1)):
    for i in range(3):
        u = COL[i] if s > 0 else -COL[2 - i]
        put('J%d%d' % (k, 1 + i), u, 25.65); put('Q%d%d' % (k, 2 + 2 * i), u, 18.59, 180); put('Q%d%d' % (k, 1 + 2 * i), u, 10.95, 180)
        put('C%d%d' % (k, 21 + i), u, 8.03, 0, 'B')
        for j in range(3): put('C%d%d' % (k, 11 + 3 * i + j), u, 9.4 + 1.75 * j, 0, 'B')
        put('R%d%d' % (k, 22 + 2 * i), u - 2.85, 9.1, 90, 'B'); put('R%d%d' % (k, 21 + 2 * i), u - 2.85, 11.9, 90, 'B')      # gate resistors between the capacitor stacks
    a = 0 if s > 0 else -18.5; put('U%d2' % k, a + 6.3, 3.0, 90); put('U%d1' % k, a + 12.2, 3.0, 180)
# ---- search
SMALL = {k: ['C%d%d' % (k, i) for i in range(1, 10)] + ['R%d%d' % (k, i) for i in [1, 2] + list(range(11, 20)) if 'R%d%d' % (k, i) in P] + ['D%d1' % k] for k in (2, 4)}
SHARED = ['C%d' % i for i in range(1, 9) if i != 5] + ['R%d' % i for i in range(5, 10)] + ['R91', 'R92', 'R93', 'R94', 'R95', 'D2', 'D3']
TOPS = {'C3', 'C4', 'C5', 'C6', 'C7', 'R93', 'D3', 'D2', 'R6'}
E = 26.7
KEEP = {'B': [(-6.1, -6.6, 6.1, -3.3), (-6.1, 3.3, 6.1, 6.6), (-4.9, -6.6, 4.9, 6.6), (-26.0, -7.2, -18.0, 7.4)] + [(-18.2, s * 14.05 if s > 0 else -99, 18.2, 99 if s > 0 else -14.05) for s in (1, -1)] + [(-18.2, 6.35, 18.2, 14.1), (-18.2, -14.1, 18.2, -6.35), (19.3, -9.3, 27.5, -7.3), (19.2, -18.4, 27.5, -16.4), (18.8, 14.7, 27.5, 18.5), (18.8, -7.4, 20.1, 0.2), (18.8, -9.3, 99, -7.2), (18.8, -99, 99, -16.3), (19.6, 6.0, 99, 99), (-99, -99, -19.3, 99)],
        'T': [(-3.6, -6.0, 3.6, 6.0), (-18.2, 6.4, 18.2, 99), (-18.2, -99, 18.2, -6.4), (3.5, 5.3, 15.2, 7), (-15.2, 5.3, -3.5, 7), (-15.75, .8, -14.5, 5.5), (18.1, -99, 99, 99), (-99, 5.9, -18.1, 99), (-27.5, -14.4, -24.7, 6.4), (-99, -99, -18.1, -13.5)]}
SUPPLY = {'3V3', 'VBAT'}
ANCHOR = {'C3': ('1', 'U2', '8', 3), 'C4': ('1', 'U2', '8', 3), 'C6': ('1', 'U2', '2', 2), 'C7': ('1', 'L1', '2', 2), 'C1': ('1', 'U1', '6', 2)}
for k in (2, 4):
    ANCHOR.update({'C%d1' % k: ('1', 'U%d1' % k, '3', 2.5), 'C%d2' % k: ('1', 'U%d1' % k, '3', 1), 'C%d4' % k: ('1', 'U%d2' % k, '4', 2.5), 'C%d5' % k: ('1', 'U%d2' % k, '5', 2), 'C%d6' % k: ('1', 'U%d2' % k, '5', 2.5)})
    ANCHOR.update({'C%d%d' % (k, 7 + i): ('1', 'U%d2' % k, x, 2) for i, x in enumerate(('21', '17', '13'))})
random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 3)
PRICE = [1.0]; LOOSE = set()


def full():
    """All parts, with the turned copies."""
    q = dict(pos)
    for a, b in TURN.items():
        for r, (u, v, rot, s) in list(pos.items()):
            if len(r) > 2 and r[1] == str(a) and r[0] in 'QURCJD' and r[:2] != 'TP' and r[2:].isdigit() and r not in ('R91', 'R92', 'R93', 'R94', 'R95'): q[r[0] + str(b) + r[2:]] = [-u, -v, (rot + 180) % 360, s]
    return q


side = {}
boxes, pin = {}, {}
def index(r, p): boxes[r] = (court(r, p), 'TB' if r[0] == 'H' else p[3]); pin[r] = [(P[r]['pins'].get(k), u, v) for k, u, v, *_ in pads(r, p) if k]
for r, p in full().items(): index(r, p)
STEP = .2; n = int(27 / STEP); X, Y = np.meshgrid(np.arange(-n, n + 1) * STEP, np.arange(-n, n + 1) * STEP, indexing='ij')
GAP = {'T': .12, 'B': .14}


def best_on(r, s, ex, others, copy):
    best = None; obst = KEEP[s] + [b for x, (b, k) in boxes.items() if s in k and x not in LOOSE]; soft = [b for x, (b, k) in boxes.items() if s in k and x in LOOSE]
    if copy: obst = obst + [(-b[2], -b[3], -b[0], -b[1]) for b in obst]; soft = soft + [(-b[2], -b[3], -b[0], -b[1]) for b in soft]
    for rot in (0, 90, 180, 270):
        c = court(r, [0, 0, rot, s]); G = GAP[s]; bad = (np.abs(X) + max(-c[0], c[2]) > E) | (np.abs(Y) + max(-c[1], c[3]) > E)
        if copy: bad |= Y + c[1] < .08                                                       # the turned copy owns the other half
        for o in obst: bad |= (X + c[0] - G < o[2]) & (X + c[2] + G > o[0]) & (Y + c[1] - G < o[3]) & (Y + c[3] + G > o[1])
        J = np.zeros(X.shape); J[bad] = 1e9; seen = {}
        for o in soft:                                                                       # small parts may overlap at first, the price rises with every pass
            dx = np.minimum(X + c[2] + G, o[2]) - np.maximum(X + c[0] - G, o[0]); dy = np.minimum(Y + c[3] + G, o[3]) - np.maximum(Y + c[1] - G, o[1]); m = (dx > 0) & (dy > 0); J[m] += PRICE[0] * (.3 + np.minimum(dx, dy)[m])
        for k, u, v, *_ in pads(r, [0, 0, rot, s]):
            m = P[r]['pins'].get(k); o = others.get(m, [])
            if r in ANCHOR and ANCHOR[r][0] == k: a, b = [(q[1], q[2]) for q in pads(ANCHOR[r][1], pos[ANCHOR[r][1]]) if q[0] == ANCHOR[r][2]][0]; J += ANCHOR[r][3] * np.hypot(X + u - a, Y + v - b)
            if m is None or m == 'GND' or not o or m in seen: continue
            seen[m] = 1; near = np.min([np.hypot(X + u - a, Y + v - b) for a, b in o], 0)
            if m in SUPPLY: J += .25 * near
            elif len(o) > 12: J += .5 * near
            else: a, b = zip(*o); J += .7 * near + .5 * (np.maximum(X + u, max(a)) - np.minimum(X + u, min(a)) + np.maximum(Y + v, max(b)) - np.minimum(Y + v, min(b)))
        i = np.unravel_index(J.argmin(), J.shape)
        if J[i] < 1e8 and (best is None or J[i] < best[0]): best = (float(J[i]), [round(float(X[i]), 3), round(float(Y[i]), 3), rot, s])
    return best


def place(r):
    k = int(r[1]) if r in SMALL[2] or r in SMALL[4] else 0; twin = r[0] + str(TURN[k]) + r[2:] if k else None
    for x in (r, twin): boxes.pop(x, None); pin.pop(x, None)
    others = {}
    for x, l in pin.items():
        for m, a, b in l: others.setdefault(m, []).append((a, b))
    sides = 'T' if r in TOPS else 'B' if r in ('U1',) or not k else 'TB'
    c = [b for b in (best_on(r, s, None, others, bool(k)) for s in sides) if b]; assert c, 'no room for ' + r
    b = min(c, key=lambda t: t[0]); pos[r] = b[1]; index(r, b[1])
    if k: index(twin, [-b[1][0], -b[1][1], (b[1][2] + 180) % 360, b[1][3]])
    return b[0]


if __name__ == '__main__':
    order = ['D3', 'C3', 'C7', 'C25', 'C45'] + [r for k in (2, 4) for r in SMALL[k] if r not in ('C25', 'C45')] + [r for r in SHARED if r not in ('D3', 'C3', 'C7')]
    LOOSE |= set(order) | {r[0] + str(TURN[int(r[1])]) + r[2:] for k in (2, 4) for r in SMALL[k]}; low = None; N = int(sys.argv[1]) if len(sys.argv) > 1 else 16
    for it in range(N):
        if it: random.shuffle(order)
        PRICE[0] = 1.0 * 1.6 ** it; cost = sum(place(r) for r in order); q = full(); box = {r: court(r, p) for r, p in q.items()}; L = [r for r in q if r in LOOSE]
        hit = sum(q[a][3] == q[b][3] and box[a][0] < box[b][2] - .02 and box[b][0] < box[a][2] - .02 and box[a][1] < box[b][3] - .02 and box[b][1] < box[a][3] - .02 for i, a in enumerate(L) for b in L[i + 1:])
        print('pass', it, 'cost %.1f' % cost, 'overlaps', hit, flush=True)
        if low is None or (hit, cost if it > 2 else 1e9) < low[0]: low = ((hit, cost if it > 2 else 1e9), json.dumps(q))
    q = json.loads(low[1]); assert set(q) == set(P), set(q) ^ set(P); json.dump(q, open('placement.json', 'w'), indent=0)
