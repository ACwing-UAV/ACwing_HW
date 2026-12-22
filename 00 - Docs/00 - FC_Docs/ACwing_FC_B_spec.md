# ACwing FC rev B – Specification (draft 2, 2026-12-22)

Status: **draft for approval**. No schematic or layout yet. Only one prototype will be built: this design is released as the **new FC rev A**, and the current rev A (STM32WB55) is archived unbuilt; "rev B" is the working name until then. Supersedes the H562 + ST67W feasibility study (2026-11-13).

Draft 2 changes: ST-only active silicon, board 55 × 55 mm with 45 × 45 mm M3 mounting, ST power chain, ST sensors, microSD logging.

## 1. Use cases

| # | Vehicle | Propulsion | Battery | Sensors | Positioning |
|---|---|---|---|---|---|
| 1 | Mini-UAV, indoor and outdoor | brushed (ACwing ESC 1S) | 1S | flow + ToF, baro | flow only |
| 2 | Mini-UAV, outdoor | brushless, 4-in-1 ESC | 2S–6S | flow, baro, GPS + mag | GPS |
| 3 | Mini-UAV, indoor | brushless, 4-in-1 ESC | 2S–6S | flow, baro | Qorvo UWB |
| 4 | UAV, outdoor | brushless, ESC(s) | 2S–6S | flow, baro, GPS + mag | GPS |

Firmware targets: **ArduPilot** (main), ACwing custom firmware (IEKF) as an alternative build. Betaflight / INAV compatibility is not a goal (ST IMUs, 45 mm mount).

## 2. Architecture decisions (agreed 2026-12-22)

- **Component constraint: all active silicon from STMicroelectronics where ST offers the function.** Passives, crystals, connectors and the microSD socket are free. Any non-ST active part needs a documented exception (none at draft 2).
- **Flight MCU: STM32H743VIT6** (Cortex-M7 480 MHz, 2 MB flash, 1 MB RAM, LQFP-100, 8 U(S)ARTs). Native ArduPilot target (ChibiOS hwdef). LCSC C114409.
- **BLE: STM32WB5MMG module** (STM32WB55 inside, integrated antenna, certified) as a coprocessor on a UART of the H7. The H7 drives WB NRST and BOOT0 → WB firmware update through the H7. Every STM32WB55 has only 1 USART + 1 LPUART, hence the H7 for flight.
- **Format: 55 × 55 mm, M3 holes on 45 × 45 mm** (frame provision also used by "mini APM" class controllers), grommet-isolated, holes isolated from GND. The extra area is used for antenna, magnetometer and power isolation, not for more features.
- **Power: ST two-stage chain 1S–6S → 5 V** (see §4); ST has no single buck-boost covering 2.7–26 V.
- **UWB: external Qorvo DWM3001C module on a UART connector** (module computes the position).
- **Layers: 4, 1.0 mm** (signal / GND / power+signal / signal). L2 is an unbroken GND plane under the IMUs, the H7, the converters and the WB5MMG; no signal on L2.

## 3. Design rules (all boards)

PCBWay standard class: different-net clearance ≥ 0.11 mm, track ≥ 0.105 mm, **every non-touching copper pair ≥ 0.106 mm including same-net**, no via in SMD pads (exposed thermal pads excepted, documented), min hole 0.2 mm, 1.0 mm board, 4 layers, ENIG recommended (LGA, QFN, LQFP 0.5 mm). Blue mask, white legend.

## 4. Power tree

| Rail | Source | Load (est.) | Part (ST) |
|---|---|---|---|
| VBAT 3.2–25.2 V (1S–6S) | ESC link pin 1 (and battery pads) | – | Transil SMA6J26A + ferrite/RC input filter, reverse-polarity P-MOSFET (ST, Vds ≥ 40 V) |
| PRE 4.5 V | **L6983** sync buck, 3.5–38 V in (42 V abs. max), 3 A; in 1S it runs in dropout (≈ VBAT) | feeds the buck-boost | L6983 (QFN16 3 × 3) |
| 5V | **STBB1-APUR** buck-boost, 2.0–5.5 V in, 1 A out | ELRS ~0.25 A, GPS ~0.1 A, UWB ~0.15 A, flow ~0.05 A, WB module | STBB1-APUR (DFN10 3 × 3, LCSC C967636) |
| 3V3_D | LDO from 5V, 1 A | H7, microSD, WB module, logic | LDL1117S33 |
| 3V3_S | ultra-low-noise LDO from 5V, 250 mA | IMUs, baro, mag | LDLN025 |
| VBUS | USB-C | FC-only bench power through an ideal-diode OR into 5V; motors inhibited | ST ideal diode / P-FET |

Constraints and risks of the ST chain:
- 5 V budget ≈ 0.6–0.7 A with all peripherals; **LED strips are not powered from the FC 5V** (ESC BEC or VBAT-side BEC).
- 6S transients: the L6983 abs. max is 42 V and the SMA6J26A clamps at ≤ 42.1 V at its full rated Ipp; the input ferrite/RC filter keeps the real surge current far below Ipp. **To be verified on the bench with motor regen spikes before release.**
- 1S: L6983 UVLO falling ≤ 3.15 V → the FC stays up down to ~3.2 V; the ESC 1S low-voltage cut-off must be above this.
- Efficiency ≈ 0.8 overall (two stages); dissipation < 0.5 W at full 5 V load.

Measurements: VBAT divider up to 30 V, ESC current input (CUR pin), 5V and VBUS monitor.

## 5. Sensors (ST)

| Function | Part | Bus | Note |
|---|---|---|---|
| IMU 1 | LSM6DSV16X | SPI1 | ArduPilot driver to be checked; develop if missing |
| IMU 2 | ISM330DHCX | SPI4 | different die family on its own bus (dual-IMU redundancy); same driver work |
| Baro | LPS22DF | I2C2 (internal) | ST lists drones as a target; ArduPilot LPS2XH driver to be extended (rev A WHO_AM_I issue known) |
| Mag (FC) | IIS2MDC, **optional / DNP** | I2C2 | farthest corner from converters and ESC connectors; GPS-module mag preferred in cases 2 and 4 |
| Logging | microSD socket (SDMMC1, 4-bit) | SDMMC | ST makes no serial flash; microSD is the ArduPilot default |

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
| USB-C | USB FS, USBLC6-2SC6 ESD | OTG FS |
| LED / buzzer pads | WS2812 data, buzzer (ST low-side FET) | TIM, GPIO |
| SWD | H7 SWD + NRST, pads on the **top** side | – |

UART count: RC, GPS, TELEM, FLOW, BLE link, ESC A TLM, ESC B TLM, UWB = 8 → all H7 U(S)ARTs used, none shared. 8 DShot outputs; timer and DMA allocation taken from an existing ArduPilot H743 hwdef.

## 7. Layout constraints

- IMUs at the board centre, inside the hole pattern, away from the converter inductors and motor-signal routing; solid GND under them.
- WB5MMG on one board edge with the module keep-out on all layers; no cable connectors next to it.
- Power entry and both converters along the edge opposite the IMUs and the mag.
- Mag (if fitted) on the farthest corner from converters, ESC connectors and LED data line.
- Baro under a foam cover, shaded from light, not next to LEDs.
- ≥ 1 mm from any pad to the M3 hole annular ring; holes not connected to GND.
- No via in pads, ≥ 0.106 mm between all non-touching copper (same net included), checked with the island script before each export.

## 8. Impact on the other boards

- **ESC 1S (lite)**: 55 × 55 / 45 × 45, 4 brushed stages, ST parts, reverse polarity, BT2.0 / XT30, single side → `01 - ESC_1S_Docs/ACwing_ESC1S_B_spec.md`.
- **ESC 4-in-1 (new)**: 2S–6S, 35 A per motor, 55 × 55 / 45 × 45, STM32G071 + STDRIVE101 + 60 V ST MOSFETs, AM32; one for quad, two (links A + B) for hexa / octo → `05 - ESC_4in1_Docs/ACwing_ESC4in1_A_spec.md`.
- Commercial 4-in-1 ESCs (30.5 / 20 mm) remain usable by cable, mounted separately.
- **Mech A1** (1S mini frame) must move to the 45 × 45 mount.
- **GPS board**: rev C with UART to the FC (ArduPilot), ST mag.
- **Flow board**: firmware to MSP-over-UART (hardware mostly reusable).

## 9. Firmware

- ArduPilot hwdef (H743), bootloader, defaults per use case.
- **ArduPilot drivers for LSM6DSV16X, ISM330DHCX and LPS22DF** if missing upstream (first task: check upstream, then develop and submit).
- WB5MMG firmware: BLE ↔ UART MAVLink bridge (configuration and telemetry; never the flight link).
- ACwing custom firmware: port to the H7 as an alternative build.

## 10. Open points

Closed: 4 layers 1.0 mm; UWB DWM3001C on UART; ST constraint scope; 45 × 45 mount on 55 × 55; ST power chain; ST sensors; microSD logging; other boards after FC rev B.

Still open (schematic phase):
1. Upstream ArduPilot support for LSM6DSV16X / ISM330DHCX / LPS22DF / IIS2MDC → driver plan.
2. 6S transient margin of the L6983 (bench test plan).
3. WB5MMG sourcing for PCBWay assembly (consigned parts).
4. Exact ST part numbers for the P-MOSFET and the VBUS ideal diode, with stock check.
