# ACwing ESC 4-in-1 rev A – Specification (draft 7, 2026-12-26)

Status: **schematic and board drawn, checked by rules, not ordered, nothing measured**. Brushless 4-in-1 ESC for 2S–6S; one board for quad, two identical boards (ESC link A + B) for hexa / octo, **flat or coaxial alike** (owner, 2026-12-25). Reasons and figures: [design study](ACwing_ESC4in1_A_design_study.md).

## 1. Requirements

| Item | Value |
|---|---|
| Platform | **no platform constraint**: quad, hexa and octo, flat or coaxial, with the same board and the same stack. One board type, no A / B variant, no jumper; the frame is chosen in the FC firmware |
| Battery | 2S–6S (7.4–25.2 V), design limit 30 V continuous |
| Current | **25 A continuous per motor** with airflow, **45 A for 10 s** (owner, 2026-12-24; it was 35 A continuous). **Not reached without a heat sink**: board as drawn 12–14 A continuous in propeller wash, 8–10 A in a closed stack (85 °C parts); a redesign can reach about 22 A and 15 A (design study, section 9) |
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
| Gate driver | STDRIVE101 (VFQFPN24 4 × 4, 5.5–75 V, 600 mA) | internal regulator + bootstrap; common by-pass of the regulators below about 11 V for 2S; trip at 0.6 V across a MOSFET |
| Power stage | 6 × ST N-MOSFET, logic level, PowerFLAT 5 × 6: **STL160N6LF7 (60 V)** (owner, 2026-12-25) | the land also takes the STL320N4LF8 (40 V), only after measuring the spikes; gate resistors 10 Ω, snubber 2.2 Ω + 1 nF per phase |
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

- **6 layers, 1 oz, 1.0 mm**, PCBWay standard class with the [common board rules](../04%20-%20System_Docs/ACwing_board_rules.md). Option: In2 and In3 with 2 oz. No via in SMD pads.
- Motor pads on the front and rear edges (leads soldered before a second board is stacked), battery and capacitor on the right edge.
- Power loop (bulk cap → high side → low side) as short as possible per channel; MCUs and drivers in the centre band between the two MOSFET rows.

## 4. Thermal and mechanical

- Calculated loss per board: Mech B1 rev B, 4S: about 1.2 W in hover, 3.6 W at 80 %, 5.0 W at 90 % throttle (1.5 / 4.7 / 6.5 W with the dead time of a stock AM32 target). At 25 A on all four channels, 6S, 48 kHz: 41 W, not possible without a heat sink. In a hexa / octo stack, ≥ 8 mm between the two ESCs and the FC on top.
- Estimated mass 15–20 g without leads.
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
| `ACwing_ESC4in1_A_schematic.pdf`, `07 - ESC_4in1_KiCadProj/` | schematic, KiCad 10 project and its generator |
| `ACwing_ESC4in1_A_production/` | Gerber, BoM (37 lines), centroid files, assembly drawing for PCBWay |
| `ACwing_ESC4in1_A_audit.txt` | board rules measured on the Gerbers: no finding |
| `ACwing_ESC4in1_A.step`, `ACwing_ESC4in1_A_mech_outline.dxf` | for the mechanics |

- 245 parts, 52 on the top, 193 on the bottom. ERC and DRC clean; every track at 45°; 1097 vias, none in a pad or below the artwork.
- Heights: link connector 2.95 mm, Transil 2.5 mm, MOSFETs 1.0 mm on the top; ceramic capacitors 1.5 mm at most on the bottom.
- Programming pads on the bottom: DIO and CLK for each motor, 3V3 and GND.

## 7. Open points

1. Land of the PowerFLAT 5 × 6 against the ST drawings; stock of the parts.
2. PCBWay: stack-up, 1 oz or 2 oz for In2 and In3.
3. Heat sink or lower continuous rating (owner): 25 A continuous is not reached with bare air.
4. AM32: own target (dead time, 15 mV/A) and bootloader; flashing through the FC passthrough.
5. Tests on the first board: spikes at 6S, 2S at the lowest voltage, temperature.
6. The FC is supplied from link A only: with two ESCs a cut cable on link A stops the FC.
