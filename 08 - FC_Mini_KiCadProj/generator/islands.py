"""Splits the In2 plane: a 3.3 V tree and a 5 V tree that join their supply vias, ground elsewhere. The nets are taken in turn; a via that a tree cannot
reach stays for the router. usage: islands.py [net order]   output: islands.json"""
import heapq, json, math, os, sys
import numpy as np
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from geom import pads
import design as d
from size import E, X as SX
pos = json.load(open('placement.json'))
H = .25; n = int((E - .5) / H); A = np.arange(-n, n + 1) * H; X, Y = np.meshgrid(A, A, indexing='ij')
V = [(a, b, m) for r, p in pos.items() for k, a, b, w, h, t in pads(r, p) for m in [d.PARTS[r]['pins'].get(k)] if m in ('3V3_D', '+5V') and r != 'U4']; CLR = .225 + .2; W = {'3V3_D': .9, '+5V': .9}; CORE = box(-6.4, -6.4, 6.4, 6.4)                                                              # half width of a tree
hole = np.zeros(X.shape, bool)
for r, p in pos.items():
    if r[0] == 'H': hole |= np.hypot(X - p[0], Y - p[1]) < 3.6
hole |= (X < -15.4 - SX) & (Y < -11)                                                                                                             # quiet corner of the compass
hole |= (X < -18.8 - SX) & (Y > -3.2) & (Y < 10)                                                                                                 # antenna
SRC = {'3V3_D': ('C17', 'L2'), '+5V': ('Q1', 'C15')}                       # room for several vias at the sources
def tree(net, block):
    """Prim-like tree on the grid; cost rises near foreign vias and vanishes on the tree itself."""
    T = [(a, b) for a, b, m in V if m == net]; cost = np.ones(X.shape); w = W[net]
    for a, b, m in V:
        if m != net: q = np.hypot(X - a, Y - b); cost += 2.5 * (q < w + CLR) + 6 * (q < .3 + CLR)
    cost[block | hole] = np.inf; ix = lambda p: (int(round(p[0] / H)) + n, int(round(p[1] / H)) + n); left = {ix(t) for t in T if np.isfinite(cost[ix(t)])}; lost = [t for t in T if not np.isfinite(cost[ix(t)])]
    lines = []; on = set()
    while left:
        if not on: start = min(left, key=lambda c: sum(math.dist(c, q) for q in left)); on = {start}; left.discard(start); lines.append(Point(A[start[0]], A[start[1]])); continue
        D = np.full(X.shape, np.inf); prev = {}; h = []
        for c in on: D[c] = 0; h.append((0, c))
        heapq.heapify(h); end = None
        while h:
            f, c = heapq.heappop(h)
            if f > D[c]: continue
            if c in left: end = c; break
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    e = (c[0] + dx, c[1] + dy)
                    if (dx or dy) and 0 <= e[0] <= 2 * n and 0 <= e[1] <= 2 * n and np.isfinite(cost[e]):
                        g = f + math.hypot(dx, dy) * cost[e]
                        if g < D[e]: D[e] = g; prev[e] = c; heapq.heappush(h, (g, e))
        if end is None: on = set(); continue                                   # the rest becomes another piece, joined by the router
        P = [end]
        while P[-1] in prev: P.append(prev[P[-1]])
        on |= set(P); left -= set(P)
        if len(P) > 1: lines.append(LineString([(A[i], A[j]) for i, j in P]).simplify(.05))
    g = unary_union([l.buffer(w) for l in lines if l.length > 0] + [l.buffer(.45) for l in lines if l.length == 0] + [Point(a, b).buffer(1.7) for r in SRC[net] for k, a, b, *_ in pads(r, pos[r]) if d.PARTS[r]['pins'].get(k) == net]); return g, lost
def rings(g, ban):
    g = g.difference(ban).buffer(-.15).buffer(.15) if ban else g; g = g.intersection(box(.5 - E, .5 - E, E - .5, E - .5)); return [Polygon(p.exterior).simplify(.03) for p in getattr(g, 'geoms', [g]) if p.area > .5]
order = sys.argv[1:] or ['+5V', '3V3_D']; out, ban, block = [], None, np.zeros(X.shape, bool)
from shapely import contains_xy
for i, net in enumerate(order):
    if net == '3V3_D': V += [(float(a), float(b), net) for a in (-6, -2, 2, 6) for b in (-6, 0, 6)]
    g, lost = tree(net, block)
    if net == '3V3_D': g = g.union(CORE)
    R = rings(g, ban); out += [(net, 4 - i, [(round(a, 3), round(b, 3)) for a, b in list(p.exterior.coords)[:-1]]) for p in R]
    ban = unary_union([p.buffer(.25) for p in R] + ([ban] if ban else [])); block |= contains_xy(ban.buffer(.3), X, Y)
    print(net, 'pieces', len(R), [round(p.area) for p in R], 'vias outside', [(round(float(a), 1), round(float(b), 1)) for a, b in lost])
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'islands.json'), 'w'))
