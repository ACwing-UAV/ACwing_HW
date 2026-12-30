"""Copper of the saved board (first argument), read as text: tracks TR, vias VI, filled pours FILL, pads PAD."""
import json, os, re, sys
import plan
from geom import pads
HERE = os.path.dirname(os.path.abspath(__file__)); T = open(sys.argv[1]).read(); LAY = ['F.Cu'] + ['In%d.Cu' % i for i in range(1, plan.N_LAYERS - 1)] + ['B.Cu']; LAST = len(LAY) - 1
pos = json.load(open(HERE + '/placement.json')); PAD = {}
for r, p in pos.items():
    for num, u, v, w, h, typ in pads(r, p): PAD.setdefault((r, num), []).append((u, v, w, h, range(len(LAY)) if typ != 'smd' else ([0] if p[3] != 'B' else [LAST])))


def blocks(tag):
    for m in re.finditer(r'\n\t\(%s\n' % tag, T):
        e = T.index('\n\t)', m.start() + 1); yield T[m.start():e]
num = lambda s: [float(x) for x in s.split()]
TR = [(num(re.search(r'\(start ([^)]*)', b)[1]), num(re.search(r'\(end ([^)]*)', b)[1]), float(re.search(r'\(width ([^)]*)', b)[1]), LAY.index(re.search(r'\(layer "([^"]*)', b)[1]), re.search(r'\(net "([^"]*)', b)[1].lstrip('/')) for b in blocks('segment')]
VS = [(num(re.search(r'\(at ([^)]*)', b)[1]), re.search(r'\(net "([^"]*)', b)[1].lstrip('/'), float(re.search(r'\(size ([^)]*)', b)[1]), float(re.search(r'\(drill ([^)]*)', b)[1])) for b in blocks('via')]        # with size and drill
VI = [(p, n) for p, n, _, _ in VS]
FILL = []
for b in blocks('zone'):
    m = re.search(r'\(net "([^"]*)', b); net = m[1].lstrip('/') if m else ''
    for f in re.finditer(r'\(filled_polygon\s+\(layer "([^"]*)"\)(.*?)\n\t\t\)', b, re.S):
        FILL.append((net, LAY.index(f[1]), [num(x) for x in re.findall(r'\(xy ([^)]*)\)', f[2])]))


def region(pts):
    """Filled polygon of KiCad (holes joined by slits) as a clean shape; buffer(0) alone can lose most of it."""
    from shapely.geometry import Polygon
    from shapely.validation import make_valid
    from shapely.ops import unary_union
    g = make_valid(Polygon(pts)); return unary_union([q for q in getattr(g, 'geoms', [g]) if q.geom_type in ('Polygon', 'MultiPolygon')])
