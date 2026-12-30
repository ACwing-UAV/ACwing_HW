"""Courtyard overlaps and board edge, before the board exists."""
import design as d, json, math, os
from geom import court, pads
pos = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'))); bad = 0
assert set(pos) == set(d.PARTS), set(pos) ^ set(d.PARTS)
c = {r: court(r, p) for r, p in pos.items()}
def meet(a, b):
    """Overlap of two courtyards; the one of a hole is a circle."""
    for h, o in ((a, b), (b, a)):
        if h[0] == 'H' and o[0] != 'H': u, v = pos[h][:2]; q = c[o]; return math.hypot(max(q[0] - u, u - q[2], 0), max(q[1] - v, v - q[3], 0)) < d.HEAD - .01
    return min(c[a][2], c[b][2]) - max(c[a][0], c[b][0]) > .01 and min(c[a][3], c[b][3]) - max(c[a][1], c[b][1]) > .01
for a in c:
    if a[0] != 'J' and max(map(abs, c[a])) > d.HALF - .3: print('EDGE', a, c[a]); bad += 1
    for b in c:
        if a < b and (pos[a][3] == pos[b][3] or 'H' in (a[0], b[0])) and meet(a, b): print('OVERLAP', a, b); bad += 1
print('placement problems', bad)
near = lambda side: min((math.hypot(max(q[0] - u, u - q[2], 0), max(q[1] - v, v - q[3], 0)), r, h) for h in ('H1', 'H2', 'H3', 'H4') for u, v in [pos[h][:2]] for r, q in ((r, (-12.5, -12.5, 12.5, 12.5) if r == 'ANT1' else c[r]) for r in c if r[0] not in 'HFT' and pos[r][3] == side))
for side in 'TB': x, r, h = near(side); print('nearest part to a screw axis, side %s: %s at %.2f mm; free beside a 5.5 / 6.0 / 7.0 mm head: %.2f / %.2f / %.2f mm' % (side, r, x, x - 2.75, x - 3, x - 3.5))
