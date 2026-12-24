"""Courtyard overlaps and board edge, before the board exists."""
import design as d, json, os
from geom import court
pos = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'))); bad = 0
assert set(pos) == set(d.PARTS), set(pos) ^ set(d.PARTS)
c = {r: court(r, p) for r, p in pos.items()}
for a in c:
    if a[0] != 'J' and (max(abs(c[a][0]), abs(c[a][2])) > 10.45 or max(abs(c[a][1]), abs(c[a][3])) > 12.2): print('EDGE', a, c[a]); bad += 1
    for b in c:
        w, h = min(c[a][2], c[b][2]) - max(c[a][0], c[b][0]), min(c[a][3], c[b][3]) - max(c[a][1], c[b][1])
        if a < b and (pos[a][3] == pos[b][3] or 'H' in (a[0], b[0])) and w > .01 and h > .01: print('OVERLAP', a, b, round(w, 2), round(h, 2)); bad += 1
print('placement problems', bad)
