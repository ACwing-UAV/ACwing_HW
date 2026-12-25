# ACwing ESC 4-in-1 rev A – Specification (draft 6, 2026-12-25)

Status: **draft for approval**. New board. Brushless 4-in-1 ESC for 2S–6S; one board for quad, two identical boards (ESC link A + B) for hexa / octo, **flat or coaxial alike** (owner, 2026-12-25). Reasons and figures: [design study](ACwing_ESC4in1_A_design_study.md).

## 1. Requirements

| Item | Value |
|---|---|
| Platform | **no platform constraint**: quad, hexa and octo, flat or coaxial, with the same board and the same stack. One board type, no A / B variant, no jumper; the frame is chosen in the FC firmware |
| Battery | 2S–6S (7.4–25.2 V), design limit 30 V continuous |
| Current | **25 A continuous per motor** with airflow, **45 A for 10 s** (owner, 2026-12-24; it was 35 A continuous). Calculated at 6S: reached with 40 V MOSFETs, only 18–20 A with 60 V parts (design study, section 2) |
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
| Gate driver | STDRIVE101 (VFQFPN24 4 × 4, 5.5–75 V, 600 mA) | internal regulator + bootstrap; P-MOSFET by-pass of the regulator below about 12 V for 2S |
| Power stage | 6 × ST N-MOSFET, logic level, PowerFLAT 5 × 6: **STL160N6LF7 (60 V)** first, one footprint also for STL320N4LF8 (40 V) | proposal: 60 V for margin against 6S spikes; 40 V halves the loss, after measuring them |
| BEMF / phase sense | resistor dividers to MCU comparator/ADC | AM32 standard sensing |

Shared:

| Function | Part (ST) | Note |
|---|---|---|
| 3.3 V for the 4 MCUs | **L7987L / L7987 buck** (61 V) set to 3.3 V, to be confirmed | the L6983 (42 V abs. max) is not protected by a 26 V TVS (42.1 V clamp) |
| Current sense | 0.15 mΩ shunt (2 × 0.3 mΩ) **on the positive side** + TSC2012 (gain 100) | CUR output 15 mV/A (220 A full scale at 3.3 V); ground stays one node with two ESCs |
| VBAT sense | divider to each MCU ADC | low-voltage cut-off in AM32 |
| Reverse polarity | P-MOSFET on the VBAT pin of the link only (FC supply) | the power stage is **not** protected: keyed battery connector |
| Input protection | Transil + 35 V low-ESR bulk on the battery leads + ceramics at each half-bridge | bulk electrolytic supplied loose, soldered on the leads |
| Temperature | MCU internal sensor + NTC near the hottest MOSFETs | AM32 temperature limit |

ESC link VBAT: only the ESC on link A powers the FC; on link B the VBAT pin is sense only (FC rule, two supplies never tied).

## 3. PCB

- Proposal: **6 layers, 1 oz**, PCBWay standard class with the [common board rules](../04%20-%20System_Docs/ACwing_board_rules.md). Alternative: 4 layers, 2 oz (≥ 0.15 mm track and gap). No via in SMD pads in both cases.
- Motor pads on the front and rear edges (leads soldered before a second board is stacked), battery and capacitor on the right edge.
- Power loop (bulk cap → high side → low side) as short as possible per channel; MCUs and drivers in the centre band between the two MOSFET rows.

## 4. Thermal and mechanical

- Estimated loss per board: Mech B1 rev B, 4S, STL160N6LF7: about 1 W in hover, 2.6 W at 80 %, 3.4 W at 90 % throttle. At 25 A on all four channels, 6S, 48 kHz: 26 W with 60 V parts, 14 W with 40 V parts (the 15 W of draft 5 had almost no switching loss). Not possible in the closed stack of Mech B1. In a hexa / octo stack, ≥ 8 mm between the two ESCs and the FC on top.
- Estimated mass 15–20 g without leads.
- **Mech B1 (2026-12-24):** no copper, parts, pads or wires at u < −24.9, v −14 … +6 (Bluetooth antenna of the FC above); battery pads front right, capacitor pads right edge, motor pads near the corners; bottom parts ≤ 1.5 mm, top parts ≤ 3.5 mm.

## 5. Firmware of the FC, for every frame

- Motor-to-output map as a parameter: any motor on any of the 8 outputs. Octo flat: outputs of ESC A = motors 1, 2, 5, 6 round the ring; X8: ESC A = upper ring (design study, section 1).
- Mixer from a table (quad, hexa, Y6, octo flat, X8). Today: quad X only.
- Zero CUR A and CUR B before arming.

## 6. Open points

1. **MOSFET voltage** (owner): 60 V first with a footprint for both, or 40 V at once.
2. Stock and package drawings of STL160N6LF7 and STL320N4LF8.
3. 6 layers 1 oz or 4 layers 2 oz: PCBWay quotations.
4. AM32 target definition (pins, dead time, sensing dividers) and bootloader; flashing through the FC passthrough.
5. 2S: by-pass of the gate regulator, lock-out at 5.5 V; simulate and test at the lowest battery voltage.
6. 3.3 V converter: L7987 is large for about 60 mA; look for a smaller ST part that stands 42 V.
7. The FC is supplied from link A only: with two ESCs a cut cable on link A stops the FC.

Closed: current class (25 A continuous, 45 A for 10 s). Proposed by the study, to be confirmed with the schematic: STM32G071 + STDRIVE101 instead of STSPIN32G4 (area, AM32 support); CUR scale 15 mV/A, zeroed when disarmed.
