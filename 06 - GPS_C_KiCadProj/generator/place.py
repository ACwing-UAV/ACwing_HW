"""Placement in the board frame: u right, v forward, origin in the board centre, side T / B. Writes placement.json."""
import json, os
M = (-1.5, 0)                                                                     # centre of the GNSS module
RFV = -15.0                                                                       # height of the antenna line
POS = {
    'ANT1': (0, 0, 0, 'T'), 'U1': (*M, 180, 'B'),
    'C12': (-.95, RFV - .98, 270, 'B'), 'C10': (-2.45, RFV, 180, 'B'), 'L1': (-4.4, RFV, 180, 'B'), 'U2': (-6.0, RFV, 0, 'B'), 'FL1': (-7.85, RFV + .4, 180, 'B'), 'C11': (-9.6, -11.8, 90, 'B'),
    'C14': (-7.25, -16.9, 180, 'B'), 'C13': (-7.25, -18.0, 180, 'B'), 'FB1': (-5.1, -18.0, 180, 'B'),
    'C4': (6.0, -1.1, 0, 'B'), 'R5': (6.0, -2.2, 180, 'B'), 'C3': (6.0, -3.3, 0, 'B'), 'C2': (8.4, -2.2, 90, 'B'), 'R6': (6.0, 2.2, 180, 'B'), 'R8': (-8.5, -1.1, 180, 'B'),
    'U3': (0, 23, 0, 'B'), 'C6': (0, 24.95, 0, 'B'), 'C7': (2.3, 22.6, 0, 'B'),
    'J1': (24.4, 0, 270, 'B'), 'J2': (-24.4, 0, 90, 'B'), 'C1': (18.6, 0, 90, 'B'),
    'R2': (12.5, 1.1, 0, 'B'), 'D1': (18.0, -8.0, 0, 'T'),
    **{'TP%d' % (i + 1): (1.5 + 2.6 * i, -20.5, 0, 'B') for i in range(6)},
    **{'H%d' % (i + 1): (x * 22.5, y * 22.5, 0, 'T') for i, (x, y) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))},
    'FID1': (-14.5, 22.5, 0, 'B'), 'FID2': (14.5, 22.5, 0, 'B'), 'FID3': (-14.5, -22.5, 0, 'B'), 'FID4': (-16.5, 13.5, 0, 'T'), 'FID5': (16.5, -13.5, 0, 'T')}
if __name__ == '__main__': json.dump(POS, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'), 'w'), indent=0); print('placed', len(POS))
