"""Mechanical outline of the ESC as DXF (mm, board centre = origin, u right, v front, seen from above).

Usage: python3 mech_dxf.py OUT.dxf          (sizes come from placement.json and the footprints)
"""
import json
import os
import sys

import ezdxf

import geom

HERE = os.path.dirname(os.path.abspath(__file__))
HX, HY, RADIUS, HOLE = 23, 22, 3.5, 15.25
HARDWARE = 3.4                                      # radius: MOSFET lands start 3.40 mm from the hole axis, battery on the top, a phase below
HEIGHT = {'PG-TDSON-8': 1.2, 'R_Shunt_2512_CSS2H': 1.3, 'D_SMB': 2.44, 'L_Bourns-SRN4018': 2.0, 'C_0805_2012Metric': 1.45, 'SOT-23-6': 1.45, 'TSSOP-8_4.4x3mm_P0.65mm': 1.2, 'D_SOD-123F': 1.2}
PADS = {'J2': 'BAT+', 'J3': 'BAT-'}


def box(page, layer, x0, y0, x1, y1, text=''):
    page.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={'layer': layer})
    if text:
        page.add_text(text, height=.7, dxfattribs={'layer': layer, 'insert': (x0 + .2, (y0 + y1) / 2 - .3)})


def outline(page):
    a, b, c, d = HX, HX - RADIUS, HY, HY - RADIUS
    for p, q in (((-b, c), (b, c)), ((a, d), (a, -d)), ((b, -c), (-b, -c)), ((-a, -d), (-a, d))):
        page.add_line(p, q, dxfattribs={'layer': 'OUTLINE'})
    for x, y, start in ((b, d, 0), (-b, d, 90), (-b, -d, 180), (b, -d, 270)):
        page.add_arc((x, y), RADIUS, start, start + 90, dxfattribs={'layer': 'OUTLINE'})
    for x in (-HOLE, HOLE):
        for y in (-HOLE, HOLE):
            page.add_circle((x, y), 2.0, dxfattribs={'layer': 'HOLES_D4'})
            page.add_circle((x, y), HARDWARE, dxfattribs={'layer': 'HARDWARE_MAX_D6_8_NYLON_ONLY'})


def main():
    import design
    place = json.load(open(os.path.join(HERE, 'placement.json')))
    doc = ezdxf.new('R2010', setup=True)
    doc.units = ezdxf.units.MM
    for name, colour in (('OUTLINE', 7), ('HOLES_D4', 1), ('HARDWARE_MAX_D6_8_NYLON_ONLY', 6), ('PARTS_TOP', 5), ('PARTS_BOTTOM', 4), ('WIRE_PADS', 2), ('FIXTURE_PADS_BOTTOM', 1), ('CABLE_ENVELOPES', 30)):
        doc.layers.add(name, color=colour)
    page = doc.modelspace()
    outline(page)
    for ref, part in design.PARTS.items():
        if ref == 'J1' or part['fp'] in HEIGHT:
            box(page, 'PARTS_BOTTOM' if place[ref][3] == 'B' else 'PARTS_TOP', *geom.court(ref, place[ref]), '%s h%.2f' % (ref, 2.95 if ref == 'J1' else HEIGHT[part['fp']]))
        elif part['kind'] == 'PAD' and place[ref][3] == 'F':
            net = list(part['pins'].values())[0]
            box(page, 'WIRE_PADS', *geom.court(ref, place[ref]), PADS.get(ref, net))
    for ref, part in design.PARTS.items():
        if ref[:2] == 'TP' and place[ref][3] == 'B':
            u, v = place[ref][:2]
            page.add_circle((u, v), .5, dxfattribs={'layer': 'FIXTURE_PADS_BOTTOM'})
            page.add_text(list(part['pins'].values())[0], height=.5, dxfattribs={'layer': 'FIXTURE_PADS_BOTTOM', 'insert': (u + .6, v - .25)})
    y = place['J1'][1]                                  # everything leaves at the right edge: battery leads (AWG14, 3.5 mm outside) in front of and behind the plug
    box(page, 'CABLE_ENVELOPES', HX, y - 5, HX + 10, y + 5, 'PLUG FC')
    for ref, name in PADS.items():
        v = place[ref][1]
        box(page, 'CABLE_ENVELOPES', HX, v - 1.75, HX + 15, v + 1.75, name + ' LEAD')
    doc.saveas(sys.argv[1])


if __name__ == '__main__':
    main()
