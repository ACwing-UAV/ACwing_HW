"""One picture of one board. usage: cad run shot.py <folder of the board> <thickness mm> <hero|under|top|bottom> <width> <samples> <out.png>"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene  # noqa: E402

folder, thick, view, width, samples, out = sys.argv[1], float(sys.argv[2]), sys.argv[3], int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
bpy.ops.wm.read_factory_settings(use_empty=True)
board = scene.build(folder, thick)
if view in ('under', 'bottom'):
    board.rotation_euler.y = math.pi                       # turned over about the axis rear to front: the front edge stays up
floor = scene.lowest()
size = max(board_size for board_size in (max(abs(o.dimensions.x), abs(o.dimensions.y)) for o in board.children if o.name.startswith('board')))
flat = view in ('top', 'bottom')
direction = {'hero': (-.55, -1, .85), 'under': (.55, -1, .95), 'top': (0, 0, 1), 'bottom': (0, 0, 1)}[view]
scene.studio(direction, (0, 0, .001), size * (.535 if flat else .52), floor, width, 1. if flat else .75, samples, out, lens=140 if flat else 90, stop=0 if flat else 60)
