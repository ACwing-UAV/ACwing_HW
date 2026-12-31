# ACwing FC rev A – handover to the firmware

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-31 · Only what changes against the former FC B. Pins: [pin map](ACwing_FC_pinmap.md), board: [specification](ACwing_FC_spec.md).

> **State on 2026-12-31:** firmware main `e104ebc` has the board `fc_a` with the matrices of section 3, the drivers of the red LED and the buzzer and the corrected calibration tools. What is still to do, first of all the current input, is in [ACwing_revA_HANDOVER_FW.md](../04%20-%20System_Docs/ACwing_revA_HANDOVER_FW.md). This page stays for pins, places and axes.

## 1. Pins: no change

Compared pin by pin in the two `design.py`: 100 pins of the STM32H743 and all pins of the STM32WB5MMG, **0 differences** in nets and peripherals. New since 2026-12-31: R70, 10 kΩ from WB_BOOT0 (PB14) to ground; R71 and R72, 470 kΩ from 3V3_D to CUR_A (PC4) and CUR_B (PC5). For the ROM bootloader of the module drive PB14 high, push-pull. Sensors, bus addresses, dividers and ESC links are the same.

## 2. LEDs: changed

| | FC B | ACwing FC |
|---|---|---|
| PD14, TIM4_CH3, net LED_DIN | data line of four WS2812 LEDs | **red LED7 "ERR"**: high = on, plain output or PWM |
| PE1, net LED_STAT | yellow status LED | same, "STAT", high = on |
| no pin | green power LED | same, "PWR" |

- Drivers for the red LED and the buzzer (PE13, high = sound) are in the firmware since #232.
- Meaning of the red LED: fault / low battery. Colour codes and orientation lights of the four RGB LEDs no longer exist.
- PWM for brightness: TIM4 channel 3. The other channels of TIM4 are not used by the board.
- The current budget no longer needs an LED limit at 2S. Switching off unused Qwiic ports at low battery stays.

## 3. Sensors: same parts and buses, new places and directions

Not a pin change, but the matrices of FC B do not fit this board: both IMUs are now on the bottom. Derived from the pad positions of both boards: **check it on the bench before the first flight.**

| Sensor | Side | Position u, v (mm) | front = | right = | down = |
|---|---|---|---|---|---|
| U5 LSM6DSV16X | bottom | −2.0, −8.5 | +Y | −X | +Z |
| U6 LSM6DSV32X | bottom | 3.75, −13.25 | +X | +Y | +Z |
| U8 IIS2MDC compass | top | −20.0, −20.4 | −Y | +X | −Z |
| FC B, for comparison: both IMUs | top | | +Y | +X | −Z |

X, Y, Z are the axes of the chip, front = edge with the ESC connectors, u = right, v = front, origin = board centre.

**Compass: left-handed axes.** ST confirms it for the LIS2MDL in its forum, and its code for the X-NUCLEO-IKS4A1 gives the IMU "seu" and the compass "neu"; we take the same for the IIS2MDC. The matrix sensor to body therefore has determinant −1. In the firmware since #229 and #230 (ADR 0029), **derived from the layout, not measured**: `BOARD_MAG_MAP` {0,−1,0, −1,0,0, 0,0,1}, x to the right, y backward, z up.

- A matrix and its negative fit a calibration equally well: the sign comes from the known dip of the field.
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

1. Current input with R71 and R72, raw record of the IMUs, kill switch and the rest: [common handover](../04%20-%20System_Docs/ACwing_revA_HANDOVER_FW.md), section 3.
2. Bench test of section 3 on the first board, then the compass calibration in the closed stack.
