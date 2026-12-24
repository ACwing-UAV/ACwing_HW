"""Placement in the board frame: u right, v forward (connectors = front of the drone), origin in the board centre, side T / B. Writes placement.json.
Decoupling first, then symmetry about u = 0."""
import json, os
from silk_areas import PADS_V
POS = {
    'J1': (-6.3, 8.95, 180, 'T'), 'J2': (6.3, 8.95, 180, 'T'), 'U1': (0, -6.2, 0, 'T'), 'U3': (0, .8, 0, 'T'), 'H1': (-8, .4, 0, 'T'), 'H2': (8, .4, 0, 'T'),
    'D1': (0, 9.45, 180, 'T'), 'U4': (0, 6.6, 0, 'T'), 'C12': (-2.72, 5.15, 180, 'T'), 'R11': (2.72, 5.15, 180, 'T'), 'C14': (-2.0, 4.15, 180, 'T'), 'R12': (2.0, 4.15, 0, 'T'),
    'C13': (-3.75, 3.2, 90, 'T'), 'C10': (-1.2, 3.0, 0, 'T'), 'R9': (1.2, 3.0, 0, 'T'), 'C11': (-3.75, .2, 270, 'T'), 'R2': (3.75, .2, 270, 'T'),
    'C3': (-4.3, -4.3, 180, 'T'), 'C5': (-4.3, -5.45, 180, 'T'), 'C7': (-4.3, -6.7, 180, 'T'), 'C6': (-4.85, -8.25, 180, 'T'), 'R4': (-4.3, -9.45, 0, 'T'),
    'C1': (-7.3, -3.74, 180, 'T'), 'C2': (-7.3, -5.225, 180, 'T'), 'C4': (-7.3, -6.7, 180, 'T'), 'R1': (5.2, -3.3, 180, 'T'),
    'C9': (7.5, -3.9, 0, 'T'), 'U2': (7.5, -5.1, 0, 'T'), 'C8': (7.5, -6.45, 180, 'T'), 'R5': (5.2, -4.5, 0, 'T'), 'R6': (5.2, -5.7, 180, 'T'),
    'FID1': (-8.2, -10.1, 0, 'T'), 'FID2': (8.2, -10.1, 0, 'T'),
    **{'TP%d' % (i + 1): (5.08 - 2.54 * i, PADS_V, 0, 'B') for i in range(5)}}
if __name__ == '__main__': json.dump(POS, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'placement.json'), 'w'), indent=0); print('placed', len(POS))
