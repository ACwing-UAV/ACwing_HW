# ACwing Flow rev A – optical flow + ToF height board for ACwing FC rev A

**Project:** ACwing · **Author:** Andrea Cirillo · **Overview:** [repository README](../../Readme.md)

![ACwing Flow](ACwing_Flow_3D.jpg)

> **Revisions.** Rev A is the first released revision. It was never built, so it is still rev A after the new layout below.
> Older layout notes are in the git history of this file.

> **New layout and artwork (2026-12-24, after a joint design and electronics review).**
> - **The connector edge is the front of the drone.** Chevrons on both sides point to it.
> - Logo, title, data line, test pad names and chevrons stand on the same axis (u = 0). No via under any of them, no track under logo and title.
> - The back repeats the connector blocks of the FC: QWIIC tag, bracket and pin names behind each connector. All pin names, both sides,
>   are centred on their pins.
> - Every supply pin now has its own capacitor at 0.8 to 2.4 mm (some were 11 to 24 mm away).
> - No via in or under the ground pad of the PMW3901; clean ground on the back below it.
> - **The bridge pins are again those of the firmware** (`ACwing_FW`, `01 - FLOW_FW`): ToF XSHUT on PA0, LED on PA8. The old
>   layout had XSHUT on PA8, where the firmware drives the LED: the ToF sensor would have stayed in reset.
> - Removed: MOTION and ToF interrupt lines with their pull-ups R3 and R10 (not used by the firmware). Added: R12 33 Ω in the
>   SPI clock, two fiducials, connector shells tied to ground.
> - **Moved, tell mechanics:** LED D1 is now at (0, +9.45), it was at (+2.15, +4.45). Outline, holes, connectors and both
>   sensors are where they were.

A 21 × 25 mm board that measures ground motion (optical flow) and height (time of flight). It is mounted sensor side down and
connects to the FC expansion bus (Qwiic) with a standard JST SH 4-pin cable.

## Decisions (2026-10-17)
| Topic | Choice | Why |
|---|---|---|
| Flow sensor | PixArt **PMW3901MB-TXQT** + LN03-ZSZ lens | the de-facto drone flow sensor (80 mm to infinity); no ST part does far-field optical flow |
| Height | ST **VL53L1X** ToF, on the Qwiic bus (0x29) | ST part, 4 m range indoors, standard driver (ULD) |
| Bridge MCU | ST **STM32C011F4U6** (UFQFPN-20) | the PMW3901 needs SPI with exact timing; the bridge reads it at 100 Hz and serves the data over I2C, so the FC needs no extra SPI/CS lines to a cable |
| Link | Qwiic / STEMMA QT (JST SH 4-pin) × 2, pass-through | same bus as the GPS board: flow and GPS boards chain in any order |
| Supply | 3.3 V from the FC expansion LDO (VEXP); 2.0 V for the PMW3901 core from an adjustable LDK130 | the PMW3901 VDD is 1.8–2.1 V |
| Mounting | under the battery tray, sensor side down, 2 × M2 | the FC bottom has no room (1.2 mm limit, frame deck 3 mm below); see the mechanical handoff |

## Contents
| File | What |
|---|---|
| `ACwing_Flow_3D.jpg`, `_3D_bottom`, `_top`, `_bottom` | pictures of the assembled board |
| `ACwing_Flow_production/ACwing_Flow_order_notes.txt` | **start here for an order**: PCBWay or JLCPCB |
| [`ACwing_Flow_schematic.pdf`](ACwing_Flow_schematic.pdf) | schematic |
| `…_production/ACwing_Flow_BoM.xlsx`, `…_JLCPCB_BoM.xlsx` | parts for PCBWay and for JLCPCB: 29 on 16 lines |
| `…_production/ACwing_Flow_CPL.xlsx`, `…_JLCPCB_CPL.xlsx`, `…_assembly.pdf` | positions (coordinates of the Gerber files, KiCad rotations) and assembly drawing |
| `…_production/ACwing_Flow_gerber.zip` | Gerber (2 copper layers), Excellon drill files, IPC-D-356 netlist |
| `ACwing_Flow_audit.txt` | rules of [ACwing_board_rules.md](../04%20-%20System_Docs/ACwing_board_rules.md) measured on the Gerber files |
| `ACwing_Flow.step` | STEP of the assembled board |
| `ACwing_Flow_mech_outline.dxf` | mechanical outline for the frame design |

| Top | Bottom |
|---|---|
| ![Top](ACwing_Flow_top.jpg) | ![Bottom](ACwing_Flow_bottom.jpg) |

KiCad sources in [`04 - FLOW_KiCadProj/`](../../04%20-%20FLOW_KiCadProj/):

| File | What |
|---|---|
| `ACwing_Flow.kicad_pro / .kicad_sch / .kicad_pcb` | KiCad 10 project, schematic, routed PCB |
| `ACwing_Flow.pretty/`, `3d/` | project library (symbols, footprints incl. the ACwing logos) and STEP models |
| `generator/` | scripts that build and check the design (see Regeneration) |

## Circuit
- **J1, J2 (Qwiic).** JST SM04B-SRSS-TB on the front edge, wired in parallel, either one can be used: 1 GND, 2 3.3 V, 3 SDA, 4 SCL.
  No pull-ups here (they are on the FC). Do not plug or unplug under power: 21 µF on 3.3 V and 45 µF behind the regulator charge at once.
- **Power.** +3V3 from the bus. About 35 mA typical; the ToF sensor takes up to 40 mA in its laser pulses (local 4.7 µF).
  - U2 LDK130PU-R set to 2.0 V by R5 / R6 (0.8 V × 2.5).
  - PMW3901: VDD through R1 3 Ω with C1 / C2 22 µF and C3 100 nF; VDDIO 3.3 V with C4 10 µF and C5 100 nF; VREG C6 4.7 µF and C7 100 nF.
- **U4 STM32C011F4U6 (flow bridge)**, I2C target **0x3B**:

| Pin | Net | Pin | Net |
|---|---|---|---|
| PA0 | ToF XSHUT (10 k pull-up: sensor on) | PA7 | SPI MOSI |
| PA2 | PMW3901 NRESET (10 k pull-up) | PA8 | LED D1, low = on |
| PA4 | PMW3901 NCS (10 k pull-up) | PA13 / PA14 | SWDIO / SWCLK |
| PA5 | SPI SCK, 33 Ω in series | PB6 / PB7 | I2C SCL / SDA |
| PA6 | SPI MISO | others | not connected |

- **SWD pads on the back**, named on the board. Seen from the back, front edge up, from the left: CLK, DIO, GND, RST, 3V3
  (TP1 to TP5), in one row at v = +5.65. Program the board before mounting it.
- **Bus map.** GPS 0x3A, GPS compass 0x1E, ToF 0x29, flow bridge 0x3B: no clash.

## Mechanics
- 21.0 × 25.0 × 1.0 mm, R1.5 corners, 2 layers. Two M2 holes (Ø2.2 PTH, 3.6 mm GND ring both sides) at (±8.0, +0.4), keep-out r 2.4 mm.
- All parts on the sensor side: Qwiic connectors 2.9 mm, PMW3901 with lens 2.28 mm, VL53L1X 1.56 mm, rest ≤ 1 mm. The back is flat.
- Coordinates are seen from the sensor side, +v = front. **Mounted sensor side down, +u points to the left of the drone.** The
  firmware must turn the flow axes accordingly; check the signs on the bench before the first hold flight.
- PMW3901 package centre (0, −6.2), field of view 42°; VL53L1X (0, +0.8), 27°. LED D1 (0, +9.45).
- Mount it parallel to the propeller plane, no window in front of the sensors.

## PCB
- 2 layers, 1 oz, 1.0 mm, black mask. Clearance ≥ 0.11 mm everywhere, also between copper of the same net; tracks ≥ 0.13 mm; vias 0.50 / 0.2 mm (0.46 where there is no room),
  all outside SMD pads and outside the artwork.
- The back is ground in one piece.

| Check (2026-12-31) | Result |
|---|---|
| ERC, DRC (all severities), unconnected pads | 0, 0, 0 |
| Netlist against `design.py`; pads against library and placement | 0 errors; 133 pads, 0 wrong |
| Same-net gaps < 0.106 mm, vias touching SMD pads, vias under the artwork | 0, 0, 0 |
| Pin to capacitor | PMW3901 1.2 to 1.3 mm, ToF 1.5 / 2.4 mm, MCU 2.2 mm, regulator 0.8 / 1.8 mm |

## To check before ordering
1. **PMW3901 land pattern: checked** on 2026-12-31 against figures 3 and 6 of the PixArt data sheet and a second public footprint: no difference.
   The lens axis is 0.25 / 0.38 mm off the package centre, so at (−0.25, −5.82) on the board. The tolerance of 0.5 mm of the frame opening covers it.
2. **PMW3901 lens.** LN03-ZSZ is a separate item: check that it comes with the part. It is fitted by hand after reflow.
3. Pin 1 and rotations of U1 to U4 and D1 in the assembler's preview. The CPL holds plain KiCad rotations: JLCPCB needs its own
   corrections (U2 +270°).

## For the firmware (review of 2026-12-31, calculated or from data sheets)
- The supply of the PMW3901 rises faster (0.1 ms) than its data sheet asks: hold NRESET low, release it 50 ms after power-up, then send the software reset.
- PMW3901: 0–40 °C, at least 110 lux, from 80 mm. ToF: 0.8 m guaranteed over a dark floor, 0.7 m in the sun. Position hold needs both: first tests indoors, up to 0.8 m.
- Option without a change of copper: VL53L4CX, same pins and size, more range indoors, another driver.

## Regeneration
`generator/make.sh` builds schematic and board from `design.py` (circuit) and `place.py` (placement) and checks them;
`99 - Tools/publish.sh` writes the files of this folder. Needs the text-to-cad CLI, gcc, shapely, ezdxf, reportlab and openpyxl.
