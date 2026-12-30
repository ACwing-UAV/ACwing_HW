"""Tracks at 0/45/90 degrees only, widths, and the length of every net on the inner layer. usage: angle_check.py <board>"""
import math, sys
from collections import Counter, defaultdict
from boardfile import *
bad = [(n, a, c) for a, c, w, l, n in TR if min(abs(a[0] - c[0]), abs(a[1] - c[1]), abs(abs(a[0] - c[0]) - abs(a[1] - c[1]))) > 2e-3]; inner = defaultdict(float)
for a, c, w, l, n in TR:
    if l in (1, 2): inner[LAY[l], n] += math.dist(a, c)
print('tracks', len(TR), 'vias', len(VI), 'odd angles', len(bad), bad[:4], 'widths', dict(sorted(Counter(t[2] for t in TR).items()))); print('inner layer tracks (mm):', {k: round(v, 1) for k, v in sorted(inner.items())})
