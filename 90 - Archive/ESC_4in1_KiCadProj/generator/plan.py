"""Planned copper of the ESC: areas and vias of the power path, shared by copper.py (writes them) and silk.py. Board frame, mm.

Stack: F.Cu parts and power areas | In1 GND | In2 to In5 VBAT, below the low-side MOSFETs the phases | In6 GND, signals in the centre band | B.Cu capacitors, phases, signals.
Inner layers 2 oz: 0.20 mm gap, 0.15 mm track (PCBWay); outer layers 1 oz.
Front half-bridge from the edge inwards: motor pad, phase vias, GND vias, low side, phase vias, high side, VBAT and GND vias. The rear is turned by 180 degrees.
"""
import math
F, I1, I2, I3, I4, I5, I6, B = 'F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'In5.Cu', 'In6.Cu', 'B.Cu'; CORE = (I2, I3, I4, I5)
COL = (4.0, 9.7, 15.4); SLOT = [-2.03 + .58 * i for i in range(8)]
CH = {2: (1, COL[::-1]), 4: (1, (-4.0, -9.7, -15.4)), 3: (-1, COL[::-1]), 1: (-1, (-4.0, -9.7, -15.4))}     # half (+1 front, -1 rear), columns of phases A, B, C before turning
box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
FID = ((25.0, 17.0), (25.0, -17.0))                                                        # bottom fiducials: no via around them
OUT = .6                                                                                  # the power stages stand this much further out than the figures below: room for controllers and drivers
AREAS, VIAS = [], []                                                                      # (net, layers, priority, polygon), (net, u, v)


def area(net, layers, prio, poly): AREAS.append((net, layers, prio, poly))
def via(net, u, v):
    if min(math.dist((u, v), f) for f in FID) > 1.4: VIAS.append((net, round(u, 3), round(v, 3)))


for k, (s, cols) in CH.items():
    t = lambda p: [(s * x, s * (y + OUT)) for x, y in p]; row = lambda net, u, v: via(net, s * u, s * (v + OUT))
    for x, u in zip('ABC', cols):
        n = 'M%d%s' % (k, x)
        area(n, (F,), 4, t([(u - 1.35, 12.95), (u + 2.26, 12.95), (u + 2.26, 20.16), (u - 2.26, 20.16), (u - 2.26, 14.3), (u - 1.35, 14.3)]))     # high-side source, low-side drain; leaves the gate pad out
        area(n, (F,), 4, t(box(u - 2.26, 23.1, u + 2.26, 26.5))); area(n, CORE + (B,), 4, t(box(u - 2.3, 14.22, u + 2.3, 24.2)))
        area('GND', (F,), 3, t([(u - 1.35, 20.45), (u + 2.26, 20.45), (u + 2.26, 22.95), (u - 2.26, 22.95), (u - 2.26, 21.95), (u - 1.35, 21.95)]))              # low-side source, solid to its vias
        area('VBAT', (F,), 3, t(box(u - 2.26, 6.57, u + 2.26, 12.5))); [(area('VBAT', (B,), 3, t(box(u - a, b, u - .22, c))), area('GND', (B,), 3, t(box(u + .22, b, u + a, c)))) for a, b, c in ((2.26, 6.57, 7.67), (1.88, 7.6, 13.75))]
        area('SN%s%d' % (x, k), (B,), 5, t(box(u - .36, 19.28, u + .36, 20.76))); area('GND', (B,), 5, t(box(u - 2.26, 21.95, u + 2.26, 22.95))); area('GND', (B,), 5, t(box(u - .75, 21.04, u + .75, 22.0)))      # snubber below the low-side MOSFET
        for d in SLOT:
            for v in (23.93, 23.37) + (() if abs(d) < .5 else (15.08, 14.52)): row(n, u + d, v)                 # the gap lets the ground return pass on In1 and In6
            if abs(d) > 1.3: [row('GND', u + d, v) for v in (22.72, 22.16)]                                      # the gap lets the phase pass on In2 to In5
        for i in range(8): [row(*(('GND', u + 1.41 + .57 * (i - 6)) if i > 5 else ('VBAT', u - 2.09 + .57 * i)), v) for v in (6.8, 7.36)]       # 0.20 mm between the two nets
# short tracks round every gate driver, drawn for channel 2 (front right): (net, width, points); {k} = channel
DRIVER, DVIA = [('3V3', .2, ((14.3, 2.35), (14.3, 1.55), (14.7, 1.55), (14.7, 1.0), (14.85, .85))), ('VBAT', .2, ((14.18, 2.75), (14.65, 2.75), (14.77, 2.63), (14.77, 2.15), (15.35, 1.57))), ('VBAT', .3, ((15.67, 1.3), (15.67, .55))),
    ('BT{k}', .2, ((14.18, 3.15), (14.87, 3.15), (15.12, 2.9), (15.12, 2.44), (15.32, 2.24), (16.9, 2.24), (17.2, 1.94), (17.2, 1.6))), ('CP{k}', .2, ((14.18, 3.55), (15.45, 3.55), (15.7, 3.3))), ('CN{k}', .2, ((14.18, 3.95), (16.9, 3.95), (17.37, 3.48), (17.37, 3.2))),
    ('VBAT', .2, ((14.18, 4.35), (14.7, 4.35), (14.75, 4.3), (16.2, 4.3), (16.45, 4.55))), ('VG{k}', .2, ((14.18, 4.75), (15.3, 4.75), (15.4, 4.85))), ('GND', .2, ((14.18, 5.15), (13.4, 5.15))), ('OA{k}', .2, ((12.35, .85), (12.75, .85))), ('EN{k}', .2, ((9.95, .85), (10.35, .85))),
    *[('GND', .2, ((u, .95), (u, 1.75))) for u in (10.75, 11.55, 11.95, 13.15, 13.45)], *[('GND', .2, ((u, 5.7), (u, 4.9))) for u in (13.15, 12.35)], ('GND', .2, ((11.55, .7), (11.55, .2), (11.75, 0.0))), ('GND', .2, ((13.15, .7), (13.15, .4), (13.35, .2)))], \
    [('3V3', 14.85, .85), ('VBAT', 15.67, .55), ('VBAT', 16.45, 4.55), ('GND', 11.75, 0.0), ('GND', 13.35, .2)]
DONE = {'U%d2': (2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 22, 24, 41), 'C%d7': (1, 2), 'C%d8': (1, 2), 'C%d5': (1,)}                                                    # pads that need no router
# fan-out of the driver, same drawing for every channel: control inputs straight to the controller, supply, gate strip in front of the pins
FAN = [('3V3', .15, ((3.95, 4.4), (4.6, 4.4))), ('GND', .15, ((3.95, 3.9), (4.6, 3.9))),
    ('HA{k}', .13, ((9.32, 4.35), (7.82, 4.35))), ('HB{k}', .13, ((9.32, 3.95), (7.82, 3.95))), ('HC{k}', .13, ((9.32, 3.55), (8.9, 3.55), (8.25, 2.9), (7.82, 2.9))), ('LA{k}', .13, ((9.32, 3.15), (8.95, 3.15), (8.2, 2.4), (7.88, 2.4))),
    ('LB{k}', .13, ((9.32, 2.75), (8.95, 2.75), (8.1, 1.9), (7.35, 1.9))), ('LC{k}', .13, ((9.32, 2.35), (8.95, 2.35), (8.0, 1.4), (7.1, 1.4), (6.85, 1.65), (6.85, 1.8))), ('3V3', .15, ((9.32, 1.95), (8.95, 1.95), (8.75, 1.75), (8.75, .62))),
    ('LGC{k}', .2, ((9.32, 1.55), (9.32, .934))), ('IG{k}', .15, ((11.15, .8), (11.15, .27), (11.08, .2))), ('VDT{k}', .15, ((9.32, 4.75), (8.62, 4.75), (8.55, 4.82))), ('GL{C}{k}', .15, ((11.95, 5.9), (11.95, 6.1), (12.33, 6.48), (12.42, 6.48))), ('GL{B}{k}', .15, ((12.75, 5.9), (12.75, 6.15), (13.1, 6.5)))]
FVIA = [('3V3', 4.65, 4.47), ('GND', 4.65, 3.82), ('3V3', 8.75, .62), ('LGC{k}', 9.32, .934), ('VDT{k}', 8.55, 4.82), ('IG{k}', 11.08, .2), ('GLC{k}', 12.42, 6.48), ('GLB{k}', 13.1, 6.5)]
FAN2 = {2: [('GHA{k}', .15, ((11.15, 5.9), (11.15, 6.45), (11.1, 6.5))), ('M{k}A', .15, ((11.55, 5.9), (11.55, 6.25), (12.55, 7.25), (12.55, 8.6))), ('GLA{k}', .15, ((13.6, 5.9), (13.6, 6.65), (13.3, 6.95), (13.1, 6.95), (12.88, 7.17), (12.88, 8.6))),
            ('M{k}B', .15, ((10.75, 5.9), (10.75, 6.15), (9.98, 6.92), (7.38, 6.92), (7.15, 7.15), (7.15, 8.6))), ('GHB{k}', .15, ((10.35, 5.9), (10.35, 6.15), (9.86, 6.64), (7.26, 6.64), (6.8, 7.1), (6.8, 8.6))), ('M{k}C', .15, ((9.95, 5.9), (9.95, 6.15), (9.74, 6.36), (7.05, 6.36), (6.77, 6.64), (6.3, 6.64))),
            ('GHC{k}', .15, ((9.32, 5.15), (9.1, 5.15), (8.9, 5.35), (8.9, 5.6)))],
        4: [('SWDIO{k}', .13, ((7.75, 4.87), (7.4, 4.87), (7.106, 4.576))), ('SWCLK{k}', .13, ((7.75, 5.4), (7.273, 5.4), (7.1, 5.227))), 
            ('GHA{k}', .15, ((11.15, 5.9), (11.15, 6.45), (11.1, 6.5))), ('M{k}A', .15, ((11.55, 5.9), (11.55, 6.6), (11.88, 6.93), (14.08, 6.93), (14.3, 7.15), (14.3, 8.6))), ('GLA{k}', .15, ((13.55, 5.9), (13.55, 6.4), (13.8, 6.65), (14.3, 6.65), (14.65, 7.0), (14.65, 8.6))),
            ('M{k}B', .15, ((10.75, 5.9), (10.75, 6.15), (10.0, 6.9), (9.5, 6.9), (9.25, 7.15), (9.25, 8.6))), ('GHB{k}', .15, ((10.35, 5.9), (10.35, 6.15), (9.88, 6.62), (9.35, 6.62), (8.9, 7.07), (8.9, 8.6))), ('M{k}C', .15, ((9.95, 5.9), (9.95, 6.15), (9.76, 6.34), (9.0, 6.34), (8.67, 6.67), (8.0, 6.67))),
            ('GHC{k}', .15, ((9.32, 5.15), (8.9, 5.15), (8.55, 5.5), (8.55, 6.0), (8.21, 6.34), (7.7, 6.34)))]}
FVIA2 = {2: [('GHC{k}', 8.9, 5.6), ('GHA{k}', 11.1, 6.5)], 4: [('SWDIO{k}', 7.106, 4.576), ('SWCLK{k}', 7.1, 5.227), ('GHA{k}', 11.1, 6.5)]}
SEGS, READY, ENDS = [], {(r % k, str(q)) for r, l in DONE.items() for q in l for k in CH} | {(r % k, str(q)) for r, l in {'U%d1': (3, 4, 13, 14, 15, 16, 18, 19), 'U%d2': (4, *range(21, 41))}.items() for q in l for k in CH} | {('U%d1' % k, q) for k in (4, 1) for q in ('20', '21')}, []        # ENDS: copper that waits for the router
for k, (s, dx) in {2: (1, 0.0), 4: (1, -21.5), 3: (-1, 0.0), 1: (-1, -21.5)}.items():
    p = lambda q: (round(s * (q[0] + dx), 4), round(s * q[1], 4))
    for n, w, pts in DRIVER: SEGS += [(n.format(k=k), w, p(a), p(b)) for a, b in zip(pts, pts[1:]) if k != 1 or b != (16.45, 4.55)]
    for n, u, v in DVIA + FVIA + FVIA2[{3: 2, 1: 4}.get(k, k)]: via(n.format(k=k), *p((u, v) if k != 1 or (n, v) != ('VBAT', 4.55) else (17.4, 4.2)))         # channel 1: clear of the board text
    if k == 1: SEGS += [('VBAT', .2, p(a), p(b)) for a, b in (((16.2, 4.3), (17.3, 4.3)), ((17.3, 4.3), (17.4, 4.2)))]
    for n, w, pts in FAN + FAN2[{3: 2, 1: 4}.get(k, k)]:
        n = n.format(k=k, B='B', C='C'); SEGS += [(n, w, p(a), p(b)) for a, b in zip(pts, pts[1:])]
        if n[0] in 'GM' and not any(n == q.format(k=k) for q, *_ in FVIA + FVIA2[{3: 2, 1: 4}.get(k, k)]): ENDS.append((n, *p(pts[-1])))
# right strip: battery, shunts, capacitor
area('VBAT_IN', (F,), 4, box(19.9, .3, 27.1, 9.5)); area('VBAT', (F,), 3, box(18.7, 12.7, 27.1, 18.45)); area('VBAT', (F,), 3, box(19.95, -18.4, 27.1, -12.8))
area('VBAT', (B,), 3, box(19.2, 14.7, 27.1, 18.45)); area('VBAT', (B,), 3, box(20.6, -18.4, 27.1, -16.45))
for i in range(12):
    for v in (15.12, 15.7, 16.28, 16.86, 17.44): via('VBAT', 19.6 + .6 * i, v)
    if i > 1: [via('VBAT', 19.6 + .6 * i, v) for v in (-16.72, -17.32)]
    if i > 0: [via('GND', 19.75 + .6 * i, v) for v in (-7.6, -8.2, -8.8) if 19.75 + .6 * i < 27]
for i in range(14):
    for u in (19.15, 19.75): via('GND', u, -.7 - .6 * i)
    if abs(.7 + .6 * i - 3.8) > .55 and 0 < i < 11: via('GND', 20.35, -.7 - .6 * i)                                              # beside the battery pad, clear of its sign
# surge diode and polarity MOSFET on the left
area('VBAT', (F,), 3, box(-21.0, -18.1, -18.1, -14.3)); [via('VBAT', -20.7 + .6 * i, -14.72) for i in range(4)]
[via('GND', -24.9 + .6 * i, -14.72) for i in range(4)]
area('VBAT', (F,), 4, box(-22.65, 4.7, -21.6, 6.25)); [via('VBAT', -22.13, v) for v in (5.46, 6.02)]                           # drain of the polarity MOSFET
area('VBAT_FC', (F,), 4, [(-24.78, 1.8), (-23.5, 1.8), (-23.5, 5.4), (-24.78, 5.4)])
# planes
area('VBAT', CORE, 1, [(-24.6, -14.55), (-22.0, -14.55), (-22.0, -18.6), (-18.0, -18.6), (-18.0, -14.55), (18.0, -14.55), (18.4, -14.55), (18.4, -18.2), (27.1, -18.2), (27.1, 18.45), (18.6, 18.45), (18.6, 14.55), (-18.6, 14.55), (-18.6, 6.3), (-24.6, 6.3)])
for b in ((-24.6, -6.7, 18.9, 6.7), (-24.6, -13.7, -18.4, -6.0), (18.8, 2.0, 26.2, 5.2)): area('3V3', (I5,), 2, box(*b))                 # 3.3 V plane of the centre band
for l in (F, I1, *CORE, I6, B): area('GND', (l,), 0, box(-27.2, -27.2, 27.2, 27.2))
ANTENNA = (-27.6, -14.0, -24.85, 6.0)                                                     # no copper: radio module of the flight controller above
# Kelvin taps of the shunts: between their pads
TAP = {'VBAT_IN': (23.4, 9.9), 'VBAT': (23.4, 12.3)}
KELVIN = [('VBAT_IN', F, (22.6, 9.1), (23.4, 9.9)), ('VBAT_IN', F, (24.2, 9.1), (23.4, 9.9)), ('VBAT', F, (22.6, 13.1), (23.4, 12.3)), ('VBAT', F, (24.2, 13.1), (23.4, 12.3)),
          ('VBAT_IN', B, (23.4, 9.9), (22.6, 9.1)), ('VBAT_IN', B, (22.6, 9.1), (22.6, 8.51)), ('VBAT', B, (23.4, 12.3), (24.2, 11.5)), ('VBAT', B, (24.2, 11.5), (24.2, 8.51))]
