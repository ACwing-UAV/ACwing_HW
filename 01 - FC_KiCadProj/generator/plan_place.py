"""Placement of the 46 x 46 mm FC. Tested blocks of the 55 x 55 mm FC move as one piece; coordinate descent on wire length with a growing overlap penalty.
usage: plan_place.py [passes] [seed]   output: placement.json"""
import json, math, os, random, sys
import numpy as np
import design as d
from geom import pads, court
from place import S
OLD = {k: tuple(v) for k, v in json.load(open('../../90 - Archive/FC_B_KiCadProj/generator/placement.json')).items()}; P = d.PARTS
OLD.update({'R2': (-11.88, 11.98, 180, 'T'), 'C5': (-11.5, 13.2, 0, 'T'), 'C2': (-10.7, 15.1, 180, 'T')})      # VCC filter inside the VBAT copper: no via needed
PASSES = int(sys.argv[1]) if len(sys.argv) > 1 else 60; random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
from size import E, X
HOLE = 15.25; LIM = E - .35
# ---- fixed parts
MOD = 3.4                                                                # Bluetooth module, centre line
JU, JS = (-4.75, 5.5) if os.environ.get('USB') == 'left' else (4.75, -5.35)      # USB-C and serial connectors on the rear edge
FIX = {'J1': (-5.9, 19.9 + X, 180, 'T'), 'J2': (5.9, 19.9 + X, 180, 'T'), 'J5': (JS, -19.95 - X, 0, 'T'), 'J6': (JS - 1.245, -19.95 - X, 180, 'B'), 'J7': (JU, -19.7 - X, 0, 'T'),
       'J3': (19.9 + X, 6.6, 90, 'T'), 'J4': (19.9 + X, -1.4, 90, 'T'), 'U13': (-17.45 - X, MOD, 90, 'T'),
       'SW1': (18.9 + X, -9.3, 90, 'T'), 'TP11': (21.02 + X, -14.95, 0, 'T'), 'TP12': (21.02 + X, -18.75 - X, 0, 'T'),
       }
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
BUCK = 'U1 L1 D2 C7 C8 C9 C3 C1 C5 C2 R2'
LDO = 'U3 C19 C20 C21 FB2'
UN = [block(LDO, (13, -8), 'U3', free='both'), block(MCU, (0, 0), 'U4'), block(USB, (JU, -12.25 - X), 'U14', free='near'), block(BUCK, (1.5, 13.0), 'U1', 'B', 0, 'macro'),
      block('U5 C41 C42', (-5, 0), 'U5', free='both'), block('U6 C43 C44', (-5, -8), 'U6', free='both'),
      block('U8 C48 C49 C50', (-20.0 - X, -20.4 - X), 'U8'), block('U7 C46 C47', (-19.6 - X, -10.3), 'U7', free='near'),
      block('U2 L2 C16 C15', (3.9, 18.6 + X), 'U2', 'B', 0, 'macro'), dict(parts=[('J8', 0, 0, 270, 'B')], at=[14.35 + X, 0.0], side='B', k=0, free='near', name='J8', anchor='J8')]
for r, p in FIX.items(): UN.append(dict(parts=[(r, 0, 0, p[2], p[3])], at=[p[0], p[1]], side=p[3], k=0, free=False, name=r, anchor=r))
for u in UN:
    if u['name'] == 'U8': u['parts'] = [(r, 1.01, -1.58, rot, s) if r == 'C48' else (r, x, y, rot, s) for r, x, y, rot, s in u['parts']]      # clear of the round corner
UN.append(dict(parts=[('LED%d' % (6 + i), 2.0 * i, 0, 90, 'T') for i in (0, -1, 1)], at=[13.4, 20.9 + X], side='T', k=0, free='T', name='LED6', anchor='LED6'))      # green, yellow, red in one row
used = {q[0] for u in UN for q in u['parts']}
BOT = {'Q3', 'Q1', 'FB1', 'C14', 'FID4', 'FID5', 'FID6', *('TP%d' % i for i in (*range(1, 11), 13, 14)), 'C10', 'R6', 'R5', 'C12', 'C11', 'R7', 'C13', 'R8'}; TOPS = {'R3', 'R4', 'C6', 'R30', 'R31', 'R62', 'R63', 'R64', 'R65', 'D1', 'F1', 'FID1', 'FID2', 'FID3', 'D5', 'Q2', 'U10', 'U12'}
SKIP = {'C76', 'C77', 'C78'}                                            # bridges of the plane slot, placed with the slot
SEED = {'FID1': (20.9, 16.4), 'FID2': (-20.9, 16.4), 'FID3': (-19, -12), 'FID4': (20.8, 13), 'FID5': (-20.8, 12), 'FID6': (-20.8, -11)}
for r in P:
    if r in used or r in SKIP: continue
    o = OLD[r]; s = SEED.get(r, (o[0] * E / 28, o[1] * E / 28)); side = 'B' if r in BOT else 'T' if r in TOPS else o[3]
    UN.append(dict(parts=[(r, 0, 0, 0, side)], at=list(s), side=side, k=0, free='B' if r in BOT else 'T' if r in TOPS else 'both', name=r, anchor=r))
# ---- keep-outs (weight as an immovable part): side, box
cross = lambda u, v: [(u - a, v - b, u + a, v + b) for a, b in ((3.8, 1.75), (1.75, 3.8), (2.9, 2.9), (3.45, 2.2), (2.2, 3.45))]
KO = [(s, b) for i in (-1, 1) for j in (-1, 1) for b in cross(i * HOLE, j * HOLE) for s in 'TB']
KO += [('T', (-E, MOD - 6.3, -19.6 - X, MOD + 6.3)), ('B', (-E, MOD - 6.3, -19.0 - X, MOD + 6.3))]                                                  # antenna
KO += [('B', (-E, -E, -16.2 - X, -17.6 - X)), ('B', (JU - 5.05, -21.9 - X, JU + 5.05, -15.3 - X))]                                                                    # below the compass; USB shell legs
KO += [(s, (-17.0 - X, -E, -15.2 - X, -17.0)) for s in 'TB']                                                                                      # slot in the planes beside the compass, with its bridges
KO += [('T', (-10.5, -10.5, 4.4, -9.7)), ('T', (-10.5, -10.5, -9.7, -3.4))]                                                               # USB pair
KO += [('B', (-5.4, 19.5, -3.6, 20.35))]                                                                                                      # ground vias of the battery pin
KO += [('T', b) for b in ((7.15, 8.6, 8.25, 16.5), (2.1, 16.1, 8.3, 17.1), (6.35, 7.2, 8.9, 9.0))] + [('B', (6.3, 7.25, 8.9, 8.6))]                               # motor lines to J2
KO += [('B', (.97, 8.3, 3.3, 9.1)), ('T', (-1.45, 8.6, 3.3, 9.9))]
KO += [('T', b) for b in ((-1.45, 9.9, -.35, 13.6), (-9.1, 13.42, -.4, 14.5), (-3.2, 9.2, -1.8, 10.35), (-9.4, 5.4, -8.6, 7.3), (-8.7, 6.7, -6.3, 7.3))]                       # motor lines to J1, vias of the converter
G = .13; STEP = .25; n = int(E / STEP); AX = np.arange(-n, n + 1) * STEP
SUP = {'GND', '3V3_D', '+5V', None}
NW = {'BUCK_LX': 3, 'HSE_IN': 3, 'HSE_OUT': 3, 'VBUS': 1.6, 'VBAT': 7, 'VBAT_IN': 14, 'VBAT_F': 9, 'VBAT_SW': 14, '5V_BUCK': 5, 'HS_GATE': 2, 'VCAP': .5, 'B33_SW': 3, '3V3_S': .4, 'QWA_3V3': .8, 'QWB_3V3': .8, 'SD_CK': 2.5, 'SD_CK_MCU': 2, 'IMU1_SCK_S': 3, 'IMU2_SCK_S': 3, 'IMU1_SCK': 3, 'IMU2_SCK': 3, **{'IMU%d_%s' % (i, k): 1.8 for i in (1, 2) for k in ('MISO', 'MOSI', 'CS')}, 'USB_DP': 2, 'USB_DM': 2, 'USB_C_DP': 3, 'USB_C_DM': 3, 'VCAP': 1, 'TLM_A': 1.5, 'CUR_A': 1.5, 'VBAT_SNS': 2}
NOISY = {'U1': (30, 16), 'U2': (30, 16), 'Q1': (24, 14), 'FB1': (20, 10), 'D6': (16, 8), 'C70': (16, 8), 'C71': (16, 8), 'R61': (16, 8), 'Q3': (26, 17), 'U3': (24, 14), 'D1': (24, 14), 'F1': (24, 14), 'U15': (14, 10), 'U16': (14, 10), 'Q2': (20, 12), 'SW1': (20, 12)}   # least distance in mm
ANCH = {}                                                                # own pin, target pin, weight: from the 55 mm design
for it in S:
    for own, t, w in it[1][:2]:
        if isinstance(t, str): ANCH.setdefault(it[0], []).append((own, *t.split('.'), w))
ANCH.update({'C72': [('1', 'U15', '5', 2)], 'C73': [('1', 'U16', '5', 2)], 'C57': [('1', 'U15', '1', 2)], 'C58': [('1', 'U16', '1', 2)], 'C53': [('1', 'U9', '6', 2)], 'C54': [('1', 'U9', '4', 2)], 'C55': [('1', 'U11', '6', 2)],
             'C56': [('1', 'U11', '4', 2)], 'C63': [('1', 'J8', '4', 1)], 'C64': [('1', 'J8', '4', 2)], 'C28': [('1', 'U4', '50', 1)], 'C74': [('1', 'J1', '6', 1)], 'C75': [('1', 'J2', '6', 1)], 'C40': [('1', 'U4', '17', 1)],
             'U15': [('1', 'J5', '2', 2)], 'U16': [('1', 'J6', '1', 2)], 'Q1': [('3', 'C9', '1', 2)], 'C14': [('1', 'Q1', '2', 1)], 'D3': [('2', 'J7', 'A9', 1)], 'R51': [('2', 'J8', '3', .5)]})
NW.update({'BUCK_FB': 2.5, 'BUCK_COMP': 1.5, 'BUCK_CZ': 1.5, 'BUCK_CS': 1.5, 'BUCK_VCC': 2, 'BUCK_SS': 1.5, 'BUCK_FSW': 5, 'BUCK_ILIM': 4})
ANCH.update({'C17': [('1', 'L2', '2', 4)], 'C18': [('1', 'L2', '2', 3)]}); NOISY.update({'C15': (24, 14)})
MU = 1.0; T = 0; ANCH.update({'Q1': [('3', 'C9', '1', 5)], 'U10': [('1', 'J3', '3', 6), ('3', 'J3', '4', 6)], 'U12': [('1', 'J4', '3', 6), ('3', 'J4', '4', 6)], 'F1': [('1', 'J1', '1', 8)], 'Q3': [('3', 'F1', '2', 6)], 'FB1': [('1', 'Q3', '2', 6), ('2', 'C2', '1', 6)], 'D1': [('1', 'F1', '2', 5)]})
HEAT = {k: np.zeros((len(AX), len(AX))) for k in 'TB'}
def load(start, hot):
    """Goes on from a finished placement; crowded places of the last routing run cost extra."""
    p = json.load(open(start))
    for u in UN:
        if not u['free']: continue
        if u['anchor'] not in p: continue
        a = p[u['anchor']]; u['at'] = a[:2]; u['side'] = a[3]; u['k'] = 0
        if u['free']: u['home'] = tuple(u.get('home', a[:2])) if u['free'] in ('near', 'turn') else None
        u['parts'] = [(q[0], round(p[q[0]][0] - a[0], 3), round(p[q[0]][1] - a[1], 3), p[q[0]][2], p[q[0]][3]) for q in u['parts']] if u['name'] != 'LED6' or 'LED7' in p else u['parts']; state(u)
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
        if r[:2] == 'TP' and r not in ('TP11', 'TP12'): c = (x - 1.15, y - 1.15, x + 1.15, y + 1.15); R[-1] = (s, c, r)      # 2.3 mm pitch
        if r == 'U1' and s == 'B':                                                                                                       # battery copper of the converter: no small part in this pocket
            q = [(-6.7, -2.1), (-8.3, 4.6)]
            for _ in range(round(rot / 90) % 4): q = [(-b, a) for a, b in q]
            R.append(('B', (x + min(q[0][0], q[1][0]), y + min(q[0][1], q[1][1]), x + max(q[0][0], q[1][0]), y + max(q[0][1], q[1][1])), r))
        if r == 'U1': R.append(('V', (x - 1.42, y - 1.42, x + 1.42, y + 1.42), r))                                          # its ground vias reach the other side
        elif r == 'U4': R += [('V', b, r) for b in ((-8.6, -8.6, 8.6, -6.75), (-8.6, 6.75, 8.6, 8.6), (-8.6, -6.7, -6.75, 6.7), (6.75, -6.7, 8.6, 6.7))]
        elif s == 'T' and r[0] != 'H': R.append(('V', (c[0] + .2, c[1] + .2, c[2] - .2, c[3] - .2), r))
        if r == 'J7': R.append(('B', (-4.8, -2.2, 4.9, 4.3), r))
        for num, a, b, *_ in pads(r, p): Q.append((r, num, P[r]['pins'].get(num), a, b))
    return R, Q
def state(u):
    R, Q = shape(u, u['k'], u['side']); x, y = u['at']; u['R'] = [(s, (c[0] + x, c[1] + y, c[2] + x, c[3] + y), r) for s, c, r in R]; u['Q'] = [(r, m, t, a + x, b + y) for r, m, t, a, b in Q]
for u in UN: state(u)
EXEMPT = {'J1': 1, 'J2': 1, 'J3': 1, 'J4': 1, 'J5': 1, 'J6': 1, 'U13': 1, 'H1': 1, 'H2': 1, 'H3': 1, 'H4': 1, 'J7': 1, 'U8': 1, 'U7': 1, **{'TP%d' % i: 1 for i in range(1, 15)}}
def ov(lo, hi, a, b): return np.maximum(0, np.minimum(AX + hi + G, b + G) - np.maximum(AX + lo - G, a - G))
BK = int(os.environ.get('BK', 0))                                          # turn of the 5 V converter block (0: free)
EXEMPT_CORNER = ('U8', 'C48')
COMPASS = {'3V3_S', 'SENS_SDA', 'SENS_SCL'}
def extra(u, side, x, y, heat, R):
    """Costs of a place itself: x and y are the axes of the grid or one point."""
    J = 0; n = u['name']
    for s, c, r in R:                                                       # round corners of the board
        if s != 'V' and r not in EXEMPT_CORNER:
            for a in (c[0], c[2]):
                for b in (c[1], c[3]): J = J + 200 * np.maximum(0, np.hypot(np.maximum(np.abs(x + a) - E + 3.5, 0), np.maximum(np.abs(y + b) - E + 3.5, 0)) - 3.2)
    if n == 'J8': J = J + 1e4 * np.abs(x - 14.25 - X) * (np.abs(x - 14.35 - X) > .02)
    elif u['free'] in ('near', 'turn'): h = u.get('home') or u.setdefault('home', tuple(u['at'])); J = J + 6 * np.hypot(x - h[0], y - h[1])
    J = J + .05 * MU * u.setdefault('size', sum((c[2] - c[0]) * (c[3] - c[1]) for z, c, _ in u['R'] if z != 'V') ** .5) * heat
    if n in SEED: J = J + np.hypot(x - SEED[n][0], y - SEED[n][1])
    if n == 'LED6': J = J + 40 * np.maximum(0, 21.2 + X - np.maximum(np.abs(x), np.abs(y))) + 1e3 * ((x < -9) & (y < -7))      # row at an edge, not at the compass
    if n[:3] != 'FID' and not any(q[2] in COMPASS for q in u['Q']): J = J + 300 * ((x < -15.5) & (y < -12.5))             # compass corner: its own parts only
    if n in ('U5', 'U6'):                                                    # towards the middle, 13 mm from the switching parts
        J = J + 2.5 * np.hypot(x, y)
        for w in UN:
            if w['name'] in ('U1', 'U2'):
                for q in w['parts']:
                    if q[0] in ('L1', 'D2', 'U1', 'L2', 'U2'): J = J + 20 * np.maximum(0, 13 - np.hypot(x - w['at'][0] - q[1], y - w['at'][1] - q[2]))
    if n in NOISY: a, b = NOISY[n]; J = J + 14 * np.maximum(0, a - np.hypot(x + 20 + X, y + 20.4 + X)) + 14 * np.maximum(0, b - np.hypot(x + 19.6 + X, y + 10.3))     # away from compass and barometer
    return J
LINKS = [(r, own, tr, tk, w) for r, l in ANCH.items() for own, tr, tk, w in l]
def energy(lam):
    e = 0; nets = {}; pt = {}
    for u in UN:
        for r, m, t, a, b in u['Q']:
            pt.setdefault((r, m), (a, b))
            if t not in SUP: q = nets.get(t); nets[t] = (min(q[0], a), max(q[1], a), min(q[2], b), max(q[3], b), q[4] + 1) if q else (a, a, b, b, 1)
        if u['free']: x, y = u['at']; e += float(extra(u, u['side'], x, y, HEAT[u['side']][min(max(int(round((x + E) / STEP)), 0), len(AX) - 1), min(max(int(round((y + E) / STEP)), 0), len(AX) - 1)], [(s, (c[0] - x, c[1] - y, c[2] - x, c[3] - y), r) for s, c, r in u['R']]))
    e += sum(NW.get(t, 1) * (1 if q[4] < 7 else .5) * (q[1] - q[0] + q[3] - q[2]) for t, q in nets.items())
    e += sum(1.5 * w * math.dist(pt[r, o], pt[tr, tk]) for r, o, tr, tk, w in LINKS if (r, o) in pt and (tr, tk) in pt)
    for s in 'TBV':
        L = [(c, i, u['free'] and 1 or 0) for i, u in enumerate(UN) if u['name'][0] != 'H' for q, c, _ in u['R'] if q == s]; c = np.array([x[0] for x in L]); n = np.array([x[1] for x in L]); fr = np.array([x[2] for x in L])
        def area(c, o): return np.maximum(0, np.minimum(c[:, None, 2] + G, o[None, :, 2] + G) - np.maximum(c[:, None, 0] - G, o[None, :, 0] - G)) * np.maximum(0, np.minimum(c[:, None, 3] + G, o[None, :, 3] + G) - np.maximum(c[:, None, 1] - G, o[None, :, 1] - G))
        e += lam * (np.triu(area(c, c) * (n[:, None] != n[None, :]) * np.maximum(fr[:, None], fr[None, :]), 1)).sum()
        K = [q for t, q in KO if t == s]
        if K: e += max(3 * lam, 150) * (area(c, np.array(K)) * fr[:, None]).sum()
        e += 60 * lam * float((np.maximum(0, np.abs(c).max(1) - LIM) * fr).sum())
    return e
def snap(u): return (u['parts'], u['at'], u['k'], u['side'], u['R'], u['Q'])
def eject(n, lam, T0):
    """Puts a part where it wants to be, as if it were alone, then finds new places for those it pushed out; keeps what lowers the cost."""
    e = energy(lam); first = e; mov = [u for u in UN if u['free']]; hits = 0
    for it in range(n):
        T_ = T0 * (1 - it / n) + 1e-9; keep = {}; u = random.choice(mov)
        def go(v, l):
            keep.setdefault(id(v), (v, snap(v))); best(v, l)
        go(u, lam * random.choice((.003, .01, .03, .1)))
        for depth in range(3):
            hit = [w for w in mov if w is not u and any(s == t and min(c[2], q[2]) - max(c[0], q[0]) > -.2 and min(c[3], q[3]) - max(c[1], q[1]) > -.2 for v in ([u] if not depth else [k[0] for k in keep.values()]) if v is not w for s, c, _ in v['R'] for t, q, _ in w['R'])]
            if depth: hit = [w for w in hit if any(s == t and min(c[2], q[2]) - max(c[0], q[0]) > .02 and min(c[3], q[3]) - max(c[1], q[1]) > .02 for v in UN if v is not w and v['name'][0] != 'H' for s, c, _ in v['R'] for t, q, _ in w['R'])]
            if not hit: break
            for w in sorted(hit, key=lambda w: -len(w['parts']) - random.random())[:8]: go(w, lam)
        f = energy(lam)
        if f < e - 1e-6 or random.random() < math.exp(min(0, (e - f) / T_)): e = f; hits += 1
        else:
            for v, k in keep.values(): v['parts'], v['at'], v['k'], v['side'], v['R'], v['Q'] = k
    print('ejection: cost %.0f -> %.0f, %d of %d' % (first, e, hits, n), flush=True)
def best(u, lam):
    others = [w for w in UN if w is not u]; pin = {}; pt = {}
    for w in others:
        for r, m, t, a, b in w['Q']:
            pt.setdefault((r, m), (a, b))
            if t not in SUP: pin.setdefault(t, []).append((a, b))
    obs = {s: np.array([c for w in others for q, c, _ in w['R'] if q == s and w['name'][0] != 'H'] or [(99, 99, 99, 99)]) for s in 'TBV'}
    hard = {s: np.array([c for q, c in KO if q == s] + [c for w in others if w['name'] in ('U4', 'U13') for q, c, _ in w['R'] if q == s == 'V'] or [(99, 99, 99, 99)]) for s in 'TBV'}
    sides = {'both': 'TB', 'T': 'T', 'B': 'B', 'macro': 'B', 'side': u['side'], 'near': u['side'], 'turn': u['side']}[u['free']]; top = None
    mine = {q[0] for q in u['parts']}; inv = [(own, r, tr, tk, w) for r, l in ANCH.items() for own, tr, tk, w in l if tr in mine and r not in mine]
    for side in sides:
        for k in ((u['k'],) if u['free'] == 'near' or u['name'] == 'U1' and BK and u['k'] == BK else (BK,) if u['name'] == 'U1' and BK else range(4)):
            R, Q = shape(u, k, side); J = np.zeros((len(AX), len(AX)))
            for s, c, r in R:
                for o, f in ((obs[s], lam), (hard[s], max(3 * lam, 150))): J += f * (ov(c[0], c[2], o[:, 0:1], o[:, 2:3]).T @ ov(c[1], c[3], o[:, 1:2], o[:, 3:4]))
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
            J += extra(u, side, AX[:, None], AX[None, :], HEAT[side], R)
            i = np.unravel_index(np.argmin(J + (T * np.random.rand(*J.shape) if T else 0)), J.shape)
            if top is None or J[i] < top[0]: top = (J[i], 14.35 + X if u['name'] == 'J8' else float(AX[i[0]]), float(AX[i[1]]), k, side)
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
    A0 = 0
    if len(sys.argv) > 5: load(sys.argv[4], sys.argv[5]); A0 = 44
    np.random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1); 
    for u in UN:
        if u['name'] in os.environ.get('FREEZE', '').split(): u['free'] = False
    mov = [u for u in UN if u['free']]
    for it in range(PASSES):
        lam = .4 * 1.13 ** min(it + A0, 58); T = max(0, (3 if not A0 else 1.5) * (1 - it / (PASSES * .6)))
        order = sorted(mov, key=lambda u: -len(u['parts']) - random.random() * (3 if it else 0)); tot = sum(best(u, lam) for u in order)
        if it > 45 and it < PASSES - 8 and it % 6 == 0:                            # shake the parts that still clash and their neighbours
            bad = {x for r, z, _ in clash() for x in (r, z)}; hot = [u for u in mov if any(q[0] in bad for q in u['parts'])]
            hot += [u for u in mov if u not in hot and any(math.dist(u['at'], h['at']) < 5 for h in hot)]; T = 60
            for u in random.sample(hot, len(hot)): best(u, lam)
            T = 0
        if it % 10 == 9 or it == PASSES - 1: c = clash(); print(it, 'cost %.0f' % tot, 'clashes', len(c), c[:14], flush=True)
    T = 0; eject(int(os.environ.get('EJ', 1200)), lam, float(os.environ.get('ET', 6)))
    for u in mov: best(u, lam)
    c = clash(); print('cost %.0f' % energy(lam), 'clashes', len(c), c[:14])
    pos_c = {'C%d' % (76 + i): [-16.1 - X, -19.75 - X * .5 - (1.2 + X * .2) * i, 0, 'B'] for i in range(3)}
    pos = {r: [round(u['at'][0] + x, 3), round(u['at'][1] + y, 3), rot % 360, s] for u in UN for r, x, y, rot, s in u['parts']} | pos_c
    json.dump(pos, open(sys.argv[3] if len(sys.argv) > 3 else 'placement.json', 'w'), indent=0)
    wl = {}
    for u in UN:
        for r, m, t, a, b in u['Q']:
            if t not in SUP: wl.setdefault(t, []).append((a, b))
    print('power', {t: round(max(x for x, _ in wl[t]) - min(x for x, _ in wl[t]) + max(y for _, y in wl[t]) - min(y for _, y in wl[t])) for t in ('VBAT_IN', 'VBAT_F', 'VBAT_SW', 'VBAT', '5V_BUCK')}, 'ESD', [round(math.dist(pos[a][:2], pos[b][:2]), 1) for a, b in (('U10', 'J3'), ('U12', 'J4'))], 'IMU', [round(min(math.dist(pos[a][:2], pos[b][:2]) for b in ('L1', 'L2', 'U1', 'U2', 'D2')), 1) for a in ('U5', 'U6')])
    print('wire length', round(sum(max(x for x, _ in q) - min(x for x, _ in q) + max(y for _, y in q) - min(y for _, y in q) for q in wl.values())))
