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
def via(net, u, v, size=.45, drill=.3): VIAS.append((net, round(u, 3), round(v, 3), size, drill))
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
    for i in range(7): via(n, *t(-1.95 + .65 * i, 6.9), .5, .3)                                       # between source metal (ends at 6.34, at most 6.58) and drain metal (from 7.55, at least 7.15)
    c0 = m * COL0[a]
    for x in (-1.27, -.735, -.2, .34) + ((2.2,) if s * c0 > 0 and a < 3 else (2.25,) if s * c0 < 0 and a < 3 else (2.4,)): via('GND', c0 + s * x, s * 4.97)
    for x in (-1.2, -.6, 0, .6, 1.2): via(n, *q(p + x, 15.6), .5, .3)
    for x in (-.9, -.3, .3, .9): via(n, *q(p + x, 16.09), .5, .3)
for s in (1, -1):
    y = lambda z: [(a, s * b) for a, b in z]
    area('VBAT', (F,), 4, y([(-16.9, 7.4), (16.9, 7.4), (16.9, 11.85), (13.85, 11.85), (12.5, 13.2), (-12.5, 13.2), (-13.85, 11.85), (-16.9, 11.85)]))
    area('GND', (F,), 4, y(box(-11.7, 13.4, 11.7, 15.05)))
    for u in GAPU:
        for i in range(7): via('VBAT', u, s * (8.35 + .56 * i), *((.45, .3) if abs(u) > 16 else (.5, .3)))                     # none at 7.1-8.1: there the drain bars of the low side stand 0.1 mm over the board
    for u in (-7.8, -3.9, 0, 3.9, 7.8): via('VBAT', u, s * 12.65)
    for u, v in [(0, 13.71), (0, 14.27), (0, 14.83)] + [(e * a, b) for e in (1, -1) for a, b in ((1.95, 13.71), (3.9, 13.71), (3.9, 14.27), (3.9, 14.83), (5.85, 13.71), (7.8, 14.27), (7.8, 14.83), (9.4, 13.71), (11.6, 13.71))]: via('GND', u, s * v)
# planes
ROW = [(13.85, 11.8), (11.7, 15.05), (-11.7, 15.05), (-13.85, 11.8)]
area('VBAT', (I2,), 1, [(-22.6, -14.4), (-18.9, -14.4), (-18.9, -11.8), (-13.85, -11.8), (-11.7, -15.05), (11.7, -15.05), (13.85, -11.8), (18.8, -11.8), (18.8, -14.3), (22.65, -14.3), (22.65, 14.6), (18.8, 14.6), (18.8, 11.8), *ROW, (-18.9, 11.8), (-18.9, 14.4), (-22.6, 14.4)])      # in the centre it flows round the common lines: battery, not ground, so the ground vias need no ring here
area('VBAT', (I3,), 1, [(-22.6, 6.3), (22.65, 6.3), (22.65, 14.6), (18.8, 14.6), (18.8, 11.8), *ROW, (-22.6, 11.8)])
area('VBAT', (I3,), 1, [(-16.9, -6.3), (-16.9, -11.8), (-13.85, -11.8), (-11.7, -15.05), (11.7, -15.05), (13.85, -11.8), (18.8, -11.8), (18.8, -14.3), (22.65, -14.3), (22.65, -6.3)])
from shapely.geometry import Polygon as _P
RIM = list(_P(OUTL).buffer(-.3, join_style=2).exterior.coords)[:-1]
NOPOUR = box(-17.2, -6.25, 17.0, 6.25)                                                   # In2 carries the common lines here: no ground pour, so the ground vias have no ring on it; In1 beside it is solid ground
for l in (F, *INNER, B):                                                                 # on the supply layers the ground stays outside the supply area: no ground crumbs in its via holes
    g = _P(RIM)
    for n, ly, prio, poly in list(AREAS):
        if n == 'VBAT' and prio == 1 and l in ly: g = g.difference(_P(poly).buffer(.05, join_style=2))
    for q in getattr(g, 'geoms', [g]):
        if q.area > .5: area('GND', (l,), 0, list(q.exterior.coords)[:-1])
# right strip. Bottom, v: R1 10.7 - 3.7 | BAT+ 3.5 - -3.5 | R2 -3.7 - -10.7. Top: J1 13.9 - 2.8 | BAT- 2.3 - -4.7 | amplifier -9.0 - -16.2
# The battery lead and both shunts stand in one line on the bottom: no via between them, and each shunt ends at the height of its MOSFET row. BAT- lies above BAT+ and has the ground plane one layer below it.
area('VBAT_IN', (B,), 5, [(18.65, 5.5), (18.65, 3.7), (18.9, 3.45), (18.9, -3.45), (18.65, -3.7), (18.65, -5.5), (22.68, -5.5), (22.68, 5.5)])
area('GND', (F,), 5, box(17.75, -8.85, 22.68, 2.4))
area('GND', (F,), 5, box(20.95, 2.4, 22.68, 9.0))
VB = [(17.95, 8.9), (22.65, 8.9), (22.65, 14.6), (18.8, 14.6), (18.4, 13.5), (18.2, 12.8), (17.35, 12.45), (16.86, 11.95), (16.86, 10.2), (17.95, 9.6)]
area('VBAT', (B,), 5, VB); area('VBAT', (B,), 5, [(17.95, -8.9), (22.65, -8.9), (22.65, -13.6), (22.05, -14.2), (22.05, -14.5), (18.8, -14.5), (18.4, -13.5), (18.2, -12.8), (17.35, -12.45), (16.86, -11.95), (16.86, -9.4), (17.95, -9.4)])
area('VBAT', (F,), 5, [(18.85, 12.35), (20.55, 12.35), (20.55, 14.1), (22.05, 14.1), (22.05, 15.9), (20.5, 15.9), (19.2, 14.6), (18.85, 14.6)]); area('VBAT', (F,), 5, box(20.8, 10.75, 22.65, 12.55))
area('VBAT', (F,), 5, [(16.5, -7.7), (16.95, -7.7), (18.3, -9.05), (18.65, -9.4), (18.65, -10.62), (22.05, -10.62), (22.05, -14.55), (18.8, -14.55), (18.4, -13.5), (18.2, -12.8), (17.35, -12.45), (17.2, -11.85), (16.5, -11.85)])
for u in (21.23, 21.8, 22.35): [via('VBAT', u, v, .55, .3) for v in (11.12, 11.74)]
for u in (19.09, 19.7): via('VBAT', u, 11.35, .5, .3)
for v in (12.65, 13.25, 13.85): [via('VBAT', u, v, .6, .3) for u in (19.1, 19.7, 20.3)]
for u in (20.9, 21.5): via('VBAT', u, 14.35, .5, .3)
for v in (-9.75, -10.35, -10.95, -11.55): [via('VBAT', u, v, .5, .3) for u in (17.2, 17.75, 18.29)]
for v in (-11.12, -11.72, -12.3, -12.9, -13.5, -14.1): [via('VBAT', u, v, .6, .3) for u in (19.35, 19.94, 20.53, 21.12, 21.71)]
for i in range(10): via('GND', 18.4, 1.6 - .55 * i, .5, .3)                            # beside the wire pad
for v in (5.95, 6.55, 7.15, 7.75, 8.35): [via('GND', u, v, .6, .3) for u in (21.23, 21.79, 22.35)]                 # under the connector, between the pads of R1
for u, v in ((20.86, -6.05), (21.59, -6.05), (20.6, -6.76), (21.32, -6.76), (20.74, -7.47), (21.46, -7.47), (21.76, -8.18)): via('GND', u, v, .6, .3)      # behind the wire pad, between the pads of R2
[via('GND', 22.45, 2.35 - .56 * i, .5, .3) for i in range(14)]; [via('GND', 22.45, v, .5, .3) for v in (4.7, 5.26)]      # edge side of the wire pad
via('GND', 16.75, 6.3); via('GND', 22.42, 14.35, .5, .3)
# FC link: contact, track below the body of the connector, via beside the wire pad. The middle of the strip (v -6.3 - 6.3) is free on the inner layers
LINK = {'VBAT': (.25, (17.3, 4.8), (16.9, 4.4), (16.76, 4.26), (16.76, 4.1)), 'CUR': (.15, (18.4, 6.715), (19.05, 6.715)),
        'TLM': (.15, (18.4, 7.765), (19.29, 7.765), (19.5, 7.555), (19.5, 6.5), (19.42, 6.42), (19.42, 4.595), (19.15, 4.325), (17.625, 4.325), (17.45, 4.15)),
        'M1': (.15, (18.4, 8.85), (19.53, 8.85), (19.8, 8.58), (19.8, 6.37), (19.72, 6.29), (19.72, 4.28), (19.45, 4.01), (18.295, 4.01), (18.16, 3.875)),
        'M2': (.15, (18.4, 9.85), (19.83, 9.85), (20.1, 9.58), (20.1, 6.24), (20.02, 6.16), (20.02, 3.695), (19.75, 3.425), (17.035, 3.425), (16.91, 3.3)),
        'M3': (.15, (18.4, 10.85), (20.13, 10.85), (20.4, 10.58), (20.4, 6.11), (20.32, 6.03), (20.32, 3.395), (20.05, 3.125), (17.895, 3.125), (17.745, 2.975)),
        'M4': (.15, (18.4, 11.85), (20.43, 11.85), (20.7, 11.58), (20.7, 5.98), (20.62, 5.9), (20.62, 3.095), (20.35, 2.825), (18.755, 2.825), (18.575, 2.645))}
for n, (w, *z) in LINK.items(): SEGS += [(n, F, w, a, b) for a, b in zip(z, z[1:])]; via(n, *z[-1])
SEGS += [('GND', F, .25, (17.2, 5.85), (16.75, 6.3)), ('GND', F, .3, (22.42, 13.4), (22.42, 14.35))]
# exposed pads of driver and controller, one above the other: open vias on the cross between the paste openings
CHIPS = (-12.825, -4.275, 4.275, 12.825)
for u in CHIPS:
    via('GND', u, 0)
    for e in (.72,): [via('GND', u + e * x, e * y) for x, y in ((1, 0), (-1, 0), (0, 1), (0, -1))]
SEGS += [('VBAT', B, .4, (u, s * 8.35), (u, s * 11.71)) for s in (1, -1) for u in GAPU]          # joins the rings of each via column on the bottom: no narrow gaps between them
# Kelvin taps from the middle of the inner edge of each shunt pad
KEEP = [((B,), box(18.75, 5.6, 21.95, 8.8)), ((B,), box(18.75, -8.8, 21.95, -5.6))]
KEEP += [((B,), box(*sorted((math.copysign(16.3, u), math.copysign(17.2, u)))[:1], min(s * 6.62, s * 8.02), max(math.copysign(16.3, u), math.copysign(17.2, u)), max(s * 6.62, s * 8.02)) if abs(u) > 16 else box(u - .5, min(s * 6.62, s * 8.02), u + .5, max(s * 6.62, s * 8.02))) for s in (1, -1) for u in GAPU]          # no copper below the drain bars but that of their own phase
tap = lambda n, *z: SEGS.extend((n, B, .16, a, b) for a, b in zip(z, z[1:]))
tap('VBAT_IN', (20.35, 5.35), (20.35, 5.58), (20.23, 5.7), (17.74, 5.7), (17.45, 5.99)); tap('VBAT', (20.35, 9.05), (20.35, 8.82), (20.2, 8.67), (17.72, 8.67), (17.48, 8.91))
tap('VBAT_IN', (20.35, -5.35), (20.35, -5.74), (20.2, -5.89), (17.6, -5.89)); tap('VBAT', (20.35, -9.05), (20.35, -8.8), (20.2, -8.65), (17.71, -8.65), (17.6, -8.76))
# ground pins of driver and controller straight into the exposed pad
import geom, design as _d
STUBS = {'U42': ('5', '6', '7', '8', '21'), 'U41': ('1', '16')}
READY = {('U1', '4')} | {('J1', str(i)) for i in range(1, 9)}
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
for u in (-20.3, -19.72): [via('VBAT', u, v, .5, .3) for v in (-3.37, -3.93)]; SEGS += [('VBAT', B, .4, (u, -3.37), (u, -3.93)), *[('VBAT', F, .3, a, b) for a, b in (((-20.1, -1.69), (-20.5, -1.69)), ((-20.5, -1.69), (-20.65, -1.84)), ((-20.65, -1.84), (-20.65, -3.02)), ((-20.65, -3.02), (-20.3, -3.37)))], ('VBAT', B, .4, (-20.3, -3.65), (-19.72, -3.65))]                  # surge diode, between the pads of L2
BOOST = [('D1', '1', 1.7, 0), ('D1', '2', 2.2, 10), ('C81', '1', .75, 3), ('C81', '2', .75, 3), ('C85', '1', .75, 3), ('C85', '2', .75, 3), ('D2', '2', .7, 3), ('D3', '2', .7, 3), ('C1', '2', .7, 3), ('C4', '2', .6, 1), ('C83', '2', .6, 2), ('C87', '2', .6, 2)]
BAREA = {}
_pos = json.load(open(HERE + '/placement.json'))
for _r, _k, _e, _n in BOOST:
    _q = next(q for q in geom.pads(_r, _pos[_r]) if q[0] == _k); _net = _d.PARTS[_r]['pins'][_k]; _b = box(max(_q[1] - _q[3] / 2 - _e, -22.6), _q[2] - _q[4] / 2 - _e, min(_q[1] + _q[3] / 2 + _e, 22.6), _q[2] + _q[4] / 2 + _e); BAREA[_r, _k] = (_net, _b, _n)
