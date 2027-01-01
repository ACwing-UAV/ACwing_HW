"""Plain boxes (body size, mm) for the parts of the ESC that have no STEP model. Usage: cad run step_boxes.py OUT_FOLDER"""
import sys
from pathlib import Path

from build123d import Align, Box, export_step

BODIES = {'R_0603_1608Metric': (1.6, .8, .45), 'PG-TDSON-8': (5.15, 6.15, 1.2), 'QFN-28_4x4mm': (4, 4, .8), 'VQFN-24_4x4mm': (4, 4, 1), 'R_Shunt_2512_CSS2H': (6.5, 3.4, 2.1),
          'D_SMB': (5.4, 3.6, 2.44), 'D_SOD-123F': (3.6, 1.6, 1.1), 'L_Bourns-SRN4018': (4, 4, 2.0),
          'TSSOP-8_4.4x3mm_P0.65mm': (6.4, 3, 1.2), 'R_Array_Convex_4x0402': (1, 2, .45)}

folder = Path(sys.argv[1])
folder.mkdir(parents=True, exist_ok=True)
for name, (x, y, z) in BODIES.items():
    export_step(Box(x, y, z, align=(Align.CENTER, Align.CENTER, Align.MIN)), str(folder / (name + '.step')))
