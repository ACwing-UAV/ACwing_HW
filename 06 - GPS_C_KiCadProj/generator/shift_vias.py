"""Moves four ground stitching vias a little aside, so that the logo has its place on the top. Safe to repeat. usage: shift_vias.py <board>"""
import re
import sys

MOVE = {(146.75, 119.5): (146.6, 120), (147, 117): (147.05, 117.2), (149.25, 116): (149.25, 116.5), (152, 116.5): (152, 116.85)}
text, count = open(sys.argv[1]).read(), 0
for old, new in MOVE.items():
    text, n = re.subn(r'(\(via\s+)\(at %g %g\)' % old, r'\g<1>(at %g %g)' % new, text)
    count += n
open(sys.argv[1], 'w').write(text)
print('vias moved for the logo:', count)
