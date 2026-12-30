# ACwing FC rev A – handover to the firmware

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-30 · Only what changes against the former FC B. Pins: [pin map](ACwing_FC_pinmap.md), board: [specification](ACwing_FC_spec.md).

## 1. Pins: no change

Compared pin by pin in the two `design.py`: 100 pins of the STM32H743 and all pins of the STM32WB5MMG, **0 differences** in nets and peripherals. Sensors, bus addresses, dividers and ESC links are the same.

## 2. LEDs: changed

| | FC B | ACwing FC |
|---|---|---|
| PD14, TIM4_CH3, net LED_DIN | data line of four WS2812 LEDs | **red LED7 "ERR"**: high = on, plain output or PWM |
| PE1, net LED_STAT | yellow status LED | same, "STAT", high = on |
| no pin | green power LED | same, "PWR" |

- **Remove the WS2812 driver for this board**, with its DMA stream. The old data stream would only make the red LED glow.
- Meaning of the red LED: fault / low battery. Colour codes and orientation lights of the four RGB LEDs no longer exist.
- PWM for brightness: TIM4 channel 3. The other channels of TIM4 are not used by the board.
- The current budget no longer needs an LED limit at 2S. Switching off unused Qwiic ports at low battery stays.

## 3. Sensors: same parts and buses, new places and directions

Not a pin change, but **the FC B axis matrices are wrong on this board**. Both IMUs are now on the bottom. Derived from the pad positions of both boards: **check it on the bench before the first flight.**

| Sensor | Side | Position u, v (mm) | front = | right = | down = |
|---|---|---|---|---|---|
| U5 LSM6DSV16X | bottom | −2.0, −8.5 | +Y | −X | +Z |
| U6 LSM6DSV32X | bottom | 3.75, −13.25 | +X | +Y | +Z |
| U8 IIS2MDC compass | top | −20.0, −20.4 | +Y | +X | −Z |
| FC B, for comparison: both IMUs and compass | top | | +Y | +X | −Z |

X, Y, Z are the axes of the chip, front = edge with the ESC connectors, u = right, v = front, origin = board centre.

- Lever arms change for both IMUs: if the firmware uses them, take the positions above and add the place of the board in the frame.
- The barometer is at (−19.25, −9.0), top.

Bench test: board flat, top up: both IMUs read −1 g on Z (chips upside down). Front edge up: U5 reads +1 g on Y, U6 +1 g on X. Right edge up: U5 reads −1 g on X, U6 +1 g on Y.

## 4. Unchanged, still to respect

- EXTI line 13: IMU 2 and barometer; line 15: Qwiic B power-good and compass. Poll one of each pair.
- PD8 of the Bluetooth module is tied to ground: never drive it high.
- Qwiic power-good (PC14, PC15) is valid only while the enable is high and needs the internal pull-up.
- SDMMC1 reaches only AXI SRAM, I2C4 only SRAM4.

## 5. To do

1. Board definition "ACwing FC": pins of FC B, LED driver replaced, new sensor matrices.
2. Bench test of section 3, then compass calibration in the closed stack.
