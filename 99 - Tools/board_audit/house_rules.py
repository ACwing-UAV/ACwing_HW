"""Settings that all ACwing boards share, written into a board and its library. Safe to repeat.

Silkscreen strokes of the footprints at least 0.15 mm (PCBWay legend minimum), no outline on fuses and other chip parts, solder mask opening 0.035 mm beyond the pad, webs below
0.11 mm removed, ENIG finish.

usage: house_rules.py <board.kicad_pcb> <library.pretty>
"""
import glob
import re
import sys

PEN = 0.15


def end(text, i):
    depth = 0
    while True:
        if text[i] == '"':
            i = text.index('"', i + 1)
        depth += (text[i] == '(') - (text[i] == ')')
        i += 1
        if depth == 0:
            return i


def raise_strokes(text):
    out, last, count = [], 0, 0
    for m in re.finditer(r'\(fp_(?:line|arc|circle|rect|poly)\b', text):
        stop = end(text, m.start())
        item = text[m.start():stop]
        width = re.search(r'\(width ([\d.]+)\)', item)
        if '.SilkS"' in item and width and 0 < float(width[1]) < PEN:
            out += [text[last:m.start()], item.replace(width[0], '(width %g)' % PEN)]
            last, count = stop, count + 1
    return ''.join(out) + text[last:], count


def bare(text):
    """Chip parts carry no outline."""
    out, last = [], 0
    for m in re.finditer(r'\(footprint "(?:[^":]*:)?(?:R|C|L|FB|Fuse)_\d{4}_[^"]*"', text):
        stop = end(text, m.start())
        body = text[m.start():stop]
        cut = [(k.start(), end(body, k.start())) for k in re.finditer(r'\(fp_\w+', body)]
        for a, b in reversed([c for c in cut if '.SilkS"' in body[c[0]:c[1]]]):
            body = body[:a].rstrip() + body[b:]
        out += [text[last:m.start()], body]
        last = stop
    return ''.join(out) + text[last:]


def board_setup(text):
    text = re.sub(r'\(pad_to_mask_clearance [\d.]+\)', '(pad_to_mask_clearance 0.035)', text, count=1)
    text = re.sub(r'\(solder_mask_min_width [\d.]+\)', '(solder_mask_min_width 0.11)', text, count=1)
    if '(solder_mask_min_width' not in text:
        text = text.replace('(pad_to_mask_clearance 0.035)', '(pad_to_mask_clearance 0.035)\n\t\t(solder_mask_min_width 0.11)', 1)
    return re.sub(r'\(copper_finish "[^"]*"\)', '(copper_finish "ENIG")', text, count=1)


total = 0
for path in [sys.argv[1]] + glob.glob(glob.escape(sys.argv[2]) + '/*.kicad_mod'):
    old = open(path).read()
    new, n = raise_strokes(bare(old).replace('(solder_mask_margin 0.05)', '(solder_mask_margin 0.045)').replace('(solder_mask_margin 0.02)', '(solder_mask_margin 0.017)'))
    total += n
    if path == sys.argv[1]:
        new = board_setup(new)
    if new != old:
        open(path, 'w').write(new)
print('legend strokes raised to %.2f mm: %d' % (PEN, total))
