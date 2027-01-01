"""Audit of the Gerber package that goes to the board house. Nothing is taken from the KiCad rules: all is measured on the plotted files.

usage: audit.py <folder with the unpacked Gerbers> [...]        prints one block per board; exit 1 when a rule is broken

Rules (PCBWay standard class, agreed 2026-12-21; owner's rule on vias): gap >= 0.11 mm between nets, >= 0.106 mm inside a net between
pieces that do not touch, track >= 0.105 mm, drill >= 0.2 mm, ring >= 0.1 mm, no via within 0.106 mm of an SMD pad (thermal pads listed),
copper to edge >= 0.25 mm, wall between holes >= 0.28 mm, legend off the copper openings, strokes >= 0.15 mm, mask webs >= 0.114 mm (4.5 mil, coloured mask).
House rule: no via drill under logo, text or any other artwork; what is left is listed as a note.

--jlcpcb    for boards made by JLCPCB with all vias filled and capped (ESC): legend may cross vias, but keeps 0.15 mm from the mask openings and has letters >= 1.0 mm
            (the letters are checked by silk.py, they cannot be told from other shapes here). Valid for all folders of the call.
"""
import collections
import glob
import math
import sys

from shapely.geometry import LineString, Point, Polygon
from shapely.ops import polygonize, unary_union
from shapely.strtree import STRtree

import gerber

INNER_2OZ = {'gap': .2, 'track': .15}                                              # boards with 2 oz inside: ESC 4-in-1
VIA_PAD = .106                                                                    # same net, joined by the pour: no gap for the etching
GAP, SAME, TRACK, DRILL, RING, EDGE, WALL, STROKE, WEB, EPS = .11, .106, .105, .2, .1, .25, .28, .15, .114, .0006


def one(folder, *names):
    for n in names:
        f = glob.glob('%s/*%s*' % (folder, n))
        if f:
            return sorted(f)[0]
    return None


def pieces(objects):
    """Copper joined where it touches: [(area, nets)]"""
    geo = [g for g, _ in objects]
    tree, root = STRtree(geo), list(range(len(geo)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for i, j in zip(*tree.query(geo, 'intersects')):
        root[find(i)] = find(j)
    groups = collections.defaultdict(list)
    for i in range(len(geo)):
        groups[find(i)].append(i)
    return [(unary_union([geo[i] for i in g]), {objects[i][1]['net'] for i in g} - {''}) for g in groups.values()]


def layer(objects, origin):
    """Smallest gaps on one layer."""
    isl, gaps = pieces(objects), []
    tree = STRtree([a for a, _ in isl])
    for i, (a, n) in enumerate(isl):
        for j in tree.query(a.buffer(.25)):
            if j <= i:
                continue
            d = a.distance(isl[j][0])
            if d < .25:
                p = a.buffer(d + .001).intersection(isl[j][0].buffer(.001)).centroid
                gaps.append((d, bool(n & isl[j][1]), sorted(n | isl[j][1])[:3], (round(p.x - origin[0], 2), round(p.y - origin[1], 2))))
    shorts = [n for _, n in isl if len(n - {'N/C'}) > 1]
    return gaps, shorts


def audit(folder, jlc=False):
    name, bad = folder.rstrip('/').split('/')[-1].replace('_gerber', ''), []
    edge = unary_union([LineString(a['points']) for g, a in gerber.read(one(folder, 'Edge_Cuts')) if a['kind'] == 'line'])
    outline = max(polygonize(edge), key=lambda p: p.area)
    x0, y0, x1, y1 = outline.bounds
    origin = ((x0 + x1) / 2, (y0 + y1) / 2)
    at = lambda p: (round(p[0] - origin[0], 2), round(p[1] - origin[1], 2))
    print('== %s  %.2f x %.2f mm' % (name, x1 - x0, y1 - y0))
    copper = {l: gerber.read(one(folder, l)) for l in ('F_Cu', *('In%d_Cu' % i for i in range(1, 9)), 'B_Cu') if one(folder, l)}
    pth, npth = gerber.drills(one(folder, '-PTH')), gerber.drills(one(folder, '-NPTH'))

    def rule(text, worst, limit, items):
        ok = not items
        print('  %-4s %-34s %s%s' % ('ok' if ok else 'BAD', text, 'min %.3f' % worst if worst is not None else '', '' if ok else '  limit %s, %d: %s' % (limit, len(items), items[:6])))
        if not ok:
            bad.append(text)
    for l, objects in copper.items():
        heavy = l.startswith('In') and 'ESC4in1' in name
        gap, inside, track = (INNER_2OZ['gap'], INNER_2OZ['gap'], INNER_2OZ['track']) if heavy else (GAP, SAME, TRACK)
        gaps, shorts = layer(objects, origin)
        diff, same = [g for g in gaps if not g[1]], [g for g in gaps if g[1]]
        rule(l + ' gap between nets', min((g[0] for g in diff), default=.25), gap, [(round(g[0], 3), *g[2:]) for g in diff if g[0] < gap - EPS])
        rule(l + ' gap inside a net', min((g[0] for g in same), default=.25), inside, [(round(g[0], 3), *g[2:]) for g in same if g[0] < inside - EPS])
        if shorts:
            rule(l + ' pieces with two nets', None, 0, shorts)
        w = [(a['width'], a['net'], at(a['points'][0])) for _, a in objects if a['kind'] == 'line' and a['func'].startswith('Conductor')]
        rule(l + ' track width', min((x[0] for x in w), default=None), track, [x for x in w if x[0] < track - EPS])
        rule(l + ' copper to edge', min(g.distance(outline.exterior) for g, _ in objects), EDGE, [(a['net'], a['pad'], round(g.distance(outline.exterior), 2)) for g, a in objects if g.distance(outline.exterior) < EDGE - EPS])
    vias = {}
    for l, objects in copper.items():
        for g, a in objects:
            if a['func'].startswith('ViaPad'):
                vias.setdefault((round(a['points'][0][0], 3), round(a['points'][0][1], 3)), []).append((g, a))
    for l in ('F_Cu', 'B_Cu'):
        smd = [(g, a) for g, a in copper[l] if a['kind'] == 'flash' and a['func'].startswith(('SMDPad', 'HeatsinkPad', 'BGAPad'))]
        heat = [(g, a) for g, a in smd if g.area > 2.5 and g.area > 1.5 * sorted(x.area for x, _ in smd)[len(smd) // 2] and sum(g.contains(Point(v)) for v in vias) > 1]
        tree, hits, inside = STRtree([g for g, _ in smd]), [], collections.Counter()
        for v, o in vias.items():
            d = o[0][0]
            for i in tree.query(d.buffer(VIA_PAD)):
                if smd[i][0].distance(d) < VIA_PAD - EPS:
                    if any(smd[i][0] is h for h, _ in heat):
                        inside[smd[i][1]['pad']] += 1
                    else:
                        hits.append((smd[i][1]['pad'], round(smd[i][0].distance(d), 3), at(v)))
        rule(l + ' via at an SMD pad', None, VIA_PAD, hits)
        if inside:
            print('       thermal pads with vias:', dict(inside))
    ring = [((g.bounds[2] - g.bounds[0]) / 2 - next((s for s, x, y in pth if math.dist((x + dx, y + dy), v) < .01), 0) / 2, at(v)) for v, o in vias.items() for g, _ in o[:1] for dx, dy in [shift(pth, vias)]]
    rule('via ring', min(r[0] for r in ring), RING, [r for r in ring if r[0] < RING - EPS])
    dx, dy = shift(pth, vias)
    every = [(s, x + dx, y + dy) for s, x, y in pth + npth]
    rule('drill', min(h[0] for h in every), DRILL, [(h[0], at(h[1:])) for h in every if h[0] < DRILL])
    wall = [(math.dist(a[1:], b[1:]) - (a[0] + b[0]) / 2, at(a[1:])) for i, a in enumerate(every) for b in every[i + 1:] if math.dist(a[1:], b[1:]) < 3]
    wall = [w for w in wall if w[0] > 0]                                          # both ends of a slot
    rule('wall between holes', min((w[0] for w in wall), default=None), WALL, [(round(w[0], 3), w[1]) for w in wall if w[0] < WALL - EPS])
    for s in 'FB':
        silk, mask = gerber.read(one(folder, s + '_Silkscreen')), gerber.read(one(folder, s + '_Mask'))
        if not silk:
            continue
        opening = unary_union([g for g, _ in mask])
        over = unary_union([g for g, _ in silk]).intersection(opening.buffer(-.01))
        if jlc:
            gap = min(g.distance(opening) for g, _ in silk)
            rule(s + ' legend to mask opening', gap, .15, [round(gap, 3)] if gap < .15 - EPS else [])
        rule(s + ' legend on open copper (mm2)', None, .02, [round(over.area, 3)] if over.area > .02 else [])
        w = [a['width'] for _, a in silk if a['kind'] == 'line']
        rule(s + ' legend stroke', min(w, default=None), STROKE, sorted({round(x, 3) for x in w if x < STROKE - EPS}))
        ink = unary_union([g for g, a in silk if 'comp' not in a])                 # outlines of parts do not count
        shapes = unary_union([g for g, a in silk if a['kind'] == 'region'])
        thin = [g for g in getattr(shapes.difference(shapes.buffer(-STROKE / 2 + .003).buffer(STROKE / 2 + .02)), 'geoms', []) if g.area > .05]                     # pointed tips of the artwork are smaller than this
        rule(s + ' legend thin artwork', None, STROKE, [(at(g.centroid.coords[0]), round(g.area, 3)) for g in thin])
        under = [at(v) for v in vias if ink.contains(Point(v))]                                          # centre of the drill on the ink
        print('  %-4s %-34s %s' % ('ok' if jlc or not under else 'note', s + ' vias under the artwork', len(under)), 'filled and capped' if jlc else under[:14] if under else '')
        web = [g for g in getattr(opening, 'geoms', [opening])]
        tree = STRtree(web)
        webs = [(web[i].distance(web[j]), at(web[i].centroid.coords[0])) for i in range(len(web)) for j in tree.query(web[i].buffer(.2)) if j > i and web[i].distance(web[j]) < .2]
        rule(s + ' solder mask web', min((w[0] for w in webs), default=.2), WEB, [(round(w[0], 3), w[1]) for w in webs if w[0] < WEB - EPS])
        out = [at(g.centroid.coords[0]) for g, _ in silk if not outline.buffer(-.15).contains(g)]
        rule(s + ' legend to edge 0.15', None, .15, out)
    print('  vias %d, holes %s' % (len(vias), dict(collections.Counter(h[0] for h in every))))
    return bad


def shift(pth, vias):
    """Offset between drill file and Gerber, zero in a good package."""
    v = next(iter(vias))
    return (0, 0) if any(math.dist((x, y), v) < .01 for _, x, y in pth) else min(((v[0] - x, v[1] - y) for _, x, y in pth), key=lambda d: sum(any(math.dist((x + d[0], y + d[1]), w) < .01 for w in list(vias)[:20]) for _, x, y in pth[:20]) * -1)


if __name__ == '__main__':
    if '--jlcpcb' in sys.argv: RING, WALL, TRACK, GAP, WEB, SAME = .075, .2, .15, .15, .2, .15                               # order page 2027-01-01: 0.30 mm hole with 0.40 / 0.45 mm via; 0.20 mm between holes; answer of JLCPCB 2027-01-01 for 2 oz outside: track and gap 0.15, solder mask web 0.20 mm
    res = {f: audit(f, '--jlcpcb' in sys.argv) for f in sys.argv[1:] if f != '--jlcpcb'}
    print('\nboards with findings:', {k.split('/')[-1]: v for k, v in res.items() if v} or 'none')
    sys.exit(any(res.values()))
