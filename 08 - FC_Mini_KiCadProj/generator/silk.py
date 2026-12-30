"""Artwork of the FC Mini. usage: silk.py [board.kicad_pcb] - run it again after every change of the layout."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "99 - Tools", "artwork"))
from art import *  # noqa

# Choice of the owner: connector cards with a mark at pin 1, names of LEDs, test and buzzer pads, board name, logos, flight direction, rotors, gold rim with white echo. No pin lists.
SETUP = {'head': 3.4}
ZONES = {'U1': 1.5, 'U8': 2.5}                         # no ground via moves here: converter, compass
SIZES = [dict(h=.95, pen=.18, high=1.25, wide=w) for w in (1, .92, .85)] + [dict(h=.85, pen=.16, high=1.15, wide=w) for w in (1, .92, .85)] + [dict(h=.8, pen=.15, high=1.1, wide=w, end_=.32, gap=.22) for w in (1, .92, .85, .78)]
PADS = [('TP1', 'DIO'), ('TP2', 'CLK'), ('TP6', 'BLE|DIO', 'BLE DIO'), ('TP7', 'BLE CLK', 'BLE|CLK'), ('TP8', 'BLE RST', 'BLE|RST'), ('TP3', 'RST'), ('TP4', '3V3'), ('TP5', 'GND'), ('TP9', '5V'), ('TP10', 'GND'),
        ('TP13', 'TX'), ('TP14', 'RX')]


def content(a):
    corners = unary_union([box(min(s * 14, s * 24), 14, max(s * 14, s * 24), 24) for s in (1, -1)])
    a.keep_edge(1.1, corners)                           # room for the echo
    a.keep_edge(.75, unary_union([box(-24, -24, 24, -10.5), box(-24, 10, 24, 24)]))     # room for the rim
    a.keep_holes()
    # bottom: the largest logo that leaves every pad name beside it its place
    def logo_and_names(h, at):
        return a.sign('B', [at], h, .2, h, step=.05) and None not in [a.pad_name(r, *n, side='B', space=.2, prefer='S' if r in ('TP6', 'TP8') else 'SNEW', quiet=True) for r, *n in PADS]
    if not a.attempt([lambda h=h, at=at: logo_and_names(h, at) for h, at in ((5.8, (-12, -7.9)), (5.7, (-12, -7.9)), (5.6, (-13.35, -7.6)), (5.6, (-11.9, -7.9)), (5.4, (-12.95, -7.6)))]):
        for r, *n in PADS:
            a.pad_name(r, *n, space=.2)
        a.sign('B', [(-13.4, -7.8)], 6.4, 2, step=.05)
    a.pin_one(('J1', 'J2', 'J3', 'J4', 'J5', 'J6'))
    a.size = a.cards({'QWIIC A': ('F', (18, 2.6), 1.6), 'QWIIC B': ('F', (19.4, -5.5), 1.2),
                      'ELRS': ('F', (-12.4, -20.6), 1.2), 'AUX': ('B', (-12, -20.6), 1.2), 'USB': ('F', (11.2, -18.65), .5)}, SIZES, pairs=[('ESC A', 'ESC B', (13.9, 20.8), 1.2)])
    a.pad_row((('LED7', 'ERR'), ('LED6', 'STAT'), ('LED5', 'PWR')), 'F', 'N', apart=.3)
    a.pad_name('TP11', 'BUZ+', prefer='N', wides=(.85,))
    a.pad_name('TP12', 'BUZ-', prefer='N', wides=(.85,))


def brand(a):
    # top: logo and board name on one axis, equally wide
    text = [lines([fit('FC MINI', TITLE * k, TITLE_PEN * k, w), word('REV A', DATA * k, DATA_PEN, .3)], .55) for k in (1.12, 1) for w in (6.6, 6.25, 6.1, 5.9, 5.7)]
    a.name('FC MINI', 'REV A', 'F', [(-14.45 + i * .05 * s, -3.95) for i in range(8) for s in (1, -1)], 6.4, 1, step=.05, text=text)
    a.front(None, 'F', corners=(19.4, 20), same=True)   # one pair for both sides, at the same place


def decorate(a):
    a.rim()
    a.echo(16)
    a.blades()


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a)), sys.argv[1] if len(sys.argv) > 1 else HERE + '/../ACwing_FC_Mini_A.kicad_pcb', **SETUP))
