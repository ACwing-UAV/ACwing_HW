# ACwing ESC 4-in-1 rev A – Specification (draft 8, 2026-12-26)

Status: **redesigned (60 V, 1.3 mΩ MOSFETs, 8 layers with 2 oz inside); schematic and board drawn, checked by rules, not ordered, nothing measured**. Brushless 4-in-1 ESC for 2S–6S; one board for quad, two identical boards (ESC link A + B) for hexa / octo, **flat or coaxial alike** (owner, 2026-12-25). Reasons and figures: [design study](ACwing_ESC4in1_A_design_study.md).

## 1. Requirements

| Item | Value |
|---|---|
| Platform | **no platform constraint**: quad, hexa and octo, flat or coaxial, with the same board and the same stack. One board type, no A / B variant, no jumper; the frame is chosen in the FC firmware |
| Battery | 2S–6S (7.4–25.2 V), design limit 30 V continuous |
| Current | **25 A continuous per motor** with airflow, **45 A for 10 s** (owner, 2026-12-24; it was 35 A continuous). **25 A continuous is not reached without a heat sink.** Calculated: about **22 A in good propeller wash, 15 A in a closed stack** (40 °C air, hottest place 115 °C, ± 4 A for the air; design study, section 9) |
| Outline | **55 × 55 mm, M3 holes on 45 × 45 mm**, stacks under the FC with the same screws |
| Interface to FC | JST-SH 8 p, **Betaflight order: 1 VBAT, 2 GND**, 3 CUR, 4 TLM, 5–8 M1–M4 |
| Signal | DShot300/600 bidirectional (eRPM), PWM fallback |
| Telemetry | KISS serial telemetry on TLM (4 MCUs, one line) + EDT |
| Firmware | **AM32** (open source, supports STM32G071 and STM32G431) |
| Components | all active silicon ST (system rule) |

## 2. Architecture (per motor channel, ×4)

| Function | Part (ST) | Note |
|---|---|---|
| MCU | STM32G071 (QFN, 64 KB) | AM32 target family with many commercial references |
| Gate driver | **STDRIVE102H** (VFQFPN40 5 × 5, 6–50 V) | own charge pump and 12 V regulator; gate current 0.5 A on, 1 A off, set by resistors; trip at 0.6 V across a MOSFET, automatic restart after about 1 ms |
| Power stage | 6 × ST N-MOSFET, logic level, PowerFLAT 5 × 6: **STL270N6LF7 (60 V, 1.3 mΩ)** (owner, 2026-12-26) | the land also takes the STL160N6LF7 (60 V, 2.5 mΩ) for prototypes and the STL320N4LF8 (40 V), the latter only after measuring the spikes; no gate resistors, snubber 1 Ω + 2.2 nF per phase |
| BEMF / phase sense | resistor dividers to MCU comparator/ADC | AM32 standard sensing |

Shared:

| Function | Part (ST) | Note |
|---|---|---|
| 3.3 V for the 4 MCUs | **L7983PU33R** (60 V, 300 mA, 1 MHz, 3 × 3 mm) | the L6983 (42 V abs. max) is not protected by a 26 V TVS (42.1 V clamp) |
| Current sense | 0.15 mΩ shunt (2 × 0.3 mΩ) **on the positive side** + TSC2012 (gain 100) | CUR output 15 mV/A (220 A full scale at 3.3 V); ground stays one node with two ESCs |
| VBAT sense | divider to each MCU ADC | low-voltage cut-off in AM32 |
| Reverse polarity | P-MOSFET on the VBAT pin of the link only (FC supply) | the power stage is **not** protected: keyed battery connector |
| Input protection | Transil + 35 V low-ESR bulk on the battery leads + ceramics at each half-bridge | bulk electrolytic supplied loose, soldered on the leads |
| Temperature | internal sensor of each MCU | AM32 temperature limit; no NTC, the MCUs are about 3 mm from the MOSFETs and read less than their temperature |

ESC link VBAT: only the ESC on link A powers the FC; on link B the VBAT pin is sense only (FC rule, two supplies never tied).

## 3. PCB

- **8 layers, 1.6 mm, 1 oz outside, 2 oz inside**, Tg 170, with the [common board rules](../../../00%20-%20Docs/04%20-%20System_Docs/ACwing_board_rules.md); 2 oz layers: gaps ≥ 0.20 mm, tracks ≥ 0.15 mm. Stack-up to be confirmed by PCBWay. No via in SMD pads.
- Motor pads on the front and rear edges (leads soldered before a second board is stacked), battery and capacitor on the right edge.
- Power loop (bulk cap → high side → low side) as short as possible per channel; MCUs and drivers in the centre band between the two MOSFET rows.

## 4. Thermal and mechanical

- Calculated loss of the board, 6S, 24 kHz, all four channels: 18 W at 23 A, 10 W at 17 A, 23 W at 25 A (129 °C: too hot without a heat sink). Mech B1 rev B, 4S: less than the 1.2 W in hover and 3.6 W at 80 % throttle calculated for the first drawing. In a hexa / octo stack, ≥ 8 mm between the two ESCs and the FC on top.
- Estimated mass about 25 g without leads, of which 17 g is the bare board (first drawing: 15–20 g in all).
- **Mech B1 (2026-12-24):** no copper, parts, pads or wires at u < −24.9, v −14 … +6 (Bluetooth antenna of the FC above); battery pads front right, capacitor pads right edge, motor pads near the corners; bottom parts ≤ 1.5 mm, top parts ≤ 3.5 mm.

## 5. Firmware of the FC, for every frame

- Motor-to-output map as a parameter: any motor on any of the 8 outputs. Octo flat: outputs of ESC A = motors 1, 2, 5, 6 round the ring; X8: ESC A = upper ring (design study, section 1).
- Mixer from a table (quad, hexa, Y6, octo flat, X8). Today: quad X only.
- Zero CUR A and CUR B before arming.

## 6. The board

| Top | Bottom |
|---|---|
| ![Top](ACwing_ESC4in1_A_top.png) | ![Bottom](ACwing_ESC4in1_A_bottom.png) |

| File | Content |
|---|---|
| `ACwing_ESC4in1_A_schematic.pdf`, `ESC_4in1_KiCadProj/` | schematic, KiCad 10 project and its generator |
| `ACwing_ESC4in1_A_production/` | Gerber, BoM (38 lines), centroid files, assembly drawing for PCBWay |
| `ACwing_ESC4in1_A_audit.txt` | board rules measured on the Gerbers: no finding |
| `ACwing_ESC4in1_A.step`, `ACwing_ESC4in1_A_mech_outline.dxf` | for the mechanics |

- 221 parts, 60 on the top, 161 on the bottom. ERC and DRC clean; every track at 45°; 1079 vias, none in a pad or below the artwork.
- Motor pads 4.4 × 2.1 mm (they were deeper on the first drawing). The order of the phases on the pads is A, B, C as printed on the bottom.
- Heights: link connector 2.95 mm, Transil 2.5 mm, MOSFETs 1.0 mm on the top; ceramic capacitors 1.5 mm at most on the bottom.
- Programming pads on the bottom: DIO and CLK for each motor, 3V3 and GND.

## 7. Open points

1. Lands of the PowerFLAT 5 × 6 and of the VFQFPN40 against the ST drawings; order codes of the capacitors; stock (STL270N6LF7: 16 weeks, use STL160N6LF7 for prototypes, about 20 A instead of 23 A in the model).
2. PCBWay: quotation and stack-up for 8 layers, 1.6 mm, 2 oz inside.
3. STM32G071 with suffix 6 is rated for 85 °C. Suffix 3 (125 °C) is needed to use the board up to 115 °C; stock is a problem. A distributor also lists the STDRIVE102H for 85 °C ambient: check the junction limit in the ST data sheet before using 115 °C.
4. AM32: own target (dead time about 0.31 µs, 15 mV/A) and bootloader; flashing through the FC passthrough.
5. FC firmware: reduce the thrust linearly from 95 to 110 °C, before the limit of AM32 cuts it in one step.
6. Tests on the first board: spikes at 6S, start and full throttle step at 2S (the driver needs about 5.8 V), temperature.
7. The FC is supplied from link A only: with two ESCs a cut cable on link A stops the FC.
