# ACwing rev A stack – handover to the mechanics (ESC, FC, GPS in Mech B1)

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-31 · Replaces the board data in `ACwing_frame_B1_mechanical_handover.md` (55 × 55 mm boards). Nothing has been built.

**[D]** decided by the owner, **[M]** measured on the CAD data, **[C]** calculated, **[E]** estimate. Every board: origin = centre, u = right, v = front, seen from above, mm.

## 1. Boards

| | ESC | FC | GPS |
|---|---|---|---|
| Outline [D] | 46 × 44, radius 3.5 | 46 × 46, radius 3.5 | 50 × 50, radius 3.5 |
| Thickness | 1.6 | 1.0 | 1.0 |
| Holes on 30.5 × 30.5 [D] | Ø4.0 | Ø4.0 | Ø3.2 |
| Hardware at the hole, at most | **Ø6.8, nylon only** | Ø7.8, not magnetic | top Ø6, nylon |
| Highest part above / below [M] | 2.95 / 1.8 | 4.25 / 5.2 | 8.3 / 2.95 |
| Mass | 14.9 g without leads [C] | 11 g [E] | 25 g [C] |
| 3D, outline | `ACwing_ESC.step`, `ACwing_ESC_mech_outline.dxf` | `ACwing_FC.step`, `ACwing_FC_mech_outline.dxf` | `ACwing_GPS.step`, `ACwing_GPS_mech_outline.dxf` |

Details of the FC: `ACwing_FC_HANDOVER_MECH.md`. MOSFETs, chips, coils and shunts in the STEP of the ESC are plain boxes.

## 2. ESC

| Item | Place |
|---|---|
| Motor pads, top and bottom | front edge v 16.4 … 19.8: M4 u −11.5 … −0.2, M2 u 0.2 … 11.5; rear edge the same: M3 left, M1 right |
| BAT+ / BAT− , top | right edge u 18.7 … 22.2: v 2.9 … 9.1 / v −12.8 … −6.6 |
| J1 to the FC, top | left edge, v 2.5 … 13.5, pin 1 in front (v 11.5), plug to the left |
| Coils, bottom | left edge, v −6.7 … −2.5 and 8.4 … 12.6, 1.8 high |

- **Metal at the holes can join battery and motor phase**: the MOSFET lands start 3.40 mm from the axis, battery on the top, a phase on the bottom. Use nylon and a bush 4.0 / 3.0.
- Mount the ESC rigidly.
- Capacitor 470 µF 35 V at BAT+ / BAT−, leads at most 20 mm: provide a holder there.
- Calculated board temperature 71–85 °C at high load: ASA or PC next to it, no PETG.

## 3. Stack

| From below | mm |
|---|---|
| ESC underside above the plate | at least 5.0 |
| Standoffs between ESC and FC [D] | **12**, plus the grommet; the present parts list leaves about 7 |
| FC on grommets | at most 0.8 N/mm per corner: resonance below 90 Hz |
| Cover | 6.5–7.2 higher than today |

- **Adapter 45 → 30.5 mm**, assembled beforehand, about 3.6 g [E]. Posts inside the core do not fit: the hole axis is 1.16 mm from the wall of the bay.
- The 45 mm screws stay, they hold the arms; their nuts lie partly under the ESC.
- GPS: the arches (v 17 … 21.6) and the cover posts do not fit. Link strips 45 → 30.5 below the GPS, about 2 g [E]; new fixing for the cover.
- Air: openings in the gap between ESC and FC. In still air the ESC carries only 3.2 A per motor.

## 4. Cable FC – ESC

- Eight single silicone wires, JST-SH 8 at both ends, **pin 1 to pin 1**, about 60 mm; length after a mock-up.
- It leaves the FC at the front edge and enters the ESC at the left edge. **Laid flat it arrives reversed and puts the battery on M4, which destroys the FC.** Half a twist, then check all eight wires with a meter.
- Path: down at the ESC plug, below the ESC level, round the front left corner, up to the FC. This also costs the least at the Bluetooth antenna (`99 - Tools/antenna_check`).
- A clip is needed: the front left propeller passes at 8–9 mm.

## 5. Keep free

- Bluetooth antenna: left edge of the FC, no metal, carbon or battery in u −48 … −20.4, v −6.6 … 13.4. Only the cable of section 4 may pass.
- Compass of the FC at (−20.0, −20.4), of the GPS at (0, 21.75): no steel, no battery lead, no magnetic buzzer.
- Barometer of the FC at (−19.25, −9.0): soft foam, no airflow.
- ELRS receiver: its seat (v 18.8 … 31.8) collides with the ESC and the motor wires; move it forward past v 22 plus the wire bend.
- microSD at the right edge of the FC and USB-C at the rear must stay reachable.

## 6. To do

1. Adapter, GPS strips, cover, receiver seat, cable clip, capacitor holder.
2. Parts list: 12 mm standoffs, nylon, grommets, boards.
3. Mass: 244–255 g outdoors [E]; weigh before counting on less than 250 g.
4. Tap test of the FC on its grommets.
5. Keyed battery connector: a reversed battery destroys the ESC.
