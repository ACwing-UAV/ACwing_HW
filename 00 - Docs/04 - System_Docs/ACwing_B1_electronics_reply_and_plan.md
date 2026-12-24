# ACwing Mech B1 rev B – electronics reply and plan to the first flight

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-24 · **Answers:** `ACwing_Mech_B1_weight_study.md` and `ACwing_Mech_B1_review_A.md`

Basis: the two documents, the 3D model of rev B, and a review by an electronics / UAV specialist. Nothing has been measured. **[C]** = calculated, **[E]** = estimate, **[O]** = waits for the owner.

**Update, same day:** the owner has decided (section 5). The GPS board becomes 55 × 55 mm (rev C), so **no GPS adapter is needed**. The FC corner radius given earlier was wrong: it is 3.5 mm, not 5 mm.

## 1. Result

- **The flight controller needs no copper change for this frame.** It can be ordered when the points in section 4 are closed.
- The critical path to the first flight is the **H7 firmware**, not the frame.
- The outdoor mass (225 g) is credible; GPS rev C brings it to about 237 g. The indoor mass (240 g) is not yet: with missing wiring it comes to about 247 g, and the spread is 9 g.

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

1. **FC corner radius 3.5 mm** (the handover said 5 mm): the farthest corner point is 37.4 mm from the centre, not 36.8 mm: with the 78 mm motor radius and 3" propellers 2.5 mm of clearance remain. Check the arches and the cover. GPS rev C has the same outline: use `ACwing_GPS_C.step`.
2. ESC adapter 45 × 45 → 20 × 20 mm for a commercial board of about 33 × 46 mm (owner: confirmed).
3. **Name the propeller.** The 8.5 A in the study belongs to the 3.5" HQ 3520-3 in the motor maker's table; the 3" GF 3028-3 takes 6.4 A at full throttle on 4S. A 3.5" propeller needs a motor radius of 84 mm; the frame has 78 mm.
4. Holders for XT30, capacitor (Ø10 × 20 mm) and receiver: pulling the plug must not load the ESC pads.
5. Cover: 3 mm hole for the BOOT button at (18.6, −15.2).
6. Battery leads twisted, away from the left edge and from the rear-left corner.
7. Mass table: wiring is 8 g; cables, XT30 and capacitor were estimated at 14 g in the handover. Motor leads cut to 85 mm.
8. Frame modes against about 230 Hz, the rotation frequency in hover [C].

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

## 8. Performance estimate, 4S 550 mAh, GF 3028-3 [C]

| | 225 g | 240 g |
|---|---|---|
| Hover thrust per motor | 56 g (19 %) | 60 g (20 %) |
| Thrust to weight, from the maker's table | 5.2 | 4.9 |
| Hover time with 80 % of the pack | 7.5–8 min | 7–7.5 min |
