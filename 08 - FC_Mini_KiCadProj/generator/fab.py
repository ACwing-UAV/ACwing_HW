"""Production files for PCBWay: Gerber zip, BoM, centroid file and assembly drawing.

Usage: python3 fab.py OUTPUT_DIR          (board and schematic must be checked before)
"""
import collections
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

import design
import geom

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(HERE, '..', 'ACwing_FC_Mini_A.kicad_pcb')
NAME = 'ACwing_FC_Mini_A'
LAYERS = 'F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts'
HALF = 27.5                                   # board half size: the centroid origin is the lower left corner
MAKERS = [('GRM|BLM', 'Murata'), ('CL[0-9]', 'Samsung Electro-Mechanics'), ('CGA', 'TDK'), ('RC0', 'Yageo'), ('0437', 'Littelfuse'), ('XAL', 'Coilcraft'), ('SWPA', 'Sunlord'),
          ('NX2', 'NDK'), ('B3U', 'Omron'), ('SM0', 'JST'), ('TYPE-C', 'HRO (Korean Hroparts)'), ('DM3', 'Hirose'), ('XL-', 'Xinglight'), ('LTST', 'Lite-On'), ('BZT', 'Diodes Inc.')]
KINDS = {'C': 'Capacitor MLCC', 'R': 'Resistor 1 %', 'FB': 'Ferrite bead', 'L': 'Power inductor', 'F': 'Fuse', 'D': 'Diode', 'DD': 'Dual diode', 'TVS': 'TVS diode', 'PMOS': 'P-channel MOSFET',
         'NMOS': 'N-channel MOSFET', 'XTAL': 'Crystal', 'SW': 'Tact switch', 'LED': 'LED', 'IC': 'Integrated circuit / connector'}
POLAR = ('IC', 'D', 'DD', 'TVS', 'PMOS', 'NMOS', 'LED')      # pin 1 is marked on the drawing
NOTES = {'U13': 'Antenna end must sit at the board edge. MSL 3: bake if the bag was open', 'U7': 'Pressure port: no board wash, no coating, keep the hole clean', 'U8': 'Magnetometer: no magnetic tools',
         'C1': 'Soft termination required, do not replace with a standard part', 'LED1': 'Pin 1 = DO; check the polarity mark on the drawing', 'L1': 'No replacement without approval',
         'Y1': '8 pF, ESR 200 ohm max', 'U2': 'Exact version: DCP3601NMR (not CMR, CDMR, NDMR)'}


def natural(ref):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', ref)]


def maker(mpn):
    return next((m for p, m in MAKERS if re.match(p, mpn)), 'STMicroelectronics')


def fitted():
    """Parts that are soldered by the assembler."""
    return {r: p for r, p in design.PARTS.items() if p['kind'] not in ('TP', 'HOLE') and not p['dnp']}


def sheet(path, title, head, rows, widths):
    book = Workbook()
    page = book.active
    page.title = title
    page.append(head)
    for row in rows:
        page.append(row)
    for cell in page[1]:
        cell.font, cell.fill = Font(bold=True, color='FFFFFF'), PatternFill('solid', fgColor='1F3864')
    for row in page.iter_rows():
        for cell in row:
            cell.alignment = Alignment(vertical='top', wrap_text=True)
    for i, w in enumerate(widths):
        page.column_dimensions[chr(65 + i)].width = w
    page.freeze_panes = 'A2'
    book.save(path)


def bom(out, parts, place):
    groups = collections.OrderedDict()
    for ref in sorted(parts, key=natural):
        groups.setdefault(parts[ref]['mpn'], []).append(ref)
    rows = []
    for i, (mpn, refs) in enumerate(groups.items(), 1):
        p = parts[refs[0]]
        sides = {place[r][3] for r in refs}
        note = NOTES.get(refs[0], 'Equivalent allowed: same value, size, voltage and dielectric' if p['kind'] in 'CR' else '')
        rows.append([i, len(refs), ', '.join(refs), mpn if p['kind'] == 'IC' else p['value'], mpn, maker(mpn), p['fp'], KINDS[p['kind']], 'SMD', '+'.join({'T': 'Top', 'B': 'Bottom'}[s] for s in sorted(sides, reverse=True)), note])
    sheet(os.path.join(out, NAME + '_BoM.xlsx'), 'BoM', ['Item', 'Qty', 'Designator', 'Value', 'Manufacturer part number', 'Manufacturer', 'Package', 'Description', 'Type', 'Side', 'Notes'],
          rows, [6, 6, 36, 20, 30, 24, 34, 24, 8, 12, 46])
    return len(rows)


def centroid(out, parts, place):
    for side, name in (('T', 'Top'), ('B', 'Bottom')):
        rows = [[r, round(place[r][0] + HALF, 3), round(place[r][1] + HALF, 3), name, place[r][2] % 360, parts[r]['mpn']] for r in sorted(parts, key=natural) if place[r][3] == side]
        sheet(os.path.join(out, '%s_CPL_%s.xlsx' % (NAME, name.lower())), name, ['Designator', 'Mid X (mm)', 'Mid Y (mm)', 'Layer', 'Rotation', 'Part number'], rows, [12, 12, 12, 10, 10, 32])


def drawing(out, parts, place):
    """One page per side, seen from that side: names, pads, filled pad = pin 1 (cathode of diodes and LEDs)."""
    page = canvas.Canvas(os.path.join(out, NAME + '_assembly.pdf'), pagesize=A4)
    k = 3.4 * mm
    for side, name in (('T', 'TOP'), ('B', 'BOTTOM (seen from below)')):
        sign = 1 if side == 'T' else -1
        X, Y = (lambda u: A4[0] / 2 + sign * u * k), (lambda v: A4[1] / 2 + v * k)
        page.setFont('Helvetica-Bold', 13)
        page.drawString(12 * mm, A4[1] - 14 * mm, '%s - assembly drawing - %s' % (NAME, name))
        page.setFont('Helvetica', 8)
        page.drawString(12 * mm, A4[1] - 19 * mm, 'Filled pad = pin 1 (cathode of diodes and LED5, LED6). Front edge (ESC connectors) up. Scale 3.4 : 1. The board has no reference designators on purpose.')
        page.setLineWidth(1)
        page.roundRect(X(-HALF) if sign > 0 else X(HALF), Y(-HALF), 2 * HALF * k, 2 * HALF * k, 3.5 * k)
        page.setLineWidth(.4)
        for u in (-22.5, 22.5):
            for v in (-22.5, 22.5):
                page.circle(X(u), Y(v), 2 * k)
        for ref in sorted(parts, key=natural):
            if place[ref][3] != side:
                continue
            for num, u, v, w, h, _ in geom.pads(ref, place[ref]):
                page.setFillGray(.25 if str(num) == '1' and parts[ref]['kind'] in POLAR else .87)
                page.rect(X(u) - w * k / 2, Y(v) - h * k / 2, w * k, h * k, stroke=0, fill=1)
            x0, y0, x1, y1 = geom.court(ref, place[ref])
            page.setStrokeColorRGB(.1, .3, .75)
            page.rect(min(X(x0), X(x1)), Y(y0), (x1 - x0) * k, (y1 - y0) * k)
            wide = x1 - x0 >= y1 - y0
            size = min(9, max(x1 - x0, y1 - y0) * k / (.62 * len(ref)), .8 * min(x1 - x0, y1 - y0) * k)
            page.saveState()
            page.translate((X(x0) + X(x1)) / 2, (Y(y0) + Y(y1)) / 2)
            page.rotate(0 if wide else 90)
            page.setFont('Helvetica-Bold', size)
            page.setFillColorRGB(.8, 0, 0)
            page.drawCentredString(0, -.35 * size, ref)
            page.restoreState()
            page.setStrokeGray(0)
            page.setFillGray(0)
        page.showPage()
    page.save()


def kicad(*args):
    subprocess.run(['cad', 'run', 'kicad-cli', 'pcb', 'export', *args], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def gerbers(out):
    tmp = tempfile.mkdtemp()
    kicad('gerbers', '--no-protel-ext', '-l', LAYERS, '-o', tmp + '/', BOARD)
    kicad('drill', '--excellon-separate-th', '--excellon-units', 'mm', '-o', tmp + '/', BOARD)
    kicad('ipcd356', '-o', os.path.join(tmp, NAME + '.d356'), BOARD)
    with zipfile.ZipFile(os.path.join(out, NAME + '_gerber.zip'), 'w', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(os.listdir(tmp)):
            z.write(os.path.join(tmp, f), f)
    shutil.rmtree(tmp)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    place, parts = json.load(open(os.path.join(HERE, 'placement.json'))), fitted()
    missing = [r for r, p in parts.items() if not p['mpn'] or r not in place]
    if missing:
        sys.exit('no order code or position: %s' % missing)
    lines = bom(out, parts, place)
    centroid(out, parts, place)
    drawing(out, parts, place)
    gerbers(out)
    print('parts %d, BoM lines %d, bottom %d' % (len(parts), lines, sum(place[r][3] == 'B' for r in parts)))


if __name__ == '__main__':
    main()
