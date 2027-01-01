"""Common artwork of the ACwing boards: typeface, tags, pin names, chevrons, logo, and a collision check for everything that is printed.

Rule of the module: an element is printed only where it is free. Elements are tried in the order in which the board script asks for them, may move to the nearest free place,
and are dropped and reported when there is none. All shapes are drawn as the reader sees them; the bottom is mirrored here.
"""
import math
import os
import re
import uuid

import numpy as np
import shapely
from shapely import affinity, prepared
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import substring, unary_union

from board import SIDES, Board

_HERE = os.path.dirname(os.path.abspath(__file__))
SPACE = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0a0aa')

# the family: one set of sizes for all boards, mm
PEN = .15                       # thinnest stroke
PIN, PIN_PEN = .8, .15          # pin and pad names
DATA, DATA_PEN = .85, .15       # data line under the title
TITLE, TITLE_PEN = 1.25, .2     # board name
TAG, NEG, NEG_PEN = 1.75, 1.25, .25     # name plate: height, open letters
TO_PAD, TO_EDGE, TO_PART, TO_DRILL, TO_INK = .15, .25, .1, .1, .15       # clearances of the ink
GOLD_IN, GOLD_VIA = .1, .1      # ground copper beyond a gold opening, opening to via ring
BAR = 1.0
WING = 1.0                      # winglet at the ends of the rim
CHEVRON = (1.5, .95, .42)       # half width, rise, thickness

# net that a name may stand for (names of the motor lines are the nets themselves)
NETS = {'phase A': r'M\dA$', 'phase C': r'M\dC$', 'GND': r'^/?GND$', '3V3': r'3V3', '5V': r'5V|VBUS', 'BAT': r'VBAT|BAT', 'NC': r'^unconnected', 'CUR': r'^CUR', 'TLM': r'^TLM', 'SDA': r'SDA', 'SCL': r'SCL', 'RX': r'RX', 'TX': r'TX',
        'DIO': r'^SWDIO$', 'CLK': r'^SWCLK$', 'RST': r'^(NRST|RESET_N)$', 'BLE DIO': r'^WB_SWDIO$', 'BLE CLK': r'^WB_SWCLK$', 'BLE RST': r'^WB_NRST$', 'PRG': r'^PRG$',
        'BAT+': r'^VBAT_IN$', 'BAT-': r'^GND$', '+': r'^VBAT_IN$', '-': r'^GND$', 'V10': r'^V10$', 'SWCLK of one ESC': r'^SWCLK\d$', 'SWDIO of one ESC': r'^SWDIO\d$', 'FC': r'^VBAT$', 'BUZ+': r'^\+5V$', 'BUZ-': r'^BUZZ_N$', 'ERR': r'FAULT', 'STAT': r'STAT', 'PWR': r'PWR', 'FIX': r'^LED_A$',
        '3V3 S': r'^3V3_S$', '3V3S': r'^3V3_S$', 'BUCK': r'^5V_BUCK$', 'VBAT': r'^VBAT$'}
NETS.update({n % k: '^%s%d$' % (w, k) for k in (1, 2, 3, 4) for n, w in (('SWCLK%d', 'SWCLK'), ('SWDIO%d', 'SWDIO'))})

GLYPH = {' ': '', '+': '03 43/25 21', '-': '03 33', '/': '00 36', '.': '00 00', '0': '10 01 05 16 36 45 41 30 10', '1': '15 26 20', '2': '05 16 36 45 44 00 40', '3': '05 16 36 45 44 33 42 41 30 10 01/13 33',
         '4': '16 02 42/30 34', '5': '46 06 04 34 43 41 30 10 01', '6': '45 36 16 05 01 10 30 41 42 33 03', '7': '06 46 10', '8': '10 01 02 13 04 05 16 36 45 44 33 42 41 30 10/13 33',
         '9': '01 10 30 41 45 36 16 05 04 13 43', 'A': '00 05 16 36 45 40/02 42', 'B': '00 06 36 45 44 33 42 41 30 00/03 33', 'C': '45 36 16 05 01 10 30 41', 'D': '00 06 36 45 41 30 00',
         'E': '40 00 06 46/03 33', 'F': '00 06 46/03 33', 'G': '45 36 16 05 01 10 30 41 43 23', 'H': '00 06/40 46/03 43', 'I': '00 06', 'J': '01 10 30 41 46', 'K': '00 06/46 13 40/03 13', 'L': '06 00 40',
         'M': '00 06 23 46 40', 'N': '00 06 40 46', 'O': '10 01 05 16 36 45 41 30 10', 'P': '00 06 36 45 44 33 03', 'Q': '10 01 05 16 36 45 41 30 10/22 40', 'R': '00 06 36 45 44 33 03/23 40',
         'S': '45 36 16 05 04 13 33 42 41 30 10 01', 'T': '06 46/26 20', 'U': '06 01 10 30 41 46', 'V': '06 20 46', 'W': '06 10 34 50 66', 'X': '00 46/06 40', 'Y': '06 23 46/23 20', 'Z': '06 46 00 40'}


def parts_of(g):
    return [p for p in getattr(g, 'geoms', [g]) if not p.is_empty and p.geom_type == 'Polygon']


# ------------------------------------------------------------------ shapes, centred on the origin, as the reader sees them
LEAST = {'letter': .8}         # smallest letter; a board may ask for more, see Art(letter=)


def word(s, h, pen, gap=.3, wide=1.0):
    """Word in the display letters: strokes on a 4 x 6 grid, corners cut at 45 degrees like the wordmark. h = height over the strokes, gap in units of h."""
    if h < LEAST['letter'] - 1e-6 or pen < PEN - 1e-6:
        raise ValueError('%s: letters %.2f mm with strokes of %.2f mm are below the limit of the board' % (s, h, pen))
    k, x, out = (h - pen) / 6, 0, []
    for c in s:
        st = [[(int(p[0]) * k * wide, int(p[1]) * k) for p in q.split()] for q in GLYPH[c].split('/')] if GLYPH[c] else []
        out += [affinity.translate(LineString(q) if q[0] != q[-1] or len(q) > 2 else Point(q[0]), x).buffer(pen / 2, cap_style='square', join_style='mitre', mitre_limit=1.6) for q in st]
        x += (max(p[0] for q in st for p in q) + pen if st else h * .22) + gap * h
    g = unary_union(out)
    a, b, c, d = g.bounds
    return affinity.translate(g, -(a + c) / 2, -h / 2)


def fit(s, h, pen, width):
    """Word that fills exactly the width by its letter spacing, or gets narrower letters when it is too long."""
    a, b = (word(s, h, pen, g).bounds for g in (.2, .4))
    a, b = a[2] - a[0], b[2] - b[0]
    if width >= a:
        return word(s, h, pen, .2 + .2 * (width - a) / (b - a) if b > a else .2)
    for i in range(1, 40):
        g = word(s, h, pen, .2, 1 - i * .01)
        if g.bounds[2] - g.bounds[0] <= width:
            return g
    raise ValueError((s, h, width))


def plate(w, h, cut=.45):
    """Name plate: 45 degree cut on two opposite corners."""
    return Polygon([(-w / 2, -h / 2), (w / 2 - cut, -h / 2), (w / 2, -h / 2 + cut), (w / 2, h / 2), (-w / 2 + cut, h / 2), (-w / 2, h / 2 - cut)])


def tag(s):
    """White plate with open letters."""
    g = word(s, NEG, NEG_PEN, .26)
    return plate(g.bounds[2] - g.bounds[0] + .8, TAG).difference(g)


def tag_small(s, wide=1.0, h=.95, pen=.18, high=1.25, end_=.38, gap=.27):
    """The same plate where there is no room for it: white letters between its two ends."""
    g = word(s, h, pen, .24, wide)
    w = g.bounds[2] - g.bounds[0] + 2 * (end_ + gap)
    return unary_union([g, plate(w, high, .35).difference(box(end_ - w / 2, -high, w / 2 - end_, high))])


def chevron(k=1.0):
    w, h, t = (x * k for x in CHEVRON)
    y = -(h + t) / 2
    return Polygon([(-w, y), (0, y + h), (w, y), (w, y + t), (0, y + h + t), (-w, y + t)])


_logo = {}


def logo(h, wordmark=True):
    """Company logo from logo_9mm.kicad_mod, scaled only. wordmark=False: the drone alone, for places too small for the letters."""
    if not _logo:
        t = open(os.path.join(_HERE, 'logo_9mm.kicad_mod')).read()
        _logo[0] = [Polygon([(float(x), -float(y)) for x, y in re.findall(r'\(xy ([-\d.]+) ([-\d.]+)\)', m[1])]) for m in re.finditer(r'\(fp_poly\s+\(pts(.*?)\)\s+\(stroke', t, re.S)]
    g = _logo[0]
    if not wordmark:
        low = min(p.bounds[1] for p in g)
        g = [p for p in g if p.bounds[1] > low + 2.0]
    g = unary_union([p.buffer(0) for p in g])
    a, b, c, d = g.bounds
    k = h / (d - b)
    return affinity.scale(affinity.translate(g, -(a + c) / 2, -(b + d) / 2), k, k, origin=(0, 0))


def swoosh(r, t, a0, a1, n=40):
    """Arc of a rotor round the origin, t wide in the middle, pointed ends that stay printable; degrees."""
    p = [(math.radians(a0 + (a1 - a0) * i / n), (PEN + (t - PEN) * math.sin(math.pi * i / n) ** .7) / 2) for i in range(n + 1)]
    return Polygon([((r + w) * math.cos(a), (r + w) * math.sin(a)) for a, w in p] + [((r - w) * math.cos(a), (r - w) * math.sin(a)) for a, w in reversed(p)])


def band(r, t, a0, a1, n=48):
    p = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return Polygon([((r + t / 2) * math.cos(a), (r + t / 2) * math.sin(a)) for a in p] + [((r - t / 2) * math.cos(a), (r - t / 2) * math.sin(a)) for a in reversed(p)])


# ------------------------------------------------------------------ the board with its free areas
class Art:
    def __init__(self, path, hidden=(), head=0, soft=(), capped=False, letter=.8):
        """hidden: areas (side, polygon) where ink would not be seen; head: radius of screw head, nut or grommet at the mounting holes.
        Options of the board house: capped = all vias are filled with resin and capped, ink may cross them where no other place is free (gold never); letter = smallest letter."""
        self.capped, self.crossed = capped, 0
        LEAST['letter'] = letter
        self.pin = max(PIN, letter)
        self.b = b = Board(path)
        self.soft = [v for v in b.vias if any(math.hypot(v[0] - x, v[1] - y) < .002 for x, y in soft)]     # stitching vias that may give way, see make_room.py
        b.vias = [v for v in b.vias if v not in self.soft]
        self.holes = [p.at for r, p in sorted(b.parts.items()) if re.match(r'H\d', r)]
        hidden = list(hidden) + [(s, Point(h).buffer(head)) for h in self.holes for s in SIDES if head]
        self.ink = {s: [] for s in SIDES}
        self.gold = {s: [] for s in SIDES}
        self.dropped, self.log, self.named, self.wide = [], [], set(), {}
        self.cards, self.pin1 = [], []
        self.meta, self.names, self.arrows = {}, [], []      # what the printed names stand for, see check_names
        drills = [(u, v, d) for u, v, _, d, _ in b.vias] + [(*q.at, q.drill) for p in b.parts.values() for q in p.pads if q.drill]
        self.drill = unary_union([Point(u, v).buffer(d / 2) for u, v, d in drills])
        self.holes_open = unary_union([Point(u, v).buffer(d / 2) for u, v, d in drills if d > .4]) if capped else self.drill        # what ink must keep off
        self.points = np.array([(u, v) for u, v, d in drills if d <= .4]).reshape(-1, 2)
        self.radius = np.array([d / 2 for u, v, d in drills if d <= .4])
        self.reach = max([d / 2 for _, _, d in drills if d <= .4], default=.1) + TO_DRILL
        rings = unary_union([Point(u, v).buffer(d / 2) for u, v, d, _, _ in b.vias])
        self.block, self.solid, self.stay, self.open = {}, {}, {}, {}
        for s in SIDES:
            self.open[s] = unary_union([q.open[s] for p in b.parts.values() for q in p.pads if s in q.open])
            bodies = [p.body for p in b.parts.values() if p.side == s and p.ref[0] != 'H' and p.ref[:3] != 'FID' and p.ref[:2] != 'TP'] + [g for t, g in hidden if t == s]
            hard = [self.open[s].buffer(TO_PAD, quad_segs=8), unary_union([Point(u, v).buffer(d / 2 + TO_PAD) for u, v, d in drills if d > .4]), b.outline.buffer(60).difference(b.outline.buffer(-TO_EDGE))]
            self.solid[s] = unary_union(hard + [g.buffer(TO_PART, join_style='mitre') for g in bodies])
            self.block[s] = unary_union([self.solid[s], self.drill.buffer(TO_DRILL, quad_segs=6)])
            ground = b.ground[s].buffer(-GOLD_IN)
            foreign = unary_union([g for n, g in b.tracks[s] if n.lstrip('/') != 'GND'])
            self.stay[s] = ground.difference(unary_union([rings.buffer(GOLD_VIA), foreign.buffer(GOLD_IN), self.block[s]]))
        for s in SIDES:
            shapely.prepare(self.solid[s])
        self._taken()

    def _taken(self):
        self.used = {s: unary_union(self.ink[s] + self.gold[s]) for s in SIDES}
        self.test = {s: prepared.prep(self.block[s]) for s in SIDES}
        self.near = {s: prepared.prep(self.solid[s]) for s in SIDES}

    def put(self, g, u, v, rot=0, side='F'):
        g = affinity.rotate(g, rot, origin=(0, 0))
        return affinity.translate(affinity.scale(g, -1, 1, origin=(0, 0)) if side == 'B' else g, u, v)

    def free(self, g, side, gold=False, space=TO_INK):
        if gold and not self.stay[side].covers(g):
            return False
        return not (self.near if self.capped and not gold else self.test)[side].intersects(g) and (self.used[side].is_empty or g.distance(self.used[side]) >= space)

    def add(self, g, side='F', gold=False):
        (self.gold if gold else self.ink)[side].append(g)
        self.used[side] = unary_union([self.used[side], g])
        return g

    def place(self, g, u, v, rot, side):
        """Prints shape g and notes the names in it for check_names."""
        if id(g) in self.meta:
            _, kind, refs, items, arrow = self.meta[id(g)]
            at = [self.put(Point(q), u, v, rot, side) for *_, q in items]
            tip = self.put(Point(arrow), u, v, rot, side) if arrow else None
            self.names.append((kind, side, refs, [(num, n, (q.x, q.y)) for (num, n, _), q in zip(items, at)], (tip.x, tip.y) if tip else None))
        return self.add(self.put(g, u, v, rot, side), side)

    def attempt(self, tries):
        """Runs functions until one returns something; what a failed one has printed is taken back."""
        for f in tries:
            old = ({s: list(g) for s, g in self.ink.items()}, dict(self.used), list(self.names), list(self.log), list(self.dropped))
            if f():
                return True
            self.ink, self.used, self.names, self.log, self.dropped = old
        return False

    def seen(self, q, side):
        """Board point as the reader of that side sees it."""
        return (-q[0] if side == 'B' else q[0], q[1])

    def pin_order(self, ref, names, side):
        """Pin numbers as they stand on the board for the reader: left to right, or top to bottom. Second value: True when the row is horizontal."""
        q = {p.num: self.seen(p.at, side) for p in self.b.parts[ref].pads if p.num in names and p.copper}
        flat = max(x for x, _ in q.values()) - min(x for x, _ in q.values()) > max(y for _, y in q.values()) - min(y for _, y in q.values())
        return sorted(q, key=lambda k: q[k][0] if flat else -q[k][1]), flat

    def pin_list(self, refs, names, side, count=4, wide=.9, gap=.4, plate_=None):
        """Pin list in the order of the pads on the board as seen from the printed side: a horizontal connector in lines of count names from left to right,
        a vertical one always in one column from top to bottom. The triangle stands outside, next to pin 1. plate_: name plate above the list."""
        order, flat = self.pin_order(refs[0], names, side)
        count = min(count, len(order)) if flat else 1
        g = {k: word(names[k], self.pin, PIN_PEN, .2, wide) for k in order}
        x, out, at = 0, [], {}
        for c in range(count):
            col = order[c::count]
            w = max(g[k].bounds[2] - g[k].bounds[0] for k in col)
            for i, k in enumerate(col):
                at[k] = (x + (g[k].bounds[2] - g[k].bounds[0]) / 2, -i * (self.pin + .3))
                out.append(affinity.translate(g[k], *at[k]))
            x += w + gap
        one = affinity.translate(g['1'], *at['1']).bounds
        left = order.index('1') % count == 0
        arrow = (one[0] - .45 if left else one[2] + .45, at['1'][1])
        out.append(affinity.translate(mark1() if left else affinity.scale(mark1(), -1, 1, origin=(0, 0)), *arrow))
        body = unary_union(out)
        if plate_ is not None:
            a, b, c, d = body.bounds
            body = unary_union([body, affinity.translate(plate_, (a + c) / 2 - (plate_.bounds[0] + plate_.bounds[2]) / 2, d + .3 - plate_.bounds[1])])
        a, b, c, d = body.bounds
        mx, my = (a + c) / 2, (b + d) / 2
        body = affinity.translate(body, -mx, -my)
        self.meta[id(body)] = (body, 'list', tuple(refs), [(k, names[k], (at[k][0] - mx, at[k][1] - my)) for k in order], (arrow[0] - mx, arrow[1] - my))
        return body

    def spots(self, g, side, places, space=TO_INK, vias=True, every=False):
        """The first of the places (u, v, rot) where shape g is free. Its box stays off pads, parts and other ink; drills are avoided by the strokes (vias=True) or by the box. every: list of all free places."""
        good = []
        x0, y0, x1, y1 = g.bounds
        f = -1 if side == 'B' else 1
        places = np.array(places, float).reshape(-1, 3)
        found = []
        for rot in dict.fromkeys(places[:, 2]):
            idx = np.nonzero(places[:, 2] == rot)[0]
            h = affinity.rotate(box(x0, y0, x1, y1), rot, origin=(0, 0)).bounds
            u, v = places[idx, 0], places[idx, 1]
            q = shapely.box(u + min(f * h[0], f * h[2]), v + h[1], u + max(f * h[0], f * h[2]), v + h[3])
            ok = ~shapely.intersects(self.solid[side], q)
            if not self.used[side].is_empty:
                ok[ok] = shapely.distance(self.used[side], q[ok]) >= space
            found += [(i, rot) for i in idx[ok]]
        far = self.reach + max(abs(x0), abs(x1)) + max(abs(y0), abs(y1))
        if not found:
            return good if every else None
        bodies = []
        for r in (np.unique(self.radius) if vias is not None else ()):      # one grown shape per drill size
            key = (id(g), vias, float(r))
            if key not in self.wide:
                self.wide[key] = (g, (g if vias else box(x0, y0, x1, y1)).buffer(r + TO_DRILL, quad_segs=6))     # g is kept so that its id stays unique
                shapely.prepare(self.wide[key][1])
            bodies.append((self.points[self.radius == r], self.wide[key][1]))
        for i, rot in sorted(found):
            c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
            for points, body in (bodies if vias is not None else ()):       # None: vias are capped, ink crosses them
                d = points - places[i, :2]
                d = d[(abs(d[:, 0]) < far) & (abs(d[:, 1]) < far)] * (f, 1)
                if shapely.contains_xy(body, d[:, 0] * c + d[:, 1] * s, d[:, 1] * c - d[:, 0] * s).any():
                    break
            else:
                if not every:
                    return int(i)
                good.append(int(i))
        return good if every else None

    def clear(self, g, side, u, v, rot, space, vias):
        return self.spots(g, side, [(u, v, rot)], space, vias) is not None

    def seek(self, name, choices, at, side='F', far=0, step=.1, rots=(0,), axis=None, space=TO_INK, vias=True, quiet=False, ok=None):
        """First free place wins. choices: shapes in order of preference; at: wanted places; far: how much it may move (axis 'u' or 'v' limits the direction)."""
        n = int(far / step + .5)
        moves = sorted(((i * step, j * step) for i in (range(-n, n + 1) if axis != 'v' else (0,)) for j in (range(-n, n + 1) if axis != 'u' else (0,)) if math.hypot(i, j) <= n), key=lambda m: (round(math.hypot(*m), 3), m))
        places = [(u + du, v + dv, r) for du, dv in moves for u, v in at for r in rots]
        for g in choices:
            if ok:
                places = [q for q in places if ok(self.put(box(*g.bounds), *q, side))]
            for over in ((False, True) if vias else (False,)) + ((None,) if self.capped else ()):
                i = self.spots(g, side, places, space, over) if places else None
                if i is not None:
                    u, v, r = places[i]
                    self.log.append((name, side, u, v, min(math.hypot(u - a, v - b) for a, b in at)))
                    return self.place(g, u, v, r, side)
        if not quiet:
            self.dropped.append((side, name))
        return None

    # -------------------------------------------------------------- pin names, pad names, marks
    def pins(self, ref, names, side=None, far=.7, quiet=False, least=.72):
        """Name beside every pin, away from the body, all starting on one line. All of them or none."""
        p = self.b.parts[ref]
        side = side or p.side
        pads = [(q, names[q.num]) for q in p.pads if q.num in names and q.copper]
        c = p.body.centroid
        mu, mv = (sum(q.at[i] for q, _ in pads) / len(pads) for i in (0, 1))
        flat = abs(pads[0][0].at[0] - pads[-1][0].at[0]) > abs(pads[0][0].at[1] - pads[-1][0].at[1])
        du, dv = (0, math.copysign(1, mv - c.y)) if flat else (math.copysign(1, mu - c.x), 0)
        for wide in [w for w in (1, .9, .8, .72) if w >= least]:
            g = [word(n, self.pin, PIN_PEN, .2, wide) for _, n in pads]
            for i, side_step in ((i, k * .05) for i in range(int(far / .05) + 1) for k in (0, 1, -1, 2, -2, 3, -3, 4, -4)):
                o = TO_PAD + .06 + i * .05
                spot = []
                for (q, n), w in zip(pads, g):
                    x0, y0, x1, y1 = q.area.bounds
                    l = (w.bounds[2] - w.bounds[0]) / 2
                    spot.append((w, q.at[0] + side_step if flat else (x1 + o + l if du > 0 else x0 - o - l), (y1 + o + l if dv > 0 else y0 - o - l) if flat else q.at[1] + side_step))
                r = 90 if flat else 0
                if all(self.clear(w, side, u, v, r, .1, True) for w, u, v in spot):
                    for w, u, v in spot:
                        self.add(self.put(w, u, v, r, side), side)
                    self.named.add(ref)
                    self.names.append(('pins', side, (ref,), [(q.num, n, (u, v)) for (q, n), (_, u, v) in zip(pads, spot)], None))
                    return unary_union([self.put(box(*w.bounds), u, v, r, side) for w, u, v in spot])
        if not quiet:
            self.dropped.append((side, 'pin names ' + ref))
        return None

    def card(self, ref, name, names, counts, at, side='F', far=3, step=.1, plates=None):
        """Connector card: name plate with the pin list under it, for connectors with parts too close to the pins. names: pin number -> name; counts: names per line, in order of preference.
        Without room for the card: the plate alone near the connector."""
        plates = plates or [tag_small(name), tag_small(name, .85)]
        g = [self.pin_list((ref,), names, side, n, w, k, p) for n in counts for p in plates for w, k in ((.9, .5), (.9, .4), (.9, .6), (.9, .7), (.82, .4), (.82, .5), (.82, .6), (.82, .7), (.75, .4), (.75, .5), (.75, .6), (.72, .7), (.72, .8))]
        if self.seek('card ' + name, g, at, side, far, step, quiet=True) is None:
            self.dropped.append((side, 'pin list of ' + name))
            self.seek('plate ' + name, plates, at, side, far, step)

    def pad_name(self, ref, *names, far=.8, side=None, prefer='SNEW', wides=(1, .85, .72), space=TO_INK, quiet=False, rots=(0,), net=None):
        """Name at a test or solder pad: below, above, beside; shorter variants last."""
        p = self.b.parts[ref]
        side = side or p.side
        pad = next(q for q in p.pads if q.copper and q.num)             # not a paste opening
        x0, y0, x1, y1 = pad.area.bounds
        u, v = p.at
        others = unary_union([q.area for r, o in self.b.parts.items() if r != ref and r[:2] == 'TP' for q in o.pads if side in q.copper])
        own = pad.area

        def mine(z):                                    # a name between two pads must be clearly nearer to its own
            return others.is_empty or z.distance(own) + .15 < z.distance(others)
        for n in names:
            for wide in wides:
                g = lines([word(x, self.pin, PIN_PEN, .2, wide) for x in n.split('|')], .25)
                self.meta[id(g)] = (g, 'pad', (ref,), [(pad.num, net or n.replace('|', ' '), (0, 0))], None)
                l, h = (g.bounds[2] - g.bounds[0]) / 2 + TO_PAD + .12, (g.bounds[3] - g.bounds[1]) / 2 + TO_PAD + .12
                at = {'S': (u, y0 - h), 'N': (u, y1 + h), 'E': (x1 + l, v), 'W': (x0 - l, v)}
                for reach in (0, far):
                    if self.seek('name ' + ref, [g], [at[k] for k in prefer], side, reach, space=space, quiet=True, ok=mine, rots=rots):
                        return n
        if not quiet:
            self.dropped.append((side, 'name %s (%s)' % (ref, names[0])))
        return None

    def pad_row(self, names, side, prefer='SN', far=1.2, apart=.36, more=0):
        """Names of a straight row of pads, all on one line. more: extra distance from the pads."""
        pads = [(unary_union([q.area for q in self.b.parts[r].pads]).bounds, n, r) for r, n in names]
        mid = sum(q[0] + q[2] for q, *_ in pads) / len(pads)
        pads.sort(key=lambda x: abs(x[0][0] + x[0][2] - mid))      # from the middle outwards, so that the outer names can give way
        for wide in (1, .9, .8, .7, .62):
            g = [word(n, self.pin, PIN_PEN, .2, wide) for _, n, _ in pads]
            for i in range(int(far / .05) + 1):
                for k in prefer:
                    n = 1 if k == 'N' else -1
                    spot = []
                    for (q, *_), w in zip(pads, g):              # a name may slip sideways by 0.4 mm
                        v = (q[3] if n > 0 else q[1]) + n * (self.pin / 2 + TO_PAD + .12 + more + i * .05)
                        for m in [k * .05 * f for k in range(9) for f in (1, -1)]:
                            z = self.put(box(*w.bounds), (q[0] + q[2]) / 2 + m, v, 0, side)
                            if self.clear(w, side, (q[0] + q[2]) / 2 + m, v, 0, .1, True) and all(z.distance(x[1]) >= apart for x in spot):
                                spot.append((self.put(w, (q[0] + q[2]) / 2 + m, v, 0, side), z))
                                break
                        else:
                            break
                    if len(spot) == len(pads):
                        for (w, z), (_, n, r) in zip(spot, pads):
                            self.add(w, side)
                            self.names.append(('pad', side, (r,), [([q.num for q in self.b.parts[r].pads if q.copper and q.num][-1], n, (z.centroid.x, z.centroid.y))], None))
                        return True
        self.dropped.append((side, 'row of pad names ' + names[0][0]))
        return False

    def marks(self, skip=()):
        """Pin 1: one small triangle that points at the pad. Diodes and LEDs: bar at the cathode (pad 1)."""
        for ref, p in sorted(self.b.parts.items()):
            pads = [q for q in p.pads if q.copper and q.num]
            one = [q for q in pads if q.num == '1']
            if ref in skip or ref in self.named or not one:
                continue
            q, s = one[0], p.side
            x0, y0, x1, y1 = q.area.bounds
            u, v = q.at
            c = p.body.centroid
            if re.match(r'(D|LED)\d', ref) and len(pads) == 2:
                o = [k for k in pads if k is not q][0]
                flat = abs(o.at[0] - u) > abs(o.at[1] - v)
                n = math.copysign(1, u - o.at[0]) if flat else math.copysign(1, v - o.at[1])
                for d in (TO_PAD + .14, TO_PAD + .24):
                    g = box((x1 if n > 0 else x0) + n * d - .1, y0, (x1 if n > 0 else x0) + n * d + .1, y1) if flat else box(x0, (y1 if n > 0 else y0) + n * d - .1, x1, (y1 if n > 0 else y0) + n * d + .1)
                    if self.shape('cathode', g, s, quiet=True, space=.1):
                        break
                else:
                    self.dropped.append((s, 'cathode bar ' + ref))
            elif ref[0] in 'UJ' and len({k.num for k in pads}) >= 5 or (ref[0] == 'J' and len(pads) > 3):
                t = Polygon([(-.35, -.25), (.35, -.25), (0, .3)])              # points up
                e = TO_PAD + .34
                out = []
                for d in (0, .1, .2, .3, .45, .6, .75):
                    out += [(u, y0 - e - d, 0), (u, y1 + e + d, 180), (x0 - e - d, v, -90), (x1 + e + d, v, 90)]
                far = max(math.hypot(a - c.x, b - c.y) for a, b, _ in out)
                out.sort(key=lambda m: (round(max(abs(m[0] - u) - (x1 - x0) / 2, abs(m[1] - v) - (y1 - y0) / 2), 2), -math.hypot(m[0] - c.x, m[1] - c.y)))
                for a, b, r, k in [(*m, k) for k in (1, .8) for m in out]:
                    g = affinity.translate(affinity.rotate(affinity.scale(mark1(), k, k, origin=(0, 0)), r + 90, origin=(0, 0)), a, b)
                    c1 = g.centroid
                    if any(k.area.distance(c1) < q.area.distance(c1) + .08 for k in pads if k.num != '1'):
                        continue                        # would point at a neighbour as well
                    if self.shape('pin 1', g, s, quiet=True, space=.1):
                        self.arrows.append((ref, s, (g.centroid.x, g.centroid.y)))
                        break
                else:
                    self.dropped.append((s, 'pin 1 mark ' + ref))

    # -------------------------------------------------------------- brand
    def front(self, at, side='F', small=(), corners=None, same=False):
        """Flight direction: two chevrons on the axis, pointing to the front. Without room for them a strip of small ones on the axis (small: places), or one in each front corner (corners: u, v)."""
        def strip(n, k, d):
            return unary_union([affinity.translate(chevron(k), 0, (i - (n - 1) / 2) * d) for i in range(n)])
        if same:                                        # a pair in the front corners, equal on both sides of the board
            moves = sorted(((i * .1, j * .1) for i in range(-25, 26) for j in range(-25, 26)), key=lambda m: math.hypot(*m))
            for k in (1, .9, .8):
                p = strip(2, k, k)
                for du, dv in moves:
                    q = [(s, m * (corners[0] + du), corners[1] + dv) for s in SIDES for m in (-1, 1)]
                    if all(self.clear(p, s, u, v, 0, TO_INK, True) for s, u, v in q):
                        self.log.append(('flight direction', 'F+B', abs(q[0][1]), q[0][2], math.hypot(du, dv)))
                        return [self.add(self.put(p, u, v, 0, s), s) for s, u, v in q]
            self.dropped.append(('F+B', 'flight direction'))
            return None
        g = self.seek('flight direction', [strip(2, 1, 1), strip(2, .85, .85)], [(0, v) for v in at], side, 1.5, .05, axis='v', quiet=True) if at else None
        if g is None and small:
            g = self.seek('flight direction', [strip(3, .42, .62), strip(2, .42, .62), strip(3, .36, .55), strip(2, .36, .55)], [(0, v) for v in small], side, 1.5, .05, axis='v', quiet=True)
        if g is None and corners:
            g = self.twins('flight direction', [strip(2, 1, 1), strip(2, .8, .8), strip(1, 1, 1)], corners, side, 2.5)
        elif g is None:
            self.dropped.append((side, 'flight direction'))
        return g

    def pair(self, name, g, at, name2, choices, at2, side='F', far=1.5, step=.05, space=.3):
        """Two pieces that only make sense together: every free place of the first is tried until the second fits too."""
        n = int(far / step + .5)
        moves = sorted(((i * step, j * step) for i in range(-n, n + 1) for j in range(-n, n + 1)), key=lambda m: (round(math.hypot(*m), 3), m))
        left = moves
        while left:
            i = self.spots(g, side, [(at[0] + x, at[1] + y, 0) for x, y in left])
            if i is None:
                return None
            u, v = at[0] + left[i][0], at[1] + left[i][1]
            near = self.put(box(*g.bounds), u, v, 0, side)
            for h in choices:
                p = [(at2[0] + x, at2[1] + y, 0) for x, y in moves]
                p = [q for q in p if self.put(box(*h.bounds), *q, side).distance(near) >= space]
                k = self.spots(h, side, p) if p else None
                if k is not None:
                    self.log += [(name, side, u, v, math.hypot(u - at[0], v - at[1])), (name2, side, *p[k][:2], math.hypot(p[k][0] - at2[0], p[k][1] - at2[1]))]
                    return [self.place(g, u, v, 0, side), self.place(h, *p[k], side)]
            left = [m for m in left[i + 1:] if math.hypot(m[0] + at[0] - u, m[1] + at[1] - v) > .12]
        return None

    def twins(self, name, choices, at, side='F', far=2, step=.1, quiet=False, loose=False):
        """The same shape, or a pair (left, right), at equal places left and right of the axis, only when both have room. loose: each takes the free place that is nearest to the wanted one."""
        n = int(far / step + .5)
        u, v = at
        moves = sorted(((i * step, j * step) for i in range(-n, n + 1) for j in range(-n, n + 1)), key=lambda m: (round(math.hypot(*m), 3), m))
        for g in choices:
            g = g if isinstance(g, tuple) else (g, g)
            hit = None
            if loose:
                k = [self.spots(q, side, [(s * (u + d), v + y, 0) for d, y in moves]) for q, s in zip(g, (-1, 1))]
                if None not in k:
                    hit = [(q, s * (u + moves[i][0]), v + moves[i][1]) for q, s, i in zip(g, (-1, 1), k)]
            else:
                left = moves
                while left and hit is None:
                    i = self.spots(g[0], side, [(-(u + d), v + y, 0) for d, y in left])
                    if i is None:
                        break
                    if self.spots(g[1], side, [(u + left[i][0], v + left[i][1], 0)]) is not None:
                        hit = [(q, s * (u + left[i][0]), v + left[i][1]) for q, s in zip(g, (-1, 1))]
                    left = left[i + 1:]
            if hit:
                self.log += [(name, side, x, y, math.hypot(abs(x) - u, y - v)) for _, x, y in hit]
                return [self.place(q, x, y, 0, side) for q, x, y in hit]
        if not quiet:
            self.dropped.append((side, name))
        return None

    def name(self, title, data, side, at, h=7.0, far=4, least=5.4, step=.1, text=None):
        """Logo with board name and data line, all on one axis. The gap below the logo and the width of the lines may give way to vias; without room for that, both look for their own places."""
        n = int(far / step + .5)
        w = [max(x.bounds[2] - x.bounds[0] for x in (word(title, TITLE, TITLE_PEN, .24), word(data, DATA, DATA_PEN, .22))) * k for k in (1, 1.04, 1.08, .96, 1.12, 1.16, 1.2)]
        text = text or [lockup(title, data, 0, x) for x in w]
        for i in range(int((h - least) / .2 + 1.5)):
            g = logo(h - i * .2)
            for u, v0 in at:
                for j in sorted(range(-n, n + 1), key=abs):
                    v = v0 + j * step
                    if not self.clear(g, side, u, v, 0, TO_INK, True):
                        continue
                    for gap in (.9, 1, 1.1, 1.2, .8, 1.3, 1.4, 1.5, 1.6, .7, 1.7, 1.8, 1.9, 2, 2.1):
                        for x in text:
                            z = v + g.bounds[1] - gap - x.bounds[3]
                            if self.clear(x, side, u, z, 0, TO_INK, True):
                                self.log.append(('logo %.1f mm with name' % (h - i * .2), side, u, v, abs(j * step)))
                                self.add(self.put(x, u, z, 0, side), side)
                                return self.add(self.put(g, u, v, 0, side), side)
        self.dropped.append((side, 'logo and name as one block'))
        if self.seek('board name', text, at, side, far * 3, .1, axis='v'):
            self.seek('logo', [logo(h - i * .2) for i in range(int((h - least) / .2 + 1.5))], at, side, far * 3, .1, axis='v')

    def sign(self, side, at, h=6.0, far=6, least=5.4, step=.1):
        """Logo alone, the largest that finds room."""
        return self.seek('logo', [logo(h - i * .1) for i in range(int((h - least) / .1 + 1.5))], at, side, far, step)

    # -------------------------------------------------------------- decoration: in equal pairs or not at all
    def keep_edge(self, width=.8, area=None):
        """Keeps names and logo off the strip along the board edge that belongs to the rim. Call it first."""
        ring = self.b.outline.buffer(60).difference(self.b.outline.buffer(-width))
        ring = ring if area is None else ring.intersection(area)
        for s in SIDES:
            self.solid[s] = unary_union([self.solid[s], ring])
            shapely.prepare(self.solid[s])
            self.near[s] = prepared.prep(self.solid[s])

    def keep_holes(self, radius=4.15, gap=(113, 147)):
        """Keeps names and logos off the ring round the mounting holes that belongs to the rotors; gap: sector between the blades (and its mirror image) that stays open for them."""
        def wedge(a0, a1):
            return Polygon([(0, 0)] + [(9 * math.cos(math.radians(a)), 9 * math.sin(math.radians(a))) for a in np.linspace(a0, a1, 9)])
        g = Point(0, 0).buffer(radius).difference(unary_union([wedge(*gap), wedge(450 - gap[1], 450 - gap[0])]))
        ring = unary_union([affinity.translate(affinity.scale(g, math.copysign(1, h[0]), math.copysign(1, h[1]), origin=(0, 0)), *h) for h in self.holes])
        for s in SIDES:
            self.solid[s] = unary_union([self.solid[s], ring])
            shapely.prepare(self.solid[s])
            self.near[s] = prepared.prep(self.solid[s])

    def closed(self, side, gold=False):
        """What decoration must keep off, made symmetric to the axis."""
        g = unary_union([self.block[side], self.used[side].buffer(.3, quad_segs=2)])
        if gold:
            g = unary_union([g, self.b.outline.buffer(5).difference(self.stay[side])])
        g = g.buffer(.012, quad_segs=2).simplify(.008)
        return unary_union([g, affinity.scale(g, -1, 1, origin=(0, 0))])

    def rotors(self, r=4.9, slack=.6, t=.5, sides=SIDES, outside=60, inside=(12, 82)):
        """The four rotors of the logo at board scale: round every mounting hole three white arcs, one outside and two inside.
        The outer one is placed by the stricter rules of bare copper (on the ground pour, no via): so it stays where it was when it was gold (until 2027-01-01).
        An arc takes the longest free stretch and always ends in a point; the radius is common to the board side and gives way by slack to pass the vias."""
        for s in sides:
            stop = {k: prepared.prep(self.closed(s, k)) for k in (False, True)}
            right = [h for h in self.holes if h[0] > 0]

            def stretch(h, rad, a0, a1, gold):
                step, best, run = 3, None, None
                for a in range(int(a0), int(a1) + 1, step):
                    p = affinity.translate(band(rad, t, a - step / 2, a + step / 2, 2), *h)
                    if stop[gold].intersects(p):
                        run = None
                        continue
                    run = (run[0], a) if run else (a, a)
                    if best is None or run[1] - run[0] > best[1] - best[0]:
                        best = run
                return best if best and math.radians(best[1] - best[0]) * rad > 2.6 else None

            def plan(rad):
                out = []
                for h in right:
                    q = math.degrees(math.atan2(h[1], h[0])) if abs(h[1]) > 1 else 0
                    for a0, a1, gold in ((q - outside, q + outside, True), (q + 180 + inside[0], q + 180 + inside[1], False), (q + 180 - inside[1], q + 180 - inside[0], False)):
                        x = stretch(h, rad, a0, a1, gold)
                        if x:
                            out.append((h, x, gold))
                return out
            radii = sorted((r + i * .1 for i in range(-int(slack * 10 + .5), int(slack * 10 + .5) + 1)), key=lambda x: abs(x - r))
            plans = [(rad, plan(rad)) for rad in radii]
            rad, best = max(plans, key=lambda x: round(sum(a[1] - a[0] for _, a, _ in x[1]) / 12))
            if len(best) < 1.5 * len(right):              # a few lonely arcs look like a mistake
                self.dropped.append((s, 'rotors'))
                continue
            for h, (a0, a1), gold in best:
                g = affinity.translate(swoosh(rad, t, a0, a1), *h)
                for m in (g, affinity.scale(g, -1, 1, origin=(0, 0))):
                    self.add(m, s)
            self.log.append(('rotors, radius %.1f mm, %d arcs of %d' % (rad, 2 * len(best), 6 * len(right)), s, 0, 0, 0))

    def name_cards(self, places, sizes, gap=.5, side_edge=.66, step=.05, pairs=()):
        """Connector names, all by one rule: a horizontal card of one common size at the outer short end of the connector (the end that faces away from its neighbour), gap mm beside it,
        on the axis of the connector body, as far as the board edge allows. places: reference -> (name, end), end 'left', 'right', 'front', 'rear' as seen from the top.
        A card without room there goes on in the same direction or a little sideways; every deviation is reported.
        pairs: (reference, reference) left and right of the board axis, placed as exact mirror images."""
        def spot(ref, name, end_, size):
            p = self.b.parts[ref]
            x0, y0, x1, y1 = unary_union([q.area for q in p.pads if q.copper] + [p.body]).bounds
            c = p.body.centroid
            g = tag_small(name, **size)
            w, h = g.bounds[2], g.bounds[3]
            lim = self.b.w / 2 - side_edge - w
            if end_ in ('left', 'right'):
                f = 1 if end_ == 'right' else -1
                return g, p.side, (f * w + (x1 if f > 0 else x0) + f * gap, c.y), (f, 0, 1)
            f = 1 if end_ == 'front' else -1
            return g, p.side, (max(-lim, min(lim, c.x)), (y1 if f > 0 else y0) + f * (gap + h)), (0, f, math.copysign(1, c.x))
        way = sorted(((a, b) for a in range(41) for b in range(-26, 27)), key=lambda q: (abs(q[1]) * 2.5 + q[0], abs(q[1]), q[1]))
        miss = None
        for size in sizes:
            old, log, miss = ({s: list(g) for s, g in self.ink.items()}, dict(self.used)), [], None
            seconds = {b: a for a, b in pairs}
            for ref in [r for r in places if r not in seconds]:
                group = [ref] + [b for b, a in seconds.items() if a == ref]
                able = None
                for r in group:
                    name, end_ = places[r]
                    g, s, (u, v), d = spot(r, name, end_, size)
                    body = plate(2 * g.bounds[2], 2 * g.bounds[3], .35)                  # the real outline with its cut corners, not its box
                    m = [(u + (d[0] * a + abs(d[1]) * d[2] * b) * step, v + (d[1] * a + abs(d[0]) * b) * step, 0) for a, b in way]
                    good = {k for k, q in enumerate(m) if abs(q[0]) <= self.b.w / 2 - side_edge - g.bounds[2] + .001 and self.near[s].disjoint(self.put(body, *q, s))
                            and (self.used[s].is_empty or self.put(body, *q, s).distance(self.used[s]) >= .2) and self.put(g, *q, s).distance(self.drill) >= TO_DRILL}
                    able = good if able is None else able & good
                if not able:
                    miss = places[ref][0]
                    break
                i = min(able)
                for r in group:
                    name, end_ = places[r]
                    g, s, (u, v), d = spot(r, name, end_, size)
                    a, b = way[i]
                    q = (u + (d[0] * a + abs(d[1]) * d[2] * b) * step, v + (d[1] * a + abs(d[0]) * b) * step, 0)
                    self.add(self.put(g, *q, s), s)
                    log.append((name, s, *q[:2], gap + a * step, b * step))
            if miss is None:
                self.cards = log
                self.log.append(('cards %s' % size, 'F+B', 0, 0, 0))
                return size
            self.ink, self.used = old
        self.dropped.append(('F+B', 'connector cards, no room for ' + miss))
        return None

    def pin_one(self, refs, k=1.15, apart=.6, off=.3):
        """Pin 1 of a connector, one standard for all boards: triangle beside pin 1 at the end of the row, pointing along the row at the pad, apart mm from it, off mm from the pad centre
        away from the body. Another place only when this one is blocked; that is reported."""
        for ref in refs:
            p = self.b.parts[ref]
            s = p.side
            q = {x.num: x for x in p.pads if x.copper and x.num.isdigit()}
            one, two, c = q['1'], q['2'], p.body.centroid
            dx, dy = one.at[0] - two.at[0], one.at[1] - two.at[1]
            flat = abs(dx) > abs(dy)
            f = math.copysign(1, dx if flat else dy)
            x0, y0, x1, y1 = one.area.bounds
            g = affinity.scale(mark1(), 1, 1, origin=(0, 0))
            g = affinity.rotate(g, (180 if f > 0 else 0) if flat else (-90 if f > 0 else 90), origin=(0, 0))
            tries = sorted(((a, o) for a in np.arange(.2, 1.3, .05) for o in np.arange(-.6, .85, .05)), key=lambda m: abs(m[0] - apart) + abs(m[1] - off))
            for a, o, c1 in [(apart, off, k)] + [(*q, k) for q in tries] + [(*q, .85) for q in tries]:
                if flat:
                    z = affinity.translate(affinity.scale(g, c1, c1, origin=(0, 0)), (x1 if f > 0 else x0) + f * (a + .25 * c1), one.at[1] + math.copysign(1, one.at[1] - c.y) * o)
                else:
                    z = affinity.translate(affinity.scale(g, c1, c1, origin=(0, 0)), one.at[0] + math.copysign(1, one.at[0] - c.x) * o, (y1 if f > 0 else y0) + f * (a + .25 * c1))
                if self.free(z, s, space=.12):
                    self.add(z, s)
                    self.arrows.append((ref, s, (z.centroid.x, z.centroid.y)))
                    self.named.add(ref)
                    self.pin1.append((ref, 'standard' if (a, o, c1) == (apart, off, k) else 'moved to %.2f / %.2f mm%s' % (a, o, '' if c1 == k else ', smaller')))
                    break
            else:
                self.dropped.append((s, 'pin 1 mark ' + ref))

    def blades(self, radii=(3.95, 3.9, 3.85, 3.8, 3.75, 3.74), pens=(.42, .4, .38, .36), inside=(181, 269), longest=(52, 34), least=(22, 20), inner=3.54, sides=SIDES):
        """The rotors of the family for boards without room round the holes: one blade outside, two inside, the same at every hole, mirrored from corner to corner, close to the grommet.
        All white; the outer one is placed by the rules of bare copper where they can be met, as it was gold until 2027-01-01. Lengths are common to the board: the longest that every hole carries."""
        def make(rad, a, half, h):
            return affinity.translate(affinity.scale(swoosh(rad, t, a - half, a + half), math.copysign(1, h[0]), math.copysign(1, h[1]), origin=(0, 0)), *h)

        def fits(rad, a, half, s, gold):
            g = [make(rad, a, half, h) for h in self.holes]
            return all((not gold or self.stay[s].covers(x)) and not (self.near if self.capped and not gold else self.test)[s].intersects(x) and (self.used[s].is_empty or x.distance(self.used[s]) >= .2) for x in g)
        best = None
        for rad, t in [(r, w) for w in pens for r in radii]:
            if rad - t / 2 < inner:
                continue
            two = next((k for k in range(longest[1], least[1] - 1, -1) if all(fits(rad, a, k, s, False) for a in inside for s in sides)), 0)
            for gold in (sides, sides[1:], sides[:1], ()) if two else ():
                one = next((k for k in range(longest[0], least[0] - 1, -1) if all(fits(rad, 45, k, s, s in gold) for s in sides)), 0)
                if one and two:
                    score = one + 2 * two + 40 * len(gold) + 100 * t
                    if best is None or score > best[0]:
                        best = (score, rad, one, two, gold, t)
        if not best:
            self.dropped.append(('F+B', 'rotors'))
            return None
        _, rad, one, two, gold, t = best
        for s in sides:
            for a, k in ((45, one), (inside[0], two), (inside[1], two)):
                for h in self.holes:
                    self.add(make(rad, a, k, h), s)
            self.log.append(('blades %.2f mm wide, radius %.2f mm, outside %d deg, inside 2 x %d deg' % (t, rad, 2 * one, 2 * two), s, 0, 0, 0))
        return best

    def arcs(self, pieces, radii=(3.95, 3.9, 3.85, 3.8, 3.74), t=.38, space=.2, sides=SIDES):
        """White rotor arcs where only some sectors round the holes are free: the same pieces at every hole, mirrored from corner to corner, on all sides, or none.
        pieces: (from, to) in degrees, 45 = outwards, 90 = towards the front or rear edge."""
        for r in radii:
            g = [affinity.translate(affinity.scale(swoosh(r, t, *q), math.copysign(1, h[0]), math.copysign(1, h[1]), origin=(0, 0)), *h) for h in self.holes for q in pieces]
            if all(self.free(x, s, space=space) for x in g for s in sides):
                for s in sides:
                    for x in g:
                        self.add(x, s)
                self.log.append(('arcs, radius %.2f mm: %s' % (r, list(pieces)), 'F+B', 0, 0, 0))
                return r
        self.dropped.append(('F+B', 'rotors'))
        return None

    def echo(self, want=12, width=.22, first=.51, least=2.4, sides=SIDES):
        """White line inside the gold rim, round the corners: one distance for the board, equally long on both arms, left and right and on both sides; front and rear corners may differ in length."""
        o = self.b.outline
        found = None
        for d in np.arange(first + .16 + width / 2, 1.35, .02):
            line = o.buffer(-d, quad_segs=48).exterior
            total, arms = 0, {}
            for y in (1, -1):
                c = line.project(Point(self.b.w / 2, y * self.b.h / 2))
                pts = [np.array([line.interpolate((c + f * x) % line.length).coords[0] for x in np.arange(0, want / 2 + .01, .05)]) for f in (1, -1)]
                ok = np.ones(len(pts[0]), bool)
                for s in sides:
                    for q in pts:
                        for m in (1, -1):
                            z = shapely.buffer(shapely.points(q * (m, 1)), width / 2)
                            ok &= ~shapely.intersects(self.block[s], z) & (shapely.distance(self.used[s], z) >= .15 if not self.used[s].is_empty else True)
                n = len(ok) if ok.all() else int(np.argmin(ok))
                arms[y] = (n - 1) * .05 - .02 if n > 1 and 2 * (n - 1) * .05 >= least else 0
                total += arms[y]
            if total and (found is None or total - (d - first) > found[0]):
                found = (total - (d - first), d, arms)
        if not found:
            self.dropped.append(('F+B', 'echo'))
            return None
        _, d, arms = found
        for y, arm in arms.items():
            if not arm:
                self.dropped.append(('F+B', 'echo at the %s corners' % ('front' if y > 0 else 'rear')))
                continue
            edge_ = []
            for off, cut in ((-width / 2, 0), (width / 2, width)):                      # 45 degree ends, longer outside like the rim
                line = o.buffer(-d - off, quad_segs=48).exterior
                c = line.project(Point(self.b.w / 2, y * self.b.h / 2))
                edge_.append([line.interpolate((c + x) % line.length).coords[0] for x in np.linspace(-arm + cut, arm - cut, 90)])
            g = Polygon(edge_[0] + edge_[1][::-1]).buffer(0)
            for s in sides:
                for m in (g, affinity.scale(g, -1, 1, origin=(0, 0))):
                    self.add(m, s)
        self.log.append(('echo %.2f mm from the edge, front %.1f mm, rear %.1f mm long' % (d, 2 * arms[1], 2 * arms[-1]), 'F+B', 0, 0, 0))
        return d, arms

    def wires(self, refs, name, shapes, at, side='F', far=1.0, step=.05, space=.2, rot=0):
        """Name of a group of wire pads (battery, motor). check_names compares it with the nets of all its pads and with the nearest pad."""
        for g in shapes:
            self.meta[id(g)] = (g, 'wire', tuple(refs), [(None, name, (0, 0))], None)
        return self.seek('name ' + name, shapes, [at], side, far, step, (rot,), space=space)

    def corner_rim(self, inset=.45, width=.2, clear=.5, least=8, echo=12, echo_width=.22, echo_from=0, via=.33):
        """Gold rim with white echo for a board with cut corners whose fiducials occupy two opposite corners on each side: the rim runs round the other two. Worked out once for both sides as the
        reader sees them and turned by 180 degrees, so that top and bottom show the same picture. clear: exposed gold to copper of any other net, via: to the centre of a via."""
        b, o = self.b, self.b.outline

        def seen(g, s):
            return affinity.scale(g, -1, 1, origin=(0, 0)) if s == 'B' else g

        def twice(g):
            return unary_union([g, affinity.rotate(g, 180, origin=(0, 0))])
        gold, white = [], []
        for s in SIDES:
            other = unary_union([g for n, g in b.tracks[s] if n.lstrip('/') != 'GND'] + [f for l, n, f in b.fills if l == s + '.Cu' and n.lstrip('/') != 'GND']
                                + [q.area for p in b.parts.values() for q in p.pads if s in q.copper and q.net.lstrip('/') != 'GND'] + [Point(v[:2]).buffer(v[2] / 2) for v in b.vias if v[4].lstrip('/') != 'GND'])
            bodies = unary_union([p.body for p in b.parts.values() if p.side == s and p.ref[0] != 'H' and p.ref[:3] != 'FID' and p.ref[:2] != 'TP'])
            ink = unary_union(self.ink[s] + self.gold[s] + [Point(99, 99)])
            hard = [self.open[s].buffer(TO_PAD), self.drill.buffer(.099), bodies.buffer(.25), ink.buffer(.16)]
            gold.append(seen(unary_union(hard + [Point(v[:2]).buffer(via) for v in b.vias] + [o.buffer(3).difference(b.ground[s].buffer(-.005)), other.buffer(clear)]), s))
            white.append(seen(unary_union([hard[0], self.holes_open.buffer(.099), *hard[2:]]) if self.capped else unary_union(hard), s))
        gold, white = twice(unary_union(gold)), twice(unary_union(white))

        def path(d):
            """Outline at distance d, clockwise from the middle of the front edge; position of the middle of the corner at the front right."""
            ring = np.array(o.buffer(-d, join_style='mitre').exterior.coords)
            ring = ring[::-1] if Polygon(ring).exterior.is_ccw else ring
            loop = LineString(np.vstack([ring, ring[1:]]))
            x0 = LineString(ring).project(Point(0, b.h / 2))
            half = substring(loop, x0, x0 + LineString(ring).length / 2)
            k = np.array([half.interpolate(x).coords[0] for x in np.arange(0, half.length / 2, .05)])
            return half, .05 * int(np.argmax(k[:, 0] / b.w + k[:, 1] / b.h - 1e-6 * abs(k[:, 0] - (b.w - 5) / 2)))

        def free(d, w, stop, most):
            half, _ = path(d)
            diag = half.project(Point(*[(p + q) / 2 for p, q in zip(*self._cut())]))
            shapely.prepare(stop)
            end_ = []
            for f in (-1, 1):
                x = 0
                while x < most and 0 < diag + f * x < half.length and not stop.intersects(half.interpolate(diag + f * x).buffer(w / 2 - .004)):
                    x += .05
                end_.append(x - .05)
            return half, diag, end_

        def draw(d, w, x0, x1):
            """Both edges of the line, 45 degree ends, longer outside."""
            e = []
            for off, cut in ((-w / 2, 0), (w / 2, w)):
                h, _ = path(d + off)
                c = h.project(Point(*[(p + q) / 2 for p, q in zip(*self._cut())]))
                e.append(substring(h, c - x0 + cut, c + x1 - cut))
            return Polygon(list(e[0].coords) + list(e[1].coords)[::-1]).buffer(0)
        _, _, (l, r) = free(inset + width / 2, width, gold, 40)
        if l + r < least or min(l, r) < 1:
            self.dropped.append(('F+B', 'rim'))
            return None
        g = twice(draw(inset + width / 2, width, l, r))
        for s in SIDES:
            for p in parts_of(g):
                self.add(seen(p, s), s, True)
        self.log.append(('corner rim %.2f mm from the edge, %.1f mm long at two corners' % (inset, l + r), 'F+B', 0, 0, 0))
        best = None
        for d in np.arange(max(echo_from, inset + width + .16 + echo_width / 2), 1.6, .02):
            _, _, e = free(d, echo_width, white, echo / 2)
            if best is None or min(e) - (d - inset) > best[0]:
                best = (min(e) - (d - inset), d, min(e))
        if best[2] < 2:
            self.dropped.append(('F+B', 'echo'))
        else:
            g = twice(draw(best[1], echo_width, best[2], best[2]))
            for s in SIDES:
                for p in parts_of(g):
                    self.add(seen(p, s), s)
            self.log.append(('echo %.2f mm from the edge, %.1f mm long' % (best[1], 2 * best[2]), 'F+B', 0, 0, 0))
        return l, r

    def corner_rims(self, inset=.33, width=.2, clear=.5, via=.33, echo=8, echo_width=.22, side=0, even=True, least=5):
        """Gold rim with white echo at all four corners of a board with slanted corners. Each piece lies round the bend between the front (rear) edge and the slanted edge. Worked out for both sides
        together as the reader sees them; even: the same mirror-symmetric figure at all corners, else every pair of opposite corners as long as it can be (side: length allowed on the side edge).
        clear: exposed gold to copper of any other net, via: to the centre of a via."""
        b, o = self.b, self.b.outline
        flip = lambda g: affinity.scale(g, -1, 1, origin=(0, 0))
        turn = lambda g: affinity.rotate(g, 180, origin=(0, 0))
        gold, white = [], []
        for s in SIDES:
            other = unary_union([g for n, g in b.tracks[s] if n.lstrip('/') != 'GND'] + [f for l, n, f in b.fills if l == s + '.Cu' and n.lstrip('/') != 'GND']
                                + [q.area for p in b.parts.values() for q in p.pads if s in q.copper and q.net.lstrip('/') != 'GND'] + [Point(v[:2]).buffer(v[2] / 2) for v in b.vias if v[4].lstrip('/') != 'GND'])
            bodies = unary_union([p.body for p in b.parts.values() if p.side == s and p.ref[0] != 'H' and p.ref[:3] != 'FID' and p.ref[:2] != 'TP'])
            hard = [self.open[s].buffer(TO_PAD), bodies.buffer(.25), unary_union(self.ink[s] + self.gold[s] + [Point(99, 99)]).buffer(.2)]
            g = unary_union(hard + [Point(v[:2]).buffer(via) for v in b.vias] + [o.buffer(3).difference(b.ground[s].buffer(-.005)), other.buffer(clear)])
            w = unary_union(hard + [self.holes_open.buffer(.099)])
            gold.append(flip(g) if s == 'B' else g)
            white.append(flip(w) if s == 'B' else w)
        gold, white = unary_union(gold + [turn(g) for g in gold]), unary_union(white + [turn(g) for g in white])
        if even:
            gold, white = unary_union([gold, flip(gold)]), unary_union([white, flip(white)])
        front, corner = self._cut()
        slant = math.dist(front, corner)

        def path(d):
            """Line at distance d from the edge, from the axis over the front right corner to the side; position of the bend."""
            ring = np.array(o.buffer(-d, join_style='mitre').exterior.coords)
            ring = ring[::-1] if Polygon(ring).exterior.is_ccw else ring
            loop = LineString(np.vstack([ring, ring[1:]]))
            x0 = LineString(ring).project(Point(0, b.h / 2))
            half = substring(loop, x0, x0 + LineString(ring).length / 2)
            k = d * math.tan(math.atan2(front[1] - corner[1], corner[0] - front[0]) / 2)
            return half, half.project(Point(front[0] - k, front[1] - d))

        def free(d, w, stop, most):
            half, x0 = path(d)
            shapely.prepare(stop)
            out = []
            for f, m in zip((-1, 1), most):
                x = 0
                while x < m and x0 + f * x > 0 and not stop.intersects(half.interpolate(x0 + f * x).buffer(w / 2 - .004)):
                    x += .05
                out.append(max(0, x - .05))
            return out

        def draw(d, w, x0, x1):
            e = []
            for off, cut in ((-w / 2, 0), (w / 2, w)):                                  # 45 degree ends, longer outside
                h, c = path(d + off)
                e.append(substring(h, c - x0 + cut, c + x1 - cut))
            return Polygon(list(e[0].coords) + list(e[1].coords)[::-1]).buffer(0)
        made = []
        for m in ((1,) if even else (1, -1)):
            gs, ws = (gold, white) if m == 1 else (flip(gold), flip(white))
            l, r = free(inset + width / 2, width, gs, (40, slant + side))
            if l + r < least:
                self.dropped.append(('F+B', 'rim at %s' % ('all corners' if even else 'front right and rear left' if m == 1 else 'front left and rear right')))
                continue
            pieces = [(draw(inset + width / 2, width, l, r), True)]
            best = None
            for d in np.arange(inset + width + .16 + echo_width / 2, 1.5, .02):
                x = min(free(d, echo_width, ws, (min(echo / 2, l), min(echo / 2, r))))
                if best is None or x - (d - inset) > best[0]:
                    best = (x - (d - inset), d, x)
            if best[2] > 1.2:
                pieces.append((draw(best[1], echo_width, best[2], best[2]), False))
            else:
                self.dropped.append(('F+B', 'echo'))
            made.append((round(l + r, 1), round(best[1], 2), round(2 * best[2], 1)))
            for g, is_gold in pieces:
                g = g if m == 1 else flip(g)
                g = unary_union([g, turn(g)] + ([flip(g), flip(turn(g))] if even else []))
                for s in SIDES:
                    for p in parts_of(g):
                        self.add(flip(p) if s == 'B' else p, s, is_gold)
        self.log.append(('rim %.2f mm from the edge; length, echo at, echo length: %s' % (inset, made), 'F+B', 0, 0, 0))
        return made

    def _cut(self):
        """The two ends of the slanted edge at the front right."""
        c = [p for p in self.b.outline.exterior.coords if p[0] > 0 and p[1] > 0]
        return max(c, key=lambda p: p[1]), max(c, key=lambda p: p[0])

    # -------------------------------------------------------------- edge
    @staticmethod
    def bend(half, corner):
        """Half the length of the rounded corner on the path, with 0.3 mm of straight line; 0 for cut corners."""
        def way(x):
            p, q = half.interpolate(x - .02), half.interpolate(x + .02)
            return math.atan2(q.y - p.y, q.x - p.x)
        c = corner[0]
        for i in range(1, 400):
            if abs(abs(math.remainder(way(c + i * .05) - way(c), math.tau)) - math.pi / 4) < .01:
                return i * .05 + .3 if i > 6 else 0
        return 0

    def rim(self, gold=True, width=.2, inset=.31, end='cut', gap=2.9, least=8, arm=None, echo=False, sides=SIDES):
        """Line that follows the board edge. Worked out once for the whole board - what blocks it on one side, left or right, blocks it everywhere - so that both sides carry the same,
        symmetric figure. It opens at the front for the flight direction and at connectors; what would be shorter than least (mm) is left out.
        end: 'cut' 45 degrees, 'wing' a winglet that turns 45 degrees inwards, 'point' a long taper. Returns the runs as (start, end) points of the right half."""
        b, o = self.b, self.b.outline
        mid = o.buffer(-inset - width / 2, quad_segs=32)
        ring = np.array(mid.exterior.coords)
        ring = ring[::-1] if mid.exterior.is_ccw else ring
        loop = LineString(np.vstack([ring, ring[1:]]))
        start = LineString(ring).project(Point(0, mid.bounds[3]))
        half = substring(loop, start, start + LineString(ring).length / 2)
        stop = []
        for s in SIDES:
            stop += [self.open[s].buffer(TO_PAD), self.drill.buffer(.099), unary_union([g for g in self.ink[s] + self.gold[s]] or [Point(99, 99)]).buffer(.145)]
            stop += [p.body.buffer(.25, join_style='mitre') for p in b.parts.values() if p.side == s and p.ref[0] != 'H' and p.ref[:3] != 'FID' and p.ref[:2] != 'TP']
            if gold:
                stop.append(o.buffer(3).difference(b.ground[s].buffer(-.005)))
        stop = unary_union(stop + [box(-gap, 0, gap, 99)])
        stop = unary_union([stop, affinity.scale(stop, -1, 1, origin=(0, 0))])
        shapely.prepare(stop)
        step = .05
        at = np.arange(0, half.length, step)
        hit = shapely.intersects(stop, shapely.buffer(shapely.line_interpolate_point(half, at), width / 2 - .004))
        runs, k = [], None
        for i, h in enumerate(list(hit) + [True]):
            if not h and k is None:
                k = i
            elif h and k is not None:
                runs.append([k * step, (i - 1) * step])
                k = None

        corner = [half.project(Point(b.w / 2, y * b.h / 2)) for y in (1, -1)]
        if arm:                                                                        # corners only, both arms equally long
            runs = [[max(x0, c - arm), min(x1, c + arm)] for x0, x1 in runs for c in corner if x0 < c < x1]
            runs = [[c - min(c - x0, x1 - c), c + min(c - x0, x1 - c)] for x0, x1 in runs for c in corner if x0 < c < x1]
        self.half = half
        bend = [(c - arc_, c + arc_) for c in corner] if (arc_ := self.bend(half, corner)) else []
        for r in runs:                                                                 # an end inside a rounded corner goes back to the straight part
            for c0, c1 in bend:
                r[0] = c1 if c0 < r[0] < c1 else r[0]
                r[1] = c0 if c0 < r[1] < c1 else r[1]
        self.free_runs = [tuple(tuple(round(c, 1) for c in half.interpolate(x).coords[0]) for x in r) for r in runs]

        def line(x0, x1):
            return substring(half, x0, x1).buffer(width / 2, cap_style='flat', join_style='mitre', quad_segs=16)

        def finish(x, way, size):
            """Shape of one end at x; way +1: the run lies at larger x."""
            x = min(max(x, .02), half.length - .02)
            p, q = (np.array(half.interpolate(z).coords[0]) for z in (x - .01, x + .01))
            t = (q - p) / math.dist(p, q)
            n = np.array([t[1], -t[0]])                                                # inwards, the path runs clockwise
            p, t, w = (p + q) / 2, -t * way, width / 2                                 # t: out of the run
            if end == 'wing':
                d, m = (t + n) * .7071, (t - n) * .7071
                return Polygon([p - n * w - t * .1, p - n * w + t * w * .4142, p + d * WING * size + m * w, p + d * WING * size - m * w, p + n * w - t * w * .4142, p + n * w - t * .1])
            if end == 'bar':                                                           # short bar inwards, as on the name plates
                return Polygon([p - n * w - t * .1, p - n * w, p + n * (BAR * size - w), p + n * (BAR * size - w - .3) - t * .3, p + n * w - t * .3, p + n * w - t * .32])
            return Polygon([p - n * w - t * .02, p - n * w + t * 2 * w, p + n * w, p + n * w - t * .02])
        def fits(x, way):
            """End at x moved back along the run until its shape is free; smaller shapes when the full one finds no place within 2 mm."""
            for size in ((1, .8, .6, .45) if end in ('wing', 'bar') else (1,)):
                for i in range(41):
                    e = finish(x + way * i * step, way, size)
                    if not stop.intersects(e.buffer(-.004)):
                        return x + way * i * step, e
            return None
        out, made = [], []
        for x0, x1 in runs:
            a = (0, None) if x0 < .02 else fits(x0, 1)
            z = (half.length, None) if x1 > half.length - .15 else fits(x1, -1)
            if not a or not z or z[0] - a[0] < least:
                continue
            made.append(unary_union([line(a[0], z[0])] + [e for e in (a[1], z[1]) if e is not None]))
            out.append(tuple(tuple(round(c, 1) for c in half.interpolate(x).coords[0]) for x in (a[0], z[0])))
        both = unary_union([m for g in made for m in (g, affinity.scale(g, -1, 1, origin=(0, 0)))]).buffer(.004).buffer(-.004)
        for s in sides:
            for g in parts_of(both):
                self.add(g, s, gold)
        self.log.append(('rim %s' % out, 'F+B', 0, 0, 0))
        if not made:
            self.dropped.append(('F+B', 'rim'))
        if echo:                                                                       # second, white line inside, only round the corners, with pointed ends
            hard = unary_union([z for s in SIDES for z in (self.block[s], self.used[s].buffer(.15))])
            hard = unary_union([hard, affinity.scale(hard, -1, 1, origin=(0, 0))])
            for y in (1, -1):
                for d in (.85, .9, .95, 1, 1.05, 1.1, 1.2, 1.3, 1.4, 1.5, 1.6):
                    q = LineString(o.buffer(-d, quad_segs=32).exterior.coords)
                    zone = Point(b.w / 2, y * b.h / 2).buffer(echo)
                    g = [z for z in parts_of(q.buffer(.09, cap_style='flat').intersection(zone))]
                    if g and all(not hard.intersects(z) for z in g):
                        for z in g:
                            for m in (z, affinity.scale(z, -1, 1, origin=(0, 0))):
                                for s in sides:
                                    self.add(m, s)
                        break
                else:
                    self.dropped.append(('F+B', 'echo'))
        return out

    def shape(self, name, g, side='F', gold=False, space=TO_INK, quiet=False):
        """Piece in board coordinates, whole or not at all."""
        if self.free(g, side, gold, space):
            return self.add(g, side, gold)
        if not quiet:
            self.dropped.append((side, name))
        return None

    # -------------------------------------------------------------- output
    def write(self, path=None):
        """Replaces all graphics on the legend and mask layers of the board file. Copper, parts and vias are not touched."""
        text = strip(self.b.text)
        out = []

        def poly(p, layer):
            out.append('\t(gr_poly\n\t\t(pts\n\t\t\t%s\n\t\t)\n\t\t(stroke\n\t\t\t(width 0)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill yes)\n\t\t(layer "%s")\n\t\t(uuid "%s")\n\t)' % (
                ' '.join('(xy %.4f %.4f)' % (self.b.cx + x, self.b.cy - y) for x, y in p), layer, uuid.uuid5(SPACE, '%s %d' % (layer, len(out)))))

        def emit(g, layer):
            for p in parts_of(g):
                if p.interiors:                         # cut through the hole, 0.01 mm overlap hides the cut
                    x = Polygon(p.interiors[0]).centroid.x
                    y0, y1 = p.bounds[1] - 1, p.bounds[3] + 1
                    emit(p.intersection(box(-99, y0, x + .005, y1)), layer)
                    emit(p.intersection(box(x - .005, y0, 99, y1)), layer)
                elif p.area > .004:
                    poly(list(p.exterior.coords)[:-1], layer)
        for s in SIDES:
            for g in self.ink[s]:
                emit(g, s + '.SilkS')
            for g in self.gold[s]:
                emit(g, s + '.Mask')
        i = text.rindex('\n)')
        m = text.rfind('\n\t(embedded_fonts')
        i = m if m > 0 else i
        open(path or self.b.path, 'w').write(text[:i] + '\n' + '\n'.join(out) + text[i:])
        return len(out)

    def check(self):
        """Independent look at the result; returns the list of faults."""
        bad = []
        for s in SIDES:
            ink, gold = unary_union(self.ink[s]), unary_union(self.gold[s])
            for what, g, d in (('drill below ink', self.holes_open, 0), ('ink on open copper', self.open[s], TO_PAD - .01), ('ink at the edge', self.b.outline.exterior, TO_EDGE - .01)):
                if not ink.is_empty and ink.distance(g) <= d:
                    bad.append((s, what, round(ink.distance(g), 3)))
            if not gold.is_empty:
                if not self.b.ground[s].covers(gold):
                    bad.append((s, 'gold outside the ground copper'))
                if gold.distance(self.drill) < .1:
                    bad.append((s, 'via in gold'))
                if gold.distance(ink) < TO_INK - .01:
                    bad.append((s, 'ink at gold', round(gold.distance(ink), 3)))
            if self.capped:
                self.crossed += sum(ink.distance(Point(v[:2])) < v[3] / 2 for v in self.b.vias)
            thin = [round(p.buffer(-PEN / 2 + .012).area, 3) for g in self.ink[s] for p in parts_of(g) if p.buffer(-PEN / 2 + .012).is_empty]
            if thin:
                bad.append((s, 'thin pieces', len(thin)))
        return bad

    def check_names(self):
        """Compares every printed name with the pad it stands for, from the pad positions and nets of the board alone.
        Lists: read line by line they must give the pads from left to right (vertical connector: one column, top to bottom), the triangle next to pin 1.
        Names at pads: nearest to their own pad. All: the net must fit the name."""
        bad, count = [], 0
        for kind, side, refs, items, arrow in self.names:
            for ref in refs:
                pads = {q.num: q for q in self.b.parts[ref].pads if q.copper}
                if kind == 'wire':
                    q, n = items[0][2], items[0][1]
                    count += 1
                    m = NETS.get(n) or (re.escape(n) + '[ABC]$' if re.match(r'M\d$', n) else 'no rule')
                    if any(not re.search(m, k.net) for k in pads.values()):
                        bad.append((side, 'name does not fit the net', ref, n, [k.net for k in pads.values()]))
                    group = {r: min(k.area.distance(Point(q)) for k in p.pads if side in k.copper) for r, p in self.b.parts.items() if p.name.startswith('WirePad') and any(side in k.copper for k in p.pads)}
                    if ref not in group or min(group, key=group.get) not in refs:
                        bad.append((side, 'name nearer to another wire pad', ref, n))
                    continue
                for num, n, q in items:
                    count += 1
                    m = NETS.get(n) or (re.escape(n) + '$' if re.match(r'M\d$', n) else None)
                    if m is None:
                        bad.append((side, 'no net rule for the name', ref, n))
                    elif not re.search(m, pads[num].net):
                        bad.append((side, 'name does not fit the net', ref, num, n, pads[num].net))
                if kind == 'list':
                    p = {num: self.seen(pads[num].at, side) for num, _, _ in items}
                    flat = max(x for x, _ in p.values()) - min(x for x, _ in p.values()) > max(y for _, y in p.values()) - min(y for _, y in p.values())
                    s = [(num, self.seen(q, side)) for num, _, q in items]
                    read = [num for num, q in sorted(s, key=lambda i: (-round(i[1][1], 1), i[1][0]))]
                    if read != sorted(p, key=lambda k: p[k][0] if flat else -p[k][1]):
                        bad.append((side, 'list does not read like the connector', ref, read))
                    if not flat and len({round(q[1], 1) for _, q in s}) < len(s):
                        bad.append((side, 'vertical connector needs a list in one column', ref))
                    if min(items, key=lambda i: math.dist(i[2], arrow))[0] != '1':
                        bad.append((side, 'triangle of the list not at pin 1', ref))
                elif kind == 'pins':
                    for num, n, q in items:
                        if min(pads, key=lambda k: math.dist(pads[k].at, q)) != num:
                            bad.append((side, 'name nearer to another pin', ref, n))
                else:
                    rivals = [r for r in self.b.parts if r[:2] == ref[:2] and any(side in k.copper for k in self.b.parts[r].pads)]
                    if min(rivals, key=lambda r: math.dist(self.b.parts[r].at, items[0][2])) != ref:
                        bad.append((side, 'name nearer to another pad', ref, items[0][1]))
        for ref, side, q in self.arrows:
            near = min((k for k in self.b.parts[ref].pads if k.copper and k.num), key=lambda k: k.area.distance(Point(q)))
            if near.num != '1':
                bad.append((side, 'pin 1 triangle nearer to another pin', ref, near.num))
        return bad, count

    def report(self, name):
        wrong, count = self.check_names()
        bad = self.check() + wrong
        print('%s: ink pieces F %d B %d, gold F %d B %d' % (name, len(self.ink['F']), len(self.ink['B']), len(self.gold['F']), len(self.gold['B'])))
        for n, s, u, v, d in self.log:
            if d > .75:
                print('  moved %.1f mm: %s (%s) at %.1f, %.1f' % (d, n, s, u, v))
        for n, s, u, v, g, x in self.cards:
            print('  card %-8s (%s) at %.2f, %.2f: %.2f mm beside the connector%s' % (n, s, u, v, g, ', %.2f mm off the rule line' % x if abs(x) > .01 else ''))
        if self.pin1:
            print('  pin 1 marks:', ', '.join('%s %s' % x for x in self.pin1))
        print('  dropped:', ', '.join('%s (%s)' % (n, s) for s, n in self.dropped) or 'none')
        for kind, side, refs, items, _ in self.names:
            if kind == 'list':
                print('  list %s (%s): %s' % ('+'.join(refs), side, ' '.join(n for _, n, _ in items)))
        print('  names compared with the pads: %d, pin 1 triangles: %d' % (count, len(self.arrows)))
        if self.capped:
            print('  vias filled and capped: %d drills below ink; letters >= %.1f mm' % (self.crossed, LEAST['letter']))
        print('  faults:', bad or 'none')
        return bad


def lines(rows, space=.45, align=0):
    """Rows of finished shapes, first one on top, as one block round the origin. align -1 left, 0 centred, 1 right."""
    high = [g.bounds[3] - g.bounds[1] for g in rows]
    y, out = (sum(high) + space * (len(rows) - 1)) / 2, []
    for g, h in zip(rows, high):
        x0, y0, x1, _ = g.bounds
        out.append(affinity.translate(g, -(x0 if align < 0 else x1 if align > 0 else (x0 + x1) / 2), y - h - y0))
        y -= h + space
    g = unary_union(out)
    return affinity.translate(g, -(g.bounds[0] + g.bounds[2]) / 2, 0)


def mark1():
    """Pin 1, points to the right."""
    return Polygon([(-.3, -.35), (.25, 0), (-.3, .35)])


def lockup(title, data, h=7.0, width=None, k=1.0):
    """Logo, board name and data line on one axis, both lines equally wide."""
    g = word(title, TITLE, TITLE_PEN, .3)
    d = word(data, DATA, DATA_PEN, .24)
    w = width or max(g.bounds[2] - g.bounds[0], d.bounds[2] - d.bounds[0])
    text = lines([fit(title, TITLE * k, TITLE_PEN * k, w), fit(data, DATA * k, DATA_PEN, w)], .55)
    return lines([logo(h), text], .95) if h else text


def end(text, i):
    """Index after the bracket that closes the one at i."""
    depth = 0
    while True:
        c = text[i]
        if c == '"':
            i += 1
            while text[i] != '"':
                i += 2 if text[i] == '\\' else 1
        depth += (c == '(') - (c == ')')
        i += 1
        if depth == 0:
            return i


def strip(text):
    """Board or footprint without legend: board graphics on the legend and mask layers, and the outlines that footprints bring along (the marks are drawn new, all alike)."""
    out, last = [], 0
    for m in re.finditer(r'\n\t+(?=\((gr|fp)_(?:line|arc|circle|rect|poly|text|curve)\b)', text):
        if m.start() < last:
            continue
        b = end(text, m.end())
        layer = re.search(r'\(layers? "([^"]*)"', text[m.end():b])
        if layer and (layer[1][1:] == '.SilkS' or (m[1] == 'gr' and layer[1][1:] == '.Mask')):
            out.append(text[last:m.start()])
            last = b
    return ''.join(out) + text[last:]


def run(draw, board, **kw):
    """Draws the artwork of one board and writes it into the file. The graphics that footprints bring along are also taken out of the library, so that both stay equal."""
    a = Art(board, **kw)
    draw(a)
    bad = a.report(os.path.basename(board))
    print('  items written:', a.write())
    for lib in os.listdir(os.path.dirname(os.path.abspath(board))):
        if lib.endswith('.pretty'):
            lib = os.path.join(os.path.dirname(os.path.abspath(board)), lib)
            for f in os.listdir(lib):
                if f.endswith('.kicad_mod'):
                    old = open(os.path.join(lib, f)).read()
                    new = strip(old)
                    if new != old:
                        open(os.path.join(lib, f), 'w').write(new)
    return 1 if bad else 0
