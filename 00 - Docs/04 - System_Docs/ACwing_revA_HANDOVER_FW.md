# ACwing rev A boards – handover to the firmware

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-31, evening · Compared with ACwing_FW main `e104ebc` by reading the code. Hardware: pull request ACwing_HW #39. Nothing has been built or measured: values are calculated unless marked.

This page replaces the firmware lists of the cross-check and of the production review of the same day: they were written against `b023be8`, and most of their points are done since then.

**In short:** one correction must come before the first flight board is used, item 1. Its patch is ready and tested on the PC. The rest is settings, one new log record and documents.

## 1. What changed in the hardware

| Board | Change | Effect on the firmware |
|---|---|---|
| FC | **R71, R72: 470 kΩ from 3V3_D to CUR_A and CUR_B**, behind the 10 kΩ | the pin reads 0.979 × sensor + 69 mV: **item 1** |
| FC | R70: 10 kΩ to ground at BOOT0 of the Bluetooth module (PB14) | H7 and module can be programmed in any order. For the ROM bootloader drive PB14 high, push-pull |
| FC | Probe pads TP15 3V3_S, TP16 5V_BUCK, TP17 VBAT; C80 | none |
| ESC | High-side gate resistors 10 Ω, bleeder on the battery bus | dead time stays at 400 ns or more |
| ESC | **All programming pads on the bottom**: D1–D4 SWDIO, C1–C4 SWCLK, 3V3, GND | text of `dshot.md`: item 5 |
| Flow | lens axis at (−0.25, −5.82) mm, not on the package centre | none: 0.46 mm is nothing against the lever arms |

No pin has changed on any board.

## 2. Already done in main, checked in the code

Do not do these again.

| Point | Where | Request |
|---|---|---|
| Own board `fc_a`, both IMUs on the bottom, IMU matrices | `board/fc_a/board_pins.h` | #229 |
| Left-handed compass: determinant −1 on FC and GPS | `BOARD_MAG_MAP`, `APP_GPS_MAG_MAP`, ADR 0029 | #229 |
| Calibration tools: sign of the field from gravity | `magcalib.py`, `calibMagAxes.m` | #230 |
| KILL switch of the radio, whoever flies | `rc_switches.c`, `kill_edge()` | #231 |
| Red LED and buzzer | `BOARD_BUZZER`, alarms | #232 |
| Mech B1: land when the link is lost, 3.5 inch model, AM32 table | `frame.c`, `dshot.md` | #233 |
| PMW3901: reset low, 50 ms, software reset | `pmw_init()`. It meets the data sheet as it is | – |
| Heading from the GPS compass | `compassPrimary`, default 1 | – |

## 3. To do

| # | Priority | Item |
|---|---|---|
| 1 | **before the first FC is used** | Current input with the new resistors |
| 2 | **before the first flight** | Raw record of both IMUs |
| 3 | before the first flight | Kill switch: the parameter is off from the factory |
| 4 | before the first flight | IMU at 1920 Hz, with the sensor filter chosen again |
| 5 | with item 1 | Documents and copy of the pin map |
| 6 | before programming the ESC | AM32: own target, one setting more |
| 7 | after the first flights | Temperatures, open wire in flight, delay |

### Item 1 – Current input

**Today the new board would have no current at all.** The zero at rest is 35–65 mV (13–88 mV with the largest offset of the amplifier), and `CUR_ZERO_MAX_V` refuses everything above 40 mV. Shown with `batt_test`: with the voltages of R71 the ESC current is unknown at 3.1 A and at 20 A, at three values of the ground offset. The charge then comes from the voltage only.

Patch, for main `e104ebc`: `ACwing_FW_current_bias.patch`, beside this page (`git apply`). It also applies on #242.

| Change | Value |
|---|---|
| `BOARD_CUR_V_PER_A`, `fc_a` | 0.015 → **0.0147** (15 mV/A × 470 / 480). Another ESC: its own value × 0.979 |
| Limit of the zero, now a value of the board | `BOARD_CUR_ZERO_MAX_V`: **0.120** on `fc_a`, 0.040 on the NUCLEO, which has no bias |
| `BOARD_CUR_HIDDEN_A` and `hidden_v` | removed: the zero is never 0 V any more, so the estimate of 1.6 A is not needed |
| `battery.md` | text |
| `test_batt.c` | `test_hidden()` replaced by `test_bias()`: rest, 3.1 A, 20 A at 0 / 10 / 37 mV of ground offset, open wire |

Result on the PC: `batt_test` 170 checks, 0 failed. Not compiled for the STM32, not run on hardware.

Accept when: `zero_a_uv` on the console between 13 000 and 88 000 at rest; error at most 0.3 A or 5 % against a clamp meter at 0, 3, 10 and 20 A; with the CUR wire pulled at rest the current is unknown. Learn the zero with a warm board: it moves with the supply current of the FC, about 0.2 A for 50 mA.

### Item 2 – Raw record of both IMUs

`LR_ATT` has 50 Hz. The motors turn at about 188 Hz in hover and the blades pass at 564 Hz, so the log cannot show vibration, and point 3 of "Tuning" in `control.md` ("set `gyroNotch` to the peak of the flight log") cannot be done.

| Requirement | Value |
|---|---|
| Content | gyro and accelerometer of both IMUs as raw counts, sequence number, time of each FIFO read, scale, real sample rate |
| Rate of data | about 27 kB/s at 960 Hz, 54 kB/s at 1920 Hz |
| Memory | a stop of the card of 250 ms needs about 14 kB at 1920 Hz |
| File | its own, not in `ACWING.LOG`: 16 MB would last only 5 minutes. Made once in one piece, like the log |
| Switch | a parameter, off from the factory, changed only when disarmed |
| Never | delay the flight loop: a full queue drops records and counts them |

Accept when: 30 minutes with all sensors and the log, 0 lost IMU samples, 0 lost records, loop jitter at most 100 µs. PC tool: spectrum of each axis, with the motor speeds of `LR_MOTOR` beside it.

### Item 3 – Kill switch

The code is there, but `rcKillSw` (121) is **0 = off** from the factory. Without it the arm switch acts only when the radio has control. Set 1 (AUX3) or 2 (AUX4) on every drone with a receiver. Proposed: a warning in the checks before flight when a receiver is present and `rcKillSw` is 0.

Accept when: app in control, radio only connected: one movement stops the motors in at most 2.1 ms from the frame.

### Item 4 – IMU at 1920 Hz

At 960 Hz everything between 870 and 1050 Hz is folded into 0–90 Hz, the band of the rate loop. The three blades are there at 17 400–21 000 rpm, 52–67 % throttle. The filter of the sensor (`APP_GY_LPF1_BW` = `GY_LIGHT`, about 149 Hz) takes away only 15–31 dB there [assumed order].

- Build with `IMU_ODR=1920` for the flight board. The folded band of the blades then begins above 36 000 rpm, out of reach (maximum 26 700).
- **First choose `APP_GY_LPF1_BW` again:** its cut-off depends on the sample rate (README of the H7). Keep the delay at or below today's.
- The loops stay at 960 and 240 Hz.

Accept when: no line in 0–90 Hz of the raw record moves with the motor speed; processor load at most 60 %.

### Item 5 – Documents and pin map

- `board/fc_a/ACwing_FC_pinmap.md`: new copy after the merge of ACwing_HW #39. Only three texts differ (PC4, PC5, PB14), no pin. New SHA-256 for `check_pins.py`: `97121cb9286540e07aa7b50d2aa836bdc3ed82e5a334d75f60349defd0ee6f40`; commit in the README of the H7.
- `dshot.md`, AM32 settings: "SWDIO on the bottom, SWCLK, 3.3 V and ground on the top" → all on the bottom. Add the row of item 6.
- `h7.md`, first programming: the order no longer matters, BOOT0 of the module has R70.
- `control.md`, point 3 of "Tuning": the peak comes from the raw record of item 2, not from the log.

### Item 6 – AM32 on the ESC

Base target `AT32DEV_F421` (groups AT_B, AT_045): no pin differs. An own target is needed for the current scale. The table in `dshot.md` is right; **one row is missing:**

| Setting | Value | Why |
|---|---|---|
| **Stuck rotor protection** | **on** | the ESC has no short-circuit protection of its own, and the current limit is off |

Program, set and **read back** each of the four before stacking: the FC has no pass-through. Coordinates of the pads: ESC specification, section 6.

### Item 7 – Later

| Point | Detail |
|---|---|
| CUR wire that opens in flight | the pin rises to 3.2 V and the current becomes unknown, right. On a hot board the leakage of the clamp diode can hold it near 2.4 V: that reads as about 160 A. Proposed: above 2.0 V (about 130 A) unknown for Mech B1 |
| Temperature of the IMUs | `imu_temp_c` is that of the barometer (`flight_loop.c:423`), on the other side of the board. Read and log both IMUs; gyro 0.006 °/s per K [data sheet] is about 7° per minute after 20 K, indoors, where no compass is used |
| Barometer | 0.45 Pa/K [data sheet]: about 1 m during warm-up without the ToF. Compensate with its own temperature |
| Gyro to motor command | 7.1 ms today, 4.3 ms possible: 1920 Hz, one frame per step, optional sensor filter off. Only after the raw record |
| Compass of the FC | not to be corrected with the total current: the field per ampere differs from motor to motor. As spare only. At high throttle the comparison (12°) can fail and the spare is then refused: right |
| Bidirectional DShot, moving notch filter, pass-through for the AM32 tool | hardware ready: timer capture and free DMA streams |
| Board revision | PE7, PE8, PE9 are open: read 7 with pull-ups = rev A. Later boards can tie them |

## 4. Limits of the sensors, for parameters and texts

| Sensor | Limit |
|---|---|
| ToF VL53L1X | 0.8 m guaranteed over a dark floor, 0.7 m in the sun. First flights at 0.5–0.8 m |
| Flow PMW3901 | from 80 mm, at least 110 lux, 0–40 °C |
| CUR | 0 to about 210 A |

## 5. Tests with the first boards

Propellers off until T8. Full plan T1–T14 with limits: `ACwing_production_review_2026-12-31.md`, section 6.

1. Axes of the IMUs: flat, front up, right up; values in `ACwing_FC_HANDOVER_FW.md`, section 3. The matrices come from the layout, not from a measurement.
2. Compass: nose north, then east, then 20° of roll and pitch: the heading must stay within 5°.
3. Current: item 1. Kill switch: item 3.
4. Battery path: the fixture feeds the USB side only. Second step through J1 at 9.0 and 25.2 V, limit 1 A, with TP15 to TP17.
5. Motors turn only on a battery, never on a laboratory supply.

## 6. Order of work

1. Item 1 and the documents of item 5, one request, after the merge of ACwing_HW #39.
2. Item 2, then item 4: the record shows whether item 4 works.
3. Items 3 and 6 with the first boards.

Open requests of the firmware on this day: #242, #243, #244. #242 also changes `batt_board.c` and `battery.md`; the patch was checked against it.

## 7. Not checked

Behaviour of the AM32 source (settings read in its documents only), order of the sensor filter above 480 Hz, leakage of the clamp diodes on a real board, anything on hardware.
