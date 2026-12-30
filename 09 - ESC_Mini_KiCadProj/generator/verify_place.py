"""Pad positions and nets of the saved board against geom.py / design.py."""
import json, os, sys
import design as d
from geom import pads
from cad import kicad_pcb
b = kicad_pcb.read(sys.argv[1]); pos = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'))); bad = n = 0
for r, p in pos.items():
    want = sorted((k, round(u, 2), round(v, 2)) for k, u, v, *_ in pads(r, p) if k)
    got = sorted((q.number, round(q.at[0] - 150, 2), round(100 - q.at[1], 2)) for q in b.part(r).pads if q.number)
    n += len(want)
    if any(a[0] != c[0] or abs(a[1] - c[1]) > .02 or abs(a[2] - c[2]) > .02 for a, c in zip(want, got)) or len(want) != len(got): print('POS', r, want[:3], got[:3]); bad += 1
    for q in b.part(r).pads:
        w = d.PARTS[r]['pins'].get(q.number)
        if w and (q.net or '').lstrip('/') != w: print('NET', r, q.number, q.net, w); bad += 1
print('pads', n, 'bad', bad); sys.exit(bool(bad))
