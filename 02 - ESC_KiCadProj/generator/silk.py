"""Artwork of the ESC. usage: silk.py [board.kicad_pcb] - run it again after every change of the layout."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', '99 - Tools', 'artwork')]
from art import *  # noqa

SETUP = {'head': 3.4}
# make_room.py: only the small ground stitching vias beside the motor pads and along the slanted edges, 0.3 mm at most, none removed
ROOM = [(min(s * 11.7, s * 14), min(t * 17, t * 20), max(s * 11.7, s * 14), max(t * 17, t * 20)) for s in (1, -1) for t in (1, -1)]
ROOM += [(-23, 13, -17, 20), (17, 13, 23, 20), (-23, -20, -17, -14.5), (17, -20, 23, -14.5)]          # and the vias along the slanted edges
REACH, VIA, KEEP, GOLD = .3, .46, True, .33
MOTORS = ((1, 1, -1), (2, 1, 1), (3, -1, -1), (4, -1, 1))                    # number, side, front or rear


def pole(sign, h=1.05, k=1.7):
    """BAT with a large plus or minus."""
    w = word('BAT', h, h * .19, .26)
    s = box(-k / 2, -.25, k / 2, .25)
    s = unary_union([s, box(-.25, -k / 2, .25, k / 2)]) if sign == '+' else s
    g = unary_union([affinity.translate(w, -k / 2 - .25, 0), affinity.translate(s, w.bounds[2] + .25, 0)])
    return affinity.translate(g, -(g.bounds[0] + g.bounds[2]) / 2, 0)


def group(a, name, side, at, sizes, first, rot=0):
    """The four motor names in one size, mirror images of each other in their places."""
    moves = sorted(((i * .05, j * .05) for i in range(-16, 17) for j in range(-16, 17)), key=lambda m: math.hypot(*m))
    for h in sizes:
        w = {n: word('M%d' % n, h, max(PEN, h * .17), .28) for n, *_ in MOTORS}
        for du, dv in moves:
            if all(a.clear(w[n], side, su * (at[0] + du), sv * (at[1] + dv), rot, .2, True) for n, su, sv in MOTORS):
                for n, su, sv in MOTORS:
                    a.wires(['J%d%d' % (n, k + first) for k in range(3)], 'M%d' % n, [w[n]], (su * (at[0] + du), sv * (at[1] + dv)), side, 0, rot=rot)
                return h
    a.dropped.append((side, name))


def content(a):
    a.wires(['J2'], 'BAT+', [pole('+')], (20.1, .55), 'F', .6)               # battery pads on the top only
    a.wires(['J3'], 'BAT-', [pole('-')], (20.1, -3.75), 'F', .6)
    group(a, 'motor names', 'F', (12.55, 18.85), (.95, .9), 1, 90)        # upright beside the pads, between pad and hole
    group(a, 'motor names', 'B', (5.85, 14.55), (1.3, 1.25, 1.2, 1.15), 4)
    # link to the FC: no room for the card between connector, fiducial and hole, so the letters alone at the front end
    a.pin_one(['J1'])
    a.seek('name FC', [word('FC', h, p, .24, w) for h, p, w in ((1, .18, 1), (1, .18, .85), (.9, .16, 1), (.9, .16, .85))], [(-20.4, 14.2)], 'F', .6, .05)
    # programming pads: one letter, C = SWCLK (top), D = SWDIO (bottom)
    for n in (1, 2, 3, 4):
        a.pad_name('TP%d2' % n, 'C', net='SWCLK of one ESC', rots=(0, 90), wides=(1,), far=1)
        a.pad_name('TP%d1' % n, 'D', net='SWDIO of one ESC', rots=(0, 90), wides=(1,), far=1)
    for r, n in (('TP3', 'V10'), ('TP2', 'GND'), ('TP1', '3V3')):
        a.pad_name(r, n, rots=(0, 90), far=1.9)


def brand(a):
    def arrows(k):
        return unary_union([affinity.translate(chevron(k), 0, s * .5 * k) for s in (1, -1)])
    a.twins('flight direction', [arrows(k) for k in (1, .95, .9, .85, .8)], (1.95, 13.3), 'B', 1)       # vias on the axis: one on each side of it
    a.seek('flight direction', [arrows(k) for k in (1, .9, .8)], [(20, 10.4)], 'F', 1.2, .05)
    a.seek('board name', [lines([word('ESC', TITLE * k, TITLE_PEN * k, .3), word('REV A', DATA * k, DATA_PEN, .3)], .5) for k in (1.1, 1.05, 1, .95)], [(9.9, -13.5)], 'B', .8, .05)
    a.sign('B', [(0, 0)], 6, 20, step=.4)


def decorate(a):
    a.corner_rim(inset=.43, echo_from=1.3)              # the ground pour starts 0.42 mm from the slanted edges; the echo runs inside the edge vias


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a)), sys.argv[1] if len(sys.argv) > 1 else HERE + '/../ACwing_ESC.kicad_pcb', **SETUP))
