"""Reader of the RS-274X files that KiCad writes: every object as a shapely area with net, pad and aperture function."""
import math
import re

from shapely import affinity
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

ARC = 24                                      # segments per quarter circle


def value(expr, par):
    """Arithmetic expression of an aperture macro."""
    text = re.sub(r'\$(\d+)', lambda m: '(%r)' % par[int(m[1]) - 1], expr).replace('x', '*').replace('X', '*')
    if not re.fullmatch(r'[-+*/(). \de]+', text):
        raise ValueError(expr)
    return float(eval(text, {'__builtins__': {}}))


def macro(body, par):
    shape = Polygon()
    for prim in body:
        v = [value(x, par) for x in prim.split(',')]
        code = int(v[0])
        if code == 0:
            continue
        if code == 1:
            g, rot = Point(v[3], v[4]).buffer(v[2] / 2, ARC), v[5] if len(v) > 5 else 0
        elif code == 4:
            n = int(v[2])
            g, rot = Polygon([(v[3 + 2 * i], v[4 + 2 * i]) for i in range(n)]).buffer(0), v[5 + 2 * n] if len(v) > 5 + 2 * n else 0
        elif code == 20:
            g, rot = LineString([v[3:5], v[5:7]]).buffer(v[2] / 2, cap_style='flat'), v[7] if len(v) > 7 else 0
        elif code == 21:
            g, rot = box(v[4] - v[2] / 2, v[5] - v[3] / 2, v[4] + v[2] / 2, v[5] + v[3] / 2), v[6] if len(v) > 6 else 0
        else:
            raise ValueError('primitive %d' % code)
        g = affinity.rotate(g, rot, origin=(0, 0))
        shape = shape.union(g) if v[1] else shape.difference(g)
    return shape


def standard(kind, p):
    if kind == 'C':
        return Point(0, 0).buffer(p[0] / 2, ARC)
    if kind == 'R':
        return box(-p[0] / 2, -p[1] / 2, p[0] / 2, p[1] / 2)
    if kind == 'O':
        r, a, b = min(p[:2]) / 2, max(p[0] - p[1], 0) / 2, max(p[1] - p[0], 0) / 2
        return LineString([(-a, -b), (a, b)]).buffer(r, ARC) if a or b else Point(0, 0).buffer(r, ARC)
    raise ValueError(kind)


def arc(a, b, off, clockwise):
    c = (a[0] + off[0], a[1] + off[1])
    r, t0, t1 = math.dist(a, c), math.atan2(a[1] - c[1], a[0] - c[0]), math.atan2(b[1] - c[1], b[0] - c[0])
    if clockwise and t1 >= t0 - 1e-9:
        t1 -= 2 * math.pi
    if not clockwise and t1 <= t0 + 1e-9:
        t1 += 2 * math.pi
    n = max(2, int(abs(t1 - t0) / (math.pi / 2) * ARC) + 1)
    return [(c[0] + r * math.cos(t0 + (t1 - t0) * i / n), c[1] + r * math.sin(t0 + (t1 - t0) * i / n)) for i in range(1, n)] + [b]


def read(path):
    """[(area, {net, pad, func, kind, width, points})]; clear polarity is cut from what lies below."""
    text = open(path).read()
    macros, tools, out = {}, {}, []
    attr, func, cur, mode, region, ring, contours, tool, dark, off = {}, '', (0., 0.), 1, False, [], [], None, True, (0., 0.)
    scale = 10 ** -int(re.search(r'%FSLAX\d(\d)', text)[1])

    def add(area, kind, **more):
        if area.is_empty:
            return
        if dark:
            out.append((area, dict(net=attr.get('N', ''), pad=attr.get('P', ''), func=tools[tool][1] if tool and kind != 'region' else func, kind=kind, **({'comp': attr['C']} if 'C' in attr else {}), **more)))
        else:
            out[:] = [(g.difference(area), a) if g.intersects(area) else (g, a) for g, a in out]
    for ext, word in re.findall(r'%([^%]*)%|([^*%]+)\*', text):
        if ext:
            parts = [x.strip() for x in ext.strip().rstrip('*').split('*')]
            head = parts[0]
            if head.startswith('AM'):
                macros[head[2:]] = [re.sub(r'\s', '', x) for x in parts[1:] if not x.startswith('0 ')]
            elif head.startswith('ADD'):
                num, kind, par = re.match(r'ADD(\d+)([A-Za-z_][\w]*),?(.*)', head).groups()
                p = [float(x) for x in par.split('X')] if par else []
                tools[num] = (macro(macros[kind], p) if kind in macros else standard(kind, p), func, p[0] if kind == 'C' else None)
            elif head.startswith('TA.AperFunction'):
                func = head.split(',', 1)[1]
            elif head.startswith('TO.'):
                attr[head[3]] = head.split(',', 1)[1]
            elif head.startswith('TD'):
                if len(head) > 2:
                    attr.pop(head[3:4], None)
                else:
                    attr, func = {}, ''
            elif head.startswith('LP'):
                dark = head[2] == 'D'
            continue
        word = word.strip()
        if word.startswith('G04'):
            continue
        m = re.fullmatch(r'(?:G0?([123]))?((?:[XYIJ][-+]?\d+)*)(?:D0?([123]))?', word)
        if word == 'G36':
            region, contours, ring = True, [], []
        elif word == 'G37':
            contours.append(ring)
            area = Polygon()
            for c in contours:
                if len(c) > 2:
                    area = area.symmetric_difference(Polygon(c).buffer(0))
            region = False
            add(area, 'region')
        elif re.fullmatch(r'(G54)?D\d\d+', word):
            tool = word.split('D')[1]
        elif m and word:
            mode = int(m[1] or mode)
            xy = {k: int(v) * scale for k, v in re.findall(r'([XYIJ])([-+]?\d+)', m[2])}
            new, off = (xy.get('X', cur[0]), xy.get('Y', cur[1])), (xy.get('I', 0.), xy.get('J', 0.))
            if m[3] == '2':
                if region:
                    contours.append(ring)
                    ring = [new]
            elif m[3] == '1':
                pts = [new] if mode == 1 else arc(cur, new, off, mode == 2)
                if region:
                    ring += pts
                else:
                    line, w = [cur] + pts, tools[tool][2]
                    add((LineString(line) if math.dist(cur, new) > 1e-9 or mode > 1 else Point(cur)).buffer(w / 2, ARC), 'line', width=w, points=line)
            elif m[3] == '3':
                add(affinity.translate(tools[tool][0], *new), 'flash', points=[new], width=tools[tool][2])
            if m[3]:
                cur = new
    return out


def drills(path):
    """[(diameter, x, y)] of an Excellon file in mm; a slot counts with both ends."""
    size, tool, res = {}, None, []
    for ln in open(path):
        m = re.match(r'T(\d+)C([\d.]+)', ln)
        if m:
            size[m[1]] = float(m[2])
        elif re.fullmatch(r'T\d+\s*', ln):
            tool = ln.strip()[1:]
        else:
            res += [(size[tool], float(x), float(y)) for x, y in re.findall(r'X([-\d.]+)Y([-\d.]+)', ln)]
    return res
