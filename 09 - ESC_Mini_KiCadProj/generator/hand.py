"""Hand moves on the best pattern, judged by the router. usage: hand.py <work with best> <new work> '{"R43": [u, v, rot, side], ...}'"""
import json, os, sys, shutil
W0, W1 = sys.argv[1:3]; mv = json.loads(sys.argv[3]); os.makedirs(W1, exist_ok=True); shutil.copy(W0 + '/order.json', W1); st = json.load(open(W0 + '/best.routes')); sys.argv = ['x', '0', '1', W1]
json.dump({**json.load(open(W0 + '/small.json')), **mv}, open(W1 + '/small.json', 'w'), indent=0)
import local as L
print('clash', {r: round(L.clash(L.small, r), 3) for r in L.small if L.clash(L.small, r) > 1e-3}); skip = L.touched(list(mv)); s = {n: q for n, q in st.items() if n not in skip or n in ('GND', '3V3', 'V10', 'CUR', 'VSNS', 'TLM', 'M4')}; b = None
for it, p, sd in ((20, '1', 1), (30, '.6', 2), (30, '2', 3), (30, '1', 4)):
    r = L.run(L.small, s, it, ROUTER_PRES0=p, ROUTER_SEED=str(sd)); print(it, p, r['score'], r['fails'], flush=True)
    if b is None or r['score'] < b['score']: b = r; s = r['routes']
    if b['score'] == 0: break
import collections; print(collections.Counter((h[0], h[1], round(h[2]), round(h[3])) for h in b['hot']).most_common(8)); json.dump(b['routes'], open(W1 + '/best.routes', 'w'))
