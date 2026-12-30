"""Artwork of the FC Mini. usage: silk.py [board.kicad_pcb] - run it again after every change of the layout."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "99 - Tools", "artwork"))
from art import *  # noqa

# Choice of the owner: only connector names, board name, logos, names of the test and buzzer pads, flight direction, edge.
SETUP = {'head': 3.4}
NAME = {}                                               # connector names: one size for all, see label()


def label(s):
    """Connector name: white letters, the same size everywhere; the largest that finds room beside every connector."""
    if s not in NAME:
        NAME[s] = word(s, .95, .18, .24, .85)
    return NAME[s]


def content(a):
    a.keep_edge()
    # top: logo and board name on one axis, equally wide; bottom: the logo alone, as large as the vias allow
    text = [lines([fit('FC MINI', TITLE * k, TITLE_PEN * k, w), word('REV A', DATA * k, DATA_PEN, .3)], .55) for k in (1.12, 1) for w in (6.25, 6.1, 5.9, 5.7)]
    a.name('FC MINI', 'REV A', 'F', [(-14.45 + i * .05 * s, -3.95) for i in range(8) for s in (1, -1)], 5.4, 1, step=.05, text=text)
    a.sign('B', [(-13, -8.2)], 7, 1, step=.05)
    a.front(None, 'F', corners=(18.3, 20), same=True)   # one pair for both sides, at the same place
    a.twins('names ESC', [(label('ESC A'), label('ESC B'))], (13.6, 20.6), 'F', 1.2, .05)
    for name, at, far in (('QWIIC A', (18.6, 3.1), .9), ('QWIIC B', (19.8, -5.5), .5), ('ELRS', (-11.6, -20.4), 1.2), ('USB', (11.2, -19.2), 1.2)):
        a.seek('name ' + name, [label(name)], [at], 'F', far, .05)
    a.seek('name AUX', [label('AUX')], [(-11.3, -20.4)], 'B', 1.2, .05)
    a.pad_name('TP11', 'BUZ+', prefer='N', wides=(.85,))
    a.pad_name('TP12', 'BUZ-', prefer='S', wides=(.85,))
    for r, *n in (('TP1', 'DIO'), ('TP2', 'CLK'), ('TP3', 'RST'), ('TP4', '3V3'), ('TP5', 'GND'), ('TP9', '5V'), ('TP10', 'GND'), ('TP13', 'TX'), ('TP14', 'RX'),
                  ('TP6', 'BLE|DIO', 'BLE DIO'), ('TP7', 'BLE CLK', 'BLE|CLK'), ('TP8', 'BLE RST', 'BLE|RST')):
        a.pad_name(r, *n, space=.2, prefer='S' if r in ('TP6', 'TP8') else 'SNEW')


def brand(a):
    pass


def decorate(a):
    a.rim()


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a)), sys.argv[1] if len(sys.argv) > 1 else HERE + '/../ACwing_FC_Mini_A.kicad_pcb', **SETUP))
