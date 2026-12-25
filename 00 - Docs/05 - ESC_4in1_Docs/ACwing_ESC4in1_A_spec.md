# ACwing ESC 4-in-1 rev A – Specification (draft 5, 2026-12-24)

Status: **draft for approval**. New board. Brushless 4-in-1 ESC for 2S–6S; one board for quad, two boards (ESC link A + B) for hexa / octo.

## 1. Requirements

| Item | Value |
|---|---|
| Battery | 2S–6S (7.4–25.2 V), design limit 30 V continuous |
| Current | **25 A continuous per motor** with airflow, **45 A for 10 s** (owner, 2026-12-24; it was 35 A continuous) |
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
| Gate driver | STDRIVE101 (VFQFPN24 4 × 4, 5.5–75 V, 600 mA) | internal regulator + bootstrap for gate supply, no extra rail |
| Power stage | 6 × ST N-MOSFET **60 V**, ≤ 3 mΩ, PowerFLAT 5 × 6 | 60 V instead of the common 40 V for margin against 6S regen spikes |
| BEMF / phase sense | resistor dividers to MCU comparator/ADC | AM32 standard sensing |

Shared:

| Function | Part (ST) | Note |
|---|---|---|
| 3.3 V for the 4 MCUs | **L7987L / L7987 buck** (61 V) set to 3.3 V, to be confirmed | the L6983 (42 V abs. max) is not protected by a 26 V TVS (42.1 V clamp) |
| Current sense | 0.25 mΩ shunt (or 2 × 0.5 mΩ) + TSC2011 / TSC213-class ST amplifier | CUR output ≈ 20 mV/A (≈ 165 A full scale at 3.3 V) |
| VBAT sense | divider to each MCU ADC | low-voltage cut-off in AM32 |
| Input protection | Transil + 35 V low-ESR bulk on the battery leads + ceramics at each half-bridge | bulk electrolytic supplied loose, soldered on the leads |
| Temperature | MCU internal sensor + NTC near the hottest MOSFETs | AM32 temperature limit |

ESC link VBAT: only the ESC on link A powers the FC; on link B the VBAT pin is sense only (FC rule, two supplies never tied).

## 3. PCB

- 4 layers, **2 oz outer / 2 oz inner, 1.6 mm** (open point: cost vs 1 oz + current bars).
- 2 oz copper is outside the PCBWay 4/4 mil standard class: rules become ≥ 0.15 mm track and gap (PCBWay 2 oz class), no via in SMD pads, same-net gap rule kept (≥ 0.15 mm here).
- Battery and motor pads on the edges; power loop (bulk cap → high side → low side → shunt) as short as possible per channel; MCU and driver area on the opposite side of the power loop.

## 4. Thermal and mechanical

- Estimated loss per board: 0.2 W in hover and 3.6 W (1.4 mΩ) to 5.0 W (3 mΩ) at 8.5 A per motor (Mech B1 rev B, 3.5" propellers, full throttle; recalculated 2026-12-25). At 25 A on all four channels: about 15 W with 1.4 mΩ MOSFETs, about 26 W with 3 mΩ. That is not possible in the closed stack of Mech B1. In a hexa / octo stack, ≥ 8 mm between the two ESCs and the FC on top.
- Estimated mass 15–20 g without leads.
- **Mech B1 (2026-12-24):** no copper, parts, pads or wires at u < −24.9, v −14 … +6 (Bluetooth antenna of the FC above); battery pads front right, capacitor pads right edge, motor pads near the corners; bottom parts ≤ 1.5 mm, top parts ≤ 3.5 mm.

## 5. Open points

1. Exact ST MOSFET (60 V, ≤ 3 mΩ, 5 × 6) and stock.
2. 2 oz all layers vs 1 oz + soldered bars (cost and PCBWay class).
3. STM32G071 vs STSPIN32G4 (G431 + gate driver in one 9 × 9 QFN: 4 chips instead of 8); depends on AM32 support for that part.
4. AM32 target definition (pins, dead time, sensing dividers) and bootloader; flashing through the FC passthrough.
5. CUR scale agreed with the FC ADC (two ESCs read separately by the FC, no averaging). 4 × 45 A = 180 A is above the 165 A full scale: use about 16 mV/A (206 A).
6. 2S operation: STDRIVE101 needs ≥ 5.5 V and its gate supply follows VBAT, so the MOSFETs must be fully on at VGS ≈ 5 V.
7. ~~Current class~~: closed, 25 A continuous and 45 A for 10 s. It covers 2 kg per motor with a 12" propeller: about 23 A on 4S, 16 A on 6S at full throttle [calculated from T-Motor tables: 1.6 kg at 16.8 A, 14.8 V]. At 25 A on all four channels the loss is about 15 W with 1.4 mΩ MOSFETs. **2 oz copper may no longer be needed:** decide together with point 2.
8. MOSFETs of about 1.2–1.4 mΩ instead of ≤ 3 mΩ; 1.0 mm board (about −3 g) instead of 1.6 mm.
9. Zero the current sensor when disarmed: 100 µV of offset on 0.25 mΩ is 0.4 A.
