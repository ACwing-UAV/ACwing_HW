"""Small parts of the channel pattern with anneal.c. usage: place3.py <seconds> <seed> [start temperature]    writes small.json, order.json, placement.json"""
from work import WORK
import itertools, math, json, os, subprocess, sys
import design as d, place as pl, place2 as p2
from geom import pads
A = (WORK + '/anneal'); src = pl.HERE + '/anneal.c'
if not os.path.exists(A) or os.path.getmtime(A) < os.path.getmtime(src): subprocess.run(['gcc', '-Ofast', '-march=native', '-o', A, src, '-lm'], check=True, stderr=subprocess.DEVNULL)
PERM = [''.join(p) for p in itertools.permutations('ABC-')]; SKIP = ('GND', '3V3', 'V10', 'VBAT'); WORK = WORK; BOTH = {'C41', 'C42', 'C421', 'C422', 'C423'}
def halves(r, p):
    """The two pads of a chip part or the two pin rows of an array, as boxes."""
    q = pads(r, p); g = [q[:1], q[1:]] if len(q) == 2 else [[z for z in q if z[0] in '1234'], [z for z in q if z[0] in '5678']] if len(q) == 8 else [q, q]
    return tuple(x for a in g for x in (min(z[1] - z[3] / 2 for z in a), min(z[2] - z[4] / 2 for z in a), max(z[1] + z[3] / 2 for z in a), max(z[2] + z[4] / 2 for z in a)))
def run(T, seed, hot=None, start=None, G=pl.G, lamx=3.0, lamp=1.5, vias=None):
    small = start or {}; V = {}                                                       # local nets: (part or chip pins); supplies split into one small net for every pad group with its own via
    def ex(q, c, s, l=.3):                                                          # exit point of a chip pin, 0.3 mm outside the land, and the pad centre
        x, y = q[1] - c[0], q[2] - c[1]; h = q[3] > q[4]; e = (q[3] if h else q[4]) / 2 + l; return (q[1] + math.copysign(e, x) if h else q[1], q[2] if h else q[2] + math.copysign(e, y), s, q[1], q[2])
    pin = lambda r, k: next(ex(q, pl.PAT[r], r == 'U41') for q in pads(r, pl.PAT[r]) if q[0] == k); fix, mem = {}, {}
    split = {('C41', '1'): '3V3_a', ('C42', '1'): '3V3_b', ('C44', '1'): 'V10_a'}; fix['3V3_a'] = [pin('U41', '17')]; fix['3V3_b'] = [pin('U41', '5')]; fix['V10_a'] = [pin('U42', '4')]
    for r in pl.SMALL:
        if r[:2] != 'RN':
            for k, n in d.PARTS[r]['pins'].items(): mem[r, k] = split.get((r, k)) or ('GND_' + r if n == 'GND' else n)
    base = sorted({n for n in mem.values()} | {n for n in pl.NETS if len(pl.NETS[n]) > 1 or n in ('M4', 'TLM', 'CUR', 'VSNS')} | {'GND_RN42', 'BA4', 'BB4', 'BC4', 'BN4', 'M4A', 'M4B', 'M4C'}); idx = {n: i for i, n in enumerate(base)}
    def term(x, y, s):
        r = 'U41' if s == 'B' else 'U42'; k = next((q[0] for q in pads(r, pl.PAT[r]) if abs(q[1] - x) < .01 and abs(q[2] - y) < .01), None); return pin(r, k) if k else (x, y, s == 'B', x, y)
    for n in base: fix.setdefault(n, [term(*z) for z in pl.NETS.get(n, [])][:4])
    always = [n for n in base if n[:4] in ('GND_', '3V3_', 'V10_') or n in ('M4', 'TLM', 'CUR', 'VSNS')]; some = [n for n in base if n not in always and not n.startswith(('DH', 'GH', 'BS', 'SW'))]
    base = [n for n in base if not (n[:2] == 'SW' and 't' in d.VAR)]; idx = {n: i for i, n in enumerate(base)}
    chips = {'F': [pl.rect('U42', pl.image(k, pl.PAT['U42']), .3) for k in (4, 3, 2)], 'B': [pl.rect('U41', pl.image(k, pl.PAT['U41']), .3) for k in (4, 3, 2)]}
    spr = [(pl.SMALL.index(a), [q[0] for q in pads(a, (0, 0, 0, 'F'))].index(k), *t[:2], int(t[2] == 'B'), w) for a, k, t, w in pl.SPRING if a in pl.SMALL]; vs = always + some
    o = ['%g %g %g %g %d %d %d' % (pl.X0, pl.DX, lamx, lamp, len(pl.SMALL) + len(vs), len(base), len(spr))]
    for s in 'FB': o.append('%d ' % len(chips[s]) + ' '.join('%g %g %g %g' % c for c in chips[s]))
    for n in base: o.append('%g %d ' % (pl.W.get(n[:2], 1.), len(fix[n])) + ' '.join('%g %g %d %g %g' % z for z in fix[n]))
    for r in pl.SMALL:
        num = [q[0] for q in pads(r, (0, 0, 0, 'F'))]; perms = PERM if r[:2] == 'RN' else [None]; o.append('%s %d %d %d' % (r, 1 if r in pl.TOP else 2 if r in BOTH else 3, len(num), len(perms)))
        for s in 'FB':
            for a in (0, 90, 180, 270): o.append(' '.join('%g %g %g %g' % ((q[1], q[2]) + (ex(q, (0, 0), 0, .2)[:2] if r[:2] == 'RN' else (q[1], q[2]))) for q in pads(r, (0, 0, a, s))) + ' %g %g %g %g' % pl.rect(r, (0, 0, a, s), G) + ' %g %g %g %g %g %g %g %g' % halves(r, (0, 0, a, s)))
        for p in perms:
            pn = {k: 'GND_RN42' if n == 'GND' else n for k, n in d.array(4, r[-1], p).items()} if p else {int(k): mem[r, k] for k in d.PARTS[r]['pins']}; o.append(' '.join(str(idx.get(pn[int(k)], -1)) for k in num))
        u, v, a, s = small.get(r, (-8.5, 0, 0, 'F' if r in pl.TOP else 'B')); o.append('%g %g %d %d %d' % (u, v, a // 90, s == 'B', PERM.index(d.ORDER[r[-1]]) if r[:2] == 'RN' else 0))
    for n in vs:
        e = .225 + .09; o.append('%s 4 1 %d' % ('v_' + n[:9], 2 if n in always else 1)); o += ['0 0 0 0 %g %g %g %g 0 0 0 0 0 0 0 0' % (-e, -e, e, e)] * 8 + [str(idx[n])] * (2 if n in always else 1); u, v = (vias or {}).get(n, (-8.5, 0)); o.append('%g %g 0 0 0' % (u, v))
    for a in spr: o.append('%d %d %g %g %d %g' % a)
    r = subprocess.run([A, str(T), str(seed)] + ([str(hot)] if hot else []) + (['x'] if os.environ.get('XDEB') else []), input='\n'.join(o) + '\n', capture_output=True, text=True, check=True); sm, od = {}, {}; i = 0
    for l in r.stdout.split('\n'):
        if not l: continue
        n, x, y, a, s, q = l.split()
        if n[:2] == 'v_': V[vs[i]] = (float(x), float(y), int(s) == 3); i += 1; continue
        sm[n] = [float(x), float(y), int(a), 'FB'[int(s)]]; od.update({n[-1]: PERM[int(q)]} if n[:2] == 'RN' else {})
    run.vias = V; t = r.stderr.strip().split('\n'); run.x = [(base[int(a.split()[1])], base[int(a.split()[2])]) + tuple(a.split()[4:]) for a in t[1:]]; return sm, od, t[0]
def spread(V):
    """Vias of the pattern for both channels of the half: [(net, u, v)]"""
    out = []
    for n, (u, v, on) in V.items():
        if on:
            m = {'GND_': 'GND', '3V3_': '3V3', 'V10_': 'V10'}.get(n[:4], n)
            for k in (4, 3): q = pl.image(k, (u, v, 0, 'F')); out.append((m.replace('4', str(k)), round(q[0] / .05) * .05, round(q[1] / .05) * .05))
    return out
if __name__ == '__main__':
    sm, od, txt = run(float(sys.argv[1]), int(sys.argv[2]), *(float(x) for x in sys.argv[3:4])); print(txt, od)
    json.dump(sm, open(pl.HERE + '/small.json', 'w'), indent=0); json.dump(od, open(pl.HERE + '/order.json', 'w')); p2.write(json.load(open(p2.f))); json.dump(run.vias, open(pl.HERE + '/vias.json', 'w'))
