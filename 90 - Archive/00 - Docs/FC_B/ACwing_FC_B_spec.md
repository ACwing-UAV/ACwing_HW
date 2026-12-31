# ACwing FC rev B – Specification (draft 6, 2026-12-23)

> **Superseded by [ACwing FC](../../../00%20-%20Docs/00%20-%20FC_Docs/ACwing_FC_spec.md) (project 08), 2026-12-30.** Archived, never built.

Status: **schematic and layout complete, not yet ordered**. Project: `FC_B_KiCadProj`. Two assembled boards will be ordered (owner, 2026-12-24); all vias moved off the artwork and the legend made printable on 2026-12-25 (Gerbers of an earlier date are obsolete), corner radius 3.5 mm: this design is released as the **new FC rev A**; the current rev A (STM32WB55) is archived unbuilt. "Rev B" is the working name until then; the board already carries "REV A".

| Draft | Change |
|---|---|
| 6 | Joint review (hardware and UAV): ESC pins 1 / 2 in the Betaflight order, 5 V current limit raised, spare serial port on pads, free copper round the screw holes, slot bridged at 2.4 GHz; order codes and production files |
| 5 | As designed: input fuse and voltage ramp, one 3.3 V regulator per Qwiic chain, protected 5 V ports on JST-GH, LEDs at 5 V, passives on the bottom side, plane slot round the magnetometer |
| 4 | Brushed motors and 1S dropped (owner); L7987 replaces the LTC3115-1 |
| 3 | ACwing firmware primary; front = ESC edge; MCU at the centre; ESC pin order of rev A |
| 2 | ST-only active silicon; 55 × 55 mm, 45 × 45 mm M3; microSD |

## 1. Use cases

| # | Vehicle | Battery | Sensors | Positioning |
|---|---|---|---|---|
| 2 | Mini-UAV, outdoor, 4-in-1 ESC | 2S–6S | flow, baro, GPS + mag | GPS |
| 3 | Mini-UAV, indoor, 4-in-1 ESC | 2S–6S | flow, baro | Qorvo UWB |
| 4 | UAV, outdoor, one or two ESCs (4–8 motors, flat or coaxial) | 2S–6S | flow, baro, GPS + mag | GPS |

Firmware: **ACwing firmware (IEKF) is primary**; ArduPilot is a compatibility goal. Betaflight / INAV are not goals.

## 2. Architecture

- **Active silicon from ST wherever ST offers the function.** Exceptions: D6 (12 V Zener), RGB LEDs.
- **Flight MCU STM32H743VIT6** (LQFP-100) at the board centre.
- **BLE module STM32WB5MMG** on USART3 with flow control: configuration and telemetry; **on the indoor version also the control link (owner, 2026-12-24)**, with the failsafes of `04 - System_Docs/ACwing_B1_electronics_reply_and_plan.md`. The H7 drives its NRST and BOOT0.
- **55 × 55 mm, M3 on 45 × 45 mm**, 4.0 mm isolated holes for grommets. Front = the edge with the ESC connectors.
- **4 layers, 1.0 mm**: F.Cu signals / In1 solid GND / In2 GND with +5V and 3V3_D islands / B.Cu signals.
- UWB: external module on the AUX UART.

## 3. Design rules

PCBWay standard class: clearance ≥ 0.11 mm, track ≥ 0.105 mm, **every separate copper pair ≥ 0.106 mm including same-net**, no via within 0.11 mm of an SMD pad (exposed pad of U1 excepted; its vias sit between the paste openings), hole 0.2 mm, ENIG, blue mask, white legend. Common rules of all boards: [ACwing_board_rules.md](../../../00%20-%20Docs/04%20-%20System_Docs/ACwing_board_rules.md); measured on the Gerber files in `ACwing_FC_B_audit.txt`.

## 4. Power

| Rail | Source | Load (est.) | Parts |
|---|---|---|---|
| VBAT 6.0–25.2 V | **only ESC A link, pin 1** | 0.93 A at 7.4 V, 1.15 A at 6.0 V with every load on | F1 2 A 63 V fuse → D1 SMAJ26A → Q3 STN3P6F6 input ramp → FB1 |
| +5V | U1 L7987, 516 kHz, peak limit 3.0 A typical, 2.4 A minimum | 1.24 A | L1 XAL5050-103 (as on the ST demo board), D2 STPS2L60A |
| 3V3_D | U2 DCP3601NMR buck, 1 A | 0.41 A | MCU, WB module, microSD |
| 3V3_S | U3 LDLN025 | 30 mA | IMUs, barometer, magnetometer |
| QWA_3V3, QWB_3V3 | U9, U11 LD39050PU33R from +5V, 500 mA each | 0.15 A each | one per Qwiic chain, enable and power-good to the MCU |
| RC_5V, AUX_5V | U15, U16 STMPS2151 from +5V | 0.15 / 0.10 A | current-limited 5 V ports, always on |
| VBUS | USB-C through D3 | bench only | Q1 separates the battery buck when USB is present |

- **Input ramp**: ST limits VIN and VCC of the L7987 to 0.5 V/µs. Q3 with C70, C71, R61 gives 0.04 V/µs at 6S; FET peak 8 W for 1.4 ms, 4.7 mJ (simulated, threshold 2–4 V). At 6 V input and the highest threshold Q3 drops about 0.4 V.
- **R9 = 4.7 kΩ** holds VBUS down against the hot leakage of D3; with 100 kΩ, Q1 could turn off in flight.
- There is no reverse-polarity protection on the FC: the ESC must provide it.
- One JST-SH contact is rated 1 A: on 2S the firmware must limit the LEDs and switch off unused Qwiic ports at low battery. Measure it.
- Power-good of U9 and U11 is valid only while their enable is high.
- Measurements: VBAT (36 V full scale), 5V, VBUS, CUR A, CUR B. CUR inputs: 10 kΩ + 10 nF and a BAT54S clamp; at most 3.3 V from the ESC.

## 5. Sensors

| Function | Part | Bus | Note |
|---|---|---|---|
| IMU 1 | LSM6DSV16X | SPI1 | right of the MCU |
| IMU 2 | LSM6DSV32X | SPI4 | ±32 g, common sampling trigger IMU_SYNC on INT2 of both |
| Baro | LPS22DF, 0x5D | I2C2 | rear-left corner, under foam |
| Mag | IIS2MDC, 0x1E | I2C2 | rear-left corner |
| Logging | microSD | SDMMC1, 4 bit | bottom side, slot to the rear |

## 6. Connectors

| Connector | Pins | MCU |
|---|---|---|
| J1 ESC A, JST-SH 8 | **1 VBAT, 2 GND**, 3 CUR, 4 TLM, 5–8 M1–M4 | TIM3, UART5 RX, ADC |
| J2 ESC B, JST-SH 8 | 1 NC, 2 GND, 3 CUR, 4 TLM, 5–8 M5–M8 | TIM5, USART1 RX, ADC |
| J3 Qwiic A, J4 Qwiic B, JST-SH 4 | 1 GND, 2 3V3, 3 SDA, 4 SCL | I2C1, I2C4 |
| J5 ELRS, J6 AUX, **JST-GH 4** | 1 GND, 2 5V, 3 RX (MCU input), 4 TX (MCU output) | UART4, USART2 |
| J7 USB-C | USB FS, DFU | OTG FS |
| Fixture pads, bottom, 1.5 mm, 2.54 mm pitch | H7: DIO CLK RST 3V3; BLE: DIO CLK RST GND; near the USB connector: 5V (VBUS) GND | SWD |
| Spare serial port, bottom pads "UART TX RX" | TX = MCU output; ground on the GND pad below | USART6, PC6 / PC7 |
| Buzzer pads "+ BUZZ −", right edge | + is 5 V, − is switched by Q2 | |
| BOOT button | hold at power-up for USB DFU | |
| LEDs | 4 RGB in the corners (front, rear), power and status LED near USB | TIM4 CH3 |

Connector families are frozen (confirmed by the owner, 2026-12-23). **ESC pin order = Betaflight order (owner, 2026-12-23)**; rev A had GND on pin 1 and VBAT on pin 2. Other makers differ (SpeedyBee, Holybro): check every ESC cable with a meter before the first battery. J5 and J6 are JST-GH on purpose: with JST-SH a swapped cable would put 5 V on a 3.3 V Qwiic sensor. JST-GH also latches.

**Programming.** First time: pogo-pin fixture on the bottom pads, located by the four 4.0 mm holes; power through the 5V pad (VBUS), so that Q1 keeps the battery converter apart. Later: H7 through USB (DFU or own bootloader), BLE module through the H7 (it drives NRST and BOOT0 and is wired to the module's USART1, pins of the ROM bootloader). Debug: the same fixture, or thin enamelled wires on the pads.

A magnetic buzzer contains a magnet: mount it away from the rear-left corner (U8).

Pin allocation: [ACwing_FC_B_pinmap.csv](ACwing_FC_B_pinmap.csv), generated from the design and checked against the ST pin data.

## 7. Layout

- Top: power, MCU, sensors, connectors. **Bottom: microSD and low passives** (series, pull-up and filter parts); nothing taller than the card socket.
- **Slot in all planes round the magnetometer corner**, open on one side: supply return current cannot flow under U8. Calculated DC field at U8 with 1.24 A of 5 V load: about 1.2 µT with the slot, about 15 µT without (first layout, 1.0 A). Inductors, ESC cables and motors are not included.
- No tracks or vias under U7, U8; none on the top layer under U5, U6. Only sensor nets enter the corner of U7 and U8.
- **C76–C78 (100 pF) bridge the slot at 2.4 GHz** (it is about 24 mm long, near a quarter wave) and stay open at DC. Never replace them with 0 Ω.
- Antenna area of the WB5MMG: no copper on any layer, sizes as in the ST placement drawing (7.6 × 2.5 mm). The module sits at mid-edge, not in a corner as ST prefers: range is lower than the best case, enough for configuration and telemetry; measure RSSI.
- No signal copper within 3.9 mm of the screw hole centres.
- **Non-magnetic screws** (nylon, brass or titanium), above all at the hole beside U8 (8.9 mm away).
- Some B.Cu signals cross the edges of the In2 islands: motor lines with 100 Ω, slow signals, one UART, IMU data lines (no clock) and one microSD data line (SD_D3). C74, C75 and the ground stitching give the return path. USB and the SD and SPI clocks do not cross.
- Silkscreen: connector tags and pin names, brand, orientation marks, the same artwork on both sides; no reference designators. Gold corner accents are mask openings over the GND pour (exposed GND 0.65 mm from the edge: keep a conductive frame off them); `copper_check.py` verifies them. Three fiducials per side.

## 8. Checks done

| Check | Result |
|---|---|
| Pins against ST data, netlist against design, ERC, DRC | clean; two library notices (module and card socket footprints) without effect |
| Same-net gaps, vias near pads | none below the limit |
| Voltage drop with every load on | at most about 35 mV on +5V |
| Independent reviews (layout, electronics) | findings applied, except those in section 9 |

Nothing has been measured on hardware yet.

## 9. Open points

1. Stock on the order day, above all LPS22DF, DCP3601NMR and WB5MMG.
2. PCBWay must confirm: panel with rails, routed with mouse-bites and no V-score, no tab at U13, J1–J8 or the gold corners; bottom side first; X-ray of U1, U5–U8, U13.
3. DMA: all 16 streams are taken when every UART, both IMUs, the ADC and 8 DShot outputs use DMA. Bidirectional DShot must reuse the timer streams. SDMMC1 reaches only AXI SRAM, I2C4 only SRAM4.
4. Q1 and Q3 temperature, current limit of U1 and 2S current: measure.
5. Feedback of both converters is taken a few millimetres from the output capacitors (a few mV of error).
6. EXTI lines: IMU2_INT1 (PC13) and BARO_INT (PD13) share line 13, QWB_FLT (PC15) and MAG_DRDY (PD15) share line 15. Poll the barometer and QWB_FLT.
7. In flight near a loaded ESC the on-board magnetometer is not reliable (tens of µT): use it for the first heading, then the external compass.
8. ESC motor inputs must not carry 5 V pull-ups: PA7 and PB1 are not 5 V tolerant.

## 10. Other boards and firmware

- **ROS 2**: the MCU cannot run a full ROS 2 node (Linux and DDS needed). It can run a micro-ROS / Micro XRCE-DDS client on FreeRTOS and appear as a ROS 2 node through an agent on a companion computer or ground station. Link: AUX UART (no flow control) or USB. The companion computer needs its own 5 V supply: the AUX port gives 0.5 A at most. With USB in flight use a cable without the 5 V wire, otherwise the FC switches to USB power.
- **ESC 4-in-1**: 2S–6S, 25 A continuous and 45 A for 10 s per motor; one board for quad, two identical boards for hexa / octo, flat or coaxial (owner, 2026-12-25) → `05 - ESC_4in1_Docs/ACwing_ESC4in1_A_spec.md`. It needs reverse-polarity protection on the VBAT pin of the link, CUR ≤ 3.3 V and link pin order as above. The FC can fly first with a commercial 4-in-1 ESC.
- **New brushless frame** on the 45 × 45 mount, below 250 g → `04 - System_Docs/ACwing_frame_B1_mechanical_handover.md`.
- **GPS board**: Teseo-LIV4F (I2C 0x3A) needs a driver; the firmware only has the u-blox one.
- **Firmware**: mixer table and motor-to-output map for every frame (ESC specification, section 5), SPI port of the IMU driver, LSM6DSV32X, LPS22DF and IIS2MDC drivers, H7 port, BLE bridge on the WB5MMG.
