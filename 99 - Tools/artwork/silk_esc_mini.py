"""Artwork of the ESC Mini, to be copied to its generator folder as silk.py when the layout is ready. usage: silk.py <board.kicad_pcb>
Tested on the unfinished layout only. Set head to the grommet radius; add the names of the solder pads as soon as their references are fixed."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', '99 - Tools', 'artwork')]
from art import *  # noqa

LINK = {str(i + 1): n for i, n in enumerate('BAT GND CUR TLM M1 M2 M3 M4'.split())}         # pin number -> name, same as on the FC
SETUP = {'head': 3.4}


def content(a):
    a.keep_edge()
    b = a.b
    link = [p for r, p in sorted(b.parts.items()) if r[0] == 'J' and len([q for q in p.pads if q.num.isdigit()]) == 8]
    for p in link:                                      # names at the pins; where parts stand too close, a card beside the connector
        if not a.pins(p.ref, LINK, quiet=True):
            a.card(p.ref, 'FC', LINK, [4], [p.body.centroid.coords[0]], p.side, far=9)
    a.marks()


def brand(a):
    v = a.b.h / 2
    a.front([v - 2], 'F', small=[v - 2], corners=(9, v - 3))
    a.front([v - 2], 'B', small=[v - 2], corners=(9, v - 3))
    a.name('ESC MINI', '2S-6S / REV A', 'B', [(0, 2)], 7, 8)


def decorate(a):
    a.rotors()
    a.rim()


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a)), sys.argv[1], **SETUP))
