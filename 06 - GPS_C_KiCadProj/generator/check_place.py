"""Courtyard overlaps and board edge, before the board exists."""
import design as d, json, os
from geom import court, pads
pos = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'))); bad = 0
assert set(pos) == set(d.PARTS), set(pos) ^ set(d.PARTS)
c = {r: court(r, p) for r, p in pos.items()}
for a in c:
    if a[0] != 'J' and max(map(abs, c[a])) > 27.2: print('EDGE', a, c[a]); bad += 1
    for b in c:
        if a < b and (pos[a][3] == pos[b][3] or 'H' in (a[0], b[0])) and min(c[a][2], c[b][2]) - max(c[a][0], c[b][0]) > .01 and min(c[a][3], c[b][3]) - max(c[a][1], c[b][1]) > .01: print('OVERLAP', a, b); bad += 1
print('placement problems', bad)
