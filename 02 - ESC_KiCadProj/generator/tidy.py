"""Re-routes the closed channel pattern with a higher price for In3, so that the common lines find their way: tidy.py <work> <price> [iterations]"""
from work import WORK
import json, os, sys
W = sys.argv[1]; os.environ['IN3'] = sys.argv[2]; os.environ.pop('ROUTER_TIDY', None)
import rt, place as pl
pos = json.load(open(pl.HERE + '/placement.json')); st = json.load(open(W + '/best.routes')); r = rt.solve(pos, False, True, st, int(sys.argv[3]) if len(sys.argv) > 3 else 1, work=(WORK + '/try'), env={'ROUTER_TIDY': '6'})
import math
L = {l: 0 for l in range(4)}
for n, q in r['routes'].items():
    for z in q:
        if len(z) == 5: L[z[0]] += math.dist(z[1:3], z[3:5])
print('score', r['score'], 'length per layer', {k: round(v, 1) for k, v in L.items()}, 'on In3:', {n for n, q in r['routes'].items() if any(len(z) == 5 and z[0] == 2 for z in q)}, 'vias', sum(len(z) == 3 for q in r['routes'].values() for z in q))
if r['score'] == 0: os.makedirs((WORK + '/tidy'), exist_ok=True); json.dump(r['routes'], open((WORK + '/tidy/best.routes'), 'w'))
