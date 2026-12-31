# smallest vertical clearances between GPS rev B bottom parts and the FC top parts / plugs below them
import json, sys
from shapely.geometry import Polygon
d = json.load(open(sys.argv[1])); Z = d['stack']['Z']
gps = [o for o in d['objects'] if o['board'] == 'GPS' and o['kind'] == 'part' and o['z'][1] <= Z['GPS'] + 0.01]
fc = [o for o in d['objects'] if o['board'] == 'FC' and o['kind'] in ('part', 'plug')]
res = []
for g in gps:
    pg = Polygon(g['poly'])
    for f in fc:
        pf = Polygon(f['poly'])
        if pg.intersects(pf) and pg.intersection(pf).area > 0.01:
            res.append((round(g['z'][0] - f['z'][1], 2), g['ref'], f['ref']))
for r in sorted(res)[:10]:
    print(r)
print('GPS bottom parts', len(gps), 'pairs above FC parts', len(res))
