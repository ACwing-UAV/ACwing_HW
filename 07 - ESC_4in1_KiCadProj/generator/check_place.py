"""Overlaps, edges and keep-outs of placement.json."""
import json, math, os, sys
import design as d
from geom import court
pos = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'))); bad = 0; box = {r: court(r, p) for r, p in pos.items()}
assert set(pos) == set(d.PARTS), set(pos) ^ set(d.PARTS); L = sorted(pos)
for i, a in enumerate(L):
    q = box[a]
    if a[0] not in 'HJ' and (min(q) < -27.1 or max(q) > 27.1): print('EDGE', a); bad += 1
    if a[0] != 'H' and q[0] < -24.9 and q[1] < 6 and q[3] > -14: print('ANTENNA AREA OF THE FC', a); bad += 1
    if a[0] != 'H':
        for cu, cv in ((x, y) for x in (-22.5, 22.5) for y in (-22.5, 22.5)):
            if math.hypot(max(q[0] - cu, 0, cu - q[2]), max(q[1] - cv, 0, cv - q[3])) < 3.9: print('SCREW', a); bad += 1
    for b in L[i + 1:]:
        o = box[b]
        if pos[a][3] == pos[b][3] and 'H' not in (a[0], b[0]) and q[0] < o[2] - .02 and o[0] < q[2] - .02 and q[1] < o[3] - .02 and o[1] < q[3] - .02: print('OVERLAP', a, b); bad += 1
print('placement: parts', len(L), 'problems', bad); sys.exit(bool(bad))
