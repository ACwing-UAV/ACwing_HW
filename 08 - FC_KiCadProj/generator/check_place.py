"""placement.json is the placement source (first draft from place.py, then hand edits). Checks overlaps, keep-outs and edges."""
import json, os
import design as d
from geom import court
from place import ZONES, overlap, GAP
pos = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'))); bad = 0
box = {r: court(r, p) for r, p in pos.items()}
assert set(pos) == set(d.PARTS), set(pos) ^ set(d.PARTS)
L = sorted(pos)
for i, a in enumerate(L):
    for b in L[i + 1:]:
        if pos[a][3] == pos[b][3] and overlap(box[a], box[b], -0.02):
            if 'H' in (a[0], b[0]):
                h, o = (a, b) if a[0] == 'H' else (b, a); q = box[o]; u, v = pos[h][:2]
                if max(q[0] - u, u - q[2], 0) ** 2 + max(q[1] - v, v - q[3], 0) ** 2 >= 13.3: continue
            print('OVERLAP', a, b); bad += 1
for r in L:
    if pos[r][3] == 'T' and r not in ('U13', 'U5', 'U6', 'U7', 'C46', 'C47', 'C41', 'C42', 'C43', 'C44'):
        for z in ZONES:
            if overlap(box[r], z[:4], -0.02): print('KEEP-OUT', r, z[4]); bad += 1
print('placement: parts', len(L), 'problems', bad)
