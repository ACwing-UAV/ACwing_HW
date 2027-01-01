# ESC rev A (46 x 44 mm, 6 layers, JLCPCB) - generator

**State (2026-12-31): board, artwork and production files (for quotation) complete, all checks clean.** The 8-layer board (46 x 40 mm) is in the git history (branch claude/esc-mini-a).

| Step | Command |
|---|---|
| routers | `gcc -O3 -march=native -DNL=5 -o /tmp/escm6/router5 router.c -lm` (pattern of one channel: `-DNL=4`, router4) |
| library, schematic, netlist, placement | `bash make.sh` |
| copper from the saved routes, pours, DRC, ERC | `bash full.sh` (finish.sh inside) |
| calculations | `dc_check.py <board> 12`, then `thermal.py <board>`; `post_checks.py <board>`, `check_pins.py`, `calc.py` |
| bare metal of the MOSFETs against copper and neighbours | `metal_check.py <board>` |
| checks on the Gerber files | `99 - Tools/board_audit/audit.py <folder>`, `jlc_check.py <folder>` |
| production files (6 layers, LCSC numbers) | `99 - Tools/publish.sh` |
| pictures | `99 - Tools/render/render.sh` |

- `design.py` circuit with the LCSC numbers, `plan.py` power copper, `routes.json` signal copper of the whole board, `state/` channel pattern and the start of the common lines.
- Pattern: channel 4 is drawn once; 3 = turned 180 degrees round (-8.55, 0), 2 and 1 = moved by 17.1 mm. This holds for controllers, drivers and small parts only.
- **MOSFET columns (2026-12-31):** 5.60 mm apart, not in step with the pattern (`plan.PH`, `plan.COL0` = columns of the pattern). The tracks beside the rows were moved by hand in `routes.json`; `state/best.routes` still ends at the old columns, so `assemble.py` and `commons.py` no longer give the finished board. `routes.json` is the only valid source. A free search for these tracks with the router did not close (404 conflict cells); shifting them by hand did.
- Common lines: `commons.py <seconds> <seed> <tag> [start json]` searches, a few channel nets near a knot may move; result `<tag>.routes`. Then `spread.py <in> <out>`: shifts inner tracks by up to 0.08 mm, because the 0.05 mm grid cannot give 0.36 mm pitch (0.16 track + 0.20 gap) exactly. Without it the search does not close.
- `links.py <seconds> <seed> <tag> <start routes> <nets>` searches a set of nets while everything else stays; `polish.py` then lays them again one by one with a high price on the ground layers In3 and In4 (this lowered the compass field from 14.6 to 14.0 µT). Set `IGAP=.212 IWID=.15 GND4=1` and a router built with `-DEX=.02` (`ROUTER_EXE`), then `spread.py <in> <out> .09`.
- `copper.py apply` makes inner tracks 0.20 mm wide where there is room, 0.16 mm elsewhere.
- Work files are in /tmp/escm6 (`ESC_WORK`). Stop a search with `touch <work>/<tag>.stop`, never by process name.

**Six layers: why it closes now**
- The common lines (3V3, 10 V, CUR, TLM, battery voltage, M1-M4) run on In2 in the middle strip. The MOSFET rows get the battery from the right strip (shunt R1 front, R2 rear), so the middle does not need the battery plane. Without In2 for the lines four nets are unreachable; the earlier arrangement kept 172 conflict cells.
- In2 in the middle is filled with battery copper, not ground: ground vias would get rings there and break the gaps.
- **Battery entry (2027-01-01):** R1, BAT+, R2 in one line on the bottom, BAT- on the top 3.45 mm further to the rear, J1 on the top in front, amplifier on the top at the rear. No via carries current before the shunts. The FC lines run on F below J1 (`plan.LINK`) and go inside beside the wire pad; the rest of the strip is by hand in `routes.json`. GND vias have rings on In3 and In4 in the middle of the strip: keep 0.53 mm (ring 0.5 mm) from tracks there.
- **2 oz outside (2027-01-01):** 0.15 mm track and gap. `compact.py` opens gaps for the whole board at once and is the tool of choice after a change of the rules; `relax.py` is the older, slower search. The strip right of u 16.95 and the planned copper stay fixed in both: redraw `plan.LINK` by hand.
- Test pads, divider R91/R92/C91 and the TVS moved so that the logo has the left strip.
- Vias in the MOSFET pads: not possible without blind vias. The upper drain tab (VBAT) lies exactly over the lower drain tab (phase), the source pads likewise; every through via would short them. Gain: none.
- TVS moved 0.25 mm inwards: with the largest body it stood over the edge.

**Tried and learned**
- Room for vias on the outer layers is the limit, not the number of inner layers. Decisive: vias as movable two-sided parts, pin exits, and the high-side gate resistor as a bridge over the source-sense track.
- The router must count fixed copper as conflict (a "0" of the evening was false because of this) and pin 25 of the controller is not an exposed pad.
- Solder mask is no insulation: `plan.KEEP` holds the bottom copper free below the drain bars; the battery vias between the columns start at |v| = 8.35 mm.
- KiCad loses ground pours when small ground areas of another priority lie on them: only vias are added there.

**Artwork:** `silk.py` (module in `99 - Tools/artwork`), run it after `full.sh` and before the production files; it checks every name against nets and pads. JLCPCB options are set in it: vias filled and capped, letters >= 1.0 mm. Audit with `plot.sh <board> <folder> --jlcpcb`.
- **No copper was changed for it, no ground via moved.** The ground copper along the slanted edges starts 0.31 mm from the edge and the nearest via stands 0.88 mm from it, so the gold rim fits as it is.
- On the board: BAT+ / BAT-, M1-M4 on both sides, FC with pin 1, C and D, V10, "ESC 3-6S / REV A", direction arrows, logo 5.5 mm on the left strip of the top, the drone of the logo on the bottom, rim with echo at four corners, one arc per hole.
- No room: whole logo on the bottom, full rotors (fiducials, MOSFETs and capacitors stand in the other sectors).

**Corners (2026-12-31):** radius 3.5 mm as on the FC instead of the 7 mm cut; `plan.OUTL`, `build_board.py`. Tracks and parts unchanged; only ground stitching vias, ground pour, fiducials (now in the corners) and artwork are new. The rim strip without vias is 1.12 mm wide (gold rim and echo), the ring 3.45-4.95 mm round the holes is kept free for the gold arcs. After `full.sh` and `silk.py` convert the project with `project downgrade --target 10.0`.

**Programming pads (2026-12-31):** all on the bottom (TP11-TP42 with the number of the motor, supply TP4 and TP5); the SWCLK tracks end there, their vias and the top pads are gone. The whole board comes out of `make.sh` + `full.sh`, then `silk.py`. On the top there is no way for SWDIO between the drivers (searched).
- **0.30 mm holes everywhere (2027-01-01):** `relax.py` closes small gaps after a change of the rules (rewrites `routes.json`), then `make.sh`, `full.sh`. The last places were set by hand: BA2, M2C, GHC2 near u 7.4, v 3.3.
