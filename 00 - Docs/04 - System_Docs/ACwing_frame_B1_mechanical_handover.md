# ACwing new brushless frame – mechanical handover (electronics → mechanics)

> **History.** Written for the 55 × 55 mm boards on 45 × 45 mm holes, which are archived. What this page says about the **frame** Mech B1 (motors, masses, thrust, limits) is still the source; for the **boards** the [handover of rev A](ACwing_revA_HANDOVER_MECH.md) replaces it.

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-23 · **For:** the mechanical design agent
**Working name of the frame:** Mech B1 (to be confirmed by the owner)

> How to read this file. **[D]** = decided by the owner, do not change. **[M]** = measured on the final FC model.
> **[E]** = estimate, verify before relying on it. **[P]** = proposal of the electronics side, open to a better idea.

## 1. The task

Design the first ACwing frame for **brushless motors**, around the new 55 × 55 mm flight controller. It replaces
Mech A1 (1S, brushed, 20 × 20 mm stack), which stays in the repository but is no longer developed.

| Item | Requirement | |
|---|---|---|
| Vehicle | mini-UAV, 4 motors | [D] |
| Take-off mass | **below 250 g, everything on board** | [D] |
| Battery | **2S–6S LiPo, removable**: quick swap in the field, charged off the drone | [D] |
| Outdoor version | GPS + external compass, optical flow, ELRS receiver | [D] |
| Indoor version | UWB positioning module, optical flow, no GPS; propeller guards | [D], guards [P] |
| Electronics stack | FC rev B above a 4-in-1 ESC, both 55 × 55 mm with holes on 45 × 45 mm | [D] |
| Front of the drone | the FC edge with the two ESC connectors | [D] |
| Quantity | one prototype of the electronics: the frame must protect it in a crash | [D] |

Not in scope: vehicles with 6–8 motors (they use the same FC with two ESCs in one stack; do not block that path in the stack interface).

## 2. Files

| File | Content |
|---|---|
| `ACwing_FC_B.step` | FC with all parts, board 1.0 mm. KiCad axes: board centre at X 150, Y −100; Z 0 = bottom of the board |
| `ACwing_FC_B_mech_outline.dxf` | outline, holes, hardware zones, tall parts with height, sensors, antenna zone, cable envelopes. Origin = board centre |
| `ACwing_FC_B_3D_top.png`, `_3D_bottom.png` | pictures for orientation |
| `ACwing_FC_B_spec.md`, `ACwing_ESC4in1_A_spec.md` | electrical specifications |
| `ACwing_GPS_B.step`, `ACwing_Flow.step` | peripheral boards (repository ACwing_HW, `00 - Docs`) |

**Axes in this document:** origin = centre of the board, **u** = right, **v** = front, seen from above; **z** = 0 at the bottom face of the FC, +1.0 at the top face.

## 3. Flight controller [M]

- 55.0 × 55.0 mm, corner radius **3.5 mm** (corrected 2026-12-24, it said 5 mm), **1.0 mm thick**. The farthest corner point is **37.4 mm** from the centre.
- 4 holes **Ø4.0 mm, not plated and isolated**, at (±22.5, ±22.5): M3 through soft grommets.
- Hardware on both faces: keep washers and grommet flanges within **Ø7.8 mm** round each hole. Inside that circle there is only ground copper; the nearest part starts at r 4.4 mm.
- Mass about 13 g [E], weigh the first board.

| Height | Parts |
|---|---|
| Above the top face | **5.1 mm** inductor L1 at (−24, 12); 4.25 mm ELRS and AUX connectors (rear); 3.2 mm USB-C; 3.0 mm ESC and Qwiic connectors; everything else ≤ 2.3 mm |
| Below the bottom face | **1.9 mm** microSD socket at u −11…+3, v −27…−11; 1.3 mm at (13.5, 19…24); small parts ≤ 1.3 mm |

### Connectors and access

| Edge | Connector | Position | Space to leave outside the edge [E] |
|---|---|---|---|
| Front | J1 ESC A, J2 ESC B, JST-SH 8 pin | u −7 and +7 | 10 mm for plug and wire bend |
| Right | J3 Qwiic A, J4 Qwiic B, JST-SH 4 pin | v +10 and +1 | 10 mm |
| Right | buzzer pads, solder, top face | (25.2, −6.7) and (25.2, −10.1) | wires |
| Rear | J5 ELRS, J6 AUX, JST-GH 4 pin | u −10.1 and −0.7 | 14 mm |
| Rear | J7 USB-C, 0.35 mm beyond the edge | u +9.4 | **30 mm straight, plug body up to 12.4 × 7 mm**; the AUX plug is next to it |
| Rear, bottom face | microSD card, push-push | u −4 | 20 mm, reachable with a finger or tweezers |
| Left | none: antenna | v −3 | see section 5 |

- USB-C must be reachable **without tools**. The microSD card should be, too.
- BOOT button on the top face at (18.6, −15.2): needed only for recovery; a 3 mm hole in a cover is enough.
- 4 RGB LEDs at (±16.4, +25.2) and (−16.8 / +16.6, −25.2): leave them visible from outside, front and rear. Two small status LEDs at (16.8, −20.6) and (15.9, −18.6).
- Bottom test pads (fixture, spare serial port): used with the board out of the frame.
- The gold corner accents are bare ground copper 0.65 mm from the edge, both faces: **no carbon or metal may touch the board edge or corners.**

## 4. ESC 4-in-1 and stack

- The ACwing ESC 4-in-1 rev A is **specified but not drawn yet**: 55 × 55 mm, 45 × 45 mm holes, 1.6 mm, 15–20 g [E], 25 A per motor continuous, 45 A for 10 s. Its battery and motor pad positions can still follow the frame: **tell us where you want them.**
- Wanted from our side: battery leads **away from the rear-left corner of the FC** (magnetometer), best at the right or front-right.
- The first flights may use a **commercial ESC with 30.5 × 30.5 mm or 20 × 20 mm holes**. Provide a way to mount it in the same stack (adapter plate or extra holes) without a new frame.
- ESC at the bottom, fixed rigidly and in the airflow; FC above on soft grommets.
- Gap between the ESC top parts and the FC bottom parts: **at least 8 mm between the two board faces** [P]; it must also allow the card to be pulled out.
- ESC cable: 8 wires, straight 1:1, front edge to front edge, as short as possible but never tight (the FC moves on its grommets). It carries the whole FC supply, about 1 A.
- Grommets are normally made for 1.6 mm boards: choose a groove that holds a **1.0 mm** board without play.

## 5. Zones that decide whether the drone flies well

**5.1 Magnetometer on the FC, (−22.6, −13.6).** Field of a pair of leads spaced 8 mm at 20 A [E, infinite pair]:

| Distance from U8 | 25 mm | 40 mm | 60 mm | 100 mm |
|---|---|---|---|---|
| Field | 51 µT | 20 µT | 9 µT | 3 µT |
| Same, leads twisted at 4 mm | 26 µT | 10 µT | 4 µT | 2 µT |

The horizontal earth field is about 20 µT. So:
- battery leads **twisted**, routed on the side opposite to U8;
- **no ferromagnetic part within 30 mm of U8**: FC stack screws in nylon, aluminium, brass or titanium; no steel nuts, no magnets, buzzer at least 40 mm away;
- the on-board magnetometer is not reliable at high current. The outdoor version needs the **external compass**, which sits on the GPS board: put that board **as far as possible from battery, ESC and leads, 60 mm at least, 100 mm better.**

**5.2 Bluetooth antenna, left edge, v −8 … 0.** No carbon, metal, battery or cable in front of the left edge within **25 mm** (60 mm is better), and none directly above or below the strip u < −24.9. Printed plastic is fine if it does not touch the module.

**5.3 Barometer, (−15.8, −13.8), top face.** Covered by open-cell foam that blocks light and propeller wash without closing the port. No airflow from the ESC directed at it.

**5.4 IMUs, (12.8, −10.2) and (12.8, −5.0).** Put the centre of gravity of the drone on the vertical axis of the stack as well as you can (goal ±3 mm in u and v, any battery). Report the final position of the centre of gravity relative to the board centre: the firmware compensates the lever arm.

**5.5 Vibration.** The FC on its grommets should resonate **well below the rotation frequency of the propellers in hover** (goal: at most half) and above about 40 Hz. The bare board, supported at its corners, has a first bending mode estimated at 360–560 Hz: do not let blade-pass or rotation frequency sit there in hover. Report hover speed, first frame modes and grommet stiffness.

**5.6 Cooling.** The ESC loses about 4–5 W at full throttle with the 3.5" propellers of rev B, 3–4 W at the firmware limit of 90 % [E] (corrected 2026-12-25); the FC about 1.5 W, mostly at the front-left (L1, U1, D2). Leave air paths under and between the boards.

## 6. Other parts to mount

| Part | Size | Mass | Rules |
|---|---|---|---|
| GPS board **rev C** (compass included), since 2026-12-24 | **55 × 55 × 1.0 mm, holes Ø3.2 on 45 × 45**; 8.3 mm antenna on top, 3 mm parts and both Qwiic connectors below | about 26 g | open sky above, no carbon over it, see 5.1. Front edge toward the front |
| Flow board rev A | 21 × 25 × 1.0 mm, 2 × M2 at (±8.0, +0.4); parts 2.9 mm on the sensor side; **connector edge to the front of the drone**; LED at (0, +9.45), Ø1.2 opening | 1.5 g | looks down, parallel to the propeller plane, no window; free cones 42° (flow) and 27° (height); lens at least 5 mm above the ground when landed |
| ELRS receiver | up to 20 × 13 × 5 mm [E] | 1–3 g [E] | antenna clear of carbon and at least 30 mm from the GPS and the Bluetooth antenna |
| UWB module (indoor only) | up to 45 × 30 × 8 mm [E], model not chosen | up to 6 g [E] | antenna vertical and free all round |
| Buzzer, 5 V magnetic | up to Ø12 × 9 mm | 1–2 g | 40 mm from U8 and from the external compass |
| Battery connector and 35 V capacitor | XT30 [P], Ø10 × 20 mm [E] | 8–10 g | fixed to the frame: pulling the plug must not load the ESC pads |

Qwiic cables: use the two chains for GPS and flow, one each. Standard lengths 50 / 100 / 150 / 200 mm.

## 7. Propulsion: starting point for the trade study [E]

The stack sets the size. With the board square to the drone and the propellers at the level of the electronics, the motor radius must be at least 37.4 mm + propeller radius + 3 mm (the table was made with 36.8 mm, add 0.6 mm). **Built in rev B: 3.5" propellers, motor radius 85.5 mm, clearance 3.65 mm.** Performance: `ACwing_B1_electronics_reply_and_plan.md`, section 8.

| Propeller | Motor radius | Wheelbase (diagonal) |
|---|---|---|
| 2.5" | 72 mm | 143 mm |
| **3"** | **78 mm** | **156 mm** |
| 3.5" | 84 mm | 169 mm |
| 4" | 91 mm | 181 mm |

Our suggestion is **3" on 3S or 4S** as the first case to size, with 3.5" as the alternative. Turning the board by 45° (as in Mech A1) shortens the arms, but then the front is no longer the ESC edge: **not allowed [D]**.

Goals [P]: static thrust to weight **at least 3** at the full outdoor mass; hover at 30–35 % thrust; flight time at least 8 minutes. Take motor data from manufacturers' test tables, not from shop titles, and name the source.

### Mass budget, outdoor version [E]

Made with a GPS of 12 g. GPS rev C weighs about 26 g: subtract 14 g from what is left.

| Item | Mass |
|---|---|
| FC 13, ESC 18, GPS 12, flow 1.5, receiver 2, buzzer 1.5 | 48 g |
| Cables, XT30, capacitor | 14 g |
| 4 motors, about 10 g each | 40 g |
| 4 propellers | 6 g |
| Battery, 3S–4S, 450–650 mAh class | 50–70 g |
| Screws, grommets, inserts | 6 g |
| **Subtotal** | **164–184 g** |
| **Left for frame, guards, mounts, covers and margin** | **66–86 g** |

Goal for all structural parts: **60 g at most**, so that at least 6 g of margin is left in the worst case. With guards this is tight: study the guards as a removable part for the indoor version, which carries no GPS (−12 g).

## 8. Structure and production

- Material is open: printed PETG or PA, carbon plates, or a mix. If carbon is used, respect 3 (board edge), 5.1, 5.2 and the GPS view.
- Printer: Bambu Lab A1, 0.4 mm nozzle, 256 × 256 mm plate. Lessons from Mech A1: every part in its natural orientation **without supports**, walls of at least two lines, no closed one-piece frame, screws from cheap kits.
- Battery: change it in **less than 15 s without tools**, positive retention in every direction (a strap alone is not enough for a crash), no sharp edge against the pack. One bay, or exchangeable trays, for the packs you select.
- Arms or motor mounts replaceable one by one. In a crash the frame breaks, not the boards.
- The stack comes out without unsoldering the motors, or the solder points stay reachable.
- Landing gear: the flow lens and the battery never touch the ground.

## 9. What we need back

1. **Concept sheet with two or three layouts** (battery above / below the stack; GPS on a mast or on a front or rear arm), each with mass, centre of gravity, compass distance from the battery leads, and your recommendation. **Stop here for the owner's choice.**
2. Then the chosen design: native CAD and STEP, print files, bill of materials with sources and prices, assembly order.
3. Checks: interference with the STEP of every board, with plugs, card and cables; insertion path of the battery and of the USB plug; propeller clearance at least 3 mm to everything.
4. First structural modes with the heaviest battery, hover speed of the propellers, and stiffness of the FC mount.
5. Final mass table, estimated against the 250 g limit, for both versions.
6. Requests to the electronics: battery and motor pads of the ESC, cable lengths, anything on the FC that is in the way. **The FC layout is about to be ordered: report conflicts with the FC first.**

## 10. Open points for the owner

| # | Question | Default if there is no answer |
|---|---|---|
| 1 | Propeller size and cell count of the first drone | 3", 3S–4S |
| 2 | Guards: always, or only indoors | removable, indoor only |
| 3 | Printed frame, carbon, or mixed | mixed study, printed preferred for the prototype |
| 4 | Commercial ESC for the first flights, and which one | mount for 30.5 × 30.5 and 20 × 20 mm |
| 5 | Battery packs already owned | none |
| 6 | Name of the frame | Mech B1 |

## 11. Reference

`ACwing_frame_A1_mechanical_handoff.md` and `ACwing_Mech_A1_weight_study.md` (repository ACwing_Mechs) hold the method used so far: vibration model, print studies, interference checks, screw sources. Their dimensions belong to the old 40 × 40 mm boards: **do not reuse them.**
