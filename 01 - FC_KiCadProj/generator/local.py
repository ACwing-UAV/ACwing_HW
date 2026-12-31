"""Finishes placement and routing together: moves one part (and those it pushes out) near a conflict, re-routes only what this touches, keeps improvements.
usage: local.py <work dir> <start placement.json> <seconds> <seed> [cold iterations]   result: <work dir>/best.json, best.routes, best.isl; log.txt"""
import json, math, os, random, shutil, subprocess, sys, time
W, START, SECS, SEED = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4]); COLD = int(sys.argv[5]) if len(sys.argv) > 5 else 60
SRC = os.path.dirname(os.path.abspath(__file__)); G = W + '/g'; os.makedirs(G, exist_ok=True); resume = os.path.exists(W + '/best.routes') and START == 'resume'
for f in os.listdir(SRC):
    if f.endswith(('.py', '.c')): shutil.copy(SRC + '/' + f, G)
if not os.path.lexists(W + '/ACwing.pretty'): os.symlink(SRC + '/../ACwing.pretty', W + '/ACwing.pretty')
if not resume: shutil.copy(START, W + '/best.json')
os.chdir(SRC); sys.argv = ['plan_place.py', '1', str(SEED)]; sys.path.insert(0, SRC)
import plan_place as pp, numpy as np
ENV = dict(os.environ, FCW=W, PROBE='1', HOT=W + '/hot.txt'); log = open(W + '/log.txt', 'a')
FREEZE = set(os.environ.get('FREEZE', 'U1 Q3 F1 FB1 Q1 U2').split())                    # battery path and converters stay as planned
LW = float(os.environ.get('LW', .04))                                         # price of a millimetre of track
def rip():
    """Old routes without one or two that are much longer than the distance of their pads: they look for a new way and push others aside."""
    R = [l.split(' ', 1) for l in open(W + '/best.routes')]; N = int(open(W + '/router.in').readline().split()[0]); P = N * N; x = {}
    for n, r in R:
        if ':' in n: continue
        q = [int(c) for c in r.split()[1:]]; L = sum(math.hypot(a % P % N - b % P % N, a % P // N - b % P // N) for a, b in zip(q, q[1:]) if a >= 0 and b >= 0 and a // P == b // P) * .05
        c = [(i % P % N, i % P // N) for v in pp.UN for z in v['Q'] if z[2] == n for i in [int(round((z[4] + pp.E) / .05)) * N + int(round((z[3] + pp.E) / .05))]]
        if len(c) > 1: x[n] = max(0, L - .05 * (max(a for a, _ in c) - min(a for a, _ in c) + max(b for _, b in c) - min(b for _, b in c))) ** 1.5 + .05
    k = random.choices(list(x), [x[n] for n in x], k=random.choice((1, 1, 2, 4))); open(W + '/init.routes', 'w').write(''.join(a + ' ' + b for a, b in R if a not in k)); return sorted(set(k))
def say(*a): print(*a, file=log, flush=True)
def cc(out, it): subprocess.run(['gcc', '-Ofast', '-march=native', '-DITER=%d' % it, '-o', out, G + '/router.c', '-lm'], check=True)
cc(W + '/cold', COLD); cc(W + '/warm', int(os.environ.get('WARM', 18)))
def route(place, exe, **env):
    shutil.copy(place, G + '/placement.json')
    open(W + '/p.kicad_pcb', 'w').write('(kicad_pcb\n)\n'); shutil.copy(W + '/' + exe, W + '/router')
    subprocess.run([sys.executable, 'prelayout.py', W + '/p.kicad_pcb'], cwd=G, stdout=open(W + '/pre.log', 'w'), check=True)
    subprocess.run([sys.executable, 'negotiate.py', W + '/p.kicad_pcb'], cwd=G, env=dict(ENV, **env), stdout=subprocess.DEVNULL, check=True)
    t = open(W + '/router.log').read().split('\n')[-2].split(); return int(t[-1]), ' '.join(t[1:-2]), LW * float(t[-5]) + .25 * int(t[-3])
def dump(f):
    pos = {r: [round(u['at'][0] + x, 3), round(u['at'][1] + y, 3), rot % 360, s] for u in pp.UN for r, x, y, rot, s in u['parts']}
    pos |= {'C%d' % (76 + i): [-16.1 - pp.X, -19.75 - pp.X * .5 - (1.2 + pp.X * .2) * i, 0, 'B'] for i in range(3)}; json.dump(pos, open(f, 'w'), indent=0)
def islands(): subprocess.run([sys.executable, 'islands.py'], cwd=G, stdout=open(W + '/isl.log', 'w'), check=True)
t0 = time.time(); (os.path.exists(W + '/best.score') and os.remove(W + '/best.score'))
if resume and os.environ.get('NEWISL'): shutil.copy(W + '/best.json', G + '/placement.json'); islands(); shutil.copy(G + '/islands.json', W + '/best.isl')
if resume: shutil.copy(W + '/best.isl', G + '/islands.json'); score, txt, wire = route(W + '/best.json', 'warm', INIT=W + '/best.routes', HIST=W + '/best.hist', SAVE=W + '/best.routes', HISTOUT=W + '/best.hist')
else:
    shutil.copy(W + '/best.json', G + '/placement.json'); islands(); shutil.copy(G + '/islands.json', W + '/best.isl')
    score, txt, wire = route(W + '/best.json', 'cold', SAVE=W + '/best.routes', HISTOUT=W + '/best.hist')
shutil.copy(W + '/hot.txt', W + '/best.hot'); say('start', score, txt, '%.0f s' % (time.time() - t0)); random.seed(SEED); np.random.seed(SEED); LAM = 400.; tries = 0; same = 0
PEER = os.environ.get('PEER'); time.sleep(5); open(W + '/best.score', 'w').write(str(score))
while time.time() - t0 < SECS :
    if PEER and os.path.exists(PEER + '/best.score') and int(open(PEER + '/best.score').read() or 10 ** 6) + 25 < score:                          # the other chain is clearly ahead: go on from there
        for a in ('json', 'routes', 'hist', 'hot', 'score'): shutil.copy(PEER + '/best.' + a, W + '/best.' + a)
        score = int(open(W + '/best.score').read()); wire = 1e9; say('took the state of the other chain', score)
    for k in pp.HEAT: pp.HEAT[k][:] = 0
    pp.load(W + '/best.json', W + '/best.hot'); mov = [u for u in pp.UN if u['free'] and u['name'] not in FREEZE]; hot = [l.split() for l in open(W + '/best.hot') if l[:4] != 'FAIL']; fail = {l.split()[1] for l in open(W + '/best.hot') if l[:4] == 'FAIL'}; bad = {h[0] for h in hot} | fail
    e0 = pp.energy(LAM); c0 = len(pp.clash()); tries += 1; pp.MU = random.choice((0, 1, 3, 10))
    stuck = [u for u in mov if any(q[2] in fail for q in u['Q'])]
    if stuck and random.random() < .4: u = random.choice(stuck)
    elif hot:
        h = random.choice(hot); x, y = float(h[2]), float(h[3]); near = sorted(mov, key=lambda u: min(math.hypot(x - q[3], y - q[4]) for q in u['Q']) * random.uniform(.5, 1.5) if u['Q'] else 99)
        names = {n.split('#')[0].split(':')[-1].split('.')[0] for n in bad}; tied = [u for u in mov if any(q[2] in bad for q in u['Q']) or any(p[0] in names for p in u['parts'])]
        u = random.choice(near[:7]) if random.random() < .65 or not tied else random.choice(tied)
    else: u = random.choice(mov)
    if random.random() < (.25 if score else 1): u = random.choice([v for v in mov if v['name'] in ('U6', 'U5', 'U12', 'U14', 'R50', 'R20', 'R22')] if random.random() < .3 else mov)
    pp.T = random.choice((1, 3, 8, 20, 50)); old = {id(v): pp.snap(v) for v in mov}; pp.best(u, LAM * random.choice((.003, .03, 1)))
    pp.T = random.choice((0, 0, 4)); ok = False
    for _ in range(4):
        c = [w for w in mov if w is not u and any(s == t and min(a[2], b[2]) - max(a[0], b[0]) > .02 and min(a[3], b[3]) - max(a[1], b[1]) > .02 for v in pp.UN if v is not w and v['name'][0] != 'H' for s, a, _ in v['R'] for t, b, _ in w['R'])]
        if not c: ok = True; break
        for w in sorted(c, key=lambda w: random.random() - len(w['parts'])): pp.best(w, LAM)
    moved = [v['name'] for v in mov if (v['at'], v['k'], v['side']) != (old[id(v)][1], old[id(v)][2], old[id(v)][3])]
    e1 = pp.energy(LAM); ripped = []
    if score == 0 and random.random() < .6:                                      # routes only, all parts stay
        ripped = rip(); moved = ['routes of'] + ripped
        for v in mov: v['parts'], v['at'], v['k'], v['side'], v['R'], v['Q'] = old[id(v)]
        e1 = e0
    if not moved or e1 - e0 > 90 or (c1 := len(pp.clash())) > max(c0, 1): continue
    dump(W + '/try.json'); q, txt, w1 = route(W + '/try.json', 'warm', INIT=W + ('/init.routes' if ripped else '/best.routes'), HIST=random.choice((W + '/best.hist', W + '/none')), SAVE=W + '/try.routes', HISTOUT=W + '/try.hist')
    gain = 30 * (c0 - c1) + score - q - .3 * (e1 - e0) + (wire - w1 if wire < 1e8 else 0) + random.choice((0, 0, 0, 5, 15)) * (score > 40)
    if gain > 0 and (q <= score or score > 12):
        say('%.0f s, try %d: %d -> %d (%s) cost %.0f -> %.0f moved %s' % (time.time() - t0, tries, score, q, txt, e0, e1, ' '.join(moved[:9]))); score = q; wire = w1
        for a in ('json', 'routes', 'hist'): shutil.copy(W + '/try.' + a, W + '/best.' + a)
        shutil.copy(W + '/hot.txt', W + '/best.hot'); open(W + '/best.score', 'w').write(str(score))
say('end', score, 'tries', tries, '%.0f s' % (time.time() - t0))
