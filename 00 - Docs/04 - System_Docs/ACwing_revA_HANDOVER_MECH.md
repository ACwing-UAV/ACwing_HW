# ACwing rev A stack – handover to the mechanics (ESC, FC, GPS in Mech B1)

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-31 · Replaces the board data in `ACwing_frame_B1_mechanical_handover.md` (55 × 55 mm boards). Nothing has been built. **Changed on 2027-01-01: battery pads on both faces, J1 0.85 mm further forward, 6–7 mm below the ESC (summary in section 0).** Changed on 2026-12-31, evening: J1 of the ESC and the battery pads, sections 2 and 4.

**[D]** decided by the owner, **[M]** measured on the CAD data, **[C]** calculated, **[E]** estimate. Every board: origin = centre, u = right, v = front, seen from above, mm.

## 0. What changes for Mech B1 (ESC of 2027-01-01)

Seen from above, right edge of the ESC, mm. "Before" = the board of 2026-12-31.

| | Before | Now | Action |
|---|---|---|---|
| BAT+ | top, centre v −2.2 | **bottom**, centre (20.5, 0), 3.1 × 7 | room, recess and insulation below the board; lead out to the right |
| BAT− | top, centre v −9.65 | top, centre (20.45, −3.45), 3.1 × 7 | move the clip of the leads; the two leads now lie one above the other, 3.45 apart in v |
| Shunts R1, R2, bottom | v 5.1 … 12.3 and −6.3 … 1.0 | v 3.6 … 10.8 and −10.8 … −3.6, u 18.5 … 22.2, **2.1 high at most** (before 1.3), hot and at battery potential | no plate, rib or screw within 1 mm; keep air there |
| J1, plug to the FC | centre v 6.5 | centre v **7.35**, body v 1.85 … 12.85, 2.95 high | cable clip and cut-outs of the cover 0.85 forward |
| Gap ESC underside to plate | 5.0 | **6.0 to 7.0** at the right edge | longer spacers or a recess; the whole stack rises by the same 1 to 2 |
| Free between plug and an AWG12 lead on BAT− | | about 3.5 | check with the real plug and wire |

Outline, holes, thickness, motor pads and highest parts on the top are unchanged. Use `ACwing_ESC.step` and `ACwing_ESC_mech_outline.dxf` of the same commit.

## 1. Boards

| | ESC | FC | GPS |
|---|---|---|---|
| Outline [D] | 46 × 44, radius 3.5 | 46 × 46, radius 3.5 | 50 × 50, radius 3.5 |
| Thickness | 1.6 | 1.0 | 1.0 |
| Holes on 30.5 × 30.5 [D] | Ø4.0 | Ø4.0 | Ø3.2 |
| Hardware at the hole, at most | **Ø6.8, nylon only** | Ø7.8, not magnetic | top Ø6, nylon |
| Highest part above / below [M] | 2.95 / 2.1 | 4.25 / 5.2 | 8.3 / 2.95 |
| Mass | 15.4 g without leads [C] | 11 g [E] | 25 g [C] |
| 3D, outline | `ACwing_ESC.step`, `ACwing_ESC_mech_outline.dxf` | `ACwing_FC.step`, `ACwing_FC_mech_outline.dxf` | `ACwing_GPS.step`, `ACwing_GPS_mech_outline.dxf` |

Details of the FC: `ACwing_FC_HANDOVER_MECH.md`. MOSFETs, chips, coils and shunts in the STEP of the ESC are plain boxes.

## 2. ESC

| Item | Place |
|---|---|
| Motor pads, top and bottom | front edge v 16.4 … 19.8: M4 u −11.5 … −0.2, M2 u 0.2 … 11.5; rear edge the same: M3 left, M1 right |
| BAT− , top / BAT+ , **bottom** | right edge u 18.9 … 22.0: BAT− v −6.95 … 0.05 on the top, BAT+ v −3.5 … 3.5 on the bottom, **one above the other (changed 2027-01-01)** |
| J1 to the FC, top | right edge, in front of BAT−, v 1.85 … 12.85, pin 1 to the rear (v 3.85), plug to the right |
| TVS, top | left edge, v −11.2 … −4.2, 2.44 high |
| Coils, bottom | left edge, v −6.7 … −2.5 and 8.4 … 12.6, 2.0 high |

- **Metal at the holes can join battery and motor phase**: the MOSFET lands start 3.40 mm from the axis, battery on the top, a phase on the bottom. Use nylon and a bush 4.0 / 3.0.
- Mount the ESC rigidly.
- Capacitor 470 µF 35 V at BAT+ / BAT−, leads at most 20 mm: provide a holder there, better for two (above 6 A per motor for more than some seconds).
- **Battery leads:** both leave straight to the right, minus above the board, plus below it, **tied together right outside the board and twisted from there**: the loop between them disturbs the compass; clip needed. **The plus lead needs its room below the board: 6–7 mm under the ESC for AWG12 (about 4.5 mm with insulation), or a recess in the plate.** Nothing conductive may touch the BAT+ pad or the shunts beside it (v −10.8 … 10.8); cover the joint with tape or a printed lid.
- Calculated board temperature 72–85 °C at high load: ASA or PC next to it, no PETG.

## 3. Stack

| From below | mm |
|---|---|
| ESC underside above the plate | **6.0 to 7.0** at the right edge (was 5.0), owner agreed 2027-01-01 |
| Standoffs between ESC and FC [D] | **12**, plus the grommet; the present parts list leaves about 7 |
| FC on grommets | at most 0.8 N/mm per corner: resonance below 90 Hz |
| Cover | 6.5–7.2 higher than today |

- **Adapter 45 → 30.5 mm**, assembled beforehand, about 3.6 g [E]. Posts inside the core do not fit: the hole axis is 1.16 mm from the wall of the bay.
- The 45 mm screws stay, they hold the arms; their nuts lie partly under the ESC.
- GPS: the arches (v 17 … 21.6) and the cover posts do not fit. Link strips 45 → 30.5 below the GPS, about 2 g [E]; new fixing for the cover.
- Air: openings in the gap between ESC and FC, **none above the FC**: 5 % of the propeller wake at the barometer is 0.4 m of height [C]. In still air the ESC carries only 3.1 A per motor.

## 4. Cable FC – ESC

- Eight single silicone wires, JST-SH 8 at both ends, **pin 1 to pin 1**, about 80 mm; length after a mock-up. Solder the battery leads with the plug pulled out.
- It leaves the FC at the front edge and enters the ESC at the right edge. **Laid flat it arrives reversed and puts the battery on M4, which destroys the FC.** Half a twist, then check all eight wires with a meter.
- Path: from the right edge round the front right corner, up to the FC. It crosses the wires of M2: fix it so that it does not touch them. It does not cross the battery leads. The left side with the Bluetooth antenna stays free (`99 - Tools/antenna_check`).
- **Lock the plugs at both ends** (clip or removable glue): an interruption of 0.3 ms resets the FC, in flight that is a crash.
- A clip is needed: the front right propeller passes close by (8–9 mm were measured at the left corner, check it here).
- Keep the wires off the microSD slot and the Qwiic plugs at the right edge of the FC.

## 5. Keep free

- Bluetooth antenna: left edge of the FC, no metal, carbon or battery in u −48 … −20.4, v −6.6 … 13.4. No cable either.
- Compass of the FC at (−20.0, −20.4), of the GPS at (0, 21.75): no steel, no battery lead, no magnetic buzzer.
- Barometer of the FC at (−19.25, −9.0): closed cap of soft foam, a small static hole in the cover away from the arms.
- ELRS receiver: its seat (v 18.8 … 31.8) collides with the ESC and the motor wires; move it forward past v 22 plus the wire bend.
- microSD at the right edge of the FC and USB-C at the rear must stay reachable.

## 6. To do

1. Adapter, GPS strips, cover, receiver seat, cable clip, plug locks, capacitor holder, clip for the battery leads.
2. Parts list: 12 mm standoffs, nylon, grommets, boards.
3. Mass: 244–255 g outdoors [E]; weigh before counting on less than 250 g.
4. Tap test of the FC on its grommets.
5. **Battery connector [D]: keyed, XT30** as in the parts list (E8), because a reversed battery destroys the ESC. Never a plain plug or bare wires. The clamp must hold it so that pulling the plug does not load the ESC pads. Leads soldered the wrong way round are not caught by the plug: meter check before the first battery. Limit of the XT30: 15 A continuous, 30 A peak.
