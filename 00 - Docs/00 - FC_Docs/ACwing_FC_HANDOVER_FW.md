# ACwing FC rev A – handover to the firmware

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-30 · Only what changes against the former FC B. Pins: [pin map](ACwing_FC_pinmap.md), board: [specification](ACwing_FC_spec.md).

> **State on 2026-12-31, evening:** firmware main `e104ebc` has its own board `fc_a` with the IMU and compass matrices of section 3, the corrected calibration tools, the red LED and the buzzer. What is still to do is in [ACwing_revA_HANDOVER_FW.md](../04%20-%20System_Docs/ACwing_revA_HANDOVER_FW.md); this page stays for pins, positions and axes.

## 1. Pins: no change

Compared pin by pin in the two `design.py`: 100 pins of the STM32H743 and all pins of the STM32WB5MMG, **0 differences** in nets and peripherals. New since 2026-12-31: R70, 10 kΩ from WB_BOOT0 (PB14) to ground. For the ROM bootloader of the module drive PB14 high, push-pull. Sensors, bus addresses, dividers and ESC links are the same.

## 2. LEDs: changed

| | FC B | ACwing FC |
|---|---|---|
| PD14, TIM4_CH3, net LED_DIN | data line of four WS2812 LEDs | **red LED7 "ERR"**: high = on, plain output or PWM |
| PE1, net LED_STAT | yellow status LED | same, "STAT", high = on |
| no pin | green power LED | same, "PWR" |

- The H7 firmware has no WS2812 driver, so there is nothing to remove. **Drivers for the red LED and the buzzer (PE13) must be written**: without them there is no alarm except in the app.
- Meaning of the red LED: fault / low battery. Colour codes and orientation lights of the four RGB LEDs no longer exist.
- PWM for brightness: TIM4 channel 3. The other channels of TIM4 are not used by the board.
- The current budget no longer needs an LED limit at 2S. Switching off unused Qwiic ports at low battery stays.

## 3. Sensors: same parts and buses, new places and directions

Not a pin change, but **the FC B axis matrices are wrong on this board**. Both IMUs are now on the bottom. Derived from the pad positions of both boards: **check it on the bench before the first flight.**

| Sensor | Side | Position u, v (mm) | front = | right = | down = |
|---|---|---|---|---|---|
| U5 LSM6DSV16X | bottom | −2.0, −8.5 | +Y | −X | +Z |
| U6 LSM6DSV32X | bottom | 3.75, −13.25 | +X | +Y | +Z |
| U8 IIS2MDC compass | top | −20.0, −20.4 | **open, see below** | | |
| FC B, for comparison: both IMUs | top | | +Y | +X | −Z |

X, Y, Z are the axes of the chip, front = edge with the ESC connectors, u = right, v = front, origin = board centre.

**Compass: every matrix in the firmware is wrong, on this board, on the GPS and on the bench.** The axes of the LIS2MDL are left-handed (confirmed by ST in its forum; ST's code for the X-NUCLEO-IKS4A1 gives the IMU "seu" and the compass "neu"). We take the same for the IIS2MDC. The matrix sensor to body then needs determinant −1; `BOARD_MAG_MAP`, `APP_GPS_MAG_MAP` and `MAG_AXIS_MAP` have +1.

- `calibMagAxes.m` and `magcalib.py` try only determinant +1. A matrix and its negative fit equally well, so the tool returned the true bench matrix times −1: field reversed, heading 180° off.
- Correction of the tool: try all 48 matrices, then choose the sign with the known dip of the place.
- Bench: `MAG_AXIS_MAP` should become {−1,0,0, 0,1,0, 0,0,1}. FC and GPS: take the matrix from the corrected tool, not from a table. U8 has the same side and rotation as on FC B.
- Test: nose to magnetic north, then east, then tilt by 20° in roll and pitch: the heading must stay.

- Lever arms change for both IMUs: if the firmware uses them, take the positions above and add the place of the board in the frame.
- The barometer is at (−19.25, −9.0), top.

Bench test: board flat, top up: both IMUs read −1 g on Z (chips upside down). Front edge up: U5 reads +1 g on Y, U6 +1 g on X. Right edge up: U5 reads −1 g on X, U6 +1 g on Y.

## 4. Unchanged, still to respect

- EXTI line 13: IMU 2 and barometer; line 15: Qwiic B power-good and compass. Poll one of each pair.
- PD8 of the Bluetooth module is tied to ground: never drive it high.
- Qwiic power-good (PC14, PC15) is valid only while the enable is high and needs the internal pull-up.
- SDMMC1 reaches only AXI SRAM, I2C4 only SRAM4.

## 5. To do

1. Board definition "ACwing FC" **with its own folder and its own letter, before the first board is programmed**: the number inside the bootloader comes from the folder name. As `fc_b` the board would accept images with the old matrices, and after a later change of name refuse all new ones.
   Pins of FC B, drivers for red LED and buzzer, new IMU matrices, `BOARD_CUR_V_PER_A` 0.0147 (now 0.016) and `CUR_ZERO_MAX_V` 0.120: R71 and R72 lift the zero to 35–65 mV.
2. Bench test of section 3, then compass calibration in the closed stack.
