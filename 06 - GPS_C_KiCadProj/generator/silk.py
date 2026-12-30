"""Artwork of the GPS. usage: silk.py [board.kicad_pcb] - run it again after every change of the layout."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "99 - Tools", "artwork"))
from art import *  # noqa

QWIIC = {'1': 'GND', '2': '3V3', '3': 'SDA', '4': 'SCL'}
SETUP = {'head': 3.2}
ZONES = {'U3': 3}                                       # no ground via moves here: compass
ROOM = [(17, 3.5, 23.5, 6), (-23.5, 3.5, -17, 6), (-6, -13, 6, -3)]      # only the ground vias below the connector names and the logo may move


def content(a):
    a.pin_one(('J1', 'J2'))
    # no neighbours: both names at the front end; 1.1 mm from the edge, inside the row of edge vias
    a.name_cards({'J1': ('QWIIC', 'front'), 'J2': ('QWIIC', 'front')}, [{}], side_edge=1.1, pairs=[('J1', 'J2')])
    a.keep_edge()
    a.pad_row((('TP1', 'PRG'), ('TP2', 'RST'), ('TP3', 'GND'), ('TP4', 'TX'), ('TP5', 'RX'), ('TP6', '3V3')), 'B', 'N')
    # vias between the pads and the parts: the pin names stand in a list beside the connector. The two connectors are turned by 180 degrees, so their lists run opposite ways.
    a.twins('pin list QWIIC', [tuple(a.pin_list((r,), QWIIC, 'B', wide=w) for r in ('J2', 'J1')) for w in (.9, .82, .75)], (20.5, -6), 'B', 4)
    a.pad_row((('D1', 'FIX'),), 'F')
    a.marks()


def brand(a):
    a.front([22.6, 20])
    a.front([18, 16], 'B')
    a.name('GPS COMPASS', 'L1+L5 / I2C / REV A', 'F', [(0, -16.8)], 7)
    # bottom: as large and as far to the rear as the tracks allow - two layers, no track below the logo
    tracks = unary_union([g for _, g in a.b.tracks['B']])
    for h, v in ((8.5, -8), (8.3, -8), (8, -8.4), (6, -13)):
        if a.put(logo(h), 0, v, 0, 'B').distance(tracks) > .05 and a.seek('logo', [logo(h)], [(0, v)], 'B', quiet=True):
            break
    else:
        a.dropped.append(('B', 'logo'))


def decorate(a):
    a.rotors()
    a.rim()
    a.echo(14)


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a)), sys.argv[1] if len(sys.argv) > 1 else HERE + '/../ACwing_GPS_C.kicad_pcb', **SETUP))
