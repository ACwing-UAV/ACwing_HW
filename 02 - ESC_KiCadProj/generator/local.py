"""Placement and routing together on the pattern half: moves small parts near a conflict, routes again only what this touches, keeps improvements.
usage: local.py <seconds> <seed> [work dir]      state: small.json (placement), <work>/best.routes; log.txt"""
from work import WORK
import json, math, os, random, sys, time
import design as d, place as pl, rt
SECS, SEED = float(sys.argv[1]), int(sys.argv[2]); W = sys.argv[3] if len(sys.argv) > 3 else (WORK + '/loc'); os.makedirs(W, exist_ok=True); random.seed(SEED)
HERE = pl.HERE; log = open(W + '/log.txt', 'a'); GAP = float(os.environ.get('GAP', .12))
def say(*a): print(*a, file=log, flush=True)
base = {r: list(p) for r, p in json.load(open(HERE + '/placement.json')).items()}; small = {r: tuple(p) for r, p in json.load(open(W + '/small.json' if os.path.exists(W + '/small.json') else HERE + '/small.json')).items()}
def full(sm):
    out = dict(base)
    for r, p in {**pl.PAT, **sm}.items():
        for k in (4, 3, 2, 1): out[r.replace('4', str(k), 1)] = pl.image(k, p)
    return out
CH = {s: [pl.rect('U42' if s == 'F' else 'U41', pl.image(k, pl.PAT['U42' if s == 'F' else 'U41']), GAP + .05) for k in (4, 3, 2, 1)] for s in 'FB'}
CH['F'] += [pl.rect(r, base[r], GAP) for r in base if base[r][3] == 'F' and r[0] not in 'HF' and (base[r][0] < -17 and r not in small)]; CH['B'] += [pl.rect(r, base[r], GAP) for r in base if base[r][3] == 'B' and r[0] not in 'HF' and base[r][0] < -17]
def clash(sm, r):
    a, s = pl.rect(r, sm[r], GAP), sm[r][3]; b = sum(pl.ov(a, c) for c in CH[s]) + max(0, a[3] - 4.74 - GAP + .13) + max(0, -4.74 - a[1] - GAP + .13) + max(0, -17.05 - GAP - a[0]) + max(0, a[2] - .05 - GAP)
    for q in sm:
        if sm[q][3] == s:
            c = pl.rect(q, sm[q], GAP)
            for sg, o in pl.IM:
                if q == r and sg == 1 and o == 0: continue
                b += pl.ov(a, pl.img(c, sg, o))
    return b
NETS = {r: {n for n in d.PARTS[r]['pins'].values() if n} for r in small}
def touched(rs):
    n = {x for r in rs for x in NETS[r]}; return {x for x in n}
def wire(sm): return sum(pl.W.get(n[:2], 1.) * pl.mst(pl.NETS.get(n, []) + [(q[1], q[2], sm[r][3]) for r in sm for q in pl.pads(r, sm[r]) if d.PARTS[r]['pins'].get(q[0]) == n]) for n in ALLN) + sum(w * pl.dist(next((q[1], q[2], sm[a][3]) for q in pl.pads(a, sm[a]) if q[0] == k), t) for a, k, t, w in pl.SPRING)
ALLN = {n for r in small for n in NETS[r] if n not in ('GND', 'VBAT', '3V3', 'V10')}
def order(o):
    d.ORDER.update(o)
    for k in range(1, 5):
        for a in '123': d.PARTS['RN%d%s' % (k, a)]['pins'] = {str(q): n for q, n in d.array(k, a, d.ORDER[a]).items()}
if os.path.exists(W + '/order.json'): order(json.load(open(W + '/order.json')))
def run(sm, start, it, **e): return rt.solve(full(sm), False, True, start, it, work=W, env={'ROUTER_TIDY': '0', **e})
t0 = time.time()
if SECS == 0: best = dict(score=0, cells=0, fails=0, hot=[], routes={})                       # imported by hand.py
elif os.path.exists(W + '/best.routes'): best = min((run(small, json.load(open(W + '/best.routes')), 14 if p != '4' else 1, ROUTER_PRES0=p) for p in ('.6', '1.5', '4')), key=lambda r: r['score'])
else: best = run(small, None, 60)
L = wire(small); say('start', best['score'], 'cells', best['cells'], 'fails', best['fails'], 'wire %.0f' % L); tries = 0; cur = best; keep = (dict(small), dict(d.ORDER), L)
while time.time() - t0 < SECS and best['score'] > 0 and not os.path.exists(W + '/stop'):                 # touch <work>/stop ends the run
    sm = dict(small); fr = (time.time() - t0) / SECS
    if cur['hot'] and random.random() < .85:
        n, l, x, y = random.choice(cur['hot']); q = [(x, y), (2 * pl.X0 - x, -y)]
        near = sorted(sm, key=lambda r: min(math.dist(sm[r][:2], p) for p in q) * random.uniform(.4, 1.6)); r = random.choice(near[:4]) if random.random() < .7 else random.choice([r for r in sm if n[:-1] in {m[:-1] for m in NETS[r]}] or near[:3])
    else: r = random.choice(list(sm))
    u, v, a, s = sm[r]; m = random.random(); ch = [r]; fixed_side = r in pl.TOP
    if m < .45: sg = random.choice((.1, .25, .6, 1.5)); sm[r] = (u + random.gauss(0, sg), v + random.gauss(0, sg), a, s)
    elif m < .6: sm[r] = (u, v, random.choice((0, 90, 180, 270)), s)
    elif m < .7 and not fixed_side: sm[r] = (u + random.gauss(0, 1), v + random.gauss(0, 1), a, 'B' if s == 'F' else 'F')
    elif m < .85:
        o = random.choice([q for q in sm if q != r and math.dist(sm[q][:2], (u, v)) < 6] or [r])
        if o == r or (sm[o][3] != s and (fixed_side or o in pl.TOP)): continue
        sm[r], sm[o] = (*sm[o][:2], a, sm[o][3]), (u, v, sm[o][2], s); ch.append(o)
    else: sm[r] = (random.uniform(-16.4, -.6), random.uniform(-4.2, 4.2), random.choice((0, 90, 180, 270)), s)
    oldo = dict(d.ORDER); perm = [q for q in ch if q[:2] == 'RN']
    if random.random() < (.5 if perm else .08):
        q = random.choice(perm or ['RN41', 'RN42', 'RN43']); z = list(d.ORDER[q[-1]]); i, j = random.sample(range(4), 2); z[i], z[j] = z[j], z[i]; order({q[-1]: ''.join(z)}); ch += [q] if q not in ch else []
    for _ in range(12):                                                             # push what is in the way
        for q in ch: sm[q] = (round(sm[q][0] / .05) * .05, round(sm[q][1] / .05) * .05, sm[q][2], sm[q][3])
        bad = [q for q in ch if clash(sm, q) > 1e-3]
        if not bad: break
        q = random.choice(bad); b0 = clash(sm, q); p0 = sm[q]; bst = (b0, p0)
        for _ in range(40):
            sg = random.choice((.1, .3, .8)); p = (p0[0] + random.gauss(0, sg), p0[1] + random.gauss(0, sg), random.choice((p0[2], p0[2], (p0[2] + 90) % 360)), p0[3]); sm[q] = p; b = clash(sm, q)
            if b < bst[0]: bst = (b, p)
            if b < 1e-3: break
        sm[q] = bst[1]
        if bst[0] > 1e-3:                                                           # a neighbour has to go
            c = [z for z in sm if z not in ch and sm[z][3] == sm[q][3] and any(pl.ov(pl.rect(q, sm[q], GAP), pl.img(pl.rect(z, sm[z], GAP), *i)) > 1e-3 for i in pl.IM)]
            if c and len(ch) < 5: ch.append(random.choice(c))
    if any(clash(sm, q) > 1e-3 for q in ch): order(oldo); continue
    w1 = wire(sm); tries += 1
    if w1 - L > 15: order(oldo); continue
    skip = touched(ch); st = {n: q for n, q in cur['routes'].items() if n not in skip or n in ('GND', '3V3', 'V10', 'CUR', 'VSNS', 'TLM', 'M4')}
    try:
        new = run(sm, st, 8, ROUTER_PRES0=random.choice(('1', '2.5')), ROUTER_SEED=str(tries))
        if cur['score'] <= new['score'] < cur['score'] + 90:                       # close: a second, longer look
            q = run(sm, new['routes'], 14, ROUTER_PRES0='.8', ROUTER_SEED=str(tries + 1)); new = q if q['score'] < new['score'] else new
    except AssertionError: order(oldo); continue
    if tries % 200 == 0: say('   %d tries, %.0f s, best %d, now %d, last %d' % (tries, time.time() - t0, best['score'], cur['score'], new['score']))
    T = float(os.environ.get('LTEMP', 7)) * (1.2 - fr); gain = cur['score'] - new['score'] - .5 * (w1 - L)
    if gain > T * math.log(random.random() + 1e-9):
        small, cur, L = sm, new, w1
        if new['score'] < best['score']:
            say('%.0f s, try %d: %d (cells %d, fails %d) wire %.0f moved %s' % (time.time() - t0, tries, new['score'], new['cells'], new['fails'], w1, ' '.join(ch)))
            best = new; keep = (dict(small), dict(d.ORDER), L); json.dump({r: list(p) for r, p in small.items()}, open(W + '/small.json', 'w'), indent=0); json.dump(best['routes'], open(W + '/best.routes', 'w')); json.dump(d.ORDER, open(W + '/order.json', 'w'))
    else: order(oldo)
    if cur['score'] > best['score'] + 60: small, o, L = keep; small = dict(small); order(o); cur = best                      # lost: back to the best state
say('end', best['score'], 'tries', tries, '%.0f s' % (time.time() - t0))
