"""Planned copper of the ESC: areas and vias of the power path, shared by copper.py (writes them) and silk.py. Board frame, mm.

Stack: F.Cu parts and power areas | In1 GND | In2, In3 VBAT, below the low-side MOSFETs the phases | In4 GND | B.Cu capacitors, phases, signals.
Front half-bridge from the edge inwards: motor pad, phase vias, GND vias, low side, phase vias, high side, VBAT and GND vias. The rear is turned by 180 degrees.
"""
import math
F, I1, I2, I3, I4, B = 'F.Cu', 'In1.Cu', 'In2.Cu', 'In3.Cu', 'In4.Cu', 'B.Cu'
COL = (4.0, 9.7, 15.4); SLOT = [-2.03 + .58 * i for i in range(8)]
CH = {2: (1, COL), 4: (1, (-15.4, -9.7, -4.0)), 3: (-1, COL), 1: (-1, (-15.4, -9.7, -4.0))}     # half (+1 front, -1 rear), columns of phases A, B, C before turning
box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
FID = ((25.0, 17.0), (25.0, -17.0))                                                        # bottom fiducials: no via around them
AREAS, VIAS = [], []                                                                      # (net, layers, priority, polygon), (net, u, v)


def area(net, layers, prio, poly): AREAS.append((net, layers, prio, poly))
def via(net, u, v):
    if min(math.dist((u, v), f) for f in FID) > 1.4: VIAS.append((net, round(u, 3), round(v, 3)))


for k, (s, cols) in CH.items():
    t = lambda p: [(s * x, s * y) for x, y in p]
    for x, u in zip('ABC', cols):
        n = 'M%d%s' % (k, x)
        area(n, (F,), 4, t([(u - 1.35, 12.95), (u + 2.26, 12.95), (u + 2.26, 20.16), (u - 2.26, 20.16), (u - 2.26, 14.3), (u - 1.35, 14.3)]))     # high-side source, low-side drain; leaves the gate pad out
        area(n, (F,), 4, t(box(u - 2.26, 23.1, u + 2.26, 26.95))); area(n, (I2, I3, B), 4, t(box(u - 2.3, 14.22, u + 2.3, 24.2)))
        area('GND', (F,), 3, t([(u - 1.35, 20.45), (u + 2.26, 20.45), (u + 2.26, 22.95), (u - 2.26, 22.95), (u - 2.26, 21.95), (u - 1.35, 21.95)]))              # low-side source, solid to its vias
        area('VBAT', (F,), 3, t(box(u - 2.26, 6.57, u + 2.26, 12.5))); [(area('VBAT', (B,), 3, t(box(u - a, b, u - .22, c))), area('GND', (B,), 3, t(box(u + .22, b, u + a, c)))) for a, b, c in ((2.26, 6.57, 7.67), (1.88, 7.6, 13.75))]
        area('SN%s%d' % (x, k), (B,), 5, t(box(u - .36, 19.28, u + .36, 20.76))); area('GND', (B,), 5, t(box(u - 2.26, 21.95, u + 2.26, 22.95))); area('GND', (B,), 5, t(box(u - .75, 21.04, u + .75, 22.0)))      # snubber below the low-side MOSFET
        for d in SLOT:
            for v in (23.93, 23.37) + (() if abs(d) < .5 else (15.08, 14.52)): via(n, s * (u + d), s * v)                 # the gap lets the ground return pass on In1 and In4
            if abs(d) > 1.3: [via('GND', s * (u + d), s * v) for v in (22.72, 22.16)]                                      # the gap lets the phase pass on In2 and In3
            for v in (6.8, 7.36): via('GND' if d > 1.3 else 'VBAT', s * (u + d), s * v)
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
area('VBAT', (I2, I3), 1, [(-24.6, -13.95), (-22.0, -13.95), (-22.0, -18.6), (-18.0, -18.6), (-18.0, -13.95), (18.0, -13.95), (18.4, -13.95), (18.4, -18.2), (27.1, -18.2), (27.1, 18.45), (18.6, 18.45), (18.6, 13.95), (-18.6, 13.95), (-18.6, 6.3), (-24.6, 6.3)])
for l in (F, I1, I2, I3, I4, B): area('GND', (l,), 0, box(-27.2, -27.2, 27.2, 27.2))
ANTENNA = (-27.6, -14.0, -24.85, 6.0)                                                     # no copper: radio module of the flight controller above
# Kelvin taps of the shunts: between their pads
TAP = {'VBAT_IN': (23.4, 9.9), 'VBAT': (23.4, 12.3)}
KELVIN = [('VBAT_IN', F, (22.6, 9.1), (23.4, 9.9)), ('VBAT_IN', F, (24.2, 9.1), (23.4, 9.9)), ('VBAT', F, (22.6, 13.1), (23.4, 12.3)), ('VBAT', F, (24.2, 13.1), (23.4, 12.3)),
          ('VBAT_IN', B, (23.4, 9.9), (22.6, 9.1)), ('VBAT_IN', B, (22.6, 9.1), (22.6, 8.51)), ('VBAT', B, (23.4, 12.3), (24.2, 11.5)), ('VBAT', B, (24.2, 11.5), (24.2, 8.51))]
