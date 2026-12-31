# ACwing rev A boards – handover to the firmware (FC and ESC)

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-31 · Compared with the firmware main b023be8. Pins and sensors of the FC: `ACwing_FC_HANDOVER_FW.md`, `ACwing_FC_pinmap.md`. ESC: `ACwing_ESC_spec.md`. Nothing has been built or measured.

## 1. Before the first board is programmed

| # | Item | Where |
|---|---|---|
| 1 | Own board folder and letter for the FC, pins copied from `fc_b` (no pin has changed) | `04 - FC_H7_FW/board/`, `boot/board_id.py`, `release_list.py:40`, `releases.ts:176`, `Makefile:13` |
| 2 | IMU matrices: both IMUs are on the bottom | `ACwing_FC_HANDOVER_FW.md`, section 3 |
| 3 | H7 and Bluetooth module in any order (BOOT0 of the module is held low by R70). Radio stack only through TP6–TP8 | FC specification, section 3 |

As `fc_b` the board accepts images with the old matrices, and refuses all new ones after a later change of name.

## 2. Before the first flight

| # | Item | Value / where |
|---|---|---|
| 4 | **Compass**: sensor axes are left-handed, every matrix needs determinant −1 | `BOARD_MAG_MAP`, `APP_GPS_MAG_MAP`, `MAG_AXIS_MAP`; tools `calibMagAxes.m:122`, `magcalib.py:57`: try all 48 matrices, sign from the known dip |
| 5 | **Current**: scale **0.0147 V/A** (now 0.016), `CUR_ZERO_MAX_V` **0.120** (now 0.040) | `BOARD_CUR_V_PER_A`, `cur_sum.c`, `battery.md`, `test_batt.c`. R71 and R72 of the FC lift the zero by 69 mV, so it stays positive and is learned at rest; an open wire reads far above 0.120 V and is refused. Learn it with a warm board |
| 6 | **Kill switch of the radio** effective whenever its link is valid | `rc_switches.c`, `arm_edge()` |
| 7 | Drivers for red LED (PD14, high = on) and buzzer (PE13), driven by faults and battery level | none exists in the H7 firmware |
| 8 | Link lost: land for the first flights, not climb to 30 m | `fsAppLong`, `fsRadio`, `rthAlt`; best in the profile of Mech B1 (`frame.c`) |
| 9 | Vehicle model of Mech B1: 3.5 inch, lever 60.5 mm, 3.43 N | `vehicle-model.md` still has 3 inch, 55 mm, 2.88 N |
| 10 | **Raw record of both IMUs** (1920 Hz or more, larger file) | the log has 50 Hz: vibration cannot be seen, `gyroNotch` cannot be set |
| 11 | `IMU_ODR=1920` | at 960 Hz the blades fold into 0–90 Hz at 17 400–21 000 rpm |
| 12 | Heading from the compass of the GPS board | the FC compass cannot be corrected with the total current |
| 13 | PMW3901: hold NRESET low, release after 50 ms, software reset | its supply rises faster than the data sheet asks |

## 3. AM32 on the ESC

Base target `AT32DEV_F421` (groups AT_B, AT_045): no pin differs. An own target is needed for the scale.

| Setting | Value |
|---|---|
| Current scale, offset | 15 mV/A, 0 |
| Voltage divider | 110 |
| Current limit | **off**: every controller measures the current of the whole battery |
| Low-voltage cut-off | **off**: it stops the motors in flight |
| Telemetry at intervals | **off**: four outputs share TLM, the FC asks one at a time |
| 3D mode | off |
| PWM | 24 kHz |
| Dead time | at least 400 ns (base target 500 ns) |
| Stuck rotor protection | **on**: the ESC has no short-circuit protection of its own |
| Direction, seen from above | M1, M4 clockwise; M2, M3 counter-clockwise |
| Poles | of the motor fitted |

- M1 rear right, M2 front right, M3 rear left, M4 front left.
- The FC has no pass-through for the AM32 tool: program, set and read back each controller over SWD before stacking (all pads on the bottom, one-sided fixture; coordinates in the ESC specification, section 6).
- Motor lines low at power-up, otherwise the AM32 bootloader does not start the motor firmware.

## 4. Later

Less delay from gyro to motor (7.1 → 4.3 ms calculated: 1920 Hz, one frame per step, optional sensor filter off), after the raw record. Temperature of both IMUs in the log (`imu_temp_c` is that of the barometer) and compensation of the barometer. Bidirectional DShot (hardware ready: timer capture, free DMA streams), moving notch filter 100–430 Hz, CRSF telemetry, pass-through, AUX and USART6.

## 5. Tests on the bench

1. Board flat, front up, right up: values in `ACwing_FC_HANDOVER_FW.md`, section 3.
2. Compass: nose to magnetic north, then east, then 20° roll and pitch: the heading must stay.
3. Current: compare with a clamp meter at 0, 3, 10 and 20 A; pull the CUR wire: refused at rest.
4. Kill switch with the app in control and the radio only connected.
5. Signal strength of Bluetooth in the closed stack, all round, at 10 m.
6. Full test plan with limits: `ACwing_production_review_2026-12-31.md`, section 6.
7. Motors turn only on a battery, never on a laboratory supply; propellers off until all signs are right.
