"""No-copper areas inside footprints (radio module, card socket): puts their outlines, still in library coordinates after the import, to the place of the part. usage: fixzones.py <board>"""
import json, os, re, sys
import design as d
from geom import LIB, tf
pos = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'))); t = open(sys.argv[1]).read(); n = 0; Z = re.compile(r'\(keepout.*?\(pts\s*((?:\(xy[^)]*\)\s*)+)\)', re.S)
for r in ('U13', 'J8'):
    lib = [[(float(a), float(b)) for a, b in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', m[1])] for m in Z.finditer(open(os.path.join(LIB, d.PARTS[r]['fp'] + '.kicad_mod')).read())]
    a = t.index('(property "Reference" "%s"' % r); s = t.rindex('\n\t(footprint ', 0, a); e = t.index('\n\t)', a); f = t[s:e]; own = list(Z.finditer(f)); assert len(own) == len(lib), (r, len(own), len(lib))
    for m, q in reversed(list(zip(own, lib))):
        f = f[:m.start(1)] + ' '.join('(xy %.4f %.4f)' % (150 + u, 100 - v) for u, v in (tf(x, y, pos[r]) for x, y in q)) + f[m.end(1):]; n += 1
    t = t[:s] + f + t[e:]
open(sys.argv[1], 'w').write(t); print('footprint keep-outs placed', n)
