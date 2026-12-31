# ACwing Flow rev A – KiCad project

**Project:** ACwing · **Author:** Andrea Cirillo

KiCad sources of the ACwing Flow rev A board (KiCad 10 project files, 2026-12-24). The board description, schematic PDF, BoM,
production files, Gerber, STEP and board views are in [`00 - Docs/03 - FLOW_Docs`](../00%20-%20Docs/03%20-%20FLOW_Docs/).

| File / folder | What |
|---|---|
| `ACwing_Flow.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | project, schematic, routed PCB |
| `*.kicad_sym`, `*.pretty/`, `fp-lib-table`, `sym-lib-table` | project library (symbols, footprints, ACwing logos) |
| `3d/` | STEP models, referenced as `${KIPRJMOD}/3d/...` |
| `generator/` | `make.sh` builds and checks schematic and board, `99 - Tools/publish.sh` writes the production files |
