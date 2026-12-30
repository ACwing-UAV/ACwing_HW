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

**Artwork:** `silk.py` (module in `99 - Tools/artwork`), run it after `full.sh` and before the production files; it checks every name against nets and pads. Battery "BAT+" / "BAT-" on the top (the pads are only there), motors M1-M4 on both sides, programming pads C = SWCLK (top) and D = SWDIO (bottom). No room for the logo, the rotors, the card of "FC" and the name of TP2 (GND). 9 ground stitching vias were moved in the saved board with `make_room.py` (a new stitching run undoes it): (-19.5, -17.25) -> (-19.45, -17.175) 0.09 mm; (-19.5, 17.25) -> (-19.45, 17.175) 0.09 mm; (-18, -18.75) -> (-17.95, -18.675) 0.09 mm; (-18, 18.75) -> (-17.95, 18.675) 0.09 mm; (-13, -19) -> (-13.2, -19) 0.20 mm; (-13, 19) -> (-13.025, 18.925) 0.08 mm; (12.25, -19) -> (12.075, -19.175) 0.25 mm; (12.25, 18.75) -> (12.075, 18.925) 0.25 mm; (20.75, -16) -> (20.675, -15.95) 0.09 mm.
