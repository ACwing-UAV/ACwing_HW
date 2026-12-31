"""Pours along the routed tracks of the power nets, both outer layers: battery path, 5 V source, USB, port supplies. usage: widen.py <board after negotiate.py>"""
import sys, uuid
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
import design as d
from boardfile import *
NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0a005'); uv = lambda p: (p[0] - 150, 100 - p[1]); txt = ''; k = 0
W = {'VBAT_IN': .8, 'VBAT_F': .8, 'VBAT_SW': .8, 'VBAT': .6, '5V_BUCK': .7, 'VBUS': .5, 'QWA_3V3': .35, 'QWB_3V3': .35, 'RC_5V': .4, 'AUX_5V': .4}
for n, w in W.items():
    for l in (0, 3):
        g = [LineString([uv(a), uv(c)]).buffer(w) for a, c, q, m, t in TR if t == n and m == l] + [Point(uv(p)).buffer(w * .8) for p, t in VI if t == n]
        g += [box(u - a / 2, v - b / 2, u + a / 2, v + b / 2).buffer(.15) for (r, p), qs in PAD.items() if d.PARTS[r]['pins'].get(p) == n for u, v, a, b, ls in qs if l in ls]
        g = unary_union(g).buffer(.2).buffer(-.2).simplify(.03)
        for p in getattr(g, 'geoms', [g]):
            if p.area < .5: continue
            k += 1; hv = n.startswith('VBAT'); pts = ' '.join('(xy %.3f %.3f)' % (150 + x, 100 - y) for x, y in list(p.exterior.coords)[:-1])
            txt += '\n\t(zone (net "%s") (layer "%s") (uuid "%s") (name "%s wide %d") (hatch edge 0.5) (priority 4) (connect_pads yes (clearance %g)) (min_thickness 0.2) (fill yes (thermal_gap 0.18) (thermal_bridge_width 0.3) (island_removal_mode 0)) (polygon (pts %s)))' % (n, LAY[l], uuid.uuid5(NS, str(k)), n, k, .2 if hv else .15, pts)
i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i; open(sys.argv[1], 'w').write(T[:i] + txt + T[i:]); print('power pours', k)
