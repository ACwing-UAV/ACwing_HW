"""Footprint geometry in the board frame (u right, v up, origin = board centre), read from ACwing.pretty."""
import math, os, re
import design as d
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ACwing_GPS_C.pretty')
TOK = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+')

def parse(t):
    st = [[]]
    for m in TOK.finditer(t):
        k = m.group(0)
        if k == '(': st.append([])
        elif k == ')': x = st.pop(); st[-1].append(x)
        else: st[-1].append(k.strip('"'))
    return st[0][0]

def sub(n, k): return [e for e in n if isinstance(e, list) and e and e[0] == k]
_c = {}
def footprint(name):
    if name in _c: return _c[name]
    n = parse(open(os.path.join(LIB, name + '.kicad_mod')).read()); pads, cy = [], []
    for p in sub(n, 'pad'):
        if not any('Cu' in x for x in sub(p, 'layers')[0][1:]): continue        # paste or mask opening only
        at = [float(v) for v in sub(p, 'at')[0][1:]]; sz = [float(v) for v in sub(p, 'size')[0][1:]]
        if len(at) > 2 and round(at[2]) % 180 == 90: sz = sz[::-1]
        pads.append((p[1], at[0], at[1], sz[0], sz[1], 'far' if p[2] == 'smd' and not any(x[0] in 'F*' for x in sub(p, 'layers')[0][1:]) else p[2]))   # far: pad on the opposite side
    for k in ('fp_line', 'fp_rect', 'fp_circle', 'fp_poly', 'fp_arc'):
        for g in sub(n, k):
            if any('CrtYd' in x for l in sub(g, 'layer') for x in l[1:]):
                if k == 'fp_circle':
                    c, e = [[float(v) for v in sub(g, z)[0][1:]] for z in ('center', 'end')]; r = math.dist(c, e)
                    cy += [(c[0] - r, c[1] - r), (c[0] + r, c[1] + r)]
                elif k == 'fp_poly': cy += [(float(a[1]), float(a[2])) for a in sub(sub(g, 'pts')[0], 'xy')]
                else: cy += [tuple(float(v) for v in sub(g, z)[0][1:3]) for z in ('start', 'end')]
    if not cy: cy = [(p[1] - p[3] / 2, p[2] - p[4] / 2) for p in pads] + [(p[1] + p[3] / 2, p[2] + p[4] / 2) for p in pads]
    xs, ys = zip(*cy); _c[name] = (pads, (min(xs), min(ys), max(xs), max(ys))); return _c[name]

def tf(x, y, pos):
    """Local footprint point to board (u, v)."""
    u, v, rot, side = pos
    if side == 'B': y = -y
    a = math.radians(rot); c, s = math.cos(a), math.sin(a)
    return (u + x * c + y * s, v + x * s - y * c)

def pads(ref, pos):
    out = []
    for num, x, y, w, h, typ in footprint(d.PARTS[ref]['fp'])[0]:
        a, b = tf(x, y, pos); q = round(pos[2]) % 180 == 90
        out.append((num, a, b, h if q else w, w if q else h, typ))
    return out

def court(ref, pos):
    x0, y0, x1, y1 = footprint(d.PARTS[ref]['fp'])[1]
    c = [tf(x, y, pos) for x in (x0, x1) for y in (y0, y1)]; us, vs = zip(*c)
    return min(us), min(vs), max(us), max(vs)
