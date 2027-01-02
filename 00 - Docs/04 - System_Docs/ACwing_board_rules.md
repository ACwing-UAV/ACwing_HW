# ACwing boards – layout and artwork rules

Valid for every ACwing board. Makers: PCBWay or JLCPCB for FC, GPS and Flow, JLCPCB for the ESC. Checked by `99 - Tools/board_audit/audit.py` on the Gerber files that are ordered; the result is beside each board as `*_audit.txt`.

## 1. Copper and drills

| Rule | Limit | FC | GPS | Flow | ESC |
|---|---|---|---|---|---|
| Gap between nets | ≥ 0.11 mm | 0.110 | 0.150 | 0.120 | 0.150 |
| Gap between separate pieces of the same net | ≥ 0.106 mm | 0.250 | 0.200 | 0.250 | 0.162 |
| Track width | ≥ 0.105 mm | 0.120 | 0.150 | 0.130 | 0.150 |
| Drill | ≥ 0.2 mm | 0.2 | 0.2 | 0.2 | 0.3 |
| Via at an SMD pad | ≥ 0.106 mm away | ok, exposed pad of U1 excepted | ok | ok | ok, exposed pads of drivers and controllers excepted |
| Copper to board edge | ≥ 0.25 mm | 0.299 | 0.299 | 0.300 | 0.300 |
| Wall between holes | ≥ 0.28 mm, ESC 0.20 mm | 0.350 | 0.450 | 0.383 | 0.235 |
| Solder mask web (**black** mask since 2027-01-01) | ≥ 0.13 mm at 1 oz, 0.20 mm at 2 oz (ESC) | 0.130 | 0.140 | 0.135 | 0.200 |

Measured on 2026-12-31 on the production files of the current boards, all rev A; ESC and mask webs on 2027-01-01.

Exception: the LDK130 of the flow board has pads 0.12 mm apart; its mask opens over the pad row.

**Via pads, since 2026-12-31:** hole 0.2 mm; pad 0.50 mm on GPS and Flow (ring 0.15 mm, standard at PCBWay), 0.46 mm on the FC and where there is no room (ring 0.13 mm, advanced class: ask with the order), on the ESC hole 0.30 mm and pad 0.45 mm (JLCPCB, filled and capped). Tool: `99 - Tools/via_ring.py`.

**Both makers:** FC, GPS and Flow keep the rules of PCBWay and JLCPCB. JLCPCB asks 0.25 mm between pieces of one net: only the GPS has one place with 0.200 mm. Letters of 0.8 mm are below the 1.0 mm of JLCPCB: possibly less sharp, no effect on the function.

The ESC (46 × 44 mm since 2026-12-31) has 6 layers, 2 oz outside and inside (since 2027-01-01), and is made by JLCPCB. On its inner layers the limits are wider: gap ≥ 0.20 mm (measured 0.200), track ≥ 0.15 mm (measured 0.160). On its outer layers JLCPCB asks 0.15 mm for gap and track (measured 0.150, the values of the table).

## 2. Artwork

**Common system since 2026-12-30**, for FC, ESC, GPS, Flow and all later boards. Drawn by `99 - Tools/artwork/` and the `silk.py` of each board; the sizes stand in `art.py`.

- **Order of priority:** pin names, connector plates, flight direction and brand, decoration. What has no room is left out and reported, never squeezed in.
- **Limits:** strokes >= 0.15 mm, letters >= 0.8 mm, open letters 1.25 mm with 0.25 mm strokes; ink >= 0.15 mm from mask openings and >= 0.8 mm from the edge where the rim runs; no drill below ink or gold.
- **One typeface:** pin names 0.8 mm, board name 1.25 mm, data line 0.85 mm (key figures / REV), both lines equally wide.
- **Pin names** at the pins. Where parts stand too close: a list beside the connector **in the order of the pads on the board, as seen from the printed side** - a horizontal connector from left to right (long ones in two lines), a vertical one in one column from top to bottom. The triangle marks pin 1, at the connector and in the list; it is left out where it would point at two pins.
- **Check of the names:** `silk.py` compares every name, list and triangle with pad positions and nets and ends with an error when one does not fit.
- **Connector name, one rule:** a horizontal card (white letters between two cut plate ends), the same size for all connectors of a board, stands 0.5 mm beside the outer short end of its connector - the end that faces away from the neighbouring connector, the front end when there is none - on the axis of the connector body as far as the board edge allows; mirrored pairs are exact mirror images. Exceptions: FC, QWIIC A 2.05 mm away (C55 and C56 stand in between) and USB 1.05 mm towards the front (LED names), AUX upright on the bottom (2.7 mm between J6 and C76–C78); Flow, one common card between its two connectors (1.2 mm to the edge outside).
- **Pin 1 of a connector, one standard:** triangle at the end of the pin row beside pin 1, pointing along the row at the pad, 0.6 mm from it, same size on all boards. Exception: ESC, see below.
- **Dense boards (FC, choice of the owner):** names of connectors, LEDs, test and solder pads, pin 1 of the connectors, board name with revision, logos, flight direction, rotors and edge; no pin lists, no marks at ICs, no polarity bars.
- **Power board (ESC, 46 × 44 mm):** first the polarity, "BAT+" and "BAT-" with large signs in front of their pads, then the motors M1-M4 between pads and edge at the same place on both sides, as "A - M4 - C" with every phase letter in front of its own pad (B = middle pad), then the rest. Programming pads with one letter: C = SWCLK, D = SWDIO. Exposed gold only on ground, at least 0.5 mm from battery and phase copper and 0.33 mm from the centre of a via. Rim and echo as on the FC, at all four corners, the same figure on both sides. One white arc at every hole, towards the corner (radius 4.3 mm, 94 degrees). On the bottom the drone of the logo stands without the wordmark, because the strip is 4 mm high. Exceptions: the card "FC" stands beside the contacts of J1, the triangle at pin 1 of J1 is smaller (0.85) and nearer (0.2 mm), because fiducial and hole stand close by.
- **Exceptions for JLCPCB, only the ESC (made there; all its vias are filled with resin and capped):** ink may cross vias where no other place is free, gold never; letters >= 1.0 mm instead of 0.8 mm; ink >= 0.15 mm from mask openings as everywhere. Set per board: `SETUP = {'capped': True, 'letter': 1.0}` in `silk.py`, `--jlcpcb` for the audit. The PCBWay boards keep the rules above.
- **Front of the drone:** two white chevrons on the axis; small ones where the axis is narrow, else one pair in both front corners.
- **Rotors:** arcs round the mounting holes, **all white, no bare copper (owner, 2027-01-01)**, one outside and two inside, in equal pairs, no other element between them. Without room (FC): one blade outside and two inside, 0.38 mm wide at 3.74 mm radius, just beyond the grommet and the same at every hole.
- **Edge: gold rim with white echo (choice of the owner).** Rim of exposed ground copper, 0.2 mm wide, 0.31 to 0.51 mm from the edge, ends cut at 45 degrees. The figure is worked out once per board: what blocks it on one side, left or right, opens it everywhere, so both sides carry the same symmetric rim. The echo is a 0.22 mm white line inside the rim, 0.78 mm from the edge, round the corners only (9 to 14 mm long where the parts allow it). No end inside a rounded corner, no piece under 8 mm, no metal at antennas. For an unbroken rim keep ground copper along the edge, drills >= 0.61 mm and pads >= 0.7 mm from it.
- **Vias:** ground stitching vias may move up to 0.5 mm for the artwork with `make_room.py`, which knows the limits (parts, signal vias, compass, converter) and lists each move. Nothing else in the copper changes.
- **Logo** from `logo_9mm.kicad_mod`, scaled only, >= 5.4 mm high (below that its strokes fall under 0.15 mm).
- No reference designators, no part outlines. Bar = cathode. Black mask, white legend. Finish OSP on all boards (owner, 2027-01-01): test and wire pads get paste where that side is assembled; "gold" below and above means bare copper, which turns brown with time. The bottom of the Flow board has no assembly: tin its test pads by hand before use, and clean the two screw pads.

**Before 2026-12-30** (archived FC B and ESC 4-in-1): white frame 0.65 mm from the edge with gold corners, reversed plates and pin blocks on the side opposite the connector, title 1.15 mm (1.35 mm on the ESC), test pad names 0.85 mm.

## 3. How to check

`99 - Tools/publish.sh` writes the production files, runs the audit and stops when a rule is broken. `99 - Tools/board_audit/plot.sh <board> <folder>` audits a board before publishing.

Not covered: archived boards of the brushed generation (FC A, ESC 1S A, GPS A, GPS B). They follow the copper rules, but their legend still has 0.12 mm strokes and their artwork is the old one.
