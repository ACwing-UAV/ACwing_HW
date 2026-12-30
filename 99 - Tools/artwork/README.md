# Common artwork

`art.py` typeface, plates, pin lists, chevrons, logo, rotors, gold rim and the collision check; `board.py` reads the board file; `view.py` quick picture. Needs Python with shapely and numpy.

**After a layout change:** `python3 "<board folder>/generator/silk.py"`. It removes the old legend (also the outlines in the footprints and the library), computes the free areas again, moves or drops elements and lists them. Every pin name, list and pin 1 triangle is compared with the pads and nets of the board (a new name needs a line in `NETS`). Exit code 1 = a rule is broken. Copper, vias and parts are never touched. Then run `99 - Tools/board_audit/plot.sh <board> <folder>` and the DRC.

**No room because of ground stitching vias:** `make_room.py <silk.py> <board>` moves them aside (0.5 mm at most) and lists each one. Then refill the zones, run `silk.py`, DRC and the copper check. Only by hand and only once per layout: a new stitching run undoes it.

**ESC Mini:** copy `silk_esc_mini.py` to its generator folder as `silk.py`. It follows the cut corners by itself (tried on the unfinished layout of 2026-12-30). To do there: names of the battery, motor and test pads with `pad_name` / `pad_row`, and room for the name - the back now has no free place for logo and board name: about 9 x 10 mm without vias, or 7.5 x 3 mm for the name alone.
