"""Production files for JLCPCB: Gerber zip, BoM, centroid file and assembly drawing.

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
import plan

HERE = os.path.dirname(os.path.abspath(__file__))
BOARD = os.path.join(HERE, '..', 'ACwing_ESC.kicad_pcb')
NAME = 'ACwing_ESC'
LAYERS = 'F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Paste,B.Paste,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts'
MAKERS = [('GRM', 'Murata'), ('RC0|YC1', 'Yageo'), ('ASR', 'Yezhan'), ('FNR', 'cjiang (Changjiang)'), ('CR0', 'Ever Ohms'), ('0402WG', 'Uniroyal'), ('SM0', 'JST'), ('PMEG', 'Nexperia'), ('SMBJ', 'Littelfuse'), ('BSC', 'Infineon'), ('AT32', 'Artery'), ('DRV|LMR|INA', 'Texas Instruments')]
KINDS = {'RA': 'Resistor array 4 x 0402, 1 %', 'C': 'Capacitor MLCC', 'R': 'Resistor 1 %', 'L': 'Power inductor', 'D': 'Diode', 'TVS': 'TVS diode', 'FET': 'Power MOSFET', 'BJT': 'Bipolar transistor', 'LED': 'LED', 'IC': 'Integrated circuit',
         'CONN': 'Connector'}
POLAR = ('IC', 'D', 'TVS', 'FET', 'BJT', 'LED', 'CONN')      # pin 1 is marked on the drawing
NOTES = {'R1': 'Current shunts 0.2 mOhm, 6 W. No alternative approved: another value changes the current scale', 'Q11': 'Thermal pad below the package: check the solder joints by X-ray', 'D2': 'Approved alternative: PMEG6010CEH,115 (C110797); any 60 V 1 A Schottky in SOD-123F or SOD-123W', 'L1': 'Approved alternative: APV ANR4018T330M (C7427100)', 'R8': 'Bleeder', 'U1': 'Same chip in tubes allowed: INA240A3PW. No other gain (A1, A2, A4)',
         'U11': 'Exposed pad on resin-filled, capped vias', 'U12': 'Exposed pad on resin-filled, capped vias', 'RN11': '1 %'}


def natural(ref):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', ref)]


def maker(mpn):
    return next((m for p, m in MAKERS if re.match(p, mpn)), '?')


def fitted():
    """Parts that are soldered by the assembler."""
    return {r: p for r, p in design.PARTS.items() if p['kind'] not in ('TP', 'HOLE', 'PAD') and not p['dnp']}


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
        note = NOTES.get(refs[0], 'Equivalent allowed: same value, size, voltage and dielectric' if p['kind'] in ('C', 'R', 'RA') else '')
        rows.append([mpn if p['kind'] == 'IC' else p['value'], ', '.join(refs), p['fp'], p['lcsc'], len(refs), mpn, maker(mpn), KINDS[p['kind']], '+'.join({'F': 'Top', 'B': 'Bottom'}[s] for s in sorted(sides, reverse=True)), note])
    sheet(os.path.join(out, NAME + '_BoM.xlsx'), 'BoM', ['Comment', 'Designator', 'Footprint', 'JLCPCB Part #', 'Qty', 'Manufacturer part number', 'Manufacturer', 'Description', 'Side', 'Notes'],
          rows, [20, 36, 34, 14, 6, 30, 24, 24, 12, 46])
    return len(rows)


LIBRARY_TURN = {'U1': -90, 'U2': 180, 'U3': 180}      # zero position of these packages in the JLCPCB library differs from ours (seen in the placement preview, 2027-01-01)


def jlc_rotation(ref, spot):
    """Rotation as JLCPCB reads it: counter-clockwise, seen from the side of the part. KiCad counts parts on the bottom from the other side."""
    turn = spot[2] if spot[3] == 'F' else 180 - spot[2]
    return (turn + LIBRARY_TURN.get(ref, 0)) % 360


def centroid(out, parts, place):
    """One file for both sides, in the coordinates of the Gerber files (KiCad page: board centre at 150, -100); rotation for the JLCPCB library."""
    rows = [[r, round(150 + place[r][0], 3), round(place[r][1] - 100, 3), {'F': 'Top', 'B': 'Bottom'}[place[r][3]], jlc_rotation(r, place[r])] for r in sorted(parts, key=natural)]
    sheet(os.path.join(out, NAME + '_CPL.xlsx'), 'CPL', ['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'], rows, [12, 12, 12, 10, 10])


def drawing(out, parts, place):
    """One page per side, seen from that side: names, pads, filled pad = pin 1 (cathode of diodes and LEDs)."""
    page = canvas.Canvas(os.path.join(out, NAME + '_assembly.pdf'), pagesize=A4)
    k = 4.0 * mm
    for side, name in (('F', 'TOP'), ('B', 'BOTTOM (seen from below)')):
        sign = 1 if side == 'F' else -1
        X, Y = (lambda u: A4[0] / 2 + sign * u * k), (lambda v: A4[1] / 2 + v * k)
        page.setFont('Helvetica-Bold', 13)
        page.drawString(12 * mm, A4[1] - 14 * mm, '%s - assembly drawing - %s' % (NAME, name))
        page.setFont('Helvetica', 8)
        page.drawString(12 * mm, A4[1] - 19 * mm, 'Filled pad = pin 1 (cathode of diodes and LED). Front edge (motors M4, M2) up. Scale 4 : 1. The board has no reference designators on purpose.')
        page.setLineWidth(1)
        path = page.beginPath(); O = plan.OUTL; path.moveTo(X(O[0][0]), Y(O[0][1])); [path.lineTo(X(a), Y(b)) for a, b in O[1:]]; path.close(); page.drawPath(path)
        page.setLineWidth(.4)
        for u in (-15.25, 15.25):
            for v in (-15.25, 15.25):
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
