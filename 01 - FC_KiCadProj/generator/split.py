"""Final split of In2 after routing: a 5 V and a 3.3 V tree through the real supply vias, kept wide and clear of foreign vias and inner tracks.
Replaces the first areas of islands.py in the board and in zones.json. usage: split.py <board after negotiate.py>"""
import heapq, json, math, os, re, sys, uuid
import numpy as np
from scipy.ndimage import distance_transform_edt as edt
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import design as d
from size import E, X as SX
from boardfile import *
H = .1; n = round(2 * E / H) + 1; F = np.arange(2 * n - 1) * H / 2 - E; A = F[::2]; X, Y = np.meshgrid(F, F, indexing='ij'); uv = lambda p: (p[0] - 150, 100 - p[1]); W = 1.0; NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0a006')
def seg(a, c): L = (c[0] - a[0]) ** 2 + (c[1] - a[1]) ** 2; t = np.clip(((X - a[0]) * (c[0] - a[0]) + (Y - a[1]) * (c[1] - a[1])) / (L or 1), 0, 1); return np.hypot(X - a[0] - t * (c[0] - a[0]), Y - a[1] - t * (c[1] - a[1]))
base = (np.abs(X) > E - .3) | (np.abs(Y) > E - .3) | ((X < -15.4 - SX) & (Y < -11)) | ((X < -18.8 - SX) & (Y > -3.2) & (Y < 10))
for (r, k), qs in PAD.items():
    for u, v, w, h, ls in qs:
        if r[0] == 'H': base |= np.hypot(X - u, Y - v) < 2.3
        elif len(list(ls)) == 4 and d.PARTS[r]['pins'].get(k) not in ('3V3_D', '+5V'): base |= (np.abs(X - u) < w / 2) & (np.abs(Y - v) < h / 2)
wires = [(uv(a), uv(c), w) for a, c, w, l, m in TR if l == 2]
for a, c, w in wires: base |= seg(a, c) < w / 2 + .1
MOT = [(uv(a), uv(c), w) for a, c, w, l, m in TR if l == 3 and re.fullmatch(r'M[1-8](_MCU)?' if '-m' in sys.argv else r'M[1-8]', m)]      # the short bottom pieces of the motor lines stay over ground
for a, c, w in MOT: base |= seg(a, c) < .3
KEEP = re.compile(r'SD_|IMU[12]_(SCK|MISO|MOSI|CS)|SENS_|M[1-8]$')      # their reference below the bottom should have no border
crit = [(uv(a), uv(c), m) for a, c, w, l, m in TR if l == 3 and KEEP.match(m)]; soft = np.zeros(X.shape); P_ = float(os.environ.get('SPLIT_P', 12)); D_ = float(os.environ.get('SPLIT_D', 1.2))
for a, c, m in crit: soft = np.maximum(soft, P_ * (seg(a, c) < D_))
VS = [(*uv(p), m) for p, m in VI]
def around(v): return slice(max(0, int((v + E) / H * 2) - 8), int((v + E) / H * 2) + 9)
def tree(net, other):
    ob = base.copy()
    for a, b, m in VS:
        if m != net: s = (around(a), around(b)); ob[s] |= np.hypot(X[s] - a, Y[s] - b) < .225
    if other is not None: ob |= other
    D = (edt(~ob) * H / 2)[::2, ::2]; cost = 1 + soft[::2, ::2] + 6 * np.clip(1 - (D - .3) / .8, 0, 1) ** 2; cost[D < .27] = np.inf
    T = {(round((a + E) / H), round((b + E) / H)) for a, b, m in VS if m == net}; left = set(T); lost = []; lines = []
    for t in T: cost[t] = min(cost[t], 7)
    start = min(left, key=lambda c: sum(math.dist(c, q) for q in left)); on = {start}; left.discard(start)
    while left:
        dist = np.full(cost.shape, np.inf); prev = {}; q = []
        for c in on: dist[c] = 0; q.append((0, c))
        heapq.heapify(q); end = None
        while q:
            f, c = heapq.heappop(q)
            if f > dist[c]: continue
            if c in left: end = c; break
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    e = (c[0] + dx, c[1] + dy)
                    if (dx or dy) and 0 <= e[0] < n and 0 <= e[1] < n and cost[e] < 1e9:
                        g = f + math.hypot(dx, dy) * cost[e]
                        if g < dist[e]: dist[e] = g; prev[e] = c; heapq.heappush(q, (g, e))
        if end is None: lost = [(round(float(A[a]), 1), round(float(A[b]), 1)) for a, b in left]; break
        P = [end]
        while P[-1] in prev: P.append(prev[P[-1]])
        on |= set(P); left -= set(P)
        if len(P) > 1: lines.append(LineString([(A[i], A[j]) for i, j in P]))
    print(net, 'vias', len(T), 'not joined', lost); return unary_union(lines)
order = [x for x in sys.argv[2:] if x != '-m'] or ['+5V', '3V3_D']; a = tree(order[0], None); from shapely import contains_xy
b = tree(order[1], contains_xy(a.buffer(.12), X, Y)); room = box(.5 - E, .5 - E, E - .5, E - .5).difference(unary_union([box(-E, -E, -15.4 - SX, -11), box(-E, -3.2, -18.8 - SX, 10)] + [LineString([p, q]).buffer(w / 2 + .45) for p, q, w in wires] + [LineString([p, q]).buffer(.3) for p, q, w in MOT]))
g = {order[0]: a.buffer(W).difference(b.buffer(.45)).intersection(room)}; g[order[1]] = b.buffer(W).difference(g[order[0]].buffer(.2)).intersection(room)
out = []; txt = ''; T = re.sub(r'\n\t\(zone \(net "(3V3_D|\+5V)"\) \(layer "In2.Cu"\)[^\n]*', '', T)
for i, net in enumerate(order):
    s = {'3V3_D': b, '+5V': a}[net] if order[0] == '+5V' else {'3V3_D': a, '+5V': b}[net]; q = g[net].buffer(-.12).buffer(.12).simplify(.02)
    for p in getattr(q, 'geoms', [q]):
        if p.area < .4 or not p.intersects(s): continue
        ring = [(round(x, 3), round(y, 3)) for x, y in list(p.exterior.coords)[:-1]]; out.append((net, 'In2.Cu', 4 - i, ring)); pts = ' '.join('(xy %.3f %.3f)' % (150 + x, 100 - y) for x, y in ring)
        txt += '\n\t(zone (net "%s") (layer "In2.Cu") (uuid "%s") (name "%s In2") (hatch edge 0.5) (priority %d) (connect_pads (clearance 0.15)) (min_thickness 0.2) (fill yes (thermal_gap 0.18) (thermal_bridge_width 0.3) (island_removal_mode 0)) (polygon (pts %s)))' % (net, uuid.uuid5(NS, str(len(out))), net, 4 - i, pts)
Z = [z for z in json.load(open(HERE + '/zones.json')) if z[1] != 'In2.Cu' or z[0] == 'GND'] + out; json.dump(Z, open(HERE + '/zones.json', 'w')); i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
open(sys.argv[1], 'w').write(T[:i] + txt + T[i:]); print('In2 areas', [(z[0], round(Polygon(z[3]).area)) for z in out])

sup = unary_union([Polygon(z[3]) for z in out]).buffer(.25).buffer(-.25).boundary; n_ = {}
for a, c, m in crit:
    x = LineString([a, c]).intersection(sup)
    if not x.is_empty: n_[m] = n_.get(m, 0) + len(getattr(x, 'geoms', [x]))
print('fast bottom tracks over a border:', sum(n_.values()), n_)
