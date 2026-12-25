"""Renders of publish.sh on light grey: shadows off, via drills dark instead of see-through. usage: compose.py <work folder> <output prefix>"""
import sys

import cv2
import numpy as np


def clear(path):
    img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    hole = (img[..., 3] < 250).astype('uint8')
    count, label, stat, _ = cv2.connectedComponentsWithStats(hole)
    img[hole == 1] = (244, 240, 236, 255)
    for i in range(1, count):
        if stat[i, cv2.CC_STAT_AREA] < 400:
            img[label == i] = (66, 30, 24, 255)
    return img[..., :3]


work, out = sys.argv[1:3]
for name in ('top', 'bottom'):
    cv2.imwrite('%s_%s.png' % (out, name), clear('%s/%s.png' % (work, name)))
if '_FC_' not in out:                                   # the FC has photorealistic pictures, see render_fc
    cv2.imwrite(out + '_3D.png', np.hstack([clear('%s/%s.png' % (work, n)) for n in ('iso', 'isob')]))
