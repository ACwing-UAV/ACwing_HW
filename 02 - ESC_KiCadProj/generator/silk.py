"""Artwork of the ESC (46 x 44 mm, made by JLCPCB). usage: silk.py [board.kicad_pcb] - run it again after every change of the layout.

Rules of this board only: all vias are filled with resin and capped, so ink may cross them where no other place is free; letters >= 1.0 mm. Audit: plot.sh <board> <folder> --jlcpcb"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', '99 - Tools', 'artwork')]
from art import *  # noqa

SETUP = {'head': 3.4, 'capped': True, 'letter': 1.0}
ARC = (-2, 92)                                        # one arc per hole towards the corner, 45 = outwards; MOSFETs and capacitors take the other sectors
MOTORS = ((1, 1, -1), (2, 1, 1), (3, -1, -1), (4, -1, 1))                    # number, side, front or rear


def pole(sign, h, k):
    """BAT with a large plus or minus."""
    w = word('BAT', h, h * .19, .26)
    s = box(-k / 2, -.25, k / 2, .25)
    s = unary_union([s, box(-.25, -k / 2, .25, k / 2)]) if sign == '+' else s
    g = unary_union([affinity.translate(w, -k / 2 - .25, 0), affinity.translate(s, w.bounds[2] + .25, 0)])
    return affinity.translate(g, -(g.bounds[0] + g.bounds[2]) / 2, 0)


def arrows(k, d=1.0):
    return unary_union([affinity.translate(chevron(k), 0, s * d * k / 2) for s in (1, -1)])


def terminals(a, n, first, side, v):
    """Which three pads belong to a motor: "A - M4 - C", every letter in front of its own pad, B is the middle one below the motor name."""
    at = {k: a.b.parts['J%d%d' % (n, k + first)] for k in range(3)}
    for p in at.values():
        phase = [q.net for q in p.pads if q.copper][0][-1]
        if phase != 'B':
            a.wires([p.ref], 'phase ' + phase, [word(phase, 1, .17, .24)], (p.at[0], v), side, .1)
            mid = at[1].at[0]
            u0, u1 = sorted((mid + math.copysign(1.5, p.at[0] - mid), p.at[0] - math.copysign(.75, p.at[0] - mid)))
            a.shape('terminal line M%d' % n, box(u0, v - .1, u1, v + .1), side)


def content(a):
    # battery: the names stand upright on the inner side of their pads, both the same size (pads on the top only); FC in the same column and direction
    a.wires(['J2'], 'BAT+', [pole('+', 1.15, 1.6), pole('+', 1.1, 1.5)], (17.7, 8.0), 'F', .5, rot=90)
    a.wires(['J3'], 'BAT-', [pole('-', 1.15, 1.6), pole('-', 1.1, 1.5)], (17.7, -10.0), 'F', .5, rot=90)
    # motors: between pads and edge, in the middle of the three pads, at the same place on both sides
    for s, first in (('F', 1), ('B', 4)):
        for n, su, sv in MOTORS:
            a.wires(['J%d%d' % (n, k + first) for k in range(3)], 'M%d' % n, [word('M%d' % n, 1.3, .22, .28)], (su * 5.85, sv * 20.85), s, .1)
            terminals(a, n, first, s, sv * 20.85)
    # link to the FC: letters at the front end of the contacts, pin 1 is at the rear end
    a.pin_one(['J1'])
    # its name on the card of the family, upright beside the contacts and in the middle of the connector: at its ends stand the names of the battery pads
    a.seek('card FC', [tag_small('FC', 1, h, .18, hi, e, g) for h, hi, e, g in ((1.1, 1.4, .38, .27), (1, 1.35, .38, .27), (1, 1.25, .38, .27), (1, 1.2, .36, .22))], [(16.1, -1.2)], 'F', .9, .05, rots=(90,))
    logo_top(a)
    # programming pads, all on the bottom: C = SWCLK, D = SWDIO, with the number of the motor
    for n in (1, 2, 3, 4):
        for k, c, w in ((2, 'C', 'SWCLK'), (1, 'D', 'SWDIO')):
            a.pad_name('TP%d%d' % (n, k), '%s%d' % (c, n), '%s|%d' % (c, n), net='%s%d' % (w, n), rots=(0, 90), wides=(1, .85), far=1, prefer=('N' if n in (2, 4) else 'S') if c == 'C' else 'SNEW')
    for r, n in (('TP3', 'V10'), ('TP2', 'GND'), ('TP1', '3V3')):
        a.pad_name(r, n, rots=(0, 90), far=.6 if r in ('TP1', 'TP2', 'TP3') else 2.4)


def fixture(a):
    """Names of the supply pads of the fixture, last: they must not displace the arcs."""
    a.pad_name('TP5', 'GND', 'G', rots=(0, 90), far=1.2, wides=(1, .85))
    a.pad_name('TP4', '3V3', rots=(0, 90), far=1.2, wides=(1, .85))


def logo_top(a):
    """Logo on the free left strip, opposite the FC link."""
    places = sorted(((-19.58 + i * .01, 2.9 + j * .02) for i in range(-4, 5) for j in range(-40, 20)), key=lambda q: abs(q[1] - 2.9) + abs(q[0] + 19.58))
    for h in (5.5, 5.4):
        for u, v in places:
            g = a.put(logo(h), u, v)
            if a.free(g, 'F', space=.35):
                a.log.append(('logo %.1f mm' % h, 'F', u, v, 0))
                return a.add(g, 'F')
    a.dropped.append(('F', 'logo'))


def brand(a):
    for s in SIDES:
        a.seek('flight direction', [arrows(k) for k in (.75, .7, .65)], [(0, 20.85)], s, .15, .05)
    text = lines([word('ESC', 1.5, .24, .3), word('3-6S / REV A', 1, .16, .24)], .55)
    a.seek('board name', [text], [(0, 14.05)], 'B', .6, .05)
    a.seek('logo without wordmark', [logo(h, False) for h in (3.6, 3.5, 3.4)], [(0, -14.05)], 'B', .4, .05)      # the strip is 4 mm high, the whole logo needs 5.4 mm


def rotor(a, r=4.3):
    """The outer blade of the family's rotors, the same at every hole and on both sides: gold where the ground copper carries it at all holes, else white."""
    for gold in (True, False):
        for w in (.5, .45, .4):
            g = [affinity.translate(affinity.scale(swoosh(r, w, *ARC), math.copysign(1, h[0]), math.copysign(1, h[1]), origin=(0, 0)), *h) for h in a.holes]
            if all(a.free(x, s, gold, space=.2) for x in g for s in SIDES):
                for s in SIDES:
                    for x in g:
                        a.add(x, s, gold)
                a.log.append(('rotor arcs %.2f mm wide, %s' % (w, 'gold' if gold else 'white'), 'F+B', 0, 0, 0))
                return
    a.dropped.append(('F+B', 'rotors'))


def decorate(a):
    a.rim(inset=.325)                                   # as on the FC: gold rim and white echo
    a.echo(16)
    rotor(a)


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a), fixture(a)), sys.argv[1] if len(sys.argv) > 1 else HERE + '/../ACwing_ESC.kicad_pcb', **SETUP))
