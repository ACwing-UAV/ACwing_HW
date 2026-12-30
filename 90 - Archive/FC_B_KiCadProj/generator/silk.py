"""Silkscreen and gold: connector pin names, brand, orientation marks and artwork. No component names. usage: silk.py <board>
Language: white frame that turns into a gold crescent around each mounting hole (the rotors of the logo), 45 degree cuts everywhere,
connector names as reversed tags, pin names in the plain stroke font, the rotors and arms of the logo at board scale around the holes on the bottom."""
import math, re, sys, uuid
from geom import court, pads
from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); BOARD = sys.argv[1]; NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0a003')
pos = json.load(open(HERE + '/placement.json')); T = open(BOARD).read(); out = []
def uid(): return str(uuid.uuid5(NS, str(len(out))))
XY = lambda u, v: '%.4f %.4f' % (150 + u, 100 - v)
F, B, GF, GB = 'F.SilkS', 'B.SilkS', 'F.Mask', 'B.Mask'
HOLES = [(sx * 22.5, sy * 22.5) for sx in (-1, 1) for sy in (-1, 1)]
ANTENNA = box(-27.5, -8.6, -24.5, .6)
FINE, EDGE = .15, .3                                                              # line weights
PEN = .15                                                                         # thinnest stroke that PCBWay prints; letters 0.8 mm high or more
TAGS = {F: [], B: []}
INK = {F: [], B: [], GF: [], GB: []}                                              # outlines of all artwork in mm, saved for the via placement


# primitives
def text(s, u, v, rot=0, h=0.8, w=0.65, t=PEN, ly=F, just=''):
    n = len(s) * w; a = {'left': 0, 'right': -n}.get(just, -n / 2) * (-1 if ly == B else 1); b = a + n * (-1 if ly == B and just else 1); b = -a if not just else b
    INK[ly].append(list(translate(rotate(box(min(a, b), -h / 2, max(a, b), h / 2), rot, origin=(0, 0)), u, v).exterior.coords))
    j = [x for x in (just, 'mirror' if ly == B else '') if x]
    out.append('\t(gr_text "%s" (at %s %g) (layer "%s") (uuid "%s") (effects (font (size %g %g) (thickness %g))%s))' % (s, XY(u, v), rot, ly, uid(), h, w, t, ' (justify %s)' % ' '.join(j) if j else ''))
def line(a, b, w=FINE, ly=F):
    INK[ly].append(list(LineString([a, b]).buffer(w / 2).exterior.coords)); out.append('\t(gr_line (start %s) (end %s) (stroke (width %g) (type solid)) (layer "%s") (uuid "%s"))' % (XY(*a), XY(*b), w, ly, uid()))
def path(p, w=FINE, ly=F): [line(a, b, w, ly) for a, b in zip(p, p[1:])]
def poly(p, ly=F):
    INK[ly].append([tuple(q) for q in p]); out.append('\t(gr_poly (pts %s) (stroke (width 0) (type solid)) (fill yes) (layer "%s") (uuid "%s"))' % (' '.join('(xy %s)' % XY(*q) for q in p), ly, uid()))
def parts(g): return [p for p in getattr(g, 'geoms', [g]) if not p.is_empty]
def emit(g, ly):
    """Any shapely area as hole-free polygons: cut through every hole, a 0.01 mm overlap hides the cut."""
    for p in parts(g):
        if p.interiors:
            x = Polygon(p.interiors[0]).centroid.x; y0, y1 = p.bounds[1] - 1, p.bounds[3] + 1
            emit(p.intersection(box(-99, y0, x + .005, y1)), ly); emit(p.intersection(box(x - .005, y0, 99, y1)), ly)
        elif p.area > .004: poly(list(p.exterior.coords)[:-1], ly)
def place(g, u, v, rot=0, ly=F):
    """Shape drawn as seen by the reader, put on its side of the board (the bottom is mirrored)."""
    g = rotate(g, rot, origin=(0, 0)); return translate(scale(g, -1, 1, origin=(0, 0)) if ly in (B, GB) else g, u, v)
def logo(u, v, h, ly=F):
    k = h / 9; s = -1 if ly == B else 1; t = open(HERE + '/logo_9mm.kicad_mod').read()
    for m in re.finditer(r'\(fp_poly\s+\(pts(.*?)\)\s+\(stroke', t, re.S):
        poly([(u + s * k * float(x), v - k * float(y)) for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', m[1])], ly)


# display letters: strokes on a 4 x 6 grid, corners cut at 45 degrees like the wordmark, '/' lifts the pen
GLYPH = {' ': '', '+': '03 43/25 21', '-': '03 33', '1': '15 26 20', '2': '05 16 36 45 44 00 40', '3': '05 16 36 45 44 33 42 41 30 10 01/13 33', '4': '16 02 42/30 34', '5': '46 06 04 34 43 41 30 10 01',
         '6': '45 36 16 05 01 10 30 41 42 33 03', '7': '06 46 10', '8': '10 01 02 13 04 05 16 36 45 44 33 42 41 30 10/13 33', 'A': '00 05 16 36 45 40/02 42', 'B': '00 06 36 45 44 33 42 41 30 00/03 33',
         'C': '45 36 16 05 01 10 30 41', 'D': '00 06 36 45 41 30 00', 'E': '40 00 06 46/03 33', 'F': '00 06 46/03 33', 'G': '45 36 16 05 01 10 30 41 43 23', 'H': '00 06/40 46/03 43', 'I': '00 06', 'L': '06 00 40',
         'M': '00 06 23 46 40', 'N': '00 06 40 46', 'O': '20 30 41 45 36 16 05 01 10 20', 'P': '00 06 36 45 44 33 03', 'Q': '20 30 41 45 36 16 05 01 10 20/22 40', 'R': '00 06 36 45 44 33 03/23 40',
         'S': '45 36 16 05 04 13 33 42 41 30 10 01', 'T': '06 46/26 20', 'U': '06 01 10 30 41 46', 'V': '06 20 46', 'W': '06 10 34 50 66', 'X': '00 46/06 40'}
def word(s, h, t, gap=.32, asp=1.0):
    """Word as an area, centred on the origin; h = height over the strokes, t = stroke, gap = clear space between letters in units of h."""
    k = (h - t) / 6; x = 0; g = []
    for c in s:
        st = [[(int(p[0]) * k * asp, int(p[1]) * k) for p in q.split()] for q in GLYPH[c].split('/')] if GLYPH[c] else []
        g += [translate(LineString(q), x).buffer(t / 2, cap_style='square', join_style='mitre', mitre_limit=1.6) for q in st]
        x += (max(p[0] for q in st for p in q) + t if st else h * .22) + gap * h
    g = unary_union(g); a, b, c, d = g.bounds; return translate(g, -(a + c) / 2, -(b + d) / 2)
def plate(w, h, c):
    """Tag body, cut at 45 degrees on two opposite corners."""
    return Polygon([(-w / 2, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c)])
def fit(s, h, t, w):
    """Word that fills at most the width w: closer letters first, then narrower ones."""
    for gap, asp in [(.32, 1.0), (.26, 1.0), (.2, 1.0)] + [(.2, 1 - i * .03) for i in range(1, 18)]:
        g = word(s, h, t, gap, asp)
        if g.bounds[2] * 2 <= w: return g
    raise ValueError((s, h, w))
def tag(s, u, v, rot=0, h=1.25, ly=F, w=5.0):
    """Connector name. From 1.5 mm on: white plate with open letters, 1.25 mm high and 0.25 mm wide, the PCBWay minimum for negative text.
    Smaller: white letters between the two ends of the plate."""
    solid = h >= 1.5; h = max(h, 1.6) if solid else h; full = plate(w, h, h * .28); p = place(full, u, v, rot, ly); TAGS[ly].append(p)
    if solid: emit(p.difference(place(fit(s, 1.25, .25, w - .7), u, v, rot, ly)), ly)
    else:
        emit(place(full.difference(box(.42 - w / 2, -h, w / 2 - .42, h)), u, v, rot, ly), ly); emit(place(fit(s, .95, .18, w - 1.3), u, v, rot, ly), ly)
def chevron(u, v, w, h, t, ly=F): poly([(u - w, v), (u, v + h), (u + w, v), (u + w, v - t), (u, v + h - t), (u - w, v - t)], ly)


def narrow(s, u, v, rot, length=1.62):
    """Pin name in the display letters, 0.8 mm high with the full 0.15 mm stroke, no longer than the room between two parts. Starts at (u, v) and runs away from the pin."""
    a = 1.0
    while word(s, .8, PEN, .16, a).bounds[2] * 2 > length and a > .5: a -= .02
    g = translate(word(s, .8, PEN, .16, a), 0, 0); n = g.bounds[2]; emit(translate(rotate(translate(g, -n, 0), rot, origin=(0, 0)), u, v), F)


# connectors
PINS = {'J1': ('BAT', 'GND', 'CUR', 'TLM', 'M1', 'M2', 'M3', 'M4'), 'J2': ('NC', 'GND', 'CUR', 'TLM', 'M5', 'M6', 'M7', 'M8'),
        'J3': ('GND', '3V3', 'SDA', 'SCL'), 'J4': ('GND', '3V3', 'SDA', 'SCL'), 'J5': ('GND', '5V', 'RX', 'TX'), 'J6': ('GND', '5V', 'RX', 'TX')}
NAME = {'J1': 'ESC A', 'J2': 'ESC B', 'J3': 'QWIIC A', 'J4': 'QWIIC B', 'J5': 'ELRS', 'J6': 'AUX'}
def pin_names():
    for j, names in PINS.items():
        for k, u, v, w, h, _ in pads(j, pos[j]):
            if k == 'MP': continue
            s = names[int(k) - 1]
            if j in ('J1', 'J2'): narrow(s, u, v - h / 2 - .14, 90, 1.62 if len(s) > 2 else 1.05); text(s, u, 22.95, 270, ly=B, just='right', w=.6)
            elif j in ('J3', 'J4'): narrow(s, u - w / 2 - .14, v, 0); text(s, 21.75, v, 0, ly=B, just='left', w=.6)
            else: text(s, u, v + h / 2 + .1, 90, just='left', w=.6, t=PEN)
def tags_top():
    tag('ESC A', -13.085, 24.5, 90, 1.25, w=4.1); tag('ESC B', 13.085, 24.5, 90, 1.25, w=4.1)
    for j, dv in (('J3', 14.5), ('J4', -3.5)): tag(NAME[j], 23.6, dv, 0, w=5.5)
    for j in ('J5', 'J6'): tag(NAME[j], pos[j][0], -19.09, 0, 1.25, w=4.2)
def tags_bottom():
    """Connector name, bracket over the pins, pin names: the same block for the four connectors seen through the board."""
    for j in ('J1', 'J2'):
        u = pos[j][0]; tag(NAME[j], u, 24.9, 0, 1.7, B, 7.8); path([(u - 4.05, 22.9), (u - 4.05, 23.3), (u + 4.05, 23.3), (u + 4.05, 22.9)], FINE, B)
    for j in ('J3', 'J4'):
        v = pos[j][1]; tag(NAME[j], 24.0, v, 90, 1.7, B, 7.0); path([(21.9, v - 1.9), (22.3, v - 1.9), (22.3, v + 1.9), (21.9, v + 1.9)], FINE, B)


def pads_text():
    """Buzzer pads on the top edge; fixture pads on the bottom."""
    text('+', 25.15, -4.75, 0, .9, .8, .16); text('BUZZ', 25.15, -8.4, 0, .8, .6, PEN); text('-', 25.15, -11.95, 0, .9, .8, .16)
    for r, s, dv in (('TP1', 'DIO', 1), ('TP2', 'CLK', 1), ('TP3', 'RST', 1), ('TP4', '3V3', 1), ('TP6', 'DIO', -1), ('TP7', 'CLK', -1), ('TP8', 'RST', -1), ('TP5', 'GND', -1), ('TP9', '5V', -1), ('TP10', 'GND', -1), ('TP13', 'TX', 1), ('TP14', 'RX', 1)):
        text(s, pos[r][0], pos[r][1] + dv * 1.4, 0, .85, .65, PEN, B)
    for s, r in (('H7', 'TP1'), ('BLE', 'TP6')): tag(s, -12.35, pos[r][1], 0, 1.5, B, 3.4)
    tag('UART', (pos['TP13'][0] + pos['TP14'][0]) / 2, -4.7, 0, 1.5, B, 4.6)


def polarity():
    for r in [x for x in pos if re.match(r'D\d+$', x)]:                          # bar beside the cathode (pad 1), two-pin diodes only
        q = pads(r, pos[r])
        if len(q) != 2: continue
        (_, u, v, w, h, _), (_, a, b, *_) = sorted(q)
        if abs(a - u) > abs(b - v): x = u + math.copysign(w / 2 + .2, u - a); line((x, v - h * .32), (x, v + h * .32), .2, B if pos[r][3] == 'B' else F)
        else: y = v + math.copysign(h / 2 + .2, v - b); line((u - w / 2, y), (u + w / 2, y), .2, B if pos[r][3] == 'B' else F)


# frame
E0, R0, TURN = 26.85, 2.85, 18.6                                                  # outer edge and radius of the frame; where white hands over to gold
def rounded(e, r): return box(r - e, r - e, e - r, e - r).buffer(r, quad_segs=24)
def corner(sx, sy, c):
    """Quadrant of one corner, cut at 45 degrees at both ends."""
    return Polygon([(sx * x, sy * y) for x, y in ((c, 28), (c + 3, 25), (25, 25), (25, c + 3), (28, c), (28, 28))])
def busy(ly, d=.12):
    """Courtyards on a side grown by d, with the USB shell on both and the antenna."""
    s = 'B' if ly == B else 'T'; return unary_union([box(*court(r, p)).buffer(d) for r, p in pos.items() if r[0] != 'H' and (p[3] == s or r == 'J7')] + [ANTENNA])
def frame():
    """Gold around the holes, white in between; the white opens for parts and tags, always with 45 degree ends."""
    band = rounded(E0, R0).difference(rounded(E0 - EDGE, R0 - EDGE))
    for ly, gold in ((F, GF), (B, GB)):
        stop = unary_union([busy(ly)] + [t.buffer(.3, join_style='mitre') for t in TAGS[ly]] + ([box(-2.6, 25, 2.6, 28)]))
        for a in range(4):                                                        # one side after the other, turned to the front
            m = TURN + 28 - E0 - .6; free = LineString([(-m, E0 - EDGE / 2), (m, E0 - EDGE / 2)]).difference(rotate(stop, -90 * a, origin=(0, 0)).buffer(EDGE / 2))
            for x0, x1 in (g.bounds[::2] for g in parts(free) if g.length > 3):
                i0, i1 = (-EDGE if abs(x) > m - .01 else EDGE for x in (x0, x1))   # parallel to the gold end, else closed like a bracket
                emit(rotate(Polygon([(x0, E0), (x1, E0), (x1 - i1, E0 - EDGE), (x0 + i0, E0 - EDGE)]), 90 * a, origin=(0, 0)), ly)
        for hu, hv in HOLES:
            sx, sy = math.copysign(1, hu), math.copysign(1, hv); outer = Polygon([(hu, hv), (sx * 28, hv), (sx * 28, sy * 28), (hu, sy * 28)])
            c = unary_union([band, rounded(E0, R0).intersection(outer).difference(Point(hu, hv).buffer(4.2, quad_segs=32))]).intersection(corner(sx, sy, TURN))
            emit(max(parts(c), key=lambda p: p.area), gold)


# artwork
def swoosh(hu, hv, r, t, a0, a1, n=40):
    """Arc of a rotor, pointed at both ends and t wide in the middle, angles in degrees."""
    p = [(math.radians(a0 + (a1 - a0) * i / n), t / 2 * math.sin(math.pi * i / n) ** .7 * .8 + PEN / 2) for i in range(n + 1)]
    return Polygon([(hu + (r + w) * math.cos(a), hv + (r + w) * math.sin(a)) for a, w in p] + [(hu + (r - w) * math.cos(a), hv + (r - w) * math.sin(a)) for a, w in reversed(p)])
def rotors(ly):
    """The board as the airframe of the logo: a broken rotor disc around every hole and the arm that leaves through the gap.
    On the crowded top a piece is drawn only where most of it stays free."""
    near = TAGS[ly] + ([box(*court(x, pos[x])).buffer(1) for x in ('U7', 'U8')] if ly == F else [])
    stop = unary_union([busy(ly, 0 if ly == B else .15), *near, box(-27.5, -27.5, 27.5, 27.5).difference(box(-26.1, -26.1, 26.1, 26.1))])
    for hu, hv in HOLES:
        d = math.degrees(math.atan2(-hv, -hu)); r = 4.8 if ly == F else 6.45 if (hu, hv) == (22.5, -22.5) else 6.85   # top: tight round the grommet; bottom: clear of resistors and fiducials
        sx, sy = math.copysign(1, hu), math.copysign(1, hv)
        for s in (-1, 1):
            full = swoosh(hu, hv, r, .5 if ly == F else .6, d + s * 10, d + s * 77); free = full.difference(stop).buffer(-.07).buffer(.07); g = max(parts(free), key=lambda p: p.area, default=None)
            if g is not None and g.area > (.05 if ly == B else .55) * full.area: emit(unary_union([p for p in parts(free) if p.area > .3]) if ly == B else g, ly)
        x0, x1, w = (19.5, 17.9, .5) if ly == F else (19.0, 16.7, .55)                                              # arm: a 45 degree bar with square-to-the-board ends
        arm = Polygon([(sx * x0, sy * (x0 + w)), (sx * x0, sy * (x0 - w)), (sx * x1, sy * (x1 - w)), (sx * x1, sy * (x1 + w))])
        if ly == B or not arm.intersects(stop): emit(arm, ly)


def brand():
    for v in (24.0, 25.0): chevron(0, v, 1.5, 1.1, .45)                            # flight direction
    chevron(0, 25.0, 1.5, 1.1, .45, B); chevron(0, 24.0, 1.5, 1.1, .45, GB)     # gold where no via stands in the opening
    logo(*LOGO_TOP); logo(0, 2.0, 10.5, B)
    title(0, -5.45, 15.8)


def fitted(s, h, t, w):
    """Word with its letter spacing opened to reach the width w."""
    a, b = (word(s, h, t, g).bounds[2] * 2 for g in (.2, .4)); return word(s, h, t, .2 + .2 * (w - a) / (b - a))
def title(u, v, w):
    """Product name and data line, both set to the same width."""
    emit(place(fitted('FLIGHT CONTROLLER', 1.15, .19, w), u, v, 0, B), B); g = [word(x, .85, PEN, .24) for x in ('STM32H7', '2S-6S', 'REV A')]; n = [x.bounds[2] * 2 for x in g]; gap = (w - sum(n)) / 2; x = -w / 2
    for i, q in enumerate(g):
        emit(place(q, u - x - n[i] / 2, v - 1.95, 0, B), B); x += n[i]
        if i < 2: emit(place(LineString([(-.3, -.35), (.3, .35)]).buffer(PEN / 2, cap_style='flat'), u - x - gap / 2, v - 1.95, 0, B), B)
        x += gap


LOGO_TOP = (-10.95, -11.65, 4.9)
pin_names(); tags_top(); tags_bottom(); polarity(); pads_text(); frame(); rotors(F); rotors(B); brand()
i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
open(BOARD, 'w').write(T[:i] + '\n' + '\n'.join(out) + T[i:]); print('silkscreen items', len(out))
json.dump(INK, open(HERE + '/ink.json', 'w'))
