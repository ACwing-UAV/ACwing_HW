"""ACwing Flow rev A: silkscreen and gold in the graphic language of the FC and of the GPS rev C. Signal copper is not touched.

usage: silk.py <board> [library.pretty]      safe to repeat: the old artwork is removed first
Everything stands on the axis u = 0. Chevrons point to the front of the drone (connector edge). The router keeps vias out of the areas in silk_areas.py.
Refill the zones and run the DRC afterwards.
"""
import glob, json, math, os, re, sys, uuid
from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
import silk_areas as A
HERE = os.path.dirname(os.path.abspath(__file__)); BOARD = sys.argv[1]; NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0f001')
T = open(BOARD).read(); out = []
def uid(): return str(uuid.uuid5(NS, str(len(out))))
XY = lambda u, v: '%.4f %.4f' % (150 + u, 100 - v)
F, B, GF, GB = 'F.SilkS', 'B.SilkS', 'F.Mask', 'B.Mask'
W, H, RC = 10.5, 12.5, 1.5                                                        # half sizes and corner radius of the board
HOLES = [(-8.0, .4), (8.0, .4)]
TITLE = 11.6                                                                      # width of the two text lines
FINE, EDGE = .15, .25                                                             # line weights
PEN = .15                                                                         # thinnest stroke that PCBWay prints; letters 0.8 mm high or more
TAGS = {F: [], B: []}
INK = {F: [], B: [], GF: [], GB: []}                                              # outlines of all artwork in mm, saved for the via placement
BARE = re.compile(r'(R|C|TP|D|FID)\d+$|U2$')                                              # parts without outline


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
def trim(ref, f):
    """No outline on small parts; the ToF sensor keeps its pin 1 mark only, no ink beside the optics."""
    if BARE.match(ref): return bare(f)
    return drop(f, [(m.start(), end(f, m.start())) for m in re.finditer(r'\(fp_line', f) if '.SilkS"' in f[m.start():end(f, m.start())]]) if ref == 'U3' else f
def clean(t):
    """Old artwork out: drawings on silkscreen and mask, logo footprint, outlines of the small parts, visible names."""
    spans = [s for g in ('gr_text', 'gr_line', 'gr_poly', 'gr_arc') for s in items(t, g) if re.search(r'\(layer "[FB]\.(SilkS|Mask)"', t[slice(*s)])]
    t = drop(t, spans)
    for a, b in reversed(items(t, 'footprint')):
        f = t[a:b]; ref = re.search(r'"Reference" "([^"]*)', f)[1]
        if ref.startswith('LOGO'): t = t[:a] + t[b:]; continue
        f = trim(ref, f)
        i = f.index('(property "Reference"'); j = end(f, i)
        if '(hide yes)' not in f[i:j]: f = f[:i] + f[i:j].replace('(layer ', '(hide yes)\n\t\t\t(layer ', 1) + f[j:]
        t = t[:a] + f + t[b:]
    return t
def placed(f):
    """Position and rotation of a footprint, in the format of KiCad 10 or 11."""
    m = re.search(r'\n\t\t\(at ([^)]*)\)', f)
    if m: return [float(x) for x in m[1].split()] + [0]
    r = re.search(r'\n\t\t\t\(rotate ([^)]*)\)', f); return [float(x) for x in re.search(r'\n\t\t\t\(translate ([^)]*)\)', f)[1].split()] + [float(r[1]) if r else 0]
def courts(t):
    """Courtyard boxes and pads of every footprint: {ref: (side, box, [(number, u, v, w, h)])}"""
    res = {}
    for a, b in items(t, 'footprint'):
        f = t[a:b]; ref = re.search(r'"Reference" "([^"]*)', f)[1]; at = placed(f)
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
        if BARE.match(r) or r == 'U3':
            n = re.search(r'\(footprint "[^":]*:([^"]*)"(?:(?!\n\t\(footprint ).)*?"Reference" "%s"' % r, T, re.S)[1]; p = os.path.join(sys.argv[2], n + '.kicad_mod'); s = open(p).read(); open(p, 'w').write(trim(r, s))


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
    s = -1 if ly == B else 1; t = open(HERE + '/logo_9mm.kicad_mod').read()
    ps = [[(float(x), float(y)) for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', m[1])] for m in re.finditer(r'\(fp_poly\s+\(pts(.*?)\)\s+\(stroke', t, re.S)]
    xs, ys = zip(*(q for p in ps for q in p)); k = h / (max(ys) - min(ys)); x0, y0 = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2; print('logo %.2f x %.2f mm, was off its centre by %.3f' % (k * (max(xs) - min(xs)), h, k * x0))
    for p in ps: poly([(u + s * k * (x - x0), v - k * (y - y0)) for x, y in p], ly)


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


# connectors and test pads
def connectors():
    for j in ('J1', 'J2'):
        q = [p for p in PART[j][2] if p[0] != 'MP']
        for k, u, v, w, h in q:
            n = ('GND', '3V3', 'SDA', 'SCL')[int(k) - 1]; text(n, u, v - h / 2 - .15, 90, just='right', w=.6, t=PEN); text(n, u, 9.2, 270, ly=B, just='right', w=.6)
        c = sum(p[1] for p in q) / 4; tag('QWIIC', c, 10.75, 0, 1.6, B, 4.9); path([(c - 2.15, 9.2), (c - 2.15, 9.6), (c + 2.15, 9.6), (c + 2.15, 9.2)], FINE, B)      # same block as on the FC: name, bracket, pins
    tag('QWIIC', 0, 11.3, 0, 1.25, F, 4.6)
    for r, n in (('TP1', 'CLK'), ('TP2', 'DIO'), ('TP3', 'GND'), ('TP4', 'RST'), ('TP5', '3V3')):
        _, u, v, *_ = PART[r][2][0]; text(n, u, v - 1.4, 0, .85, .65, PEN, B)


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
    p = [(math.radians(a0 + (a1 - a0) * i / n), t / 2 * math.sin(math.pi * i / n) ** .7 * .8 + PEN / 2) for i in range(n + 1)]
    return Polygon([(hu + (r + w) * math.cos(a), hv + (r + w) * math.sin(a)) for a, w in p] + [(hu + (r - w) * math.cos(a), hv + (r - w) * math.sin(a)) for a, w in reversed(p)])
def rotors(ly):
    """Rotor discs around the two holes, cut by the parts."""
    stop = unary_union([busy(ly, .15 if ly == F else 0), *TAGS[ly], box(-W, -H, W, H).difference(box(-9.75, -H, 9.75, H))])
    for hu, hv in HOLES:
        d = 0 if hu < 0 else 180
        for s in (-1, 1):
            g = swoosh(hu, hv, 2.35, .4, d + s * 12, d + s * 118).difference(stop); g = max(parts(g), key=lambda p: p.area, default=None)
            if g is not None and g.area > .25: emit(g, ly)


def fitted(s, h, t, w):
    """Word with its letter spacing opened to reach the width w, as on the FC and the GPS."""
    a, b = (word(s, h, t, g).bounds[2] * 2 for g in (.2, .4)); return word(s, h, t, .2 + .2 * (w - a) / (b - a))
def justified(words, h, t, w, v):
    """Words over the full width w, equal gaps, slash between the words when there are three."""
    g = [word(x, h, t, .2, .92) for x in words]; n = [x.bounds[2] - x.bounds[0] for x in g]; gap = (w - sum(n)) / max(len(n) - 1, 1); x = -w / 2; assert gap > .5 or len(n) == 1, (words, sum(n))
    for i, (q, k) in enumerate(zip(g, n)):
        emit(place(q, -(x + k / 2), v, 0, B), B)
        if len(n) > 2 and i < len(n) - 1: emit(place(LineString([(-h * .3, -h * .4), (h * .3, h * .4)]).buffer(t / 2, cap_style='flat'), -(x + k + gap / 2), v, 0, B), B)
        x += k + gap


def brand():
    logo(*A.LOGO, B)
    emit(place(fitted('OPTICAL FLOW', 1.15, .19, TITLE), 0, -9.45, 0, B), B); justified(['TOF', 'I2C', 'REV A'], .85, PEN, TITLE, -10.95)
    chevron(0, 10.93, 1.28, .8, .36, B); chevron(0, 10.05, 1.28, .8, .36, GB)                                                                       # front, back side: white over gold
    chevron(0, -10.6, 1.2, .8, .35, F); chevron(0, -11.3, 1.2, .8, .35, F)                                                                              # flight direction, top side


def under_artwork(t):
    """Vias that touch ink or gold: none is wanted, the router works around the artwork."""
    ink = {}
    for s in out:
        if 'gr_poly' in s: ly = re.search(r'\(layer "([^"]*)', s)[1]; ink.setdefault(ly, []).append(Polygon([(float(x) - 150, 100 - float(y)) for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', s)]))
    ink.setdefault(F, []).extend(box(u - .45, v - 1.6, u + .45, v) for j in ('J1', 'J2') for k, u, w, *_ in PART[j][2] if k != 'MP' for v in (w - .9,))
    silk = unary_union([g.buffer(0) for l in (F, B) for g in ink.get(l, [])]); gold = unary_union([g.buffer(.12) for l in (GF, GB) for g in ink.get(l, [])]); left = []
    for a, b in items(t, 'via'):
        z = t[a:b]; u, v = (float(x) for x in re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', z).groups()); d = Point(u - 150, 100 - v).buffer(float(re.search(r'\(size ([\d.]+)', z)[1]) / 2)
        if not (d.intersects(silk) or d.intersects(gold)): continue
        left.append((round(u - 150, 2), round(100 - v, 2)))
    print('vias under the artwork:', left)


connectors(); frame(); rotors(F); rotors(B); brand(); under_artwork(T)
i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
open(BOARD, 'w').write(T[:i] + '\n' + '\n'.join(out) + T[i:]); print('silkscreen items', len(out))
json.dump(INK, open(HERE + '/ink.json', 'w'))
