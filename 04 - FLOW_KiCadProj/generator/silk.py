"""Artwork of the optical flow board. usage: silk.py [board.kicad_pcb] - run it again after every change of the layout."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "99 - Tools", "artwork"))
from art import *  # noqa

QWIIC = {'1': 'GND', '2': '3V3', '3': 'SDA', '4': 'SCL'}
SETUP = {}
ZONES = {}


def content(a):
    a.pin_one(('J1', 'J2'))
    a.pins('J1', QWIIC)
    a.pins('J2', QWIIC)
    a.pad_row((('TP1', 'CLK'), ('TP2', 'DIO'), ('TP3', 'GND'), ('TP4', 'RST'), ('TP5', '3V3')), 'B')
    a.seek('QWIIC', [tag('QWIIC'), tag_small('QWIIC')], [(0, 11.4)], far=.5, axis='v')
    a.marks()


def brand(a):
    a.keep_edge()
    a.front([-10.6], 'F')
    a.front([10.8], 'B')
    a.name('OPTICAL FLOW', 'TOF / I2C / REV A', 'B', [(0, -2.4)], 7)


def decorate(a):
    a.rotors(r=2.75, slack=.4, t=.4, inside=(14, 110))
    a.rim()
    a.echo(10)


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a)), sys.argv[1] if len(sys.argv) > 1 else HERE + '/../ACwing_Flow_A.kicad_pcb', **SETUP))
