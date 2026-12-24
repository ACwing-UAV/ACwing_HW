"""Distance from every supply pin to its nearest capacitor on the same net, and length of every signal net. usage: check_loops.py <board>"""
import math
import design as d
from boardfile import *
CAPS = {'U1': {'2': 'C3', '3': 'C5', '4': 'C7'}, 'U2': {'6': 'C8', '1': 'C9'}, 'U3': {'1': 'C10', '11': 'C11'}, 'U4': {'2': 'C12', '4': 'C14'}}
for u, pins in CAPS.items():
    for k, c in pins.items():
        n = d.PARTS[u]['pins'][k]; a = PAD[u, k][0]; near = min((math.dist(a[:2], q[0][:2]), r) for (r, p), q in PAD.items() if r[0] == 'C' and d.PARTS[r]['pins'].get(p) == n); print(u, k, n, '%s %.1f mm' % (c, math.dist(a[:2], PAD[c, '1'][0][:2])), '(nearest %s %.1f)' % (near[1], near[0]))
for n in sorted({x[4] for x in TR} - {'GND'}): print(n, '%.1f mm' % sum(math.dist(a, b) for a, b, w, l, m in TR if m == n), 'of it below %.1f' % sum(math.dist(a, b) for a, b, w, l, m in TR if m == n and l), end='; ')
print('\nground pieces on the back:', sum(n == 'GND' and l == 3 for n, l, _ in FILL), '| vias', len(VI), 'tracks', len(TR))
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
top = unary_union([Polygon(p).buffer(0) for n, l, p in FILL if n == 'GND' and l == 0]); mid = box(146, 100.8, 154, 102.6); print('ground on the top between the two sensors: %.0f %%' % (100 * top.intersection(mid).area / mid.area), '| signal below %.0f mm' % sum(math.dist(a, b) for a, b, w, l, m in TR if l and m != 'GND'))
