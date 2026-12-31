"""Placement: power stages, chips and strips by hand (table), small parts of ONE channel by annealing, copied to the four channels.

Channel 4 (front left) is the pattern. Channel 3 = pattern turned by 180 degrees round (-8.55, 0), channels 2 and 1 = channels 4 and 3 moved by 17.1 mm.
The MOSFETs do not follow the pattern: their columns are 5.60 mm apart (+-2.8, +-8.4, +-14.0), because the drain bars stick out of the body (drawing of Infineon).
usage: place.py [seconds] [seed]     keeps the result in small.json (warm start) and writes placement.json
"""
import json, math, os, random, sys, time
import design as d
from geom import pads, tf, footprint
HERE = os.path.dirname(os.path.abspath(__file__)); X0 = -8.55; DX = 17.1; COL = (-14.0, -8.4, -2.8); VF = 8.625; UD = -12.825
def image(k, p):
    u, v, r, s = p
    if k in (3, 1): u, v, r = 2 * X0 - u, -v, (r + 180) % 360
    if k in (2, 1): u += DX
    return [round(u, 4), round(v, 4), r % 360, s]
PAT = {'TP41': (-16.6, 30, 0, 'B'), 'TP42': (-15, 30, 0, 'B')} if 't' in d.VAR else {}                                                                         # pattern: suffix of the reference -> position
for i, c in enumerate(COL): PAT['Q4%d' % (1 + 2 * i)] = (c, VF, 0, 'F'); PAT['Q4%d' % (2 + 2 * i)] = (c, VF, 180, 'B')
PAT['U42'] = (UD, 0, 90, 'F'); PAT['U41'] = (UD, 0, 180, 'B')
FIX = {'J2': (20.4, 6.0, 0, 'F'), 'J3': (20.4, -9.7, 0, 'F'), 'R1': (20.35, 7.45, 90, 'B'), 'R2': (20.35, -2.25, 270, 'B'),
       'U1': (20.6, -10.35, 270, 'B'), 'C3': (21.55, -13.6, 0, 'F'), 'R7': (19.6, -13.6, 0, 'F'), 'J1': (-19.9, 8.0, 270, 'F'), 'R3': (18.0, 6.75, 90, 'B'), 'R4': (18.0, 8.65, 270, 'B'), 'R5': (18.0, -1.45, 270, 'B'), 'R6': (18.0, -3.3, 90, 'B'), 'D1': (-19.9, -8.2, 90, 'F'), 'H1': (15.25, 15.25, 0, 'F'), 'H2': (15.25, -15.25, 0, 'F'), 'H3': (-15.25, 15.25, 0, 'F'), 'H4': (-15.25, -15.25, 0, 'F')}
PADU = (1.95, 5.85, 9.75)
for k, s, cols in ((4, 1, (-9.75, -5.85, -1.95)), (3, -1, (-1.95, -5.85, -9.75)), (2, 1, (1.95, 5.85, 9.75)), (1, -1, (9.75, 5.85, 1.95))):
    for i, u in enumerate(cols):
        FIX['J%d%d' % (k, 1 + i)] = (u, s * 18.05, 0, 'F'); FIX['J%d%d' % (k, 4 + i)] = (u, s * 18.05, 0, 'B')
        for j in (0, 1): FIX['C%d%d' % (k, 11 + 2 * i + j)] = (round(u + (j - .5) * 1.75, 3), s * 13.6, 90 if s > 0 else 270, 'F')       # pad 1 = VBAT towards the MOSFETs
SMALL = ['C4%d' % i for i in (1, 2, 4, 5, 6, 7, 21, 22, 23)] + ['R4%d' % i for i in range(1, 4 if 'g' in d.VAR else 7)] + ['RN41', 'RN42', 'RN43'] + ([] if 't' in d.VAR else ['TP41', 'TP42'])
TOP = {'C44', 'C45', 'C46', 'C47', 'R41', 'R42', 'R43'}; BOT = {'C41', 'C42', 'C421', 'C422', 'C423'}
G = .15                                                                         # half of the gap wanted between pads
def rect(ref, p, g=G):
    q = pads(ref, p); return (min(a[1] - a[3] / 2 for a in q) - g, min(a[2] - a[4] / 2 for a in q) - g, max(a[1] + a[3] / 2 for a in q) + g, max(a[2] + a[4] / 2 for a in q) + g)
GHOST = .5                                                                      # room for the via of a supply or ground pad, outside the pad
def ghost(ref, p, g=G):
    r = list(rect(ref, p, g))
    if ref[0] in 'CR' and len(d.PARTS[ref]['pins']) == 2 or ref[:2] == 'RN' and ref[-1] == '2':
        for q in pads(ref, p):
            if d.PARTS[ref]['pins'].get(q[0]) in ('GND', '3V3', 'V10', 'VBAT'):
                x, y = q[1] - p[0], q[2] - p[1]; h = round(p[2]) % 180 == 90; vert = h if ref[:2] != 'RN' else h; i = (3 if y > 0 else 1) if vert else (2 if x > 0 else 0); e = p[0] + math.copysign(abs(x) + q[3] / 2 + g + GHOST, x) if not vert else p[1] + math.copysign(abs(y) + q[4] / 2 + g + GHOST, y); r[i] = max(r[i], e) if i > 1 else min(r[i], e)
    return tuple(r)
def ov(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1]); return w * h if w > 0 and h > 0 else 0.
CHIP = {s: [] for s in 'FB'}
for k in (4, 3, 2): CHIP['F'].append(rect('U42', image(k, PAT['U42']), .45)); CHIP['B'].append(rect('U41', image(k, PAT['U41']), .45))
# copper that must stay free: gate strips in front of the MOSFETs
IM = [(1, 0), (-1, 0), (1, DX), (-1, DX), (1, -DX), (-1, -DX)]
def img(r, s, o): return (r[0] + o, r[1], r[2] + o, r[3]) if s > 0 else (2 * X0 - r[2] + o, -r[3], 2 * X0 - r[0] + o, -r[1])
NETS = {}                                                                       # net -> fixed points (u, v, side)
def fixed(ref):
    for q in pads(ref, PAT[ref]):
        n = d.PARTS[ref]['pins'].get(q[0])
        if n and n not in ('GND', '3V3', 'V10', 'VBAT'): NETS.setdefault(n, []).append((q[1], q[2], PAT[ref][3]))
fixed('U41'); fixed('U42')
for i, x in enumerate('ABC'):
    NETS.setdefault('GH%s4' % x, []).append((COL[i] + 1.905, 5.2, 'F')); NETS.setdefault('GL%s4' % x, []).append((COL[i] - 1.905, 5.2, 'B')); NETS.setdefault('M4' + x, []).append((COL[i] + .7, 5.2, 'F'))
def pin(ref, k): return next((q[1], q[2], PAT[ref][3]) for q in pads(ref, PAT[ref]) if q[0] == k)
SPRING = [('C41', '1', pin('U41', '17'), 4), ('C41', '2', pin('U41', '16'), 2), ('C42', '1', pin('U41', '5'), 3), ('C44', '1', pin('U42', '4'), 4), ('C44', '2', pin('U42', '6'), 2)]
W = {'BS': 3., 'DH': 1.5, 'DL': 1.2, 'GH': 2., 'GL': 1.5, 'BA': 1.5, 'BB': 1.5, 'BC': 1.5, 'BN': 1.2, 'NR': 1.5, 'M4': 1.0, 'SW': .6}
def dist(a, b):
    x, y = abs(a[0] - b[0]), abs(a[1] - b[1]); return max(x, y) + .414 * min(x, y) + (.9 if a[2] != b[2] else 0)
def mst(p):
    if len(p) < 2: return 0
    done, rest, L = [p[0]], list(p[1:]), 0
    best = [dist(p[0], q) for q in rest]
    while rest:
        i = min(range(len(rest)), key=best.__getitem__); L += best.pop(i); q = rest.pop(i); best = [min(b, dist(q, r)) for b, r in zip(best, rest)]
    return L
if __name__ == '__main__':
    T = float(sys.argv[1]) if len(sys.argv) > 1 else 60; random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1); f = HERE + '/small.json'
    P = {r: tuple(p) for r, p in json.load(open(f)).items()} if os.path.exists(f) else {}
    for r in SMALL: P.setdefault(r, (random.uniform(-16, -1), random.uniform(-4, 4), random.choice((0, 90, 180, 270)), 'F' if r in TOP else 'B'))
    PN = {r: [(k, n) for k, n in d.PARTS[r]['pins'].items() if n and n not in ('GND', '3V3', 'V10', 'VBAT')] for r in SMALL}; users = {}
    for r in SMALL:
        for k, n in PN[r]: users.setdefault(n, []).append((r, k))
    pos = {}; RC = {}
    def setp(r, p): P[r] = p; RC[r] = rect(r, p); pos[r] = {q[0]: (q[1], q[2], p[3]) for q in pads(r, p)}
    for r in SMALL: setp(r, P[r])
    SP = {r: [(k, t, w) for a, k, t, w in SPRING if a == r] for r in SMALL}
    def bad(r):
        a, s = RC[r], P[r][3]; b = sum(ov(a, c) for c in CHIP[s]) * 1.5
        b += max(0, a[3] - 4.76) * 3 + max(0, -4.76 - a[1]) * 3 + max(0, -17.0 - a[0]) * 3 + max(0, a[2] - .15) * 3
        for q in SMALL:
            if P[q][3] == s:
                for sg, o in IM:
                    if q == r and sg == 1 and o == 0: continue
                    b += ov(a, img(RC[q], sg, o)) if (sg, o) != (1, 0) or q != r else 0
        return b
    def length(ns): return sum(W.get(n[:2], 1.) * mst(NETS.get(n, []) + [pos[r][k] for r, k in users.get(n, [])]) for n in ns)
    def spring(r): return sum(w * dist(pos[r][k], t) for k, t, w in SP[r])
    t0 = time.time(); allnets = set(users); cur = None; n = acc = 0; LAM = 25.
    def total(): return length(allnets) + sum(map(spring, SMALL)), sum(map(bad, SMALL)) / 2
    print('start', total()); hot = 3.0 if '-w' not in sys.argv else .5
    while time.time() - t0 < T:
        fr = (time.time() - t0) / T; Te = hot * (1 - fr) ** 2 + .02; lam = LAM * (.15 + .85 * fr); n += 1
        a = random.choice(SMALL); m = random.random(); old = {a: P[a]}; u, v, r, s = P[a]
        if m < .55: sg = .15 + 2.5 * (1 - fr); new = {a: (u + random.gauss(0, sg), v + random.gauss(0, sg), r, s)}
        elif m < .7: new = {a: (u, v, random.choice((0, 90, 180, 270)), s)}
        elif m < .8 and a not in TOP | BOT: new = {a: (u, v, r, 'B' if s == 'F' else 'F')}
        elif m < .9:
            b = random.choice(SMALL)
            if b == a or P[b][3] != s and (a in TOP | BOT or b in TOP | BOT): continue
            old[b] = P[b]; new = {a: (*P[b][:2], r, P[b][3]), b: (u, v, P[b][2], s)}
        else: new = {a: (random.uniform(-16.5, -.5), random.uniform(-4.2, 4.2), r, s)}
        ns = {n for q in new for _, n in PN[q]}; e0 = length(ns) + sum(spring(q) + lam * bad(q) for q in new)
        for q, p in new.items(): setp(q, (round(p[0] / .05) * .05, round(p[1] / .05) * .05, p[2], p[3]))
        e1 = length(ns) + sum(spring(q) + lam * bad(q) for q in new)
        if e1 > e0 and random.random() > math.exp(-(e1 - e0) / Te):
            for q, p in old.items(): setp(q, p)
        else: acc += 1
    L, O = total(); print('moves', n, acc, 'length %.1f overlap %.2f' % (L, O)); json.dump({r: [round(P[r][0], 3), round(P[r][1], 3), P[r][2], P[r][3]] for r in SMALL}, open(f, 'w'), indent=0)
