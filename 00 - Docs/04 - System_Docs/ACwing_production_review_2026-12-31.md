# ACwing rev A boards – production review, 2026-12-31

**Author:** Andrea Cirillo (ACwing) · FC, ESC, GPS, Flow; base: main b45f58d, firmware main b023be8. Two independent reviews (power and digital electronics; robotics and drones), then the changes below. **Nothing has been built or measured**: [S] simulated, [C] calculated, [D] data sheet, [A] assumed.

## 1. Result

- No fault found that forbids building the first boards. The firmware points that blocked the first **flight** are in firmware main since the evening of 2026-12-31; their acceptance on hardware is open (`ACwing_revA_HANDOVER_FW.md`).
- The files are ready for a **prototype lot**. A series only after tests T1 to T12 below: some limits can only be measured.

## 2. Changed before the order

| Board | Change | Why |
|---|---|---|
| ESC | High-side gate resistors 3.3 → 10 Ω (12), low side stays 3.3 Ω | voltage peak at the low-side MOSFET (60 V type) at 25.2 V: 60 → 46 V at 30 A, above 66 → 58 V at 60 A [S]. Cost 0.2 W at 4 × 7 A |
| ESC | R8 15 kΩ between battery and ground | 3–4 V stayed on the bus for about a minute; a second plug-in then bypasses the soft start of the FC [S] |
| ESC | Shunts, two diodes, coils, 121 kΩ: equal types from the assembly catalogue of JLCPCB | the former ones were not in it |
| FC | R71, R72 470 kΩ from 3V3_D to both current inputs | the ground offset of the FC made the current read 22–80 % low in hover, and an open wire could not be seen [C] |
| FC | C80 100 nF at the ESD part of Qwiic B | its capacitor was 16.8 mm away |
| FC | Probe pads 3V3 S, BUCK, VBAT | the battery path can now be tested before the first flight |
| FC | Via pads 0.45 → 0.46 mm; gaps inside a net 0.15 → 0.25 mm; legend to mask 0.155 mm | rules of PCBWay (ring) and JLCPCB (gap); 21 places corrected |
| GPS, Flow | Via pads 0.45 → 0.50 mm (0.46 where there is no room) | ring 0.15 mm, standard at PCBWay; before 0.125 mm |
| GPS | D1 soldered by hand with the antenna | it was the only machine part on the top: one side less to assemble |
| Flow | Land pattern of the PMW3901 checked against PixArt; lens axis at (−0.25, −5.82) corrected in the outline | last open point of this board |

## 3. Order: which board where

| Board | PCBWay | JLCPCB | Advice |
|---|---|---|---|
| ESC | no (2 oz inside, filled vias) | **yes** | JLCPCB. One INA240A3PWR per board, 23 in stock: reserve early |
| FC | yes | yes | **PCBWay for the first lot**: five parts are not in the JLCPCB catalogue (Bluetooth module, LSM6DSV16X, LPS22DF, DCP3601, coil XAL5050) and JLCPCB asks a surcharge for the number of holes |
| GPS | yes | yes | PCBWay with the FC: Teseo-LIV4F and antenna are not at JLCPCB. Teseo is scarce everywhere |
| Flow | yes | yes | either; at JLCPCB only the STM32C011 is missing |

Folders `ACwing_…_production`: order notes with the questions to the maker, common Gerber files, parts and positions for each maker. The catalogue copy is of 2026-12-22: check the stock on the day of the order. Rotations have to be confirmed in the maker's preview.

## 4. Wiring rules found by the review

1. **Battery leads: straight out and twisted from about 10 mm outside the board.** Replaced on 2026-12-31: J1 of the ESC now stands in front of both pads, so no lead has to pass under the plug. Field at the GPS compass at 34 A about 2.6 µT, 5–7 µT with 40 mm untwisted [C].
2. **Lock both plugs of J1.** The FC lives 0.3 ms without them [C]; a reset in flight is a crash.
3. Two capacitors of 470 µF in parallel above 6 A per motor for more than some seconds.
4. After unplugging wait 20 s before plugging in again.
5. Cooling openings only below the FC; closed foam cap over the barometer; small static hole away from the arms. 5 % of the propeller wake is 0.4 m of height error [C].
6. No long bench runs with the cover on and without a fan.

## 5. Firmware points found by the review

State of the review. Done since then, except the time from gyro to motor command: `ACwing_revA_HANDOVER_FW.md`, sections 2 and 5.

| Point | Value |
|---|---|
| Raw record of both IMUs before the first flight | the log has 50 Hz, the motors turn at 188 Hz in hover: vibration cannot be seen today |
| `IMU_ODR=1920` | at 960 Hz blade noise folds into 0–90 Hz at 17 400–21 000 rpm |
| Gyro to motor command | 7.1 ms today, 4.3 ms possible [C]; only after the raw record |
| Heading from the compass of the GPS board | the FC compass cannot be corrected with the total current: 0.7–3.2 µT change when only the share between the motors changes [C] |
| Current input | `BOARD_CUR_V_PER_A` 0.0147, `CUR_ZERO_MAX_V` 0.120, zero learned with a warm board |
| AM32 `stuck_rotor_protection` | on, read back: the ESC has no short-circuit protection of its own |
| PMW3901 | hold NRESET low, release after 50 ms, then software reset |
| Temperature | `imu_temp_c` is that of the barometer; log both IMUs. Barometer drift by warm-up about 1 m [C] |
| Height without ToF | the ToF is guaranteed to 0.8 m over a dark floor, 0.7 m in the sun [D] |

## 6. Test plan of the first boards

Propellers off until T8. Limits marked * are a choice, to be corrected after the first board. Stop at the first failure.

| Test | How | Pass |
|---|---|---|
| **T1 FC, first power** | rails to ground with a meter; 5 V at TP9, limit 0.5 A; 12 V at J1, limit 0.3 A; steps to 25.2 V | no rail below 50 Ω*; 5.0 V ± 3 %, 3.30 V ± 2 %; ripple ≤ 30 mV pp*; at 12 V ≤ 0.25 A* |
| **T2 ESC, first power** | no motors; 12 V, limit 0.2 A; then 9 and 25.2 V | 10.0 V ± 3 % (from 12 V up), 3.30 V ± 3 %; ≤ 0.1 A*; no MOSFET above +10 K* |
| **T3 sensors at rest** | 60 s raw log; six positions; nose north, east, tilt 20° | gyro ≤ 0.10 °/s, accelerometer ≤ 1.5 mg, compass ≤ 0.6 µT, barometer ≤ 2 Pa, all rms*; signs as in the FC handover; heading within 5°, ≤ 5° change when tilted; matrix determinant −1 |
| **T4 current** | clamp meter at 0 / 3 / 10 / 20 A, FC at 25 and 60 °C; pull CUR | zero 30–70 mV (R71, R72); error ≤ 0.3 A or 5 %; open wire refused at rest |
| **T5 signals** | oscilloscope: DShot, phases at 9 / 16.8 / 25.2 V; reset of the H7 under throttle | bit time ± 1 %; phase ≤ 48 V (80 % of 60 V) at 25.2 V; motor off ≤ 0.5 s after the last frame; KILL to stop frame ≤ 2.1 ms; settings of all four ESCs read back |
| **T6 load** | 30 min, all sensors, log, link | processor ≤ 60 %*, jitter ≤ 100 µs*, 0 lost IMU samples, 0 resets, 0 lost log records |
| **T7 ToF and flow** | white, grey, dark floor; 50 / 110 / 500 lux; slide 1 m; tilt ± 15° | ToF valid ≥ 95 % at the ceiling to be set; distance ± 5 %*; tilt error ≤ 0.1 m* |
| **T8 tied down, propellers on** | on a battery; steps 20–80 % for 20 s; each motor ± 20 %; shake the cables | no reset; GPS compass changes ≤ 30 % of the field at full current (limit of ArduPilot [D]) and heading ≤ 10°*; barometer ≤ 0.5 m*; ESC ≤ 85 °C, IMU ≤ 70 °C* |
| **T9 vibration** | raw log at 1920 Hz during T8 | no clipping; accelerometer ≤ 3 g rms*; gyro after the filters ≤ 2 °/s rms*; no line in 0–90 Hz that moves with the speed |
| **T10 radio** | closed stack, all round, 10 m; ELRS if fitted | gaps ≤ 0.25 s in 10 min; kill works with the other link in control |
| **T11 faults, no propellers** | stop IMU 1; pull GPS, Flow, TLM, CUR; phone off; battery at 3.6 / 3.5 / 3.3 V per cell | IMU 2 takes over in 10 ms; GPS cable seen in 0.5 s, Flow cable in 0.2 s; open CUR wire refused at rest; TLM: flight unchanged; landing starts at 1 s ± 0.1 s |
| **T12 first hover** | indoors, net or tether, 80 % motor limit, 10 × 60 s at 0.5–1 m | hover throttle 0.17 ± 0.04; 2.8–3.7 A; tilt error ≤ 3°*; height ± 0.15 m*; ESC ≤ 80 °C |
| **T13 position hold** | 0.8 m, then 1.5 m, three floors | within 0.3 m for 60 s*; lands by itself without ToF |
| **T14 outdoors** | wind ≤ 3 m/s, link lost = land; hover, 5 m/s, climb, GPS hold; return at ≤ 10 m last | satellites in L1 and L5; hold ± 2 m*; GPS compass and motion agree within 10° (`heading_err`); no failsafe without a cause |

Added by the electronics review:

| Measure | Pass |
|---|---|
| FC, second test step through J1 at 9.0 and 25.2 V, limit 1 A | the fixture at USB does not test F1, Q3, U1 and Q1 |
| ESC, low-side MOSFET voltage, ground spring, 6S, 30 A | below 54 V |
| ESC, phase edge at 5 and 30 A | below 2 V/ns, the figure of TI for the driver; the simulation says 2–4 V/ns. If above: watch temperature and bootstrap voltage, then decide on the driver |
| FC, input slope at a second plug-in with 4–10 V on the bus | below 0.5 V/µs |
| FC, 5 V with J5 shorted | above 4.5 V, no reset |
| 470 µF capacitor, 3 min at 12 A per motor | below 85 °C |

## 7. Left for the next revision

Own supply for the second IMU (one short on 3V3_S stops the flight); backup supply for the Teseo (27 s faster fix after a battery change); more margin on 5 V (R4 of the FC 27 → 22 kΩ, about 2.5 A instead of 1.95 A); second supply of the FC through J2 for drones with 8 motors; PAA3905 (5 lux) for the PMW3901 (110 lux). Option without copper: VL53L4CX for the VL53L1X.

## 8. Not checked

Safe operating area and avalanche of the MOSFETs, breaking capacity of the fuse, stencil, signal quality of USB and SD card, interference with GNSS and Bluetooth, land patterns of the remaining parts against the makers' drawings, behaviour of the AM32 when the FC stops.
