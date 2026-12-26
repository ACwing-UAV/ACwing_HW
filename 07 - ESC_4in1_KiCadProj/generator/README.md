# ESC 4-in-1 rev A: generator

The board is made from these sources; the KiCad files are the result.

| Step | Command | What it does |
|---|---|---|
| 1 | `bash build.sh` | library, schematic, netlist, placement, planned copper (`plan.py`: power areas and the drawn fan-out of the drivers), routing (`router.c`) |
| 2 | `bash finish.sh` | finished board from the saved routes: planned copper, `routes.json` as it is, stitching, artwork (`silk.py`), copper check, DRC, ERC |
| 3 | `python3 dc_check.py ../ACwing_ESC4in1_A.kicad_pcb` | drop, loss, via currents and magnetic field at 4 × 25 A |
| 4 | `bash "99 - Tools/publish.sh" "07 - ESC_4in1_KiCadProj" ACwing_ESC4in1_A "00 - Docs/05 - ESC_4in1_Docs" 1300` | production files, audit, STEP, pictures |

- `design.py` is the circuit (single source for schematic and BoM), `placement.json` the positions (`place.py` first, `refine.py` for the small parts).
- **To rebuild the same board use `finish.sh`** after the placed board of step 1 exists in `/tmp/esc4`. The router works on a 0.05 mm grid; `routes.json` holds tracks that `nudge.py` moved off that grid to meet every gap.
- To change a few nets only: `ROUTER_FIX=1 python3 copper.py <board> route <routes.json> '^(NET1|NET2)$'`. All other routes stand as they are. Then `save_routes.py`, merge into `routes.json`, `nudge.py`, `finish.sh`.
- Router settings: `ROUTER_IT` passes, `ROUTER_PRES0` first price of an overlap, `ROUTER_HIST`, `ROUTER_GROW`, `ROUTER_SEED` (changes the order of the nets in every pass).
- Work files go to `/tmp/esc4`. `KLIB` is a checkout of the KiCad footprint library.
