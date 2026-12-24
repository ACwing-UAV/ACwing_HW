# FC board generator

The KiCad project in the parent folder is built from these files.

| File | Role |
|---|---|
| `design.py` | circuit: parts, pins, nets, order codes |
| `placement.json` | position of every part, board frame in mm (u right, v to the front) |
| `place_opt.py` | finds places for the small parts, both sides (rewrites `placement.json`) |
| `prelayout.py` | hand-planned copper: pours, power islands, slot round the magnetometer, USB pair, supply vias |
| `route_plan.py` | nets to route, with priority, width and layer cost |
| `router.c`, `negotiate.py` | two-layer router with rip-up and re-route; keeps vias off the pads and signals away from the sensors |
| `finish.py` | removes dangling copper, adds ground stitching |
| `silk.py` | silkscreen |
| `fab.py` | production files for PCBWay: Gerber zip, BoM, centroid, assembly drawing |
| `mech_dxf.py` | mechanical outline (DXF) for the frame design |
| `copper_check.py` | PCBWay rules the DRC does not cover (same-net gaps, vias in pads) |
| `dc_check.py` | voltage drop, current density, field at the magnetometer |
| `emi_check.py` | copper under the sensors, fast nets nearby |

`bash full.sh` builds and checks everything (about 6 minutes); `bash post.sh` repeats only the finishing pass.
Needs `cad` (text-to-cad), gcc, numpy, scipy, shapely, opencv and pyamg.
