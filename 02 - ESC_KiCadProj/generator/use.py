"""Takes a candidate [small, order, vias] as the present placement: use.py <file>"""
import json, sys
import place as pl, place2 as p2
sm, od, V = json.load(open(sys.argv[1])); json.dump(sm, open(pl.HERE + '/small.json', 'w'), indent=0); json.dump(od, open(pl.HERE + '/order.json', 'w')); json.dump(V, open(pl.HERE + '/vias.json', 'w')); p2.write(json.load(open(p2.f)))
