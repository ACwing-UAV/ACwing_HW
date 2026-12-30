"""Room reserved for the artwork, boxes u0, v0, u1, v1 in mm, read by route.py. Empty: silk.py works round the vias as they are.

A logo of 6.4 mm in the middle of the top needs four ground vias less, at (146.75, 119.5), (147.0, 117.0), (149.25, 116.0), (152.0, 116.5) in board coordinates; silk.py then places it by itself.
"""
AREAS = []      # no via of any net, no stitching via
TEXT = []       # same, for small lettering
CLEAN = []      # (layer 0 top / 1 bottom, box): no track either
