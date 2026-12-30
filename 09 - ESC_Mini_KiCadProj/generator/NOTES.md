# ESC Mini rev A - state of the layout work

**State (2026-12-30):** circuit complete (ERC 0, AM32 pins 0 errors), power copper planned and free of clearance errors, small parts of the logic band placed, signals NOT routed yet.

- Pattern: channel 4 (front left) is drawn once; 3 = turned 180 degrees round (-8.55, 0), 2 and 1 = moved by 17.1 mm. The router problem is the left half (`rt.py half`), 1/7 of the board.
- `place.py` table and geometry, `place2.py` edge strips, `place3.py` + `anneal.c` small parts (length, crossings, room for ground vias), `local.py` placement <-> routing (stop: `touch <work>/stop`; never kill by name, other agents run a `local.py` too).
- Best so far: `state/` (older part list, with the NRST capacitor): 591 conflicting cells, about 25 crossings, in two channels.

**Tried:** discrete divider resistors: 600-700 cells and stuck; arrays YC124: easier once crossings are counted; router price settings: no effect; ground pins of the chips straight into the exposed pads: helps; wider gaps between parts: helps.

**Next:** annealer with via room at supply pads (`ghost`), `local.py` from the best one, copy to four channels, edge strips and common lines, pours, checks.
