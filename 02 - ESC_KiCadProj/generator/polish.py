"""Shorter inner tracks after a search: one net after the other is laid again while all others stay; accepted when it is free of conflicts and cheaper. usage: polish.py <routes in> <routes out> <seconds> <nets, comma separated>
Price per mm: In2 0.9, In3 and In4 (ground there) higher, set by IN3C and IN4C; vias 1.5."""
import json, math, os, sys, time
os.environ.setdefault('IN3C', '2.0'); os.environ.setdefault('IN4C', '2.4')
from work import WORK
import place as pl, rt
f, out, T, nets = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4].split(','); R = json.load(open(f)); pos = json.load(open(pl.HERE + '/placement.json')); t0 = time.time()
P = {0: 1, 1: 1, 2: float(os.environ['IN3C']), 3: float(os.environ['IN4C']), 4: .9}
cost = lambda z: sum(1.5 if len(q) == 3 else math.dist(q[1:3], q[3:5]) * P[q[0]] for q in z)
def lay(free, drop, **e): return rt.solve(pos, start={n: R[n] for n in free if n not in drop}, it=40, fixed={n: z for n, z in R.items() if n not in free}, work=WORK + '/w_polish', env={'ROUTER_TIDY': '0', **e})
again = True; k = 0
while again and time.time() - t0 < T:
    again = False
    for n in nets:
        k += 1; q = lay({n}, {n}, ROUTER_SEED=str(k)); new = q['routes'].get(n, [])
        if q['score'] == 0 and cost(new) < cost(R[n]) - .3 or q['score'] == 0 and n in os.environ.get('FORCE', '').split(',') and again is False: print(n, '%.1f -> %.1f' % (cost(R[n]), cost(new)), flush=True); R[n] = new; again = True; json.dump(R, open(out, 'w'), separators=(',', ':'))
        elif q['score']: print(n, 'conflicts', q['score'], flush=True)
    os.environ['FORCE'] = ''
json.dump(R, open(out, 'w'), separators=(',', ':'))
