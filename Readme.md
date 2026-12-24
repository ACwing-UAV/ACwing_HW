<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ACwing-UAV/ACwing/main/brand/ACwing_logo_white.png">
    <img alt="ACwing" src="https://raw.githubusercontent.com/ACwing-UAV/ACwing/main/brand/ACwing_logo_black.png" width="260">
  </picture>
</p>

<h1 align="center">ACwing – open drone flight hardware</h1>

<p align="center">
  STM32WB55 flight controller, 1S power board, GNSS and optical-flow expansions<br>
  KiCad 10 · JLCPCB-ready · by Andrea Cirillo
</p>

---

ACwing is a modular set of PCBs for small multirotors. This repository is the hardware part of the
[ACwing-UAV](https://github.com/ACwing-UAV) project: the firmware is in [ACwing_FW](https://github.com/ACwing-UAV/ACwing_FW),
the mechanics in [ACwing_Mechs](https://github.com/ACwing-UAV/ACwing_Mechs), and the
[ACwing](https://github.com/ACwing-UAV/ACwing) system repository pins the versions that belong together.

The core is a **universal flight controller** that talks to its
power stage through the common **4-in-1 ESC connector** (JST SH 8-pin): on the 1S indoor mini drone it sits on the
ACwing 1S power board; on a larger 3S–6S brushless drone the same FC runs with one or two commercial 20 × 20 4-in-1
ESCs. Two optional expansion boards plug into the FC's **Qwiic** (I2C) ports: a **GNSS + compass** board for outdoor
flight and an **optical-flow + ToF** board for indoor position and height hold.

<p align="center">
  <img src="00%20-%20Docs/00%20-%20FC_Docs/ACwing_FC_A_pcb.png" alt="ACwing FC rev A, top and bottom" width="820">
</p>

## Boards

| Board | Rev | Size | Layers | What it does | Docs | KiCad |
|---|---|---|---|---|---|---|
| **ACwing FC** | A | 40 × 40 mm, 20 × 20 holes (grommets) | 4, 1.0 mm | flight controller, 1S–6S input, up to 8 motors, BLE | [FC docs](00%20-%20Docs/00%20-%20FC_Docs/) | [project](01%20-%20FC_KiCadProj/) |
| **ACwing ESC 1S** | A | 40 × 40 mm, 20 × 20 holes | 4, 1.0 mm | 1S power board: 4 brushed motor stages, current sensor, USB-C charger | [ESC docs](00%20-%20Docs/01%20-%20ESC_1S_Docs/) | [project](02%20-%20ESC_1S_KiCadProj/) |
| **ACwing GPS** | B | 40 × 40 mm, 20 × 20 holes | 2, 1.0 mm | GNSS (ST Teseo-LIV4F + Taoglas 18 mm active patch on U.FL) + compass, stacked above the FC (rev A: u-blox SAM-M10Q, 30 × 30 mm) | [GPS docs](00%20-%20Docs/02%20-%20GPS_Docs/) | [project](03%20-%20GPS_KiCadProj/) |
| **ACwing GPS** | **C** (for Mech B1, not built) | 55 × 55 mm, 45 × 45 holes | 2, 1.0 mm | GNSS (ST Teseo-LIV3FL, soldered passive patch 25 × 25 mm, LNA + SAW) + compass, two Qwiic connectors | [GPS rev C spec](00%20-%20Docs/02%20-%20GPS_Docs/ACwing_GPS_C_spec.md) |
| **ACwing Flow** | A | 21 × 25 mm, 2 × M2 | 2, 1.0 mm | optical flow (PMW3901) + ToF height (VL53L1X), under the frame | [Flow docs](00%20-%20Docs/03%20-%20FLOW_Docs/) | [project](04%20-%20FLOW_KiCadProj/) |

No PCB has been produced yet. The revision letter moves on with the first change made after a board has been built
and tested; the one exception is the GPS **rev B**, a new design with a different GNSS module (ST Teseo instead of
u-blox), kept beside rev A.

Every board folder in `00 - Docs` holds the schematic PDF, the BoM with costing, the JLCPCB BoM and pick-and-place
files, the Gerber zip, the DRC report, the STEP model and board views.

## System

```
              ┌─────────────────────────┐   Qwiic (J3)   ┌──────────────────┐
              │      ACwing FC rev A    │───────────────▶│  ACwing GPS rev B │  optional, outdoor
  USB-C ─────▶│ STM32WB55 · IMU · baro  │                └──────────────────┘
  ELRS RX ───▶│ compass · 16 MB flash   │   Qwiic (J4)   ┌──────────────────┐
              │ BLE · 4 × RGB LED       │───────────────▶│ ACwing Flow rev A │  indoor
              └───────┬─────────┬───────┘                └──────────────────┘
          ESC link A  │         │  ESC link B (motors 5–8)
         (JST SH 8)   ▼         ▼
   ┌──────────────────────┐   ┌──────────────────────────┐
   │ ACwing ESC 1S rev A  │ or│ commercial 4-in-1 ESC(s) │
   │ 1S, brushed, charger │   │ 2S–6S, brushless         │
   └──────────────────────┘   └──────────────────────────┘
```

**Stack (1S mini drone, Mech A1):** ESC 1S hard-mounted on the frame bosses → 5 mm → FC on M2 damping grommets →
6 mm → GPS board (optional). The flow board is mounted under the battery tray, sensor side down.

<p align="center">
  <img src="00%20-%20Docs/04%20-%20System_Docs/ACwing_stack_3D.png" alt="ACwing stack: ESC 1S, FC and GPS" width="640">
</p>

The interactive stack check (every part as a prism, every connector with a mated-plug envelope; 0 clashes) is in
[`04 - System_Docs/ACwing_stack_check.html`](00%20-%20Docs/04%20-%20System_Docs/) – download the folder and open the
page locally.

## Key features

**ACwing FC rev A**
- MCU **STM32WB55CGU6** (Cortex-M4 + M0+ radio core), BLE 5 with chip antenna and ST MLPF-WB55 front end.
- Sensors: **LSM6DSV16X** IMU, **LPS22HH** barometer, **IIS2MDC** compass; **W25Q128JV** 16 MB log flash.
- Input **1S–6S** (LM5166 buck, 3–65 V; 100 % duty cycle pass-through on 1S), 4.1 V system rail, 3.1 V and 3.31 V LDOs.
- **Two ESC links** (JST SH 8-pin, standard 4-in-1 pinout), symmetric: 8 motor outputs (TIM2 / TIM1 / TIM16), current
  sense from both ESCs averaged on one ADC pin (PA4), serial telemetry from each ESC (PB0 / PB2). VBAT only from ESC A:
  the FC is supplied only through ESC link A (no battery pads), and two ESC supplies are never tied together.
- Two Qwiic ports, ELRS / CRSF UART port, USB-C (data, DFU, bench supply), 4 × addressable RGB LEDs (XL-2020, level-shifted data), SWD pogo grid.

**ACwing ESC 1S rev A**
- 4 brushed motor stages (AON7524 N-MOSFETs) for coreless 8520 motors, 470 µF bulk capacitor.
- 2 mΩ shunt + TSC213 current sense (0.1 V/A) on the ESC link.
- USB-C 1S charger (STC4054, 455 mA) with a charge switch that keeps FC and motors off while charging.
- Battery solder pads for a JST PH 2.0 pigtail.

**ACwing GPS rev B** – ST **Teseo-LIV4F** (L1/L5, LNA + SAW inside; the Teseo-LIV3FL fits the same footprint) with a
ready-to-use active 18 mm patch module (Taoglas AGGBP.SLS.18A, LNA + SAW, U.FL) on a 40 × 40 mm board, **IIS2MDC** compass at the front edge; Qwiic on the top side
(I2C 0x3A, NMEA), PPS LED. Rev A (u-blox **SAM-M10Q**, 30 × 30 mm) stays in the repository.

**ACwing Flow rev A** – PixArt **PMW3901MB** flow sensor behind an **STM32C011** I2C bridge, ST **VL53L1X** ToF;
Qwiic in / out; all parts on the sensor side.

## Repository structure

```
00 - Docs/
├── 00 - FC_Docs/         FC rev A: README, pin map, schematic, BoM, JLC files, Gerber, STEP, views
├── 01 - ESC_1S_Docs/     ESC 1S rev A: same set
├── 02 - GPS_Docs/        GPS rev B (and rev A): same set
├── 03 - FLOW_Docs/       Flow rev A: same set + mechanical DXF
└── 04 - System_Docs/     mechanical handoff, preliminary-draft frame answer and reply, stack check (3D page and render)
01 - FC_KiCadProj/        KiCad project, library, 3D models, generator scripts
02 - ESC_1S_KiCadProj/
03 - GPS_KiCadProj/
04 - FLOW_KiCadProj/
05 - FC_B_KiCadProj/      new flight controller (STM32H743 + STM32WB5MMG), 55 x 55 mm
06 - GPS_C_KiCadProj/     GPS rev C, 55 x 55 mm
```

Logos, silkscreen logo footprints and the brand and silkscreen tools are in
[`brand/`](https://github.com/ACwing-UAV/ACwing/tree/main/brand) of the ACwing system repository; each board keeps
a copy of the logo footprints it uses in its own project library.

## Ordering (JLCPCB)

For each board, from its docs folder:
1. Upload `<board>_gerber.zip` (1.0 mm FR-4; 4 layers for FC and ESC, 2 layers for GPS and Flow). All boards
   (FC, ESC 1S, GPS rev B, Flow): **blue** solder mask, white legend, HASL (the colour set in their stack-up).
   All four pass the PCBWay 4/4 mil class (DRC clean at 0.11 mm clearance / 0.105 mm track, 0.2 mm minimum hole) and
   JLCPCB's standard rules. The FC antenna line is 0.30 mm, a 50 Ω compromise for both fabs' 1.0 mm 4-layer stack-ups
   (JLC ≈ 54 Ω, PCBWay 1 oz / 1 oz ≈ 46–49 Ω).
2. Enable assembly and upload `<board>_BoM_JLCPCB.xlsx` and `<board>_CPL.xlsx`. Every BoM line carries its LCSC part
   number; the CPL already includes the rotation corrections. Check the pin-1 marks in the JLC preview as listed in the
   board README ("To check before ordering").

Indicative component cost per board (10 / 100 boards, components only): FC 29.4 / 24.6 USD, ESC 1S 6.4 / 5.1 USD,
GPS rev B about 35.5 / 26.9 USD with the antenna module (rev A 27.6 / 23.4), Flow 11.1 / 9.4 USD. Check LCSC stock before ordering.

FC and ESC 1S have parts on both sides: at JLCPCB they need **Standard PCBA** (double-sided placement), which takes
boards from 70 × 70 mm, so order the 40 × 40 mm boards as a panel. Sourcing notes from the stock check of 2026-12-18
(indicative, confirm in the JLC BOM tool):
- **STM32WB55CGU6** (FC U2): out of stock at LCSC, in stock at DigiKey: consign it or use JLC Global Sourcing.
- **KEMET T520D477M006ATE015** (ESC C1): out of stock at LCSC: pick an in-stock 470 µF / ≥ 6.3 V polymer in 7343.
- Low stock at JLC / LCSC: IIS2MDC, LPS22HH (FC), TSC213 (ESC): enough for 5–10 boards, order early.
- Not confirmed: the Johanson 2450AT18A0100001E antenna (the older 2450AT18A100E is in stock), the NDK 32 MHz crystal
  C843260 (NX2016SA 32 MHz alternatives in stock), LD39130SPUR.

## Status

**Update 2026-12-21 / 22 (still rev A / GPS rev B, PRs #26–#30):** all four boards checked for PCBWay's standard
class: different-net clearance ≥ 0.11 mm (FC rules 0.11 / 0.105 mm, FC antenna line 0.30 mm as a 50 Ω compromise for
JLC and PCBWay stack-ups), **every non-touching copper pair ≥ 0.106 mm including same-net** (FC: vias moved, short VDD
bridges at U3), **no via in an SMD pad** on any board (exposed-pad thermal vias of FC U2 / U12 and of the Flow STM32C011 excepted),
Flow Qwiic pin names 0.8 mm and blue mask, IPC-D-356 netlist in the FC Gerber zip. DRC all severities 0 on every
board; renders, STEP models and the stack views regenerated on 2026-12-22.

**Update 2026-12-17 / 18 (still rev A, PR #22):** FC and ESC 1S connector pin names 0.8 mm high (JLCPCB legend
minimum), **blue solder mask**; FC ESC links made **symmetric** (ESC B CUR → R50 onto the ESC A current node, averaged
on PA4; ESC B serial telemetry → R51 → PB2, the last free MCU pin); FC J6 / J5 labels fixed against the schematic, ELRS
label turned to read like ESC A / B; board views re-rendered in the stack-up colours. DRC all severities 0 on both
boards. GPS rev B (Teseo-LIV4F + Taoglas patch) merged with PR #21; on 2026-12-18 it got the same Qwiic pin names
and blue mask, and the stack render now shows ESC 1S A + FC A + GPS B.

**Update 2026-11-08 (still rev A):** **all tracks on all four boards at 0 / 45 / 90°** (house routing rule; tool in
[`tools/route45`](tools/route45/)); FC battery pads J7 / J8 removed (the FC is supplied through ESC link A J2 pin 2 only);
ESC 1S J1 moved 0.77 mm to the front edge, the same edge distance as FC J2. See the
[mechanical handoff](00%20-%20Docs/04%20-%20System_Docs/ACwing_mechanical_handoff.md) §0.20. ESC 1S battery pads side by side across the rear-left corner. All
boards checked and saved with KiCad 10.0.6, all outputs, renders and the stack check page regenerated.

**Update 2026-11-07 evening (still rev A):** all boards **1.0 mm** again (JLC04101H-7628 on the 4-layer boards); FC ESC A
moved to the front-left, right above ESC 1S J1 (straight cable), ESC B to the old ESC A place; FC RGB LEDs at the corner tips
(same arrangement front and rear), battery pads and BLE antenna lower on the left edge, magnetometer and barometer right of
the MCU; ESC 1S charge port moved under the FC USB-C at the rear-right chamfer. See the [mechanical handoff](00%20-%20Docs/04%20-%20System_Docs/ACwing_mechanical_handoff.md) §0.19.

**Update 2026-11-07 (still rev A, superseded):** all boards **1.6 mm** thick (JLC04161H-7628 on the 4-layer boards, 1.51 mm core
on the 2-layer boards), KiCad 10 project files, outputs regenerated with KiCad 10; stack +1.8 mm, boards +4.2 g
(indoor set) / +5.2 g with the GPS. See the [mechanical handoff](00%20-%20Docs/04%20-%20System_Docs/ACwing_mechanical_handoff.md) §0.15.

**Update 2026-11-03 (still rev A):** plated M2 mounting holes with a GND copper ring on the ESC 1S, GPS and Flow
boards (as the FC); Flow SWD test pads moved to the back side (top edge, short SWD lines) and re-routed; silkscreen as edited by A. Cirillo.

**Update 2026-11-06 (still rev A):** ESC 1S link connector J1 moved to the front edge, under FC J2 (short ESC cable);
stack check of all inter-board cables in the [mechanical handoff](00%20-%20Docs/04%20-%20System_Docs/ACwing_mechanical_handoff.md) §0.14; new realistic renders of every board and of the stack.

**Layout and routing update 2026-11-02 (still rev A):** both FC ESC links on the front edge (ESC A next to ESC B,
ELRS moved to the rear edge); Qwiic IN / OUT on one edge on every board (GPS right edge, Flow top edge); no via in any
SMD pad (exposed thermal pads excepted); fine-pitch pads resized so every pad gap is ≥ 0.19 mm (JLCPCB mask dam),
board mask expansion 0.05 mm / minimum web 0.09 mm; CSP / BGA pads 0.25 mm; FC test pads TP1–TP8 in ascending order;
Flow test pads along the perimeter, symmetric; silkscreen reduced to connector labels, logos and board names. Board
files are now saved by KiCad 9 (KiCad 10 since 2026-11-07).

**Layout update 2026-10-24 (still rev A):** FC microcontroller at the board centre, ESC link B next to the ELRS port on
the front edge, input buck moved to the left edge (no longer between the rear LEDs), LED supply kept away from the
magnetometer (EMI check in the FC README); GPS Qwiic J1 aligned with FC J3.

All four boards are routed with **0 DRC violations and 0 unconnected pads** (KiCad 10, 2026-11-07). They are not built and tested
yet: see each board README for the bench checks planned before the first order (ERC in KiCad 8/9, power-stage tests,
land patterns to verify). Firmware: [ACwing_FW](https://github.com/ACwing-UAV/ACwing_FW).

## License

The ACwing hardware is open hardware, licensed under the
[CERN Open Hardware Licence Version 2 – Strongly Reciprocal](LICENSE) (**CERN-OHL-S-2.0**).
This covers the KiCad projects, schematics, layouts, Gerbers, BoMs, STEP models, renders and documentation.
The scripts in `tools/` and `99 - Tools/` are licensed under the [GNU GPL v3.0 or later](LICENSE-GPL-3.0).

You may use, study, modify, make and sell the boards. If you distribute modified designs, or products made from
them, you must make the modified sources available under the same licence.

Source location: <https://github.com/ACwing-UAV/ACwing_HW>

The ACwing name and logo identify the original project: you may keep them on unmodified boards, but please remove
them from modified designs so they are not mistaken for official ACwing hardware.

## Author

**Andrea Cirillo** – ACwing hardware design.
