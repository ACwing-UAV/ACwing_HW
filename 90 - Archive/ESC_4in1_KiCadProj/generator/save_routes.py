"""Saves the routed tracks of a board: {net: [[layer, x, y] = via | [layer, x0, y0, x1, y1]]}. usage: save_routes.py <board> <routes.json>   (planned copper is told apart by its uuid)"""
import json, re, sys, uuid
NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0e001'); ids = {str(uuid.uuid5(NS, str(i))) for i in range(9000)}; L = {'F.Cu': 0, 'B.Cu': 1, 'In6.Cu': 2, 'In4.Cu': 3}; out = {}
xy = lambda s: [round(float(s.split()[0]) - 150, 4), round(100 - float(s.split()[1]), 4)]
for m in re.finditer(r'\n\t\((segment|via)\n.*?\n\t\)', open(sys.argv[1]).read(), re.S):
    g = lambda k: re.search(r'\(%s "?([^")]*)' % k, m[0])[1]
    if g('uuid') in ids: out.setdefault(g('net'), []).append([L[g('layer')], *xy(g('start')), *xy(g('end'))] if m[1] == 'segment' else [0, *xy(g('at'))])
json.dump(out, open(sys.argv[2], 'w'), separators=(',', ':')); print('nets', len(out), 'items', sum(map(len, out.values())))
