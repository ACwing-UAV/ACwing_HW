"""Hand-planned copper: pours, power islands, thermal vias, supply and ground vias, USB pair.

Works on the saved file as text, coordinates in the board frame (u, v). usage: prelayout.py <board>
"""
import json, math, os, re, sys, uuid
import design as d
from size import E, X
from geom import pads
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); BOARD = sys.argv[1]
pos = {k: tuple(v) for k, v in json.load(open(HERE + '/placement.json')).items()}
NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0a001'); out = []; n = [0]
def uid(): n[0] += 1; return str(uuid.uuid5(NS, str(n[0])))
XY = lambda u, v: '%.4f %.4f' % (150 + u, 100 - v)
HVN = {'VBAT', 'VBAT_IN', 'VBAT_F', 'VBAT_SW', 'VBAT_DMP', 'BUCK_LX', 'BUCK_BOOT', 'BUCK_VCC'}
PADS = []            # (ref, num, u, v, w, h, net, layers)
for r, p in pos.items():
    for num, u, v, w, h, typ in pads(r, p):
        PADS.append((r, num, u, v, w, h, '~' if typ.startswith('np') else d.PARTS[r]['pins'].get(num), 'FB' if typ != 'smd' else ('F' if p[3] == 'T' else 'B')))
PAD = {}
for q in PADS: PAD.setdefault((q[0], q[1]), []).append(q)
SENS = [('U5', 1.75, 1.5), ('U6', 1.75, 1.5), ('U7', 1.2, 1.2), ('U8', 1.2, 1.2)]   # no via under a MEMS package
CARD_KO = [(a + pos['J8'][0], b + pos['J8'][1], c + pos['J8'][0], e + pos['J8'][1]) for a, b, c, e in ((-2.825, 6.475, .775, 7.225), (-7.275, 6.475, -4.025, 7.225), (-1.425, 5.425, 6.175, 6.125), (6.975, -5.475, 8.325, -2.925), (-2.725, -3.275, -1.125, 5.425))]   # contact areas of the card socket
ISL = json.load(open(HERE + '/islands.json')) if os.path.exists(HERE + '/islands.json') else []
VIAS, SEGS = [], []  # (u, v, net), (a, b, w, net, layer)


def rect_dist(u, v, q): return math.hypot(max(abs(u - q[2]) - q[4] / 2, 0), max(abs(v - q[3]) - q[5] / 2, 0))
def seg_pt(p, a, b):
    L = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2; t = 0 if L == 0 else max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / L))
    return math.dist(p, (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
def seg_seg(a, b, c, e):
    k = 12; return min(seg_pt((a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k), c, e) for i in range(k + 1))
def clr(n1, n2): return 0.21 if '~' in (n1, n2) else 0.16 if 'USB_D' in str(n1) + str(n2) or 'USB_C_' in str(n1) + str(n2) else 0.21 if (n1 in HVN) != (n2 in HVN) or (n1 in HVN and n1 != n2) else 0.135


AREA = {n_: unary_union([Polygon(q).buffer(-.28) for m_, _, q in ISL if m_ == n_]) for n_ in ('3V3_D', '+5V')}
def via_ok(u, v, net, r=0.225):
    if net in AREA and not AREA[net].contains(Point(u, v)): return False
    if any(x[0][0] - r < u < x[1][0] + r and x[0][1] - r < v < x[2][1] + r for x in MOAT): return False
    if max(abs(u), abs(v)) > E - 0.35 - r: return False
    if any(x0 - r < u < x1 + r and y0 - r < v < y1 + r for x0, y0, x1, y1 in CARD_KO): return False
    for s, hu, hv in SENS:
        if abs(u - pos[s][0]) < hu + 0.1 and abs(v - pos[s][1]) < hv + 0.1: return False
    if u < -20.35 - X and -1.8 < v < 8.6: return False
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
def seg(a, b, w, net, ly='F.Cu'):
    """Straight, or with one bend: tracks run at 0, 45 or 90 degrees."""
    dx, dy = b[0] - a[0], b[1] - a[1]; m = min(abs(dx), abs(dy))
    if max(abs(dx), abs(dy)) < 1e-3: return
    if m < 1e-3 or abs(abs(dx) - abs(dy)) < 1e-3: SEGS.append((a, b, w, net, ly)); return
    c = (b[0] - math.copysign(m, dx), b[1] - math.copysign(m, dy)); SEGS.append((a, c, w, net, ly)); SEGS.append((c, b, w, net, ly))
def path(pts, w, net, ly='F.Cu'):
    for a, b in zip(pts, pts[1:]): seg(a, b, w, net, ly)


def link(cap, pin):
    """Direct top-layer track from an MCU supply pin to its capacitor."""
    a, b = PAD['U4', pin][0], PAD[cap, '1'][0]; net = a[6]; side = a[4] > a[5]; m = (b[2], a[3]) if side else (a[2], b[3])
    if side and abs(m[1] - b[3]) < b[5] / 2 - .08: pts = [a[2:4], m]
    elif not side and abs(m[0] - b[2]) < b[4] / 2 - .08: pts = [a[2:4], m]
    else: pts = [a[2:4], m, b[2:4]]
    s = lambda x: math.copysign(1, x)
    if side: x0 = a[2] + s(b[2] - a[2]) * (a[4] / 2 - .1); dy = b[3] - a[3]; dy -= s(dy) * (b[5] / 2 - .1); alt = [a[2:4], (x0, a[3]), (x0 + s(b[2] - a[2]) * abs(dy), a[3] + dy)]; alt.append((b[2], alt[-1][1]))
    else: y0 = a[3] + s(b[3] - a[3]) * (a[5] / 2 - .1); dx = b[2] - a[2]; dx -= s(dx) * (b[4] / 2 - .1); alt = [a[2:4], (a[2], y0), (a[2] + dx, y0 + s(b[3] - a[3]) * abs(dx))]; alt.append((alt[-1][0], b[3]))
    for pts in (pts, alt):
        if all(seg_ok(p, q, .2, net, 'F.Cu') for p, q in zip(pts, pts[1:])): path(pts, .2, net); break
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
        if count == 1 and net == 'GND':                       # a ground via of a neighbour within reach serves both pads
            for x in sorted((x for x in VIAS if x[2] == net and .3 <= rect_dist(x[0], x[1], q) <= 1.3), key=lambda x: rect_dist(x[0], x[1], q)):
                a = (min(max(x[0], q[2] - q[4] / 2 + .1), q[2] + q[4] / 2 - .1), min(max(x[1], q[3] - q[5] / 2 + .1), q[3] + q[5] / 2 - .1))
                if min(abs(x[0] - a[0]), abs(x[1] - a[1]), abs(abs(x[0] - a[0]) - abs(x[1] - a[1]))) < 1e-3 and seg_ok(a, x[:2], .2, net, ly): seg(a, x[:2], .2, net, ly); k = 1; break
            if k: done += 1; continue
        for s, u, v in sorted(c):
            # the stub leaves the pad perpendicular to the side facing the via
            a = (min(max(u, q[2] - q[4] / 2 + ww / 2), q[2] + q[4] / 2 - ww / 2), min(max(v, q[3] - q[5] / 2 + ww / 2), q[3] + q[5] / 2 - ww / 2))
            if min(abs(u - a[0]), abs(v - a[1]), abs(abs(u - a[0]) - abs(v - a[1]))) < 1e-3 and via_ok(u, v, net) and seg_ok(a, (u, v), ww, net, ly):
                via(u, v, net); seg(a, (u, v), ww, net, ly); k += 1
                if k == count: break
        have = [x for x in VIAS if x[2] == net and rect_dist(x[0], x[1], q) < 2.2]
        while 0 < k < count:                                  # the rest beside the vias already there
            c = [(rect_dist(x[0] + i * .05, x[1] + j * .05, q) + .2 * math.hypot(i, j) * .05, x[0] + i * .05, x[1] + j * .05, x) for x in have for i in range(-24, 25) for j in range(-24, 25) if (i == 0 or j == 0 or abs(i) == abs(j)) and math.hypot(i, j) * .05 >= .6]
            for s, u, v, x in sorted(c):
                if via_ok(u, v, net) and seg_ok(x[:2], (u, v), .3, net, ly): seg(x[:2], (u, v), .3, net, ly); via(u, v, net); have.append((u, v, net)); k += 1; break
            else: break
        done += k
        if k == 0 and reach < 3: return drop(ref, num, count, min(ww, .3), prefer, 3.2)
        if k < count: print('drop', ref, num, net, k, 'of', count)
    return done



# ---------------------------------------------------------------- tested blocks: copper of the 55 mm board moved with its anchor part
OLDP = {'U1': (-17, 12), 'U2': (13.3, 13.4)}
def moved(anchor, pts):
    """Old top-side points of a block to its new place on the bottom (mirrored, turned with the part)."""
    a, b = OLDP[anchor]; u, v, rot, side = pos[anchor]; k = round((rot - {'U1': 0, 'U2': 90}[anchor]) / 90) % 4; out_ = []
    for x, y in pts:
        x, y = -(x - a), y - b
        for _ in range(k): x, y = -y, x
        out_.append((round(u + x, 3), round(v + y, 3)))
    return out_


# ---------------------------------------------------------------- pours: (net, layer, priority, polygon)
box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
ALL = box(.3 - E, .3 - E, E - .3, E - .3)
ZONES = [('GND', l, 0, ALL) for l in ('F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu')] + [
    ('BUCK_LX', 'B.Cu', 6, moved('U1', [(-23.2, 10.6), (-22.5, 10.6), (-22.5, 8.1), (-21.3, 8.1), (-21.3, 5.9), (-18.6, 5.9), (-18.6, 8.0), (-20.8, 8.6), (-20.8, 10.8), (-19.2, 10.8), (-19.2, 11.95), (-20.8, 12.0), (-20.8, 13.4), (-23.2, 13.4)])),
    ('5V_BUCK', 'B.Cu', 5, moved('U1', [(-26.9, 14.2), (-24.4, 14.2), (-24.4, 9.6), (-23.6, 7.2), (-21.6, 7.2), (-21.6, 5.3), (-23.4, 5.3), (-23.4, 7.0), (-26.9, 7.0)])),
    ('VBAT', 'B.Cu', 5, moved('U1', [(-8.9, 16.5), (-8.9, 9.9), (-10.5, 9.9), (-12.7, 9.7), (-12.9, 8.1), (-14.2, 8.1), (-14.2, 9.0), (-13.2, 9.9), (-15.0, 10.0), (-15.0, 11.4), (-10.4, 11.5), (-10.4, 16.5)])),
    ('B33_SW', 'B.Cu', 6, moved('U2', [(9.2, 13.0), (10.3, 13.0), (10.3, 13.6), (11.6, 13.6), (11.6, 14.9), (12.7, 14.9), (12.7, 15.6), (10.3, 15.6), (10.3, 16.3), (9.2, 16.3)])),
] + [(n_, 'In2.Cu', p_, [tuple(q) for q in poly_]) for n_, p_, poly_ in ISL]
# Slot in every plane beside the magnetometer; the mounting hole closes the next side: supply return current does not flow under U8
MOAT = [box(-16.3 - X, -E, -15.9 - X, -17.1)]
SOLID = {'BUCK_LX', '5V_BUCK', 'VBAT', 'B33_SW'}


def zone(net, layer, prio, poly):
    pts = ' '.join('(xy %s)' % XY(*p) for p in poly); solid = net in SOLID; hv = net in HVN
    return ('\t(zone (net "%s") (layer "%s") (uuid "%s") (name "%s %s") (hatch edge 0.5) (priority %d) (connect_pads%s (clearance %g)) (min_thickness 0.2) '
            '(fill yes (thermal_gap 0.18) (thermal_bridge_width 0.3) (island_removal_mode 0)) (polygon (pts %s)))' % (net, layer, uid(), net, layer, prio, ' yes' if solid else '', 0.2 if hv else 0.15, pts))


def spines():
    """Wide tracks inside the converter pours, so that no later signal can cut them."""
    p = lambda r, k: PAD[r, k][0][2:4]; B = 'B.Cu'; m = lambda *q: moved('U1', q)
    path([p('C2', '1')] + m((-9.1, 10.67)) + [p('C1', '1')] + m((-13.0, 10.67)), .8, 'VBAT', B); path([p('R2', '1')] + m((-11.36, 10.9)), .3, 'VBAT', B); path(m((-13.0, 10.7), (-14.12, 10.7)), .6, 'VBAT', B); path([p('C3', '1')] + m((-12.9, 9.3), (-12.9, 10.67)), .4, 'VBAT', B)
    path(m((-19.88, 11.35), (-21.95, 11.35)), .6, 'BUCK_LX', B); path(m((-21.95, 11.4)) + [p('C7', '2')], .4, 'BUCK_LX', B); path([(p('L1', '1')[0] - 2, 6.2), (p('C7', '2')[0] + .1, 6.2), (p('C7', '2')[0] + .1, 7.35), p('D2', '1')], .5, 'BUCK_LX', B)
    path([p('L1', '2'), p('C8', '1'), p('C9', '1')], 1.0, '5V_BUCK', B)
    a, b = p('C9', '1'), p('Q1', '3'); path([a, (a[0] - .35, a[1] + .25), (a[0] - 1.42, a[1] + 1.32), (b[0] + 1.03, a[1] + 1.32), b], .5, '5V_BUCK', B)            # to the source switch
    path([(PAD['Q3', '2'][1][2] - 1.5, p('FB1', '1')[1]), p('FB1', '1')], .8, 'VBAT_SW', B)
    path([p('U2', '6'), p('L2', '1')], .5, 'B33_SW', B); path([p('C16', '2')] + moved('U2', [(10.95, 14.5)]), .4, 'B33_SW', B); 
    for c in ('C17', 'C18'):
        if pos[c][3] == 'B' and math.dist(p('L2', '2'), p(c, '1')) < 5: path([p('L2', '2'), p(c, '1')], .8, '3V3_D', B)


def keepout(name, layers, poly, pour):
    pts = ' '.join('(xy %s)' % XY(*p) for p in poly)
    return ('\t(zone (net "") (layers %s) (uuid "%s") (name "%s") (hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.2) (keepout (tracks not_allowed) (vias not_allowed) (pads allowed) '
            '(copperpour %s) (footprints allowed)) (fill (thermal_gap 0.2) (thermal_bridge_width 0.3)) (polygon (pts %s)))' % (' '.join('"%s"' % l for l in layers), uid(), name, pour, pts))


def main():
    json.dump(ZONES, open(HERE + '/zones.json', 'w'))
    spines()
    u, v = PAD['U1', '17'][0][2:4]
    for i, j in ((0, 0), (0.55, 0), (-0.55, 0), (0, 0.55), (0, -0.55), (1.15, 0), (-1.15, 0), (0, 1.15), (0, -1.15)): VIAS.append((u + i, v + j, 'GND'))   # between the paste openings
    big = {('D1', '2'): 3, ('D2', '2'): 3, ('C1', '2'): 2, ('C2', '2'): 2, ('C8', '2'): 2, ('C9', '2'): 2, ('C17', '2'): 2, ('C18', '2'): 2, ('C15', '2'): 2, ('C15', '1'): 2, ('Q1', '2'): 3, ('D3', '1'): 2,
           ('L2', '2'): 3, ('C17', '1'): 1, ('C18', '1'): 2, ('J1', '2'): 3, ('J2', '2'): 1, ('C3', '2'): 1}
    for r, k in (('J1', '1'), ('F1', '1'), ('F1', '2'), ('D1', '1'), ('Q3', '3'), ('Q3', '2'), ('FB1', '1'), ('FB1', '2'), ('J7', 'A9'), ('D3', '2')):      # battery and USB current changes layer through three vias
        q = PAD[r, k][0]
        if q[7] == 'F' and any(x[6] == q[6] and x[7] == 'B' and x[0][0] not in 'CR' for x in PADS): big[r, k] = 3
    seg(PAD['U13', '84'][0][2:4], PAD['U13', '75'][0][2:4], 0.25, 'GND')
    # ---- converter: short links drawn by hand
    p = lambda r, k: PAD[r, k][0][2:4]; T_, B = 'F.Cu', 'B.Cu'; V = lambda q, n_: (via(*q, n_), q)[1]
    a, b = p('U1', '15'), p('C7', '1'); v1, v2 = V((-6.7, 7.07), 'BUCK_BOOT'), V((-9.1, 5.65), 'BUCK_BOOT')
    path([a, (a[0], v1[1] + .32), v1], .2, 'BUCK_BOOT', B); path([v1, (-8.0, v1[1]), (v2[0], v1[1] - 1.1), v2], .2, 'BUCK_BOOT', T_); path([v2, (v2[0], b[1])], .2, 'BUCK_BOOT', B)
    a = p('U1', '9'); path([a, p('R6', '1')], .15, 'BUCK_FB', B); u0 = p('R6', '1')[0]                                                       # feedback star at pin 9
    path([p('C13', '2'), (u0, p('C13', '2')[1]), (u0, 7.4 + p('R5', '2')[0] - u0), p('R5', '2')], .15, 'BUCK_FB', B)
    c, e = p('C11', '2'), p('C12', '2'); path([(u0, p('C13', '2')[1]), (u0, c[1] - .2), c], .15, 'BUCK_FB', B); path([c, (-1.76, c[1] + .51 - .0), (-1.76, e[1] - .51), e], .12, 'BUCK_FB', B)
    a = p('U1', '11'); w = V((-2.75, 10.12), 'BUCK_ILIM'); path([a, (a[0], 9.557 - .15), (a[0] + .15, 9.557), (w[0] - .15, 9.557), (w[0], 9.707), w], .12, 'BUCK_ILIM', B); path([w, p('R4', '1')], .15, 'BUCK_ILIM', T_)
    a = p('U1', '10'); w = V((-2.1, 9.45), 'BUCK_FSW'); path([a, (a[0], 9.326 - .15), (a[0] + .15, 9.326), (w[0] - .124, 9.326), w], .12, 'BUCK_FSW', B); path([w, (w[0], p('R3', '1')[1] - .35), p('R3', '1')], .15, 'BUCK_FSW', T_)
    a = p('U1', '6'); w = V((-2.9, 12.95), 'BUCK_SS'); path([a, (a[0], w[1] + .15), (a[0] + .15, w[1]), w], .12, 'BUCK_SS', B); path([w, p('C6', '1')], .15, 'BUCK_SS', T_)
    # ---- motor lines 1-4 from the MCU side to the ESC connector, top layer over solid ground
    for i in range(4):
        n_ = 'M%d' % (i + 1); r = p('R%d' % (62 + i), '1'); u_, v_, f_ = -.53 - .24 * i, 14.3 - .24 * i, r[0] + .5
        g = p('R%d' % (62 + i), '2')
        o = p('R%d' % (26 + i), '2'); w = V((1.2 + .6 * (3 - i), 8.85), n_); k_ = min(o[0] - w[0], w[1] - o[1]); path([o, (o[0], w[1] - k_), (o[0] - k_, w[1]), w], .12, n_, B)     # series resistor, via, lanes one above the other
        y_ = (9.73, 9.49, 9.25, 8.85)[i]; path([w, (w[0] - y_ + w[1], y_), (u_ + .2, y_), (u_, y_ + .2), (u_, v_ - .3), (u_ - .3, v_), (f_ + .3, v_), (f_, v_ + .3), (f_, 16.5), (r[0], 17.0), (r[0], p('J1', str(5 + i))[1])], .12, n_, T_); path([(f_, r[1]), r], .12, n_, T_)
        h = next(((x, y) for y in [18.95 + .05 * j for j in range(40)] for x in (r[0] - .5,) if via_ok(x, y, 'GND')), None)                      # its ground: between the connector pins to the pour behind them
        path([g, (g[0], 16.42), (g[0] - .5, 16.92), (g[0] - .5, h[1] if h else 19.2)], .12, 'GND', T_); print('pull-down', i + 1, h)
        if h: via(*h, 'GND')
    # ---- motor lines 5-8: series resistors below the MCU corner, one via each, then top layer beside D1 and below the pins of J2
    MV = []
    for i, (vx, vy) in enumerate(((8.6, 7.8), (7.96, 7.75), (7.25, 7.75), (6.65, 8.3))):
        n_ = 'M%d' % (5 + i); o = p('R%d' % (32 + i), '2'); w = V((vx, vy), n_); g = p('J2', str(5 + i)); u_, y_ = 8.035 - .235 * i, 16.94 - .235 * i; k_ = abs(vx - o[0]); MV.append(w)
        path([o, (o[0], vy - k_), w], .12, n_, B); path([w, (u_, vy + abs(u_ - vx)), (u_, y_ - .3), (u_ - .3, y_), (g[0] + .2, y_), (g[0], y_ + .2), g], .12, n_, T_)
    path([MV[0], (p('R66', '1')[0], 8.0), p('R66', '1')], .12, 'M5', T_); a = p('R67', '1'); path([MV[1], (8.45, 8.24), (a[0] - .31, 8.24), (a[0], 7.93)], .12, 'M6', B)
    a = p('R68', '1'); path([MV[2], (7.25, a[1] - .21 - (a[0] - 7.25)), (a[0], a[1] - .21), a], .12, 'M7', B); a = p('R69', '1'); path([MV[3], (a[0], 8.3 + a[0] - 6.65), a], .12, 'M8', B)
    for x_, y_ in MV + [(1.2 + .6 * j, 8.85) for j in range(4)]:                                                              # ground via beside each layer change of a motor line
        c = sorted((math.hypot(i, j) * .05, x_ + i * .05, y_ + j * .05) for i in range(-24, 25) for j in range(-24, 25) if .5 < math.hypot(i, j) * .05 <= 1.2)
        if any(x[2] == 'GND' and math.dist(x[:2], (x_, y_)) < 1.0 for x in VIAS): continue
        q = next(((x, y) for _, x, y in c if via_ok(x, y, 'GND')), None); print('ground via at', (round(x_, 2), round(y_, 2)), q and tuple(round(z, 2) for z in q))
        if q: via(*q, 'GND')
    a, b, m, q = PAD['U14', '4'][0], PAD['U14', '6'][0], PAD['U4', '71'][0], PAD['U4', '70'][0]            # USB pair round the MCU corner, top only: D+ inside
    path([a[2:4], (a[2], -10.25), (a[2] - .35, -9.9), (-9.5, -9.9), (-9.9, -9.5), (-9.9, m[3] - .4), (-9.5, m[3]), m[2:4]], .2, 'USB_DP')
    path([b[2:4], (b[2], -10.65), (b[2] - .4, -10.25), (-9.65, -10.25), (-10.25, -9.65), (-10.25, q[3] - .4), (-9.85, q[3]), q[2:4]], .2, 'USB_DM')
    a = PAD['U13', '86'][0][2:4]; b = (-22.35 - X, 8.95); seg(a, (b[0], a[1] + b[0] - a[0]), .2, 'GND'); seg((b[0], a[1] + b[0] - a[0]), b, .2, 'GND'); via(*b, 'GND')      # corner pad of the module at the antenna strip
    skip = {('U13', '84'), ('U1', '17'), ('J7', 'S1'), ('C19', '9')}
    for c, k in (('C29', '48'), ('C30', '73'), ('C22', '11'), ('C23', '27'), ('C24', '50'), ('C25', '75'), ('C26', '100'), ('C27', '6')): link(c, k)
    order = sorted(big, key=lambda k: -big[k])      # all other supply and ground pads: negotiate.py finds the places of their vias
    seen = set()
    for k in order:
        if k in seen or k in skip or PAD[k][0][7] == 'FB': continue
        seen.add(k); drop(*k, count=big.get(k, 1), prefer=(0, 0) if k[0] == 'U4' else None, w=0.2 if k[0] in ('U4', 'U13', 'U5', 'U6', 'U7', 'U8') else None)
    txt = [zone(*z) for z in ZONES]
    for r, hu, hv in SENS:                         # MEMS body: no via; no signal below it; no copper inside the pad ring on its own side
        a, b = (0.85, 0.6) if r in ('U5', 'U6') else (0.55, 0.55); hu, hv = (1.5, 1.25) if r in ('U5', 'U6') else (1.0, 1.0); u, v = pos[r][:2]
        if round(pos[r][2]) % 180 == 90: a, b, hu, hv = b, a, hv, hu
        ly = 'F.Cu' if pos[r][3] == 'T' else 'B.Cu'; body = box(u - hu, v - hv, u + hu, v + hv)
        txt.append(keepout('MEMS %s ring' % r, [ly], box(u - a, v - b, u + a, v + b), 'not_allowed'))
        txt.append(keepout('MEMS %s vias' % r, [ly], body, 'allowed').replace('(tracks not_allowed)', '(tracks allowed)'))
        if r in ('U7', 'U8'): txt.append(keepout('MEMS %s bottom' % r, ['B.Cu'], body, 'allowed'))   # IMUs: the other side lies behind two planes
    txt.append(keepout('ANTENNA', ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu'], box(-E, pos['U13'][1] - 5.2, -E + 2.6, pos['U13'][1] + 5.2), 'not_allowed').replace('(tracks not_allowed)', '(tracks allowed)'))      # tracks: only the ground stub of pad 86
    for i, poly in enumerate(MOAT): txt.append(keepout('MOAT %d' % i, ['F.Cu', 'In1.Cu', 'In2.Cu', 'B.Cu'], poly, 'not_allowed'))
    for a, b, w, net, ly in SEGS: txt.append('\t(segment (start %s) (end %s) (width %g) (layer "%s") (net "%s") (uuid "%s"))' % (XY(*a), XY(*b), w, ly, net, uid()))
    for a, b, net in VIAS: txt.append('\t(via (at %s) (size 0.45) (drill 0.2) (layers "F.Cu" "B.Cu") (net "%s") (uuid "%s"))' % (XY(a, b), net, uid()))
    t = open(BOARD).read(); i = t.rindex('\n)'); m = t.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
    open(BOARD, 'w').write(t[:i] + '\n' + '\n'.join(txt) + t[i:]); print('segments', len(SEGS), 'vias', len(VIAS), 'zones', len(ZONES))


main()
