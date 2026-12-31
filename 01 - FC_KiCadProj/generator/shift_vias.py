"""Moves two signal vias and the ends of their own tracks, so that the logo on the bottom has its place. Safe to repeat. usage: shift_vias.py <board>
Coordinates in mm from the board centre, seen from the top. The ground stitching vias are moved by 99 - Tools/artwork/make_room.py."""
import re
import sys
import uuid

VIAS = {'3V3_S': ((-17.95, -8.35), (-17.9, -8.75)), 'SENS_SCL': ((-15.9, -6.6), (-15.775, -6.6))}
TRACKS = [  # net, layer, old ends, new ends (None: new track, width of its neighbour)
    ('3V3_S', 'F.Cu', ((-17.95, -8.35), (-17.95, -8.95)), ((-17.9, -8.75), (-17.9, -8.95))),
    ('3V3_S', 'B.Cu', ((-18.9, -7.2), (-17.95, -8.15)), ((-18.9, -7.2), (-17.9, -8.2))),
    ('3V3_S', 'B.Cu', ((-17.95, -8.15), (-17.95, -8.35)), ((-17.9, -8.2), (-17.9, -8.75))),
    ('SENS_SCL', 'B.Cu', ((-19.3, -6.6), (-15.9, -6.6)), ((-19.3, -6.6), (-15.775, -6.6))),
    ('SENS_SCL', 'F.Cu', ((-15.9, -6.6), (-14.55, -5.25)), ((-15.775, -6.475), (-14.55, -5.25))),
    ('SENS_SCL', 'F.Cu', None, ((-15.775, -6.6), (-15.775, -6.475))),
    ('SENS_SDA', 'B.Cu', ((-17.75, -9.4), (-17.55, -9.2)), ((-17.75, -9.4), (-17.45, -9.1))),
    ('SENS_SDA', 'B.Cu', ((-17.55, -9.2), (-17.55, -7)), ((-17.45, -9.1), (-17.45, -7.1))),
    ('SENS_SDA', 'B.Cu', None, ((-17.45, -7.1), (-17.55, -7))),
]


def xy(p):
    return round(150 + p[0], 4), round(100 - p[1], 4)


def same(a, b):
    return abs(a[0] - b[0]) < .002 and abs(a[1] - b[1]) < .002


text, count = open(sys.argv[1]).read(), 0
for net, (old, new) in VIAS.items():
    for m in re.finditer(r'\n\t\(via\n.*?\n\t\)', text, re.S):
        at = re.search(r'\(at ([-\d.]+) ([-\d.]+)\)', m[0])
        if '(net "%s")' % net in m[0] and same((float(at[1]), float(at[2])), xy(old)):
            text = text[:m.start()] + m[0].replace(at[0], '(at %g %g)' % xy(new)) + text[m.end():]
            count += 1
            break
for net, layer, old, new in TRACKS:
    hit = None
    for m in re.finditer(r'\n\t\(segment\n.*?\n\t\)', text, re.S):
        if '(net "%s")' % net not in m[0] or '(layer "%s")' % layer not in m[0]:
            continue
        e = [tuple(float(x) for x in re.search(r'\(%s ([-\d.]+) ([-\d.]+)\)' % k, m[0]).groups()) for k in ('start', 'end')]
        want = [xy(p) for p in (old or new)]
        if (same(e[0], want[0]) and same(e[1], want[1])) or (same(e[0], want[1]) and same(e[1], want[0])):
            hit = m
            break
    ends = '(start %g %g)\n\t\t(end %g %g)' % (*xy(new[0]), *xy(new[1]))
    if old and hit:
        text = text[:hit.start()] + re.sub(r'\(start [^)]*\)\s+\(end [^)]*\)', ends, hit[0]) + text[hit.end():]
        count += 1
    elif not old and not hit and count:
        text = text[:text.rindex('\n)')] + '\n\t(segment\n\t\t%s\n\t\t(width 0.12)\n\t\t(layer "%s")\n\t\t(net "%s")\n\t\t(uuid "%s")\n\t)' % (ends, layer, net, uuid.uuid5(uuid.NAMESPACE_OID, net + ends)) + text[text.rindex('\n)'):]
        count += 1
open(sys.argv[1], 'w').write(text)
print('changed for the logo:', count, '(11 the first time)')
