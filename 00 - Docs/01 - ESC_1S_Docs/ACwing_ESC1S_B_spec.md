# ACwing ESC 1S (lite) – Specification for the next revision (draft 1, 2026-12-22)

Status: **draft for approval**. Replaces ESC 1S rev A (40 × 40, 20 × 20 holes), which will not be built. It will be released as the new rev A together with the new FC.

## 1. Requirements

| Item | Value |
|---|---|
| Battery | 1S LiPo / LiHV (3.2–4.35 V) |
| Motors | 4 × brushed coreless (8520 class), ≤ 3 A continuous each |
| Outline | **55 × 55 mm, M3 holes on 45 × 45 mm**, stacks under the FC (same screws) |
| Interface to FC | JST-SH 8 p, standard 4-in-1 pinout: VBAT, GND, CUR, TLM (NC), M1–M4 |
| Motor control | no MCU: FC PWM drives the low-side MOSFET gates (ArduPilot brushed output) |
| Components | all active silicon ST; single-side assembly |

## 2. Circuit (changes from rev A)

| Function | Rev A | Next revision |
|---|---|---|
| Motor switches | AON7524 (AOS) | ST N-MOSFET 30 V logic-level, PowerFLAT 3.3 × 3.3 (part TBD) |
| Flyback diodes | SS34F fitted | **STPS3L45AF** (ST) |
| Gate resistors / pull-downs | 22 Ω / 100 kΩ | kept |
| Current sense | 2 mΩ + TSC213 | kept (ST) |
| Charger | STC4054GR from USB-C | kept (ST) |
| Reverse polarity | none | **ST P-MOSFET** in the battery path |
| Battery connector | JST-PH pigtail | **BT2.0 or XT30** (high current) |
| Small-signal diode | RB521S30 | ST Schottky (BAT30 class) |
| Bulk | 470 µF polymer (out of stock) | in-stock 470 µF / ≥ 6.3 V polymer 7343 |
| Assembly | both sides | **top side only** |

The FC buck chain runs from 1S (L6983 in dropout + STBB1 buck-boost); the FC stays up down to ~3.2 V, so the low-voltage warning / cut-off in ArduPilot must be set above that.

## 3. PCB

2 layers would suffice electrically; 4 layers 1.0 mm kept for a solid GND under the motor loops and the same PCBWay order class as the FC. Rules: PCBWay standard (0.11 mm / 0.105 mm, same-net ≥ 0.106 mm, no via in SMD pads).

## 4. Impact

- Board area grows from 16 to 30 cm² (~+2 g bare at 1.0 mm). Together with the 55 × 55 FC the 1S mini airframe (**Mech A1**) must be redesigned for the 45 × 45 mount; the thrust-to-weight check must be redone.

## 5. Open points

1. ST MOSFET part numbers (N 30 V logic-level, P for reverse polarity) and stock.
2. BT2.0 vs XT30 (frame and battery choice).
3. Mech A1 update and new T/W budget.
