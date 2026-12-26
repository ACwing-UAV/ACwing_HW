"""Writes the hierarchical schematic, the project symbol library and the library tables from design.py.

usage: gen_sch.py <project directory>
"""
import json, os, sys, uuid
import design as d
from sexp import S, dump

OUT, NAME, LIB = sys.argv[1], 'ACwing_ESC4in1_A', 'ACwing_ESC4in1'
NS = uuid.UUID('2b7f1c6e-8a43-4d0b-9e21-5f6a7b8c9d10')
P = 2.54
uid = lambda *k: str(uuid.uuid5(NS, '/'.join(map(str, k))))
ROOT = uid('root')
FP_ALIAS = {}


def eff(size=1.27, hide=False, just=None, bold=False):
    e = [S('effects'), [S('font'), [S('size'), size, size]] + ([S('bold')] if bold else [])]
    if just: e.append([S('justify')] + [S(j) for j in just.split()])
    if hide: e.append(S('hide'))
    return e


def prop(k, v, x=0, y=0, a=0, **kw):
    return [S('property'), k, v, [S('at'), x, y, a], eff(**kw)]


def stroke(w=0.254, t='default'):
    return [S('stroke'), [S('width'), w], [S('type'), S(t)]]


def pin(num, name, x, y, a, typ='passive', length=P):
    return [S('pin'), S(typ), S('line'), [S('at'), x, y, a], [S('length'), length], [S('name'), name, eff(1.0)], [S('number'), num, eff(1.0)]]


def poly(*pts, fill='none'):
    return [S('polyline'), [S('pts')] + [[S('xy'), x, y] for x, y in pts], stroke(), [S('fill'), [S('type'), S(fill)]]]


def rect(x0, y0, x1, y1, fill='background'):
    return [S('rectangle'), [S('start'), x0, y0], [S('end'), x1, y1], stroke(), [S('fill'), [S('type'), S(fill)]]]


def symbol(name, ref, graphics, pins, desc, hide_num=False):
    s = [S('symbol'), name]
    if hide_num: s.append([S('pin_numbers'), S('hide')])
    s += [[S('pin_names'), [S('offset'), 0.762]] + ([S('hide')] if hide_num else []), [S('in_bom'), S('yes')], [S('on_board'), S('yes')],
          prop('Reference', ref), prop('Value', name), prop('Footprint', '', hide=True), prop('Datasheet', '', hide=True),
          prop('ki_description', desc, hide=True), [S('symbol'), name + '_0_1'] + graphics, [S('symbol'), name + '_1_1'] + pins]
    return s


V = lambda a='1', b='2': [pin(a, a, 0, 2 * P, 270), pin(b, b, 0, -2 * P, 90)]           # vertical two-pin part
CAP = [poly((-1.8, 0.6), (1.8, 0.6)), poly((-1.8, -0.6), (1.8, -0.6)), poly((0, 0.6), (0, P)), poly((0, -0.6), (0, -P))]
DIO = [poly((-1.4, 1.2), (1.4, 1.2)), poly((-1.4, -1.2), (1.4, -1.2), (0, 1.2), (-1.4, -1.2)), poly((0, 1.2), (0, P)), poly((0, -1.2), (0, -P))]
KINDS = {
    'R': ('R', [rect(-1.0, P, 1.0, -P, 'none')], V(), 'Resistor'),
    'C': ('C', CAP, V(), 'Capacitor'),
    'L': ('L', [rect(-1.0, P, 1.0, -P, 'outline')], V(), 'Inductor'),
    'F': ('F', [rect(-1.0, P, 1.0, -P, 'none'), poly((0, P), (0, -P))], V(), 'Fuse'),
    'FB': ('FB', [rect(-1.5, 1.6, 1.5, -1.6, 'none'), poly((-2, -1.2), (2, 1.2)), poly((0, 1.6), (0, P)), poly((0, -1.6), (0, -P))], V(), 'Ferrite bead'),
    'D': ('D', DIO, V(), 'Diode, pin 1 = cathode'),
    'TVS': ('D', DIO + [poly((-1.9, 0.7), (-1.4, 1.2)), poly((1.4, 1.2), (1.9, 1.7))], V(), 'Unidirectional TVS, pin 1 = cathode'),
    'LED': ('LED', DIO + [poly((1.6, 0.2), (2.6, 1.2)), poly((2.0, -0.6), (3.0, 0.4))], V(), 'LED, pin 1 = cathode'),
    'SW': ('SW', [poly((-1.2, 1.6), (0, -1.6)), poly((0, 1.6), (0, P)), poly((0, -1.6), (0, -P))], V(), 'Push button'),
    'TP': ('TP', [[S('circle'), [S('center'), 0, 0], [S('radius'), 0.9], stroke(), [S('fill'), [S('type'), S('none')]]]], [pin('1', '1', 0, 2 * P, 270, length=2 * P - 0.9)], 'Test point'),
    'HOLE': ('H', [[S('circle'), [S('center'), 0, 0], [S('radius'), 1.6], stroke(), [S('fill'), [S('type'), S('none')]]]], [], 'Mounting hole'),
}
BOXES = {'PMOS': {'1': 'G', '2': 'S', '3': 'D'}, 'NMOS': {'1': 'G', '2': 'S', '3': 'D'},
         'XTAL': {'1': 'X1', '2': 'GND', '3': 'X2', '4': 'GND'}, 'DD': {'1': 'A1', '2': 'K2', '3': 'K1A2'}}
libs = {}


def lib_name(p):
    return p['kind'] if p['kind'] in KINDS else (p['value'] if p['kind'] in ('IC', 'PMOS', 'NMOS', 'DD', 'FET', 'BJT', 'PAD', 'CONN') else p['kind']).replace(' ', '_').replace('+', 'p')


def make_symbol(p):
    n = lib_name(p)
    if n in libs: return n
    if p['kind'] in KINDS:
        ref, g, pins, desc = KINDS[p['kind']]
        libs[n] = (symbol(n, ref, g, pins, desc, hide_num=p['kind'] not in ('D', 'TVS', 'LED')), {q[6][1]: (q[3][1], q[3][2], q[3][3]) for q in pins}, 5, 5)
        return n
    names = p['names'] or BOXES[p['kind']]
    nums = list(p['pins'])
    half = (len(nums) + 1) // 2
    h = (half + 1) * P
    w = 7 * P if max(len(names[k]) for k in nums) > 5 else 5 * P
    top = round(half / 2) * P
    pins, pos = [], {}
    for i, k in enumerate(nums):
        left = i < half
        row = i if left else (len(nums) - 1 - i)          # counter-clockwise like the package
        x, y, a = (-w - P, top - row * P, 0) if left else (w + P, top - row * P, 180)
        pins.append(pin(k, names[k], x, y, a)); pos[k] = (x, y, a)
    libs[n] = (symbol(n, 'U', [rect(-w, top + P, w, top - half * P)], pins, p['value']), pos, w, (top, half))
    return n


# ------------------------------------------------------------------ sheet items
class Sheet:
    def __init__(self, name, page):
        self.name, self.page, self.items, self.used = name, page, [], set()
        self.uuid = uid('sheet', name); self.file = 'ESC_%s.kicad_sch' % name

    def text(self, s, x, y, size=1.27, bold=False):
        self.items.append([S('text'), s, [S('at'), x, y, 0], eff(size, just='left bottom', bold=bold), [S('uuid'), uid('t', self.name, s, x, y)]])

    def box(self, x0, y0, x1, y1):
        self.items.append([S('rectangle'), [S('start'), x0, y0], [S('end'), x1, y1], stroke(0.15, 'dash'), [S('fill'), [S('type'), S('none')]], [S('uuid'), uid('b', self.name, x0, y0)]])

    def label(self, net, x, y, ang):
        self.items.append([S('global_label'), net, [S('shape'), S('passive')], [S('at'), x, y, ang],
                           eff(1.0, just='left' if ang in (0, 90) else 'right'), [S('uuid'), uid('l', self.name, net, x, y)]])

    def place(self, p, x, y):
        n = make_symbol(p); sym, pos, w, h = libs[n]; self.used.add(n)
        ref_at, val_at = ((x + 2.2, y - 0.6), (x + 2.2, y + 1.4)) if p['kind'] in KINDS else ((x, y - h[0] - P - 2.6), (x, y - h[0] - P - 0.8))
        just = 'left' if p['kind'] in KINDS else None
        fp = LIB + ':' + p['fp']
        node = [S('symbol'), [S('lib_id'), LIB + ':' + n], [S('at'), x, y, 0], [S('unit'), 1], [S('in_bom'), S('no' if p['kind'] in ('TP', 'HOLE', 'PAD') else 'yes')],
                [S('on_board'), S('yes')], [S('dnp'), S('no')], [S('uuid'), uid('sym', p['ref'])],
                prop('Reference', p['ref'], *ref_at, just=just), prop('Value', p['value'], *val_at, just=just, size=1.0),
                prop('Footprint', fp, x, y, hide=True), prop('Datasheet', '', x, y, hide=True)]
        for k in ('mpn', 'lcsc', 'note'):
            if p[k]: node.append(prop(k.upper() if k != 'note' else 'Note', p[k], x, y, hide=True))
        for k in pos: node.append([S('pin'), k, [S('uuid'), uid('pin', p['ref'], k)]])
        node.append([S('instances'), [S('project'), NAME, [S('path'), '/%s/%s' % (ROOT, self.uuid), [S('reference'), p['ref']], [S('unit'), 1]]]])
        self.items.append(node)
        for k, net in p['pins'].items():
            px, py, a = pos[k]; X, Y = round(x + px, 2), round(y - py, 2)
            if net is None:
                self.items.append([S('no_connect'), [S('at'), X, Y], [S('uuid'), uid('nc', p['ref'], k)]])
            else:
                self.label(net, X, Y, {0: 180, 180: 0, 270: 90, 90: 270}[a])

    def write(self, path, paper):
        doc = [S('kicad_sch'), [S('version'), 20230121], [S('generator'), S('eeschema')], [S('uuid'), uid('file', self.name)], [S('paper'), paper],
               [S('title_block'), [S('title'), 'ACwing ESC 4-in-1 rev A - ' + self.name.replace('_', ' ')], [S('date'), '2026-12-25'], [S('rev'), 'A'], [S('company'), 'ACwing - Andrea Cirillo']],
               [S('lib_symbols')] + [[S('symbol'), LIB + ':' + n] + libs[n][0][2:] for n in sorted(self.used)]] + self.items
        open(os.path.join(path, self.file), 'w').write(dump(doc) + '\n')


def layout(sheet, blocks, width, height):
    """Blocks flow top to bottom, then to the next column."""
    G = lambda v: round(v / P) * P
    x, y, col_w = 6 * P, 8 * P, 0
    for title, parts in blocks:
        big = [p for p in parts if p['kind'] not in KINDS]; small = [p for p in parts if p['kind'] in KINDS]
        sizes = []
        for p in big:
            _, _, w, (top, half) = libs[make_symbol(p)]; sizes.append((2 * w + 24 * P, top, half))
        cols = min(max(4, int(sum(s[0] for s in sizes) // (8 * P))), 9) if big else min(6, max(3, len(small)))
        cell_w, cell_h = 8 * P, 13 * P
        hb = max([(half + 5) * P for _, _, half in sizes], default=0)
        rows = -(-len(small) // cols)
        w = max(sum(s[0] for s in sizes), min(cols, max(len(small), 1)) * cell_w, len(title) * 1.35 + 6); h = 3 * P + hb + rows * cell_h
        if y + h > height - 8 * P:
            x, y, col_w = G(x + col_w + 3 * P), 8 * P, 0
        sheet.box(x, y, G(x + w), G(y + h)); sheet.text(title, x + 1.2, y + 3.2, 1.6, True)
        cx = x
        for p, (sw, top, half) in zip(big, sizes):
            sheet.place(p, G(cx + sw / 2), G(y + 6 * P + top)); cx += sw
        for i, p in enumerate(small):
            sheet.place(p, G(x + 2.5 * P + (i % cols) * cell_w), G(y + 3 * P + hb + (i // cols) * cell_h + 5 * P))
        y, col_w = G(y + h + 2 * P), max(col_w, w)
    print(sheet.name, 'used width', round(x + col_w), 'of', width)


A3, A2, A1 = ('A3', 420, 297), ('A2', 594, 420), ('A1', 841, 594)
PAPER = {name: A2 if name == "Power" else A1 for name, _ in d.SHEETS}
sheets = []
for i, (name, blocks) in enumerate(d.SHEETS, 2):
    s = Sheet(name, i); paper, w, h = PAPER[name]; layout(s, blocks, w, h); s.write(OUT, paper); sheets.append(s)

root = [S('kicad_sch'), [S('version'), 20230121], [S('generator'), S('eeschema')], [S('uuid'), ROOT], [S('paper'), 'A4'],
        [S('title_block'), [S('title'), 'ACwing ESC 4-in-1 rev A - 4 x STM32G071 + STDRIVE101, 2S-6S'], [S('date'), '2026-12-25'], [S('rev'), 'A'], [S('company'), 'ACwing - Andrea Cirillo'],
         [S('comment'), 1, 'All active parts from STMicroelectronics (Zener D3 excepted)'], [S('comment'), 2, 'Generated from generator/design.py']], [S('lib_symbols')]]
for i, s in enumerate(sheets):
    X, Y = 30 + (i % 3) * 80, 40 + (i // 3) * 50
    root.append([S('sheet'), [S('at'), X, Y], [S('size'), 60, 25], stroke(0.15, 'solid'), [S('fill'), [S('color'), 0, 0, 0, 0]], [S('uuid'), s.uuid],
                 [S('property'), 'Sheetname', s.name, [S('at'), X, Y - 1, 0], eff(1.6, just='left bottom')],
                 [S('property'), 'Sheetfile', s.file, [S('at'), X, Y + 26, 0], eff(1.0, just='left top')],
                 [S('instances'), [S('project'), NAME, [S('path'), '/' + ROOT, [S('page'), str(s.page)]]]]])
root.append([S('sheet_instances'), [S('path'), '/', [S('page'), '1']]])
open(os.path.join(OUT, NAME + '.kicad_sch'), 'w').write(dump(root) + '\n')
open(os.path.join(OUT, 'ACwing_ESC4in1.kicad_sym'), 'w').write(dump([S('kicad_symbol_lib'), [S('version'), 20220914], [S('generator'), S('kicad_symbol_editor')]] + [libs[n][0] for n in sorted(libs)]) + '\n')
open(os.path.join(OUT, 'sym-lib-table'), 'w').write('(sym_lib_table\n  (version 7)\n  (lib (name "ACwing_ESC4in1")(type "KiCad")(uri "${KIPRJMOD}/ACwing_ESC4in1.kicad_sym")(options "")(descr "ACwing project symbols"))\n)\n')
open(os.path.join(OUT, 'fp-lib-table'), 'w').write('(fp_lib_table\n  (version 7)\n  (lib (name "ACwing_ESC4in1")(type "KiCad")(uri "${KIPRJMOD}/ACwing_ESC4in1.pretty")(options "")(descr "ACwing project footprints"))\n)\n')
