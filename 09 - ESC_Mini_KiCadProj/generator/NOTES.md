# ESC Mini rev A - state of the layout work

**State (2026-12-30, evening):** **correction:** the 0 conflicts of the evening were wrong: the router did not count tracks under the pads of parts moved later. True value 126 cells (`router.c`, conflict() repaired). 8 layers chosen: the closed common lines need In5. Next is the whole board (`assemble.py`).

- Pattern: channel 4 (front left) is drawn once; 3 = turned 180 degrees round (-8.55, 0), 2 and 1 = moved by 17.1 mm. `rt.py sym` routes only channel 4 with its images as neighbours, so all channels get the same copper; common lines end in a via.
- `place.py` table and geometry, `place2.py` edge strips, `place3.py` + `anneal.c` small parts and vias (length, crossings, room on BOTH sides for every via), `local.py` placement <-> routing (stop: `touch <work>/stop`; never kill by name, other agents run a `local.py` too), `hand.py` moves by hand.

**Layer decision, conflict cells of the same pattern:** signals on F, B, In4: 68; In3 open as well: 55, then two hand moves (gate resistor of phases B and C over the source-sense track): 0. All conflicts were on the outer layers, none inside: room for vias and pads is the limit, so 8 layers were not needed and would not have helped.

**Tried:** discrete divider resistors: 591 cells and stuck; arrays YC124 instead; router price settings: no effect; annealer without crossings: useless; ground pins straight into the exposed pads: helps; pin exits and two-sided vias in the annealer: decisive.

**Next:** common lines and edge strips, pours, stitching, DRC, checks, documents.
