"""Moves ground stitching vias a little aside or removes them, so that the logo and the connector names have their place. Safe to repeat. usage: shift_vias.py <board>"""
import re
import sys

MOVE = {(146.75, 119.5): (146.6, 120), (147, 117): (147.05, 117.2), (149.25, 116): (149.25, 116.5), (152, 116.5): (152, 116.85), (147.25, 106.25): (147.25, 106.6), (151.25, 106.5): (150.975, 106.625), (151.5, 112.0): (151.5, 112.025), (151.5, 109.5): (151.4, 109.675), (153.5, 108.0): (153.5, 107.675), (153.75, 111.0): (153.725, 111.225), (169.25, 95.5): (169.55, 95.575)}      # logos, connector names
REMOVE = [(128.25, 95.5)]                              # below the connector name of J2
text, count = open(sys.argv[1]).read(), 0
for old, new in MOVE.items():
    text, n = re.subn(r'(\(via\s+)\(at %g %g\)' % old, r'\g<1>(at %g %g)' % new, text)
    count += n
for old in REMOVE:
    text, n = re.subn(r'\n\t\(via\n\t\t\(at %g %g\).*?\n\t\)(?=\n)' % old, '', text, count=1, flags=re.S)
    count += n
open(sys.argv[1], 'w').write(text)
print('vias moved or removed for the artwork:', count)
