"""Planned copper of the ESC: power areas and vias, shared by copper.py and the checks. Board frame, mm (u right, v front).

Stack, 6 layers, 1.6 mm: F.Cu parts, VBAT below the high-side drains | In1 GND | In2 VBAT, in the centre cut by the common lines | In3 VBAT below the MOSFETs, signals in the centre | In4 phases below the MOSFETs, signals and GND in the centre | B.Cu phases, parts.
The MOSFET rows get the battery from the right strip (shunt R1 front, R2 rear), so the centre does not need the battery plane: this is what replaces the two layers of the 8-layer board.
Outer layers 1 oz, inner 2 oz: 0.20 mm gap, 0.16 mm track (JLCPCB capabilities; via hole to copper 0.20 mm).
Half-bridge: both MOSFETs have the source towards the centre. The 1.25 mm between source pads and tab holds the phase vias (high-side source above, low-side drain below).
Loop: ceramics outside -> drain -> high side -> phase vias -> low side -> ground vias at the source -> In1 -> back to the ceramics.
"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
N_LAYERS = 6; VE = 21.7                                                              # copper ends 0.3 mm before the front and rear edge
F, I1, I2, I3, I4, I5, I6, B = 'F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'In5.Cu', 'In6.Cu', 'B.Cu'; INNER = (I1, I2, I3, I4)
PH = {(1, -14.0): 'M4A', (1, -8.4): 'M4B', (1, -2.8): 'M4C', (1, 2.8): 'M2A', (1, 8.4): 'M2B', (1, 14.0): 'M2C', (-1, -14.0): 'M3C', (-1, -8.4): 'M3B', (-1, -2.8): 'M3A', (-1, 2.8): 'M1C', (-1, 8.4): 'M1B', (-1, 14.0): 'M1A'}
box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
AREAS, VIAS, SEGS = [], [], []                                                  # (net, layers, priority, polygon), (net, u, v, size, drill), (net, layer, width, a, b)
def area(net, layers, prio, poly): AREAS.append((net, layers, prio, [(round(x, 4), round(y, 4)) for x, y in poly]))
def via(net, u, v, size=.45, drill=.2): VIAS.append((net, round(u, 3), round(v, 3), size, drill))
OUTL = [(sx * (19.5 + 3.5 * math.cos(math.radians(a))), sy * (18.5 + 3.5 * math.sin(math.radians(a)))) for sx, sy, w in ((1, 1, 1), (-1, 1, -1), (-1, -1, 1), (1, -1, -1)) for a in range(0, 91, 2)[::w]]      # corner radius 3.5 mm as on the FC
SHAPE = {2.8: [(.51, 6.35), (5.09, 6.35), (5.09, 12.51), (3.775, 13.825), (3.775, VE), (.15, VE), (.15, 12.65), (.51, 12.29)],
         8.4: [(6.11, 6.35), (10.69, 6.35), (10.69, 12.285), (7.675, 15.3), (7.675, VE), (4.025, VE), (4.025, 13.825), (6.11, 11.74)],
         14.0: [(11.71, 6.35), (16.2, 6.35), (16.2, 11.85), (13.85, 11.85), (11.65, 14.05), (11.65, VE), (7.925, VE), (7.925, 15.435), (11.71, 11.65)]}      # phase below a low-side MOSFET and out to its motor pad
GAPU = (-16.65, -11.2, -5.6, 0, 5.6, 11.2, 16.65)                                  # between the columns
COL0 = {2.8: 3.1, 8.4: 8.55, 14.0: 14.0}                                          # columns before the pitch of 5.60 mm: the ground vias at the source stay with the small parts
IN3PH = os.environ.get('IN3PH', 'all')
PADU = {2.8: 1.95, 8.4: 5.85, 14.0: 9.75}
for (s, c), n in PH.items():
    m = 1 if c > 0 else -1; q = lambda x, y: (m * x, s * y); a = abs(c); p = PADU[a]                     # mirrored outside
    t = lambda x, y: (c + s * x, s * y)                                                                  # turned round the column
    area(n, (I4,) + ((I3,) if IN3PH == 'all' or IN3PH == 'left' and c < 0 else ()), 4, [q(*z) for z in SHAPE[a]]); area(n, (B,), 4, [q(x, max(y, 6.62)) for x, y in SHAPE[a]]); area(n, (F, I1, I2, I3), 5, [q(*z) for z in box(p - 1.65, 15.25, p + 1.65, VE)])
    area(n, (F,), 5, [t(*z) for z in ((-2.315, 5.4), (1.42, 5.4), (1.42, 6.62), (2.2, 6.62), (2.2, 7.14), (-2.315, 7.14))])
    dx = s * m * (COL0[a] - a); lo = -1.42 + dx; hi = max(lo, -1.42)                            # shift of the small parts against the column
    area('GND', (B,), 5, [t(*z) for z in ((lo, 4.62), (2.315, 4.62), (2.315, 6.4), (hi, 6.4), (hi, 5.2), (lo, 5.2))])
    for i in range(7): via(n, *t(-1.95 + .65 * i, 6.9), .5, .25)                                       # between source metal (ends at 6.34, at most 6.58) and drain metal (from 7.55, at least 7.15)
    c0 = m * COL0[a]
    for x in (-1.28, -.74, -.2, .34) + ((2.2,) if s * c0 > 0 and a < 3 else (2.25,) if s * c0 < 0 and a < 3 else (2.4,)): via('GND', c0 + s * x, s * 4.97)
    for x in (-1.2, -.6, 0, .6, 1.2): via(n, *q(p + x, 15.6), .5, .25)
    for x in (-.9, -.3, .3, .9): via(n, *q(p + x, 16.09), .5, .25)
for s in (1, -1):
    y = lambda z: [(a, s * b) for a, b in z]
    area('VBAT', (F,), 4, y([(-16.9, 7.4), (16.9, 7.4), (16.9, 9.3), (22.65, 9.3), (22.65, 12.8), (20.7, 12.8), (20.7, 14.3), (18.8, 14.3), (18.8, 11.75), (13.85, 11.85), (12.5, 13.2), (-12.5, 13.2), (-13.85, 11.85), (-16.9, 11.85)] if s > 0 else
                            [(-16.9, 7.4), (16.9, 7.4), (16.9, 11.85), (13.85, 11.85), (12.5, 13.2), (-12.5, 13.2), (-13.85, 11.85), (-16.9, 11.85)]))
    area('GND', (F,), 4, y(box(-11.7, 13.4, 11.7, 15.05)))
    for u in GAPU:
        for i in range(7): via('VBAT', u, s * (8.35 + .56 * i), *((.45, .2) if abs(u) > 16 else (.5, .25)))                     # none at 7.1-8.1: there the drain bars of the low side stand 0.1 mm over the board
    for u in (-7.8, -3.9, 0, 3.9, 7.8): via('VBAT', u, s * 12.65)
    for u, v in [(0, 13.71), (0, 14.27), (0, 14.83)] + [(e * a, b) for e in (1, -1) for a, b in ((1.95, 13.71), (3.9, 13.71), (3.9, 14.27), (3.9, 14.83), (5.85, 13.71), (7.8, 14.27), (7.8, 14.83), (9.4, 13.71), (11.6, 13.71))]: via('GND', u, s * v)
# planes
ROW = [(13.85, 11.8), (11.7, 15.05), (-11.7, 15.05), (-13.85, 11.8)]
area('VBAT', (I2,), 1, [(-22.6, -14.4), (-18.9, -14.4), (-18.9, -11.8), (-13.85, -11.8), (-11.7, -15.05), (11.7, -15.05), (13.85, -11.8), (18.8, -11.8), (18.8, -14.3), (22.65, -14.3), (22.65, 14.6), (18.8, 14.6), (18.8, 11.8), *ROW, (-18.9, 11.8), (-18.9, 14.4), (-22.6, 14.4)])      # in the centre it flows round the common lines: battery, not ground, so the ground vias need no ring here
area('VBAT', (I3,), 1, [(-22.6, 6.3), (22.65, 6.3), (22.65, 14.6), (18.8, 14.6), (18.8, 11.8), *ROW, (-22.6, 11.8)])
area('VBAT', (I3,), 1, [(-16.9, -6.3), (-16.9, -11.8), (-13.85, -11.8), (-11.7, -15.05), (11.7, -15.05), (13.85, -11.8), (19.1, -11.8), (19.1, -4.2), (17.15, -4.2), (17.15, -6.3)])
from shapely.geometry import Polygon as _P
RIM = list(_P(OUTL).buffer(-.3, join_style=2).exterior.coords)[:-1]
NOPOUR = box(-17.2, -6.25, 17.0, 6.25)                                                   # In2 carries the common lines here: no ground pour, so the ground vias have no ring on it; In1 beside it is solid ground
for l in (F, *INNER, B):                                                                 # on the supply layers the ground stays outside the supply area: no ground crumbs in its via holes
    g = _P(RIM)
    for n, ly, prio, poly in list(AREAS):
        if n == 'VBAT' and prio == 1 and l in ly: g = g.difference(_P(poly).buffer(.05, join_style=2))
    for q in getattr(g, 'geoms', [g]):
        if q.area > .5: area('GND', (l,), 0, list(q.exterior.coords)[:-1])
# right strip: battery pads above, shunts below
# Top, v: BAT+ 11.0 - 5.0 | FC link J1 4.3 - -6.7 | BAT- -7.0 - -13.0. Bottom: R1 12.25 - 5.05, R2 2.25 - -4.95, amplifier -6.5 - -14.2
# BAT+ reaches R2 on In2 and B, below the connector. F below the connector is ground: a solder bridge at its tabs meets only ground
area('VBAT_IN', (F,), 5, [(17.25, 2.8), (20.5, 2.8), (20.5, 4.6), (22.65, 4.6), (22.65, 11.1), (18.65, 11.1), (18.65, 8.45), (17.92, 8.45), (17.92, 7.0), (17.25, 7.0)])
area('VBAT_IN', (B,), 5, box(17.25, .3, 22.65, 6.95)); area('VBAT_IN', (B,), 5, box(17.92, 6.0, 18.6, 8.4)); area('VBAT_IN', (B,), 5, box(22.2, 6.0, 22.68, 10.2))
area('VBAT_IN', (I2,), 5, [(17.35, .3), (22.65, .3), (22.65, 10.2), (18.7, 10.2), (18.7, 8.4), (17.35, 8.4)])
area('VBAT', (F,), 5, [(16.9, 9.3), (17.9, 9.3), (18.45, 9.85), (18.45, 11.3), (22.65, 11.3), (22.65, 14.3), (18.8, 14.3), (18.8, 12.95), (18.35, 12.5), (17.35, 12.5), (17.2, 11.85), (16.9, 11.85)])
area('VBAT', (B,), 5, [(17.95, 10.35), (22.1, 10.35), (22.65, 10.9), (22.65, 12.8), (20.7, 12.8), (20.7, 14.3), (18.8, 14.3), (18.8, 12.95), (18.35, 12.5), (17.35, 12.5), (17.25, 11.95), (17.25, 11.0), (17.95, 11.0)]); area('VBAT', (I2, I3), 5, box(17.35, 11.5, 19.0, 12.5))
NOTCH = [(17.25, -7.0), (19.2, -7.0), (19.2, -6.45), (19.7, -6.45), (19.7, -5.8), (21.5, -5.8), (21.5, -6.45), (22.65, -6.45), (22.65, -2.0), (22.2, -2.0), (22.2, -3.1), (17.25, -3.1)]          # room for the sense pair of the amplifier
area('VBAT', (F,), 5, [(17.4, -5.95), (17.15, -5.9), (16.53, -6.15), (16.53, -7.6), (16.9, -7.6), (16.9, -7.0), (17.4, -7.0)])          # top layer joins the shunt with the rear row
area('VBAT', (B,), 5, NOTCH); area('VBAT', (F,), 5, [(17.05, -4.35), (18.9, -4.35), (18.9, -4.8), (19.9, -4.8), (19.9, -6.1), (19.2, -6.3), (19.2, -7.0), (17.25, -7.0), (17.25, -5.2), (17.05, -5.2)])
for i in range(7): via('VBAT_IN', 17.63, 3.05 + .6 * i, .5, .25)
for i in range(9): via('VBAT_IN', 18.22, 3.05 + .6 * i, *((.6, .3) if 0 < i < 7 else (.5, .25)))
for i in range(9): via('VBAT_IN', 22.44, 4.86 + .56 * i, .5, .25)                             # beside the wire pad
for u in (18.88, 19.52, 20.16): [via('VBAT_IN', u, v, *((.6, .3) if v < 4.5 else (.5, .25))) for v in (2.85, 3.46, 4.07, 4.64) if (v < 4.6 or u < 20) and (v > 3 or u > 19)]
for u in (21.5, 22.1): via('VBAT_IN', u, 2.53, .5, .25)                                 # In2 to B before R2
for i in range(3): via('VBAT_IN', 22.42, .6 + .56 * i, .5, .25)
for u, v in ((18.22, 10.9), (17.62, 11.52), (18.22, 11.52), (17.6, 12.14), (18.22, 12.14)): via('VBAT', u, v, .6, .3)
for u, v in [(u, 12.57 + .62 * i) for u in (19.1, 19.75) for i in range(3)] + [(20.4 + .6 * i, 12.54) for i in range(4)]: via('VBAT', u, v, *((.6, .3) if u < 20 else (.5, .25)))
for u, z in ((17.6, (.6, .3)), (18.22, (.6, .3)), (18.8, (.5, .25))):
    for i in range(2): via('VBAT', u, -5.45 - .64 * i, *z)
for i in range(4): via('VBAT', 22.42, -3.02 - .56 * i, .5, .25)
for i in range(10): via('GND', 22.42, -7.55 - .6 * i, .5, .25)
for i in range(4): via('GND', 22.42, -.06 - .56 * i, .5, .25)                                    # ground of the connector; keeps the ground copper of F, In3, In4 beside the shunt
# FC link: pin, track, via (all vias between the pads of R2, below its body and below the connector)
LINK = {'GND': (.4, (18.4, -3.7), (20.65, -3.7), (21.9, -2.45)), 'CUR': (.13, (18.5, -2.7), (20.8, -2.7), (21.0, -2.5)), 'M1': (.13, (18.5, -.7), (18.6, -.7), (19.05, -1.15)),
        'M2': (.13, (18.5, .05), (19.05, -.5)), 'M3': (.13, (18.5, 1.3), (19.1, 1.3), (19.7, .7), (19.7, -.5)), 'M4': (.13, (18.5, 2.3), (19.35, 2.3), (20.35, 1.3), (20.35, -.5))}
SEGS += [('VBAT_IN', F, .4, (22.42, .6), (22.42, 1.72)), ('VBAT_IN', F, .4, (21.5, 2.53), (22.1, 2.53)), ('VBAT', F, .4, (22.42, -3.02), (22.42, -4.7))]      # joins the rings
SEGS += [('GND', F, .2, a, b) for a, b in (((21.0, 3.2), (21.0, -1.55)), ((21.0, -1.55), (21.9, -2.45)))]               # front tab
for n, (w, *z) in LINK.items(): SEGS += [(n, F, w, a, b) for a, b in zip(z, z[1:])]; via(n, *z[-1])
for i in range(6): [via('GND', u, -7.55 - .92 * i, .5, .25) for u in (17.33, 17.86, 18.39) if i < 5 or u > 17.5]          # rows across, not a column: the battery current to the rear row passes between them on In2 and In3
# exposed pads of driver and controller, one above the other: open vias on the cross between the paste openings
CHIPS = (-12.825, -4.275, 4.275, 12.825)
for u in CHIPS:
    via('GND', u, 0)
    for e in (.48, .96): [via('GND', u + e * x, e * y) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))]
SEGS += [('VBAT', B, .4, (u, s * 8.35), (u, s * 11.71)) for s in (1, -1) for u in GAPU]          # joins the rings of each via column on the bottom: no narrow gaps between them
SEGS += [('GND', B, .25, (21.575, -7.5), (21.575, -9.6))]          # ground pin of the current amplifier, below its body; its 3.3 V crosses there
# Kelvin taps from the middle of the inner edge of each shunt pad
KEEP = [((B,), box(18.75, 7.05, 21.95, 10.25)), ((B,), box(18.75, -2.95, 21.95, .25))]
KEEP += [((B,), box(*sorted((math.copysign(16.3, u), math.copysign(17.2, u)))[:1], min(s * 6.62, s * 8.02), max(math.copysign(16.3, u), math.copysign(17.2, u)), max(s * 6.62, s * 8.02)) if abs(u) > 16 else box(u - .5, min(s * 6.62, s * 8.02), u + .5, max(s * 6.62, s * 8.02))) for s in (1, -1) for u in GAPU]          # no copper below the drain bars but that of their own phase
SEGS += [('VBAT_IN', B, .2, a, b) for a, b in (((20.35, 6.8), (20.35, 7.29)), ((20.35, 7.29), (20.2, 7.44)), ((20.2, 7.44), (17.5, 7.44)))] + [('VBAT', B, .2, a, b) for a, b in (((20.35, 10.5), (20.35, 10.2)), ((20.35, 10.2), (20.19, 10.04)), ((20.19, 10.04), (17.8, 10.04)), ((17.8, 10.04), (17.48, 10.36)))]
SEGS += [('VBAT_IN', B, .2, a, b) for a, b in (((20.35, .5), (20.35, .11)), ((20.35, .11), (20.2, -.04)), ((20.2, -.04), (18.0, -.04)))] + [('VBAT', B, .2, a, b) for a, b in (((20.35, -3.2), (20.35, -2.95)), ((20.35, -2.95), (20.2, -2.8)), ((20.2, -2.8), (18.11, -2.8)), ((18.11, -2.8), (18.0, -2.91)))]
# ground pins of driver and controller straight into the exposed pad
import geom, design as _d
STUBS = {'U42': ('5', '6', '7', '8', '21'), 'U41': ('1', '16')}
READY = {('U1', '4')} | {('J1', str(i)) for i in range(2, 9) if i != 4}
for _i, _u in enumerate(CHIPS):
    _rot = 180 * (_i % 2)
    for _r, _pins in STUBS.items():
        for _q in geom.pads(_r, (_u, 0, ((90 if _r == 'U42' else 180) + _rot) % 360, 'F' if _r == 'U42' else 'B')):
            if _q[0] in _pins:
                _k = {0: 4, 1: 3, 2: 2, 3: 1}[_i]; READY.add((_r.replace('4', str(_k), 1), _q[0])); _a = (_q[1] - _u, _q[2])
                _b = (_a[0], math.copysign(1.1, _a[1])) if abs(_a[1]) > abs(_a[0]) else (math.copysign(1.1, _a[0]), _a[1])
                if max(abs(_b[0]), abs(_b[1])) - 1.1 > .01: _b = _b
                SEGS.append(('GND', F if _r == 'U42' else B, .2, (round(_q[1], 4), round(_q[2], 4)), (round(_u + _b[0], 4), round(_b[1], 4))))
# pads that need more than one via: a solid area round the pad, copper.py boost fills it with vias where all layers are free
for u in (-20.3, -19.72): [via('VBAT', u, v, .5, .25) for v in (-3.37, -3.93)]; SEGS += [('VBAT', B, .4, (u, -3.37), (u, -3.93)), *[('VBAT', F, .3, a, b) for a, b in (((-20.1, -1.69), (-20.5, -1.69)), ((-20.5, -1.69), (-20.65, -1.84)), ((-20.65, -1.84), (-20.65, -3.02)), ((-20.65, -3.02), (-20.3, -3.37)))], ('VBAT', B, .4, (-20.3, -3.65), (-19.72, -3.65))]                  # surge diode, between the pads of L2
BOOST = [('D1', '1', 1.7, 0), ('D1', '2', 2.2, 10), ('C81', '1', .75, 3), ('C81', '2', .75, 3), ('C85', '1', .75, 3), ('C85', '2', .75, 3), ('D2', '2', .7, 3), ('D3', '2', .7, 3), ('C1', '2', .7, 3), ('C4', '2', .6, 1), ('C83', '2', .6, 2), ('C87', '2', .6, 2)]
BAREA = {}
_pos = json.load(open(HERE + '/placement.json'))
for _r, _k, _e, _n in BOOST:
    _q = next(q for q in geom.pads(_r, _pos[_r]) if q[0] == _k); _net = _d.PARTS[_r]['pins'][_k]; _b = box(max(_q[1] - _q[3] / 2 - _e, -22.6), _q[2] - _q[4] / 2 - _e, min(_q[1] + _q[3] / 2 + _e, 22.6), _q[2] + _q[4] / 2 + _e); BAREA[_r, _k] = (_net, _b, _n)
