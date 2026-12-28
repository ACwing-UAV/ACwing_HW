"""Finishing pass on the routed board: drops dangling vias, adds ground stitching. usage: finish.py <board> <drc.json> [clean]"""
import json, math, os, re, sys, uuid
from shapely.geometry import LineString, Point, Polygon, box
from shapely.strtree import STRtree
from shapely import prepare
import design as d
from boardfile import *
BOARD = sys.argv[1]; R = .225; NS = uuid.UUID('5b0e1f0c-7c55-4a63-9f43-51a4f1f0a002')
src = open(HERE + '/prelayout.py').read()
ns = {'box': lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 'ALL': []}
for name in ('SENS', 'CARD_KO', 'MOAT', 'ARTWORK', 'LOGO_BACK'): exec(re.search(r'^%s = .*' % name, src, re.M)[0], ns)
ns['ZONES'] = [(a, b, c, [tuple(q) for q in p]) for a, b, c, p in json.load(open(HERE + '/zones.json'))]

# ---- dangling vias reported by the DRC, and free ground vias below the artwork
bad = []
if os.path.exists(HERE + '/ink.json') and sys.argv[3:] == ['clean']:
    INK = [Polygon(p).buffer(0).buffer(.12) for q in json.load(open(HERE + '/ink.json')).values() for p in q if len(p) > 3]; ends = {(round(x, 3), round(y, 3)) for a, c, w, l, n in TR for x, y in (a, c)}
    for m in re.finditer(r'\n\t\(via\n.*?\n\t\)', T, re.S):
        x, y = map(float, re.search(r'\(at ([-\d.]+) ([-\d.]+)', m[0]).groups())
        if '(net "GND")' in m[0] and (round(x, 3), round(y, 3)) not in ends and any(g.contains(Point(x - 150, 100 - y)) for g in INK): bad.append(re.search(r'\(uuid "([^"]*)', m[0])[1])
def walk(o):
    if isinstance(o, dict):
        if o.get('type') in ('via_dangling', 'track_dangling'): bad.extend(i['uuid'] for i in o['items'])
        else: [walk(v) for v in o.values()]
    elif isinstance(o, list): [walk(v) for v in o]
walk(json.load(open(sys.argv[2])))
for u in bad:
    m = T.find(u); s = max(T.rfind('\n\t(via', 0, m), T.rfind('\n\t(segment', 0, m)); e = T.index('\n\t)', m) + 3; T = T[:s] + T[e:]

if sys.argv[3:] == ['clean']: open(BOARD, 'w').write(T); print('dangling items removed', len(bad)); sys.exit(0)

# ---- solid ground connection where the pour can only reach the pad on one side
for ref, k in [(x, '2') for x in ('U10', 'U12', 'U2', 'C1', 'C2', 'C8', 'C9', 'C15', 'C17', 'C18', 'D1', 'D2')]:
    m = T.index('(property "Reference" "%s"' % ref); a = T.index('(pad "%s"' % k, m); a = T.index('(net ', a); T = T[:a] + '(zone_connect 2)\n\t\t\t' + T[a:]

# ---- obstacles for a new ground via, board frame
uv = lambda p: (p[0] - 150, 100 - p[1]); obs = []
net_of = lambda k: d.PARTS[k[0]]['pins'].get(k[1]) or ''
for k, qs in PAD.items():
    for u, v, w, h, ls in qs: obs.append(box(u - w / 2, v - h / 2, u + w / 2, v + h / 2).buffer(R + (3.2 if k[0][0] == 'H' else .7 if k[0][:3] == 'FID' else .125 if net_of(k) == 'GND' else .22 if net_of(k)[:4] in ('VBAT', 'BUCK') else .15)))
for a, c, w, l, n in TR:
    if n != 'GND': obs.append(LineString([uv(a), uv(c)]).buffer(R + w / 2 + (.21 if n[:4] in ('VBAT', 'BUCK') else .15)))
for p, n in VI: obs.append(Point(uv(p)).buffer(R * 2 + (.25 if n == 'GND' else .21 if n[:4] in ('VBAT', 'BUCK') else .15)))
for r, hu, hv in ns['SENS']: u, v = pos[r][:2]; obs.append(box(u - hu, v - hv, u + hu, v + hv).buffer(R))
for x0, y0, x1, y1 in ns['CARD_KO']: obs.append(box(x0, y0, x1, y1).buffer(R))
for m in ns['MOAT']: obs.append(Polygon(m).buffer(R + .1))
for x0, y0, x1, y1 in ns['ARTWORK'] + ns['LOGO_BACK']: obs.append(box(x0, y0, x1, y1).buffer(R))   # logo and name tags
if os.path.exists(HERE + '/ink.json'): obs += [Polygon(p).buffer(0).buffer(R - .06) for q in json.load(open(HERE + '/ink.json')).values() for p in q if len(p) > 3]   # rest of the artwork, saved by silk.py
obs.append(box(-1.9, 23.2, 1.9, 25.4))                                    # gold arrow on the bottom
obs.append(box(-30, -8.2, -24.6, -.1))                                   # antenna area of the radio module
for n, l, _, poly in ns['ZONES']:
    if l == 'In2.Cu' and n == '+5V': obs.append(Polygon(poly).buffer(R + .1))   # do not perforate the narrow 5 V ring
tree = STRtree(obs); gnd = {l: [Polygon([uv(q) for q in p]) for n, k, p in FILL if n == 'GND' and k == l] for l in (0, 3)}
for l in gnd: [prepare(p) for p in gnd[l]]
have = [uv(p) for p, n in VI if n == 'GND']; new = []
free = lambda u, v: max(abs(u), abs(v)) < 26.8 and math.hypot(max(abs(u) - 24, 0), max(abs(v) - 24, 0)) < 2.8 and len(tree.query(Point(u, v), 'within')) == 0
on = lambda u, v, l: any(p.contains(Point(u, v)) for p in gnd[l])
GRID = [(i * .2, j * .2) for i in range(-134, 135) for j in range(-134, 135)]
C = [(u, v, on(u, v, 0) + on(u, v, 3)) for u, v in GRID if free(u, v)]
near = lambda u, v: min(math.dist((u, v), x) for x in have + new)
def add(u, v): new.append((round(u, 3), round(v, 3)))
FAST = ('SD_', 'IMU', 'USB', 'BLE', 'M', 'LED', 'QW', 'RC', 'AUX', 'B33', 'SENS', 'TLM', 'BUZZ')
miss = 0
for p, n in VI:                                                           # return path beside every signal via
    if not n.startswith(FAST) or near(*uv(p)) < 1.2: continue
    c = [(math.dist(uv(p), (u, v)) - .3 * s, u, v) for u, v, s in C if s and math.dist(uv(p), (u, v)) < 1.6 and near(u, v) > .7]
    if c: add(*min(c)[1:])
    else: miss += 1
for step in (2, 1):                                                       # regular stitching of the outer pours
    for u, v, s in C:
        if s == step and near(u, v) > (2.4 if s == 2 else 3.2): add(u, v)
txt = ''.join('\n\t(via\n\t\t(at %.4f %.4f)\n\t\t(size 0.45)\n\t\t(drill 0.2)\n\t\t(layers "F.Cu" "B.Cu")\n\t\t(net "GND")\n\t\t(uuid "%s")\n\t)' % (150 + u, 100 - v, uuid.uuid5(NS, str(i))) for i, (u, v) in enumerate(new))
i = T.rindex('\n)'); m = T.rfind('\n\t(embedded_fonts'); i = m if m > 0 else i
# ---- same-net via close to a pad: fill the slot between them
q, FB = 0, ('F.Cu', None, None, 'B.Cu')
for p, n in VI:
    x, y = uv(p)
    for k, qs in PAD.items():
        if net_of(k) != n or k[0] == 'U1': continue
        for u, v, w, h, ls in qs:
            if k[0][:2] == 'TP' and w < 1.9: g = math.dist((u, v), (x, y)) - w / 2; a = (u + (x - u) * .7, v + (y - v) * .7)
            else: a = (min(max(x, u - w / 2 + .1), u + w / 2 - .1), min(max(y, v - h / 2 + .1), v + h / 2 - .1)); g = math.hypot(max(abs(x - u) - w / 2, 0), max(abs(y - v) - h / 2, 0))
            if 0 < g - .225 < .107 and len(list(ls)) == 1: q += 1; txt += '\n\t(segment\n\t\t(start %.4f %.4f)\n\t\t(end %.4f %.4f)\n\t\t(width 0.2)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)' % (*p, 150 + a[0], 100 - a[1], FB[list(ls)[0]], n, uuid.uuid5(NS, 'q%d' % q))
open(BOARD, 'w').write(T[:i] + txt + T[i:]); print('dangling vias removed', len(bad), '| ground vias added', len(new), '| via-pad slots filled', q, '| signal vias without a near ground via', miss)
