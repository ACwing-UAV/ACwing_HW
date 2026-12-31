"""Fixed placement, many router seeds from the saved state: seeds.py <work> <seconds>"""
from work import WORK
import json, os, random, sys, time
import rt, place as pl
W = sys.argv[1]; pos = json.load(open(pl.HERE + '/placement.json')); s = json.load(open(W + '/best.routes')); t0 = time.time(); b = rt.solve(pos, False, True, s, 0, work=(WORK + '/try'), env={'ROUTER_TIDY': '0'}); print('start', b['score'], flush=True); i = 0
while time.time() - t0 < float(sys.argv[2]) and b['score']:
    i += 1; near = {h[0] for h in b['hot']}; drop = near | set(random.sample(sorted(s), 3)) if random.random() < .6 else near
    r = rt.solve(pos, False, True, {n: q for n, q in s.items() if n not in drop or n in rt.BUS or n == 'GND'}, 25, work=(WORK + '/try'), env={'ROUTER_TIDY': '0', 'ROUTER_SEED': str(i), 'ROUTER_PRES0': random.choice(('.3', '1', '3')), 'ROUTER_GROW': random.choice(('1.15', '1.35')), 'ROUTER_HIST': random.choice(('.1', '.25', '.6'))})
    if r['score'] <= b['score']:
        if r['score'] < b['score']: print(i, '%.0f s' % (time.time() - t0), r['score'], sorted({h[0] for h in r['hot']}), flush=True)
        b = r; s = r['routes']; json.dump(s, open(W + '/best.routes', 'w'))
print('end', b['score'], i)
