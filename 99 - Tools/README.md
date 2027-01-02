# Tools

| Folder or file | What | State |
|---|---|---|
| `publish.sh` | checked board → KiCad 10 files, production package for PCBWay and JLCPCB, audit, schematic, outline, STEP | current |
| `jlc_fab.py`, `jlc_parts.py` | parts and positions for JLCPCB, table of the LCSC numbers (stock of 2026-12-22) | current |
| `check_package.py` | do the position files lie on the copper of the Gerber files | current |
| `check_step.py` | is every part of the board in its STEP file; `publish.sh` stops when one is missing | current |
| `via_ring.py` | largest via pad that fits | current |
| `board_audit/` | rules of [ACwing_board_rules.md](../00%20-%20Docs/04%20-%20System_Docs/ACwing_board_rules.md) measured on the Gerber files | current |
| [`artwork/`](artwork/README.md) | common legend and gold of all boards | current |
| [`render/`](render/README.md) | photorealistic pictures of the documents | current |
| [`antenna_check/`](antenna_check/README.md) | effect of the ESC cable on the Bluetooth antenna | current |
| `propulsion/` | figures of motors and propellers for Mech B1 | current |
| [`route45/`](route45/README.md) | tracks at 0, 45 and 90° | done, kept |
| [`outputs/`](outputs/README.md), `esc4in1/` | scripts of the archived boards | history |

The generator of each board is in its KiCad project.
