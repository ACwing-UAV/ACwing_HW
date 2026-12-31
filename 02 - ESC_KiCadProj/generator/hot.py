"""Where the last trial still has conflicts: hot.py  (router.log written with ROUTER_MAP=1)"""
from work import WORK
import collections, re, sys
H, N = collections.Counter(), collections.Counter()
for l in open((WORK + '/router.log')):
    if l[:3] == 'MAP':
        _, n, k, x, y, c = l.split()
        if c == '1': H[int(k), round(float(x)), round(float(y))] += 1; N[n] += 1
print('nets', N.most_common(40)); fold = collections.Counter()
for (k, x, y), c in H.items():
    if abs(x) < 17: 
        u = (x + 17.1) % 17.1 - 17.1; v = y
        fold[k, round(u), v] += c
print('places', H.most_common(25)); print('folded', fold.most_common(25))
