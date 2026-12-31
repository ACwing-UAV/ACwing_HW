"""Do the position files lie on the copper of the Gerber files? Every part centre must be inside the outline, and the pads of the paste layer round it.

usage: python3 check_package.py <production folder> [...]       exit 1 when a file does not fit
"""
import glob
import re
import sys
import zipfile

import openpyxl

MARGIN = 0.5        # mm: parts at the edge
NEAR = 9.0          # mm: paste opening nearest to a part centre (large connectors)


def points(text):
    return [(int(x) / 1e6, int(y) / 1e6) for x, y in re.findall(r'^X(-?\d+)Y(-?\d+)', text, re.M)]


def main():
    bad = 0
    for folder in sys.argv[1:]:
        with zipfile.ZipFile(glob.glob(folder + '/*_gerber.zip')[0]) as z:
            read = {k: points(z.read(next(n for n in z.namelist() if k in n)).decode()) for k in ('Edge_Cuts', 'F_Paste', 'B_Paste')}
        xs, ys = zip(*read['Edge_Cuts'])
        for path in sorted(glob.glob(folder + '/*_CPL*.xlsx')):
            rows = list(openpyxl.load_workbook(path).active.values)[1:]
            out = [r[0] for r in rows if not (min(xs) - MARGIN < r[1] < max(xs) + MARGIN and min(ys) - MARGIN < r[2] < max(ys) + MARGIN)]
            far = [r[0] for r in rows if min(((x - r[1]) ** 2 + (y - r[2]) ** 2) ** .5 for x, y in read[r[3][0].replace('T', 'F') + '_Paste']) > NEAR]
            bad += bool(out or far)
            print('BAD' if out or far else 'ok ', path.split('/')[-1], len(rows), 'parts', out[:6], far[:6])
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
