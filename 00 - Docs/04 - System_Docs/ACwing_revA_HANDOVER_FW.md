# ACwing rev A boards – handover to the firmware

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-31, 22:30 · Compared with ACwing_FW main `3d70042` by reading the code. Nothing has been built or measured: values are calculated unless marked.

**In short:** every code change asked for in the first version of this page is in firmware main. **What is left needs hardware:** the acceptance tests of section 3 and the settings of section 4.

## 1. What changed in the hardware

| Board | Change | Effect on the firmware |
|---|---|---|
| FC | R71, R72: 470 kΩ from 3V3_D to CUR_A and CUR_B, behind the 10 kΩ | the pin reads 0.979 × sensor + 69 mV: done, #246 |
| FC | R70: 10 kΩ to ground at BOOT0 of the Bluetooth module (PB14) | H7 and module can be programmed in any order. For the ROM bootloader drive PB14 high, push-pull |
| FC | Probe pads TP15 3V3_S, TP16 5V_BUCK, TP17 VBAT; C80 | none |
| ESC | High-side gate resistors 10 Ω, bleeder on the battery bus | dead time stays at 400 ns or more |
| ESC | All programming pads on the bottom: D1–D4 SWDIO, C1–C4 SWCLK, 3V3, GND | none. **C1 and 3V3 moved by 0.2 mm on the evening of 2026-12-31:** take the coordinates for the fixture from the ESC specification, section 6 |
| ESC | J1 in front of the battery pads (#41) | none: same connector, same pin order |
| Flow | lens axis at (−0.25, −5.82) mm, not on the package centre | none: 0.46 mm is nothing against the lever arms |

No pin has changed on any board. The pin map in the firmware (`board/fc_a/ACwing_FC_pinmap.md`) is identical to ours: SHA-256 `97121cb9286540e07aa7b50d2aa836bdc3ed82e5a334d75f60349defd0ee6f40`.

## 2. Done in main

Do not do these again.

| Point | Where | Request |
|---|---|---|
| Own board `fc_a`, both IMUs on the bottom, IMU matrices | `board/fc_a/board_pins.h` | #229 |
| Left-handed compass: determinant −1 on FC and GPS | `BOARD_MAG_MAP`, `APP_GPS_MAG_MAP`, ADR 0029 | #229 |
| Calibration tools: sign of the field from gravity | `magcalib.py`, `calibMagAxes.m` | #230 |
| KILL switch of the radio, whoever flies | `rc_switches.c`, `kill_edge()` | #231 |
| Red LED and buzzer | `BOARD_BUZZER`, alarms | #232 |
| Mech B1: land when the link is lost, 3.5 inch model, AM32 table | `frame.c`, `dshot.md` | #233 |
| Warning before flight: receiver fitted, `rcKillSw` 0 | CHECKS item 6 | #245 |
| **Current input with R71 and R72:** 14.7 mV/A, zero up to 120 mV; from 2.0 V (130 A) unknown, for a wire that opens in flight. New pin map, texts on pads, programming and stuck rotor protection | `cur_sum.c`, `board_pins.h`, `battery.md`, `dshot.md`, `h7.md` | #246 |
| IMUs of the flight board at 1920 Hz, loops at 960 and 240 Hz, sensor filters chosen again | `IMU_ODR`, README of the H7 | #247 |
| Raw record of both IMUs in `ACWING.RAW`, spectra on the PC | `rawLog` (122), `acwing-tools raw` | #248 |
| Temperature of both IMUs in the log; barometer drift measured for each board | `LR_TEMP`, `baroTempCo` (123), `acwing-tools baro-temp` | #249 |
| AM32: own target with **10 mV/A** (changed 2027-01-01, before 15), settings, repeatable build, comparison of what is read back | `06 - ESC_FW` | #250 |
| Revision of the board read from PE7, PE8, PE9: all open = rev A. Firmware for another revision does not start the motors. **Rule for the hardware:** a later revision that changes a pin has to tie its code to ground, or the firmware of rev A takes it for its own board | `bsp/board_rev.c`, `h7.md` | #251 |
| PMW3901: reset low, 50 ms, software reset | `pmw_init()`. It meets the data sheet as it is | – |
| Heading from the GPS compass | `compassPrimary`, default 1 | – |

Run again on 2026-12-31 on `3d70042`, on the PC: `batt_test` 171 checks, 0 failed; `check_pins.py` 0 errors.

## 3. To accept on the first boards

| Function | Accept when |
|---|---|
| Current input | `zero_a_uv` on the console between 13 000 and 88 000 at rest; error at most 0.3 A or 5 % against a clamp meter at 0, 3, 10 and 20 A; with the CUR wire pulled at rest the current is unknown |
| Raw record | 30 minutes with all sensors and the log: 0 lost IMU samples, 0 lost records, loop jitter at most 100 µs |
| 1920 Hz | no line in 0–90 Hz of the raw record moves with the motor speed; processor load at most 60 % |
| Kill switch | app in control, radio only connected: one movement stops the motors in at most 2.1 ms from the frame |
| AM32 | the settings read back from each of the four controllers are the same as those written |

The zero of the current moves with the supply current of the FC, about 0.2 A for 50 mA: learn it with a warm board.

## 4. To set on every drone

| Setting | Value | Why |
|---|---|---|
| `rcKillSw` (121) | 1 (AUX3) or 2 (AUX4) with a receiver | off from the factory. Without it the arm switch acts only when the radio has control |
| `rawLog` (122) | 1 for the first flights | off from the factory. The flight log has 50 Hz and cannot show vibration: the motors turn at about 188 Hz in hover |
| `gyroNotch` | from the raw record, after the first flight | not from the flight log |
| `baroTempCo` (123) | measured for each board | the sign of the drift belongs to the single part, up to 0.45 Pa/K [data sheet] |
| AM32 | image and check of `06 - ESC_FW`, before the boards are stacked | the FC has no pass-through |

## 5. Open, not needed for the first flight

| Point | Detail |
|---|---|
| Gyro to motor command | 7.1 ms with the IMU at 960 Hz [C], not calculated again for 1920 Hz. 4.3 ms were possible with one frame per step and without the optional sensor filter. Decide with the raw record |
| Compass of the FC | not to be corrected with the total current: the field per ampere differs from motor to motor. As spare only. At high throttle the comparison (12°) can fail and the spare is then refused: right |
| Gyro drift indoors | 0.006 °/s per K [data sheet], about 7° per minute after 20 K, where no compass is used. The temperature is now recorded, the drift is not corrected |
| Bidirectional DShot, moving notch filter, pass-through for the AM32 tool | hardware ready: timer capture and free DMA streams |

## 6. Limits of the sensors, for parameters and texts

| Sensor | Limit |
|---|---|
| ToF VL53L1X | 0.8 m guaranteed over a dark floor, 0.7 m in the sun. First flights at 0.5–0.8 m |
| Flow PMW3901 | from 80 mm, at least 110 lux, 0–40 °C |
| CUR | sensor 0 to about 315 A, **10 mV/A since 2027-01-01: `BOARD_CUR_V_PER_A` 0.0147 → 0.0098**; the firmware uses it up to 130 A |

## 7. Tests with the first boards

Propellers off until T8. Full plan T1–T14 with limits: `ACwing_production_review_2026-12-31.md`, section 6.

1. Axes of the IMUs: flat, front up, right up; values in `ACwing_FC_HANDOVER_FW.md`, section 3. The matrices come from the layout, not from a measurement.
2. Compass: nose north, then east, then 20° of roll and pitch: the heading must stay within 5°.
3. Current, kill switch, raw record: section 3.
4. Battery path: the fixture feeds the USB side only. Second step through J1 at 9.0 and 25.2 V, limit 1 A, with TP15 to TP17.
5. Motors turn only on a battery, never on a laboratory supply.

## 8. Not checked

Behaviour of the AM32 source on our board, order of the sensor filter above 480 Hz, leakage of the clamp diodes on a real board, anything on hardware.
