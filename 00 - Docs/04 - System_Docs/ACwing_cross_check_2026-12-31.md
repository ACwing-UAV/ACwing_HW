# ACwing cross-check: electronics, mechanics, firmware (2026-12-31)

Boards FC, ESC, GPS, Flow rev A, frame Mech B1, firmware main b023be8. Four independent reviews (UAV system, power electronics, digital electronics, mechanics), findings of weight verified again. Nothing has been built or measured. Not read by the reviewers: four mechanical notes of the claude.ai project (reply to electronics, screw change, weight study, review A).

**Result: no error in schematic or layout stops an order.** Two parts were changed before the order. The FC link of the ESC was moved out of the Bluetooth zone (section 2).

## 1. Corrected in this repository

| Board | Change | Why |
|---|---|---|
| ESC | C14, C24, C34, C44: 4.7 → **10 µF** 25 V 0603 (GRM188R61E106MA73D, C91606) | TI asks for at least 10 µF at GVDD of the DRV8300 |
| FC | D1 SMAJ26A → **SMAJ30A**, same package | same voltage as the TVS of the ESC: both clamp together and the 2 A fuse of the FC can blow in flight |
| FC | R70, 10 kΩ from WB_BOOT0 to ground, on the top at (−13.55, 9.8) | BOOT0 of the Bluetooth module had no defined level until the H7 runs |
| ESC | All SWD pads, 3.3 V and ground on the bottom | a programming fixture has to touch one side only |
| ESC | STEP and DXF added | needed for the adapter |
| Documents | ESC settings and assembly rules, compass, cable, Bluetooth programming, GPS address on the Flow page | contradictions between documents |

Checks repeated after all changes: ESC 0 findings in DRC, ERC and parity; FC the same 3 courtyard overlaps and 2 library notices as before, known and explained in its specification, no open connection, ERC and parity 0.

## 2. ESC cable under the Bluetooth antenna

In the first layout J1 of the ESC, its plug and 52 mm² of ESC copper lay in the zone the FC keeps free for the antenna, 13.5 mm below the module. Bluetooth is the only control and kill link indoors.

**Decision of the owner (2026-12-31): J1 moves to the right edge, between the battery pads. Done.** The zone of the antenna is free of plug and cable. **The same evening he moved it to the front of both pads:** short pads side by side, no lead across the plug. The column on the right below is the state before that; the present figures are in the ESC specification, section 4.

Effect on the antenna by a rough model (`99 - Tools/antenna_check`), against a stack without the link: mean −0.2 dB, weakest directions +0.5 dB; at the left edge it was −2 dB, at most −4 dB there. Only the differences count; measure the signal strength on the first stack and fly with the ELRS receiver as second kill link (firmware item 5).

| ESC, calculated | J1 left | J1 right |
|---|---|---|
| Current per motor, 24 kHz, 85 °C, wash / closed stack | 12.6 / 8.4 A | 12.5 / 8.4 A |
| 55 A from 40 to 110 °C | 2.5 s | 2.4 s |
| Field at the FC compass, 13.5 mm, 48 A | 14.1 µT | 14.0 µT |
| Longest motor signal | 40 mm | 47 mm (M4) |
| Same-net gaps below 0.25 mm | 17 | 8 |

## 3. Firmware, before the first flight

**All eight points are in firmware main since 2026-12-31**; to be accepted on the first boards: [handover](ACwing_revA_HANDOVER_FW.md), sections 3 and 4. The list is kept as the record of the check.

| # | Item | Evidence |
|---|---|---|
| 1 | **Compass matrices wrong on every board** (left-handed sensor, determinant must be −1); calibration tool cannot find it. Heading 180° off on the bench board, wrong when tilted on FC and GPS (which axis: open) | ST forum and code; reproduced with `magcalib.py` on synthetic data. FC firmware handover, section 3 |
| 2 | Own board folder and letter for the FC before the first board is programmed | `boot/board_id.py`, `release_list.py:40` |
| 3 | `BOARD_CUR_V_PER_A` 0.016 → 0.0147 and `CUR_ZERO_MAX_V` 0.120, since the FC has R71 and R72; also `battery.md`, `test_batt.c` | ESC 15 mV/A |
| 4 | New IMU matrices, both IMUs are on the bottom | FC firmware handover |
| 5 | Kill switch of the radio must act whenever its link is valid, not only when the radio has control | `rc_switches.c`, `arm_edge()` |
| 6 | Drivers for buzzer and red LED; without them no low-battery warning without the app | only in the pin table |
| 7 | AM32: own target and settings; low-voltage cut-off and current limit **off** | ESC specification, section 6 |
| 8 | Link lost: factory setting climbs to 30 m. Land instead for the first flights | `fsAppLong`, `fsRadio`, `rthAlt` |

Later: bidirectional DShot, CRSF telemetry, moving notch filter, pass-through for the AM32 tool.

## 4. Mechanics, before the assembly

| # | Item |
|---|---|
| 1 | ESC holes: nylon only, at most Ø 6.8 mm. Metal can join battery and motor phase |
| 2 | FC cable: single wires, half a twist, meter check. Laid flat it puts the battery on M4 |
| 3 | Adapter 45 → 30.5 mm: posts in the core do not fit. Pre-assembled adapter, about 3.6 g, ESC underside at least 5.0 mm above the plate |
| 4 | Standoffs 12 mm between ESC and FC; the parts list leaves about 7 mm. Cover 6.5–7.2 mm higher and redrawn |
| 5 | GPS: arches and cover do not fit the 50 mm board; link strips 45 → 30.5 mm, about 2 g, new fixing of the cover |
| 6 | 470 µF at the ESC pads, not at the plug |
| 7 | FC grommets at most 0.8 N/mm per corner (the lighter FC moves the resonance to 96 Hz); ESC rigid |
| 8 | Cable clip at the front right corner (propeller, wires of M2); receiver seat forward past v = 22 mm |
| 9 | Air openings between ESC and FC; ASA or PC instead of PETG next to the ESC |
| 10 | Mass outdoors 244–255 g: weigh before counting on less than 250 g |

Outdated: Mech B1 handover and plan, mechanics README and parts list (old boards), firmware `vehicle-model.md` (3 inch propeller, 55 mm lever).

## 5. Bench rules

- Laboratory supply only with motors standing still; spinning motors on a battery.
- Program and set every ESC before stacking.
- In still air the ESC carries only 3.2 A per motor at 24 kHz: fan during bench runs.
- Reverse polarity destroys the ESC: keyed connector, first power-up with limited current.

## 6. Checked and found right

Motor order and rotation from the ESC pads to the mixer; J1 to J1 pin order; I²C addresses and pull-ups; H7 pins, timers and DMA; AM32 pins; TVS against all parts; regulators; gates off in reset; no motor current through the FC; heights of the stack with 12 mm standoffs.

Handovers: [firmware](ACwing_revA_HANDOVER_FW.md), [mechanics](ACwing_revA_HANDOVER_MECH.md).

## 7. Open

- Which ESC flies first: the parts list still names a commercial one, with its own current scale and pin order.
- JLCPCB: stack-up, 8 places of same-net copper below 0.25 mm. The stock is settled: see the production review.
- Switching spikes of the ESC: to be measured on the first board.
