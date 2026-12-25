# ACwing GPS rev C – GNSS and compass board, 55 × 55 mm

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-24 · **State:** layout finished, never built · **Project:** `06 - GPS_C_KiCadProj`

**[C]** = calculated, **[E]** = estimate. Nothing has been measured.

**Receiver changed on 2026-12-24 (owner):** Teseo IV instead of Teseo III. The first layout of the same day (Teseo-LIV3FL, L1 only) is replaced.

## 1. What changes from rev B

| | Rev B | Rev C |
|---|---|---|
| Board | 40 × 40 mm, holes 20 × 20 | **55 × 55 mm, holes 45 × 45 mm Ø3.2**, corner radius 3.5 mm, 1.0 mm, 2 layers |
| Receiver | Teseo-LIV4F | **Teseo-LIV4F** (Teseo IV) |
| Antenna | active L1 module on a cable | **passive L1 + L5 patch 25 × 25 × 8.1 mm**, pin soldered on the board |
| Bands | L1 only, L5 of the receiver unused | **L1 and L5** |
| Qwiic | one connector | in and through |
| Mass | 12 g + 1–1.5 g adapter | **about 26 g** [C]: antenna 18, board 7, parts 1 |

The board screws straight on the arches of Mech B1: no adapter.

## 2. Radio

- The Teseo-LIV4F has the amplifier and the SAW filter inside. ST allows a passive antenna connected directly, close to the module. The external amplifier and filter of the first layout are gone: 9 parts less.
- Order: antenna pin → C12 (empty) → C10 56 pF → C11 (empty) → RF_IN. The line is **5 mm long**, 1.0 mm wide, 50 Ω [C]. C10 blocks the supply voltage that the module puts on RF_IN. C11 and C12 are places for tuning.
- With an L1-only antenna the Teseo IV would work like a Teseo III. L5 is the reason for the change, so the antenna covers both bands.

**Weak point: the ground plane.** The maker tunes this antenna on 70 × 70 mm and recommends at least that size. This board has 55 × 55 mm. Expect a shift of the two resonances and some loss of gain, most likely in L5. It must be measured on the first board; C10–C12 can correct part of it.

| Antenna on the same pin | Bands | Height | Mass |
|---|---|---|---|
| **Taoglas GVLB258.A** (chosen) | L1 + L5 | 8.1 mm | 18 g |
| Taoglas GVLB256.A | L1 + L5, lower gain | 6 mm | 15 g |

## 3. Parts

| Ref | Part | Note |
|---|---|---|
| ANT1 | Taoglas GVLB258.A | glued on the top, pin soldered by hand on the bottom after reflow |
| U1 | ST Teseo-LIV4F | I²C 0x3A. Pins 7, 13, 15 stay open |
| U3 | ST IIS2MDC | I²C 0x1E, axes aligned with the board, chevron = front |
| J1, J2 | JST-SH 4, Qwiic | bottom side, right and left edge |
| D1 | green LED | *FIX*: blinks once per second with a position fix |
| TP1–TP6 | PRG, RST, GND, TX, RX, 3V3 | bottom, for Teseo Suite |

All active parts are from ST again. The module has its own 4.7 kΩ I²C pull-ups: with the 2.2 kΩ of the FC the bus sees 1.5 kΩ, 2.2 mA, inside the 3 mA limit.

## 4. Mechanics

- Outline and heights: `ACwing_GPS_C_mech_outline.dxf`, `ACwing_GPS_C.step`.
- Top: antenna **8.3 mm** with the glue. Bottom: connectors 2.95 mm, module 2.5 mm, antenna pin about 1 mm.
- Screw heads up to Ø7.8 mm. **Nylon or brass, no steel**: the compass is at (0, +20.9), 22.6 mm from the front holes (moved 2 mm to the rear on 2026-12-25, for the chevrons on the axis).
- Keep 10 mm free beside each connector for the plug. Nothing above the antenna; a thin plastic cover needs a new check of the reception.

## 5. Checks done

- KiCad DRC and ERC: no findings. 74 pads compared with the circuit description: no difference.
- Common rules of all boards: [ACwing_board_rules.md](../04%20-%20System_Docs/ACwing_board_rules.md), measured on the Gerber files in `ACwing_GPS_C_audit.txt`.
- PCBWay rules: gaps ≥ 0.106 mm also inside one net, holes 0.2 mm, no via in a pad.
- Antenna pin: 2.5 mm from the centre, hole 1.0 mm. Two independent public footprints agree; one of them was checked by its author against the Taoglas DXF.
- Compass: with 0.3 A through the supply tracks, below 0.9 µT, return current ignored [C].

## 6. Open points before the order

1. Compare the antenna footprint once with the Taoglas drawing.
2. Stock of the Teseo-LIV4F: irregular. On 2026-12-24 the ST store, Mouser and DigiKey showed none; RS showed 143 pieces (275-1388).
3. First board: network analyser on L1 and L5, or signal strength in both bands against a known receiver.
4. Firmware: a Teseo driver (I²C or NMEA) is needed; today there is only the u-blox one.

## 7. Files

`ACwing_GPS_C_production/` (Gerber, BoM, positions, assembly drawing), `ACwing_GPS_C_schematic.pdf`, `ACwing_GPS_C.step`, `ACwing_GPS_C_mech_outline.dxf`, `ACwing_GPS_C_top.png`, `ACwing_GPS_C_bottom.png`, `ACwing_GPS_C_3D.png`.

![Top](ACwing_GPS_C_3D.png)
![Bottom](ACwing_GPS_C_bottom.png)
