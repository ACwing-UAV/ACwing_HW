"""Reads a .kicad_pcb for the artwork: outline, parts, mask openings, drills, copper. Frame: u right, v up, origin = centre of the outline, both seen from the top."""
import math
import re

from shapely import affinity
from shapely.geometry import LineString, MultiPoint, Point, Polygon, box
from shapely.ops import polygonize, unary_union

TOKEN = re.compile(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()"]+')
SIDES = ('F', 'B')


def parse(text):
    stack = [[]]
    for m in TOKEN.finditer(text):
        k = m.group(0)
        if k == '(':
            stack.append([])
        elif k == ')':
            x = stack.pop()
            stack[-1].append(x)
        else:
            stack[-1].append(k[1:-1] if k[0] == '"' else k)
    return stack[0][0]


def sub(node, key):
    return [e for e in node if isinstance(e, list) and e and e[0] == key]


def num(node, key, default=None):
    x = sub(node, key)
    return [float(v) for v in x[0][1:] if re.match(r'^-?[\d.]+$', str(v))] if x else default


def arc(a, m, b, n=24):
    d = 2 * (a[0] * (m[1] - b[1]) + m[0] * (b[1] - a[1]) + b[0] * (a[1] - m[1]))
    if abs(d) < 1e-9:
        return [a, b]
    q = [p[0] ** 2 + p[1] ** 2 for p in (a, m, b)]
    x = (q[0] * (m[1] - b[1]) + q[1] * (b[1] - a[1]) + q[2] * (a[1] - m[1])) / d
    y = (q[0] * (b[0] - m[0]) + q[1] * (a[0] - b[0]) + q[2] * (m[0] - a[0])) / d
    t = [math.atan2(p[1] - y, p[0] - x) for p in (a, m, b)]
    turn = (t[2] - t[0]) % (2 * math.pi)
    if (t[1] - t[0]) % (2 * math.pi) > turn:
        turn -= 2 * math.pi
    r = math.dist(a, (x, y))
    return [a] + [(x + r * math.cos(t[0] + turn * i / n), y + r * math.sin(t[0] + turn * i / n)) for i in range(1, n)] + [b]


def shape(g):
    """Outline points of a graphic item, in its own coordinates."""
    kind = g[0].split('_')[1]
    if kind in ('line', 'rect'):
        a, b = num(g, 'start')[:2], num(g, 'end')[:2]
        return [tuple(a), tuple(b)] if kind == 'line' else [(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1]), (a[0], a[1])]
    if kind == 'arc':
        return arc(*(tuple(num(g, k)[:2]) for k in ('start', 'mid', 'end')))
    if kind == 'circle':
        c, e = num(g, 'center'), num(g, 'end')
        return list(Point(c[:2]).buffer(math.dist(c[:2], e[:2])).exterior.coords)
    if kind == 'poly':
        return [tuple(float(v) for v in p[1:3]) for p in sub(sub(g, 'pts')[0], 'xy')]
    return []


class Pad:
    pass


class Part:
    pass


class Board:
    def __init__(self, path):
        self.path = path
        self.text = open(path).read()
        n = parse(self.text)
        edge = [LineString(shape(g)) for k in ('gr_line', 'gr_arc', 'gr_rect', 'gr_circle', 'gr_poly') for g in sub(n, k) if sub(g, 'layer')[0][1] == 'Edge.Cuts']
        snap = [LineString([(round(x, 3), round(y, 3)) for x, y in e.coords]) for e in edge]
        area = max(polygonize(unary_union(snap)), key=lambda p: p.area)
        x0, y0, x1, y1 = area.bounds
        self.cx, self.cy = (x0 + x1) / 2, (y0 + y1) / 2
        self.w, self.h = x1 - x0, y1 - y0
        self.outline = Polygon([self.uv(*p) for p in area.exterior.coords])
        m = re.search(r'\(pad_to_mask_clearance ([\d.]+)\)', self.text)
        self.margin = float(m[1]) if m else 0
        self.parts = {}
        for f in sub(n, 'footprint'):
            self._part(f)
        self.vias = []
        for v in sub(n, 'via'):
            u, w = self.uv(*num(v, 'at')[:2])
            self.vias.append((u, w, num(v, 'size')[0], num(v, 'drill')[0], self._net(v)))
        self.tracks = {s: [] for s in SIDES}
        for t in sub(n, 'segment') + sub(n, 'arc'):
            s = sub(t, 'layer')[0][1][0]
            if sub(t, 'layer')[0][1][1:] == '.Cu' and s in SIDES:
                p = [num(t, k)[:2] for k in ('start', 'mid', 'end') if sub(t, k)]
                self.tracks[s].append((self._net(t), LineString([self.uv(*q) for q in p]).buffer(num(t, 'width')[0] / 2)))
        self.inner = [(sub(x, 'layer')[0][1], self._net(x), LineString([self.uv(*num(x, k)[:2]) for k in ('start', 'end')]).buffer(num(x, 'width')[0] / 2)) for x in sub(n, 'segment') if sub(x, 'layer')[0][1].startswith('In')]
        self.ends = [(self._net(x), self.uv(*num(x, k)[:2])) for x in sub(n, 'segment') for k in ('start', 'end')]
        self.ground = {s: [] for s in SIDES}
        self.fills = [(sub(q, 'layer')[0][1], (sub(z, 'net_name') or [[0, self._net(z)]])[0][1], Polygon([self.uv(float(p[1]), float(p[2])) for p in sub(sub(q, 'pts')[0], 'xy')]).buffer(0)) for z in sub(n, 'zone') for q in sub(z, 'filled_polygon')]
        for z in sub(n, 'zone'):
            name = (sub(z, 'net_name') or [[0, self._net(z)]])[0][1]
            if name.lstrip('/') != 'GND':
                continue
            for q in sub(z, 'filled_polygon'):
                s = sub(q, 'layer')[0][1]
                if s in ('F.Cu', 'B.Cu'):
                    self.ground[s[0]].append(Polygon([self.uv(float(p[1]), float(p[2])) for p in sub(sub(q, 'pts')[0], 'xy')]).buffer(0))
        self.ground = {s: unary_union(g) for s, g in self.ground.items()}

    def uv(self, x, y):
        return x - self.cx, self.cy - y

    def _net(self, node):
        return (sub(node, 'net') or [['', '']])[0][-1]

    def _part(self, f):
        at = num(f, 'at')
        if at is None:                                  # KiCad 11 file: (transform (translate x y) (rotate a) ...)
            m = sub(f, 'transform')[0]
            at = num(m, 'translate') + num(m, 'rotate', [0])
        a = math.radians(at[2] if len(at) > 2 else 0)
        c, s = math.cos(a), math.sin(a)

        def tf(x, y):
            return self.uv(at[0] + x * c + y * s, at[1] - x * s + y * c)
        p = Part()
        p.ref = [q[2] for q in sub(f, 'property') if q[1] == 'Reference'][0]
        p.name, p.side, p.at, p.rot = f[1].split(':')[-1], sub(f, 'layer')[0][1][0], self.uv(*at[:2]), at[2] if len(at) > 2 else 0
        p.pads, body, yard = [], [], []
        for q in sub(f, 'pad'):
            layers = sub(q, 'layers')[0][1:]
            z, l = num(q, 'at'), num(q, 'size')
            w, h = l[0], l[1]
            r = (z[2] if len(z) > 2 else 0)
            o = num(q, 'offset') or (num(sub(q, 'drill')[0], 'offset') if sub(q, 'drill') else None) or (0, 0)
            k = q[3]
            if k in ('circle', 'oval'):
                e = min(w, h) / 2
                g = LineString([(-(w / 2 - e), -(h / 2 - e)), (w / 2 - e, h / 2 - e)]).buffer(e) if w != h else Point(0, 0).buffer(e)
            elif k == 'roundrect':
                e = min(w, h) * (num(q, 'roundrect_rratio') or [0])[0]
                g = box(-w / 2 + e, -h / 2 + e, w / 2 - e, h / 2 - e).buffer(e, quad_segs=8) if e else box(-w / 2, -h / 2, w / 2, h / 2)
            else:
                g = box(-w / 2, -h / 2, w / 2, h / 2)
            if k == 'custom':
                extra = [Polygon(shape(x)).buffer((num(x, 'width') or [0])[0] / 2) for pr in sub(q, 'primitives') for x in sub(pr, 'gr_poly')]
                g = unary_union([g] + [affinity.scale(x, 1, -1, origin=(0, 0)) for x in extra])
            g = affinity.rotate(affinity.translate(g, o[0], -o[1]), r, origin=(0, 0))
            u, v = tf(*z[:2])
            pad = Pad()
            pad.num, pad.kind, pad.net, pad.at, pad.area = q[1], q[2], self._net(q), (u, v), affinity.translate(g, u, v)
            m = num(q, 'solder_mask_margin') or num(f, 'solder_mask_margin') or [self.margin]
            pad.open = {s: pad.area.buffer(m[0], join_style='mitre') for s in SIDES if any(x in ('*.Mask', s + '.Mask', 'F&B.Mask') for x in layers)}
            pad.clear = (num(q, 'clearance') or num(f, 'clearance') or [0])[0]
            pad.copper = [s for s in SIDES if any(x in ('*.Cu', s + '.Cu', 'F&B.Cu') for x in layers)]
            d = sub(q, 'drill')
            pad.drill = max([float(x) for x in d[0][1:] if isinstance(x, str) and re.match(r'^[\d.]+$', x)], default=0) if d else 0
            p.pads.append(pad)
        for k in ('fp_line', 'fp_rect', 'fp_circle', 'fp_poly', 'fp_arc'):
            for g in sub(f, k):
                l = sub(g, 'layer')[0][1]
                if l.endswith('.Fab'):
                    body += [tf(*q) for q in shape(g)]
                elif l.endswith('.CrtYd'):
                    yard += [tf(*q) for q in shape(g)]
        p.yard = MultiPoint(yard).envelope if yard else None
        metal = [q.area for q in p.pads if q.copper]
        p.body = MultiPoint(body).envelope if body else (p.yard or (unary_union(metal).envelope if metal else Point(p.at).buffer(.1)))
        if body and metal and p.body.area < .5 * unary_union(metal).envelope.area:          # the Fab layer shows only a pin mark: take pads and courtyard
            p.body = unary_union(metal).envelope if not p.yard else unary_union(metal).envelope.intersection(p.yard)
        self.parts[p.ref if p.ref not in self.parts else p.ref + '_%d' % len(self.parts)] = p
