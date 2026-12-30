"""Placement in the board frame: u right, v forward, origin in the board centre, side T / B. Writes placement.json."""
import json, os
from design import HALF, HOLE
PIN = (-2.5, 0)                                                                   # antenna pin, 2.5 mm left of the board centre: leaves room for the module and J1
M = (PIN[0] + 10.7, PIN[1] + 3.3)                                                 # centre of the GNSS module: RF_IN looks at the antenna pin
Q, C, F = HALF - 3.1, M[0] + 7.5, HALF - 3.5                                      # connectors, column of small parts, fiducials
S = (0, HALF - 3.25)                                                              # compass at the front edge, between the two connectors
POS = {
    'ANT1': (0, 0, 270, 'T'), 'U1': (*M, 180, 'B'),
    'C12': (PIN[0] + 1.5, PIN[1] - .98, 270, 'B'), 'C10': (PIN[0] + 2.87, PIN[1], 0, 'B'), 'C11': (PIN[0] + 4.24, PIN[1] - .98, 270, 'B'),
    'C4': (C, M[1] - 1.1, 0, 'B'), 'C3': (C, M[1] - 3.3, 0, 'B'), 'C2': (C + .2, M[1] - 5.6, 0, 'B'), 'R6': (C, M[1] + 2.2, 180, 'B'),
    'U3': (*S, 0, 'B'), 'C6': (0, S[1] + 1.85, 0, 'B'), 'C7': (2.3, S[1] - .4, 0, 'B'),
    'J1': (Q, 0, 270, 'B'), 'J2': (-Q, 0, 90, 'B'), 'C1': (C + .4, M[1] + 4.1, 0, 'B'),
    'R2': (HALF - 2.8, -6.0, 0, 'B'), 'D1': (HALF - 3.5, -8.0, 0, 'T'),
    **{'TP%d' % (i + 1): (2.6 * i - 6.5, 3.2 - HALF, 0, 'B') for i in range(6)},
    **{'H%d' % (i + 1): (x * HOLE, y * HOLE, 0, 'T') for i, (x, y) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))},
    'FID1': (-F, F, 0, 'B'), 'FID2': (F, F, 0, 'B'), 'FID3': (-F, -F, 0, 'B'), 'FID4': (-F, F, 0, 'T'), 'FID5': (F, -F, 0, 'T')}
POS = {r: (round(p[0], 3), round(p[1], 3), *p[2:]) for r, p in POS.items()}
if __name__ == '__main__': json.dump(POS, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'), 'w'), indent=0); print('placed', len(POS))
