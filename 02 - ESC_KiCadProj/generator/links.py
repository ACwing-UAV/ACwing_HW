"""Search for a set of nets while everything else of the routes stays; used for the lines to the FC connector. usage: links.py <seconds> <seed> <tag> <start routes> [nets, comma separated]
Log and best state in the work folder (<tag>.txt, <tag>.routes); touch <tag>.stop ends it. Afterwards spread.py and full.sh."""
import collections, json, math, os, random, re, sys, time
from work import WORK
import design as d, place as pl, rt
T, sd, tag = float(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; random.seed(sd); t0 = time.time(); log = open(WORK + '/%s.txt' % tag, 'a'); f = WORK + '/%s.routes' % tag
def say(*a): print('%.0f s' % (time.time() - t0), *a, file=log, flush=True)
R = json.load(open(f if os.path.exists(f) else sys.argv[4])); pos = json.load(open(pl.HERE + '/placement.json')); FREE = set(sys.argv[5].split(','))
def run(R, start, free, it, **e): return rt.solve(pos, start={n: start[n] for n in free if start.get(n)}, it=it, fixed={n: q for n, q in R.items() if n not in free}, work=WORK + '/w_' + tag, env={'ROUTER_TIDY': '0', **e})
def show(q): return sorted({(h[0], h[1], round(h[2], 1), round(h[3], 1)) for h in q['hot']})[::3][:10], sorted({z[:48] for z in q['log'].split('\n') if z[:4] == 'FAIL'})[:4]
best = run(R, R, FREE, 0); say('start', best['score'], collections.Counter(h[0] for h in best['hot']).most_common(12)); i = 0
while best['score'] and time.time() - t0 < T and not os.path.exists(WORK + '/%s.stop' % tag):
    i += 1; hot = {h[0] for h in best['hot']} | {z.split()[1] for z in best['log'].split('\n') if z[:4] == 'FAIL'}; free = set(FREE); c = random.choice(best['hot'])[2:] if best['hot'] else None
    if c and i % 3 and i > 3:
        r = random.choice((.6, 1., 1.6)); near = [n for n, z in R.items() if n not in free and n not in ('GND', 'VBAT') and any(math.dist(q[j:j + 2], c) < r for q in z for j in range(1, len(q), 2))]; free |= set(random.sample(near, min(len(near), random.choice((1, 2, 4)))))
    drop = {n for n in hot & free if random.random() < .7} | set(random.sample(sorted(FREE), random.choice((0, 1, 3)))); drop = FREE if i % 12 == 0 else drop
    q = run(R, {n: z for n, z in R.items() if n not in drop}, free, 45, ROUTER_SEED=str(sd * 1000 + i), ROUTER_PRES0=random.choice(('.3', '.6', '1.5')), ROUTER_GROW=random.choice(('1.08', '1.15', '1.25')), ROUTER_HIST=random.choice(('.2', '.5', '1')), ROUTER_PMAX=random.choice(('12', '30')))
    if i % 20 == 0: say('tries', i, 'best', best['score'])
    if q['score'] <= best['score']:
        if q['score'] < best['score']: say('try', i, best['score'], '->', q['score'], *show(q), 'free', sorted(free - FREE))
        best = q; R.update({n: q['routes'].get(n, []) for n in free}); json.dump(R, open(f, 'w'), separators=(',', ':'))
say('end', best['score'], 'tries', i)
