"""ACwing Flow rev A: silkscreen and gold in the graphic language of the FC and of the GPS rev C. Signal copper is not touched.

usage: silk.py <board> [library.pretty]      safe to repeat: the old artwork is removed first
Removes the old silkscreen (outlines of passives, test pad names, logo footprint) and the ground stitching vias under the new artwork, then draws the
frame, the gold corners, the rotors, tags, pin names, logo and title. Refill the zones and run the DRC afterwards.
"""
import glob, math, os, re, sys, uuid
from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); BOARD = sys.argv[1]; NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0f001')
T = open(BOARD).read(); out = []
def uid(): return str(uuid.uuid5(NS, str(len(out))))
XY = lambda u, v: '%.4f %.4f' % (150 + u, 100 - v)
F, B, GF, GB = 'F.SilkS', 'B.SilkS', 'F.Mask', 'B.Mask'
W, H, RC = 10.5, 12.5, 1.5                                                        # half sizes and corner radius of the board
HOLES = [(-8.0, .4), (8.0, .4)]
FINE, EDGE = .15, .25                                                             # line weights
TAGS = {F: [], B: []}
BARE = re.compile(r'(R|C|TP|D)\d+$')                                              # parts without outline


# board file
def end(t, i):
    """Index after the parenthesis that opens at i, strings skipped."""
    k = 0
    while True:
        if t[i] == '"': i = t.index('"', i + 1)
        k += (t[i] == '(') - (t[i] == ')'); i += 1
        if k == 0: return i
def items(t, tag, pre='\n\t'): return [(m.start(), end(t, m.start() + len(pre))) for m in re.finditer(re.escape(pre) + r'\(' + tag + r'[\s"]', t)]
def drop(t, spans):
    for a, b in sorted(spans, reverse=True): t = t[:a] + t[b:]
    return t
def bare(b): return drop(b, [(m.start(), end(b, m.start())) for m in re.finditer(r'\(fp_\w+', b) if '.SilkS"' in b[m.start():end(b, m.start())]])
def clean(t):
    """Old artwork out: drawings on silkscreen and mask, logo footprint, outlines of the small parts, visible names."""
    spans = [s for g in ('gr_text', 'gr_line', 'gr_poly', 'gr_arc') for s in items(t, g) if re.search(r'\(layer "[FB]\.(SilkS|Mask)"', t[slice(*s)])]
    t = drop(t, spans)
    for a, b in reversed(items(t, 'footprint')):
        f = t[a:b]; ref = re.search(r'"Reference" "([^"]*)', f)[1]
        if ref.startswith('LOGO'): t = t[:a] + t[b:]; continue
        if BARE.match(ref): f = bare(f)
        i = f.index('(property "Reference"'); j = end(f, i)
        if '(hide yes)' not in f[i:j]: f = f[:i] + f[i:j].replace('(layer ', '(hide yes)\n\t\t\t(layer ', 1) + f[j:]
        t = t[:a] + f + t[b:]
    return t
def courts(t):
    """Courtyard boxes and pads of every footprint: {ref: (side, box, [(number, u, v, w, h)])}"""
    res = {}
    for a, b in items(t, 'footprint'):
        f = t[a:b]; ref = re.search(r'"Reference" "([^"]*)', f)[1]; at = [float(x) for x in re.search(r'\n\t\t\(at ([^)]*)\)', f)[1].split()] + [0]
        c, s = math.cos(math.radians(at[2])), math.sin(math.radians(at[2])); g = lambda x, y: (at[0] + x * c + y * s - 150, 100 - (at[1] - x * s + y * c)); q, pad = [], []
        for m in re.finditer(r'\(fp_\w+', f):
            z = f[m.start():end(f, m.start())]
            if '.CrtYd"' not in z: continue
            p = [tuple(map(float, x)) for x in re.findall(r'\((?:start|end|mid|xy|center) ([-\d.]+) ([-\d.]+)\)', z)]
            if z.startswith('(fp_circle'): r = math.dist(*p[:2]); p = [(p[0][0] - r, p[0][1] - r), (p[0][0] + r, p[0][1] + r)]
            q += p
        for m in re.finditer(r'\(pad "([^"]*)"', f):
            z = f[m.start():end(f, m.start())]; x = [float(i) for i in re.search(r'\(at ([^)]*)\)', z)[1].split()]; w = [float(i) for i in re.search(r'\(size ([^)]*)\)', z)[1].split()]
            if len(x) > 2 and round(x[2]) % 180 == 90: w = w[::-1]
            pad.append((m[1], *g(*x[:2]), *w))
        e = [g(*p) for p in q]; us, vs = zip(*e) if e else ((0,), (0,)); res[ref] = ('B' if '\n\t\t(layer "B.Cu")' in f else 'T', box(min(us), min(vs), max(us), max(vs)), pad)
    return res


T = clean(T); PART = courts(T)
if len(sys.argv) > 2:                                                             # the library follows the board
    for r in PART:
        if BARE.match(r):
            n = re.search(r'\(footprint "[^":]*:([^"]*)"(?:(?!\n\t\(footprint ).)*?"Reference" "%s"' % r, T, re.S)[1]; p = os.path.join(sys.argv[2], n + '.kicad_mod'); s = open(p).read(); open(p, 'w').write(bare(s))


# primitives
def text(s, u, v, rot=0, h=0.8, w=0.65, t=0.13, ly=F, just=''):
    j = [x for x in (just, 'mirror' if ly == B else '') if x]
    out.append('\t(gr_text "%s" (at %s %g) (layer "%s") (uuid "%s") (effects (font (size %g %g) (thickness %g))%s))' % (s, XY(u, v), rot, ly, uid(), h, w, t, ' (justify %s)' % ' '.join(j) if j else ''))
def line(a, b, w=FINE, ly=F): out.append('\t(gr_line (start %s) (end %s) (stroke (width %g) (type solid)) (layer "%s") (uuid "%s"))' % (XY(*a), XY(*b), w, ly, uid()))
def path(p, w=FINE, ly=F): [line(a, b, w, ly) for a, b in zip(p, p[1:])]
def poly(p, ly=F): out.append('\t(gr_poly (pts %s) (stroke (width 0) (type solid)) (fill yes) (layer "%s") (uuid "%s"))' % (' '.join('(xy %s)' % XY(*q) for q in p), ly, uid()))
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
    k = h / 9; s = -1 if ly == B else 1; t = open(HERE + '/../../05 - FC_B_KiCadProj/generator/logo_9mm.kicad_mod').read()
    for m in re.finditer(r'\(fp_poly\s+\(pts(.*?)\)\s+\(stroke', t, re.S):
        poly([(u + s * k * float(x), v - k * float(y)) for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', m[1])], ly)


# display letters: strokes on a 4 x 6 grid, corners cut at 45 degrees like the wordmark, '/' lifts the pen
GLYPH = {'A': '00 05 16 36 45 40/02 42', 'B': '00 06 36 45 44 33 42 41 30 00/03 33', 'C': '45 36 16 05 01 10 30 41', 'E': '40 00 06 46/03 33', 'F': '00 06 46/03 33',
         'G': '45 36 16 05 01 10 30 41 43 23', 'H': '00 06/40 46/03 43', 'I': '00 06', 'L': '06 00 40', 'M': '00 06 23 46 40', 'N': '00 06 40 46', 'O': '20 30 41 45 36 16 05 01 10 20',
         'P': '00 06 36 45 44 33 03', 'D': '00 06 36 45 41 30 00', '1': '15 26 20', '+': '03 43/25 21', 'Q': '20 30 41 45 36 16 05 01 10 20/22 40', 'R': '00 06 36 45 44 33 03/23 40', 'S': '45 36 16 05 04 13 33 42 41 30 10 01', 'T': '06 46/26 20', 'U': '06 01 10 30 41 46',
         'V': '06 20 46', 'W': '06 10 34 50 66', 'X': '00 46/06 40', '2': '05 16 36 45 44 00 40', '3': '05 16 36 45 44 33 42 41 30 10 01/13 33', '5': '46 06 04 34 43 41 30 10 01', '6': '45 36 16 05 01 10 30 41 42 33 03', '7': '06 46 10', '-': '03 33', ' ': ''}
def word(s, h, t, gap=.32, asp=1.0):
    """Word as an area, centred on the origin; h = height over the strokes, t = stroke, gap = clear space between letters in units of h."""
    k = (h - t) / 6; x = 0; g = []
    for c in s:
        st = [[(int(p[0]) * k * asp, int(p[1]) * k) for p in q.split()] for q in GLYPH[c].split('/')] if GLYPH[c] else []
        g += [translate(LineString(q), x).buffer(t / 2, cap_style='square', join_style='mitre', mitre_limit=1.6) for q in st]
        x += (max(p[0] for q in st for p in q) + t if st else h * .22) + gap * h
    g = unary_union(g); a, b, c, d = g.bounds; return translate(g, -(a + c) / 2, -h / 2)
def plate(w, h, c):
    """Tag body, cut at 45 degrees on two opposite corners."""
    return Polygon([(-w / 2, -h / 2), (w / 2 - c, -h / 2), (w / 2, -h / 2 + c), (w / 2, h / 2), (-w / 2 + c, h / 2), (-w / 2, h / 2 - c)])
def tag(s, u, v, rot=0, h=1.25, ly=F, w=None, asp=1.0):
    """Reversed label: white plate, letters left open."""
    g = word(s, max(.8, h * .64), max(.15, h * .125), asp=asp); w = w or g.bounds[2] - g.bounds[0] + h * .75
    p = place(plate(w, h, h * .28), u, v, rot, ly); TAGS[ly].append(p); emit(p.difference(place(g, u, v, rot, ly)), ly)
def chevron(u, v, w, h, t, ly=F): poly([(u - w, v), (u, v + h), (u + w, v), (u + w, v - t), (u, v + h - t), (u - w, v - t)], ly)


# connectors and test pads
def connectors():
    for j in ('J1', 'J2'):
        q = [p for p in PART[j][2] if p[0] != 'MP']
        for k, u, v, w, h in q: text(('GND', '3V3', 'SDA', 'SCL')[int(k) - 1], u - (.32 if j == 'J1' else 0), v - h / 2 - .15, 90, just='right', w=.55, t=.12)
    tag('QWIIC', 0, 11.35, 0, 1.25, F, 5.0)
    for s in (-1, 1): line((s * 2.2, 10.35), (s * 2.7, 9.85), FINE)               # one bus: the tag belongs to both connectors
    for r, s, du, dv in (('TP1', '3V3', 0, -1.35), ('TP2', 'RST', 0, -1.35), ('TP3', 'GND', 0, -1.35), ('TP4', 'DIO', 0, -1.35), ('TP5', 'CLK', 0, -1.35)):
        _, u, v, *_ = PART[r][2][0]; text(s, u + du, v + dv, 0, .85, .65, .13, B)


# frame
def rounded(d): return box(-W + RC, -H + RC, W - RC, H - RC).buffer(RC - d, quad_segs=24)
def busy(ly, d=.12): return unary_union([b.buffer(d) for r, (s, b, _) in PART.items() if r[0] != 'H' and r[:2] != 'TP' and s == ('B' if ly == B else 'T')] + [Point(p[1:3]).buffer(p[3] / 2 + .2) for r, (s, _, q) in PART.items() if r[:2] == 'TP' and ly == B for p in q])
C0, CUT = .3, 3.0                                                                 # distance of the frame from the edge; length of a gold corner
def frame():
    """White band, gold in the corners, 45 degree ends; opens for parts and tags."""
    band = rounded(C0).difference(rounded(C0 + EDGE))
    for ly, gold in ((F, GF), (B, GB)):
        stop = unary_union([busy(ly)] + [t.buffer(.3, join_style='mitre') for t in TAGS[ly]]); corners = []
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = sx * W, sy * H; k = Polygon([(x, y), (x - sx * CUT, y), (x - sx * (CUT - 1), y - sy * 1), (x - sx * 1, y - sy * (CUT - 1)), (x, y - sy * CUT)]); corners.append(k)
                g = unary_union([band.intersection(k), rounded(C0).intersection(Polygon([(x, y), (x - sx * 1.75, y), (x, y - sy * 1.75)]))])
                if not g.intersects(stop): emit(max(parts(g.buffer(0)), key=lambda p: p.area), gold)
        white = band.difference(unary_union([k.buffer(.3, join_style='mitre') for k in corners])).difference(stop.buffer(EDGE / 2))
        for g in parts(white):
            if g.area > .5: emit(g, ly)


# artwork
def swoosh(hu, hv, r, t, a0, a1, n=40):
    """Arc of a rotor, pointed at both ends and t wide in the middle, angles in degrees."""
    p = [(math.radians(a0 + (a1 - a0) * i / n), t / 2 * math.sin(math.pi * i / n) ** .7 * .8 + .06) for i in range(n + 1)]
    return Polygon([(hu + (r + w) * math.cos(a), hv + (r + w) * math.sin(a)) for a, w in p] + [(hu + (r - w) * math.cos(a), hv + (r - w) * math.sin(a)) for a, w in reversed(p)])
def rotors(ly):
    """Rotor discs around the two holes, cut by the parts."""
    stop = unary_union([busy(ly, .15 if ly == F else 0), *TAGS[ly], box(-W, -H, W, H).difference(box(-9.75, -H, 9.75, H))])
    for hu, hv in HOLES:
        d = 0 if hu < 0 else 180
        for s in (-1, 1):
            g = swoosh(hu, hv, 2.35, .4, d + s * 12, d + s * 118).difference(stop); g = max(parts(g), key=lambda p: p.area, default=None)
            if g is not None and g.area > .25: emit(g, ly)


def brand():
    logo(-4.15, -6.95, 6.0, B)
    g = [word(x, .85, .14, .2, .92) for x in ('OPTICAL FLOW + TOF', 'REV A')]; w = [x.bounds[2] * 2 for x in g]; x0 = -(sum(w) + 1.3) / 2       # data line, centred
    emit(place(g[0], -(x0 + w[0] / 2), -10.95, 0, B), B); emit(place(g[1], x0 + w[1] / 2, -10.95, 0, B), B)
    emit(place(LineString([(-.27, -.35), (.27, .35)]).buffer(.08, cap_style='flat'), -(x0 + w[0] + .65), -10.95, 0, B), B)


def free_artwork(t):
    """Ground stitching vias under ink or gold go away; vias of signals and under the sensors and the MCU stay."""
    ink = {}; BODY = [PART[r][1] for r in ('U1', 'U3', 'U4')]
    for s in out:
        if 'gr_poly' in s: ly = re.search(r'\(layer "([^"]*)', s)[1]; ink.setdefault(ly, []).append(Polygon([(float(x) - 150, 100 - float(y)) for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', s)]))
    ink.setdefault(F, []).extend(box(u - .45, v - 1.6, u + .45, v) for j in ('J1', 'J2') for k, u, w, *_ in PART[j][2] if k != 'MP' for v in (w - .9,))
    silk = unary_union([g.buffer(0) for l in (F, B) for g in ink.get(l, [])]); gold = unary_union([g.buffer(.12) for l in (GF, GB) for g in ink.get(l, [])]); gone, left = [], []
    for a, b in items(t, 'via'):
        z = t[a:b]; u, v = (float(x) for x in re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', z).groups()); d = Point(u - 150, 100 - v).buffer(float(re.search(r'\(size ([\d.]+)', z)[1]) / 2)
        if not (d.intersects(silk) or d.intersects(gold)): continue
        alone = '(net "GND")' in z and not any(q.contains(Point(u - 150, 100 - v)) for q in BODY)
        (gone if alone else left).append(((a, b), (round(u - 150, 2), round(100 - v, 2))))
    print('ground vias removed:', [q for _, q in gone], '| vias still under the artwork:', [q for _, q in left]); return drop(t, [s for s, _ in gone])


connectors(); frame(); rotors(F); rotors(B); brand(); T = free_artwork(T)
i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
open(BOARD, 'w').write(T[:i] + '\n' + '\n'.join(out) + T[i:]); print('silkscreen items', len(out))
