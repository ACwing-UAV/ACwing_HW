# ACwing FC rev B – Specification (draft 1, 2026-12-22)

Status: **draft for approval**. No schematic or layout yet. Supersedes the H562 + ST67W feasibility study (2026-11-13).

## 1. Use cases

| # | Vehicle | Propulsion | Battery | Sensors | Positioning |
|---|---|---|---|---|---|
| 1 | Mini-UAV, indoor and outdoor | brushed (ACwing ESC 1S) | 1S | flow + ToF, baro | flow only |
| 2 | Mini-UAV, outdoor | brushless, 4-in-1 ESC | 2S–6S | flow, baro, GPS + mag | GPS |
| 3 | Mini-UAV, indoor | brushless, 4-in-1 ESC | 2S–6S | flow, baro | Qorvo UWB |
| 4 | UAV, outdoor | brushless, ESC(s) | 2S–6S | flow, baro, GPS + mag | GPS |

Firmware targets: **ArduPilot** (main), Betaflight / INAV compatible pinout where it costs nothing, ACwing custom firmware (IEKF) as an alternative build.

## 2. Architecture decisions (agreed 2026-12-22)

- **Flight MCU: STM32H743VIT6** (Cortex-M7 480 MHz, 2 MB flash, 1 MB RAM, LQFP-100 14 × 14 mm, 8 U(S)ARTs). Native ArduPilot target (ChibiOS hwdef), as on Matek H743 / MicoAir743 boards. LCSC C114409, 3 870 in stock, ~9 $.
- **BLE: STM32WB5MMG module** (STM32WB55 inside, integrated chip antenna and matching, 32 MHz and 32 kHz crystals, certified CE/FCC/…; LGA-86, 7.3 × 11 mm) as a coprocessor on a UART of the H7. Replaces the discrete WB55 + MLPF + chip antenna: no RF line to route, antenna isolation = module at the board edge with the manufacturer's keep-out. LCSC stock is low (6); DigiKey ~6 700 → consigned or sourced by PCBWay.
  - Note: every STM32WB55 package has only 1 USART + 1 LPUART, hence the H7 for flight.
  - The H7 controls WB NRST and BOOT0 → the WB firmware is updated through the H7 (WB UART bootloader), no extra debug connector needed in the field.
- **Format: 36 × 36 mm, M3 holes on 30.5 × 30.5 mm** with grommets (standard for 2–6S 4-in-1 ESCs and frames). The 1S mini-UAV uses the same FC on a 30.5 mount (ESC 1S board to be adapted, see §8).
- **Power: buck-boost 1S–6S → 5 V on the FC**, then low-noise 3.3 V LDOs. No brown-out on 1S.
- **UWB: external Qorvo DWM3001C module on a UART connector** (module computes the position; MAVLink/NMEA-like output to the H7). Decided 2026-12-22.
- **Layers: 4, 1.0 mm** (signal / GND / power+signal / signal), decided 2026-12-22 for cost and weight. Constraint: L2 is an unbroken GND plane under the IMUs, the H7, the 5 V converter and the WB5MMG; no signal routed on L2.

## 3. Design rules (all boards)

PCBWay standard class: different-net clearance ≥ 0.11 mm, track ≥ 0.105 mm, **every non-touching copper pair ≥ 0.106 mm including same-net**, no via in SMD pads (exposed thermal pads excepted, documented), min hole 0.2 mm, 1.0 mm board, 4 layers, ENIG recommended (LGA, QFN, LQFP 0.5 mm). Blue mask, white legend.

## 4. Power tree

| Rail | Source | Load (est.) | Part (proposal) |
|---|---|---|---|
| VBAT 2.7–26 V (1S–6S) | ESC link pin 1 (and battery pads, optional) | – | input TVS + reverse-polarity P-FET / ideal diode, 10 µF ×2 + bulk pad |
| 5V | **LTC3115-1** (abs. max 45 V on VIN/PVIN) buck-boost, 2.7–40 V in, 1 A at 5 V for VIN ≥ 3.6 V, 2 A for VIN ≥ 6 V | ELRS ~0.25 A, GPS ~0.1 A, UWB ~0.15 A, flow ~0.05 A, LEDs, WB module | LTC3115-1 (DFN or TSSOP-20) |
| 3V3_D | LDO from 5V, 500 mA | H7, flash, WB module, logic | low-dropout LDO |
| 3V3_S | low-noise LDO from 5V, 150 mA | IMUs, baro, mag | separate LDO, filtered |
| VBUS | USB-C | FC-only bench power through an ideal-diode OR into 5V; motors inhibited | – |

Input protection (closed): 6S full = 25.2 V. TVS SMAJ26A (standoff 26 V, clamp ≤ 42.1 V at rated Ipp) stays below the LTC3115-1 45 V absolute maximum; plus ≥ 47 µF/35 V low-ESR bulk at the input. Reverse polarity by P-FET (Vds ≥ 40 V). LTC3115-1 kept (the -2 adds no benefit at this load).

Measurements: VBAT divider for up to 30 V (ADC with separate VREF+ on the LQFP-100), ESC current input (CUR pin, scale set in firmware), 5V and VBUS monitor.

## 5. Sensors

| Function | Part (proposal) | Bus | Reason |
|---|---|---|---|
| IMU 1 | ICM-42688-P | SPI1 | ArduPilot / Betaflight / PX4 supported, recommended for new designs |
| IMU 2 | BMI270 | SPI4 | second IMU on its own bus (ArduPilot dual IMU, different vendor) |
| Baro | **DPS368XTSA1** (LCSC C3232508, ~10k in stock) | I2C2 (internal) | supported by ArduPilot and Betaflight; under a foam cover, away from LEDs and airflow |
| Mag (FC) | **IIS2MDC** (same as rev A, ArduPilot driver to be confirmed in hwdef), **optional / DNP** | I2C2 | placed at the corner farthest from the 5 V converter and the ESC connectors; GPS-module mag preferred in cases 2 and 4 |
| Flash | W25N01GV 1 Gbit NAND | SPI2 | ArduPilot / Betaflight blackbox logging |

The rev A LSM6DSV16X / LPS22HH pair is dropped: not all supported by ArduPilot / Betaflight, and the sensor-hub topology does not fit two-IMU ArduPilot builds. The IIS2MDC is kept only as the optional FC mag, on I2C2 directly.

## 6. Interfaces and connectors

| Connector | Signals | H7 resource |
|---|---|---|
| ESC A, JST-SH 8 p (standard 4-in-1 pinout) | VBAT, GND, CUR, TLM, M1–M4 | TIM (DShot / PWM, DMA), UART RX, ADC |
| ESC B, JST-SH 8 p | VBAT (sense only), GND, CUR, TLM, M5–M8 | TIM, UART RX, ADC |
| RC (ELRS / CRSF), JST-SH 4 p | 5V, GND, TX, RX | UART |
| GPS + mag, JST-GH 6 p (Pixhawk-style) | 5V, TX, RX, SCL, SDA, GND | UART + I2C1 |
| TELEM / companion, JST-GH 6 p | 5V, TX, RX, CTS, RTS, GND | UART with flow control |
| FLOW + ToF, JST-SH 4 p | 5V, GND, TX, RX (MSP) | UART |
| UWB, JST-SH 6 p | 5V, 3V3, TX, RX, RST, GND | UART8 + GPIO |
| I2C aux (Qwiic), JST-SH 4 p | 3V3, GND, SCL, SDA | I2C1 |
| USB-C | USB FS, ESD protected | OTG FS |
| LED / buzzer pads | WS2812 data, buzzer (low-side FET) | TIM, GPIO |
| SWD | H7 SWD + NRST, pads on the **top** side | – |

UART count: RC, GPS, TELEM, FLOW, BLE link, ESC A TLM, ESC B TLM, UWB/spare = 8 → all H7 U(S)ARTs used, none shared. Motor outputs: 8 DShot-capable channels, timer and DMA allocation copied from an existing ArduPilot H743 board to avoid DMA conflicts.

## 7. Layout constraints

- IMU 1 and 2 at the board centre, away from the 5 V converter inductor and motor-signal routing; solid GND under them.
- WB5MMG on a board edge, antenna overhanging or with the full keep-out from the module datasheet on all layers; no ESC/GPS cables routed past it.
- 5 V converter and VBAT input on the edge opposite the IMUs and the mag.
- Mag (if fitted) on the farthest corner from the converter, the ESC connectors and the LED data line.
- Baro with a foam cover and a light-tight cap area; not next to LEDs.
- No via in pads, ≥ 0.106 mm between all non-touching copper (same net included), checked with the island script before each export.

## 8. Impact on the other boards

- **GPS board**: ArduPilot expects the GPS on a UART (UBX/NMEA) and the mag on I2C → GPS rev C with UART to the FC; rev B keeps I2C only for the custom firmware.
- **Flow board**: ArduPilot and Betaflight read flow + rangefinder over MSP on a UART (e.g. MicoAir / Matek MTF-01 style) → Flow firmware to MSP-over-UART (hardware mostly reusable).
- **ESC 1S board**: reverse-polarity protection, high-current battery connector (BT2.0 / XT30), single-side assembly, and a 30.5 mm mount variant to sit under the 36 × 36 FC.

## 9. Firmware

- ArduPilot hwdef for the board (H743), bootloader, defaults per use case (frame, ESC protocol, sensors).
- WB5MMG firmware: BLE ↔ UART MAVLink bridge (configuration and telemetry; never the flight link).
- ACwing custom firmware: port the existing FC firmware to the H7 (IEKF, control law) as an alternative build.

## 10. Open points

Closed 2026-12-22: input TVS (SMAJ26A) and converter (LTC3115-1); baro DPS368; mag IIS2MDC (DNP option); 4 layers 1.0 mm; UWB DWM3001C on UART; other boards updated after FC rev B.

Still open (schematic phase):
1. Confirm the IIS2MDC driver path in ArduPilot; fall back to a supported mag if absent.
2. WB5MMG sourcing for PCBWay assembly (LCSC stock 6 pcs → consigned parts).
3. Placement feasibility of 36 × 36 on 4 layers; if the L2 GND plane cannot stay unbroken, revisit 6 layers.
