"""Signals on B.Cu that cross the edge of a power island of In2 (their return path changes plane). usage: island_check.py <board>"""
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
from boardfile import *
isl, hit = {}, {}
for n, l, p in FILL:
    if l == 2 and n in ('+5V', '3V3_D'): isl.setdefault(n, []).append(Polygon(Polygon(p).buffer(0).buffer(.3).buffer(-.3).exterior) if Polygon(p).buffer(0).geom_type == 'Polygon' else Polygon(p).buffer(0))
isl = {n: unary_union([Polygon(q.exterior) for q in getattr(g, 'geoms', [g])]) for n, g in ((n, unary_union(v)) for n, v in isl.items())}
for a, c, w, l, n in TR:
    for k, g in isl.items():
        if l == 3 and n not in (k, 'GND') and LineString([a, c]).crosses(g.exterior if g.geom_type == 'Polygon' else g.boundary): hit.setdefault(n, set()).add(k)
print('signals across an island edge:', len(hit), ', '.join(sorted(hit)))
