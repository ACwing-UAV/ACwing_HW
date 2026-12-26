"""Mechanical outline of the ESC as DXF (mm, board centre = origin, u right, v front, seen from above).

Usage: python3 mech_dxf.py OUT.dxf          (component sizes come from placement.json and the footprints)
"""
import json
import os
import sys

import ezdxf

import geom

HERE = os.path.dirname(os.path.abspath(__file__))
HALF, RADIUS, HOLE = 27.5, 3.5, 22.5
TALL = {'J1': 2.95, 'D1': 2.5, 'L1': 1.8, 'R1': 1.1, 'R2': 1.1, 'U2': 1.0, 'Q3': 1.0, 'U12': 1.0, 'U22': 1.0, 'U32': 1.0, 'U42': 1.0, 'U1': 1.1, 'Q1': 1.1, 'Q2': 1.1, 'Q4': 1.1}
WIRES = {'MOTOR M4': (-17.8, 24.4, -1.6, 32.5), 'MOTOR M2': (1.6, 24.4, 17.8, 32.5), 'MOTOR M3': (-17.8, -32.5, -1.6, -24.4), 'MOTOR M1': (1.6, -32.5, 17.8, -24.4), 'BATTERY': (21.0, -7.2, 35.0, 7.2),
         'CAPACITOR': (21.0, -16.3, 35.0, -9.2), 'PLUG FC LINK': (-37.5, 6.8, -27.5, 17.9)}


def box(page, layer, x0, y0, x1, y1, text=''):
    page.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={'layer': layer})
    if text:
        page.add_text(text, height=.9, dxfattribs={'layer': layer, 'insert': (x0 + .3, (y0 + y1) / 2 - .4)})


def outline(page):
    a, b = HALF, HALF - RADIUS
    for p, q in (((-b, a), (b, a)), ((a, b), (a, -b)), ((b, -a), (-b, -a)), ((-a, -b), (-a, b))):
        page.add_line(p, q, dxfattribs={'layer': 'OUTLINE'})
    for x, y, start in ((b, b, 0), (-b, b, 90), (-b, -b, 180), (b, -b, 270)):
        page.add_arc((x, y), RADIUS, start, start + 90, dxfattribs={'layer': 'OUTLINE'})
    for x in (-HOLE, HOLE):
        for y in (-HOLE, HOLE):
            page.add_circle((x, y), 2.0, dxfattribs={'layer': 'HOLES_D4'})
            page.add_circle((x, y), 3.9, dxfattribs={'layer': 'HARDWARE_MAX_D7_8'})


def main():
    place = json.load(open(os.path.join(HERE, 'placement.json')))
    doc = ezdxf.new('R2010', setup=True)
    doc.units = ezdxf.units.MM
    for name, colour in (('OUTLINE', 7), ('HOLES_D4', 1), ('HARDWARE_MAX_D7_8', 8), ('PARTS_TOP', 5), ('PARTS_BOTTOM', 4), ('ANTENNA_KEEPOUT', 6), ('WIRE_ENVELOPES', 30)):
        doc.layers.add(name, color=colour)
    page = doc.modelspace()
    outline(page)
    for ref, height in TALL.items():
        box(page, 'PARTS_BOTTOM' if place[ref][3] == 'B' else 'PARTS_TOP', *geom.court(ref, place[ref]), '%s h%.1f' % (ref, height))
    for i in range(1, 5):
        for j in range(11, 20):
            box(page, 'PARTS_BOTTOM', *geom.court('C%d%d' % (i, j), place['C%d%d' % (i, j)]), 'h1.5')
        for j in range(1, 7):
            box(page, 'PARTS_TOP', *geom.court('Q%d%d' % (i, j), place['Q%d%d' % (i, j)]), 'h1.0')
    for name, area in WIRES.items():
        box(page, 'WIRE_ENVELOPES', *area, name)
    box(page, 'ANTENNA_KEEPOUT', -52.5, -14.0, -24.95, 6.0, 'NO METAL: RADIO MODULE OF THE FC ABOVE')
    doc.saveas(sys.argv[1])


if __name__ == '__main__':
    main()
