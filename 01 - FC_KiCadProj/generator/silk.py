"""Artwork of the FC. usage: silk.py [board.kicad_pcb] - run it again after every change of the layout."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "99 - Tools", "artwork"))
from art import *  # noqa

# Choice of the owner: connector cards with a mark at pin 1, names of LEDs, test and buzzer pads, board name, logos, flight direction, rotors, gold rim with white echo. No pin lists.
SETUP = {'head': 3.4}
ZONES = {'U1': 1.5, 'U8': 2.5}                         # no ground via moves here: converter, compass
SIZES = [dict(h=.85, pen=.16, high=1.15, wide=.8, end_=.32, gap=.2)] + [dict(h=.8, pen=.15, high=1.1, wide=w, end_=.28, gap=.19) for w in (.85, .78, .75, .72)]
PADS = [('TP1', 'DIO'), ('TP2', 'CLK'), ('TP6', 'BLE|DIO', 'BLE DIO'), ('TP7', 'BLE CLK', 'BLE|CLK'), ('TP8', 'BLE RST', 'BLE|RST'), ('TP3', 'RST'), ('TP4', '3V3'), ('TP5', 'GND'), ('TP9', '5V'), ('TP10', 'GND'),
        ('TP13', 'TX'), ('TP14', 'RX')]


NEW = [('TP15', '3V3 S', '3V3S'), ('TP16', 'BUCK'), ('TP17', 'VBAT')]      # last, so that everything else keeps its place


SAME = [('TP5', 'TP10'), ('TP6', 'TP7', 'TP8'), ('TP11', 'TP12'), ('TP13', 'TP14'), ('LED5', 'LED6', 'LED7')]      # names of one kind keep one height


def taller(a, h=1.0, reach=.45, skip=()):
    """Last step: the names of pads get letters of 1.0 mm (JLCPCB) where this moves nothing else."""
    done, small, first = [], [], a.pin
    for i, (kind, side, refs, items, arrow) in enumerate(list(a.names)):
        if kind != 'pad' or refs[0] in skip:
            continue
        n, (u, v) = items[0][1], items[0][2]
        k = min(range(len(a.ink[side])), key=lambda j: math.hypot(a.ink[side][j].envelope.centroid.x - u, a.ink[side][j].envelope.centroid.y - v))
        old = a.ink[side].pop(k)
        a._taken()
        two = old.bounds[3] - old.bounds[1] > 1.3
        own = a.b.parts[refs[0]].pads[-1].area
        others = unary_union([q.area for r, p in a.b.parts.items() if r != refs[0] and r[:2] == refs[0][:2] for q in p.pads if side in q.copper])
        at = sorted(((u + x * .05, v + y * .05) for x in range(-9, 10) for y in range(-9, 10) if math.hypot(x, y) * .05 <= reach), key=lambda q: math.dist(q, (u, v)))
        for wide in (1, .92, .85, .78, .72):
            g = lines([word(x, h, PIN_PEN, .2, wide) for x in (n.split(' ') if two else [n])], .25)
            box_ = [q for q in at if (lambda z: z.distance(own) + .15 < z.distance(others))(a.put(box(*g.bounds), *q, 0, side))]
            j = a.spots(g, side, [(*q, 0) for q in box_], .2) if box_ else None
            if j is not None:
                a.add(a.put(g, *box_[j], 0, side), side)
                a.names[i] = (kind, side, refs, [(items[0][0], n, box_[j])], arrow)
                done.append(refs[0])
                break
        else:
            a.add(old, side)
            small.append(refs[0])
    print('  letters of %.1f mm: %s; no room: %s' % (h, ', '.join(done), ', '.join(small) or 'none'))
    return small


def aux_card(a):
    """J6 has 6 pins: between it and C76-C78 its card fits only upright, one of the sizes of the family."""
    size = next(s for s in SIZES if a.log[-1][0] == 'cards %s' % s)
    at = sorted(((-13.4 + i * .05, -20.6 + k * .05, 90) for i in range(-8, 9) for k in range(-16, 17)), key=lambda q: math.hypot(q[0] + 13.4, q[1] + 20.6))
    k = a.spots(tag_small('AUX', **size), 'B', at, .2)
    if k is None:
        a.dropped.append(('B', 'card AUX'))
    else:
        a.add(a.put(tag_small('AUX', **size), *at[k], 'B'), 'B')


def content(a):
    corners = unary_union([box(min(s * 14, s * 24), 14, max(s * 14, s * 24), 24) for s in (1, -1)] + [box(min(s * 14, s * 24), -24, max(s * 14, s * 24), -17.3) for s in (1, -1)])
    # pin 1 and connector names first: they follow the rules of the family
    a.pin_one(('J1', 'J2', 'J3', 'J4', 'J5', 'J6'))
    a.pad_row((('LED7', 'ERR'), ('LED6', 'STAT'), ('LED5', 'PWR')), 'F', 'N', apart=.3, more=.01)
    a.name_cards({'J1': ('ESC A', 'left'), 'J2': ('ESC B', 'right'), 'J3': ('QWIIC A', 'front'), 'J4': ('QWIIC B', 'rear'), 'J5': ('ELRS', 'left'), 'J7': ('USB', 'right')}, SIZES, side_edge=.67, pairs=[('J1', 'J2')])
    aux_card(a)
    a.keep_edge(1.1, corners)                           # room for the echo
    a.keep_edge(.75, unary_union([box(-24, -24, 24, -10.5), box(-24, 10, 24, 24)]))     # room for the rim
    a.keep_holes()
    # top: logo and board name on one axis; bottom: the logo in the free field between the test pads and the edge
    text = [lines([word('FC', TITLE * k, TITLE_PEN * k, .3), word('REV A', DATA * d, DATA_PEN, .3)], .6) for k, d in ((1.5, 1.15), (1.4, 1.1), (1.2, 1))]
    a.name('FC', 'REV A', 'F', [(-15 + i * .05 * s, -3.75) for i in range(6) for s in (1, -1)], 5.9, .6, step=.05, text=text)
    for r, *n in PADS:
        a.pad_name(r, *n, space=.2)
    a.seek('logo', [logo(h) for h in (5.8, 5.7, 5.6)], [(-17, -5.96)], 'B', .1, .02)       # middle of the field; needs shift_vias.py
    a.pad_name('TP11', 'BUZ+', prefer='N', wides=(.85,))
    a.pad_name('TP12', 'BUZ-', prefer='N', wides=(.85,))
    for r, *n in NEW:
        a.pad_name(r, *n, space=.2, far=1.2)


def brand(a):
    a.front(None, 'F', corners=(19.4, 20), same=True)   # one pair for both sides, at the same place


def decorate(a):
    a.rim()
    a.echo(16)
    a.blades()
    old = {s: list(g) for s, g in a.ink.items()}, list(a.names)
    small = taller(a)
    a.ink, a.names = old                                # second run without the names whose partners found no room
    a._taken()
    taller(a, skip=[r for g in SAME if set(g) & set(small) for r in g])


if __name__ == '__main__':
    sys.exit(run(lambda a: (content(a), brand(a), decorate(a)), sys.argv[1] if len(sys.argv) > 1 else HERE + '/../ACwing_FC.kicad_pcb', **SETUP))
