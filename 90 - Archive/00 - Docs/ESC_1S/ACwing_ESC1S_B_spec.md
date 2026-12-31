# ACwing ESC 1S (lite) – Specification for the next revision (draft 2, 2026-12-23)

Status: **CANCELLED 2026-12-23** – brushed motors and 1S are out of scope. Kept for reference only. Previously: Replaces ESC 1S rev A (40 × 40, 20 × 20 holes), which will not be built. It will be released as the new rev A together with the new FC.

## 1. Requirements

| Item | Value |
|---|---|
| Battery | 1S LiPo, reference pack 3.7 V 400 mAh (752035 / 802035 class, Hubsan X4 H107 type); 3.0–4.2 V |
| Battery current | ≈ 4 A hover, ≈ 8 A peak (rev A motor figures) + ≈ 1.1 A for the FC at 3.2 V |
| Motors | 4 × brushed coreless (8520 class), ≤ 3 A continuous each; motor stages sized for 1020 / 8523 class as well (≥ 5 A stall) |
| Outline | **55 × 55 mm, M3 holes on 45 × 45 mm**, stacks under the FC (same screws) |
| Interface to FC | JST-SH 8 p, rev A pin order: 1 GND, 2 VBAT, 3 CUR, 4 TLM (NC), 5–8 M1–M4 |
| Motor control | no MCU: FC PWM drives the low-side MOSFET gates (ArduPilot brushed output) |
| Components | all active silicon ST; single-side assembly |

## 2. Circuit (changes from rev A)

| Function | Rev A | Next revision |
|---|---|---|
| Motor switches | AON7524 (AOS) | ST N-MOSFET 30 V logic-level, PowerFLAT 3.3 × 3.3 (part TBD) |
| Flyback diodes | SS34F fitted | **STPS3L45AF** (ST) |
| Gate resistors / pull-downs | 22 Ω / 100 kΩ | kept |
| Current sense | 2 mΩ + TSC213 | kept (ST) |
| Charger | STC4054GR from USB-C, 455 mA | kept (ST), program resistor raised for ≤ 400 mA (1C of the 400 mAh pack) |
| FC supply | link pin 2 only | link pin 2 only (owner decision; FC current kept ≤ 0.85 A) |
| Reverse polarity | none | **ST P-MOSFET** in the battery path |
| Battery connector | JST-PH pigtail | **BT2.0 pigtail** on solder pads (9 A continuous, 15 A burst). The stock plug of the 400 mAh packs varies by seller (XH2.54, Molex 51005, PH2.0) and is undersized (Molex 51005: 2 A per contact): re-terminate the pack. Packs are swapped in the field and charged on the external charger: **adapter cable BT2.0 (battery side) → original plug (charger side)**, one per charger port, made with the plugs cut from the packs. **Polarity is not standardised: check with a meter** |
| Small-signal diode | RB521S30 | ST Schottky (BAT30 class) |
| Bulk | 470 µF polymer (out of stock) | in-stock 470 µF / ≥ 6.3 V polymer 7343 |
| Assembly | both sides | **top side only** |

The FC buck chain runs from 1S (LTC3115-1 buck-boost, 2.7 V minimum input); set the low-voltage cut-off at 3.3 V under load.

## 3. PCB

2 layers would suffice electrically; 4 layers 1.0 mm kept for a solid GND under the motor loops and the same PCBWay order class as the FC. Rules: PCBWay standard (0.11 mm / 0.105 mm, same-net ≥ 0.106 mm, no via in SMD pads).

## 4. Impact

- Board area grows from 16 to 30 cm² (~+2 g bare at 1.0 mm). Together with the 55 × 55 FC the 1S mini airframe (**Mech A1**) must be redesigned for the 45 × 45 mount; the thrust-to-weight check must be redone.

## 5. Open points

1. ST MOSFET part numbers (N 30 V logic-level, P for reverse polarity) and stock.
2. BT2.0 pigtail exit and strain relief on the new frame.
3. Mech A1 update and new T/W budget: larger propellers (65–75 mm) on the 8520 first, then 8523 / 1020.
