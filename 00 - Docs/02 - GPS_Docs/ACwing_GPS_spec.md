# ACwing GPS rev A (new numbering, formerly rev C) – GNSS and compass board, 50 × 50 mm

**Author:** Andrea Cirillo (ACwing) · **Date:** 2026-12-31 · **State:** ready to order for PCBWay and JLCPCB, never built · **Project:** `03 - GPS_KiCadProj`

**[C]** = calculated, **[E]** = estimate. Nothing has been measured.

**Receiver changed on 2026-12-24 (owner):** Teseo IV instead of Teseo III. The first layout of the same day (Teseo-LIV3FL, L1 only) is replaced.

**Change of 2026-12-30: 55 × 55 → 50 × 50 mm.** The board was never built, so the revision does not move on.

- Holes on **30.5 × 30.5 mm** (before 45 × 45), as on the new FC and ESC. Same circuit, parts and connector pin-outs.
- Antenna turned by 90°: the pin is now 2.5 mm left of the centre. This makes room for the module and J1.
- **Fault of the 55 mm layout corrected:** the supply from J1 to J2 ran past the compass. With 0.3 A to the next device it would have made about 109 µT there [C], twice the field of the earth. The former check left out exactly these tracks. The supply now runs along the rear edge, the compass has its own branch: 1.2 µT [C].
- Artwork of the board family, drawn by `silk.py`.
- Production files: `ACwing_GPS_production`. Those of the 55 mm board are in the archive; do not order from them.

## 1. What changes from the archived 40 × 40 mm board (old rev B)

| | Old rev B | This board |
|---|---|---|
| Board | 40 × 40 mm, holes 20 × 20 | **50 × 50 mm, holes 30.5 × 30.5 mm Ø3.2**, corner radius 3.5 mm, 1.0 mm, 2 layers |
| Receiver | Teseo-LIV4F | **Teseo-LIV4F** (Teseo IV) |
| Antenna | active L1 module on a cable | **passive L1 + L5 patch 25 × 25 × 8.1 mm**, pin soldered on the board |
| Bands | L1 only, L5 of the receiver unused | **L1 and L5** |
| Qwiic | one connector | in and through |
| Mass | 12 g + 1–1.5 g adapter | **about 25 g** [C]: antenna 18, board 5.6, parts 1.3 |

The arches of Mech B1 were made for 45 × 45 mm: the mechanics must adapt them to the new holes.

## 2. Radio

- The Teseo-LIV4F has the amplifier and the SAW filter inside. ST allows a passive antenna connected directly, close to the module. The external amplifier and filter of the first layout are gone: 9 parts less.
- Order: antenna pin → C12 (empty) → C10 56 pF → C11 (empty) → RF_IN. The line is **5 mm long**, 1.0 mm wide with 0.2 mm gaps on 0.91 mm FR-4: 50.4 Ω, 49.4–51.4 Ω for εr 4.6–4.2 [C]. C10 blocks the supply voltage that the module puts on RF_IN. C11 and C12 are places for tuning.
- With an L1-only antenna the Teseo IV would work like a Teseo III. L5 is the reason for the change, so the antenna covers both bands.

**Weak point: the ground plane.** The maker tunes this antenna on 70 × 70 mm and recommends at least that size. This board has 50 × 50 mm. Taoglas publishes no size curve for the GVLB258.A. It does for another 25 mm patch (ASGGB254.A, L1 only, 4 mm); scaled to this board, with the L5 size scaled by wavelength **[E]**:

| | against 70 × 70 mm | against the former 55 × 55 mm |
|---|---|---|
| L1 gain straight up | about −1.5 dB (measured by Taoglas on the ASGGB254.A: 4.07 → 2.67 dBi) | about −0.4 dB |
| L1 efficiency | almost unchanged (68 → 70 %) | unchanged |
| L5 gain straight up | −1 dB from the size, −1 to −2.5 dB with the detuning | −0.3 to −0.8 dB |
| Resonance | lower by some MHz: L1 3–6, L5 2–5 | lower by about 1 MHz |

L5 is the critical band: 50 mm is only 0.2 wavelengths there, and the L5 band of a stacked patch is narrow. A smaller plane also lets more noise from the electronics below reach the antenna. C10–C12 correct the matching, **not** the lost gain and not the resonance of the patch. If the first board is too weak in L5, the remedies are a larger ground plane or a patch tuned for 50 mm by the maker.

The top is one ground plane: no track within 16.5 mm of the centre in u and v (4 mm beyond the antenna), only short bridges outside. 89 vias close the edge, pitch about 2 mm.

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

- Outline and heights: `ACwing_GPS_mech_outline.dxf`, `ACwing_GPS.step`.
- Top: antenna **8.3 mm** with the glue. Bottom: connectors 2.95 mm, module 2.5 mm, antenna pin about 1 mm.
- Origin = board centre, u right, v front, seen from above. Outline ±25.0 mm, corner radius 3.5. Holes Ø3.2 at (±15.25, ±15.25). Antenna ±12.5 mm, centred.
- **Screws: M3 nylon, head on the top up to Ø6 mm.** Free beside the antenna corner [C]: 1.14 mm with a 5.5 mm head, 0.89 mm with 6 mm, only 0.39 mm with a 7 mm washer (do not use one on the top). Screwdriver shaft up to Ø6 mm; a socket wrench does not fit, so the nut or spacer goes below. There the nearest part is 6.75 mm from the screw axis. 40 × 40 mm holes would give more room, but no common spacing with the FC and ESC: not needed.
- **No steel**: the compass is at (0, +21.75), 16.6 mm from the front holes and 30.9 mm from both connectors.
- J1 and J2 are flush with the right and left edge at v = 0, on the bottom.
- Keep 10 mm free beside each connector for the plug. Nothing above the antenna; a thin plastic cover needs a new check of the reception.

## 5. Checks done

- KiCad DRC and ERC: no findings. 74 pads compared with the circuit description: no difference. Run on 2026-12-30: 0 errors, 0 unconnected.
- Common rules of all boards: [ACwing_board_rules.md](../04%20-%20System_Docs/ACwing_board_rules.md), measured on trial Gerber files of the 50 mm board: gap between nets ≥ 0.155 mm, inside a net ≥ 0.20 mm, tracks ≥ 0.15 mm, copper to edge 0.30 mm, no findings.
- Final files, 2026-12-31: gap between nets ≥ 0.150 mm, inside a net ≥ 0.20 mm; vias 0.50 / 0.20 mm (8 of 361 have 0.46), so the ring reaches 0.15 mm, the standard of PCBWay. No via in a pad. Fits the rules of PCBWay and JLCPCB; questions to them in the order notes.
- Antenna pin: 2.5 mm from the centre, hole 1.0 mm. Two independent public footprints agree; one of them was checked by its author against the Taoglas DXF.
- Compass: 0.3 A from J1 to J2 and 0.1 A to the module, currents computed in the real track network, return current ignored: 1.2 µT [C]. No track or via below the compass, on both layers.

## 6. Open points before the order

1. Compare the antenna footprint once with the Taoglas drawing. D1 and the antenna are the only parts on the top: solder both by hand, test the module before the antenna covers the board.
2. Stock of the Teseo-LIV4F: irregular. On 2026-12-24 the ST store, Mouser and DigiKey showed none; RS showed 143 pieces (275-1388).
3. First board: network analyser on L1 and L5, or signal strength in both bands against a known receiver.
4. The Teseo has no backup supply (VBAT on 3V3): every start is a cold start. Next revision.
5. Firmware: the Teseo driver exists (`App/drivers/teseo`), not yet run on the board. The compass matrix is wrong (left-handed axes, see the firmware handover of the FC, section 3).

## 7. Files

`ACwing_GPS_schematic.pdf`, `ACwing_GPS.step`, `ACwing_GPS_mech_outline.dxf`, `ACwing_GPS_top.png`, `ACwing_GPS_bottom.png`, `ACwing_GPS_3D.png`. Order: folder `ACwing_GPS_production` (order notes, Gerber files, parts and positions for both makers).

![Top](ACwing_GPS_3D.png)
![Bottom](ACwing_GPS_bottom.png)
