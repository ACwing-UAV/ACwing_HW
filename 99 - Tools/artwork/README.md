# Common artwork

`art.py` typeface, plates, pin lists, chevrons, logo, rotors, gold rim and the collision check; `board.py` reads the board file; `view.py` quick picture. Needs Python with shapely and numpy.

**After a layout change:** `python3 "<board folder>/generator/silk.py"`. It removes the old legend (also the outlines in the footprints and the library), computes the free areas again, moves or drops elements and lists them. Every pin name, list and pin 1 triangle is compared with the pads and nets of the board (a new name needs a line in `NETS`). Exit code 1 = a rule is broken. Copper, vias and parts are never touched. Then run `99 - Tools/board_audit/plot.sh <board> <folder>` and the DRC.

**No room because of ground stitching vias:** `make_room.py <silk.py> <board>` moves them aside (0.5 mm at most) and lists each one. Then refill the zones, run `silk.py`, DRC and the copper check. Only by hand and only once per layout: a new stitching run undoes it.

**Options of the board house:** `SETUP` in `silk.py`: `capped` (all vias filled and capped, ink may cross them), `letter` (smallest letter). Only the ESC uses them (JLCPCB).

**A new board:** copy the `silk.py` of the most similar one: FC (dense), ESC (power board with cut corners, wire pads), GPS (much room), Flow (small).
