"""Placement of the edge strips by annealing: regulators (left, back), battery divider, current amplifier (right, back), test pads. usage: place2.py [seconds] [seed]; keeps strips.json, writes placement.json with everything"""
import json, math, os, random, sys, time
import design as d, place as pl
from geom import pads
HERE = pl.HERE; f = HERE + '/strips.json'; G = pl.G
L, RR = 'LB', 'RB'                                                                  # regions: left back, right back, left top
SETS = {'LB': ['U2', 'L1', 'D2', 'C81', 'C82', 'C83', 'C84', 'R81', 'R82', 'U3', 'L2', 'D3', 'C85', 'C86', 'C87', 'R85', 'R86'], 'LT': ['C4', 'R91', 'R92', 'C91', 'D1', 'TP1', 'TP2', 'TP3']}
SIDE = {'LB': 'B', 'RB': 'B', 'LT': 'F'}; WHERE = {r: s for s, q in SETS.items() for r in q}; ALL = list(WHERE)
FIXED = {'R1': pl.FIX['R1'], 'R2': pl.FIX['R2'], 'J1': pl.FIX['J1'], 'U1': pl.FIX['U1'], **{r: pl.FIX[r] for r in ('R3', 'R4', 'R5', 'R6')}}
PAIR = [('U2.5', 'C81.1', 5), ('U2.2', 'C81.2', 2), ('D2.2', 'C81.2', 4), ('U3.5', 'C85.1', 5), ('U3.2', 'C85.2', 2), ('D3.2', 'C85.2', 4), ('L1.2', 'C83.1', 2), ('L1.2', 'C84.1', 1.5), ('L2.2', 'C87.1', 2), ('D2.2', 'C83.2', .7), ('D3.2', 'C87.2', .7),
        ('U2.3', 'R81.2', 1.5), ('U3.3', 'R85.2', 1.5), ('U2.3', 'R82.1', 2), ('U3.3', 'R86.1', 2)]
NET = {n: [] for n in ('SW_G', 'SW_3', 'CB_G', 'CB_3', 'SNS_P', 'SNS_N', 'CUR_AMP', 'VSNS')}
WN = {'SW_G': 2, 'SW_3': 2, 'CB_G': 1.5, 'CB_3': 1.5}
for r in ALL:
    for k, n in d.PARTS[r]['pins'].items():
        if n in NET: NET[n].append((r, k))

TARGET = {'L1': (-20, 12), 'U2': (-19, 7), 'L2': (-20, -4), 'TP1': (-20, -1), 'TP2': (-20, -1), 'TP3': (-20, -1)}
def keepout(a, s):
    x0, y0, x1, y1 = a; b = 0
    lo, hi = (-22.5, -17.1) if s[0] == 'L' else (18.75, 22.5); b += max(0, lo - x0) * 4 + max(0, x1 - hi) * 4
    for x, y in ((x0, y0), (x0, y1), (x1, y0), (x1, y1)):
        b += max(0, abs(x) + abs(y) - 37.4) * 3
        for hx in (-15.25, 15.25):
            for hy in (-15.25, 15.25): b += max(0, 3.45 - math.hypot(x - hx, y - hy)) * 3
    b += max(0, abs(y0) - 14.9) * 4 + max(0, abs(y1) - 14.9) * 4
    if s == 'RB': b += max(0, y1 + 6.4) * 4
    return b
def write(P):
    out = {r: list(p) for r, p in pl.FIX.items()}; out.update({r: list(p) for r, p in P.items()})
    small = json.load(open(HERE + '/small.json')); out.update({'C1': [21.7, 13.0, 90, 'F'], 'FID1': [-20.2, 15.9, 0, 'F'], 'FID2': [19.6, -17.1, 0, 'F'], 'FID3': [-20.2, -15.9, 0, 'B'], 'FID4': [19.6, 17.1, 0, 'B']})
    for r, p in {**pl.PAT, **small}.items():
        for k in (4, 3, 2, 1): out[r.replace('4', str(k), 1)] = pl.image(k, p)
    assert set(out) == set(d.PARTS), (set(d.PARTS) ^ set(out)); json.dump(out, open(HERE + '/placement.json', 'w'), indent=0)
if __name__ == '__main__':
    if sys.argv[1:] == ['0']: write(json.load(open(f))); sys.exit()
    T = float(sys.argv[1]) if len(sys.argv) > 1 else 60; random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    P = {r: tuple(p) for r, p in json.load(open(f)).items()} if os.path.exists(f) else {}; RC, PIN = {}, {}
    for r in ALL:
        s = WHERE[r]; P.setdefault(r, (random.uniform(-21.5, -18) if s[0] == 'L' else random.uniform(18.5, 21.5), random.uniform(-8, 8), random.choice((0, 90, 180, 270)), SIDE[s]))
    def rect(r, p):
        q = pl.rect(r, p, .22)
        if r in ('U1', 'U2', 'U3', 'D1', 'D2', 'D3'):                                 # bodies wider than the pads
            w, h = {'U1': (4.4, 3.0), 'D1': (4.6, 3.8), 'D2': (2.8, 1.8), 'D3': (2.8, 1.8)}.get(r, (1.7, 3.0))
            if round(p[2]) % 180 == 90: w, h = h, w
            q = (min(q[0], p[0] - w / 2 - .1), min(q[1], p[1] - h / 2 - .1), max(q[2], p[0] + w / 2 + .1), max(q[3], p[1] + h / 2 + .1))
        return q
    def setp(r, p):
        P[r] = p; RC[r] = rect(r, p)
        for q in pads(r, p): PIN[r + '.' + q[0]] = (q[1], q[2], p[3])
    for r in ALL: setp(r, P[r])
    for r in FIXED:
        for q in pads(r, FIXED[r]): PIN[r + '.' + q[0]] = (q[1], q[2], FIXED[r][3])
    OB = [(FIXED[r][3], pl.rect(r, FIXED[r], .25)) for r in FIXED]
    def bad(r):
        a, s = RC[r], P[r][3]; return 2 * keepout(a, WHERE[r]) + sum(pl.ov(a, o) for z, o in OB if z == s) + sum(pl.ov(a, RC[q]) for q in ALL if q != r and P[q][3] == s)
    def cost(): 
        e = sum(w * pl.dist(PIN[a], PIN[b]) for a, b, w in PAIR) + sum(WN.get(n, 1) * pl.mst([PIN['%s.%s' % x] for x in q]) for n, q in NET.items())
        return e + sum((1.5 if r in ('L1', 'U2') else .3) * math.dist(P[r][:2], t) for r, t in TARGET.items())
    t0 = time.time(); n = 0; print('start', cost(), sum(map(bad, ALL))); e0 = cost() + 8 * sum(map(bad, ALL)); lam0 = None
    while time.time() - t0 < T:
        fr = (time.time() - t0) / T; Te = 4 * (1 - fr) ** 2 + .02; lam = 3 + 27 * fr; n += 1; a = random.choice(ALL); u, v, r, s = P[a]; m = random.random(); old = {a: P[a]}
        if m < .6: sg = .15 + 3 * (1 - fr); new = {a: (u + random.gauss(0, sg), v + random.gauss(0, sg), r, s)}
        elif m < .75: new = {a: (u, v, random.choice((0, 90, 180, 270)), s)}
        elif m < .9:
            b = random.choice(SETS[WHERE[a]])
            if b == a: continue
            old[b] = P[b]; new = {a: (*P[b][:2], r, s), b: (u, v, P[b][2], s)}
        else: new = {a: (u, random.uniform(-14, 14), r, s)}
        c0 = cost() + lam * sum(map(bad, new))
        for q, p in new.items(): setp(q, (round(p[0] / .05) * .05, round(p[1] / .05) * .05, p[2], p[3]))
        c1 = cost() + lam * sum(map(bad, new))
        if c1 > c0 and random.random() > math.exp(-(c1 - c0) / Te):
            for q, p in old.items(): setp(q, p)
    print('moves', n, 'length %.1f overlap %.2f' % (cost(), sum(map(bad, ALL)) / 2), [r for r in ALL if bad(r) > .02])
    json.dump({r: [round(P[r][0], 3), round(P[r][1], 3), P[r][2], P[r][3]] for r in ALL}, open(f, 'w'), indent=0)
    write(P)
