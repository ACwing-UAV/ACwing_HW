"""One variant of the layout study: VAR=... study.py <seconds> <seed> <work dir>"""
import json, sys, os
import design as d, place as pl, place2 as p2, place3 as p3, rt
W = sys.argv[3]; os.makedirs(W, exist_ok=True); sm, od, t = p3.run(float(sys.argv[1]), int(sys.argv[2]), hot=3, lamx=2, lamp=1.5); d.ORDER.update(od)
for k in range(1, 5):
    for a in '123': d.PARTS['RN%d%s' % (k, a)]['pins'] = {str(q): n for q, n in d.array(k, a, d.ORDER[a]).items()}
pos = {r: q for r, q in json.load(open(pl.HERE + '/placement.json')).items() if r in d.PARTS}
for r, p in {**pl.PAT, **sm}.items():
    for k in (4, 3, 2, 1): pos[r.replace('4', str(k), 1)] = pl.image(k, p)
r = rt.solve(pos, False, True, None, 60, work=W, env={'ROUTER_TIDY': '0'}); print(repr(d.VAR), sys.argv[2], 'score', r['score'], 'fails', r['fails'], t[:110], flush=True)
json.dump(sm, open(W + '/small.json', 'w'), indent=0); json.dump(od, open(W + '/order.json', 'w')); json.dump(r['routes'], open(W + '/best.routes', 'w'))
