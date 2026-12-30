# ESC rev A (46 x 40 mm) - generator

**State (2026-12-30): board complete, all checks clean, production files written.**

| Step | Command |
|---|---|
| library, schematic, netlist, placement | `bash make.sh` |
| copper from the saved routes, pours, DRC, ERC | `bash full.sh` (finish.sh inside) |
| production files, Gerber audit, pictures | `bash publish.sh` |
| calculations | `dc_check.py <board> 12`, then `thermal.py <board>`; `post_checks.py`, `check_pins.py`, `calc.py` |

- `design.py` circuit, `plan.py` power copper, `routes.json` signal copper of the whole board, `state/` channel pattern (placement, order of the array elements, routes).
- Pattern: channel 4 is drawn once; 3 = turned 180 degrees round (-8.55, 0), 2 and 1 = moved by 17.1 mm. `place3.py` + `anneal.c` place the small parts, `local.py` moves and routes together, `seeds.py` and `nudge.py` close the last gaps, `assemble.py` lays the common lines and the edge strips. Router: `router.c`, built with -DNL=4 or 6 as /tmp/escm_build/router4, router6.
- Work files are in /tmp/escm_build. Stop `local.py` with `touch <work>/stop`, never by process name: other agents run a `local.py` too.

**Tried and learned**
- 6 layers: the channel closes, the common lines do not (172 conflict cells). 8 layers: closed.
- Room for vias on the outer layers is the limit, not the number of inner layers. Decisive: vias as movable two-sided parts, pin exits, and the high-side gate resistor as a bridge over the source-sense track.
- The router must count fixed copper as conflict (a "0" of the evening was false because of this) and pin 25 of the controller is not an exposed pad.
- KiCad loses ground pours when small ground areas of another priority lie on them: only vias are added there.
