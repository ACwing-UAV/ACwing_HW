"""JLCPCB limits the other checks do not cover, measured on the Gerber files. usage: jlc_check.py <gerber folder>   (PROJECT/99 - Tools/board_audit is used to read them)
same-net spacing below 0.25 mm, pads of different nets, solder mask web, copper round via holes, copper to board edge, copper balance, parts over the edge"""
import collections, json, math, os, sys
G = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', '99 - Tools', 'board_audit')]
import audit, gerber, geom, plan, design as d
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree
edge = unary_union([LineString(a['points']) for g, a in gerber.read(audit.one(G, 'Edge_Cuts')) if a['kind'] == 'line']); O = max(polygonize(edge), key=lambda p: p.area); x0, y0, x1, y1 = O.bounds; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
at = lambda p: (round(p.x - cx, 2), round(p.y - cy, 2)); LAY = ['F_Cu'] + ['In%d_Cu' % i for i in range(1, plan.N_LAYERS - 1)] + ['B_Cu']; OBJ = {l: gerber.read(audit.one(G, l)) for l in LAY}; tot = 0; area = {}
print('same net, spacing below 0.25 mm (JLCPCB lists 0.25)')
for l in LAY:
    gaps, shorts = audit.layer(OBJ[l], (cx, cy)); same = [g for g in gaps if g[1] and g[0] < .2495]; diff = [g for g in gaps if not g[1]]; tot += len(same); slits = 0
    by = collections.defaultdict(list); [by[a['net']].append(g) for g, a in OBJ[l]]; whole = unary_union([g for g, _ in OBJ[l]]); area[l] = whole.intersection(O).area
    for n, q in by.items():
        u = unary_union(q); s = u.buffer(.1245).buffer(-.1245).difference(u.buffer(.002)).buffer(-.02); slits += sum(z.area > .004 for z in getattr(s, 'geoms', [s]))
    print('  %-7s separate pieces %d, smallest %s; slits and notches inside one piece %d | nets: smallest gap %.3f' % (l, len(same), min((round(g[0], 3) for g in same), default='-'), slits, min(g[0] for g in diff)), collections.Counter(g[2][0] for g in same).most_common(4), [(round(g[0], 3), g[2][0], g[3]) for g in same][:int(os.environ.get('SHOW', 0))])
print('  total', tot)
for l in ('F_Cu', 'B_Cu'):
    P = [(g, a) for g, a in OBJ[l] if a['kind'] == 'flash' and a['func'].startswith(('SMDPad', 'HeatsinkPad', 'BGAPad', 'ConnectorPad', 'ComponentPad'))]; t = STRtree([g for g, _ in P]); w = sorted((round(P[i][0].distance(P[j][0]), 3), P[i][1]['pad'], P[j][1]['pad']) for i in range(len(P)) for j in t.query(P[i][0].buffer(.3)) if j > i and P[i][1]['net'] != P[j][1]['net'])
    M = unary_union([g for g, _ in gerber.read(audit.one(G, l[0] + '_Mask'))]); q = list(M.geoms); t = STRtree(q); web = sorted((round(q[i].distance(q[j]), 3), at(q[i].centroid)) for i in range(len(q)) for j in t.query(q[i].buffer(.2)) if j > i)
    print(l, 'pads of different nets: smallest gaps', w[:3], '(limit 0.15) | mask web', web[:2], '(limit 0.10) | mask openings', len(q))
H = gerber.drills(audit.one(G, '-PTH')) + gerber.drills(audit.one(G, '-NPTH')); V = {}
for g, a in OBJ['F_Cu']:
    if a['func'].startswith('ViaPad'): V[tuple(a['points'][0])] = a['net']
DX, DY = audit.shift(gerber.drills(audit.one(G, '-PTH')), [k for k in {(round(a['points'][0][0], 3), round(a['points'][0][1], 3)): 1 for _, a in OBJ['F_Cu'] if a['func'].startswith('ViaPad')}])
H = [(s, x + DX, y + DY) for s, x, y in H]
for l in LAY:
    g = [x for x, _ in OBJ[l]]; n = [a['net'] for _, a in OBJ[l]]; k = [a for _, a in OBJ[l]]; t = STRtree(g); worst = []; tr = []
    for s, x, y in H:
        me = next((n for v, n in V.items() if abs(v[0] - x) + abs(v[1] - y) < .02), '?'); c = Point(x, y)
        for i in t.query(c.buffer(s / 2 + .4)):
            if n[i] != me: e = g[i].distance(c) - s / 2; worst.append((round(e, 3), me, n[i], at(c)))
    print('%-7s copper round holes, from the wall: smallest %s (limit 0.20)' % (l, sorted(worst)[:2]))
print('copper balance (share of the board area):', {l: '%.0f %%' % (100 * a / O.area) for l, a in area.items()}); n = len(LAY)
for i in range(n // 2): a, b = area[LAY[i]], area[LAY[n - 1 - i]]; print('  %s / %s: %.0f %% apart' % (LAY[i], LAY[n - 1 - i], 100 * abs(a - b) / max(a, b)))
pos = json.load(open(HERE + '/placement.json')); B = Polygon(plan.OUTL); over = []
for r, p in pos.items():
    if d.PARTS[r]['fp'] and r[0] != 'H' and not d.PARTS[r]['fp'].startswith('Fid'):
        z = box(*geom.court(r, p)); o = z.difference(B)
        if o.area > .001: over.append((r, round(max(Point(c).distance(B) for c in z.exterior.coords), 2)))
print('courtyards over the board edge:', over)
