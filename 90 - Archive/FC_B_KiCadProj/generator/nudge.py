"""Moves single vias, with the track ends on them, out of the ink of the artwork by at most 0.2 mm. usage: nudge.py <board without artwork>

Clearances are not checked here: run the DRC afterwards.
"""
import json, math, os, re, sys
from shapely.geometry import Point, Polygon
from shapely.strtree import STRtree
HERE = os.path.dirname(os.path.abspath(__file__)); f = sys.argv[1]; t = open(f).read()
ink = [Polygon(p).buffer(0) for q in json.load(open(HERE + '/ink.json')).values() for p in q if len(p) > 3]; tree = STRtree(ink)
near = lambda q, r=.02: any(ink[i].distance(q) < r for i in tree.query(q.buffer(.2)))
XY = re.compile(r'\((at|start|end) ([-\d.]+) ([-\d.]+)')
vias = [(float(a), float(b)) for a, b in re.findall(r'\(via\s+\(at ([-\d.]+) ([-\d.]+)', t)]
for x, y in vias:
    q = Point(x - 150, 100 - y)
    if not any(ink[i].contains(q) for i in tree.query(q)): continue
    best = min((math.hypot(i, j) * .025, i * .025, j * .025) for i in range(-8, 9) for j in range(-8, 9) if not near(Point(q.x + i * .025, q.y + j * .025)) and all(math.dist((x + i * .025, y - j * .025), v) > .57 for v in vias if v != (x, y)))
    new = (round(x + best[1], 4), round(y - best[2], 4)); print('via (%.2f, %.2f) moved by (%.3f, %.3f)' % (q.x, q.y, best[1], best[2]))
    t = XY.sub(lambda m: '(%s %.4f %.4f' % (m[1], *new) if abs(float(m[2]) - x) < 2e-3 and abs(float(m[3]) - y) < 2e-3 else m[0], t)
open(f, 'w').write(t)
