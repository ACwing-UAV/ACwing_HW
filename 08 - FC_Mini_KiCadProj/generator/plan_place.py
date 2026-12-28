"""Placement of the 46 x 46 mm FC. Tested blocks of the 55 x 55 mm FC move as one piece; coordinate descent on wire length with a growing overlap penalty.
usage: plan_place.py [passes] [seed]   output: placement.json"""
import json, math, random, sys
import numpy as np
import design as d
from geom import pads, court
from place import S
OLD = {k: tuple(v) for k, v in json.load(open('../../05 - FC_B_KiCadProj/generator/placement.json')).items()}; P = d.PARTS
PASSES = int(sys.argv[1]) if len(sys.argv) > 1 else 60; random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
E = 23.0; HOLE = 15.25; LIM = E - .35
# ---- fixed parts
MOD = 3.4                                                                # Bluetooth module, centre line
FIX = {'J1': (-5.9, 19.9, 180, 'T'), 'J2': (5.9, 19.9, 180, 'T'), 'J5': (-5.35, -19.95, 0, 'T'), 'J6': (-5.35, -19.95, 180, 'B'), 'J7': (4.75, -19.7, 0, 'T'),
       'J3': (19.9, 6.6, 90, 'T'), 'J4': (19.9, -1.4, 90, 'T'), 'J8': (14.35, 0.0, 270, 'B'), 'U13': (-17.45, MOD, 90, 'T'),
       'LED1': (-13.4, 20.75, 0, 'T'), 'LED2': (13.4, 20.75, 0, 'T'), 'LED3': (-13.4, -20.75, 0, 'T'), 'LED4': (13.4, -20.75, 0, 'T'),      # mirrored on both axes
       'LED5': (-21.2, 13.6, 90, 'T'), 'LED6': (21.2, 13.6, 90, 'T'),                                                                     # status pair, mirrored
       'SW1': (18.9, -9.3, 90, 'T'), 'TP11': (21.15, -14.8, 0, 'T'), 'TP12': (21.15, -20.8, 0, 'T'),
       **{'TP%d' % i: (round(-21.3 + 2.54 * k, 2), v, 0, 'B') for v, l in ((-4.5, (13, 14, 1, 2)), (-7.6, (5, 8, 7, 6))) for k, i in enumerate(l)},      # fixture pads in rows
       'TP3': (12.3, -10.2, 0, 'B'), 'TP4': (14.84, -10.2, 0, 'B'), 'TP10': (17.38, -10.2, 0, 'B'), 'TP9': (19.92, -10.2, 0, 'B')}
for i, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))): FIX['H%d' % (i + 1)] = (a * HOLE, b * HOLE, 0, 'T')
def block(refs, at, anchor, side='T', k=0, free=False):
    """Old relative places round the anchor part, turned by k x 90 degrees, mirrored for the bottom."""
    a0 = OLD[anchor]; out = []
    for r in refs.split():
        u, v, rot, s = OLD[r]; x, y = u - a0[0], v - a0[1]; m = side == 'B'
        if m: x = -x; rot = 180 - rot if s == 'T' else rot
        for _ in range(k): x, y = -y, x
        out.append((r, x, y, (rot + 90 * k) % 360, {'T': 'B', 'B': 'T'}[s] if m else s))
    return dict(parts=out, at=list(at), side=side, k=k, free=free, name=anchor, anchor=anchor)
MCU = 'U4 C22 C23 C24 C25 C26 C27 C29 C30 C31 C33 Y1 C35 C36'
USB = 'U14 R48 R49 C62 D3'
BUCK = 'U1 L1 D2 C7 C8 C9 C3 C1 C5 C2 R2 C10 R6 R5 C12 C11 R7 C13 R8 R3 R4 C6'
UN = [block(MCU, (0, 0), 'U4'), block(USB, (4.75, -12.25), 'U14'), block(BUCK, (1.5, 13.0), 'U1', 'B', 0, 'macro'),
      block('U5 C41 C42', (-5, 0), 'U5', free='both'), block('U6 C43 C44', (-5, -8), 'U6', free='both'),
      block('U8 C48 C49 C50', (-20.0, -20.4), 'U8'), block('U7 C46 C47', (-19.6, -10.3), 'U7', free='near'),
      block('U2 L2 C16 C15', (3.9, 18.6), 'U2', 'B')]
for r, p in FIX.items(): UN.append(dict(parts=[(r, 0, 0, p[2], p[3])], at=[p[0], p[1]], side=p[3], k=0, free=False, name=r, anchor=r))
used = {q[0] for u in UN for q in u['parts']}
BOT = {'FID4', 'FID5', 'FID6'}; TOPS = {'LED5', 'LED6', 'FID1', 'FID2', 'FID3', 'D5', 'Q2', 'C66', 'C67', 'C68', 'C69', 'U10', 'U12'}
SKIP = {'C76', 'C77', 'C78'}                                            # bridges of the plane slot, placed with the slot
SEED = {'FID1': (20.9, 16.4), 'FID2': (-20.9, 16.4), 'FID3': (-19, -12), 'FID4': (20.8, 13), 'FID5': (-20.8, 12), 'FID6': (-20.8, -11)}
for r in P:
    if r in used or r in SKIP: continue
    o = OLD[r]; s = SEED.get(r, (o[0] * .8, o[1] * .8)); side = 'B' if r in BOT else 'T' if r in TOPS else o[3]
    UN.append(dict(parts=[(r, 0, 0, 0, side)], at=list(s), side=side, k=0, free='B' if r in BOT else 'T' if r in TOPS else 'both', name=r, anchor=r))
ART = [('T', (-8.2, 13.5, -3.6, 15.1)), ('T', (3.6, 13.5, 8.2, 15.1)), ('T', (-2.0, 13.2, 2.0, 15.1)), ('T', (17.0, 10.6, 22.6, 12.1)), ('T', (17.0, -6.9, 22.6, -5.4)),       # connector names, arrow
       ('T', (-7.6, -14.9, -3.1, -13.5)), ('B', (-7.6, -14.9, -3.1, -13.5)), ('B', (-1.9, 20.0, 1.9, 22.7)), ('B', (-22.7, -9.5, -8.8, -3.0)), ('B', (6.2, -11.0, 21.2, -8.3)),   # J5, J6, gold arrow, fixture pads
       ('B', (-5.3, -16.0, 5.3, -4.9)), ('T', (-17.4, -7.4, -10.6, -1.0)), ('T', (18.9, 18.9, 23, 23)), ('T', (-23, 18.9, -18.9, 23)), ('T', (20.0, -19.2, 22.6, -16.4))]     # logos, gold corners, buzzer name
for u in UN:
    if u['name'] == 'Q3': u.update(parts=[('Q3', 0, 0, 0, 'B')], at=[-7.2, 17.4], side='B', free='near')      # reverse protection right below the battery pin
for name, at, side, rot in (('FB1', (-13.9, 11.4), 'B', 90), ('D1', (-3.2, 12.4), 'T', 0), ('C14', (-6.8, -2.6), 'B', 90)):
    for u in UN:
        if u['name'] == name: u.update(parts=[(name, 0, 0, rot, side)], at=list(at), side=side, free='turn')
# ---- keep-outs (weight as an immovable part): side, box
cross = lambda u, v: [(u - a, v - b, u + a, v + b) for a, b in ((3.75, 1.7), (1.7, 3.75), (2.85, 2.85))]
KO = [('B', (-17.6, 5.0, -11.3, 8.6))] + ART + [(s, b) for i in (-1, 1) for j in (-1, 1) for b in cross(i * HOLE, j * HOLE) for s in 'TB']
KO += [('T', (-11.6, 15.1, 11.6, 23)), ('T', (14.9, -5.3, 23, 10.5)), ('T', (-10.0, -23, -0.6, -14.9)), ('B', (-10.0, -23, -0.6, -14.9))]     # connector and its pin names
KO += [('T', (-23, MOD - 6.3, -19.6, MOD + 6.3)), ('B', (-23, MOD - 6.3, -19.0, MOD + 6.3))]                                                  # antenna
KO += [('B', (-23, -23, -16.2, -17.6)), ('B', (-0.3, -21.9, 9.8, -15.3))]                                                                    # below the compass; USB shell legs
KO += [(s, (-17.0, -23, -15.2, -18.8)) for s in 'TB']                                                                                      # slot in the planes beside the compass, with its bridges
G = .13; STEP = .25; n = int(E / STEP); AX = np.arange(-n, n + 1) * STEP
SUP = {'GND', '3V3_D', '+5V', None}
NW = {'BUCK_LX': 3, 'HSE_IN': 3, 'HSE_OUT': 3, 'VBUS': 1.6, 'VBAT': 3, 'VBAT_IN': 5, 'VBAT_F': 5, 'VBAT_SW': 5, '5V_BUCK': 1.5, 'VCAP': .5, 'B33_SW': 3, '3V3_S': .4, 'QWA_3V3': .8, 'QWB_3V3': .8, 'VLED': .5, 'SD_CK': 1.5}
NOISY = {'U1': (30, 16), 'U2': (30, 16), 'Q1': (24, 14), 'FB4': (22, 10), 'FB1': (20, 10), 'D6': (16, 8), 'C70': (16, 8), 'C71': (16, 8), 'R61': (16, 8), 'Q3': (26, 17), 'U3': (24, 14), 'D1': (24, 14), 'F1': (24, 14), 'U15': (14, 10), 'U16': (14, 10), 'Q2': (20, 12), 'SW1': (20, 12)}   # least distance in mm
ANCH = {}                                                                # own pin, target pin, weight: from the 55 mm design
for it in S:
    for own, t, w in it[1][:2]:
        if isinstance(t, str): ANCH.setdefault(it[0], []).append((own, *t.split('.'), w))
ANCH.update({'C72': [('1', 'U15', '5', 2)], 'C73': [('1', 'U16', '5', 2)], 'C57': [('1', 'U15', '1', 2)], 'C58': [('1', 'U16', '1', 2)], 'C53': [('1', 'U9', '6', 2)], 'C54': [('1', 'U9', '4', 2)], 'C55': [('1', 'U11', '6', 2)],
             'C56': [('1', 'U11', '4', 2)], 'C63': [('1', 'J8', '4', 1)], 'C64': [('1', 'J8', '4', 2)], 'C65': [('1', 'FB4', '2', 1)], 'C28': [('1', 'U4', '50', 1)], 'C74': [('1', 'J1', '6', 1)], 'C75': [('1', 'J2', '6', 1)], 'C40': [('1', 'U4', '17', 1)],
             'U15': [('1', 'J5', '2', 2)], 'U16': [('1', 'J6', '2', 2)], 'Q1': [('3', 'C9', '1', 2)], 'C14': [('1', 'Q1', '2', 1)], 'D3': [('2', 'J7', 'A9', 1)], 'R51': [('2', 'J8', '3', .5)]})
ANCH.update({'C17': [('1', 'L2', '2', 4)], 'C18': [('1', 'L2', '2', 3)]}); NOISY.update({'C15': (24, 14)})
HEAT = {k: np.zeros((len(AX), len(AX))) for k in 'TB'}
def load(start, hot):
    """Goes on from a finished placement; crowded places of the last routing run cost extra."""
    p = json.load(open(start))
    for u in UN:
        a = p[u['anchor']]; u['at'] = a[:2]; u['side'] = a[3]; u['k'] = 0
        if u['free']: u['home'] = tuple(u.get('home', a[:2])) if u['free'] in ('near', 'turn') else None
        u['parts'] = [(q[0], round(p[q[0]][0] - a[0], 3), round(p[q[0]][1] - a[1], 3), p[q[0]][2], p[q[0]][3]) for q in u['parts']]; state(u)
    for l in open(hot):
        t = l.split()
        if t[0] == 'FAIL': continue
        x, y = float(t[2]), float(t[3]); HEAT['TB'[int(t[1])]] += np.exp(-((AX[:, None] - x) ** 2 + (AX[None, :] - y) ** 2) / 2)
def shape(u, k, side):
    """Rectangles and pins of a unit at the origin, turned by k (relative to its state) and put on a side."""
    R, Q = [], []
    for r, x, y, rot, s in u['parts']:
        if side != u['side']: x = -x; rot = 180 - rot; s = 'B' if s == 'T' else 'T'
        for _ in range((k - u['k']) % 4): x, y = -y, x; rot += 90
        p = (x, y, rot % 360, s); c = court(r, p)
        R.append((s, c, r))
        if r == 'J7': R.append(('B', (-4.8, -2.2, 4.9, 4.3), r))
        for num, a, b, *_ in pads(r, p): Q.append((r, num, P[r]['pins'].get(num), a, b))
    return R, Q
def state(u):
    R, Q = shape(u, u['k'], u['side']); x, y = u['at']; u['R'] = [(s, (c[0] + x, c[1] + y, c[2] + x, c[3] + y), r) for s, c, r in R]; u['Q'] = [(r, m, t, a + x, b + y) for r, m, t, a, b in Q]
for u in UN: state(u)
EXEMPT = {'J1': 1, 'J2': 1, 'J3': 1, 'J4': 1, 'J5': 1, 'J6': 1, 'U13': 1, 'H1': 1, 'H2': 1, 'H3': 1, 'H4': 1, 'J7': 1, 'U8': 1, 'U7': 1, **{'TP%d' % i: 1 for i in range(1, 15)}}
def ov(lo, hi, a, b): return np.maximum(0, np.minimum(AX + hi + G, b + G) - np.maximum(AX + lo - G, a - G))
def best(u, lam):
    others = [w for w in UN if w is not u]; pin = {}; pt = {}
    for w in others:
        for r, m, t, a, b in w['Q']:
            pt.setdefault((r, m), (a, b))
            if t not in SUP: pin.setdefault(t, []).append((a, b))
    obs = {s: np.array([c for w in others for q, c, _ in w['R'] if q == s and w['name'][0] != 'H'] + [c for q, c in KO if q == s for _ in range(3)]) for s in 'TB'}
    back = [(own, t[1] if 0 else a, b) for own, a, b in ()]; sides = {'both': 'TB', 'T': 'T', 'B': 'B', 'macro': 'B', 'near': u['side'], 'turn': u['side']}[u['free']]; top = None
    mine = {q[0] for q in u['parts']}; inv = [(own, r, tr, tk, w) for r, l in ANCH.items() for own, tr, tk, w in l if tr in mine and r not in mine]
    for side in sides:
        for k in ((u['k'],) if u['free'] == 'near' and u['name'] != 'Q3' else (0, 2) if u['free'] == 'macro' else range(4)):
            R, Q = shape(u, k, side); J = np.zeros((len(AX), len(AX)))
            for s, c, r in R:
                o = obs[s]; J += lam * (ov(c[0], c[2], o[:, 0:1], o[:, 2:3]).T @ ov(c[1], c[3], o[:, 1:2], o[:, 3:4])); 
                J += 60 * lam * (np.maximum(0, -c[0] - AX - LIM) + np.maximum(0, AX + c[2] - LIM))[:, None] + 60 * lam * (np.maximum(0, -c[1] - AX - LIM) + np.maximum(0, AX + c[3] - LIM))[None, :]
            own = {}
            for r, m, t, a, b in Q:
                if t not in SUP: own.setdefault(t, []).append((a, b))
            for t, q in own.items():
                if t not in pin: continue
                w = NW.get(t, 1) * (1 if len(pin[t]) < 6 else .5)
                for ax, z in ((0, 0), (1, 1)):
                    lo, hi = min(x[ax] for x in q), max(x[ax] for x in q); a, b = min(x[ax] for x in pin[t]), max(x[ax] for x in pin[t]); f = w * (np.maximum(AX + hi, b) - np.minimum(AX + lo, a)); J += f[:, None] if ax == 0 else f[None, :]
            loc = {}
            for r, m, t, a, b in Q: loc.setdefault((r, m), (a, b))
            for r in mine:
                for o, tr, tk, w in ANCH.get(r, ()):
                    if (tr, tk) in pt and (r, o) in loc: x, y = pt[tr, tk]; a, b = loc[r, o]; J += 1.5 * w * np.hypot(AX[:, None] + a - x, AX[None, :] + b - y)
            for o, r, tr, tk, w in inv:
                if (r, o) in pt and (tr, tk) in loc: x, y = pt[r, o]; a, b = loc[tr, tk]; J += 1.5 * w * np.hypot(AX[:, None] + a - x, AX[None, :] + b - y)
            if u['free'] in ('near', 'turn'): J += 6 * np.hypot(AX[:, None] - (u.get('home') or u.setdefault('home', tuple(u['at'])))[0], AX[None, :] - u['home'][1])
            ar = sum((c[2] - c[0]) * (c[3] - c[1]) for _, c, _ in R)
            J += .05 * MU * ar ** .5 * HEAT[side]
            if u['name'] in SEED: J += 1.0 * np.hypot(AX[:, None] - SEED[u['name']][0], AX[None, :] - SEED[u['name']][1])
            if u['name'] in ('U5', 'U6'): J += 2.5 * np.hypot(AX[:, None], AX[None, :])
            if u['name'] in NOISY: a, b = NOISY[u['name']]; J += 14 * np.maximum(0, a - np.hypot(AX[:, None] + 20, AX[None, :] + 20.4)) + 14 * np.maximum(0, b - np.hypot(AX[:, None] + 19.6, AX[None, :] + 10.3))     # away from compass and barometer
            i = np.unravel_index(np.argmin(J + (T * np.random.rand(*J.shape) if T else 0)), J.shape)
            if top is None or J[i] < top[0]: top = (J[i], float(AX[i[0]]), float(AX[i[1]]), k, side)
    u['parts'] = [(r, *q) for r, q in rebase(u, top[3], top[4])]; u['at'] = [top[1], top[2]]; u['k'], u['side'] = top[3], top[4]; state(u); return top[0]
def rebase(u, k, side):
    out = []
    for r, x, y, rot, s in u['parts']:
        if side != u['side']: x = -x; rot = 180 - rot; s = 'B' if s == 'T' else 'T'
        for _ in range((k - u['k']) % 4): x, y = -y, x; rot += 90
        out.append((r, (x, y, rot % 360, s)))
    return out
def clash():
    L = [(s, c, r, w['name']) for w in UN for s, c, r in w['R'] if w['name'][0] != 'H']; res = []
    for i, (s, c, r, w) in enumerate(L):
        for t, q, z, y in L[:i]:
            if s == t and w != y:
                a = min(c[2], q[2]) - max(c[0], q[0]); b = min(c[3], q[3]) - max(c[1], q[1])
                if a > .02 and b > .02: res.append((r, z, round(min(a, b), 2)))
        for t, q in KO:
            if s == t and r not in EXEMPT:
                a = min(c[2], q[2]) - max(c[0], q[0]); b = min(c[3], q[3]) - max(c[1], q[1])
                if a > .05 and b > .05: res.append((r, 'KO', round(min(a, b), 2))); break
    return res
if __name__ == '__main__':
    MU = 1.0; A0 = 0
    if len(sys.argv) > 5: load(sys.argv[4], sys.argv[5]); A0 = 34
    np.random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1); mov = [u for u in UN if u['free']]
    for it in range(PASSES):
        lam = .4 * 1.13 ** min(it + A0, 45); T = max(0, (3 if not A0 else 1.5) * (1 - it / (PASSES * .6)))
        order = sorted(mov, key=lambda u: -len(u['parts']) - random.random() * (3 if it else 0)); tot = sum(best(u, lam) for u in order)
        if it > 45 and it < PASSES - 8 and it % 6 == 0:                            # shake the parts that still clash and their neighbours
            bad = {x for r, z, _ in clash() for x in (r, z)}; hot = [u for u in mov if any(q[0] in bad for q in u['parts'])]
            hot += [u for u in mov if u not in hot and any(math.dist(u['at'], h['at']) < 5 for h in hot)]; T = 60
            for u in random.sample(hot, len(hot)): best(u, lam)
            T = 0
        if it % 10 == 9 or it == PASSES - 1: c = clash(); print(it, 'cost %.0f' % tot, 'clashes', len(c), c[:14], flush=True)
    pos_c = {'C76': [-16.1, -19.6, 0, 'B'], 'C77': [-16.1, -20.9, 0, 'B'], 'C78': [-16.1, -22.2, 0, 'B']}
    pos = {r: [round(u['at'][0] + x, 3), round(u['at'][1] + y, 3), rot % 360, s] for u in UN for r, x, y, rot, s in u['parts']} | pos_c
    json.dump(pos, open(sys.argv[3] if len(sys.argv) > 3 else 'placement.json', 'w'), indent=0)
    wl = {}
    for u in UN:
        for r, m, t, a, b in u['Q']:
            if t not in SUP: wl.setdefault(t, []).append((a, b))
    print('wire length', round(sum(max(x for x, _ in q) - min(x for x, _ in q) + max(y for _, y in q) - min(y for _, y in q) for q in wl.values())))
