"""Common lines and edge strips of the whole board; near a knot a few channel nets may move as well. usage: commons.py <seconds> <seed> <tag>
Start: routes.json split into channel nets, channel stubs of the common lines (state/best.routes) and the rest. Best state: <work>/<tag>.json (locals, rest), log <tag>.txt; touch <work>/<tag>.stop ends it."""
import collections, json, math, os, random, sys, time
from work import WORK
import design as d, place as pl, rt
T, sd, tag = float(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; random.seed(sd); t0 = time.time(); log = open(WORK + '/%s.txt' % tag, 'a'); G = ('GND', '3V3', 'V10', 'CUR', 'VSNS', 'TLM', 'M4')
def say(*a): print('%.0f s' % (time.time() - t0), *a, file=log, flush=True)
pat = json.load(open(pl.HERE + '/state/best.routes')); pos = json.load(open(pl.HERE + '/placement.json')); loc, pre = {}, {}
for n, rows in pat.items():
    for k in (4, 3, 2, 1):
        m = n if n in G and n != 'M4' else 'M%d' % k if n == 'M4' else n[:-1] + str(k) if n[-1] == '4' else 'M%d%s' % (k, n[2])
        for q in rows: a = [pl.image(k, (q[i], q[i + 1], 0, 'F'))[:2] for i in range(1, len(q), 2)]; (pre if n in G else loc).setdefault(m, []).append([q[0]] + [round(z, 4) for z in sum(a, [])])
chan = {(r, k) for r in d.PARTS if r[0] in 'URCT' and len(r) > 2 and any(r == q.replace('4', c, 1) for q in ['U41', 'U42'] + pl.SMALL for c in '4321') for k in d.PARTS[r]['pins']}; NET = lambda x: d.PARTS[x[0]]['pins'].get(x[1])
f = WORK + '/%s.json' % tag; src = f if os.path.exists(f) else sys.argv[4] if len(sys.argv) > 4 else None
if src: o = json.load(open(src)); loc.update(o['loc']); rest = o['rest']
else: rest = json.load(open(pl.HERE + '/state/full6.routes'))
def run(rest, free, it, **e):
    fx = {n: q for n, q in loc.items() if n not in free}
    return rt.solve(pos, start={**rest, **{n: loc[n] for n in free}}, it=it, fixed=fx, pre=pre, ready={x for x in chan if NET(x) not in free}, work=WORK + '/w_' + tag, env={'ROUTER_TIDY': '0', **e})
best = run(rest, (), 0); say('start', best['score']); i = 0; hist = collections.Counter()
while best['score'] and time.time() - t0 < T and not os.path.exists(WORK + '/%s.stop' % tag):
    i += 1; hot = {h[0] for h in best['hot']}; c = random.choice(best['hot'])[2:] if best['hot'] else (0, 0); free = set(); st = dict(rest); mode = i % 4
    if mode and best['hot']:
        R = random.choice((.8, 1.4, 2.2)); near = [n for n, q in loc.items() if min(math.dist(z[j:j + 2], c) for z in q for j in range(1, len(z), 2)) < R or any(len(z) == 5 and min(math.dist((z[1] + (z[3] - z[1]) * t, z[2] + (z[4] - z[2]) * t), c) for t in (.25, .5, .75)) < R for z in q)]
        free = set(random.sample(near, min(len(near), random.choice((1, 2, 4, 7)))))
    drop = hot if random.random() < .7 else {random.choice(sorted(hot))} if hot else set()
    if random.random() < .5: drop = drop | set(random.sample([n for n in rt.PORT if n in rest], random.choice((1, 2, 3))))
    if random.random() < .08: drop = set(rt.PORT) | hot
    st = {n: q for n, q in rest.items() if n not in drop}
    q = run(st, free, 45, ROUTER_SEED=str(sd * 1000 + i), ROUTER_PRES0=random.choice(('.3', '.6', '1.5')), ROUTER_GROW=random.choice(('1.08', '1.15', '1.25')), ROUTER_HIST=random.choice(('.2', '.5', '1')), ROUTER_PMAX=random.choice(('12', '30')))
    hist[q['score'] // 10 * 10] += 1
    if i % 25 == 0: say('tries', i, 'best', best['score'], sorted(hist.items())[:6])
    if q['score'] <= best['score']:
        if q['score'] < best['score']: say('try', i, best['score'], '->', q['score'], sorted({h[0] for h in q['hot']}), 'free', sorted(free))
        best = q; rest = {n: z for n, z in q['routes'].items() if n not in free}; loc.update({n: q['routes'][n] for n in free if n in q['routes']}); json.dump(dict(loc=loc, rest=rest), open(f, 'w'))
say('end', best['score'], 'tries', i)
if best['score'] == 0:
    out = {n: list(q) for n, q in loc.items()}
    for s in (pre, rest):
        for n, q in s.items(): out.setdefault(n, []).extend(q)
    json.dump(out, open(WORK + '/%s.routes' % tag, 'w'), separators=(',', ':'))
