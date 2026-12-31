# ACwing Mech B1 rev B – electronics reply and plan to the first flight

> **History.** Written for the 55 × 55 mm boards on 45 × 45 mm holes, which are archived. What this page says about the **frame** Mech B1 (motors, masses, thrust, limits) is still the source; for the **boards** the [handover of rev A](ACwing_revA_HANDOVER_MECH.md) replaces it.

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-24, section 8 recalculated 2026-12-25 · **Answers:** `ACwing_Mech_B1_weight_study.md` and `ACwing_Mech_B1_review_A.md`

Basis: the two documents, the 3D model of rev B, and a review by an electronics / UAV specialist. Nothing has been measured. **[C]** = calculated, **[E]** = estimate, **[O]** = waits for the owner.

**Update, same day:** the owner has decided (section 5). The GPS board becomes 55 × 55 mm (rev C), so **no GPS adapter is needed**. The FC corner radius given earlier was wrong: it is 3.5 mm, not 5 mm.

## 1. Result

- **The flight controller needs no copper change for this frame.** It can be ordered when the points in section 4 are closed.
- The critical path to the first flight is the **H7 firmware**, not the frame.
- Mass of rev B with motor leads cut to 85 mm: 243 g outdoor, 244 g indoor, likely spread +8 to +9 g (mechanics, 2026-12-25). **The 250 g limit is not safe yet**: weigh the parts first.

## 2. Answers to the mechanical requests

| Request | Answer | Requirement |
|---|---|---|
| ESC: free zone under the Bluetooth antenna | **accepted** | no copper on any layer, parts, pads or wires at u < −24.9, v −14 … +6; a notch in the board is allowed |
| ESC pad positions | **accepted** | battery front right, capacitor right edge, motors near the corners, all outside the antenna zone |
| ESC bottom height | **modified** | bottom parts ≤ 1.5 mm; top parts ≤ 3.5 mm under the microSD socket of the FC |
| ESC 15–20 A, 1.0 mm | **split** | 1.0 mm board now (about −3 g [C]); lower current class later |
| GPS: thinner antenna, 0.8 mm board | **rejected** | GPS rev C needs the 25 mm antenna for L5; a 6 mm version on the same pin saves 3 g (GVLB256.A), a 0.8 mm board about 1 g [C] |
| GPS 55 × 55 mm, holes 45 × 45 mm | **accepted** | **GPS rev C**: holes Ø3.2, passive L1 + L5 antenna 25 × 25 mm, **8.3 mm above the board**, connectors on the bottom at the left and right edge. **About 26 g [C], 12 g more than your 14 g.** Nylon screws; the compass is 22.5 mm from the front holes |

## 3. Requests to the mechanics

1. **FC corner radius 3.5 mm** (the handover said 5 mm): the farthest corner point is 37.4 mm from the centre, not 36.8 mm: 3.65 mm of clearance with the 85.5 mm motor radius and 3.5" propellers of rev B. Check the arches and the cover. GPS rev C has the same outline: use `ACwing_GPS.step`.
2. ESC adapter 45 × 45 → 20 × 20 mm for a commercial board of about 33 × 46 mm (owner: confirmed).
3. ~~Name the propeller~~: closed on 2026-12-25. Rev B has 3.5" 3520-3 propellers and a motor radius of 85.5 mm. Our earlier figures assumed 3" and 78 mm.
4. Holders for XT30, capacitor (Ø10 × 20 mm) and receiver: pulling the plug must not load the ESC pads.
5. Cover: 3 mm hole for the BOOT button at (18.6, −15.2).
6. Battery leads twisted, away from the left edge and from the rear-left corner.
7. Mass table: wiring is 8 g; cables, XT30 and capacitor were estimated at 14 g in the handover. Motor leads cut to 85 mm.
8. Frame modes against **188 Hz** (rotation in hover) and **564 Hz** (blade-pass) [C]; it said 230 Hz.

## 4. Flight controller: points to close before the order

- Stock of LPS22DF, DCP3601NMR and STM32WB5MMG on the order day.
- PCBWay: panel with rails and mouse-bites, bottom side first, X-ray, part rotations in the assembly preview.
- ~~Vias that mark the logo and one label~~: moved, board rebuilt and checked on 2026-12-24.
- Quantity: two assembled boards.

Notes for the build: flash the board on the fixture before it goes into the frame. Under the closed cover 1.5 W may heat the board by 35–45 K on the bench [E]: log the IMU temperature.

## 5. Decisions of the owner (2026-12-24)

| # | Question | Decision |
|---|---|---|
| 1 | Independent ELRS kill switch indoors? | **No**, and no second phone as a kill switch either. Phone and Bluetooth only. The app and the firmware must cover the failures of the phone: `ACwing_Indoor_Control_HANDOVER_APP_FW.md` |
| 2 | Commercial 4-in-1 ESC for the first flights? | **Yes**, 20 × 20 mm, AM32, 2S–6S |
| 3 | Current class of the ACwing ESC | **25 A continuous with airflow, 45 A for 10 s.** A 12" propeller at 2 kg needs about 23 A on 4S or 16 A on 6S [C] |
| 4 | Two assembled FCs? | **Yes** |
| 5 | GPS board | **55 × 55 mm with Teseo IV and a passive L1 + L5 antenna** (rev C) |

## 6. Plan

★ = critical path.

| # | Who | Step | After | Accepted when |
|---|---|---|---|---|
| 1 | Owner | decisions of section 5 | – | done |
| 2 ★ | Electronics | close section 4, order two FCs | 1 | order placed |
| 3 ★ | Firmware | H7 port on an STM32H743 development board: control loop, DShot, drivers, link through the BLE module | – | 30 min without a fault |
| 4 ★ | Electronics | buy ESC, motors, named propellers, packs | 1 | weighed, pin order checked with a meter |
| 5 ★ | Mechanics | section 3, then print one core and one arm and break them | 4 | 1.5 × load reached, modes measured |
| 6 ★ | Electronics | FC bring-up on the bench | 2 | rails, sensors, USB, SD, BLE pass |
| 7 ★ | Firmware | app life cycle, kill path, failsafes (indoor handover) | 3, 6 | tests 1–11 of the indoor handover pass, props off |
| 8 ★ | All | assembled drone: mass, vibration, range, thrust | 5–7 | below 250 g; no link gap above 0.25 s in 10 min at room distance |
| 9 ★ | All | first flight, indoors, netted or tethered, without UWB | 8 | 10 hovers of 60 s, every kill and landing correct |
| 10 | Electronics | in parallel: GPS rev C (secure the Teseo-LIV4F, order, measure the antenna); then ACwing ESC, UWB choice | – | ESC spec corrected before the layout |

## 7. Failsafe settings for the indoor version

- `fsAppShort` = 1 (land) until the optical-flow hold is proven, then 0. `fsAppLong` = 1, always.
- Ceiling 2 m. Motors off on sustained excessive tilt, and when DShot frames stop: verify on the bench.
- Altitude from ToF and barometer. The on-board magnetometer is not fused in flight: yaw drifts slowly, acceptable for flow hold, not for UWB position control.
- Outdoor drones with ELRS: the kill channel must act **always**, not only while the radio has the control (today's rule in section 6 of the Pilot handover).

## 8. Performance and electrical load, rev B as modelled (2026-12-25) [C]

T-Motor F1404 2900 KV, 3.5" HQ 3520-3, 4S 550 mAh (53 g), motor radius 85.5 mm. Source: the motor maker's bench table (stiff 16.8 V supply, no frame, no guards), copied at fpv-db.com/motors/t-motor-f1404. Script: `99 - Tools/propulsion/mech_b1.py`. The table starts at 137 g per motor; hover is at 61 g, so **hover power is extrapolated** and given as a range.

| Hover | Outdoor, 243 g | Indoor, 244 g, guards cost 10 % power [E] |
|---|---|---|
| Thrust per motor | 61 g (17 % of the maximum) | 61 g (17 %) |
| Pack current | 2.8–3.4 A | 3.1–3.7 A |
| **Time with 80 % of the pack** | **7.4–9.0 min** | **6.8–8.2 min** |
| Rotation / blade-pass frequency | 188 Hz / 564 Hz | the same |

| Throttle | Per motor | Pack | Total thrust | Thrust to weight | ESC loss, 1.4 / 3 mΩ MOSFETs [E] |
|---|---|---|---|---|---|
| **80 %, first flights** | 5.5 A | 21.9 A | 1088 g | 4.5 | 2.0 / 2.6 W |
| **90 %, limit** | 6.9 A | 27.6 A | 1243 g | 5.1 | 2.7 / 3.6 W |
| 100 %, not used | 8.5 A | 34 A | 1401 g | 5.8 | 3.6 / 5.0 W |

**What follows**

1. **The battery plug is the weakest part, not the ESC.** An XT30 is rated 15 A continuous and 30 A peak; the table gives 34 A. A real pack sags, so expect 28–34 A [E].
2. **Motor output limit in the firmware: 90 %, and 80 % for the first flights** (owner, 2026-12-25; requirement F12 of the indoor handover). At 90 % the pack gives 27.6 A: only 8 % below the peak rating of the plug and nearly twice its continuous rating, so full throttle is for short bursts. Feel the plug after the first hard flight. Later, limit on the measured CUR value.
3. Pack: 27.6 A is 50 C on 550 mAh. Do not trust the printed C rating: measure the sag at 22 A and at 28 A. A LiHV pack is charged to 4.2 V per cell only.
4. The goal of 8 min is met outdoors only in the better half of the range, and hardly with guards. Measure the hover current before buying more packs.
5. **Blade-pass at 564 Hz touches the upper end of the FC board mode (360–560 Hz [E]).** The grommets (40–90 Hz) filter it strongly; the tap test decides.
6. The arch mode (about 70 Hz) is crossed at 4200 rpm. The firmware default for the idle (5 % thrust, 17 g, about 6000 rpm) is above it: do not lower it.
7. Gyro notch filters must follow the rotation from about 100 to 430 Hz (25 300 rpm at 90 %).
8. Clearance from propeller to FC corner: 85.5 − 44.45 − 37.4 = **3.65 mm**, goal 3 mm met. Between neighbouring propellers 32 mm.
