"""Pattern routes to the whole board: copies channel 4 to the others, then lays the common lines and the edge strips. usage: assemble.py <pattern work dir> [iterations] [routes to start from]
Writes routes.json (all signal copper) and prints what is left."""
from work import WORK
import collections, json, os, sys, time
import design as d, place as pl, rt
W = sys.argv[1]; IT = int(sys.argv[2]) if len(sys.argv) > 2 else 60; G = ('GND', '3V3', 'V10', 'CUR', 'VSNS', 'TLM', 'M4'); pat = json.load(open(W + '/best.routes')); pos = json.load(open(pl.HERE + '/placement.json')); fixed, pre = {}, {}
for n, rows in pat.items():
    for k in (4, 3, 2, 1):
        m = n if n in G and n != 'M4' else 'M%d' % k if n == 'M4' else n[:-1] + str(k) if n[-1] == '4' else 'M%d%s' % (k, n[2])
        for q in rows: a = [pl.image(k, (q[i], q[i + 1], 0, 'F'))[:2] for i in range(1, len(q), 2)]; (pre if n in G else fixed).setdefault(m, []).append([q[0]] + [round(z, 4) for z in sum(a, [])])
ready = {(r, k) for r in d.PARTS if r[0] in 'URCT' and len(r) > 2 and any(r == q.replace('4', c, 1) for q in ['U41', 'U42'] + pl.SMALL for c in '4321') for k in d.PARTS[r]['pins']}
t = time.time(); r, st = None, json.load(open(sys.argv[3])) if len(sys.argv) > 3 else None
import random
random.seed(int(os.environ.get('SEED', 5))); T0 = time.time()
for sd in range(int(os.environ.get('SEED', 1)), 999):                                                           # first from nothing, then the best state without the nets in conflict and a few others
    if time.time() - T0 > float(os.environ.get('SECS', 520)): break
    q = rt.solve(pos, start=st, it=IT, env={'ROUTER_GROW': ('1.05', '1.1', '1.2')[sd % 3], 'ROUTER_PMAX': ('12', '30')[sd % 2], 'ROUTER_TIDY': '0', 'ROUTER_SEED': str(sd), 'ROUTER_PRES0': ('.3', '.6', '1.5')[sd % 3], 'ROUTER_HIST': ('.4', '.8', '1.5', '.2')[sd % 4]}, fixed=fixed, pre=pre, ready=ready, work=(WORK + '/full'))
    if r is None or q['score'] <= r['score']: r = q; print(sd, q['cells'], q['fails'], sorted({h[0] for h in q['hot']}), flush=True); json.dump(r['routes'], open((WORK + '/full.routes'), 'w'))
    near = {h[0] for h in r['hot']}; oth = [n for n in r['routes'] if n not in near and n not in ('GND', 'VBAT')]; near |= set(random.sample(oth, min(len(oth), sd % 4))); st = {n: z for n, z in r['routes'].items() if n not in near} if sd % 3 else {n: z for n, z in r['routes'].items() if n not in rt.PORT}
    if r['score'] == 0: break
print('score', r['score'], 'cells', r['cells'], 'fails', r['fails'], '%.0f s' % (time.time() - t)); print(collections.Counter(h[0] for h in r['hot']).most_common(20)); print(collections.Counter((h[1], round(h[2]), round(h[3])) for h in r['hot']).most_common(16)); print(sorted({x[:60] for x in r['log'].split('\n') if x[:4] == 'FAIL'})[:20])
json.dump(r['routes'], open((WORK + '/full.routes'), 'w')); out = {n: list(q) for n, q in fixed.items()}
for s in (pre, r['routes']):
    for n, q in s.items(): out.setdefault(n, []).extend(q)
json.dump(out, open(pl.HERE + '/routes.json', 'w'), separators=(',', ':'))
