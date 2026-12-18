# ACwing GPS – KiCad projects (rev B and rev A)

**Project:** ACwing · **Author:** Andrea Cirillo

KiCad 10 sources of the ACwing GPS boards. The board descriptions, schematic PDFs, BoMs, JLCPCB files, Gerbers, STEP
models and board views are in [`00 - Docs/02 - GPS_Docs`](../00%20-%20Docs/02%20-%20GPS_Docs/).

| File / folder | What |
|---|---|
| `ACwing_GPS_B.kicad_pro`, `.kicad_sch`, `.kicad_pcb`, `.kicad_dru` | **rev B** (2026-12-03): ST Teseo-LIV4F / LIV3FL + Taoglas AGGBP.SLS.18A active patch on U.FL, 40 × 40 mm |
| `ACwing_GPS_B.kicad_sch.*.json` | rev B netlist check data (expected nets, no-connects) and part data for the BoM |
| `generator_B/` | rev B scripts: `build_all_gps_b.sh` rebuilds footprints, 3D models, schematic, board (placement, routing, pours), rules, DRC, fabrication files, BoM / CPL, renders and the stack check |
| `ACwing_GPS_A.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | rev A (2026-11-07): u-blox SAM-M10Q, 30 × 30 mm (previous design) |
| `generator/` | rev A scripts (build_all_gps.sh) |
| `*.pretty/`, `fp-lib-table` | project footprint library (both revisions; ACwing logos, Teseo LCC-18, U.FL, active patch outline) |
| `3d/` | STEP models, referenced as `${KIPRJMOD}/3d/...` |
