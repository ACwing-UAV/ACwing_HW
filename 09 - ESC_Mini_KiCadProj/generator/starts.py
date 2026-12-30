"""Many starts of the annealer, each judged by a short routing; the best stays in <work>. usage: starts.py <work> <seconds> <first seed> [anneal seconds]"""
import json, os, sys, time
import design as d, place as pl, place2 as p2, place3 as p3, rt
W, T, s0 = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); TA = float(sys.argv[4]) if len(sys.argv) > 4 else 40; os.makedirs(W, exist_ok=True); t0 = time.time(); best = 1e9; log = open(W + '/starts.txt', 'a')
if os.path.exists(W + '/score'): best = float(open(W + '/score').read())
i = s0
while time.time() - t0 < T and not os.path.exists(W + '/stop'):
    par = [(2, 1.5), (3, 1.5), (2, 2.5), (1.2, 1.)][i % 4]; sm, od, txt = p3.run(TA, i, lamx=par[0], lamp=par[1]); d.ORDER.update(od)
    for k in range(1, 5):
        for a in '123': d.PARTS['RN%d%s' % (k, a)]['pins'] = {str(q): n for q, n in d.array(k, a, d.ORDER[a]).items()}
    json.dump(sm, open(pl.HERE + '/small.json', 'w'), indent=0); p2.write(json.load(open(p2.f))); r = rt.solve(json.load(open(pl.HERE + '/placement.json')), True, None, 30, work=W, env={'ROUTER_TIDY': '0'})
    print(i, par, r['score'], 'fails', r['fails'], txt, od, file=log, flush=True)
    if r['score'] < best: best = r['score']; open(W + '/score', 'w').write(str(best)); json.dump(sm, open(W + '/small.json', 'w'), indent=0); json.dump(od, open(W + '/order.json', 'w')); json.dump(r['routes'], open(W + '/best.routes', 'w'))
    i += 1
