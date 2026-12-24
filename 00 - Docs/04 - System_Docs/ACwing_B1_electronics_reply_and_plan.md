# ACwing Mech B1 rev B – electronics reply and plan to the first flight

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-24 · **Answers:** `ACwing_Mech_B1_weight_study.md` and `ACwing_Mech_B1_review_A.md`

Basis: the two documents, the 3D model of rev B, and a review by an electronics / UAV specialist. Nothing has been measured. **[C]** = calculated, **[E]** = estimate, **[O]** = waits for the owner (section 5).

## 1. Result

- **The flight controller needs no copper change for this frame.** It can be ordered when the points in section 4 are closed.
- The critical path to the first flight is the **H7 firmware**, not the frame.
- The outdoor mass (225 g) is credible. The indoor mass (240 g) is not yet: with missing wiring it comes to about 247 g, and the spread is 9 g.

## 2. Answers to the mechanical requests

| Request | Answer | Requirement |
|---|---|---|
| ESC: free zone under the Bluetooth antenna | **accepted** | no copper on any layer, parts, pads or wires at u < −24.9, v −14 … +6; a notch in the board is allowed |
| ESC pad positions | **accepted** | battery front right, capacitor right edge, motors near the corners, all outside the antenna zone |
| ESC bottom height | **modified** | bottom parts ≤ 1.5 mm; top parts ≤ 3.5 mm under the microSD socket of the FC |
| ESC 15–20 A, 1.0 mm | **split** | 1.0 mm board now (about −3 g [C]); lower current class later |
| GPS: thinner antenna, 0.8 mm board | **rejected** | the antenna is already 18 mm; the thinner board saves only 0.6 g [C] and needs a new RF line |
| GPS 55 × 55 mm, holes 45 × 45 mm | **rejected** | **the real board is GPS rev B: 40 × 40 mm, M2 on 20 × 20 mm, 12 g.** The rev B frame model uses a board that does not exist: add a printed adapter (1–1.5 g [E]). Nylon screws there: the compass is 7 mm from the holes |

## 3. Requests to the mechanics

1. GPS adapter 45 × 45 → 20 × 20 mm; correct the GPS model (antenna 18 × 18 × 8.6 mm, not 25 × 25).
2. ESC adapter 45 × 45 → 20 × 20 mm for a commercial board of about 33 × 46 mm [O].
3. **Name the propeller.** The 8.5 A in the study belongs to the 3.5" HQ 3520-3 in the motor maker's table; the 3" GF 3028-3 takes 6.4 A at full throttle on 4S. A 3.5" propeller needs a motor radius of 84 mm; the frame has 78 mm.
4. Holders for XT30, capacitor (Ø10 × 20 mm) and receiver: pulling the plug must not load the ESC pads.
5. Cover: 3 mm hole for the BOOT button at (18.6, −15.2).
6. Battery leads twisted, away from the left edge and from the rear-left corner.
7. Mass table: wiring is 8 g; cables, XT30 and capacitor were estimated at 14 g in the handover. Motor leads cut to 85 mm.
8. Frame modes against about 230 Hz, the rotation frequency in hover [C].

## 4. Flight controller: points to close before the order

- Stock of LPS22DF, DCP3601NMR and STM32WB5MMG on the order day.
- PCBWay: panel with rails and mouse-bites, bottom side first, X-ray, part rotations in the assembly preview.
- Cosmetic: vias that mark the logo and one label, to be moved.
- Quantity: one or two assembled boards [O].

Notes for the build: flash the board on the fixture before it goes into the frame. Under the closed cover 1.5 W may heat the board by 35–45 K on the bench [E]: log the IMU temperature.

## 5. Decisions for the owner

| # | Question | Recommendation | Reason |
|---|---|---|---|
| 1 | Independent kill switch indoors (tiny ELRS receiver on J5, about 1.5 g with cable, plus a transmitter)? | **yes** | the kill command needs phone, app, Bluetooth and bridge to work. A phone that locks its screen or takes a call can lose both control and kill. The app has no wake lock today |
| 2 | Commercial 4-in-1 ESC for the first flights? | **yes**, 20 × 20 mm, AM32, 2S–6S | about 12.5 g; avoids debugging two new boards at once. The ACwing ESC follows |
| 3 | "35 A" of the ACwing ESC as a 10 s burst instead of continuous? | **yes** | the motor needs 6.4 A at most; 35 A continuous on four channels means 27–50 W in a closed stack [C] |
| 4 | Two assembled FCs instead of one? | **yes** | a crash or an assembly fault would otherwise stop the project |

## 6. Plan

★ = critical path.

| # | Who | Step | After | Accepted when |
|---|---|---|---|---|
| 1 ★ | Owner | decisions of section 5 | – | written in the specs |
| 2 ★ | Electronics | clean the logo vias, close section 4, order the FC | 1 | order placed |
| 3 ★ | Firmware | H7 port on an STM32H743 development board: control loop, DShot, drivers, link through the BLE module | – | 30 min without a fault |
| 4 ★ | Electronics | buy ESC, motors, named propellers, packs, receiver | 1 | weighed, pin order checked with a meter |
| 5 ★ | Mechanics | section 3, then print one core and one arm and break them | 4 | 1.5 × load reached, modes measured |
| 6 ★ | Electronics | FC bring-up on the bench | 2 | rails, sensors, USB, SD, BLE pass |
| 7 ★ | Firmware | independent kill, app wake lock, failsafes | 3, 6 | stalled BLE, locked phone, incoming call and radio kill all pass, props off |
| 8 ★ | All | assembled drone: mass, vibration, range, thrust | 5–7 | below 250 g; no link gap above 0.25 s in 10 min at room distance |
| 9 ★ | All | first flight, indoors, netted or tethered, without UWB | 8 | 10 hovers of 60 s, every kill and landing correct |
| 10 | Electronics | in parallel: order the GPS antenna (9–16 weeks); then ACwing ESC, GPS rev B build, UWB choice | – | ESC spec corrected before the layout |

## 7. Failsafe settings for the indoor version

- `fsAppShort` = 1 (land) until the optical-flow hold is proven, then 0. `fsAppLong` = 1, always.
- Ceiling 2 m. Motors off on sustained excessive tilt, and when DShot frames stop: verify on the bench.
- Altitude from ToF and barometer. The on-board magnetometer is not fused in flight: yaw drifts slowly, acceptable for flow hold, not for UWB position control.
- The kill channel of the receiver must act **always**, not only while the radio has the control (today's rule in section 6 of the Pilot handover).

## 8. Performance estimate, 4S 550 mAh, GF 3028-3 [C]

| | 225 g | 240 g |
|---|---|---|
| Hover thrust per motor | 56 g (19 %) | 60 g (20 %) |
| Thrust to weight, from the maker's table | 5.2 | 4.9 |
| Hover time with 80 % of the pack | 7.5–8 min | 7–7.5 min |
