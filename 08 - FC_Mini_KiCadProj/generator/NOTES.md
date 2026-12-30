# FC Mini rev A - state of the layout work

- 46 x 46 mm, 4 layers: fully routed. `full.sh`: 0 open connections, 0 clearance errors; DRC keeps 2 courtyard notes (J1/J2 against the 4.0 mm grommet circle of H2/H1; the 3.4 mm keep-out is met).
- What made it possible: every supply/ground pad is a router object that finds its own via place; slow nets in short pieces of In2; local placement moves with warm-started routing (`local.py`).
- Tried and dropped: USB-C on the left (no gain), converter with its input towards the centre (long battery path), 0.1 mm grid as a quick estimate (no correlation).
- Continue: copy placement.json/islands.json/routes.txt to <dir>/best.json, best.isl, best.routes and run `local.py <dir> resume <seconds> <seed>`; copy the result back, then `full.sh`.
- Open: silkscreen and artwork, `fab.py`, `mech_dxf.py`, spec document, review by a person.
