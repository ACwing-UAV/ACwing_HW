"""Artwork of the FC Mini. usage: silk.py [board.kicad_pcb] - run it again after every change of the layout."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "99 - Tools", "artwork"))
from art import *  # noqa

ESC = [n.split() for n in ('BAT GND CUR TLM M1 M2 M3 M4', 'NC GND CUR TLM M5 M6 M7 M8')]
QWIIC = {'1': 'GND', '2': '3V3', '3': 'SDA', '4': 'SCL'}
UART = {'1': 'GND', '2': '5V', '3': 'RX', '4': 'TX'}
SETUP = {'head': 3.4}


def content(a):
    a.sign('F', [(-14.8, -3.8)], 5.4, 2)                # the only places that are free for the logo
    a.sign('B', [(-11.9, -8.7)], 5.4, 2)
    # 1. pin names
    a.pad_name('TP11', 'BUZZ+', prefer='N')
    a.pad_name('TP12', 'BUZZ-', prefer='NW')
    for r, *n in (('TP1', 'DIO'), ('TP2', 'CLK'), ('TP3', 'RST'), ('TP4', '3V3'), ('TP5', 'GND'), ('TP9', '5V'), ('TP10', 'GND'), ('TP13', 'TX'), ('TP14', 'RX'),
                  ('TP6', 'BLE DIO', 'BLE|DIO'), ('TP7', 'BLE CLK', 'BLE|CLK'), ('TP8', 'BLE RST', 'BLE|RST')):
        a.pad_name(r, *n)
    a.pad_row((('LED7', 'ERR'), ('LED6', 'STAT'), ('LED5', 'PWR')), 'F', 'N')
    # 2. connector cards: the parts stand too close to the pins for names at the pins
    small = lambda n: [tag_small(n), tag_small(n, .85), tag_small(n, .72)]
    a.card('ESC A', ESC[0], [4, 3], [(-15.4, 20.8)], far=2, step=.05, plates=small('ESC A'))
    a.card('ESC B', ESC[1], [4, 3], [(15.4, 20.8)], far=2, step=.05, plates=small('ESC B'))
    a.card('QWIIC A', list(QWIIC.values()), [2], [(18, 2.6)], far=1.5, step=.05, plates=small('QWIIC A') + [tag_small('QWIIC A', .66)])
    a.card('QWIIC B', list(QWIIC.values()), [2], [(19.9, -5.6)], far=1.5, step=.05, plates=small('QWIIC B') + [tag_small('QWIIC B', .66)])
    a.card('ELRS', list(UART.values()), [2, 4], [(-13.5, -20.8)], far=3, step=.05, plates=small('ELRS'))
    a.card('AUX', list(UART.values()), [2, 4], [(-13.5, -20.8)], 'B', far=3, step=.05)
    a.seek('BOOT', [word('BOOT', PIN, PIN_PEN, .22)], [(18.9, -6.6), (18.9, -12.2), (21.5, -9.3)], far=1, rots=(0, 90))
    a.marks(skip=('J7', 'J8'))


def brand(a):
    a.seek('board name', [lockup('FC MINI', '2S-6S / REV A', 0, w) for w in (7.6, 7.8, 7.4, 8, 7.2, 7)] + [lockup('FC MINI', 'REV A', 0, w) for w in (6.6, 6.2, 5.8, 5.4)], [(-18.8, -8.7)], 'B', far=5)
    a.front([13.5], 'F', small=[20.5])
    a.front([21], 'B', small=[21, -21], corners=(18, 20.5))


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), a.rotors()), sys.argv[1] if len(sys.argv) > 1 else HERE + '/../ACwing_FC_Mini_A.kicad_pcb', **SETUP))
