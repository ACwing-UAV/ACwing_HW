# ACwing FC rev B – Specification (draft 3, 2026-12-23)

Status: **draft for approval**. No schematic or layout yet. Only one prototype will be built: this design is released as the **new FC rev A**, and the current rev A (STM32WB55) is archived unbuilt; "rev B" is the working name until then. Supersedes the H562 + ST67W feasibility study (2026-11-13).

Draft 3 changes (expert review + owner decisions 2026-12-23): ACwing firmware is the primary target; LTC3115-1 replaces the ST two-stage chain; front = ESC edge; MCU at the board centre; ESC pin order fixed to rev A; IMU 2 = LSM6DSV32X; IMUs beside the MCU, all parts on the top side.

Draft 2 changes: ST-only active silicon, board 55 × 55 mm with 45 × 45 mm M3 mounting, ST power chain, ST sensors, microSD logging.

## 1. Use cases

| # | Vehicle | Propulsion | Battery | Sensors | Positioning |
|---|---|---|---|---|---|
| 1 | Mini-UAV, indoor and outdoor | brushed (ACwing ESC 1S) | 1S | flow + ToF, baro | flow only |
| 2 | Mini-UAV, outdoor | brushless, 4-in-1 ESC | 2S–6S | flow, baro, GPS + mag | GPS |
| 3 | Mini-UAV, indoor | brushless, 4-in-1 ESC | 2S–6S | flow, baro | Qorvo UWB |
| 4 | UAV, outdoor | brushless, ESC(s) | 2S–6S | flow, baro, GPS + mag | GPS |

Firmware targets: **ACwing firmware (IEKF) is primary**; ArduPilot is kept as a compatibility goal. Betaflight / INAV compatibility is not a goal (ST IMUs, 45 mm mount).

## 2. Architecture decisions (agreed 2026-12-22)

- **Component constraint: all active silicon from STMicroelectronics where ST offers the function.** Passives, crystals, connectors and the microSD socket are free. Any non-ST active part needs a documented exception (one: LTC3115-1, §4).
- **Flight MCU: STM32H743VIT6** (Cortex-M7 480 MHz, 2 MB flash, 1 MB RAM, LQFP-100, 8 U(S)ARTs). Native ArduPilot target (ChibiOS hwdef). LCSC C114409.
- **BLE: STM32WB5MMG module** (STM32WB55 inside, integrated antenna, certified) as a coprocessor on a UART of the H7. The H7 drives WB NRST and BOOT0 → WB firmware update through the H7. Every STM32WB55 has only 1 USART + 1 LPUART, hence the H7 for flight.
- **Format: 55 × 55 mm, M3 holes on 45 × 45 mm** (frame provision also used by "mini APM" class controllers), grommet-isolated, holes isolated from GND. The extra area is used for antenna, magnetometer and power isolation, not for more features.
- **Power: LTC3115-1 buck-boost 1S–6S → 5 V** (see §4). Documented non-ST exception: ST has no buck-boost covering 2.7–26 V, and the L6983 + STBB1 chain of draft 2 fails at 1S (L6983 needs 3.5 V) and at 6S transients (42 V abs. max vs 42.1 V TVS clamp).
- **Front of the board = the edge with the two ESC connectors** (rev A flew corner-first, 45°).
- **UWB: external Qorvo DWM3001C module on a UART connector** (module computes the position).
- **Layers: 4, 1.0 mm** (signal / GND / power+signal / signal). L2 is an unbroken GND plane under the IMUs, the H7, the converters and the WB5MMG; no signal on L2.

## 3. Design rules (all boards)

PCBWay standard class: different-net clearance ≥ 0.11 mm, track ≥ 0.105 mm, **every non-touching copper pair ≥ 0.106 mm including same-net**, no via in SMD pads (exposed thermal pads excepted, documented), min hole 0.2 mm, 1.0 mm board, 4 layers, ENIG recommended (LGA, QFN, LQFP 0.5 mm). Blue mask, white legend.

## 4. Power tree

| Rail | Source | Load (est.) | Part (ST) |
|---|---|---|---|
| VBAT 3.0–25.2 V (1S–6S) | **only through ESC A link pin 2** (owner decision 2026-12-23: no battery or extra supply pads) | – | 26 V unidirectional TVS (clamp 42.1 V < 45 V), ferrite, input ceramics + bulk. Reverse-polarity protection on the ESC boards; FC-side P-FET to be decided in the schematic (gate clamp needed at 6S, Vds > TVS clamp) |
| 5V | **LTC3115-1**, 2.7–40 V in, 45 V abs. max, forced PWM; 1 A for VIN ≥ 3.6 V, 2 A for VIN ≥ 6 V | external loads + 3V3_D buck: ≈ 0.92 A all loads, ≈ 0.57 A in use case 1 | LTC3115-1 (non-ST exception) |
| 3V3_D | synchronous **buck** from 5V, 1 A (a linear LDO would dissipate ≈ 1 W) | H7 250 mA, microSD 100, UWB 150, WB module 15, expansion bus | ST part to be selected |
| 3V3_S | ultra-low-noise LDO from 5V through a ferrite, 250 mA | IMUs, baro, mag | LDLN025 |
| VBUS | USB-C | FC-only bench power ORed into 5V; motors inhibited | ST ideal diode / P-FET |

Notes:
- LED strips are not powered from the FC 5V.
- One JST-SH contact is rated 1 A. In 1S the firmware runs the H7 at a reduced clock (≈ 200 MHz) and limits the LEDs: target ≤ 0.85 A at 3.2 V (estimate, measure on the prototype).
- Below 3.6 V the 5 V output capability drops (estimate 0.7–0.8 A at 3.0 V): bench test down to 3.0 V. Battery cut-off 3.3 V under load.

Measurements: VBAT divider up to 30 V, ESC current input (CUR pin), 5V and VBUS monitor.

## 5. Sensors (ST)

| Function | Part | Bus | Note |
|---|---|---|---|
| IMU 1 | LSM6DSV16X | SPI1 | ArduPilot driver exists; the ACwing driver is I2C-based and needs an SPI port |
| IMU 2 | **LSM6DSV32X** | SPI4 | ±32 g headroom against vibration clipping; same driver family as IMU 1 |
| Baro | LPS22DF | I2C4 (internal) | ST lists drones as a target; no ArduPilot driver; ACwing driver to be written |
| Mag (FC) | IIS2MDC | I2C4 (internal) | farthest corner from converters and ESC connectors; GPS-module mag preferred in cases 2 and 4 |
| Logging | microSD socket (SDMMC1, 4-bit) | SDMMC | ST makes no serial flash; microSD is the ArduPilot default |

## 6. Interfaces and connectors

| Connector | Signals | H7 resource |
|---|---|---|
| ESC A, JST-SH 8 p, **rev A pin order** | **1 GND, 2 VBAT**, 3 CUR, 4 TLM, 5–8 M1–M4 | TIM (DShot / PWM, DMA), UART RX, ADC |
| ESC B, JST-SH 8 p, rev A pin order | 1 GND, 2 NC, 3 CUR, 4 TLM, 5–8 M5–M8 | TIM, UART RX, ADC |
| RC (ELRS / CRSF), JST-SH 4 p | 5V, GND, TX, RX | UART |
| GPS + mag, JST-GH 6 p (Pixhawk-style) | 5V, TX, RX, SCL, SDA, GND | UART + I2C1 |
| TELEM / companion, JST-GH 6 p | 5V, TX, RX, CTS, RTS, GND | UART with flow control |
| FLOW + ToF, JST-SH 4 p | 5V, GND, TX, RX (MSP) | UART |
| UWB, JST-SH 6 p | 5V, 3V3, TX, RX, RST, GND | UART8 + GPIO |
| I2C aux (Qwiic), JST-SH 4 p | 3V3, GND, SCL, SDA | I2C1 |
| USB-C | USB FS, USBLC6-2SC6 ESD | OTG FS |
| LEDs (proposal) | 4 × RGB 2020 (WS2812 type): two at the ends of the front edge, two at the ends of the rear edge; plus power and status LEDs near USB. Supplied from 5V through a silicon diode so that 3.3 V data meets the logic threshold without a level shifter | TIM + DMA |
| Buzzer pads | buzzer (ST low-side FET) | TIM |
| SWD | H7 SWD + NRST, pads on the **top** side | – |

UART count: RC, GPS, TELEM, FLOW, BLE link, ESC A TLM, ESC B TLM, UWB = 8 → all H7 U(S)ARTs used, none shared. 8 DShot outputs; timer and DMA allocation taken from an existing ArduPilot H743 hwdef.

**Under review with the owner (2026-12-23):** keep the Qwiic daisy chain as the main expansion bus. Proposal: two Qwiic ports on separate I2C buses (right edge), ELRS and one AUX UART (UWB, or GPS / telemetry for ArduPilot; same pin order as ELRS) on the rear edge. It replaces the GPS / TELEM / FLOW / UWB / I2C rows above.

Pin allocation: [ACwing_FC_B_pinmap.csv](ACwing_FC_B_pinmap.csv) (checked against ST open pin data; expansion connectors will change it).

## 7. Layout constraints

- MCU at the board centre. IMUs beside it on the top side, opposite to the power stage, ≥ 30 mm from the inductor; no tracks or vias under them on the top layer. Lever arm (≈ 13–16 mm) corrected in firmware.
- All parts on the top side except the **microSD socket (bottom, slot toward the rear edge)**; bottom also carries GND fill, logo and front arrow. The SDMMC bus changes layer once, with GND vias beside it, and runs over GND on L3.
- L4 is referenced to L3, not L2: L3 is mostly GND with compact power islands, and no L4 track crosses an island edge. No split or slot in L2.
- Silkscreen: connector pin names, brand, orientation marks and artwork only; no reference designators.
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

1. Expansion connectors: Qwiic chain and UART ports (owner).
2. 1S thrust margin with the 55 × 55 boards (about 3 g more bare board each than 40 × 40).
3. WB5MMG antenna keep-out: read the dimensions in the datasheet figures before placement.
4. Part numbers with stock check: 3V3_D buck, VBUS OR device, TVS.
5. WB5MMG sourcing for PCBWay assembly (consigned parts).
6. GPS rev B carries a Teseo-LIV4F (I2C 0x3A, NMEA); the firmware has only a u-blox M10 driver (0x42).
