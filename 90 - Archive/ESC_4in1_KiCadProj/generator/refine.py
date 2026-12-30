"""Refine placement.json by annealing the small parts: overlap, wire length to pads, planned vias and track ends, distance to the pins they serve. usage: refine.py in.json out.json seed [moves]"""
import json, math, random, sys
F, O, SEED, N = sys.argv[1], sys.argv[2], int(sys.argv[3]), int((sys.argv + ['250000'])[4]); sys.argv = ['place', '1', '1']
import design as d, place as pl, plan
from geom import court, pads
q = json.load(open(F)); random.seed(SEED); T = {2: 3, 3: 2, 4: 1, 1: 4}; PIN = {r: x['pins'] for r, x in d.PARTS.items()}; PL = {'GND', 'VBAT', '3V3', None}; G = .12
ov = lambda a, b: max(0, min(a[2] + G, b[2]) - max(a[0] - G, b[0])) * max(0, min(a[3] + G, b[3]) - max(a[1] - G, b[1])); flip = lambda b: (-b[2], -b[3], -b[0], -b[1])
rel = {}                                                                             # pad offsets of a part for every rotation
def pins(r, p):
    k = (r, p[2], p[3])
    if k not in rel: rel[k] = [(PIN[r].get(n), n, u, v) for n, u, v, *_ in pads(r, [0, 0, p[2], p[3]])]
    return [(m, n, u + p[0], v + p[1]) for m, n, u, v in rel[k]]
for k in (2, 4):
    sh = ['R7', 'R8', 'C8'] if k == 4 else []; tw = lambda r: r if r in sh else r[0] + str(T[k]) + r[2:]; mv = list(pl.SMALL[k]) + sh; tws = {tw(r) for r in mv}; ob = {}
    for s in 'TB': b = [court(a, p) for a, p in q.items() if (p[3] == s or a[0] == 'H') and a not in mv and a not in tws] + pl.KEEP[s]; ob[s] = b + [flip(c) for c in b]
    fix = {}; at = {}
    for a, p in q.items():
        for m, n, u, v in pins(a, p):
            at[a, n] = (u, v)
            if m not in PL and a not in mv and a not in tws and (a, n) not in plan.READY: fix.setdefault(m, []).append((u, v))
    for m, u, v in plan.VIAS + plan.ENDS:
        if m not in PL and not (m[0] == 'M' and abs(v) > 14): fix.setdefault(m, []).append((u, v))
    st = {r: list(q[r]) for r in mv}; bx = {r: court(r, st[r]) for r in mv}; pn = {r: pins(r, st[r]) for r in mv}; users = {}
    for r in mv:
        for m, *_ in pn[r]:
            if m not in PL: users.setdefault(m, set()).add(r)
    def cost(r, p, c, w):
        e = sum(ov(c, o) for o in ob[p[3]])
        for x in mv:
            if st[x][3] != p[3]: continue
            if x != r: e += ov(c, bx[x])
            if not (r in sh and x in sh): e += ov(c, flip(bx[x] if x != r else c))
        L = 0
        for m in {a[0] for a in w} - PL:
            t = fix.get(m, []) + [(a[2], a[3]) for x in users[m] for a in (pn[x] if x != r else w) if a[0] == m]
            if len(t) > 1: L += max(a for a, _ in t) - min(a for a, _ in t) + max(b for _, b in t) - min(b for _, b in t)
        if r in pl.ANCHOR: n, a, b, g = pl.ANCHOR[r]; z = at[a, b]; L += g * [math.dist(z, (y[2], y[3])) for y in w if y[1] == n][0]
        return 30 * e + .35 * L, e
    tot = lambda: (sum(cost(r, st[r], bx[r], pn[r])[1] for r in mv), sum(cost(r, st[r], bx[r], pn[r])[0] for r in mv)); a0 = tot()
    for i in range(N):
        t = 1.0 * (1 - i / N) ** 2 + .004; r = random.choice(mv); p = list(st[r]); m = random.random(); x = None
        if m < .72: g = random.choice((.08, .3, 1.0)); p[0] += random.gauss(0, g); p[1] += random.gauss(0, g)
        elif m < .86: p[2] = (p[2] + random.choice((90, 180, 270))) % 360
        else:
            x = random.choice(mv)
            if x == r or st[x][3] != p[3]: continue
        if x:                                                                       # swap two parts
            y = list(st[x]); p2 = [y[0], y[1], p[2], p[3]]; y2 = [p[0], p[1], y[2], y[3]]; old = (st[r], bx[r], pn[r], st[x], bx[x], pn[x]); a = cost(r, *old[:3])[0] + cost(x, *old[3:])[0]
            st[r], bx[r], pn[r] = p2, court(r, p2), pins(r, p2); st[x], bx[x], pn[x] = y2, court(x, y2), pins(x, y2); b = cost(r, st[r], bx[r], pn[r])[0] + cost(x, st[x], bx[x], pn[x])[0]
            if not (b < a or random.random() < math.exp((a - b) / t)): st[r], bx[r], pn[r], st[x], bx[x], pn[x] = old
            continue
        p = [round(p[0] * 20) / 20, round(p[1] * 20) / 20, p[2], p[3]]; c = court(r, p); w = pins(r, p); a = cost(r, st[r], bx[r], pn[r])[0]; b = cost(r, p, c, w)[0]
        if b < a or random.random() < math.exp((a - b) / t): st[r], bx[r], pn[r] = p, c, w
    print(k, 'overlap %.4f cost %.1f -> overlap %.4f cost %.1f' % (*a0, *tot()))
    for r in mv:
        q[r] = st[r]
        if r not in sh: a = st[r]; q[tw(r)] = [round(-a[0], 3), round(-a[1], 3), (a[2] + 180) % 360, a[3]]
json.dump(q, open(O, 'w'), indent=0)
