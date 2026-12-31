# FC board generator

The KiCad project in the parent folder is built from these files. Board size: `size.py` (46 mm; `FCM_SIZE=48` for a 48 x 48 mm variant, which needs its own placement and routes).

| File | Role |
|---|---|
| `design.py` | circuit: parts, pins, nets, order codes |
| `pinmap.py` | writes the pin map document from `design.py` |
| `size.py` | board size, the one parameter of the outline |
| `plan_place.py` | placement: tested blocks, coordinate descent, ejection moves; `place.py` holds the electrical neighbours |
| `placement.json`, `islands.json`, `routes.txt` | finished placement, first In2 areas and routes (result of `local.py`) |
| `prelayout.py` | hand-planned copper: converters, battery path, USB pair, slot, keep-outs, vias of the current-carrying pads |
| `islands.py`, `split.py` | 3.3 V and 5 V areas of In2: before routing (from pads), after routing (from the real vias) |
| `route_plan.py`, `negotiate.py`, `router.c` | nets, widths, layers; grid router with negotiated congestion |
| `local.py` | moves one part, re-routes what it touches, keeps improvements; `judge.sh`: quick routing probe of a placement |
| `widen.py`, `finish.py`, `spokes.py` | power pours, ground stitching, thermal spokes |
| `fixzones.py` | puts the no-copper areas of footprints to their place |
| `copper_check.py`, `angle_check.py`, `verify.py`, `dc_check.py`, `emi_check.py`, `drc_list.py` | checks |
| `view_copper.py`, `view_place.py` | pictures |
| `silk.py` | legend and gold, with the common module `99 - Tools/artwork` |
| `fab.py`, `mech_dxf.py` | production files and mechanical outline |

`bash full.sh` builds and checks everything (about 3 minutes). **The board in the project folder goes further: the changes of 2026-12-31 were made in the saved file (`NOTES.md`). Do not build over it.**
Needs `cad` (text-to-cad), gcc, numpy, scipy, shapely, opencv and pyamg.
