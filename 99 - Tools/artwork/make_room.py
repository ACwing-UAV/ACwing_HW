"""Moves ground stitching vias aside where the artwork needs their place. Run it once by hand, then refill the zones, run silk.py, DRC and the copper check of the board.

A via may move (0.5 mm at most) only when it is a mere stitching via: net GND, no track on it, not at a pad, at least 1 mm from every signal via, not in a protected zone (ZONES in silk.py:
part -> margin in mm). The new place keeps clear of all other copper on all layers, of holes, edge and artwork, and no signal via gets a longer way to its nearest ground via.
Without such a place it is removed when another ground via stands within 2.6 mm; otherwise the artwork gives way.
In silk.py: ROOM boxes u0, v0, u1, v1 outside of which no via moves; REACH other limit than 0.5 mm; VIA largest via diameter that may move; KEEP no via is removed; GOLD distance of a via centre to exposed gold.
usage: make_room.py <silk.py> <board.kicad_pcb> [strip along the edge in mm: only vias in it may move]
"""
import importlib.util
import math
import re
import sys

import numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union

from art import Art, end
from board import Board

REACH, RING, DRILL = .5, .225, .1


def gnd(n):
    return n.lstrip('/') == 'GND'


def movable(b, zones, strip):
    sig = [v[:2] for v in b.vias if not gnd(v[4])]
    pads = unary_union([q.area for p in b.parts.values() for q in p.pads if q.copper])
    ends = np.array([p for n, p in b.ends if gnd(n)] or [(999, 999)])
    keep = unary_union([b.parts[r].body.buffer(d) for r, d in zones.items()] or [Point(999, 999)])
    return [v for v in b.vias if gnd(v[4]) and np.hypot(ends[:, 0] - v[0], ends[:, 1] - v[1]).min() > .05 and pads.distance(Point(v[:2])) > .35 and min([math.dist(s, v[:2]) for s in sig] or [9]) >= 1
            and not keep.contains(Point(v[:2])) and (strip is None or b.outline.exterior.distance(Point(v[:2])) <= strip)]


def main(silk, path, strip=None, fixed=frozenset()):
    global REACH
    spec = importlib.util.spec_from_file_location('silk_board', silk)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    REACH = getattr(m, 'REACH', REACH)
    b = Board(path)
    soft = [v[:2] for v in movable(b, getattr(m, 'ZONES', {}), strip) if v[:2] not in fixed and v[2] <= getattr(m, 'VIA', 9) and any(x0 <= v[0] <= x1 and y0 <= v[1] <= y1 for x0, y0, x1, y1 in getattr(m, 'ROOM', [(-999, -999, 999, 999)]))]
    a = Art(path, soft=soft, **m.SETUP)
    m.content(a), m.brand(a), m.decorate(a)
    print('dropped with free vias:', a.dropped or 'none')
    ink = unary_union(a.ink['F'] + a.ink['B'])
    gold = unary_union(a.gold['F'] + a.gold['B'])
    other = [unary_union([g for n, g in b.tracks['F'] + b.tracks['B']] + [g for _, n, g in b.inner] + [q.area for p in b.parts.values() for q in p.pads if q.copper]).buffer(RING + .13)]
    other.append(unary_union([p.buffer(RING + .16) for l, n, p in b.fills if not gnd(n) and l in ('F.Cu', 'B.Cu')] or [Point(999, 999)]))
    other.append(unary_union([Point(q.at).buffer(q.drill / 2 + DRILL + .35) for p in b.parts.values() for q in p.pads if q.drill] or [Point(999, 999)]))
    other += [ink.buffer(DRILL + .11), gold.buffer(RING + .11), b.outline.buffer(9).difference(b.outline.buffer(-.62))]
    other.append(unary_union([q.area.buffer(RING + q.clear + .01) for p in b.parts.values() for q in p.pads if q.copper and q.clear] or [Point(999, 999)]))      # fiducials: own clearance
    stop = unary_union(other)
    home = {l: unary_union([p for k, n, p in b.fills if k == l and gnd(n)]) for l in {f[0] for f in b.fills}}
    sig = np.array([v[:2] for v in b.vias if not gnd(v[4])])
    ground = [list(v[:2]) for v in b.vias if gnd(v[4])]
    before = np.array([min(math.dist(s, g) for g in ground) for s in sig])
    moves, stuck, gone, text = [], [], [], b.text
    for v in a.soft:
        p = Point(v[:2])
        if ink.distance(p) >= DRILL + .1 and gold.distance(p) >= getattr(m, 'GOLD', DRILL + .099):
            continue
        i = [k for k, g in enumerate(ground) if math.dist(g, v[:2]) < .002][0]
        layers = [l for l, g in home.items() if g.distance(p) < .5]
        spots = sorted((math.hypot(x, y) * .025, v[0] + x * .025, v[1] + y * .025) for x in range(-20, 21) for y in range(-20, 21) if 0 < math.hypot(x, y) * .025 <= REACH)
        for d, x, y in spots:
            q = Point(x, y)
            if stop.contains(q) or min(math.dist((x, y), g) for k, g in enumerate(ground) if k != i) < .6 or min([math.dist((x, y), s) for s in sig] or [9]) < .7:
                continue
            if any(home[l].distance(q) > .5 for l in layers):
                continue
            old, ground[i] = ground[i], [x, y]
            if len(sig) and (np.array([min(math.dist(s, g) for g in ground) for s in sig]) > before + 1e-6).any():
                ground[i] = old
                continue
            f, t = [(b.cx + u, b.cy - w) for u, w in (v[:2], (x, y))]
            for w in re.finditer(r'\(via\s+\(at ([-\d.]+) ([-\d.]+)\)', text):
                if math.dist(f, (float(w[1]), float(w[2]))) < .002:
                    text = text[:w.start(1)] + '%g %g' % (round(t[0], 3), round(t[1], 3)) + text[w.end(2):]
                    break
            moves.append((v[:2], (x, y), d))
            break
        else:                                           # no other place: remove it when others stand near and no signal via loses
            rest = [g for k, g in enumerate(ground) if k != i]
            if not getattr(m, 'KEEP', False) and min(math.dist(v[:2], g) for g in rest) <= 2.6 and not (np.array([min(math.dist(s, g) for g in rest) for s in sig]) > before + 1e-6).any():
                f = (b.cx + v[0], b.cy - v[1])
                for w in re.finditer(r'\n\t(?=\(via\s+\(at ([-\d.]+) ([-\d.]+)\))', text):
                    if math.dist(f, (float(w[1]), float(w[2]))) < .002:
                        text = text[:w.start()] + text[end(text, w.end()):]
                        break
                ground = rest
                gone.append(v[:2])
            else:
                stuck.append(v[:2])
    if stuck and len(stuck) > len(fixed & set(stuck)):
        print('no new place, artwork gives way at', [tuple(round(c, 2) for c in s) for s in stuck])
        return main(silk, path, strip, fixed | set(stuck))
    for o, n, d in moves:
        print('  via (%.2f, %.2f) -> (%.2f, %.2f)  %.2f mm' % (*o, *n, d))
    for v in gone:
        print('  via (%.2f, %.2f) removed' % v)
    print('moved %d, removed %d' % (len(moves), len(gone)))
    open(path, 'w').write(text)
    return len(stuck)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else None))
