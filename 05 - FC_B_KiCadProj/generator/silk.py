"""Silkscreen: connector pin names, brand, orientation marks and artwork. No component names. usage: silk.py <board>"""
import math, re, sys, uuid
from geom import court, pads
from shapely.geometry import LineString, box
from shapely.ops import unary_union
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); BOARD = sys.argv[1]; NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0a003')
pos = json.load(open(HERE + '/placement.json')); T = open(BOARD).read(); out = []
def uid(): return str(uuid.uuid5(NS, str(len(out))))
XY = lambda u, v: '%.4f %.4f' % (150 + u, 100 - v)
F, B = 'F.SilkS', 'B.SilkS'


def text(s, u, v, rot=0, h=0.8, w=0.65, t=0.13, ly=F, just=''):
    j = [x for x in (just, 'mirror' if ly == B else '') if x]
    out.append('\t(gr_text "%s" (at %s %g) (layer "%s") (uuid "%s") (effects (font (size %g %g) (thickness %g))%s))' % (s, XY(u, v), rot, ly, uid(), h, w, t, ' (justify %s)' % ' '.join(j) if j else ''))
def line(a, b, w=0.15, ly=F): out.append('\t(gr_line (start %s) (end %s) (stroke (width %g) (type solid)) (layer "%s") (uuid "%s"))' % (XY(*a), XY(*b), w, ly, uid()))
def poly(p, ly=F): out.append('\t(gr_poly (pts %s) (stroke (width 0) (type solid)) (fill yes) (layer "%s") (uuid "%s"))' % (' '.join('(xy %s)' % XY(*q) for q in p), ly, uid()))
def logo(u, v, h, ly=F):
    k = h / 9; s = -1 if ly == B else 1; t = open(HERE + '/logo_9mm.kicad_mod').read()
    for m in re.finditer(r'\(fp_poly\s+\(pts(.*?)\)\s+\(stroke', t, re.S):
        poly([(u + s * k * float(x), v - k * float(y)) for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', m[1])], ly)
def chevron(u, v, w, h, t, ly=F): poly([(u - w, v), (u, v + h), (u + w, v), (u + w, v - t), (u, v + h - t), (u - w, v - t)], ly)


PINS = {'J1': ('GND', 'BAT', 'CUR', 'TLM', 'M1', 'M2', 'M3', 'M4'), 'J2': ('GND', 'NC', 'CUR', 'TLM', 'M5', 'M6', 'M7', 'M8'),
        'J3': ('GND', '3V3', 'SDA', 'SCL'), 'J4': ('GND', '3V3', 'SDA', 'SCL'), 'J5': ('GND', '5V', 'RX', 'TX'), 'J6': ('GND', '5V', 'RX', 'TX')}
def connectors():
    for j, names in PINS.items():
        for k, u, v, w, h, _ in pads(j, pos[j]):
            if k == 'MP': continue
            s = names[int(k) - 1]
            if j in ('J1', 'J2'): text(s, u, v - h / 2 - .15, 90, ly=F, just='right', w=.5, t=.12); text(s, u, v - h / 2 - .15, 270, ly=B, just='left')
            elif j in ('J3', 'J4'): text(s, u - w / 2 - .12, v, 0, just='right', w=.52, t=.12); text(s, u - w / 2 - .15, v, 0, ly=B, just='left')
            else: text(s, u, v + h / 2 + .15, 90, just='left', w=.5 if len(s) > 2 else .6, t=.12)
    for s, u, v, r in (('ESC A', -12.95, 23.93, 90), ('ESC B', 13.0, 23.93, 90), ('ELRS', pos['J5'][0], -19.6, 0), ('AUX', pos['J6'][0], -19.6, 0)): text(s, u, v, r, .8, .55 if s[0] == 'E' and s[1] == 'S' else .75, .14)
    for s, u, v in (('QWIIC A', 23.7, 14.5), ('QWIIC B', 23.7, -3.5)): text(s, u, v, 0, .9, .65, .15)
    for s, u, v in (('ESC A', -7, 25), ('ESC B', 7, 25)): text(s, u, v, 0, 1.2, 1.1, .2, B)
    for s, u, v in (('A', 24.4, 10), ('B', 24.4, 1)): text(s, u, v, 0, 1.4, 1.3, .24, B)


def pads_text():
    """Buzzer pads on the top edge; fixture pads on the bottom."""
    text('+', 25.15, -5.0, 0, .9, .8, .16); text('BUZZ', 25.15, -8.4, 0, .8, .5, .13); text('-', 25.15, -11.75, 0, .9, .8, .16)
    for r, s, dv in (('TP1', 'DIO', 1), ('TP2', 'CLK', 1), ('TP3', 'RST', 1), ('TP4', '3V3', 1), ('TP6', 'DIO', -1), ('TP7', 'CLK', -1), ('TP8', 'RST', -1), ('TP5', 'GND', -1), ('TP9', '5V', -1), ('TP10', 'GND', -1)):
        text(s, pos[r][0], pos[r][1] + dv * 1.4, 0, .85, .65, .13, B)
    for s, v in (('H7', pos['TP1'][1]), ('BLE', pos['TP6'][1])): text(s, -13.1, v, 0, 1.0, .85, .17, B)


def polarity():
    for r in [x for x in pos if re.match(r'D\d+$', x)]:                          # bar beside the cathode (pad 1), two-pin diodes only
        q = pads(r, pos[r])
        if len(q) != 2: continue
        (_, u, v, w, h, _), (_, a, b, *_) = sorted(q)
        if abs(a - u) > abs(b - v): x = u + math.copysign(w / 2 + .2, u - a); line((x, v - h * .32), (x, v + h * .32), .2, B if pos[r][3] == 'B' else F)
        else: y = v + math.copysign(h / 2 + .2, v - b); line((u - w / 2, y), (u + w / 2, y), .2, B if pos[r][3] == 'B' else F)


def border():
    """Frame along the board edge on both sides, open where a connector or a part stands."""
    def ring(e, r):
        p = []
        for cx, cy, a in ((e - r, e - r, 0), (r - e, e - r, 90), (r - e, r - e, 180), (e - r, r - e, 270)): p += [(cx + r * math.cos(math.radians(a + i * 7.5)), cy + r * math.sin(math.radians(a + i * 7.5))) for i in range(13)]
        return LineString(p + p[:1])
    for side, ly in (('T', F), ('B', B)):
        busy = [box(*court(r, p)).buffer(.3) for r, p in pos.items() if r[0] != 'H' and (p[3] == side or r == 'J7')]
        if side == 'T': busy.append(box(-27.5, -8.6, -24.5, .6))                    # radio module antenna
        busy = unary_union(busy)
        for e, r, w, keep in ((26.75, 2.75, .25, 0), (26.1, 2.1, .15, 1)):          # full frame, then a second line on the corners only
            g = ring(e, r).difference(busy)
            if keep: g = g.intersection(unary_union([box(min(sx * 19.2, sx * 27.5), min(sy * 19.2, sy * 27.5), max(sx * 19.2, sx * 27.5), max(sy * 19.2, sy * 27.5)) for sx in (-1, 1) for sy in (-1, 1)]))
            for part in getattr(g, 'geoms', [g]):
                if part.length < 4: continue
                q = list(part.coords)
                for a, b in zip(q, q[1:]): line(a, b, w, ly)


def brand():
    chevron(0, 24.0, 1.5, 1.1, .45); chevron(0, 25.0, 1.5, 1.1, .45)                 # flight direction
    logo(*LOGO_TOP)
    logo(0, 2.0, 10.5, B); text('FLIGHT CONTROLLER', 0, -5.2, 0, 1.2, 1.1, .18, B); text('STM32H7  /  2S-6S  /  REV A', 0, -7.2, 0, .85, .64, .13, B)
    for s in (-1,):                                                               # swept speed lines, under the 5 V converter
        for i in range(5):
            x, y, l = 11.6 + 1.7 * i, 16.8 - 1.1 * i, 7.4 - 1.1 * i; poly([(s * x, y), (s * (x + .7), y), (s * (x + .7 + l * .45), y - l), (s * (x + l * .45), y - l)], B)
    chevron(0, 24.0, 1.5, 1.1, .45, B); chevron(0, 25.0, 1.5, 1.1, .45, B)


LOGO_TOP = (-15.8, -18.4, 4.6)
connectors(); polarity(); pads_text(); border(); brand()
i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
open(BOARD, 'w').write(T[:i] + '\n' + '\n'.join(out) + T[i:]); print('silkscreen items', len(out))
