"""Mechanical outline of the FC as DXF (mm, board centre = origin, u right, v front, seen from above).

Usage: python3 mech_dxf.py OUT.dxf          (component sizes come from placement.json and the footprints)
"""
import json
import os
import sys

import ezdxf

import design
import geom

HERE = os.path.dirname(os.path.abspath(__file__))
from size import E as HALF
RADIUS, HOLE = 3.5, 15.25
TALL = {'L1': 5.1, 'J5': 4.25, 'J6': 4.25, 'J7': 3.2, 'L2': 3.0, 'J1': 2.95, 'J2': 2.95, 'J3': 2.95, 'J4': 2.95, 'D1': 2.3, 'D2': 2.3, 'Q3': 1.8, 'U4': 1.6, 'SW1': 1.6, 'U13': 1.4, 'J8': 1.9}
SENSORS = {'U5': 'IMU1', 'U6': 'IMU2', 'U7': 'BARO', 'U8': 'MAG'}
_p = json.load(open(os.path.join(HERE, 'placement.json'))); _u = lambda r, a: (_p[r][0] - a, _p[r][0] + a); _v = lambda r, a: (_p[r][1] - a, _p[r][1] + a)
def _front(r, a, n): return (_u(r, a)[0], HALF, _u(r, a)[1], HALF + n)
def _right(r, a, n): return (HALF, _v(r, a)[0], HALF + n, _v(r, a)[1])
def _rear(r, a, n): return (_u(r, a)[0], -HALF - n, _u(r, a)[1], -HALF)
PLUGS = {'PLUG ESC A': _front('J1', 5.5, 10), 'PLUG ESC B': _front('J2', 5.5, 10), 'PLUG QWIIC A': _right('J3', 3.5, 10), 'PLUG QWIIC B': _right('J4', 3.5, 10),
         'PLUG ELRS': _rear('J5', 4.2, 14), 'PLUG AUX (BELOW)': _rear('J6', 5.5, 14), 'PLUG USB-C': _rear('J7', 6, 30), 'SD CARD (BELOW)': _right('J8', 6, 16)}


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
    for name, colour in (('OUTLINE', 7), ('HOLES_D4', 1), ('HARDWARE_MAX_D7_8', 8), ('PARTS_TOP', 5), ('PARTS_BOTTOM', 4), ('SENSORS', 3), ('ANTENNA_KEEPOUT', 6), ('CABLE_ENVELOPES', 30), ('LEDS', 2), ('FIXTURE_PADS_BOTTOM', 1)):
        doc.layers.add(name, color=colour)
    page = doc.modelspace()
    outline(page)
    for ref, height in TALL.items():
        box(page, 'PARTS_BOTTOM' if place[ref][3] == 'B' else 'PARTS_TOP', *geom.court(ref, place[ref]), '%s h%.1f' % (ref, height))
    for ref, name in SENSORS.items():
        box(page, 'SENSORS', *geom.court(ref, place[ref]), name)
    for name, area in PLUGS.items():
        box(page, 'CABLE_ENVELOPES', *area, name)
    for i in range(5, 8):
        box(page, 'LEDS', *geom.court('LED%d' % i, place['LED%d' % i]))
    for ref, part in design.PARTS.items():
        if ref[:2] == 'TP' and place[ref][3] == 'B':
            u, v = place[ref][:2]
            page.add_circle((u, v), .75, dxfattribs={'layer': 'FIXTURE_PADS_BOTTOM'})
            page.add_text(ref + ' ' + part['pins']['1'], height=.5, dxfattribs={'layer': 'FIXTURE_PADS_BOTTOM', 'insert': (u + .85, v - .25)})
    box(page, 'ANTENNA_KEEPOUT', -HALF - 25, _p['U13'][1] - 10, -HALF + 2.6, _p['U13'][1] + 10, 'NO METAL / CARBON')
    doc.saveas(sys.argv[1])


if __name__ == '__main__':
    main()
