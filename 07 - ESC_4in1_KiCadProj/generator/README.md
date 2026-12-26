# ESC 4-in-1 rev A: generator

The board is made from these sources; the KiCad files are the result.

| Step | Command | What it does |
|---|---|---|
| 1 | `bash build.sh` | library, schematic, netlist, placement, planned power copper (`plan.py`), routing (`router.c`, starts from `routes.json`) |
| 2 | `bash post.sh` | ground stitching, slivers, artwork (`silk.py`), copper check, DRC, ERC |
| 3 | `python3 dc_check.py ../ACwing_ESC4in1_A.kicad_pcb [2oz]` | drop, loss and via currents at 4 × 25 A |
| 4 | `bash "99 - Tools/publish.sh" "07 - ESC_4in1_KiCadProj" ACwing_ESC4in1_A "00 - Docs/05 - ESC_4in1_Docs" 1300` | production files, audit, STEP, pictures |

- `design.py` is the circuit (single source for schematic and BoM), `placement.json` the positions.
- `routes.json` holds the finished routes. After a change of parts the router keeps every route that still fits. **It does not see a new planned via on an old route**: name such nets in `SKIP`, for example `SKIP='^SW' bash build.sh`; the DRC finds the rest. Save the result with `save_routes.py`.
- Router settings: `ROUTER_IT` passes, `ROUTER_PRES0` first price of an overlap (3 for a warm start), `ROUTER_HIST`, `ROUTER_GROW`.
- Work files go to `/tmp/esc4`. `KLIB` is a checkout of the KiCad footprint library.
