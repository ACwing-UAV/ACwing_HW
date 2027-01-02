"""Files for assembly at JLCPCB of a board whose main package is for PCBWay (FC, GPS, Flow). The Gerber files are the same for both makers.

usage: python3 jlc_fab.py <project folder> <board name> <output folder>
writes <board>_JLCPCB_BoM.xlsx (parts with their LCSC number) and <board>_JLCPCB_CPL.xlsx (positions in the coordinates of the Gerber files)
"""
import collections
import csv
import json
import os
import re
import subprocess
import sys
import tempfile

import jlc_parts

SIDES = {'top': 'Top', 'bottom': 'Bottom'}


def natural(ref):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', ref)]


def parts_of(generator):
    """Fitted parts of the board, read from its design.py in a process of its own (every board has a module of this name)."""
    code = "import design, json; print(json.dumps({r: p for r, p in design.PARTS.items() if p['kind'] not in ('TP', 'HOLE') and not p['dnp']}, default=str))"
    run = subprocess.run([sys.executable, '-c', code], cwd=generator, check=True, capture_output=True, text=True)
    return json.loads(run.stdout.splitlines()[-1])


def positions(board):
    """Centre, rotation and side of every part as KiCad exports them."""
    path = os.path.join(tempfile.mkdtemp(), 'pos.csv')
    subprocess.run(['cad', 'run', 'kicad-cli', 'pcb', 'export', 'pos', '--format', 'csv', '--units', 'mm', '-o', path, board], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with open(path, encoding='utf-8') as file:
        return {row['Ref']: row for row in csv.DictReader(file)}


def order(mpn):
    """(LCSC number, part to fit, way to get it, remark) for one of our order codes."""
    if mpn in jlc_parts.CODES:
        code, stock = jlc_parts.CODES[mpn]
        return code, mpn, 'JLCPCB parts', 'stock %s on 2026-12-22' % stock if stock else 'check the stock'
    if mpn in jlc_parts.OTHER:
        code, other, stock, why = jlc_parts.OTHER[mpn]
        return code, other, 'JLCPCB parts', 'APPROVED instead of %s: %s; %s' % (mpn, why, 'stock %d on 2026-12-22' % stock if stock else 'check the stock')
    code, why = jlc_parts.BUY[mpn]
    return code, mpn, 'Global sourcing or consigned', why


def rotation(row):
    """Rotation as JLCPCB reads it: counter-clockwise, seen from the side of the part. KiCad counts parts on the bottom from the other side (seen with the ESC order, 2027-01-01).

    The zero position of single packages in the JLCPCB library can still differ: compare pin 1 of every part in the placement preview with the assembly drawing."""
    turn = float(row['Rot'])
    return round((turn if row['Side'] == 'top' else 180 - turn) % 360, 1)


def main():
    project, name, out = sys.argv[1:4]
    parts, place = parts_of(os.path.join(project, 'generator')), positions(os.path.join(project, name + '.kicad_pcb'))
    sys.path.insert(0, os.path.abspath(os.path.join(project, 'generator')))
    from fab import KINDS, maker, sheet
    hand = [r for r, p in parts.items() if p['kind'] == 'ANT' or r in jlc_parts.HAND.get(name, ())]
    groups = collections.OrderedDict()
    for ref in sorted(parts, key=natural):
        groups.setdefault((parts[ref]['mpn'], ref in hand), []).append(ref)
    rows = []
    for (mpn, by_hand), refs in groups.items():
        part, (code, fit, way, note) = parts[refs[0]], order(mpn)
        side = '+'.join(sorted({SIDES[place[r]['Side']] for r in refs}, reverse=True))
        value = part['value'] if part['kind'] != 'IC' and fit == mpn else fit
        rows.append([value, ', '.join(refs), part['fp'], code, len(refs), fit, maker(mpn) if fit == mpn else '', KINDS[part['kind']], side, 'By hand after reflow' if by_hand else way, note])
    sheet(os.path.join(out, name + '_JLCPCB_BoM.xlsx'), 'BoM', ['Comment', 'Designator', 'Footprint', 'JLCPCB Part #', 'Qty', 'Manufacturer part number', 'Manufacturer', 'Description', 'Side', 'Source', 'Notes'],
          rows, [20, 36, 34, 14, 6, 30, 24, 24, 12, 24, 60])
    lines = [[r, round(float(place[r]['PosX']), 3), round(float(place[r]['PosY']), 3), SIDES[place[r]['Side']], rotation(place[r])] for r in sorted(parts, key=natural) if r not in hand]
    sheet(os.path.join(out, name + '_JLCPCB_CPL.xlsx'), 'CPL', ['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'], lines, [12, 12, 12, 10, 10])
    ways = collections.Counter(r[9] for r in rows)
    print(name, 'JLCPCB: parts', len(parts), 'placed', len(lines), 'by hand', hand, dict(ways))


if __name__ == '__main__':
    main()
