"""Artwork of the GPS. usage: silk.py [board.kicad_pcb] - run it again after every change of the layout."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "99 - Tools", "artwork"))
from art import *  # noqa

QWIIC = {'1': 'GND', '2': '3V3', '3': 'SDA', '4': 'SCL'}
SETUP = {'head': 3.2}


def content(a):
    a.pad_row((('TP1', 'PRG'), ('TP2', 'RST'), ('TP3', 'GND'), ('TP4', 'TX'), ('TP5', 'RX'), ('TP6', '3V3')), 'B', 'N')
    # vias between the pads and the parts: the pin names stand in a card beside the connector, the same on both sides
    g = [lines([p, table(list(QWIIC.values()), 2, w, k)], .3) for p in (tag('QWIIC'), tag_small('QWIIC')) for w in (.9, .82, .75) for k in (.5, .4, .6)]
    if not any(a.twins('card QWIIC', g, (21.2, v), 'B', 2, quiet=True) for v in (5.9, -5.9)):
        a.twins('plate QWIIC', [tag('QWIIC'), tag_small('QWIIC')], (21.2, 4.6), 'B', 2)
        g = [table(list(QWIIC.values()), 2, w, k) for w in (.9, .82, .75) for k in (.5, .4, .6)]
        if not a.twins('pin list QWIIC', g, (21.2, -4.8), 'B', 4, quiet=True):
            for s in (-1, 1):
                a.seek('pin list QWIIC', g, [(s * 21.2, -4.8), (s * 21.2, 6.5)], 'B', 3)
    a.seek('FIX', [word('FIX', PIN, PIN_PEN, .22)], [(21.5, -9.4), (21.5, -6.6)], far=1)
    a.marks()


def brand(a):
    a.front([22.6, 20])
    a.front([18, 16], 'B')
    a.name('GPS COMPASS', 'L1+L5 / I2C / REV C', 'F', [(0, -18.5)], 6.4)
    a.seek('logo', [logo(h) for h in (6, 5.8, 5.6, 5.4)], [(0, -13)], 'B', 4, .1, axis='v')


def decorate(a):
    a.rotors()
    a.edge()


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a)), sys.argv[1] if len(sys.argv) > 1 else HERE + '/../ACwing_GPS_C.kicad_pcb', **SETUP))
