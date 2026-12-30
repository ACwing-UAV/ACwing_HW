"""Artwork of the FC Mini. usage: silk.py [board.kicad_pcb] - run it again after every change of the layout."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "99 - Tools", "artwork"))
from art import *  # noqa

# pin number -> name; the module puts them in the order of the pads on the board
ESC = [{str(i + 1): n for i, n in enumerate(s.split())} for s in ('BAT GND CUR TLM M1 M2 M3 M4', 'NC GND CUR TLM M5 M6 M7 M8')]
QWIIC = {'1': 'GND', '2': '3V3', '3': 'SDA', '4': 'SCL'}
UART = {'1': 'GND', '2': '5V', '3': 'RX', '4': 'TX'}
SETUP = {'head': 3.4}


def content(a):
    a.sign('F', [(-14.8, -3.8)], 5.4, 2)                # the only places that are free for the logo
    a.sign('B', [(-11.9, -8.7)], 5.4, 2)
    a.seek('board name', [lockup('FC MINI', '2S-6S / REV A', 0, w) for w in (7.4, 7.2, 7)] + [lockup('FC MINI', 'REV A', 0, w) for w in (6.6, 6.2, 5.8)], [(-18.6, -5.2)], 'B', far=4, space=.3)
    # 1. pin names
    a.pad_name('TP11', 'BUZ+', prefer='N', wides=(.85,))
    a.pad_name('TP12', 'BUZ-', prefer='N', wides=(.85,))
    for r, *n in (('TP1', 'DIO'), ('TP2', 'CLK'), ('TP3', 'RST'), ('TP4', '3V3'), ('TP5', 'GND'), ('TP9', '5V'), ('TP10', 'GND'), ('TP13', 'TX'), ('TP14', 'RX'),
                  ('TP6', 'BLE|DIO', 'BLE DIO'), ('TP7', 'BLE CLK', 'BLE|CLK'), ('TP8', 'BLE RST', 'BLE|RST')):
        a.pad_name(r, *n, space=.4 if r == 'TP6' else .25)
    a.pad_row((('LED7', 'ERR'), ('LED6', 'STAT'), ('LED5', 'PWR')), 'F', 'N', apart=.42)
    # 2. connector cards: the parts stand too close to the pins for names at the pins
    small = lambda n: [tag_small(n), tag_small(n, .85), tag_small(n, .72)]
    for s, ref, name, n in ((-1, 'J1', 'ESC A', ESC[0]), (1, 'J2', 'ESC B', ESC[1])):
        # plate above its list, else below it
        g = [(a.pin_list((ref,), n, 'F', 4, w, k), at) for at in ((s * 16, 22.05), (s * 19.4, 18.95)) for w, k in ((.82, .4), (.75, .4), (.75, .5), (.72, .4), (.72, .5))]
        if not a.attempt([lambda q=q, at=at: a.pair('pin list ' + name, q, (s * 17.2, 20.2), 'plate ' + name, small(name), at, far=1, step=.05, space=.2) for q, at in g]):
            a.seek('pin list ' + name, [q for q, _ in g], [(s * 17.2, 20.4)], far=1.6, step=.05)
            a.seek('plate ' + name, small(name), [(s * 19.4, 18.95)], far=2.5, step=.05)
    # one pin list between the two Qwiic connectors, a plate with the letter at each of them
    word_ = [word('QWIIC', PIN, PIN_PEN, .2, k) for k in (1, .9, .8, .72, .65)]
    for w in (.9, .82, .75, .72):
        if a.pair('pin list QWIIC', a.pin_list(('J3', 'J4'), QWIIC, 'F', wide=w), (15.6, 2.6), 'QWIIC', word_, (19.3, 2.6), far=1.4, space=.35):
            break
    else:
        a.dropped.append(('F', 'QWIIC with pin list'))
    for n, v in (('A', 11), ('B', -5.6)):
        a.seek('plate QWIIC ' + n, [tag_small(n)], [(19.9, v), (17.5, v)], far=1.5, step=.05)
    a.card('J5', 'ELRS', UART, [4, 2], [(-13.5, -20.8)], far=3, step=.05, plates=small('ELRS'))
    a.card('J6', 'AUX', UART, [4, 2], [(-13.5, -20.8)], 'B', far=3, step=.05, plates=small('AUX'))
    a.seek('BOOT', [word('BOOT', PIN, PIN_PEN, .22)], [(18.9, -6.6), (18.9, -12.2), (21.5, -9.3)], far=1, rots=(0, 90))
    a.marks(skip=('J7', 'J8', 'LED5', 'LED6', 'LED7'))   # USB and card cannot be turned; two of the three LEDs have no room for the bar, so none has one


def brand(a):
    a.front([13.5], 'F', small=[20.5])
    a.front([21], 'B', small=[21, -21], corners=(18, 20.5))


def decorate(a):
    a.rotors()
    a.edge()


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a)), sys.argv[1] if len(sys.argv) > 1 else HERE + '/../ACwing_FC_Mini_A.kicad_pcb', **SETUP))
