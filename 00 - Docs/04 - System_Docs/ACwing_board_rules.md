# ACwing boards – layout and artwork rules

Valid for every ACwing board. Fab: PCBWay. Checked by `99 - Tools/board_audit/audit.py` on the Gerber files that are ordered; the result is beside each board as `*_audit.txt`.

## 1. Copper and drills

| Rule | Limit | FC | GPS C | Flow A | ESC 4in1 |
|---|---|---|---|---|---|
| Gap between nets | ≥ 0.11 mm | 0.118 | 0.133 | 0.120 | 0.126 |
| Gap between separate pieces of the same net | ≥ 0.106 mm | 0.109 | 0.250 | 0.241 | 0.110 |
| Track width | ≥ 0.105 mm | 0.130 | 0.150 | 0.130 | 0.130 |
| Drill | ≥ 0.2 mm | 0.2 | 0.2 | 0.2 | 0.2 |
| Via at an SMD pad | ≥ 0.106 mm away | ok, exposed pad of U1 excepted | ok | ok | ok |
| Copper to board edge | ≥ 0.25 mm | ok | ok | 0.30 | 0.30 |
| Wall between holes | ≥ 0.28 mm | ok | ok | ok | ok |
| Solder mask web (blue mask) | ≥ 0.114 mm | 0.116 | 0.14 | 0.125 | 0.130 |

Exception: the LDK130 of the flow board has pads 0.12 mm apart; its mask opens over the pad row.

**Open with PCBWay:** all vias are 0.45 / 0.2 mm, a ring of 0.125 mm. The standard table of PCBWay says 0.15 mm, the advanced table 3 mil (0.076 mm). Ask them to confirm it with the order.

The ESC 4-in-1 has 8 layers with 2 oz inside. On its inner layers the limits are wider: gap ≥ 0.20 mm (measured 0.200), track ≥ 0.15 mm (measured 0.150). Its outer layers (1 oz) follow the table. Stack-up and limits to be confirmed by PCBWay.

## 2. Artwork

- **Strokes ≥ 0.15 mm, letters ≥ 0.8 mm high.** Negative text: strokes 0.25 mm, letters 1.25 mm. Nothing printed on open copper.
- **Front of the drone** = two chevrons on the axis u = 0 at the front edge. On the back the rear one is gold.
- **Frame** white, open at the chevrons, with four gold corners. Rotor arcs at every mounting hole.
- **Connector block on the opposite side:** white plate with open letters, bracket, pin names. **On the connector side:** white letters between two plate ends, pin names at the pins.
- Vertical names read upward. Pin names are centred on their pins.
- **Logo, title and data line share one axis.** Title 1.15 mm (1.35 mm on the ESC 4-in-1), data line 0.85 mm, both lines equally wide; data fields separated by slashes.
- Test pad names 0.85 mm high, 1.4 mm from the pad centre.
- **No via drill below logo, text, tags, frame or gold.** On the two-layer boards also no track below logo and title of the same side.
- No reference designators, no outline on chip parts. Blue mask, white legend, ENIG.

The flow board differs in two points for lack of room: its frame is 0.3 mm from the edge instead of 0.65 mm, and on the sensor side the chevrons stand at the rear edge (they still point to the front).

## 3. How to check

`99 - Tools/publish.sh` writes the production files, runs the audit and stops when a rule is broken. `99 - Tools/board_audit/plot.sh <board> <folder>` audits a board before publishing.

Not covered: rev A boards of the brushed generation (FC A, ESC 1S A, GPS A, GPS B). They follow the copper rules, but their legend still has 0.12 mm strokes and their artwork is the old one.
