"""Artwork of the GPS. usage: silk.py [board.kicad_pcb] - run it again after every change of the layout."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "99 - Tools", "artwork"))
from art import *  # noqa

QWIIC = {'1': 'GND', '2': '3V3', '3': 'SDA', '4': 'SCL'}
SETUP = {'head': 3.2}
ZONES = {'U3': 3}                                       # no ground via moves here: compass


def content(a):
    a.keep_edge()
    a.pad_row((('TP1', 'PRG'), ('TP2', 'RST'), ('TP3', 'GND'), ('TP4', 'TX'), ('TP5', 'RX'), ('TP6', '3V3')), 'B', 'N')
    # vias between the pads and the parts: the pin names stand in a list beside the connector. The two connectors are turned by 180 degrees, so their lists run opposite ways.
    def pair(w, plate_=None):
        return tuple(a.pin_list((r,), QWIIC, 'B', wide=w, plate_=plate_) for r in ('J2', 'J1'))         # left and right as seen from the top
    if not any(a.twins('card QWIIC', [pair(w, tag_small('QWIIC')) for w in (.9, .82, .75)], (20.5, v), 'B', 2.5, .05, quiet=True) for v in (-6.5, 6.5)):
        a.twins('plate QWIIC', [tag_small('QWIIC')], (21.2, 4.6), 'B', 2)
        a.twins('pin list QWIIC', [pair(w) for w in (.9, .82, .75)], (20.5, -6), 'B', 4)
    a.pad_row((('D1', 'FIX'),), 'F')
    a.marks()


def brand(a):
    a.front([22.6, 20])
    a.front([18, 16], 'B')
    a.name('GPS COMPASS', 'L1+L5 / I2C / REV C', 'F', [(0, -16.8)], 7)
    a.seek('logo', [logo(h) for h in (6, 5.8, 5.6, 5.4)], [(0, -13)], 'B', 4, .1, axis='v')


def decorate(a):
    a.rotors()
    a.rim()
    a.echo(14)


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a)), sys.argv[1] if len(sys.argv) > 1 else HERE + '/../ACwing_GPS_C.kicad_pcb', **SETUP))
