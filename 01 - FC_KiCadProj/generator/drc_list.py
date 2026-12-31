"""Short list of the DRC findings, board frame. usage: drc_list.py <drc.json>"""
import json, re, sys
from collections import Counter
F = json.load(open(sys.argv[1]))['findings']; print('DRC', dict(Counter((f['severity'] + ' ' + f['code']) for f in F)))
for f in F:
    x = [float(z) for z in re.findall(r'-?[\d.]+', f['location'] or '')[:2]]; print(' ', f['severity'], f['code'], tuple(round(z, 2) for z in (x[0] - 150, 100 - x[1])) if len(x) == 2 else '', re.sub(r', length [\d.]+ mm', '', f['message'])[:200])
