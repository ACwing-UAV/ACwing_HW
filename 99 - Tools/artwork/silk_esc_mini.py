"""Artwork of the ESC (46 x 40 mm), to be copied to its generator folder as silk.py when the layout is ready. usage: silk.py <board.kicad_pcb>
Tested on the unfinished layout only. Set head to the grommet radius; add the names of the solder pads as soon as their references are fixed."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', '99 - Tools', 'artwork')]
from art import *  # noqa

SETUP = {'head': 3.4}
ZONES = {}                                              # parts that no ground via may move away from: {'U1': 1.5}
SIZES = [dict(h=.8, pen=.15, high=1.1, wide=w, end_=.28, gap=.19) for w in (.85, .78, .72)]       # cards as on the FC


def content(a):
    b = a.b
    v = b.h / 2
    link = [p for r, p in sorted(b.parts.items()) if r[0] == 'J' and len([q for q in p.pads if q.num.isdigit()]) == 8]
    a.pin_one([p.ref for p in link])
    a.name_cards({p.ref: ('FC', 'left' if p.at[0] < 0 else 'right') for p in link}, SIZES)       # end: see the naming rule in the board rules
    a.keep_edge(1.1, unary_union([box(-99, v - 9, 99, 99), box(-99, -99, 99, 9 - v)]))      # rim and echo
    a.keep_holes()
    # to add with the final references: a.pad_name / a.pad_row for battery, motor and test pads


def brand(a):
    v = a.b.h / 2
    a.name('ESC', '2S-6S / REV A', 'B', [(0, 2)], 7, 8)
    a.front(None, 'F', corners=(9, v - 3), same=True)


def decorate(a):
    a.rim()
    a.echo(12)
    a.blades()


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a)), sys.argv[1], **SETUP))
