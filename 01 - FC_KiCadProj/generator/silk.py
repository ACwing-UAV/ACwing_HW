"""Artwork of the FC. usage: silk.py [board.kicad_pcb] - run it again after every change of the layout."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "99 - Tools", "artwork"))
from art import *  # noqa

# Choice of the owner: connector cards with a mark at pin 1, names of LEDs, test and buzzer pads, board name, logos, flight direction, rotors, gold rim with white echo. No pin lists.
SETUP = {'head': 3.4}
ZONES = {'U1': 1.5, 'U8': 2.5}                         # no ground via moves here: converter, compass
SIZES = [dict(h=.85, pen=.16, high=1.15, wide=.8, end_=.32, gap=.2)] + [dict(h=.8, pen=.15, high=1.1, wide=w, end_=.28, gap=.19) for w in (.85, .78, .75, .72)]
PADS = [('TP1', 'DIO'), ('TP2', 'CLK'), ('TP6', 'BLE|DIO', 'BLE DIO'), ('TP7', 'BLE CLK', 'BLE|CLK'), ('TP8', 'BLE RST', 'BLE|RST'), ('TP3', 'RST'), ('TP4', '3V3'), ('TP5', 'GND'), ('TP9', '5V'), ('TP10', 'GND'),
        ('TP13', 'TX'), ('TP14', 'RX')]


def content(a):
    corners = unary_union([box(min(s * 14, s * 24), 14, max(s * 14, s * 24), 24) for s in (1, -1)])
    # pin 1 and connector names first: they follow the rules of the family
    a.pin_one(('J1', 'J2', 'J3', 'J4', 'J5', 'J6'))
    a.pad_row((('LED7', 'ERR'), ('LED6', 'STAT'), ('LED5', 'PWR')), 'F', 'N', apart=.3)
    a.name_cards({'J1': ('ESC A', 'left'), 'J2': ('ESC B', 'right'), 'J3': ('QWIIC A', 'front'), 'J4': ('QWIIC B', 'rear'), 'J5': ('ELRS', 'left'), 'J7': ('USB', 'right'), 'J6': ('AUX', 'left')}, SIZES, pairs=[('J1', 'J2')])
    a.keep_edge(1.1, corners)                           # room for the echo
    a.keep_edge(.75, unary_union([box(-24, -24, 24, -10.5), box(-24, 10, 24, 24)]))     # room for the rim
    a.keep_holes()
    # top: logo and board name on one axis; bottom: the logo in the free field between the test pads and the edge
    text = [lines([word('FC', TITLE * k, TITLE_PEN * k, .3), word('REV A', DATA * d, DATA_PEN, .3)], .6) for k, d in ((1.5, 1.15), (1.4, 1.1), (1.2, 1))]
    a.name('FC', 'REV A', 'F', [(-15 + i * .05 * s, -3.75) for i in range(6) for s in (1, -1)], 5.9, .6, step=.05, text=text)
    a.seek('logo', [logo(h) for h in (5.6, 5.5, 5.4)], [(-19.3, -4.25)], 'B', .4, .05)       # middle of the field; lower down the vias of SENS_SDA and 3V3_S stand in it
    for r, *n in PADS:
        a.pad_name(r, *n, space=.2)
    a.pad_name('TP11', 'BUZ+', prefer='N', wides=(.85,))
    a.pad_name('TP12', 'BUZ-', prefer='N', wides=(.85,))


def brand(a):
    a.front(None, 'F', corners=(19.4, 20), same=True)   # one pair for both sides, at the same place


def decorate(a):
    a.rim()
    a.echo(16)
    a.blades()


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a)), sys.argv[1] if len(sys.argv) > 1 else HERE + '/../ACwing_FC.kicad_pcb', **SETUP))
