# ACwing FC rev A – Specification

**Author:** Andrea Cirillo (ACwing) · **Date:** 2027-01-02 · **State:** ready to order as a prototype, never built, nothing measured · **Project:** `01 - FC_KiCadProj`

History: circuit of the former FC B (55 × 55 mm, archived) on a smaller board, with single-colour LEDs instead of the RGB ones.

**[D]** decided by the owner, **[C]** calculated, **[M]** measured on the CAD model, **[E]** estimate. Axes: origin = board centre, **u** = right, **v** = front, seen from above, in mm.

![ACwing FC, top](ACwing_FC_3D.jpg)

![ACwing FC, bottom](ACwing_FC_3D_bottom.jpg)

Other documents: [pin map](ACwing_FC_pinmap.md) · [handover firmware](ACwing_FC_HANDOVER_FW.md) · [handover mechanics](ACwing_FC_HANDOVER_MECH.md) · [board rules](../04%20-%20System_Docs/ACwing_board_rules.md) · `ACwing_FC.step` · `ACwing_FC_mech_outline.dxf`

## 1. Overview

| Item | Value |
|---|---|
| Use | multirotors with 4 to 8 motors, one or two 4-in-1 ESCs, 2S–6S |
| Size | **46.0 × 46.0 mm**, corner radius 3.5 mm, 1.0 mm thick |
| Holes | 4 × Ø4.0 mm, isolated, on **30.5 × 30.5 mm**, for M3 grommets |
| Front | edge with the two ESC connectors |
| Layers | 4: F.Cu signals / In1 solid ground / In2 ground with +5V and 3V3_D areas / B.Cu signals |
| Parts | 193 fitted, 79 BoM lines; 93 on the top, 100 on the bottom; 6 fiducials |
| Mass | about 11 g [E] |
| Silicon | ST wherever ST offers the function |
| Firmware | ACwing firmware (IEKF) first; ArduPilot is a compatibility goal |

## 2. Parts per block

| Block | Parts |
|---|---|
| Flight MCU | U4 STM32H743VIT6 (LQFP-100) at the centre, Y1 16 MHz |
| Bluetooth | U13 STM32WB5MMG module, USART3 with flow control; the H7 drives its reset and BOOT0; R70 10 kΩ holds BOOT0 low |
| IMU 1 / IMU 2 | U5 LSM6DSV16X on SPI1 / U6 LSM6DSV32X (±32 g) on SPI4, common trigger IMU_SYNC; **both on the bottom** |
| Barometer, compass | U7 LPS22DF (0x5D), U8 IIS2MDC (0x1E) on I2C2, rear left, top |
| Logging | J8 microSD, SDMMC1 4 bit, bottom |
| Input | F1 fuse 2 A 63 V, D1 SMAJ30A (clamps above the SMBJ26A of the ESC, so that a surge ends there and F1 stays whole), Q3 STN3P6F6 (voltage ramp), FB1 |
| +5V | U1 L7987TR, 516 kHz, L1 XAL5050-103, D2 STPS2L60A |
| 3V3_D | U2 DCP3601NMR, L2 SWPA4030S 10 µH |
| 3V3_S (sensors) | U3 LDLN025M33R |
| Qwiic 3.3 V | U9 (A), U11 (B) LD39050PU33R, 500 mA each, switched by the MCU |
| 5 V ports | U15 (ELRS) STMPS2151STR 0.5 A, U16 (AUX) **STMPS2171STR 1 A**, current limited, always on |
| USB or battery | Q1 STR2P3LLH6, D3 BAT60J |
| ESD | U10, U12 (Qwiic), U14 (USB) USBLC6-2SC6; C80 100 nF 1.8 mm from pin 5 of U12 (since 2026-12-31, C56 is 17 mm away) |
| ESC current inputs | 10 kΩ + 10 nF, clamp D7 / D8, **bias R71 / R72 470 kΩ to 3V3_D** (since 2026-12-31) |
| Buzzer | Q2 STR2N2VH5, D5 BAT60J |

## 3. Connectors

**Pin names are not printed on the board.** Printed: the name of every connector and a triangle at pin 1 of J1–J6.

### J1, J2: ESC links (JST-SH 8, front edge, top)

| Pin | J1 ESC A | u | J2 ESC B | u |
|---|---|---|---|---|
| **1** | **VBAT** (6.0–25.2 V, supplies the FC) | −2.4 | not connected | +9.4 |
| **2** | **GND** | −3.4 | **GND** | +8.4 |
| 3 | CUR (0–3.3 V) | −4.4 | CUR | +7.4 |
| 4 | TLM (serial, into the FC) | −5.4 | TLM | +6.4 |
| 5 | M1 | −6.4 | M5 | +5.4 |
| 6 | M2 | −7.4 | M6 | +4.4 |
| 7 | M3 | −8.4 | M7 | +3.4 |
| 8 | M4 | −9.4 | M8 | +2.4 |

Seen from above with the front up, both connectors read from left to right:

```
          front
   J1 ESC A            J2 ESC B
 8 7 6 5 4 3 2 1     8 7 6 5 4 3 2 1
             ^pin 1              ^pin 1
```

> **Warning: reversed cables.** The order is that of Betaflight; the ACwing ESC uses the same, so the cable is straight, 1 to 1. Many ready-made cables and other ESCs are reversed or in another order. With a reversed cable the battery voltage goes to pin 8 (M4) and ground to M3: **this destroys the MCU.** Check every cable with a meter, pin by pin, before the first battery.

### Other connectors

| Connector | Place | Pins | Pin 1 |
|---|---|---|---|
| J3 Qwiic A, JST-SH 4 | right edge, v +6.6, top | 1 GND, 2 3.3 V, 3 SDA, 4 SCL | rear end (v +5.1) |
| J4 Qwiic B, JST-SH 4 | right edge, v −1.4, top | same | rear end (v −2.9) |
| J5 ELRS, JST-GH 4 | rear edge, u −5.35, **top** | 1 GND, 2 5 V, 3 RX (into the FC), 4 TX (out of the FC) | left end from above (u −7.2) |
| J6 AUX, **JST-GH 6** | rear edge, u −6.6, **bottom**, below J5 | **1 5 V (1 A), 2 TX1, 3 RX1, 4 RX2, 5 TX2, 6 GND**; TX out of the FC, RX into the FC | u −3.5: left end seen from below, front up |
| J7 USB-C | rear edge, u +4.75, top | USB full speed, DFU, bench supply | |
| J8 microSD | bottom, centre (14.35, −3.25) | | **card goes in from the right edge** |

J5 and J6 are JST-GH on purpose: with JST-SH a swapped cable would put 5 V on a 3.3 V Qwiic device. **J5 and J6 have different pin orders (ground is pin 1 of J5 and pin 6 of J6):** the number of pins keeps the plugs apart.

### AUX: a generic port (since 2027-01-02) [D]

- **The order is the one of the Pixhawk TELEM ports** (5 V, TX, RX, CTS, RTS, GND). A Pixhawk telemetry radio with its own cable fits: pins 4 and 5 have the same directions as CTS (in) and RTS (out), so the firmware may use them as such, as plain GPIO.
- Two serial ports, 3.3 V levels, 100 Ω in every line: port 1 = USART2 (PD5, PD6), port 2 = USART6 (PC6, PC7), the latter also at the pads TP13 and TP14. Use the pads or the pins, never both at once.
- **The FC needs nothing at this port.** UWB, telemetry radio, GPS or on-board computer: the firmware gives each port its role.
- **5 V, 1 A for both devices together.** What the supply of the FC allows with everything else on, limited by the 1 A contact of J1 [C]: **4S–6S 1.0 A, 3S (9.9 V) 0.6 A, 2S (6.6 V) 0.1 A.** At USB the FC and AUX share the current of the USB port: feed a computer from its own supply on the bench.
- A Raspberry Pi Zero 2 W (about 0.6 A, no USB devices on it) fits; a board that asks for 5 V / 2 A or more, as the Radxa Zero 3W, needs its own converter: then leave pin 1 open and connect only signals and ground.

### LEDs, button, buzzer (top)

| Part | Name | Colour | Meaning | Position |
|---|---|---|---|---|
| LED7 | ERR | red | fault / low battery; PD14 (net LED_DIN), high = on, plain output or PWM (TIM4_CH3) | (11.0, −21.25) |
| LED6 | STAT | yellow | status; PE1, high = on | (13.0, −21.25) |
| LED5 | PWR | green | 3.3 V present, no software | (15.0, −21.25) |
| SW1 | | | BOOT: hold at power-up for USB DFU | (18.9, −9.3) |
| TP11 | BUZ+ | | buzzer +, 5 V, pad 1.75 × 2 mm | (21.0, −14.95) |
| TP12 | BUZ− | | buzzer −, switched by Q2 | (21.0, −18.75) |

A magnetic buzzer contains a magnet: mount it away from the compass in the rear-left corner.

### Test pads (bottom, Ø1.5 mm, names printed)

| Pad | Name | Signal | u, v |
|---|---|---|---|
| TP1 | DIO | SWDIO of the H7 | −7.75, −4.5 |
| TP2 | CLK | SWCLK of the H7 | −7.25, −7.75 |
| TP3 | RST | reset of the H7 | 1.5, 1.5 |
| TP4 | 3V3 | 3V3_D | 18.25, −20.5 |
| TP5, TP10 | GND | ground | −21.0, 15.25 / 21.0, −13.25 |
| TP6 | BLE DIO | SWDIO of the module | −12.25, −2.75 |
| TP7 | BLE CLK | SWCLK of the module | −14.0, 3.0 |
| TP8 | BLE RST | reset of the module | −14.0, 0.25 |
| TP9 | 5V | VBUS, supply for the fixture | 10.0, −12.75 |
| TP13 | TX | AUX port 2, USART6, PC6, out | −9.75, 0.0 |
| TP14 | RX | AUX port 2, USART6, PC7, in | −7.0, −0.5 |
| TP15 | 3V3 S | 3V3_S, sensor supply | −12.1, −8.95 |
| TP16 | BUCK | 5V_BUCK, 5 V of the L7987 before Q1 | −18.4, 10.95 |
| TP17 | VBAT | battery voltage behind Q3 and FB1, **up to 25.2 V** | −5.05, 21.45 |

The pads are **not on a common grid**: a programming fixture needs its own drilling, located by the four holes. The positions are also in the DXF, layer `FIXTURE_PADS_BOTTOM`. First programming: fixture, supplied through TP9. This does not test the battery path: second step through J1 with TP15–TP17. **The radio stack of the BLE module goes in through TP6–TP8 only.** Later: H7 through USB; the application of the module through the H7 (ROM bootloader pins). Any order of programming: R70 (10 kΩ to ground, since 2026-12-31) keeps BOOT0 of the module low until the H7 drives it.

## 4. Power

| Rail | Source | Load [E] |
|---|---|---|
| VBAT 6.0–25.2 V | **only J1 pin 1** | |
| +5V | L7987, peak limit 3.7 A typical, 3.1 A minimum (R4 22 kΩ) [C] | about 0.9 A with everything on but AUX, plus AUX up to 1.0 A |
| 3V3_D | DCP3601NMR, 1 A | 0.41 A |
| 3V3_S | LDLN025 | 30 mA |
| Qwiic A, B | LD39050, 500 mA each | 0.15 A each |
| ELRS 5 V | STMPS2151, 0.5 A | 0.15 A, peaks 0.39 A |
| AUX 5 V | STMPS2171, 1 A | 0.10 A with UWB, 1.0 A at most |
| VBUS | USB-C through D3; Q1 then disconnects the battery converter | bench only |

- **No reverse-polarity protection, neither on the FC nor on the ACwing ESC.** A battery connected the wrong way round destroys the ESC: its MOSFETs short the battery through their body diodes. On the FC D1 then conducts forward and fuse F1 opens, so the FC should survive with a blown fuse (not tested). **Decided by the owner on 2026-12-31: keyed battery connector (XT30), no protection circuit.** Check the polarity at the ESC pads with a meter before the first battery.
- Q3 ramps the input voltage at about 0.04 V/µs at 6S [C]; ST allows 0.5 V/µs at the L7987.
- One JST-SH contact is rated 1 A: at 2S measure the current; the firmware should switch off unused Qwiic ports at low battery.
- **Current reading (R71, R72) [C]:** ADC voltage = 0.979 × CUR + 69 mV. The ground of the FC lies above that of the ESC under load; without the bias a small current read below 0 V. The firmware must take the zero at rest (about 35–65 mV expected, not 0) and the scale 0.979; an open CUR wire reads about 3.2 V and must be refused.
- CUR inputs: at most 3.3 V. ESC motor inputs must have no 5 V pull-ups: PA7 (M2) and PB1 (M4) are not 5 V tolerant.
- Never replace C76–C78 (100 pF) with 0 Ω: they close the plane slot round the compass at 2.4 GHz only.
- Power-good of U9 and U11 is valid only while their enable is high.

## 5. Heights and mechanics [M]

| Side | Highest parts |
|---|---|
| Top | J5 4.25, J7 3.16, J1–J4 2.95, D1 2.2, all others ≤ 1.6 mm |
| Bottom | **L1 5.2**, J6 4.35, L2 3.1, D2 2.3, Q3 1.8, card socket and 1206 capacitors 1.8, others ≤ 1.6 mm |

- **Standoffs of 12 mm below the board [D]**: 6.8 mm stay free under L1, 7.7 mm under J6.
- Hardware round each hole within Ø7.8 mm on both sides. Nylon, brass or titanium screws: hole H3 (rear left) is 6.7 mm from the compass.
- Antenna of the Bluetooth module at the left edge: keep it free of metal, carbon and cables. Exposed ground rim 0.31–0.51 mm from the board edge at the corners: keep conductive frames off.

Details: [handover mechanics](ACwing_FC_HANDOVER_MECH.md).

## 6. Layout rules and checks (2027-01-02)

| Check | Result |
|---|---|
| MCU pins against the ST pin data | 0 errors |
| ERC, unconnected, schematic against board | 0 / 0 / 0 |
| DRC | 5 courtyard notes, 2 library notices, see below |
| Gap between nets | ≥ 0.110 mm (limit 0.11), no exception |
| Gap inside a net | ≥ 0.25 mm (JLCPCB asks 0.25; limit of the family 0.106) |
| Tracks | ≥ 0.12 mm, all at 0 / 45 / 90° |
| Vias | 472, all **0.46 / 0.20 mm** (ring 0.130) but one of 0.56 / 0.30 in the 5 V of AUX, none at an SMD pad except the 10 in the exposed pad of U1 |
| Copper to edge, wall between holes, mask web | 0.299 / 0.35 / 0.130 mm |
| Legend | strokes ≥ 0.15 mm, ≥ 0.155 mm from mask openings; letters 0.8 mm, five pad names 1.0 mm (CLK, 5V, 3V3 S, BUCK, VBAT) |
| Voltage drop, 2.14 A on +5V, 1.0 A of it at AUX [C] | +5V ≤ 33 mV, AUX 3 mV, 3V3_D 8 mV, ground 4 mV |
| Field at the compass, same load [C] | 3.3 µT (about 1.5 µT at 0.1 A from AUX), without inductors, ESC cables and motors |
| USB pair | 24.3 / 23.4 mm, no via |

**Accepted exceptions**
- Courtyards: J1 and J2 touch the 4.0 mm hardware circle of the front holes, J6 that of H3 (the copper keep-out of 3.4 mm is met; the housing of J6 is 4.5 mm from the axis of H3); C48 and C50 overlap the courtyard of U8 (body gaps about 0.3 mm).
- Library notices: footprints of U13 and J8 differ from the KiCad library on purpose.
- In2 also carries six short signal pieces: QWB_FLT 4.1, BLE_CTS 4.2, BLE_RTS 2.8, AUX_RX 2.0, AUX_TX 1.8, BOOT0 1.3 mm.
- A 2.2 mm ground stub at pad 86 of U13 reaches into the antenna strip; ST lists this pad as VSS.

## 7. Known weak points

1. Bluetooth antenna at mid-edge, not in a corner as ST prefers: less range. Measure RSSI.
2. The IMUs are 13 and 19 mm from L1 on the same side, the compass 7 mm from a screw. Near a loaded ESC use the compass only for the first heading, then the external one.
3. Long slow lines: TLM_A 64, CUR_A 45, VBAT_SNS 42 mm.
4. 65 of 155 signal vias have no ground via within 1.2 mm (no room).
5. On the bottom, the SD lines, the data lines of IMU 2 and slow signals cross borders of the supply areas in In2. IMU 1 clock and data, USB and motor lines do not.
6. USB plug next to J5 and J6: a plug body of 12.4 mm overlaps them. Use a slim plug.
7. Interrupt lines 13 and 15 are shared by two signals each: see the pin map.

8. Current at AUX moves the compass reading: 2 to 3° between 0.1 and 1.0 A [C]. Calibrate with the device running.
9. Heat with 1 A at AUX (U1, L1, D2, U16): calculated margins only, **measure it at 6S and in the closed stack**.

## 8. Not verified

- Nothing has been built or measured: temperatures (Q1, Q3, U1, L1), current limit, 2S current, noise, radio range, mass.
- ST's layout figure for the Bluetooth module (pad 86) could not be opened; the pin table was used.
- Sensor axes are derived from the footprints: check them on the bench.
- Two independent reviews were made on the files on 2026-12-31 ([production review](../04%20-%20System_Docs/ACwing_production_review_2026-12-31.md)); a second person has not reviewed the layout yet. Production files: folder `ACwing_FC_production`, start with the order notes.
- The board file is in the KiCad 10 format (20260206).

## 9. Ordering notes

One layout for PCBWay and JLCPCB; **PCBWay is advised for the first lot**, because five parts are not in the JLCPCB catalogue. The values below are for PCBWay. Full text for both: `ACwing_FC_production/ACwing_FC_order_notes.txt`.

| Item | Value |
|---|---|
| Board | 46 × 46 mm, 4 layers, **1.0 mm**, 35 µm outside, 15 µm inside |
| Surface | **OSP**, **black** mask, white legend (owner, 2027-01-01). Test and buzzer pads get paste and come tinned; the bare rim turns brown with time: looks only |
| Class | gap ≥ 0.11 mm, track ≥ 0.12 mm, vias **0.46 / 0.20 mm** (ring 0.130 mm) |
| Assembly | both sides; X-ray of U1, U5–U8, U13 |

Ask PCBWay to confirm: the 0.130 mm ring (advanced class, 5 mil = 0.127 mm) and the 0.110 mm gaps; the panel (rails, routed, no V-score, no tab at U13, J1–J8 or the bare rim); the side order, with L1, L2 and J6 on the bottom.

Confirm before ordering, no substitutes without asking:
- **STM32H743VIT6**, **STM32WB5MMGH6TR**, LPS22DFTR: stock.
- Regulators: **L7987TR**, **DCP3601NMR**, LDLN025M33R, LD39050PU33R.
- **STMPS2151STR (U15) and STMPS2171STR (U16): from ST only, never swapped** (same package, 0.5 and 1 A).
- LSM6DSV16XTR and LSM6DSV32XTR share the same footprint: they must not be swapped.
