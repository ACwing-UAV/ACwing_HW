"""Placement in the board frame: u right, v forward, origin in the board centre, side T / B. Writes placement.json."""
import json, os
PIN = (0, -2.5)                                                                   # antenna pin, 2.5 mm behind the board centre
M = (10.7, PIN[1] + 3.3)                                                          # centre of the GNSS module: RF_IN looks at the antenna pin
POS = {
    'ANT1': (0, 0, 0, 'T'), 'U1': (*M, 180, 'B'),
    'C12': (1.5, PIN[1] - .98, 270, 'B'), 'C10': (2.87, PIN[1], 0, 'B'), 'C11': (4.24, PIN[1] - .98, 270, 'B'),
    'C4': (18.2, M[1] - 1.1, 0, 'B'), 'C3': (18.2, M[1] - 3.3, 0, 'B'), 'C2': (18.4, M[1] - 5.6, 0, 'B'), 'R6': (18.2, M[1] + 2.2, 180, 'B'),
    'U3': (0, 20.9, 0, 'B'), 'C6': (0, 22.75, 0, 'B'), 'C7': (2.3, 20.5, 0, 'B'),
    'J1': (24.4, 0, 270, 'B'), 'J2': (-24.4, 0, 90, 'B'), 'C1': (18.6, 4.9, 0, 'B'),
    'R2': (18.2, M[1] + 1.1, 0, 'B'), 'D1': (18.0, -8.0, 0, 'T'),
    **{'TP%d' % (i + 1): (1.5 + 2.6 * i, -20.5, 0, 'B') for i in range(6)},
    **{'H%d' % (i + 1): (x * 22.5, y * 22.5, 0, 'T') for i, (x, y) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1)))},
    'FID1': (-14.5, 22.5, 0, 'B'), 'FID2': (14.5, 22.5, 0, 'B'), 'FID3': (-14.5, -22.5, 0, 'B'), 'FID4': (-16.5, 13.5, 0, 'T'), 'FID5': (16.5, -13.5, 0, 'T')}
if __name__ == '__main__': json.dump(POS, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'), 'w'), indent=0); print('placed', len(POS))
