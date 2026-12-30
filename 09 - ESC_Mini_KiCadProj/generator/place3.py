"""Small parts of the channel pattern with anneal.c. usage: place3.py <seconds> <seed> [start temperature]    writes small.json, order.json, placement.json"""
import itertools, json, os, subprocess, sys
import design as d, place as pl, place2 as p2
from geom import pads
A = '/tmp/escm_build/anneal'; src = pl.HERE + '/anneal.c'
if not os.path.exists(A) or os.path.getmtime(A) < os.path.getmtime(src): subprocess.run(['gcc', '-Ofast', '-march=native', '-o', A, src, '-lm'], check=True, stderr=subprocess.DEVNULL)
PERM = [''.join(p) for p in itertools.permutations('ABC-')]; SKIP = ('GND', '3V3', 'V10', 'VBAT'); BOTH = {'C41', 'C42', 'C421', 'C422', 'C423'}
def run(T, seed, hot=None, start=None, G=pl.G, lamx=3.0, lamp=1.5):
    small = start or {}; nets = sorted({n for r in pl.SMALL for n in d.PARTS[r]['pins'].values() if n and n not in SKIP} | {n for n in pl.NETS if len(pl.NETS[n]) > 1 and n not in SKIP}); idx = {n: i for i, n in enumerate(nets)}
    chips = {'F': [pl.rect('U42', pl.image(k, pl.PAT['U42']), .45) for k in (4, 3, 2)], 'B': [pl.rect('U41', pl.image(k, pl.PAT['U41']), .45) for k in (4, 3, 2)]}
    spr = [(pl.SMALL.index(a), [q[0] for q in pads(a, (0, 0, 0, 'F'))].index(k), *t[:2], int(t[2] == 'B'), w) for a, k, t, w in pl.SPRING]
    o = ['%g %g %g %g %d %d %d' % (pl.X0, pl.DX, lamx, lamp, len(pl.SMALL), len(nets), len(spr))]
    for s in 'FB': o.append('%d ' % len(chips[s]) + ' '.join('%g %g %g %g' % c for c in chips[s]))
    for n in nets: f = pl.NETS.get(n, []); f = f[:4]; o.append('%g %d ' % (pl.W.get(n[:2], 1.), len(f)) + ' '.join('%g %g %d' % (x, y, s == 'B') for x, y, s in f))
    for r in pl.SMALL:
        num = [q[0] for q in pads(r, (0, 0, 0, 'F'))]; perms = PERM if r[:2] == 'RN' else [None]; o.append('%s %d %d %d' % (r, 1 if r in pl.TOP else 2 if r in BOTH else 3, len(num), len(perms)))
        for s in 'FB':
            for a in (0, 90, 180, 270): o.append(' '.join('%g %g' % (q[1], q[2]) for q in pads(r, (0, 0, a, s))) + ' %g %g %g %g' % pl.ghost(r, (0, 0, a, s), G))
        for p in perms:
            pn = d.array(4, r[-1], p) if p else {int(k): n for k, n in d.PARTS[r]['pins'].items()}; o.append(' '.join(str(idx.get(pn[int(k)], -1)) for k in num))
        u, v, a, s = small.get(r, (-8.5, 0, 0, 'F' if r in pl.TOP else 'B')); o.append('%g %g %d %d %d' % (u, v, a // 90, s == 'B', PERM.index(d.ORDER[r[-1]]) if r[:2] == 'RN' else 0))
    for a in spr: o.append('%d %d %g %g %d %g' % a)
    r = subprocess.run([A, str(T), str(seed)] + ([str(hot)] if hot else []), input='\n'.join(o) + '\n', capture_output=True, text=True, check=True); sm, od = {}, {}
    for l in r.stdout.split('\n'):
        if l: n, x, y, a, s, q = l.split(); sm[n] = [float(x), float(y), int(a), 'FB'[int(s)]]; od.update({n[-1]: PERM[int(q)]} if n[:2] == 'RN' else {})
    return sm, od, r.stderr.strip()
if __name__ == '__main__':
    sm, od, txt = run(float(sys.argv[1]), int(sys.argv[2]), *(float(x) for x in sys.argv[3:4])); print(txt, od)
    json.dump(sm, open(pl.HERE + '/small.json', 'w'), indent=0); json.dump(od, open(pl.HERE + '/order.json', 'w')); p2.write(json.load(open(p2.f)))
