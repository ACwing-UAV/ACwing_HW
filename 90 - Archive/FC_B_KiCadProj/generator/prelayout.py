"""Hand-planned copper: pours, power islands, thermal vias, supply and ground vias, USB pair.

Works on the saved file as text, coordinates in the board frame (u, v). usage: prelayout.py <board>
"""
import json, math, os, re, sys, uuid
import design as d
from geom import pads
from shapely.geometry import Point, Polygon
HERE = os.path.dirname(os.path.abspath(__file__)); BOARD = sys.argv[1]
pos = {k: tuple(v) for k, v in json.load(open(HERE + '/placement.json')).items()}
NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0a001'); out = []; n = [0]
def uid(): n[0] += 1; return str(uuid.uuid5(NS, str(n[0])))
XY = lambda u, v: '%.4f %.4f' % (150 + u, 100 - v)
HVN = {'VBAT', 'VBAT_IN', 'VBAT_F', 'VBAT_SW', 'VBAT_DMP', 'BUCK_LX', 'BUCK_BOOT', 'BUCK_VCC'}
PADS = []            # (ref, num, u, v, w, h, net, layers)
for r, p in pos.items():
    for num, u, v, w, h, typ in pads(r, p):
        PADS.append((r, num, u, v, w, h, d.PARTS[r]['pins'].get(num), 'FB' if typ != 'smd' else ('F' if p[3] == 'T' else 'B')))
PAD = {}
for q in PADS: PAD.setdefault((q[0], q[1]), []).append(q)
SENS = [('U5', 1.75, 1.5), ('U6', 1.75, 1.5), ('U7', 1.2, 1.2), ('U8', 1.2, 1.2)]   # no via under a MEMS package
CARD_KO = [(2.475, -19.625, 3.225, -16.025), (2.475, -14.825, 3.225, -11.575), (1.425, -25.025, 2.125, -17.425), (-9.475, -27.175, -6.925, -25.825), (-7.275, -17.725, 1.425, -16.125)]   # contact areas of the card socket
# logo and name tags on the silkscreen: no stitching via through them (routed vias: negotiate.py keeps the ink of the top logo free)
ARTWORK = [(-13.9, -14.2, -8.0, -9.1), (20.8, -4.2, 26.4, -2.8), (-13.8, 22.6, -12.4, 26.6), (12.4, 22.6, 13.8, 26.6), (20.8, 13.8, 26.4, 15.2), (-12.3, -20.0, -8.0, -18.6), (-2.8, -20.0, 1.5, -18.6), (-11.0, 24.0, -3.0, 25.8), (3.0, 24.0, 11.0, 25.8), (23.1, 6.4, 24.9, 13.6), (23.1, -2.6, 24.9, 4.6), (-14.1, 4.9, -10.6, 6.6), (-14.1, 2.4, -10.6, 4.0), (17.5, -5.5, 22.2, -3.9)]
LOGO_BACK = [(-6.1, -6.4, 6.1, 7.3)]
INK = [(g.bounds, g) for q in json.load(open(HERE + '/ink.json')).values() for p in q if len(p) > 3 for g in [Polygon(p).buffer(0).buffer(.12)]]     # outlines saved by silk.py
VIAS, SEGS = [], []  # (u, v, net), (a, b, w, net, layer)


def rect_dist(u, v, q): return math.hypot(max(abs(u - q[2]) - q[4] / 2, 0), max(abs(v - q[3]) - q[5] / 2, 0))
def seg_pt(p, a, b):
    L = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2; t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L))
    return math.dist(p, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
def seg_seg(a, b, c, e):
    k = 12; return min(seg_pt((a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k), c, e) for i in range(k + 1))
def clr(n1, n2): return 0.16 if 'USB_D' in str(n1) + str(n2) or 'USB_C_' in str(n1) + str(n2) else 0.21 if (n1 in HVN) != (n2 in HVN) or (n1 in HVN and n1 != n2) else 0.135


def via_ok(u, v, net, r=0.225):
    if any(x0 < u < x1 and y0 < v < y1 and g.contains(Point(u, v)) for (x0, y0, x1, y1), g in INK): return False      # drill 0.03 mm clear of the artwork
    if any(x[0][0] - r < u < x[1][0] + r and x[0][1] - r < v < x[2][1] + r for x in MOAT): return False
    if max(abs(u), abs(v)) > 27.5 - 0.35 - r: return False
    if any(x0 - r < u < x1 + r and y0 - r < v < y1 + r for x0, y0, x1, y1 in CARD_KO): return False
    for s, hu, hv in SENS:
        if abs(u - pos[s][0]) < hu + 0.1 and abs(v - pos[s][1]) < hv + 0.1: return False
    if u < -24.85 and -8.1 < v < -0.2: return False
    for q in PADS:
        if q[0][0] == 'H' and math.dist((u, v), (q[2], q[3])) < 3.4: return False
        if abs(u - q[2]) < 4 and abs(v - q[3]) < 4 and rect_dist(u, v, q) < r + (0.7 if q[0][:3] == 'FID' else 0.125 if q[6] == net else clr(net, q[6])): return False
    for a, b, w, nt, ly in SEGS:
        if nt != net and seg_pt((u, v), a, b) < r + w / 2 + clr(net, nt): return False
    return all(math.dist((u, v), x[:2]) >= (0.60 if x[2] == net else 0.45 + clr(net, x[2])) for x in VIAS)


def seg_ok(a, b, w, net, ly):
    if ly[0] == 'B' and any(x0 - w < a[0] + (b[0] - a[0]) * i / 10 < x1 + w and y0 - w < a[1] + (b[1] - a[1]) * i / 10 < y1 + w for x0, y0, x1, y1 in CARD_KO for i in range(11)): return False
    if any(m[0][0] - w < a[0] + (b[0] - a[0]) * i / 10 < m[1][0] + w and m[0][1] - w < a[1] + (b[1] - a[1]) * i / 10 < m[2][1] + w for m in MOAT for i in range(11)): return False
    for q in PADS:
        if q[6] == net and net is not None or ly[0] not in q[7]: continue
        if min(rect_dist(a[0] + (b[0] - a[0]) * i / 10, a[1] + (b[1] - a[1]) * i / 10, q) for i in range(11)) < w / 2 + clr(net, q[6]): return False
    for x in VIAS:
        if x[2] != net and seg_pt(x[:2], a, b) < 0.225 + w / 2 + clr(net, x[2]): return False
    return all(s[3] == net or s[4] != ly or seg_seg(a, b, s[0], s[1]) >= w / 2 + s[2] / 2 + clr(net, s[3]) for s in SEGS)


def via(u, v, net): VIAS.append((u, v, net))
def seg(a, b, w, net, ly='F.Cu'): SEGS.append((a, b, w, net, ly))
def path(pts, w, net, ly='F.Cu'):
    for a, b in zip(pts, pts[1:]): seg(a, b, w, net, ly)


def link(cap, pin):
    """Direct top-layer track from an MCU supply pin to its capacitor."""
    a, b = PAD['U4', pin][0], PAD[cap, '1'][0]; net = a[6]; side = a[4] > a[5]; m = (b[2], a[3]) if side else (a[2], b[3])
    if side and abs(m[1] - b[3]) < b[5] / 2 - .08: pts = [a[2:4], m]
    elif not side and abs(m[0] - b[2]) < b[4] / 2 - .08: pts = [a[2:4], m]
    else: pts = [a[2:4], m, b[2:4]]
    if all(seg_ok(p, q, .2, net, 'F.Cu') for p, q in zip(pts, pts[1:])): path(pts, .2, net)
    else: print('no direct link', cap, pin)


def drop(ref, num, count=1, w=None, prefer=None, reach=1.6):
    """Supply/ground via(s) beside a pad with a short track; never inside a pad."""
    done = 0
    for q in PAD[ref, num]:
        net, ly = q[6], 'F.Cu' if 'F' in q[7] else 'B.Cu'; ww = w or min(0.4, q[4], q[5]); c = []
        for i in range(-60, 61):
            for j in range(-60, 61):
                u, v = q[2] + i * 0.05, q[3] + j * 0.05; g = rect_dist(u, v, q)
                if 0.35 <= g <= reach:
                    s = g + 0.15 * (math.dist((u, v), (q[2], q[3])))
                    if prefer: s += 0.5 * math.dist((u, v), prefer)
                    c.append((s, u, v))
        k = 0
        for s, u, v in sorted(c):
            # the stub leaves the pad perpendicular to the side facing the via
            a = (min(max(u, q[2] - q[4] / 2 + ww / 2), q[2] + q[4] / 2 - ww / 2), min(max(v, q[3] - q[5] / 2 + ww / 2), q[3] + q[5] / 2 - ww / 2))
            if via_ok(u, v, net) and seg_ok(a, (u, v), ww, net, ly):
                via(u, v, net); seg(a, (u, v), ww, net, ly); k += 1
                if k == count: break
        done += k
        if k == 0 and reach < 3: return drop(ref, num, 1, 0.2, prefer, 3.2)
        if k < count: print('drop', ref, num, net, k, 'of', count)
    return done



# ---------------------------------------------------------------- USB pair, routed first (F.Cu over the L2 plane)
def usb():
    w, g, c = 0.2, 0.35, 1.0
    X = lambda r, k: PAD[r, k][0][2:4]
    for net, k, up, xl, tail, pin, cc in (('USB_DP', '4', -13.5, -11.0, -4.0, '71', c), ('USB_DM', '6', -13.85, -11.35, -3.65, '70', c + g * (2 - math.sqrt(2)))):
        a, e = X('U14', k), X('U4', pin)
        path([a, (a[0], up - 0.6), (a[0] - 0.6, up), (xl + cc, up), (xl, up + cc), (xl, tail - cc), (xl + cc, tail)] + ([(-9.2, tail), (-9.05, e[1])] if tail != e[1] else []) + [e], w, net)
    m1, p3 = X('U14', '1'), X('U14', '3')
    path([m1, (m1[0], -18.75), (8.65, -18.95), (8.65, -20.0)], w, 'USB_C_DM'); path([(8.65, -18.95), (9.65, -18.95), (9.65, -20.0)], w, 'USB_C_DM')
    path([p3, (p3[0], -19.0), (10.15, -19.2), (10.15, -21.25), (9.15, -21.25), (9.15, -20.0)], w, 'USB_C_DP')


# ---------------------------------------------------------------- pours: (net, layer, priority, polygon)
box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
ALL = box(-27.2, -27.2, 27.2, 27.2)
ZONES = [
    ('GND', 'F.Cu', 0, ALL), ('GND', 'In1.Cu', 0, ALL), ('GND', 'In2.Cu', 0, ALL), ('GND', 'B.Cu', 0, ALL),
    ('VBAT_IN', 'F.Cu', 6, [(-4.0, 23.0), (-3.0, 23.0), (-3.0, 21.2), (-3.8, 20.6), (-5.2, 20.6), (-6.2, 19.9), (-6.2, 17.95), (-7.6, 17.95), (-7.6, 19.9), (-5.2, 21.4), (-4.0, 21.4)]),
    ('VBAT_F', 'F.Cu', 6, [(-4.85, 19.9), (-0.4, 20.25), (-0.4, 17.0), (0.35, 17.0), (0.35, 15.2), (-1.85, 15.2), (-1.85, 17.0), (-2.6, 17.9), (-4.85, 17.9)]),
    ('VBAT_SW', 'F.Cu', 6, [(-8.0, 11.8), (-6.0, 11.8), (-6.0, 12.9), (0.3, 12.9), (0.3, 14.7), (-6.0, 14.7), (-6.0, 16.9), (-7.9, 17.4), (-7.95, 19.4), (-10.5, 19.4), (-10.5, 17.9), (-8.35, 17.5), (-8.0, 16.8)]),
    ('VBAT', 'F.Cu', 5, [(-10.3, 17.3), (-8.4, 17.3), (-8.4, 9.9), (-10.5, 9.9), (-12.7, 9.7), (-12.9, 8.1), (-14.2, 8.1), (-14.2, 9.0), (-13.2, 9.9), (-15.0, 10.0), (-15.0, 11.4),
                          (-10.4, 11.5), (-10.4, 15.9), (-12.7, 15.9), (-12.7, 17.3)]),
    ('BUCK_LX', 'F.Cu', 6, [(-23.2, 10.6), (-22.5, 10.6), (-22.5, 8.1), (-21.3, 8.1), (-21.3, 5.9), (-18.6, 5.9), (-18.6, 8.0), (-20.8, 8.6), (-20.8, 10.8), (-19.2, 10.8), (-19.2, 11.95), (-20.8, 12.0), (-20.8, 13.4), (-23.2, 13.4)]),
    ('5V_BUCK', 'F.Cu', 5, [(-26.9, 14.2), (-24.4, 14.2), (-24.4, 9.6), (-23.6, 7.2), (-20.6, 7.2), (-20.6, 5.3), (-18.4, 5.3), (-18.4, 3.2), (-19.8, 3.2), (-20.6, 4.6), (-23.4, 5.3), (-23.4, 7.0), (-26.9, 7.0)]),
    ('B33_SW', 'F.Cu', 6, [(9.2, 13.0), (10.3, 13.0), (10.3, 13.6), (11.6, 13.6), (11.6, 14.9), (12.7, 14.9), (12.7, 15.6), (10.3, 15.6), (10.3, 16.3), (9.2, 16.3)]),
    ('+5V', 'In2.Cu', 3, [(-16.6, -1.3), (-13.2, -1.3), (-13.2, 16.6), (11.6, 16.6), (11.6, 12.9), (16.6, 12.9), (16.6, -2.9), (19.4, -2.9), (19.4, -14.2), (10.4, -14.2), (-11.2, -15.2), (-11.2, -24.2), (0.0, -24.2), (0.0, -16.8), (21.4, -16.0),
                         (21.4, -10.2), (23.6, -10.2), (23.6, -8.2), (21.4, -8.2), (21.4, 18.3), (19.4, 19.4), (-15.6, 19.4), (-15.6, 3.4), (-18.9, 3.4), (-18.9, 1.2), (-16.6, 1.2)]),
    ('3V3_D', 'In2.Cu', 4, [(-10.2, -13.2), (3.2, -13.2), (3.2, -10.4), (10.0, -10.4), (10.0, -3.2), (16.2, -3.2), (16.2, 9.6), (10.0, 9.6), (10.0, 12.2), (7.8, 12.2), (7.8, 16.2),
                           (0.8, 16.2), (0.8, 11.4), (-10.2, 11.4), (-10.2, -1.7), (-18.4, -1.7), (-18.4, -7.4), (-10.2, -7.4)]),
]
# Slot in every plane round the magnetometer corner, open on one side: no supply return current flows under U8
MOAT = [box(-27.5, -18.0, -12.0, -17.6), box(-12.4, -17.6, -12.0, -8.6), box(-27.5, -9.5, -19.6, -9.1)]
SOLID = {'VBAT_IN', 'VBAT_F', 'VBAT_SW', 'VBAT', 'BUCK_LX', '5V_BUCK', 'B33_SW'}


def zone(net, layer, prio, poly):
    pts = ' '.join('(xy %s)' % XY(*p) for p in poly); solid = net in SOLID; hv = net in HVN
    return ('\t(zone (net "%s") (layer "%s") (uuid "%s") (name "%s %s") (hatch edge 0.5) (priority %d) (connect_pads%s (clearance %g)) (min_thickness 0.2) '
            '(fill yes (thermal_gap 0.18) (thermal_bridge_width 0.3) (island_removal_mode 0)) (polygon (pts %s)))' % (net, layer, uid(), net, layer, prio, ' yes' if solid else '', 0.2 if hv else 0.15, pts))


def spines():
    """Wide tracks inside the power pours, so that no later signal can cut them."""
    p = lambda r, k: PAD[r, k][0][2:4]
    path([p('J1', '1'), (-3.5, 21.4), (-4.0, 20.95), (-5.3, 20.95), p('F1', '1')], 0.6, 'VBAT_IN'); path([p('F1', '2'), p('D1', '1'), p('Q3', '3')], 1.0, 'VBAT_F')
    path([PAD['Q3', '2'][0][2:4], PAD['Q3', '2'][1][2:4]], 1.0, 'VBAT_SW'); path([(-7.05, 15.0), (-7.05, 17.0), (-8.5, 17.9), p('FB1', '1')], 0.6, 'VBAT_SW')
    path([p('C15', '1'), (13.3, 16.0), p('U2', '5')], 0.5, '+5V')
    path([p('FB1', '2'), (-9.4, 15.6), p('C2', '1'), (-9.1, 10.67), p('C1', '1'), (-13.0, 10.67)], 0.8, 'VBAT'); path([(-13.0, 10.7), (-14.12, 10.7)], 0.6, 'VBAT')
    path([p('FB1', '2'), p('R1', '1')], 0.6, 'VBAT'); path([p('C3', '1'), (-12.9, 9.3), (-12.9, 10.67)], 0.4, 'VBAT')
    path([(-19.88, 11.35), (-21.95, 11.35)], 0.6, 'BUCK_LX'); path([(-21.95, 11.4), p('C7', '2')], 0.4, 'BUCK_LX'); path([(-21.15, 11.3), (-21.15, 7.7), (-20.4, 7.0)], 0.5, 'BUCK_LX')
    path([p('L1', '2'), p('C8', '1'), p('C9', '1')], 1.0, '5V_BUCK'); path([p('C9', '1'), (-20.9, 5.0), (-19.5, 4.3), p('Q1', '3')], 0.8, '5V_BUCK')
    path([p('U2', '6'), p('L2', '1')], 0.5, 'B33_SW'); path([p('C16', '2'), (10.95, 14.5)], 0.4, 'B33_SW')
    path([p('L2', '2'), p('C17', '1'), p('C18', '1')], 0.8, '3V3_D')


def keepout(name, layers, poly, pour):
    pts = ' '.join('(xy %s)' % XY(*p) for p in poly)
    return ('\t(zone (net "") (layers %s) (uuid "%s") (name "%s") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.2) (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) '
            '(copperpour %s) (footprints allowed)) (fill (thermal_gap 0.2) (thermal_bridge_width 0.3)) (polygon (pts %s)))' % (' '.join('"%s"' % l for l in layers), uid(), name, pour, pts))


def main():
    spines()
    usb()
    u, v = PAD['U1', '17'][0][2:4]
    for i, j in ((0, 0), (0.55, 0), (-0.55, 0), (0, 0.55), (0, -0.55), (1.15, 0), (-1.15, 0), (0, 1.15), (0, -1.15)): VIAS.append((u + i, v + j, 'GND'))   # between the paste openings
    big = {('D1', '2'): 3, ('D2', '2'): 3, ('C1', '2'): 2, ('C2', '2'): 2, ('C8', '2'): 2, ('C9', '2'): 2, ('C17', '2'): 2, ('C18', '2'): 2, ('C15', '2'): 2, ('C15', '1'): 2, ('Q1', '2'): 3, ('D3', '1'): 2,
           ('C17', '1'): 2, ('C18', '1'): 2, ('J1', '2'): 2, ('J2', '2'): 1, ('C3', '2'): 1}
    seg(PAD['U13', '84'][0][2:4], PAD['U13', '75'][0][2:4], 0.25, 'GND')
    skip = {('U13', '84'), ('U1', '17'), ('J7', 'S1'), ('C19', '9')}
    for c, k in (('C29', '48'), ('C30', '73'), ('C22', '11'), ('C23', '27'), ('C24', '50'), ('C25', '75'), ('C26', '100'), ('C27', '6')): link(c, k)
    # local sensor supply loops and escapes, before the automatic vias
    for y, r8 in ((-5.9125, -5.75), (-11.1125, -10.95)):
        path([(12.32, y), (12.32, y - 1.2375)], 0.2, '3V3_S'); path([(12.8, y - 0.2), (13.28, y - 0.6), (13.28, y - 1.2375)], 0.2, 'GND'); seg((13.3, y), (13.28, y - 1.2375), 0.2, 'GND')
        path([(12.32, y - 1.2375), (11.62, y - 1.2375)], 0.25, '3V3_S'); via(11.62, y - 1.2375, '3V3_S'); path([(13.9625, r8), (15.3, r8)], 0.2, '3V3_S')
    path([(15.3, -5.6), (15.98, -5.6)], 0.2, '3V3_S'); via(15.98, -5.6, '3V3_S')
    path([(-15.8, -14.585), (-15.8, -15.45)], 0.15, 'SENS_SDA'); via(-15.8, -15.45, 'SENS_SDA')
    path([(-15.3, -14.585), (-15.015, -14.585), (-15.015, -14.05)], 0.2, '3V3_S'); path([(-15.015, -14.35), (-14.35, -14.35)], 0.2, '3V3_S'); via(-14.35, -14.35, '3V3_S')
    for r in ('U9', 'U11'): seg(PAD[r, '2'][0][2:4], PAD[r, '7'][0][2:4], 0.3, 'GND')
    order = sorted(big, key=lambda k: -big[k]) + [(q[0], q[1]) for q in PADS if q[6] in ('GND', '3V3_D', '+5V')]
    seen = set()
    for k in order:
        if k in seen or k in skip or k[0] in ('TP11', 'D5') or k in (('U9', '7'), ('U11', '7')) or PAD[k][0][7] == 'FB': continue
        seen.add(k); pref = {('U11', '6'): (17.3, 7.15), ('C55', '1'): (17.3, 8.75), ('U15', '5'): (-8.0, -16.5)}.get(k, (0, 0) if k[0] == 'U4' else None)
        drop(*k, count=big.get(k, 1), prefer=pref, w=0.2 if k[0] in ('U4', 'U13') else None)
    txt = [zone(*z) for z in ZONES]
    for r, hu, hv in SENS:                         # MEMS body: no via; no signal below it; no copper inside the pad ring on top
        a, b = (0.85, 0.6) if r in ('U5', 'U6') else (0.55, 0.55); hu, hv = (1.5, 1.25) if r in ('U5', 'U6') else (1.0, 1.0); u, v = pos[r][:2]; body = box(u - hu, v - hv, u + hu, v + hv)
        txt.append(keepout('MEMS %s top' % r, ['F.Cu'], box(u - a, v - b, u + a, v + b), 'not_allowed'))
        txt.append(keepout('MEMS %s vias' % r, ['F.Cu'], body, 'allowed').replace('(tracks not_allowed)', '(tracks allowed)'))
        if r in ('U7', 'U8'): txt.append(keepout('MEMS %s bottom' % r, ['B.Cu'], body, 'allowed'))   # IMUs: B.Cu lies behind two ground planes

    for i, poly in enumerate(MOAT): txt.append(keepout('MOAT %d' % i, ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu'], poly, 'not_allowed'))
    for a, b, w, net, ly in SEGS: txt.append('\t(segment (start %s) (end %s) (width %g) (layer "%s") (net "%s") (uuid "%s"))' % (XY(*a), XY(*b), w, ly, net, uid()))
    for a, b, net in VIAS: txt.append('\t(via (at %s) (size 0.45) (drill 0.2) (layers "F.Cu" "B.Cu") (net "%s") (uuid "%s"))' % (XY(a, b), net, uid()))
    t = open(BOARD).read(); i = t.rindex('\n)'); m = t.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
    open(BOARD, 'w').write(t[:i] + '\n' + '\n'.join(txt) + t[i:]); print('segments', len(SEGS), 'vias', len(VIAS), 'zones', len(ZONES))


main()
