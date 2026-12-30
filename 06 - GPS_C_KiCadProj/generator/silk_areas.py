"""Room reserved for the artwork (none yet: the board has no silkscreen). Boxes u0, v0, u1, v1 in mm, read by route.py.

To add the artwork later: write silk.py (usage: silk.py <board>, run by make.sh when it exists) and list here the places where drills or tracks would disturb it.
"""
AREAS = []      # no via of any net, no stitching via
TEXT = []       # same, for small lettering
CLEAN = []      # (layer 0 top / 1 bottom, box): no track either
