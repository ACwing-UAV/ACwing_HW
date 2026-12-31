"""Ground pads with too few thermal spokes in a pour: their own track and via carry them, so the pour lets them go. usage: spokes.py <board> <drc.json>"""
import json, re, sys
t = open(sys.argv[1]).read(); n = 0
for f in json.load(open(sys.argv[2]))['findings']:
    if f['code'] != 'starved_thermal': continue
    solid = 'PTH' in f['message']; m = re.search(r'[Pp]ad (\S+) \[GND\] of (\S+)', f['message'])
    if not m: continue
    a = t.index('(property "Reference" "%s"' % m[2])
    while True:                                                                 # every pad with this number
        e = t.find('\n\t(', a); p = t.find('(pad "%s"' % m[1], a, e if e > 0 else None)
        if p < 0: break
        q = t.index('(net ', p)
        if '(zone_connect' not in t[p:q]: t = t[:q] + '(zone_connect %d)\n\t\t\t' % (2 if solid else 0) + t[q:]; n += 1
        a = q + 10
open(sys.argv[1], 'w').write(t); print('pads taken out of the pour', n)
