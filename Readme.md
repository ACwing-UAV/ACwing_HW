<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/ACwing-UAV/ACwing/main/brand/ACwing_logo_white.png">
    <img alt="ACwing" src="https://raw.githubusercontent.com/ACwing-UAV/ACwing/main/brand/ACwing_logo_black.png" width="260">
  </picture>
</p>

<h1 align="center">ACwing – open drone flight hardware</h1>

<p align="center">
  STM32H743 flight controller, 4-in-1 ESC, dual-band GNSS and optical-flow boards<br>
  KiCad 10 · production files for PCBWay and JLCPCB · by Andrea Cirillo
</p>

![GPS, FC, ESC and Flow, all revision A](00%20-%20Docs/04%20-%20System_Docs/ACwing_family.jpg)

---

ACwing is a modular set of PCBs for multirotors with 4 to 8 brushless motors on 2S–6S batteries. This repository is
the hardware part of the [ACwing-UAV](https://github.com/ACwing-UAV) project: the firmware is in
[ACwing_FW](https://github.com/ACwing-UAV/ACwing_FW), the mechanics in
[ACwing_Mechs](https://github.com/ACwing-UAV/ACwing_Mechs), and the [ACwing](https://github.com/ACwing-UAV/ACwing)
system repository pins the versions that belong together.

The family has four boards. The **FC** is supplied and connected to the motors through the common **4-in-1 ESC
connector** (JST-SH, 8 pins), so it works with the ACwing **ESC** or, after a check of the cable, with commercial ones.
Two optional boards plug into its **Qwiic** (I²C) ports: **GPS** with compass for outdoor flight, **Flow** with height
sensor for position hold. FC, ESC and GPS share the same 30.5 × 30.5 mm mounting holes.

## Boards

| Board | Rev | Size | Layers | What it does | State | Docs | KiCad |
|---|---|---|---|---|---|---|---|
| **ACwing FC** | A | 46 × 46 mm, holes 30.5 × 30.5 | 4, 1.0 mm | flight controller, 2S–6S, up to 8 motors, Bluetooth, microSD | ready for a prototype lot | [specification](00%20-%20Docs/00%20-%20FC_Docs/ACwing_FC_spec.md), [pin map](00%20-%20Docs/00%20-%20FC_Docs/ACwing_FC_pinmap.md) | [project](01%20-%20FC_KiCadProj/) |
| **ACwing ESC** | A | 46 × 44 mm, holes 30.5 × 30.5 | 6, 1.6 mm | 4-in-1 brushless ESC, 3S–6S, AM32 | ready for a quotation | [specification](00%20-%20Docs/01%20-%20ESC_Docs/ACwing_ESC_spec.md) | [project](02%20-%20ESC_KiCadProj/) |
| **ACwing GPS** | A | 50 × 50 mm, holes 30.5 × 30.5 | 2, 1.0 mm | GNSS (L1 + L5) and compass | ready for a prototype lot | [specification](00%20-%20Docs/02%20-%20GPS_Docs/ACwing_GPS_spec.md) | [project](03%20-%20GPS_KiCadProj/) |
| **ACwing Flow** | A | 21 × 25 mm, 2 × M2 | 2, 1.0 mm | optical flow and height, under the frame | ready for a prototype lot | [Flow docs](00%20-%20Docs/03%20-%20FLOW_Docs/) | [project](04%20-%20FLOW_KiCadProj/) |

| FC | ESC |
|---|---|
| ![FC](00%20-%20Docs/00%20-%20FC_Docs/ACwing_FC_3D.jpg) | ![ESC](00%20-%20Docs/01%20-%20ESC_Docs/ACwing_ESC_3D.jpg) |
| **GPS** | **Flow** |
| ![GPS](00%20-%20Docs/02%20-%20GPS_Docs/ACwing_GPS_3D.jpg) | ![Flow](00%20-%20Docs/03%20-%20FLOW_Docs/ACwing_Flow_3D.jpg) |

**No board has been built yet.** The pictures are renders of the production files, and all figures in the documents are
calculated, simulated or taken from data sheets. The revision letter moves on with the first change after a board has been
built and tested. Limits that only a measurement can close, and the test plan for the first boards, are in the
[production review](00%20-%20Docs/04%20-%20System_Docs/ACwing_production_review_2026-12-31.md).

## System

```
                 ┌───────────────────────────┐                 ┌────────────────────────┐
  USB-C ────────▶│      ACwing FC rev A      │   Qwiic A / B   │ ACwing GPS rev A       │  outdoor
  ELRS receiver ▶│  STM32H743 · STM32WB5MMG  │ ───────────────▶│ Teseo-LIV4F, compass   │
  AUX (UART) ───▶│  2 × IMU · baro · compass │                 └────────────────────────┘
  microSD ──────▶│  Bluetooth · 3 LEDs       │   Qwiic A / B   ┌────────────────────────┐
                 │                           │ ───────────────▶│ ACwing Flow rev A      │  position hold
                 │                           │                 │ PMW3901, VL53L1X       │
                 └──────┬─────────────┬──────┘                 └────────────────────────┘
            ESC link A  │             │  ESC link B
          battery, 1–4  ▼             ▼  motors 5–8
          ┌────────────────┐       ┌──────────────────────┐
          │   ACwing ESC   │       │ second, identical ESC│
          │   4 motors     │       │ for hexa and octo    │
          └────────────────┘       └──────────────────────┘
```

![ESC and FC as they are mounted](00%20-%20Docs/04%20-%20System_Docs/ACwing_stack.jpg)

> **ESC cables:** pin order 1 VBAT, 2 GND, 3 CUR, 4 TLM, 5–8 motors (Betaflight order). The pin names are not printed on
> the FC. A reversed cable puts the battery voltage on a motor output and destroys the MCU: check every cable with a
> meter first.
>
> **Battery:** no board is protected against reversal. Use a keyed connector (XT30) and check the polarity at the pads of
> the ESC with a meter before the first battery.

## Key features

**ACwing FC**
- **STM32H743VIT6** flight MCU, **STM32WB5MMG** Bluetooth module.
- Two IMUs (**LSM6DSV16X**, **LSM6DSV32X**), **LPS22DF** barometer, **IIS2MDC** compass, microSD log.
- 6.0–25.2 V input through ESC link A only, with fuse, surge protection and voltage ramp.
- 8 DShot outputs, current and telemetry input from each of the two ESCs.
- Two switched Qwiic ports, a protected 5 V port for the ELRS receiver, a generic AUX port (5 V 1 A, two serial ports, Pixhawk TELEM order), USB-C, buzzer, three status LEDs.

**ACwing ESC** – 4 × **AT32F421** with AM32, **DRV8300** drivers, 24 × 60 V MOSFETs, current sensor, same link order as the FC.
6 layers with 2 oz inside. Calculated at 6S: 12.5 A per motor continuous in the propeller wash, 55 A for 2.4 s.

**ACwing GPS** – ST **Teseo-LIV4F** with a passive L1 + L5 patch antenna on the board, **IIS2MDC** compass, two Qwiic
connectors (in and through).

**ACwing Flow** – PixArt **PMW3901MB** behind an **STM32C011** I²C bridge, ST **VL53L1X** height sensor, two Qwiic
connectors.

## Repository structure

```
00 - Docs/
├── 00 - FC_Docs/         specification, pin map, handovers, schematic, pictures, STEP, outline
│   └── ACwing_FC_production/      order notes, Gerber files, parts and positions; the same folder for every board
├── 01 - ESC_Docs/        specification, schematic, copper layers, pictures, STEP, outline
├── 02 - GPS_Docs/        specification, schematic, pictures, STEP, outline
├── 03 - FLOW_Docs/       description, schematic, pictures, STEP, outline
└── 04 - System_Docs/     production review, board rules, handovers to firmware and mechanics
01 - FC_KiCadProj/        ACwing FC
02 - ESC_KiCadProj/       ACwing ESC
03 - GPS_KiCadProj/       ACwing GPS
04 - FLOW_KiCadProj/      ACwing Flow
90 - Archive/             earlier boards and their documents, not developed any more
99 - Tools/               production files, audit, artwork, pictures: see its README
```

Every KiCad project holds its library, 3D models and the scripts that build and check the board. Logos and brand files
are in [`brand/`](https://github.com/ACwing-UAV/ACwing/tree/main/brand) of the ACwing system repository.

## Ordering

Start with the order notes in the folder `ACwing_…_production` of the board: they hold the data of the board, the rules for the
assembly and the questions to the maker.

| Board | Maker | Board data | Parts to watch |
|---|---|---|---|
| FC | **PCBWay advised**, JLCPCB possible | 4 layers, 1.0 mm | five are not in the JLCPCB catalogue |
| ESC | **JLCPCB only** | 6 layers, 1.6 mm, 2 oz inside, filled and capped vias | INA240A3PWR: 23 on 2026-12-22, one per board |
| GPS | **PCBWay advised**, JLCPCB possible | 2 layers, 1.0 mm | Teseo-LIV4F is scarce everywhere |
| Flow | either | 2 layers, 1.0 mm | – |

- All boards: **black** mask, white legend, **OSP** finish. Holes 0.20 mm; the via pads and other limits are in
  [ACwing_board_rules.md](00%20-%20Docs/04%20-%20System_Docs/ACwing_board_rules.md).
- **Prototype lot first.** A series only after the tests T1 to T12 of the production review.
- Order only when the `*_audit.txt` beside the board has no findings, and check the rotation of every part in the preview of
  the maker.

## Archived boards

Earlier designs, never built, kept for reference only.

| Board | Size | Replaced by | Docs | KiCad |
|---|---|---|---|---|
| FC A (STM32WB55) | 40 × 40 mm | ACwing FC | [docs](00%20-%20Docs/00%20-%20FC_Docs/README.md) | [project](90%20-%20Archive/FC_A_KiCadProj/) |
| FC B (STM32H743) | 55 × 55 mm | ACwing FC | [specification](90%20-%20Archive/00%20-%20Docs/FC_B/ACwing_FC_B_spec.md) | [project](90%20-%20Archive/FC_B_KiCadProj/) |
| ESC 1S (brushed) | 40 × 40 mm | – (brushed motors dropped) | [docs](90%20-%20Archive/00%20-%20Docs/ESC_1S/) | [project](90%20-%20Archive/ESC_1S_KiCadProj/) |
| ESC 4-in-1 | 55 × 55 mm | ACwing ESC | [specification](90%20-%20Archive/00%20-%20Docs/ESC_4in1/ACwing_ESC4in1_A_spec.md) | [project](90%20-%20Archive/ESC_4in1_KiCadProj/) |
| GPS A (u-blox), GPS B (Teseo, active antenna) | 30 × 30, 40 × 40 mm | ACwing GPS | [docs](00%20-%20Docs/02%20-%20GPS_Docs/README.md) | [project](90%20-%20Archive/GPS_A_B_KiCadProj/) |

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
