"""Mechanical outline of the GPS as DXF (mm, board centre = origin, u right, v front, seen from above). usage: python3 mech_dxf.py OUT.dxf"""
import json, os, sys
import ezdxf, design, geom
HERE = os.path.dirname(os.path.abspath(__file__)); HALF, RADIUS, HOLE, HEAD = design.HALF, design.RADIUS, design.HOLE, design.HEAD
TALL = {'ANT1': 8.3, 'U1': 2.5, 'J1': 2.95, 'J2': 2.95}
place = json.load(open(HERE + '/placement.json')); doc = ezdxf.new('R2010', setup=True); doc.units = ezdxf.units.MM
for name, colour in (('OUTLINE', 7), ('HOLES_D3_2', 1), ('HARDWARE_MAX_D7_0', 8), ('PARTS_TOP', 5), ('PARTS_BOTTOM', 4), ('COMPASS', 3), ('CABLE_ENVELOPES', 6)): doc.layers.add(name, color=colour)
page = doc.modelspace(); a, b = HALF, HALF - RADIUS
def box(layer, x0, y0, x1, y1, text):
    page.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={'layer': layer}); page.add_text(text, height=.9, dxfattribs={'layer': layer, 'insert': (x0 + .3, (y0 + y1) / 2 - .4)})
for p, q in (((-b, a), (b, a)), ((a, b), (a, -b)), ((b, -a), (-b, -a)), ((-a, -b), (-a, b))): page.add_line(p, q, dxfattribs={'layer': 'OUTLINE'})
for x, y, s in ((b, b, 0), (-b, b, 90), (-b, -b, 180), (b, -b, 270)): page.add_arc((x, y), RADIUS, s, s + 90, dxfattribs={'layer': 'OUTLINE'})
for x in (-HOLE, HOLE):
    for y in (-HOLE, HOLE): page.add_circle((x, y), 1.6, dxfattribs={'layer': 'HOLES_D3_2'}); page.add_circle((x, y), HEAD, dxfattribs={'layer': 'HARDWARE_MAX_D7_0'})
for r, h in TALL.items(): box('PARTS_TOP' if place[r][3] == 'T' else 'PARTS_BOTTOM', *geom.court(r, place[r]), '%s h%.1f' % (r, h))
box('COMPASS', *geom.court('U3', place['U3']), 'COMPASS'); box('CABLE_ENVELOPES', HALF, -3.5, HALF + 10, 3.5, 'PLUG QWIIC'); box('CABLE_ENVELOPES', -HALF - 10, -3.5, -HALF, 3.5, 'PLUG QWIIC')
doc.saveas(sys.argv[1])
