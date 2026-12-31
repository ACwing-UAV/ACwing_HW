"""Copper of the saved board (first argument), read as text: tracks TR, vias VI, filled pours FILL, pads PAD."""
import json, os, re, sys
from geom import pads
HERE = os.path.dirname(os.path.abspath(__file__)); T = open(sys.argv[1]).read(); LAY = ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu']
pos = json.load(open(HERE + '/placement.json')); PAD = {}
for r, p in pos.items():
    for num, u, v, w, h, typ in pads(r, p): PAD.setdefault((r, num), []).append((u, v, w, h, range(4) if typ != 'smd' else ([0] if p[3] == 'T' else [3])))


def blocks(tag):
    for m in re.finditer(r'\n\t\(%s[\n ]' % tag, T):
        e = T.index('\n\t)', m.start() + 1) if T[m.end() - 1] == '\n' else T.find('\n', m.end()); yield T[m.start():e if e > 0 else None]
num = lambda s: [float(x) for x in s.split()]
TR = [(num(re.search(r'\(start ([^)]*)', b)[1]), num(re.search(r'\(end ([^)]*)', b)[1]), float(re.search(r'\(width ([^)]*)', b)[1]), LAY.index(re.search(r'\(layer "([^"]*)', b)[1]), re.search(r'\(net "([^"]*)', b)[1].lstrip('/')) for b in blocks('segment')]
VI = [(num(re.search(r'\(at ([^)]*)', b)[1]), re.search(r'\(net "([^"]*)', b)[1].lstrip('/')) for b in blocks('via')]
FILL = []
for b in blocks('zone'):
    m = re.search(r'\(net "([^"]*)', b); net = m[1].lstrip('/') if m else ''
    for f in re.finditer(r'\(filled_polygon\s+\(layer "([^"]*)"\)(.*?)\n\t\t\)', b, re.S):
        FILL.append((net, LAY.index(f[1]), [num(x) for x in re.findall(r'\(xy ([^)]*)\)', f[2])]))
